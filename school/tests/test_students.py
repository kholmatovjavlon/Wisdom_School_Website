import datetime

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import translation

from school.models import Student


class StudentCardsTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.aziza = Student.objects.create(full_name_ru="Азиза Каримова", full_name_uz="Aziza Karimova",
                                           grade="11-A", is_public=True)
        cls.aziza.results.create(kind="certificate", title="IELTS", result="7.5")
        cls.aziza.results.create(kind="sport", title_ru="Шахматы", title_uz="Shaxmat", result="1")
        cls.aziza.universities.create(name="University of Manchester", country="UK")
        cls.aziza.exams.create(exam="sat", date=datetime.date(2026, 12, 5), plan="1450+")
        cls.jasur = Student.objects.create(full_name="Jasur Toshmatov", grade="10-B", is_public=True)
        cls.hidden = Student.objects.create(full_name="Hidden Pupil", grade="9-A")
        cls.grad = Student.objects.create(full_name="Dilshod Rahimov", is_graduate=True, graduation_year=2025,
                                          is_public=True)

    def test_list_shows_class_cards(self):
        with translation.override("ru"):
            response = self.client.get(reverse("student_list"))
            self.assertContains(response, reverse("student_class", kwargs={"grade": "11-A"}))
            self.assertContains(response, reverse("student_class", kwargs={"grade": "10-B"}))
            self.assertNotContains(response, reverse("student_class", kwargs={"grade": "9-A"}))  # hidden only
            self.assertContains(response, reverse("student_graduates"))
        self.assertContains(response, 'content="noindex, follow"')

    def test_class_table(self):
        with translation.override("ru"):
            response = self.client.get(reverse("student_class", kwargs={"grade": "11-A"}))
        self.assertContains(response, "Азиза Каримова")
        for text in ("IELTS", "Шахматы", "University of Manchester", "1450+"):
            self.assertContains(response, text)
        self.assertNotContains(response, "Jasur Toshmatov")
        self.assertNotContains(response, "Hidden Pupil")

    def test_graduates_table_and_missing_class(self):
        response = self.client.get(reverse("student_graduates"))
        self.assertContains(response, "Dilshod Rahimov")
        self.assertNotContains(response, "Jasur Toshmatov")
        self.assertEqual(self.client.get(reverse("student_class", kwargs={"grade": "9-A"})).status_code, 404)

    def test_old_filter_links_redirect(self):
        url = reverse("student_list")
        self.assertRedirects(self.client.get(url, {"grade": "10-B"}),
                             reverse("student_class", kwargs={"grade": "10-B"}), status_code=301)
        self.assertRedirects(self.client.get(url, {"graduates": "1"}), reverse("student_graduates"), status_code=301)

    def test_detail_page(self):
        with translation.override("ru"):
            response = self.client.get(self.aziza.get_absolute_url())
        self.assertContains(response, "Азиза Каримова")
        for text in ("IELTS", "Шахматы", "University of Manchester", "SAT", "1450+", "Класс 11-A"):
            self.assertContains(response, text)

    def test_hidden_student_is_404(self):
        self.assertEqual(self.client.get(self.hidden.get_absolute_url()).status_code, 404)

    def test_menu_has_students_link(self):
        with translation.override("uz"):
            response = self.client.get(reverse("home"))
            self.assertContains(response, reverse("student_list"))

    def test_admin_add_and_change_pages(self):
        admin = get_user_model().objects.create_superuser("boss", "b@example.com", "pw")
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse("admin:school_student_add")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:school_student_change", args=[self.aziza.pk])).status_code, 200)
        response = self.client.get(reverse("admin:school_student_changelist"), {"grade": "11-A"})
        self.assertContains(response, "Азиза Каримова")


class AdminUsabilityTest(TestCase):
    def setUp(self):
        self.admin = get_user_model().objects.create_superuser("boss", "b@example.com", "pw")
        self.client.force_login(self.admin)

    def test_admin_opens_in_russian_and_switches_language(self):
        response = self.client.get(reverse("admin:index"))
        self.assertContains(response, "Быстрые действия")
        self.client.post(reverse("set_language"), {"language": "uz", "next": "/admin/"})
        response = self.client.get(reverse("admin:index"))
        self.assertContains(response, "Tezkor amallar")

    def test_student_can_be_added_with_russian_name_only(self):
        data = {
            "full_name_ru": "Новый Ученик", "grade": "8-A", "order": 0, "is_public": "on",
            "results-TOTAL_FORMS": 1, "results-INITIAL_FORMS": 0,
            "results-0-kind": "sport", "results-0-title_ru": "Плавание", "results-0-result_ru": "2 место",
            "universities-TOTAL_FORMS": 0, "universities-INITIAL_FORMS": 0,
            "exams-TOTAL_FORMS": 0, "exams-INITIAL_FORMS": 0,
        }
        response = self.client.post(reverse("admin:school_student_add"), data)
        self.assertEqual(response.status_code, 302, response.content.decode()[:3000])
        student = Student.objects.get(full_name_ru="Новый Ученик")
        self.assertEqual(student.full_name_uz, "Новый Ученик")
        self.assertEqual(student.results.get().title_uz, "Плавание")

    def test_name_required_in_some_language(self):
        data = {"grade": "8-A", "order": 0,
                "results-TOTAL_FORMS": 0, "results-INITIAL_FORMS": 0,
                "universities-TOTAL_FORMS": 0, "universities-INITIAL_FORMS": 0,
                "exams-TOTAL_FORMS": 0, "exams-INITIAL_FORMS": 0}
        response = self.client.post(reverse("admin:school_student_add"), data)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "хотя бы на одном языке")

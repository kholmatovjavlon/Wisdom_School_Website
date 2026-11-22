from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from school.models import Staff
from school.staff import apply_access


class StaffRolesTest(TestCase):
    def setUp(self):
        self.boss = get_user_model().objects.create_superuser("boss", "b@example.com", "pw")

    def make_moderator(self, sections, can_delete=False):
        user = Staff.objects.create_user("mod", password="pw-long-enough-1")
        apply_access(user, "moderator", sections, can_delete)
        return user

    def test_admin_creates_moderator_with_sections(self):
        self.client.force_login(self.boss)
        response = self.client.post(reverse("admin:school_staff_add"), {
            "username": "nigora", "first_name": "Нигора", "last_name": "", "is_active": "on",
            "password1": "Very-strong-pass-42", "password2": "Very-strong-pass-42",
            "role": "moderator", "sections": ["students", "news"],
        })
        self.assertEqual(response.status_code, 302, response.content.decode()[:2000])
        user = Staff.objects.get(username="nigora")
        self.assertTrue(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.check_password("Very-strong-pass-42"))
        self.assertTrue(user.has_perm("school.change_student"))
        self.assertTrue(user.has_perm("school.add_newspost"))
        self.assertFalse(user.has_perm("school.delete_student"))
        self.assertFalse(user.has_perm("school.change_teacher"))

    def test_moderator_sees_only_own_sections(self):
        self.client.force_login(self.make_moderator(["students"]))
        self.assertEqual(self.client.get(reverse("admin:school_student_changelist")).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:school_newspost_changelist")).status_code, 403)
        self.assertEqual(self.client.get(reverse("admin:school_staff_changelist")).status_code, 403)
        home = self.client.get(reverse("admin:index"))
        self.assertContains(home, reverse("admin:school_student_changelist"))
        self.assertNotContains(home, reverse("admin:school_newspost_changelist"))
        self.assertNotContains(home, reverse("admin:school_staff_changelist"))

    def test_delete_only_when_allowed(self):
        self.assertFalse(self.make_moderator(["students"]).has_perm("school.delete_student"))
        Staff.objects.all().exclude(pk=self.boss.pk).delete()
        self.assertTrue(self.make_moderator(["students"], can_delete=True).has_perm("school.delete_student"))

    def test_last_admin_is_protected(self):
        self.client.force_login(self.boss)
        response = self.client.post(reverse("admin:school_staff_change", args=[self.boss.pk]), {
            "username": "boss", "first_name": "", "last_name": "", "is_active": "on",
            "role": "moderator", "sections": ["students"],
        })
        self.assertEqual(response.status_code, 200)
        self.boss.refresh_from_db()
        self.assertTrue(self.boss.is_superuser)
        self.assertEqual(self.client.get(reverse("admin:school_staff_delete", args=[self.boss.pk])).status_code, 403)

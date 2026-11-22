from django.urls import reverse
from django.utils.translation import gettext as _

from .models import AdmissionEnquiry, EnquiryStatus, GalleryImage, NewsPost, Student


def dashboard_callback(request, context):
    """Numbers and shortcuts for the admin start page."""
    url = lambda name: reverse(f"admin:school_{name}")  # noqa: E731
    new_enquiries = AdmissionEnquiry.objects.filter(status=EnquiryStatus.NEW).count()
    context.update({
        "dashboard_stats": [
            {"icon": "assignment_ind", "value": new_enquiries, "label": _("New admissions enquiries"),
             "url": url("admissionenquiry_changelist") + "?status__exact=new", "highlight": new_enquiries > 0,
             "perm": "view_admissionenquiry"},
            {"icon": "badge", "value": Student.objects.count(), "label": _("Student cards"),
             "url": url("student_changelist"), "perm": "view_student"},
            {"icon": "newspaper", "value": NewsPost.objects.count(), "label": _("News"),
             "url": url("newspost_changelist"), "perm": "view_newspost"},
            {"icon": "photo_library", "value": GalleryImage.objects.count(), "label": _("Gallery"),
             "url": url("galleryimage_changelist"), "perm": "view_galleryimage"},
        ],
        "dashboard_actions": [
            {"icon": "person_add", "title": _("Add a student"), "hint": _("Card with results, universities and exams"),
             "url": url("student_add"), "perm": "add_student"},
            {"icon": "post_add", "title": _("Write news"), "hint": _("Appears in the news section of the site"),
             "url": url("newspost_add"), "perm": "add_newspost"},
            {"icon": "add_photo_alternate", "title": _("Add a photo"), "hint": _("To the gallery on the home page"),
             "url": url("galleryimage_add"), "perm": "add_galleryimage"},
            {"icon": "co_present", "title": _("Teachers"), "hint": _("Add or edit teachers"),
             "url": url("teacher_changelist"), "perm": "view_teacher"},
            {"icon": "settings", "title": _("Contacts"), "hint": _("Phone, address, social networks"),
             "url": url("sitesettings_changelist"), "perm": "view_sitesettings"},
            {"icon": "open_in_new", "title": _("Open the site"), "hint": _("See how everything looks"),
             "url": "/"},
        ],
    })
    user = request.user
    allowed = lambda item: "perm" not in item or user.has_perm(f"school.{item['perm']}")  # noqa: E731
    context["dashboard_stats"] = [s for s in context["dashboard_stats"] if allowed(s)]
    context["dashboard_actions"] = [a for a in context["dashboard_actions"] if allowed(a)]
    return context

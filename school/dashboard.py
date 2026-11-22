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
             "url": url("admissionenquiry_changelist") + "?status__exact=new", "highlight": new_enquiries > 0},
            {"icon": "badge", "value": Student.objects.count(), "label": _("Student cards"),
             "url": url("student_changelist")},
            {"icon": "newspaper", "value": NewsPost.objects.count(), "label": _("News"),
             "url": url("newspost_changelist")},
            {"icon": "photo_library", "value": GalleryImage.objects.count(), "label": _("Gallery"),
             "url": url("galleryimage_changelist")},
        ],
        "dashboard_actions": [
            {"icon": "person_add", "title": _("Add a student"), "hint": _("Card with results, universities and exams"),
             "url": url("student_add")},
            {"icon": "post_add", "title": _("Write news"), "hint": _("Appears in the news section of the site"),
             "url": url("newspost_add")},
            {"icon": "add_photo_alternate", "title": _("Add a photo"), "hint": _("To the gallery on the home page"),
             "url": url("galleryimage_add")},
            {"icon": "co_present", "title": _("Teachers"), "hint": _("Add or edit teachers"),
             "url": url("teacher_changelist")},
            {"icon": "settings", "title": _("Contacts"), "hint": _("Phone, address, social networks"),
             "url": url("sitesettings_changelist")},
            {"icon": "open_in_new", "title": _("Open the site"), "hint": _("See how everything looks"),
             "url": "/"},
        ],
    })
    return context

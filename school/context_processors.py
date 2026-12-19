from django.conf import settings
from django.urls import reverse, translate_url
from django.utils.translation import gettext_lazy as _

from .models import SiteSettings


MENU = [
    ("about", _("About")),
    ("learning", _("Learning")),
    ("directions", _("Directions")),
    ("teachers", _("Teachers")),
    ("gallery", _("Gallery")),
    ("faq", _("FAQ")),
    ("contact", _("Contacts")),
]

# Separate pages shown in the menu after the landing-page sections.
MENU_PAGES = [
    ("students", "student_list", _("Students")),
]


def site(request):
    path = request.get_full_path()
    languages = [
        {"code": code, "name": name, "url": translate_url(path, code)}
        for code, name in settings.LANGUAGES
    ]
    return {
        "menu_items": MENU,
        "menu_pages": [(key, reverse(name), label) for key, name, label in MENU_PAGES],
        "site_settings": SiteSettings.load(),
        "language_links": languages,
        "site_url": request.build_absolute_uri("/").rstrip("/"),
    }

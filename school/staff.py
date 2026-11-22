"""Roles and section access for admin-site accounts.

Administrator = Django superuser: can do everything, including managing staff.
Moderator = staff user with model permissions only for the sections an
administrator ticked; deleting is allowed only when it was ticked separately.
"""
from django.contrib.auth.models import Permission
from django.utils.translation import gettext_lazy as _

ROLE_ADMIN = "admin"
ROLE_MODERATOR = "moderator"
ROLE_CHOICES = [
    (ROLE_ADMIN, _("Administrator: can do everything, including managing staff")),
    (ROLE_MODERATOR, _("Moderator: works only in the sections ticked below")),
]

# section key -> (label, models of the "school" app it covers)
SECTIONS = {
    "enquiries": (_("Requests (admissions enquiries and messages)"), ["admissionenquiry", "contactmessage"]),
    "students": (_("Student cards"), ["student", "studentresult", "studentuniversity", "studentexam"]),
    "news": (_("News and news categories"), ["newspost", "newscategory"]),
    "teachers": (_("Teachers"), ["teacher"]),
    "gallery": (_("Gallery"), ["galleryimage"]),
    "faq": (_("FAQ"), ["faq"]),
    "stages": (_("Learning stages"), ["learningstage"]),
    "settings": (_("Contacts and social networks"), ["sitesettings"]),
}
SECTION_CHOICES = [(key, label) for key, (label, _models) in SECTIONS.items()]


def _perms(models, actions):
    codenames = [f"{action}_{model}" for model in models for action in actions]
    return Permission.objects.filter(content_type__app_label="school", codename__in=codenames)


def apply_access(user, role, sections, can_delete):
    """Store the role and section access on the user (user must be saved)."""
    user.is_staff = True
    user.is_superuser = role == ROLE_ADMIN
    user.save(update_fields=["is_staff", "is_superuser"])
    user.user_permissions.clear()
    user.groups.clear()
    if role == ROLE_ADMIN:
        return
    models = [m for key in sections for m in SECTIONS[key][1]]
    actions = ["view", "add", "change"] + (["delete"] if can_delete else [])
    user.user_permissions.set(_perms(models, actions))


def read_access(user):
    """Return (role, sections, can_delete) for the form."""
    if user.is_superuser:
        return ROLE_ADMIN, [], True
    codenames = set(user.user_permissions.filter(content_type__app_label="school")
                    .values_list("codename", flat=True))
    sections = [key for key, (_label, models) in SECTIONS.items() if f"change_{models[0]}" in codenames]
    can_delete = any(c.startswith("delete_") for c in codenames)
    return ROLE_MODERATOR, sections, can_delete


def sections_of(user):
    if user.is_superuser:
        return list(SECTIONS)
    return read_access(user)[1]



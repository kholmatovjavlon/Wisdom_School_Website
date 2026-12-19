from django import forms
from django.contrib import admin, messages
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.utils.html import format_html_join
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _
from unfold.admin import ModelAdmin
from unfold.widgets import (
    UnfoldAdminCheckboxSelectMultipleWidget,
    UnfoldAdminPasswordWidget,
    UnfoldAdminRadioSelectWidget,
    UnfoldBooleanSwitchWidget,
)

from .models import Staff
from .staff import ROLE_ADMIN, ROLE_CHOICES, ROLE_MODERATOR, SECTION_CHOICES, SECTIONS, apply_access, read_access


def other_admins(user):
    return Staff.objects.filter(is_superuser=True, is_active=True).exclude(pk=user.pk)


class StaffForm(forms.ModelForm):
    role = forms.ChoiceField(label=_("Role"), choices=ROLE_CHOICES, initial=ROLE_MODERATOR,
                             widget=UnfoldAdminRadioSelectWidget)
    sections = forms.MultipleChoiceField(
        label=_("Sections"), choices=SECTION_CHOICES, required=False,
        widget=UnfoldAdminCheckboxSelectMultipleWidget,
        help_text=_("For moderators only: the menu shows just these sections."))
    can_delete = forms.BooleanField(
        label=_("May delete"), required=False, widget=UnfoldBooleanSwitchWidget,
        help_text=_("Without this a moderator can add and edit, but not delete."))
    password1 = forms.CharField(label=_("Password"), required=False, strip=False,
                                widget=UnfoldAdminPasswordWidget(render_value=False))
    password2 = forms.CharField(label=_("Password again"), required=False, strip=False,
                                widget=UnfoldAdminPasswordWidget(render_value=False))

    class Meta:
        model = Staff
        fields = ("username", "first_name", "last_name", "is_active")
        widgets = {"is_active": UnfoldBooleanSwitchWidget}

    def __init__(self, *args, request=None, **kwargs):
        self.request = request
        super().__init__(*args, **kwargs)
        self.fields["is_active"].help_text = _("Turn off instead of deleting: the person cannot log in, "
                                               "but their change history stays.")
        self.fields["first_name"].label = _("First name")
        self.fields["last_name"].label = _("Last name")
        if self.instance.pk:
            role, sections, can_delete = read_access(self.instance)
            self.initial.update(role=role, sections=sections, can_delete=can_delete)
            self.fields["password1"].label = _("New password")
            self.fields["password1"].help_text = _("Leave empty to keep the current password.")
        else:
            self.fields["password1"].required = True
            self.fields["password2"].required = True

    def clean(self):
        data = super().clean()
        p1, p2 = data.get("password1"), data.get("password2")
        if p1 or p2:
            if p1 != p2:
                self.add_error("password2", _("The two passwords do not match."))
            else:
                try:
                    validate_password(p1, self.instance)
                except ValidationError as error:
                    self.add_error("password1", error)
        if data.get("role") == ROLE_MODERATOR and not data.get("sections"):
            self.add_error("sections", _("Tick at least one section for a moderator."))
        # Never leave the site without an active administrator.
        if self.instance.pk and self.instance.is_superuser and self.instance.is_active:
            losing_admin = data.get("role") != ROLE_ADMIN or not data.get("is_active", True)
            if losing_admin and not other_admins(self.instance).exists():
                raise ValidationError(_("This is the only active administrator. "
                                        "Make someone else an administrator first."))
            if losing_admin and self.request and self.instance.pk == self.request.user.pk:
                raise ValidationError(_("You cannot remove your own administrator rights."))
        return data


@admin.register(Staff)
class StaffAdmin(ModelAdmin):
    form = StaffForm
    list_display = ("username", "full_name", "role_display", "sections_display", "is_active", "last_login")
    list_display_links = ("username", "full_name")
    list_filter = ("is_superuser", "is_active")
    search_fields = ("username", "first_name", "last_name")
    ordering = ("-is_superuser", "username")
    fieldsets = (
        (_("Login"), {"fields": ("username", "password1", "password2")}),
        (_("Person"), {"fields": ("first_name", "last_name", "is_active")}),
        (_("Access"), {"fields": ("role", "sections", "can_delete")}),
    )
    actions = None

    def get_queryset(self, request):
        return super().get_queryset(request).filter(is_staff=True)

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)

        class RequestForm(form):
            def __init__(self, *args, **kw):
                super().__init__(*args, request=request, **kw)

        return RequestForm

    # Only administrators manage staff.
    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    has_add_permission = has_module_permission

    def has_change_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_delete_permission(self, request, obj=None):
        if not self.has_module_permission(request):
            return False
        if obj is not None:
            if obj.pk == request.user.pk:
                return False
            if obj.is_superuser and not other_admins(obj).exists():
                return False
        return True

    def save_model(self, request, obj, form, change):
        password = form.cleaned_data.get("password1")
        if password:
            obj.set_password(password)
        obj.is_staff = True
        super().save_model(request, obj, form, change)
        data = form.cleaned_data
        apply_access(obj, data["role"], data.get("sections") or [], data.get("can_delete", False))
        if password and change and obj.pk == request.user.pk:
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, obj)
            messages.info(request, gettext("Your password was changed."))

    @admin.display(description=_("Name"))
    def full_name(self, obj):
        return obj.get_full_name() or "—"

    @admin.display(description=_("Role"))
    def role_display(self, obj):
        return gettext("Administrator") if obj.is_superuser else gettext("Moderator")

    @admin.display(description=_("Sections"))
    def sections_display(self, obj):
        if obj.is_superuser:
            return gettext("All")
        keys = read_access(obj)[1]
        return format_html_join(", ", "{}", ((str(SECTIONS[k][0]),) for k in keys)) or "—"

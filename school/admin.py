import csv

from django.conf import settings
from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from modeltranslation.admin import TabbedTranslationAdmin as BaseTabbedTranslationAdmin
from modeltranslation.admin import TranslationStackedInline as BaseTranslationStackedInline
from modeltranslation.translator import NotRegistered, translator
from unfold.admin import ModelAdmin, StackedInline
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import (
    FAQ,
    AdmissionEnquiry,
    ContactMessage,
    GalleryImage,
    LearningStage,
    NewsCategory,
    NewsPost,
    SiteSettings,
    Student,
    StudentExam,
    StudentResult,
    StudentUniversity,
    Teacher,
)

LANGS = [code for code, _name in settings.LANGUAGES]
DEFAULT_LANG = settings.MODELTRANSLATION_DEFAULT_LANGUAGE


def any_language_form(form_class, model):
    """Let a required translated field be filled in any one language.

    modeltranslation requires the default (Uzbek) variant. Here it is enough to
    fill one language; an empty Uzbek value is copied from the filled one, and
    the site falls back to the filled language for the others.
    """
    try:
        names = list(translator.get_options_for_model(model).fields)
    except NotRegistered:
        return form_class
    required = [n for n in names
                if any(getattr(form_class.base_fields.get(f"{n}_{lang}"), "required", False) for lang in LANGS)]
    if not required:
        return form_class

    class AnyLanguageForm(form_class):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            for name in required:
                for lang in LANGS:
                    if f"{name}_{lang}" in self.fields:
                        self.fields[f"{name}_{lang}"].required = False

        def clean(self):
            data = super().clean()
            for name in required:
                values = {lang: str(data.get(f"{name}_{lang}") or "").strip() for lang in LANGS}
                filled = [v for v in values.values() if v]
                if not filled:
                    lang = (get_language() or DEFAULT_LANG)[:2]
                    field = f"{name}_{lang}" if f"{name}_{lang}" in self.fields else f"{name}_{DEFAULT_LANG}"
                    self.add_error(field, _("Fill in this field at least in one language."))
                elif not values[DEFAULT_LANG]:
                    data[f"{name}_{DEFAULT_LANG}"] = filled[0]
            return data

    AnyLanguageForm.__name__ = form_class.__name__
    return AnyLanguageForm


class TabbedTranslationAdmin(BaseTabbedTranslationAdmin):
    def get_form(self, request, obj=None, **kwargs):
        return any_language_form(super().get_form(request, obj, **kwargs), self.model)


class TranslationStackedInline(BaseTranslationStackedInline):
    def get_formset(self, request, obj=None, **kwargs):
        formset = super().get_formset(request, obj, **kwargs)
        formset.form = any_language_form(formset.form, self.model)
        return formset


admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


admin.site.site_header = _("Wisdom School — site management")
admin.site.site_title = _("Wisdom School")
admin.site.index_title = _("Home")


def thumb(image, size=60):
    if image:
        return format_html('<img src="{}" style="height:{}px;width:auto;border-radius:2px">', image.url, size)
    return "—"


@admin.register(SiteSettings)
class SiteSettingsAdmin(ModelAdmin, TabbedTranslationAdmin):
    fieldsets = (
        (_("Contacts"), {"fields": ("phone", "phone_secondary", "email", "address", "working_hours", "map_url")}),
        (_("Social networks"), {"fields": ("instagram", "telegram", "facebook", "youtube")}),
        (_("Header"), {"fields": ("tagline",)}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LearningStage)
class LearningStageAdmin(ModelAdmin, TabbedTranslationAdmin):
    list_display = ("title", "tagline", "order", "is_active")
    list_editable = ("order", "is_active")


@admin.register(Teacher)
class TeacherAdmin(ModelAdmin, TabbedTranslationAdmin):
    list_display = ("preview", "name", "subject", "order", "is_active")
    list_display_links = ("preview", "name")
    list_editable = ("order", "is_active")
    search_fields = ("name", "subject")

    @admin.display(description=_("photo"))
    def preview(self, obj):
        return thumb(obj.photo)


@admin.register(NewsCategory)
class NewsCategoryAdmin(ModelAdmin, TabbedTranslationAdmin):
    list_display = ("name", "slug", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name_en",)}


@admin.register(NewsPost)
class NewsPostAdmin(ModelAdmin, TabbedTranslationAdmin):
    list_display = ("preview", "title", "category", "published_at", "is_published", "is_featured")
    list_display_links = ("preview", "title")
    list_filter = ("is_published", "is_featured", "category")
    list_editable = ("is_published", "is_featured")
    search_fields = ("title", "excerpt", "body")
    date_hierarchy = "published_at"
    fields = ("title", "category", "excerpt", "body", "image", "published_at", "is_published", "is_featured", "slug")

    @admin.display(description=_("image"))
    def preview(self, obj):
        return thumb(obj.image)


@admin.register(GalleryImage)
class GalleryImageAdmin(ModelAdmin, TabbedTranslationAdmin):
    list_display = ("preview", "caption", "order", "is_published")
    list_display_links = ("preview", "caption")
    list_editable = ("order", "is_published")

    @admin.display(description=_("image"))
    def preview(self, obj):
        return thumb(obj.image)


@admin.register(FAQ)
class FAQAdmin(ModelAdmin, TabbedTranslationAdmin):
    list_display = ("question", "order", "is_active")
    list_editable = ("order", "is_active")


class StudentResultInline(StackedInline, TranslationStackedInline):
    model = StudentResult
    extra = 0
    fields = (("kind", "date"), "title", "result", "image")


class StudentUniversityInline(StackedInline, TranslationStackedInline):
    model = StudentUniversity
    extra = 0
    fields = ("name", "country")


class StudentExamInline(StackedInline, TranslationStackedInline):
    model = StudentExam
    extra = 0
    fields = (("exam", "date"), "other_name", "plan", "score")


@admin.register(Student)
class StudentAdmin(ModelAdmin, TabbedTranslationAdmin):
    list_display = ("preview", "full_name", "grade", "is_graduate", "graduation_year", "is_public", "updated_at")
    list_display_links = ("preview", "full_name")
    list_editable = ("is_public",)
    list_filter = ("grade", "is_graduate", "graduation_year", "is_public")
    search_fields = ("full_name_uz", "full_name_ru", "full_name_en", "grade")
    fieldsets = (
        (None, {"fields": ("full_name", "grade", "photo")}),
        (_("Graduate"), {"fields": ("is_graduate", "graduation_year")}),
        (_("Publication"), {"fields": ("is_public", "order")}),
    )
    inlines = [StudentResultInline, StudentUniversityInline, StudentExamInline]

    @admin.display(description=_("photo"))
    def preview(self, obj):
        return thumb(obj.photo, 48)


def export_csv(fields):
    @admin.action(description=_("Export selected to CSV (Excel)"))
    def action(modeladmin, request, queryset):
        meta = modeladmin.model._meta
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{meta.model_name}.csv"'
        response.write("﻿")  # BOM so Excel opens UTF-8 correctly
        writer = csv.writer(response, delimiter=";")
        writer.writerow([str(meta.get_field(f).verbose_name) for f in fields])
        for obj in queryset:
            row = []
            for f in fields:
                display = getattr(obj, f"get_{f}_display", None)
                value = display() if display else getattr(obj, f)
                if hasattr(value, "strftime"):
                    value = value.strftime("%d.%m.%Y %H:%M")
                row.append("" if value is None else str(value))
            writer.writerow(row)
        return response

    return action


@admin.action(description=_("Mark as done"))
def mark_done(modeladmin, request, queryset):
    queryset.update(status="done")


@admin.action(description=_("Mark as in progress"))
def mark_in_progress(modeladmin, request, queryset):
    queryset.update(status="in_progress")


@admin.register(AdmissionEnquiry)
class AdmissionEnquiryAdmin(ModelAdmin):
    list_display = ("parent_name", "phone", "email", "stage", "next_step", "status", "created_at")
    list_filter = ("status", "stage", "next_step", "created_at")
    list_editable = ("status",)
    search_fields = ("parent_name", "email", "phone", "message")
    readonly_fields = ("parent_name", "email", "phone", "stage", "next_step", "message", "consent",
                       "language", "created_at")
    fields = readonly_fields + ("status", "staff_notes")
    actions = [mark_in_progress, mark_done,
               export_csv(["created_at", "parent_name", "phone", "email", "stage", "next_step", "message", "status"])]

    def has_add_permission(self, request):
        return False


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ("name", "email", "subject", "status", "created_at")
    list_filter = ("status", "subject", "created_at")
    list_editable = ("status",)
    search_fields = ("name", "email", "message")
    readonly_fields = ("name", "email", "subject", "message", "consent", "language", "created_at")
    fields = readonly_fields + ("status",)
    actions = [mark_in_progress, mark_done,
               export_csv(["created_at", "name", "email", "subject", "message", "status"])]

    def has_add_permission(self, request):
        return False

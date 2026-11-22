from modeltranslation.translator import TranslationOptions, register

from .models import (
    FAQ, GalleryImage, LearningStage, NewsCategory, NewsPost, SiteSettings, Student, StudentExam,
    StudentResult, StudentUniversity, Teacher,
)


@register(SiteSettings)
class SiteSettingsTR(TranslationOptions):
    fields = ("tagline", "address", "working_hours")


@register(LearningStage)
class LearningStageTR(TranslationOptions):
    fields = ("title", "tagline", "summary", "headline", "description", "highlights")


@register(Teacher)
class TeacherTR(TranslationOptions):
    fields = ("name", "subject", "bio")


@register(NewsCategory)
class NewsCategoryTR(TranslationOptions):
    fields = ("name",)


@register(NewsPost)
class NewsPostTR(TranslationOptions):
    fields = ("title", "excerpt", "body")


@register(GalleryImage)
class GalleryImageTR(TranslationOptions):
    fields = ("caption",)


@register(FAQ)
class FAQTR(TranslationOptions):
    fields = ("question", "answer")


@register(Student)
class StudentTR(TranslationOptions):
    fields = ("full_name",)


@register(StudentResult)
class StudentResultTR(TranslationOptions):
    fields = ("title", "result")


@register(StudentUniversity)
class StudentUniversityTR(TranslationOptions):
    fields = ("name", "country")


@register(StudentExam)
class StudentExamTR(TranslationOptions):
    fields = ("other_name", "plan")

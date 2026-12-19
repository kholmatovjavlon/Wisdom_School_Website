from django.urls import path
from django.utils.translation import gettext_lazy as _

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path(_("about/"), views.about, name="about"),
    path(_("academics/"), views.academics, name="academics"),
    path(_("admissions/"), views.admissions, name="admissions"),
    path(_("faculty/"), views.faculty, name="faculty"),
    path(_("news/"), views.news_list, name="news_list"),
    path(_("news/<slug:slug>/"), views.news_detail, name="news_detail"),
    path(_("gallery/"), views.gallery, name="gallery"),
    path(_("contact/"), views.contact, name="contact"),
    path(_("students/"), views.student_list, name="student_list"),
    path(_("students/<int:pk>/"), views.student_detail, name="student_detail"),
    path(_("students/graduates/"), views.student_graduates, name="student_graduates"),
    path(_("students/class/<str:grade>/"), views.student_class, name="student_class"),
    path(_("privacy/"), views.privacy, name="privacy"),
]

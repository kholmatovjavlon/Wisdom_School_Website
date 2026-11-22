"""Django settings for the Wisdom School website.

All environment-specific values are read from environment variables or a
`.env` file in the project root (see `.env.example`).
"""
import os
from pathlib import Path

from django.templatetags.static import static
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def env_bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


def env_list(name, default=""):
    return [item.strip() for item in os.environ.get(name, default).split(",") if item.strip()]


DEBUG = env_bool("DJANGO_DEBUG", False)
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if DEBUG:
        SECRET_KEY = "dev-only-insecure-key"
    else:
        raise RuntimeError("Set DJANGO_SECRET_KEY in the environment or .env file.")

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
CSRF_TRUSTED_ORIGINS = env_list("DJANGO_CSRF_TRUSTED_ORIGINS", "")

INSTALLED_APPS = [
    "unfold",  # admin theme, must come before django.contrib.admin
    "modeltranslation",  # must come before django.contrib.admin
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "school",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "school.middleware.AdminLanguageMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.template.context_processors.i18n",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "school.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# --- Database -------------------------------------------------------------
# DB_ENGINE=sqlite (default) or DB_ENGINE=mysql (cPanel MySQL / MariaDB).
DB_ENGINE = os.environ.get("DB_ENGINE", "sqlite").lower()
if DB_ENGINE == "mysql":
    import pymysql

    pymysql.install_as_MySQLdb()
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.mysql",
            "NAME": os.environ["DB_NAME"],
            "USER": os.environ["DB_USER"],
            "PASSWORD": os.environ.get("DB_PASSWORD", ""),
            "HOST": os.environ.get("DB_HOST", "localhost"),
            "PORT": os.environ.get("DB_PORT", "3306"),
            "OPTIONS": {"charset": "utf8mb4", "init_command": "SET sql_mode='STRICT_TRANS_TABLES'"},
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": os.environ.get("SQLITE_PATH", str(BASE_DIR / "db.sqlite3")),
        }
    }

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# --- Languages ------------------------------------------------------------
LANGUAGE_CODE = "uz"
LANGUAGES = [
    ("uz", _("O‘zbekcha")),
    ("ru", _("Русский")),
    ("en", _("English")),
]
MODELTRANSLATION_DEFAULT_LANGUAGE = "uz"
MODELTRANSLATION_FALLBACK_LANGUAGES = ("uz", "ru", "en")
LOCALE_PATHS = [BASE_DIR / "locale"]
TIME_ZONE = "Asia/Tashkent"
USE_I18N = True
USE_TZ = True

# --- Static & media -------------------------------------------------------
STATIC_URL = "/static/"
STATIC_ROOT = Path(os.environ.get("STATIC_ROOT", BASE_DIR / "staticfiles"))
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.environ.get("MEDIA_ROOT", BASE_DIR / "media"))
# Serve uploaded media through Django when the web server is not configured to
# serve MEDIA_ROOT directly (typical for a cPanel Passenger app).
SERVE_MEDIA = env_bool("DJANGO_SERVE_MEDIA", True)

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
            if DEBUG
            else "whitenoise.storage.CompressedManifestStaticFilesStorage"
        )
    },
}

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

# --- Email (admissions notifications) -------------------------------------
ADMISSIONS_NOTIFY_EMAILS = env_list("ADMISSIONS_NOTIFY_EMAILS", "")
EMAIL_HOST = os.environ.get("EMAIL_HOST", "")
EMAIL_PORT = int(os.environ.get("EMAIL_PORT", "465"))
EMAIL_HOST_USER = os.environ.get("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_SSL = env_bool("EMAIL_USE_SSL", True)
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER or "noreply@wisdomschool.uz")
EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
    if EMAIL_HOST
    else "django.core.mail.backends.console.EmailBackend"
)

# --- Security (production) ------------------------------------------------
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env_bool("DJANGO_SSL_REDIRECT", False)
    SESSION_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", True)
    CSRF_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", True)
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": os.environ.get("DJANGO_LOG_LEVEL", "WARNING")},
}

# --- Admin (django-unfold theme) ------------------------------------------
# Language the admin opens in until the user picks another one in its header.
ADMIN_DEFAULT_LANGUAGE = "ru"


def _admin_link(title, icon, model, permission=None):
    app, name = model.split(".")
    return {"title": title, "icon": icon, "link": reverse_lazy(f"admin:{app}_{name}_changelist"),
            "permission": permission or f"school.permissions.view_{name}"}


UNFOLD = {
    "SITE_TITLE": "Wisdom School",
    "SITE_HEADER": "Wisdom School",
    "SITE_SUBHEADER": _("Site management"),
    "SITE_URL": "/",
    "SITE_SYMBOL": "school",
    "SITE_ICON": lambda request: static("img/crest.png"),
    "SITE_FAVICONS": [{"rel": "icon", "sizes": "64x64", "type": "image/png",
                       "href": lambda request: static("img/favicon.png")}],
    "SHOW_LANGUAGES": True,
    "DASHBOARD_CALLBACK": "school.dashboard.dashboard_callback",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "STYLES": [lambda request: static("css/admin.css")],
    "SCRIPTS": [lambda request: static("js/admin.js")],
    "COLORS": {
        "base": {
            "50": "#fbf8f3", "100": "#f5efe6", "200": "#e9dfd1", "300": "#d6c7b4", "400": "#a8968a",
            "500": "#7d6b64", "600": "#5f4f4a", "700": "#4a3c38", "800": "#33282a", "900": "#241b1c",
            "950": "#170f10",
        },
        "primary": {
            "50": "#fbf3f3", "100": "#f6e4e4", "200": "#eecaca", "300": "#e0a3a4", "400": "#cc7072",
            "500": "#b4494c", "600": "#9a3236", "700": "#7a1f24", "800": "#66191e", "900": "#551a1d",
            "950": "#2f0a0c",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {
                "title": _("Requests"),
                "separator": True,
                "items": [
                    _admin_link(_("Admissions enquiries"), "assignment_ind", "school.admissionenquiry"),
                    _admin_link(_("Contact messages"), "mail", "school.contactmessage"),
                ],
            },
            {
                "title": _("Students"),
                "separator": True,
                "items": [
                    _admin_link(_("Student cards"), "badge", "school.student"),
                ],
            },
            {
                "title": _("Site content"),
                "separator": True,
                "items": [
                    _admin_link(_("News"), "newspaper", "school.newspost"),
                    _admin_link(_("News categories"), "label", "school.newscategory"),
                    _admin_link(_("Teachers"), "co_present", "school.teacher"),
                    _admin_link(_("Learning stages"), "stairs", "school.learningstage"),
                    _admin_link(_("Gallery"), "photo_library", "school.galleryimage"),
                    _admin_link(_("FAQ"), "quiz", "school.faq"),
                ],
            },
            {
                "title": _("Settings"),
                "separator": True,
                "items": [
                    _admin_link(_("Contacts and social networks"), "settings", "school.sitesettings"),
                    _admin_link(_("Staff and access"), "manage_accounts", "school.staff",
                                "school.permissions.is_admin"),
                ],
            },
        ],
    },
}
LOGIN_REDIRECT_URL = "/admin/"

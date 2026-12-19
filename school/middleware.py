from django.conf import settings
from django.utils import translation


class AdminLanguageMiddleware:
    """Open the admin in ADMIN_DEFAULT_LANGUAGE unless the user picked a language.

    Without this the admin follows the browser language, which is often English.
    The language switcher in the admin header stores the choice in a cookie.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (request.path.startswith("/admin/")
                and settings.LANGUAGE_COOKIE_NAME not in request.COOKIES):
            lang = getattr(settings, "ADMIN_DEFAULT_LANGUAGE", settings.LANGUAGE_CODE)
            translation.activate(lang)
            request.LANGUAGE_CODE = lang
        return self.get_response(request)

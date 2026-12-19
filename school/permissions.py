"""Permission callbacks for the admin sidebar (referenced by dotted path in settings).

Kept free of model imports so settings can point at them.
"""

MODELS = ["admissionenquiry", "contactmessage", "student", "newspost", "newscategory", "teacher",
          "galleryimage", "faq", "learningstage", "sitesettings"]


def _make(model):
    def check(request):
        return request.user.has_perm(f"school.view_{model}")
    check.__name__ = f"view_{model}"
    return check


for _model in MODELS:
    globals()[f"view_{_model}"] = _make(_model)


def is_admin(request):
    return request.user.is_superuser

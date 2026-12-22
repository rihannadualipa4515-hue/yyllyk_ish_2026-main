import os

from django.core.exceptions import ImproperlyConfigured

from .settings import *  # noqa: F403


DEBUG = False
MIDDLEWARE.insert(1, "whitenoise.middleware.WhiteNoiseMiddleware")
STORAGES["staticfiles"] = {
    "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
}
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if len(SECRET_KEY) < 50:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY must be configured with at least 50 characters."
    )

if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:  # noqa: F405
    raise ImproperlyConfigured(
        "Set DJANGO_ALLOWED_HOSTS to explicit production host names."
    )

SECURE_SSL_REDIRECT = os.environ.get(
    "DJANGO_SECURE_SSL_REDIRECT", "1"
).strip().lower() in {"1", "true", "yes"}
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", "0"))
SECURE_HSTS_INCLUDE_SUBDOMAINS = os.environ.get(
    "DJANGO_HSTS_INCLUDE_SUBDOMAINS", "0"
).strip().lower() in {"1", "true", "yes"}
SECURE_HSTS_PRELOAD = os.environ.get(
    "DJANGO_HSTS_PRELOAD", "0"
).strip().lower() in {"1", "true", "yes"}
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

if os.environ.get("DJANGO_TRUST_PROXY_SSL_HEADER", "0").strip().lower() in {
    "1",
    "true",
    "yes",
}:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    TRUST_PROXY_HEADERS = True
else:
    TRUST_PROXY_HEADERS = False

for origin in CSRF_TRUSTED_ORIGINS:  # noqa: F405
    if not origin.startswith("https://"):
        raise ImproperlyConfigured(
            "Production DJANGO_CSRF_TRUSTED_ORIGINS must contain HTTPS origins."
        )

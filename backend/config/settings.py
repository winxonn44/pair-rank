"""Settings come from the environment, so no secret ever lives in the repo.

DEBUG=1 turns on development defaults that match docker-compose.yml. With DEBUG
off, SECRET_KEY and DATABASE_URL are required and startup fails without them.
"""

import os
import re
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, unquote, urlsplit

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.environ.get("DEBUG", "0") == "1"

_DEV_SECRET_KEY = "dev-only-not-a-secret"
_DEV_DATABASE_URL = "postgres://pairrank:pairrank@127.0.0.1:5432/pairrank"


def _required(name: str, dev_default: str) -> str:
    value = os.environ.get(name)
    if value:
        return value
    if DEBUG:
        return dev_default
    raise ImproperlyConfigured(f"{name} must be set when DEBUG is off")


def parse_database_url(url: str) -> dict[str, Any]:
    """Turn postgres://user:password@host:port/name?sslmode=require into a Django entry."""
    parts = urlsplit(url)
    if parts.scheme not in ("postgres", "postgresql"):
        raise ImproperlyConfigured(f"DATABASE_URL must be Postgres, got {parts.scheme!r}")
    return {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": parts.path.lstrip("/"),
        "USER": unquote(parts.username or ""),
        "PASSWORD": unquote(parts.password or ""),
        "HOST": parts.hostname or "",
        "PORT": str(parts.port or ""),
        "OPTIONS": dict(parse_qsl(parts.query)),
    }


SECRET_KEY = _required("SECRET_KEY", _DEV_SECRET_KEY)
ALLOWED_HOSTS = [h for h in os.environ.get("ALLOWED_HOSTS", "").split(",") if h]
# Render sets this to the service's onrender.com name.
if render_host := os.environ.get("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(render_host)
CSRF_TRUSTED_ORIGINS = [
    f"https://{h}" for h in ALLOWED_HOSTS if h not in ("localhost", "127.0.0.1")
]

if not DEBUG:
    # Render ends TLS at its proxy and forwards plain HTTP with this header.
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = os.environ.get("SECURE_SSL_REDIRECT", "1") == "1"
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = int(os.environ.get("SECURE_HSTS_SECONDS", "86400"))
# HSTS for subdomains and the preload list are decisions for whoever owns the parent
# domain (onrender.com here), not for one app on it.
SILENCED_SYSTEM_CHECKS = ["security.W005", "security.W021"]

INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "rest_framework",
    "ranking",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

DATABASES = {"default": parse_database_url(_required("DATABASE_URL", _DEV_DATABASE_URL))}

# The Angular build, served from the site root so the API and page share one origin.
FRONTEND_DIST = BASE_DIR.parent / "frontend" / "dist" / "frontend" / "browser"
WHITENOISE_ROOT = str(FRONTEND_DIST) if FRONTEND_DIST.is_dir() else None
WHITENOISE_INDEX_FILE = True


def _is_hashed_build_file(path: str, url: str) -> bool:
    """Angular names built files like main-ILQ2HRKX.js, so they can be cached forever."""
    return re.search(r"-[A-Z0-9]{8}\.\w+$", url) is not None


WHITENOISE_IMMUTABLE_FILE_TEST = _is_hashed_build_file


def _frontend_headers(headers: Any, path: str, url: str) -> None:
    """WhiteNoise answers before the clickjacking middleware runs, so set the header here too."""
    headers["X-Frame-Options"] = "DENY"


WHITENOISE_ADD_HEADERS_FUNCTION = _frontend_headers

# Which placement strategy the app runs (see docs/DECISIONS.md for why this one).
PAIRRANK_DEFAULT_STRATEGY = "bisection"

# Per IP address. An empty value turns throttling off, for local simulated traffic.
API_THROTTLE_RATE = os.environ.get("API_THROTTLE_RATE", "240/min") or None

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_THROTTLE_CLASSES": ["ranking.throttling.IPRateThrottle"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    # How many proxies append to X-Forwarded-For, so throttling sees the client's address.
    "NUM_PROXIES": int(n) if (n := os.environ.get("API_NUM_PROXIES")) else None,
    "TEST_REQUEST_DEFAULT_FORMAT": "json",
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = False
USE_TZ = True

# Errors go to stdout, where the host's log viewer can see them.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
}

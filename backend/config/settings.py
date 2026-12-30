import os
import secrets
from configparser import ConfigParser
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

import dj_database_url
from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
if os.getenv("DJANGO_ENV", "development") == "development":
    load_dotenv(BASE_DIR / ".env", override=False)
ENV = os.getenv("DJANGO_ENV", "development")
if ENV not in {"development", "production"}:
    raise ImproperlyConfigured("Set DJANGO_ENV to development or production")
PRODUCTION = ENV == "production"
CODE_EXECUTION_ENABLED = os.getenv("CODE_EXECUTION_ENABLED", "0" if PRODUCTION else "1").strip() == "1"
DEBUG = not PRODUCTION and os.getenv("DJANGO_DEBUG", "0").lower() in {"1", "true"}


def configured(name, default=None):
    value = os.getenv(name, "").strip() or default
    if not value or not value.strip():
        raise ImproperlyConfigured(f"Missing {name}")
    return value.strip()


def origins(name):
    values = [v.strip().rstrip("/") for v in configured(name, WEB_URL).split(",")]
    for value in values:
        url = urlsplit(value)
        if (not url.hostname or "*" in value or url.username is not None
                or url.scheme not in ({"https"} if PRODUCTION else {"http", "https"})
                or url.path or url.query or url.fragment):
            raise ImproperlyConfigured(f"Invalid origin in {name}")
    return values


if PRODUCTION:
    if len(configured("DJANGO_SECRET_KEY")) < 50:
        raise ImproperlyConfigured("Use a strong DJANGO_SECRET_KEY of at least 50 characters")
    configured("OTP_SECRET")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    keyfile = BASE_DIR / ".secret"
    if not keyfile.exists():
        keyfile.write_text(secrets.token_urlsafe(64))
    SECRET_KEY = keyfile.read_text().strip()

if PRODUCTION:
    render_origin = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
    API_URL = configured("API_URL", render_origin + "/api" if render_origin else None).rstrip("/")
    WEB_URL = configured("WEB_URL", API_URL.removesuffix("/api")).rstrip("/")
    hosts = configured("ALLOWED_HOSTS", os.getenv("RENDER_EXTERNAL_HOSTNAME", "").strip())
else:
    API_URL = configured("API_URL", "http://127.0.0.1:8000/api").rstrip("/")
    WEB_URL = configured("WEB_URL", "http://localhost:8080").rstrip("/")
    hosts = configured("ALLOWED_HOSTS", "localhost,127.0.0.1")
ALLOWED_HOSTS = [h.strip() for h in hosts.split(",")]
if any(not h or "*" in h or h.startswith(".") for h in ALLOWED_HOSTS):
    raise ImproperlyConfigured("Specify exact ALLOWED_HOSTS")
CORS_ALLOWED_ORIGINS = origins("CORS_ALLOWED_ORIGINS")
CSRF_TRUSTED_ORIGINS = origins("CSRF_TRUSTED_ORIGINS")
if PRODUCTION and (WEB_URL not in CORS_ALLOWED_ORIGINS or not API_URL.startswith("https://")
                   or urlsplit(API_URL).hostname not in ALLOWED_HOSTS or urlsplit(API_URL).path != "/api"
                   or urlsplit(API_URL).username is not None or urlsplit(API_URL).query or urlsplit(API_URL).fragment):
    raise ImproperlyConfigured("Check WEB_URL, API_URL and allowed hosts/origins")
ROOT_URLCONF = "config.urls"
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "django.contrib.auth", "django.contrib.contenttypes",
    "corsheaders", "rest_framework", "api",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
if PRODUCTION:
    STORAGES = {
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
    }
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("PGDATABASE", "AlgoSys"),
        "USER": os.getenv("PGUSER", "postgres"),
        "HOST": os.getenv("PGHOST", "localhost"),
        "PORT": os.getenv("PGPORT", "5432"),
        # libpq reads the user's password file or PGPASSWORD.
        "OPTIONS": {"connect_timeout": 5},
    }
}
if PRODUCTION or os.getenv("DATABASE_URL"):
    db = dj_database_url.parse(configured("DATABASE_URL"), conn_max_age=0)
    if db["ENGINE"] != "django.db.backends.postgresql":
        raise ImproperlyConfigured("Expected PostgreSQL DATABASE_URL")
    if PRODUCTION:
        options = db.setdefault("OPTIONS", {})
        if options.get("sslmode") not in {"verify-ca", "verify-full"}:
            options["sslmode"] = "require"
        options.update(connect_timeout=5, prepare_threshold=None)
        db["DISABLE_SERVER_SIDE_CURSORS"] = True
    elif db["HOST"] not in {"localhost", "127.0.0.1", "::1"}:
        raise ImproperlyConfigured("Development DATABASE_URL must be local")
    DATABASES["default"] = db

AUTH_USER_MODEL = "api.User"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["api.jwt.VersionedAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_THROTTLE_CLASSES": ["rest_framework.throttling.ScopedRateThrottle"],
    "DEFAULT_THROTTLE_RATES": {"signup": "10/hour", "login": "20/min", "ai": "20/min", "mentor_history": "60/min", "activity_edit": "120/min"},
}
SIMPLE_JWT = {"ACCESS_TOKEN_LIFETIME": timedelta(hours=1),
              "TOKEN_REFRESH_SERIALIZER": "api.jwt.VersionedRefresh"}
EMAIL_PROVIDER = os.getenv("EMAIL_PROVIDER", "brevo" if PRODUCTION else "smtp")
MEDIA_STORAGE_PROVIDER = os.getenv("MEDIA_STORAGE_PROVIDER", "neon" if PRODUCTION else "local")
if EMAIL_PROVIDER not in {"smtp", "brevo"} or MEDIA_STORAGE_PROVIDER not in {"local", "neon"}:
    raise ImproperlyConfigured("Invalid email or media provider")
OTP_TTL_MINUTES = int(os.getenv("OTP_TTL_MINUTES", "10"))
if not 1 <= OTP_TTL_MINUTES <= 15:
    raise ImproperlyConfigured("OTP_TTL_MINUTES must be between 1 and 15")
BREVO_API_KEY = os.getenv("BREVO_API_KEY")
BREVO_SENDER_EMAIL = os.getenv("BREVO_SENDER_EMAIL")
BREVO_SENDER_NAME = os.getenv("BREVO_SENDER_NAME")
if EMAIL_PROVIDER == "brevo":
    for name in ("BREVO_API_KEY", "BREVO_SENDER_EMAIL", "BREVO_SENDER_NAME"):
        configured(name)
for name in ("AWS_ENDPOINT_URL_S3", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION", "AWS_STORAGE_BUCKET_NAME"):
    globals()[name] = configured(name) if MEDIA_STORAGE_PROVIDER == "neon" else os.getenv(name)
if MEDIA_STORAGE_PROVIDER == "neon":
    endpoint = urlsplit(AWS_ENDPOINT_URL_S3)
    if (endpoint.scheme != "https" or not (endpoint.hostname or "").endswith(".neon.tech")
            or endpoint.username or endpoint.query or endpoint.fragment or endpoint.path.strip("/")
            or AWS_STORAGE_BUCKET_NAME != "algosys-media"):
        raise ImproperlyConfigured("Invalid Neon media endpoint or bucket")
    STORAGES = {
        "default": {"BACKEND": "api.media.NeonStorage"},
        "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
                        if PRODUCTION else "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }

gmail = ConfigParser(interpolation=None)
if not PRODUCTION:
    gmail.read(BASE_DIR / "gmail.ini", encoding="utf-8-sig")
sender = gmail.get("gmail", "email", fallback="").strip()
app_password = gmail.get("gmail", "app_password", fallback="").replace(" ", "")
EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com" if sender or app_password else "")
EMAIL_BACKEND = "api.brevo.BrevoBackend" if EMAIL_PROVIDER == "brevo" else "django.core.mail.backends.smtp.EmailBackend"
EMAIL_PORT = int(os.getenv("EMAIL_PORT", "587"))
EMAIL_USE_SSL = os.getenv("EMAIL_USE_SSL", "0") == "1"
EMAIL_USE_TLS = os.getenv("EMAIL_USE_TLS", "0" if EMAIL_USE_SSL else "1") == "1"
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", sender)
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", app_password)
del gmail, sender, app_password
EMAIL_TIMEOUT = 12
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER or "AlgoSys <noreply@localhost>")
OTP_SECRET = os.getenv("OTP_SECRET")
if not OTP_SECRET:
    otp_file = BASE_DIR / ".otp-key"
    try:
        with os.fdopen(os.open(otp_file, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w") as f:
            f.write(secrets.token_urlsafe(48))
    except FileExistsError:
        pass
    OTP_SECRET = otp_file.read_text().strip()
if len(OTP_SECRET) < 32 or OTP_SECRET == SECRET_KEY:
    raise ValueError("Configure an independent OTP_SECRET of at least 32 characters.")
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation." + name} for name in (
        "MinimumLengthValidator", "UserAttributeSimilarityValidator",
        "CommonPasswordValidator", "NumericPasswordValidator")
]
if PRODUCTION:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_HSTS_SECONDS = int(os.getenv("DJANGO_HSTS_SECONDS", "3600"))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = os.getenv("DJANGO_HSTS_SUBDOMAINS", "0") == "1"
    SECURE_HSTS_PRELOAD = os.getenv("DJANGO_HSTS_PRELOAD", "0") == "1"
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True

# Tutor budgets in estimated tokens, including the system prompt.
AI_CONTEXT_TOKENS = int(os.getenv("AI_CONTEXT_TOKENS", "16384"))
AI_INPUT_TOKENS = int(os.getenv("AI_INPUT_TOKENS", "8192"))
AI_OUTPUT_TOKENS = int(os.getenv("AI_OUTPUT_TOKENS", "8192"))

KNOWLEDGE_PROVIDER = os.getenv("KNOWLEDGE_PROVIDER", "keyword-only" if PRODUCTION else "local-e5")
if KNOWLEDGE_PROVIDER not in {"local-e5", "onnx-e5", "keyword-only"}:
    raise ImproperlyConfigured("Invalid KNOWLEDGE_PROVIDER")
KNOWLEDGE_SEMANTIC = int(os.getenv("KNOWLEDGE_SEMANTIC","10"))
KNOWLEDGE_KEYWORD = int(os.getenv("KNOWLEDGE_KEYWORD","10"))
KNOWLEDGE_RESULTS = int(os.getenv("KNOWLEDGE_RESULTS","5"))
KNOWLEDGE_TOKENS = int(os.getenv("KNOWLEDGE_TOKENS","2000"))

MEDIA_ROOT = Path(os.getenv("PROFILE_MEDIA_ROOT", BASE_DIR / "private-media"))
if MEDIA_ROOT.resolve().is_relative_to(STATIC_ROOT.resolve()):
    raise ImproperlyConfigured("Private media cannot be stored under STATIC_ROOT")
PROFILE_SKILL_LIMIT = 24

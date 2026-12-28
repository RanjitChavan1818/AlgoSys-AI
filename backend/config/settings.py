import os
import secrets
from configparser import ConfigParser
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=False)
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    keyfile = BASE_DIR / ".secret"
    if not keyfile.exists():
        keyfile.write_text(secrets.token_urlsafe(64))
    SECRET_KEY = keyfile.read_text().strip()

WEB_URL = os.getenv("WEB_URL", "http://localhost:8080").rstrip("/")
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000/api").rstrip("/")
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
CORS_ALLOWED_ORIGINS = [WEB_URL]
ROOT_URLCONF = "config.urls"
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "django.contrib.auth", "django.contrib.contenttypes",
    "corsheaders", "rest_framework", "api",
]
MIDDLEWARE = [
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
STATIC_URL = "/static/"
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
gmail = ConfigParser(interpolation=None)
gmail.read(BASE_DIR / "gmail.ini", encoding="utf-8-sig")
sender = gmail.get("gmail", "email", fallback="").strip()
app_password = gmail.get("gmail", "app_password", fallback="").replace(" ", "")
EMAIL_HOST = os.getenv("EMAIL_HOST", "smtp.gmail.com" if sender or app_password else "")
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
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
if WEB_URL.startswith("https://"):
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True

# Tutor budgets in estimated tokens, including the system prompt.
AI_CONTEXT_TOKENS = int(os.getenv("AI_CONTEXT_TOKENS", "16384"))
AI_INPUT_TOKENS = int(os.getenv("AI_INPUT_TOKENS", "8192"))
AI_OUTPUT_TOKENS = int(os.getenv("AI_OUTPUT_TOKENS", "8192"))

KNOWLEDGE_PROVIDER = os.getenv("KNOWLEDGE_PROVIDER","local-e5")
KNOWLEDGE_SEMANTIC = int(os.getenv("KNOWLEDGE_SEMANTIC","10"))
KNOWLEDGE_KEYWORD = int(os.getenv("KNOWLEDGE_KEYWORD","10"))
KNOWLEDGE_RESULTS = int(os.getenv("KNOWLEDGE_RESULTS","5"))
KNOWLEDGE_TOKENS = int(os.getenv("KNOWLEDGE_TOKENS","2000"))

MEDIA_ROOT = Path(os.getenv("PROFILE_MEDIA_ROOT", BASE_DIR / "private-media"))
PROFILE_SKILL_LIMIT = 24

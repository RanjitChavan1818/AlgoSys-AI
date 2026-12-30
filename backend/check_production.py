"""Run from backend/ with an unreachable database and no local dotenv files."""
import os
import secrets
import sys

os.environ.update(
    DJANGO_SETTINGS_MODULE="config.settings",
    DJANGO_ENV="production",
    DJANGO_DEBUG="1",
    EMAIL_PROVIDER="brevo", BREVO_API_KEY="offline", BREVO_SENDER_EMAIL="test@example.invalid",
    BREVO_SENDER_NAME="AlgoSys AI", MEDIA_STORAGE_PROVIDER="neon",
    AWS_ENDPOINT_URL_S3="https://offline.neon.tech", AWS_REGION="ap-southeast-1",
    AWS_STORAGE_BUCKET_NAME="algosys-media", AWS_ACCESS_KEY_ID="offline", AWS_SECRET_ACCESS_KEY="offline",
    DJANGO_SECRET_KEY=secrets.token_urlsafe(64),
    OTP_SECRET=secrets.token_urlsafe(48),
    DATABASE_URL="postgresql://127.0.0.1:1/check_only?sslmode=require",
    WEB_URL="https://web.example.invalid",
    API_URL="https://api.example.invalid/api",
    ALLOWED_HOSTS="api.example.invalid",
    CORS_ALLOWED_ORIGINS="https://web.example.invalid,https://preview.example.invalid",
    CSRF_TRUSTED_ORIGINS="https://web.example.invalid",
    DJANGO_HSTS_SECONDS="3600",
    DJANGO_HSTS_SUBDOMAINS="1",
    DJANGO_HSTS_PRELOAD="1",
)

render = "--render" in sys.argv
if render:
    os.environ.update(RENDER_EXTERNAL_HOSTNAME="api.example.invalid",
                      RENDER_EXTERNAL_URL="https://api.example.invalid/",
                      ALLOWED_HOSTS="", API_URL="", WEB_URL="  ",
                      CORS_ALLOWED_ORIGINS="", CSRF_TRUSTED_ORIGINS="",
                      CODE_EXECUTION_ENABLED="0")
else:
    os.environ.pop("CODE_EXECUTION_ENABLED", None)

import django
from django.conf import settings
from django.core.management import call_command
from django.test import Client
from django.templatetags.static import static

django.setup()
call_command("check", deploy=True, fail_level="WARNING")
call_command("collectstatic", interactive=False, verbosity=0)
assert not settings.DEBUG and not settings.CODE_EXECUTION_ENABLED
assert settings.ALLOWED_HOSTS == ["api.example.invalid"]
assert settings.API_URL == "https://api.example.invalid/api"
expected_web = "https://api.example.invalid" if render else "https://web.example.invalid"
assert settings.WEB_URL == expected_web
assert settings.CSRF_TRUSTED_ORIGINS == [expected_web]
assert settings.CORS_ALLOWED_ORIGINS == ([expected_web] if render else [expected_web, "https://preview.example.invalid"])
client = Client(HTTP_HOST="api.example.invalid")
assert client.get("/api/health/").status_code == 301
client.defaults["HTTP_X_FORWARDED_PROTO"] = "https"
origin = settings.CORS_ALLOWED_ORIGINS[-1]
response = client.get("/api/health/", HTTP_ORIGIN=origin)
assert response.json() == {"status": "ok", "service": "AlgoSys API"}
assert response["Access-Control-Allow-Origin"] == origin
assert "Access-Control-Allow-Origin" not in client.get("/api/health/", HTTP_ORIGIN="https://bad.invalid")
assert not {"torch", "sentence_transformers", "onnxruntime"}.intersection(sys.modules)
assert client.get(static("admin/css/base.css")).status_code == 200
assert client.get("/private-media/example.jpg").status_code == 404
from api import course
from api.models import User
from rest_framework.test import APIClient

api = APIClient(HTTP_HOST="api.example.invalid", HTTP_X_FORWARDED_PROTO="https")
api.force_authenticate(user=User(pk=1))
for action in ("run", "submit"):
    assert api.post(f"/api/problems/two-sum/{action}/", {}, format="json").status_code == 403
    assert course.execute(None, None, {"action": action}).status_code == 403
assert course.execute(None, None, {"action": "submit"}, final=True).status_code == 403
print("Production smoke checks passed")

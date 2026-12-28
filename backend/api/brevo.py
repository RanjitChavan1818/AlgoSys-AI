"""Transactional HTTPS transport. Never retry an ambiguous POST."""
import json
from http.client import HTTPSConnection
from uuid import uuid4

from django.conf import settings
from django.core.cache import cache
from django.core.mail.backends.base import BaseEmailBackend


class Rejected(Exception):
    pass


class Unconfirmed(Exception):
    pass


class BrevoBackend(BaseEmailBackend):
    def send_messages(self, email_messages):
        count = 0
        for message in email_messages:
            try:
                self.submit(message)
                count += 1
            except (Rejected, Unconfirmed):
                if not self.fail_silently:
                    raise
        return count

    def submit(self, message):
        if (not all((settings.BREVO_API_KEY, settings.BREVO_SENDER_EMAIL, settings.BREVO_SENDER_NAME))
                or not message.to or message.attachments or cache.get("brevo:limited")):
            raise Rejected()
        if not hasattr(message, "submission_id"):
            message.submission_id = str(uuid4())
        key = "brevo:submission:" + message.submission_id
        if not cache.add(key, "pending", timeout=1800):
            raise Unconfirmed()
        data = dict(sender=dict(email=settings.BREVO_SENDER_EMAIL, name=settings.BREVO_SENDER_NAME),
                    subject=message.subject, headers={"idempotencyKey": message.submission_id})
        for field in ("to", "cc", "bcc"):
            if addresses := getattr(message, field):
                data[field] = [{"email": address} for address in addresses]
        data["htmlContent" if message.content_subtype == "html" else "textContent"] = message.body
        for content, mime in getattr(message, "alternatives", ()):
            if mime == "text/html":
                data["htmlContent"] = content
        conn = HTTPSConnection("api.brevo.com", timeout=5)
        try:
            conn.connect()
            conn.sock.settimeout(10)
            conn.request("POST", "/v3/smtp/email", json.dumps(data).encode(), {
                "api-key": settings.BREVO_API_KEY, "Content-Type": "application/json", "Accept": "application/json"})
            response = conn.getresponse()
            if response.status == 429:
                delay = response.getheader("Retry-After") or "60"
                cache.set("brevo:limited", True, min(3600, max(1, int(delay))) if delay.isdecimal() else 60)
            if 400 <= response.status < 500 and response.status not in (408, 409):
                raise Rejected()
            if response.status != 201:
                raise Unconfirmed()
            identifier = json.loads(response.read(16384))["messageId"]
            if not isinstance(identifier, str) or not identifier:
                raise Unconfirmed()
            cache.set(key, identifier, timeout=1800)
            message.provider_message_id = identifier
        except Rejected:
            raise
        except Exception:
            raise Unconfirmed() from None
        finally:
            conn.close()

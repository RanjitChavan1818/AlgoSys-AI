import logging
from concurrent.futures import ThreadPoolExecutor
from email.utils import formataddr, parseaddr
from threading import BoundedSemaphore

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.db import close_old_connections, connections
from django.template.loader import render_to_string
from django.utils import timezone

from .brevo import Unconfirmed
from .models import OTPChallenge as Challenge

pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="auth-mail")
slots = BoundedSemaphore(32)
log = logging.getLogger(__name__)


def configured():
    if settings.EMAIL_BACKEND == "api.brevo.BrevoBackend":
        from django.core.cache import cache
        return not cache.get("brevo:limited")
    if not settings.EMAIL_BACKEND.endswith("smtp.EmailBackend"):
        return True
    return bool(settings.EMAIL_HOST and settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD
                and settings.EMAIL_USE_TLS != settings.EMAIL_USE_SSL)


def message(name, email, purpose, code=None, changed=None):
    if changed:
        subject = "Your AlgoSys AI password has been changed"
        title = "Password changed"
        intro = "Your password was updated on " + changed.strftime("%d %B %Y at %H:%M UTC") + "."
        note = ("If this was not you, secure your email account and use Forgot password "
                "on the AlgoSys AI login page immediately. Contact support if you need help.")
    elif purpose == Challenge.Purpose.CHANGE:
        subject = "Confirm your new email | AlgoSys AI"
        title = "Verify new email"
        intro = "Enter this code in your profile to confirm your new email address."
        note = "If you did not request this change, ignore this email."
    elif purpose == Challenge.Purpose.VERIFY:
        subject = "Verify your email address | AlgoSys AI"
        title = "Verify your email"
        intro = "Welcome to AlgoSys AI! Enter this code on the verification page to activate your account."
        note = "If you did not register, ignore this email. Your address will remain unverified."
    else:
        subject = "Your password reset code | AlgoSys AI"
        title = "Reset your password"
        intro = "We received a password recovery request. Enter this code to verify your identity."
        note = ("If you did not request this, ignore this email. Your password stays unchanged "
                "until the reset is completed.")
    minutes = settings.OTP_TTL_MINUTES
    warning = f"This code expires in {minutes} minute{'s' if minutes != 1 else ''} from request. Never share it with anyone, including support."
    tagline = "AlgoSys AI account security"
    greeting = "Hello," if settings.EMAIL_PROVIDER == "brevo" else "Hi " + (name.strip() or "there") + ","
    body = "\n\n".join(filter(None, [greeting, intro, code, warning if code else "", note, tagline]))
    sender = formataddr(("Algosys AI", parseaddr(settings.DEFAULT_FROM_EMAIL)[1]))
    mail = EmailMultiAlternatives(subject, body, sender, [email])
    html = render_to_string("api/security.html", dict(greeting=greeting, title=title, intro=intro,
                            code=code, warning=warning, note=note, tagline=tagline))
    mail.attach_alternative(html, "text/html")
    return mail


def deliver(challenge_id, *args):
    try:
        if challenge_id and not Challenge.objects.filter(
                pk=challenge_id, status="active", expires_at__gt=timezone.now()).exists():
            return
        mail = message(*args)
        if challenge_id:
            mail.submission_id = str(challenge_id)
        if mail.send() != 1:
            raise OSError()
    except Unconfirmed:
        # A timed-out POST may have succeeded. Preserve the valid code until expiry.
        log.warning("Account email acceptance unconfirmed. No retry attempted.")
    except Exception:
        log.warning("Account email delivery failed.")
        if challenge_id:
            Challenge.objects.filter(pk=challenge_id, status="active").update(status="failed", digest="")


def dispatch(challenge_id, *args):
    # Tests use the Django outbox in the same transaction. SMTP stays off the request path.
    if settings.EMAIL_BACKEND.endswith("locmem.EmailBackend"):
        deliver(challenge_id, *args)
        return

    def work():
        try:
            close_old_connections()
            deliver(challenge_id, *args)
        except Exception:
            log.error("Account mail worker unavailable.")
        finally:
            connections.close_all()
            slots.release()

    if slots.acquire(blocking=False):
        try:
            pool.submit(work)
            return
        except RuntimeError:
            slots.release()
    log.warning("Account email queue unavailable.")
    if challenge_id:
        Challenge.objects.filter(pk=challenge_id, status="active").update(status="failed", digest="")

"""Email challenges and single-use reset grants. Lock user before challenge on every mutation."""
import hmac
import secrets
from datetime import timedelta
from functools import partial

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import Throttled, APIException
from rest_framework.response import Response

from .models import User, OTPChallenge as Challenge, OTPWindow
from . import otp_mail

VERIFY, RESET = Challenge.Purpose.VERIFY, Challenge.Purpose.RESET
TTL = timedelta(minutes=settings.OTP_TTL_MINUTES)
PUBLIC = "If an account exists for this email address, check your inbox for a verification code."
INVALID = "Incorrect OTP. Check the six digits and try again."
DUPLICATE = "This email is already registered. Please log in or reset your password."
PENDING = "Email verification required. Log in with your original password to resume verification."
ERRORS = {
    "expired": "This code has expired. Request a new code.",
    "locked": "Too many incorrect attempts. Request a new code.",
    "superseded": "A newer code replaced this one. Use the latest email.",
    "consumed": "This code was already used. Sign in or start again.",
}


def digest(*parts):
    return hmac.new(settings.OTP_SECRET.encode(), "\0".join(map(str, parts)).encode(), "sha256").hexdigest()


def binding(user):
    return digest("account", user.pk, user.email, user.password, user.auth_version)


def proof(c, kind, value):
    return digest(kind, c.pk, c.purpose, c.user_id, c.email, c.account_binding, value)


def error(detail, status=400, **extra):
    return Response(dict(detail=detail, **extra), status=status)


class DeliveryUnavailable(APIException):
    status_code = 503
    default_detail = "Email delivery is unavailable. Please try again later."


def rate(request, action, email=None):
    # Persist separate sliding budgets across workers. Failed checks also spend the IP budget.
    limits = {"send": (30, 5), "verify": (90, 15), "reset": (40, 10), "status": (240, 90)}
    ip, account = limits[action]
    for scope, identifier, limit in (("ip", request.META.get("REMOTE_ADDR", ""), ip),
                                     ("email", email, account)):
        if identifier is None:
            continue
        with transaction.atomic():
            window, _ = OTPWindow.objects.select_for_update().get_or_create(
                key=digest("limit", action, scope, identifier))
            now = timezone.now().timestamp()
            events = [ts for ts in window.events if ts > now-3600]
            if len(events) >= limit:
                raise Throttled(wait=max(1, events[0]+3600-now))
            window.events = events+[now]
            window.save(update_fields=["events"])


def eligible(u, purpose):
    return u and ((purpose == VERIFY and u.pending and not u.is_active) or
                  (purpose == RESET and u.is_active and not u.pending and u.has_usable_password()))


def payload(c):
    now = timezone.now()
    return dict(detail=PUBLIC if c.purpose==RESET else "Email verification required. Check your inbox for the latest code.", challenge=str(c.id),
                expiresIn=max(0, round((c.expires_at-now).total_seconds())),
                resendIn=max(0, round((c.last_sent_at+timedelta(seconds=60)-now).total_seconds())))


@transaction.atomic
def issue(email, purpose, signup=None, previous=None, resume=False):
    # Serialize first requests even for absent addresses, with the same public cooldown.
    OTPWindow.objects.select_for_update().get_or_create(key=digest("issue", email))
    now = timezone.now()
    user = User.for_email(email).select_for_update().first()
    if purpose == VERIFY:
        if user and not eligible(user,VERIFY):
            return error(DUPLICATE,409,reason="registered")
        if not user and not signup:
            return error("Please register before verifying your email.")
        if signup and user and not check_password(signup["password"],user.password):
            return error(PENDING,409,reason="pending")
        if signup and not user:
            try:
                validate_password(signup["password"],User(email=email,first_name=signup["name"]))
            except ValidationError as exc:
                return error(" ".join(exc.messages))
    recent = Challenge.objects.filter(email=email, purpose=purpose).order_by("-created_at").first()
    if previous and (not recent or previous != recent.pk):
        return error(ERRORS["superseded"])
    if (purpose==VERIFY and (signup or resume) and user and recent and recent.user_id==user.pk
            and recent.account_binding==binding(user) and recent.status=="active" and recent.expires_at>now
            and (resume or recent.last_sent_at+timedelta(seconds=60)>now)):
        return Response(payload(recent),status=202)
    if not otp_mail.configured():
        raise DeliveryUnavailable()
    if recent and (purpose==RESET or recent.user_id) and recent.last_sent_at+timedelta(seconds=60)>now:
        return error("Please wait before requesting another code.", 429,
                     resendIn=max(1,payload(recent)["resendIn"]))
    if signup and not user:
        user = User.objects.create(email=email, username=secrets.token_hex(32),
                                   pending=True, is_active=False, password=make_password(signup["password"]),
                                   first_name=signup["name"])
    if not eligible(user,purpose):
        user = None
    if previous and (recent.status=="consumed" or recent.user_id != (user.pk if user else None) or
                     (user and recent.account_binding != binding(user))):
        return error("Please start a new request.")
    if purpose == VERIFY and not signup and not previous and not resume:
        return error("Please register or sign in to resume.")
    Challenge.objects.filter(email=email,purpose=purpose,status__in=["active","locked","failed","expired"]).update(
        status="superseded",digest="",signup_hash="",signup_name="")
    now = timezone.now()
    c = Challenge(user=user,email=email,purpose=purpose,last_sent_at=now,expires_at=now+TTL,
                  account_binding=binding(user) if user else "")
    code = f"{secrets.randbelow(1000000):06d}"
    c.digest = proof(c,"otp",code)
    c.save()
    # Decoys have identical public lifecycle and attempt counters but cannot authorize anything.
    if user:
        transaction.on_commit(partial(otp_mail.dispatch,c.pk,user.first_name,email,purpose,code))
    return Response(payload(c),status=202)


def locked(email, pk, purpose):
    user = User.for_email(email).select_for_update().first()
    c = Challenge.objects.select_for_update().filter(pk=pk,email=email,purpose=purpose).first()
    if not c or (c.user_id and (not user or user.pk!=c.user_id or c.account_binding!=binding(user))):
        return None,None
    return c,user if c.user_id else None


@transaction.atomic
def verify(email, pk, purpose, code):
    c,user = locked(email,pk,purpose)
    if not c:
        return error(INVALID)
    now = timezone.now()
    if purpose==VERIFY and not user:
        return error("This registration cannot be verified. Please log in or start again.")
    if purpose==VERIFY and c.status=="failed":
        return error("Email delivery failed. Request a new code after the cooldown.")
    if c.status in ("active","failed") and now>=c.expires_at:
        c.status="expired"
        c.digest=""
        c.save()
    if c.status not in ("active","failed"):
        return error(ERRORS[c.status])
    if not hmac.compare_digest(c.digest,proof(c,"otp",code)) or not eligible(user,purpose):
        c.attempts+=1
        if c.attempts>=5:
            c.status="locked"
            c.digest=""
        c.save()
        return error(ERRORS["locked"] if c.status=="locked" else INVALID)
    c.status="consumed"
    c.consumed_at=now
    c.digest=""
    if purpose==VERIFY:
        user.pending=False
        user.is_active=True
        user.save(update_fields=["pending","is_active"])
        c.signup_hash=c.signup_name=""
        result={"verified":True}
    else:
        Challenge.objects.filter(user=user,purpose=RESET).update(reset_digest="")
        token=secrets.token_urlsafe(48)
        c.reset_digest=proof(c,"reset",token)
        c.reset_expires=now+TTL
        result={"authorization":token,"expiresIn":int(TTL.total_seconds())}
    c.save()
    return Response(result)


@transaction.atomic
def reset(email,pk,token,password,confirm):
    c,user=locked(email,pk,RESET)
    now=timezone.now()
    if (not c or not eligible(user,RESET) or c.status!="consumed" or not c.reset_expires
            or now>=c.reset_expires or c.reset_used or not c.reset_digest
            or not hmac.compare_digest(c.reset_digest,proof(c,"reset",token))):
        return error("Reset authorization is invalid or expired. Request a new code.",403)
    if password!=confirm:
        return error("Passwords do not match.")
    try:
        validate_password(password,user)
    except ValidationError as exc:
        return error(" ".join(exc.messages))
    user.set_password(password)
    user.auth_version+=1
    user.save(update_fields=["password","auth_version"])
    Challenge.objects.filter(user=user,purpose=RESET,status="active").update(status="superseded",digest="")
    Challenge.objects.filter(user=user,purpose=RESET).update(reset_digest="")
    Challenge.objects.filter(pk=pk).update(reset_used=now)
    transaction.on_commit(partial(otp_mail.dispatch,None,user.first_name,email,RESET,None,now),robust=True)
    return Response({"changed":True})

from django.conf import settings
from django.contrib.auth.hashers import make_password, check_password
from django.shortcuts import redirect
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods
from rest_framework import serializers
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User, OTPChallenge
from . import otp


class Email(serializers.Serializer):
    email = serializers.EmailField(max_length=254)

    def validate_email(self, value):
        return value.strip().lower()


class Credentials(Email):
    password = serializers.CharField(trim_whitespace=False, max_length=1024)


class Signup(Credentials):
    name = serializers.CharField(min_length=2, max_length=60)
    password = serializers.RegexField(r"[0-9]", min_length=8, max_length=1024, trim_whitespace=False)


class Challenge(Email):
    challenge = serializers.UUIDField()


class Code(Challenge):
    code = serializers.RegexField(r"\A[0-9]{6}\Z",trim_whitespace=False)

    def validate_code(self, value):
        if not isinstance(self.initial_data.get("code"), str):
            raise serializers.ValidationError("Enter six digits.")
        return value


class Change(Challenge):
    authorization = serializers.CharField(max_length=128,trim_whitespace=False)
    password = serializers.RegexField(r"[0-9]",min_length=8,max_length=1024,trim_whitespace=False)
    confirm = serializers.CharField(max_length=1024,trim_whitespace=False)


class Public(APIView):
    authentication_classes = []
    permission_classes = []
    parser_classes = [JSONParser]

    def finalize_response(self,*args,**kwargs):
        response=super().finalize_response(*args,**kwargs)
        response["Cache-Control"]="no-store"
        return response


class Register(Public):
    throttle_scope = "signup"

    def post(self, request):
        identity = Email(data=request.data)
        identity.is_valid(raise_exception=True)
        email = identity.validated_data["email"]
        if User.for_email(email).exclude(pending=True,is_active=False).exists():
            return otp.error(otp.DUPLICATE,409,reason="registered")
        form = Signup(data=request.data)
        form.is_valid(raise_exception=True)
        data=form.validated_data
        email=data["email"]
        otp.rate(request,"send",email)
        return otp.issue(email,otp.VERIFY,signup=data)


@never_cache
@require_http_methods(["GET","POST"])
def verify(request,token):
    return redirect(settings.WEB_URL+"/verify-email")


class Login(Public):
    throttle_scope = "login"

    def post(self, request):
        form = Credentials(data=request.data)
        form.is_valid(raise_exception=True)
        data=form.validated_data
        email,password=data["email"],data["password"]
        user=User.for_email(email).first()
        if not user:
            make_password(password)
        elif user.pending and not user.is_active:
            if check_password(password,user.password):
                recent=OTPChallenge.objects.filter(user=user,email=email,purpose=otp.VERIFY).order_by("-created_at").first()
                if recent and recent.account_binding==otp.binding(user) and recent.status in ("active","expired","locked","failed"):
                    return Response(otp.payload(recent),status=202)
                otp.rate(request,"send",email)
                return otp.issue(email,otp.VERIFY,resume=True)
        elif user.check_password(password) and user.is_active and not user.pending:
            refresh=RefreshToken.for_user(user)
            refresh["version"]=user.auth_version
            return Response({"access":str(refresh.access_token),"refresh":str(refresh)})
        return otp.error("Invalid email or password.",401)


class Codes(Public):
    purpose=otp.VERIFY
    operation="verify"

    def post(self,request):
        schema={"send":Email,"resend":Challenge,"status":Challenge,"verify":Code,"reset":Change}[self.operation]
        form=schema(data=request.data)
        form.is_valid(raise_exception=True)
        data=form.validated_data
        email=data["email"]
        otp.rate(request,"send" if self.operation=="resend" else self.operation,email)
        pk=data.get("challenge")
        if self.operation=="status":
            # Recovery must not disclose whether a particular address received mail.
            delivery=OTPChallenge.objects.filter(status="failed")
            registration=OTPChallenge.objects.filter(pk=pk,email=email,purpose=otp.VERIFY)
            if registration.exists():
                return Response({"deliveryFailed":registration.filter(status="failed").exists()})
            failed=delivery.filter(purpose=otp.RESET,last_sent_at__gte=timezone.now()-otp.TTL).exists()
            return Response({"deliveryFailed":failed})
        if self.operation in ("send","resend"):
            return otp.issue(email,self.purpose,previous=pk)
        if self.operation=="reset":
            return otp.reset(email,pk,data["authorization"],data["password"],data["confirm"])
        return otp.verify(email,pk,self.purpose,data["code"])

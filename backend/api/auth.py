import re
import unicodedata
import uuid
from urllib.parse import urlsplit
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import User
from .account_views import Register, Login, verify, Codes

DOMAINS={"github":"github.com","linkedin":"linkedin.com","leetcode":"leetcode.com",
         "hackerrank":"hackerrank.com","codechef":"codechef.com","portfolio":None}
SECTIONS=("college","location","about","skills","socials","images","stats","activity","badges")


def username(user):
    if user.handle:
        return user.handle
    with transaction.atomic():
        row=User.objects.select_for_update().get(pk=user.pk)
        if not row.handle:
            value=row.username
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}",value) or value.isnumeric() or User.objects.filter(handle=value).exists():
                value=(slugify(row.first_name)[:28] or "learner")+"-"+uuid.uuid4().hex[:10]
            row.handle=value
            row.save(update_fields=["handle"])
        user.handle=row.handle
        return row.handle


def media_id(user,kind):
    field=getattr(user,kind)
    return uuid.uuid5(uuid.NAMESPACE_URL,field.name+str(user.framing.get(kind))).hex if field else ""


class Profile(serializers.ModelSerializer):
    name=serializers.CharField(source="first_name",min_length=2,max_length=60)
    bio=serializers.CharField(max_length=500,allow_blank=True)
    phone=serializers.RegexField(r"^\+?[0-9 ()-]{7,24}$",allow_blank=True)
    graduation=serializers.IntegerField(min_value=1900,max_value=timezone.localdate().year+15,allow_null=True)
    languages=serializers.ListField(child=serializers.CharField(max_length=40),max_length=settings.PROFILE_SKILL_LIMIT)
    skills=serializers.ListField(child=serializers.CharField(max_length=40),max_length=settings.PROFILE_SKILL_LIMIT)
    socials=serializers.DictField(child=serializers.URLField(max_length=400))
    sections=serializers.ListField(child=serializers.ChoiceField(SECTIONS),max_length=len(SECTIONS))

    class Meta:
        model=User
        fields=["name","college","year","bio","headline","location","degree","branch","graduation",
                "roll","phone","birthday","languages","skills","socials","sections","published"]

    def validate(self,data):
        if not isinstance(self.initial_data,dict) or set(self.initial_data)-set(self.fields):
            raise serializers.ValidationError("Only editable profile fields are permitted.")
        birthday=data.get("birthday")
        if birthday and (birthday.year<1900 or birthday>timezone.localdate()):
            raise serializers.ValidationError({"birthday":"Enter a valid past date."})
        if data.get("phone") and not 7<=len(re.sub(r"\D","",data["phone"]))<=15:
            raise serializers.ValidationError({"phone":"Enter 7 to 15 digits."})
        seen=set()
        for field in ("languages","skills"):
            for item in data.get(field,getattr(self.instance,field)):
                normalized=" ".join(unicodedata.normalize("NFKC",item).casefold().split())
                if not normalized or normalized in seen:
                    raise serializers.ValidationError({field:"Each skill must be unique."})
                seen.add(normalized)
        for k,url in data.get("socials",{}).items():
            parts=urlsplit(url)
            host=parts.hostname or ""
            expected=DOMAINS.get(k)
            try:
                parts.port
            except ValueError:
                raise serializers.ValidationError({"socials":"Invalid port."}) from None
            if (k not in DOMAINS or parts.scheme not in ("http","https") or parts.username is not None
                    or "\\" in url or (expected and host not in (expected,"www."+expected))):
                raise serializers.ValidationError({"socials":"Check the web address for "+k})
        return data


def level(user):
    from .learner_metrics import practice_xp
    return dict(level=1,xp=practice_xp(user),xpForNextLevel=0,xpCurrentLevelStart=0,title="Learner")


def profile(user):
    return dict(Profile(user).data,id=str(user.pk),username=username(user),email=user.email,
                joined=user.date_joined.date(),avatarUrl="" if user.avatar else user.avatar_url,
                avatar=media_id(user,"avatar"),cover=media_id(user,"cover"),framing=user.framing,**level(user))


class Me(APIView):
    def get(self,request):
        return Response(profile(request.user))

    @transaction.atomic
    def patch(self,request):
        user=User.objects.select_for_update().get(pk=request.user.pk)
        form=Profile(user,data=request.data,partial=True)
        form.is_valid(raise_exception=True)
        return Response(profile(form.save()))

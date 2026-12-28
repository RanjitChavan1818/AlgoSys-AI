"""Separate authenticated and explicitly published profile representations."""
from collections import Counter,defaultdict
from datetime import timedelta
from functools import partial
from io import BytesIO
import hmac
import secrets
import uuid
import re
import logging
from threading import BoundedSemaphore
from django.conf import settings
from rest_framework.exceptions import APIException
from .media import owned

from django.core.files.base import ContentFile
from django.db import transaction,IntegrityError
from django.http import Http404,HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from PIL import Image,ImageOps
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from . import auth,learner_metrics,otp,otp_mail
from .account_views import Email,Code
from .models import Lesson,User,OTPChallenge
from .views import catalog


def summary(user,sections,year=None):
    result={}
    today=timezone.localdate()
    start=today-timedelta(days=364)
    end=today
    if year:
        y=serializers.IntegerField(min_value=1900,max_value=today.year).run_validation(year)
        start=today.replace(year=y,month=1,day=1)
        end=min(today,today.replace(year=y,month=12,day=31))
    if not {"stats","activity","badges"}.intersection(sections):
        return result
    days=learner_metrics.calendar(user)
    best=run=0
    previous=seven=None
    for day in sorted(days):
        run=run+1 if previous and (day-previous).days==1 else 1
        if run==7 and not seven:
            seven=day
        best=max(best,run)
        previous=day
    streaks=dict(streak=learner_metrics.streak(days),longest=best,activeDays=len(days))
    if "activity" in sections:
        result["activity"]=dict(start=start,end=end,today=today,firstYear=min(days,default=today).year,
            days={d.isoformat():values for d,values in days.items() if start<=d<=end},**streaks)
    if not {"stats","badges"}.intersection(sections):
        return result
    modules=[t["id"] for t in catalog["topics"]]
    valid,_,scores,solved=learner_metrics.records(user,modules)
    done=set(user.lessonprogress_set.filter(completed=True).values_list("lesson_id",flat=True))
    groups=defaultdict(set)
    chapters=defaultdict(set)
    available=Counter(p["difficulty"].lower() for p in catalog["problems"])
    for pk,m,ch,tasks in Lesson.objects.filter(chapter__module__in=modules).values_list("pk","chapter__module","chapter_id","problems"):
        groups[m].add(pk)
        chapters[ch].add(pk)
        available.update((p.get("difficulty") or "").lower() for p in tasks)
    finished={k for k,ids in groups.items() if ids<=done}
    if "stats" in sections:
        result["stats"]=dict(solved=solved,available=available,completedModules=len(finished),modules=len(groups),
            completedTopics=sum(ids<=done for ids in chapters.values()),topics=len(chapters),
            accuracy=learner_metrics.accuracy(scores),**auth.level(user),**streaks)
    if "badges" in sections:
        perfect=any(r["score"]==100 and r["kind"] in ("ai_quiz","course_quiz") for r in scores)
        dates={}
        accepted=user.activity_set.filter(kind__in=["course_code","course_final_code","practice_judge"],data__accepted=True)
        seen=set()
        for kind,pk,k,when,sim in accepted.order_by("created").values_list("kind","data__lesson","key","created","data__simulated"):
            if kind=="practice_judge":
                pk="practice"
            if not sim and (pk,k) in valid and (pk,k) not in seen:
                seen.add((pk,k))
                dates[len(seen)]=timezone.localdate(when)
        if len(seen)!=len(valid):
            dates.clear()
        quiz_date=None
        if perfect:
            eligible={(r["kind"],r["key"]) for r in scores if r["score"]==100 and r["kind"] in ("course_quiz","ai_quiz")}
            for kind,key,when,sim in user.activity_set.filter(kind__in=["course_quiz","ai_quiz"],data__score=100).order_by("created").values_list("kind","key","created","data__simulated"):
                if not sim and (kind,key) in eligible:
                    quiz_date=timezone.localdate(when)
                    break
        completion_dates=dict(user.activity_set.filter(kind="course_lesson").values_list("key","created"))
        module_dates={}
        for m in finished:
            if all(str(pk) in completion_dates for pk in groups[m]):
                module_dates[m]=timezone.localdate(max(completion_dates[str(pk)] for pk in groups[m]))
        milestones=sorted(module_dates.values()) if len(module_dates)==len(finished) else []
        checks=[
            ("First Step","Solve your first coding problem",solved["total"],1,dates.get(1)),
            ("Consistent Learner","Learn for seven consecutive days",best,7,seven),
            ("Problem Solver","Solve 50 distinct problems",solved["total"],50,dates.get(50)),
            ("Century Coder","Solve 100 distinct problems",solved["total"],100,dates.get(100)),
            ("Quiz Master","Score 100% on a quiz",int(perfect),1,quiz_date),
            ("Array Expert","Complete every Arrays lesson",len(groups.get("arrays",set()) & done),len(groups.get("arrays",[])),module_dates.get("arrays")),
            ("DSA Explorer","Complete five modules",len(finished),5,milestones[4] if len(milestones)>=5 else None),
            ("DSA Champion","Complete all active modules",len(finished),len(groups),milestones[-1] if milestones and len(finished)==len(groups) else None)]
        result["badges"]=[dict(name=name,description=desc,value=min(n,total),total=total,earned=bool(total and n>=total),date=date)
                           for name,desc,n,total,date in checks]
    return result


class Summary(APIView):
    def get(self,request):
        return Response(summary(request.user,auth.SECTIONS,request.query_params.get("year")))


class PublicProfile(serializers.BaseSerializer):
    def to_representation(self,user):
        sections=set(user.sections)
        data=dict(username=user.handle,name=user.first_name,headline=user.headline,joined=user.date_joined.date())
        if "college" in sections:
            data.update(college=user.college,degree=user.degree,branch=user.branch,graduation=user.graduation,year=user.year)
        if "location" in sections:
            data["location"]=user.location
        if "about" in sections:
            data["bio"]=user.bio
        if "skills" in sections:
            data.update(skills=user.skills,languages=user.languages)
        if "socials" in sections:
            data["socials"]=user.socials
        if "images" in sections:
            data.update(avatar=auth.media_id(user,"avatar"),cover=auth.media_id(user,"cover"))
        data.update(summary(user,sections,self.context.get("year")))
        return data


def published(handle):
    return get_object_or_404(User,handle=handle,is_active=True,pending=False,published=True)


class Public(APIView):
    authentication_classes=[]
    permission_classes=[AllowAny]

    def get(self,request,handle):
        data=PublicProfile(published(handle),context={"year":request.query_params.get("year")}).data
        return Response(data,headers={"Cache-Control":"private, no-store"})


class Frame(serializers.Serializer):
    x=serializers.FloatField(min_value=0,max_value=100)
    y=serializers.FloatField(min_value=0,max_value=100)
    width=serializers.FloatField(min_value=.01,max_value=100)
    height=serializers.FloatField(min_value=.01,max_value=100)
    zoom=serializers.FloatField(min_value=1,max_value=4,default=1)

    def validate(self,v):
        import math
        if not all(math.isfinite(n) for n in v.values()) or v["x"]+v["width"]>100.01 or v["y"]+v["height"]>100.01:
            raise serializers.ValidationError("Invalid crop bounds.")
        return v


class MediaUnavailable(APIException):
    status_code = 503
    default_detail = "Image storage unavailable. Please try again later."


_image_slot = BoundedSemaphore(1)


def process(upload,kind):
    with _image_slot:
        return optimize(upload, kind)


def optimize(upload,kind):
    if not upload or upload.size>(5 if kind=="avatar" else 8)*1024*1024:
        raise serializers.ValidationError("Select a photo up to 5 MB or a cover up to 8 MB.")
    try:
        img=Image.open(upload,formats=["JPEG","PNG","WEBP"])
        if img.width*img.height>24000000 or max(img.size)>8192 or min(img.size)<96 or getattr(img,"is_animated",False):
            raise serializers.ValidationError("Use a still image between 96 and 8192 pixels, up to 24 MP.")
        img.draft("RGB", (1600, 1600))
        img.load()
        ImageOps.exif_transpose(img, in_place=True)
        # Local originals keep their legacy resolution for repositioning.
        bounds = (512, 512) if kind == "avatar" else (1600, 600)
        img.thumbnail(bounds if settings.MEDIA_STORAGE_PROVIDER == "neon" else (2400,2400),
                      Image.Resampling.LANCZOS)
        img=img.convert("RGB")
        img.info.clear()
        out=BytesIO()
        img.save(out,"WEBP",quality=84)
        return out.getvalue(),img.size
    except (OSError,ValueError,Image.DecompressionBombError,SyntaxError,EOFError):
        raise serializers.ValidationError("Use a valid JPEG, PNG or WebP image.") from None


def box(frame,size):
    x,y,w,h=[frame[k] for k in ("x","y","width","height")]
    return tuple(round(p*n/100) for p,n in zip([x,y,x+w,y+h],size*2))


def permitted(user, kind):
    name = getattr(user, kind).name
    return owned(name, user.pk, kind) or (
        settings.MEDIA_STORAGE_PROVIDER == "local" and re.fullmatch(r"profiles/[0-9a-f]{32}\.webp", name)
    )


def deliver(user,kind,original=False):
    if kind not in ("avatar","cover") or not getattr(user,kind) or not permitted(user, kind):
        raise Http404
    try:
        with getattr(user,kind).open("rb") as f:
            if original:
                data=f.read()
            else:
                im=Image.open(f)
                im=im.crop(box(user.framing[kind],im.size))
                im.thumbnail((512,512) if kind=="avatar" else (1600,600),Image.Resampling.LANCZOS)
                out=BytesIO()
                im.save(out,"WEBP",quality=84)
                data=out.getvalue()
    except FileNotFoundError:
        raise Http404 from None
    except Exception:
        raise MediaUnavailable() from None
    return HttpResponse(data,content_type="image/webp",headers={"Cache-Control":"private, no-store","X-Content-Type-Options":"nosniff"})


class PublicImage(Public):
    def get(self,request,handle,kind):
        user=published(handle)
        if "images" not in user.sections:
            raise Http404
        return deliver(user,kind)


def cleanup(storage, name, uid, kind):
    legacy = settings.MEDIA_STORAGE_PROVIDER == "local" and re.fullmatch(r"profiles/[0-9a-f]{32}\.webp", name)
    if not legacy and not owned(name, uid, kind):
        return
    try:
        if not User.objects.filter(avatar=name).exists() and not User.objects.filter(cover=name).exists():
            storage.delete(name)
    except Exception:
        logging.getLogger(__name__).warning("Unreferenced image cleanup deferred. Review private storage.")


class Picture(APIView):
    def get(self,request,kind):
        return deliver(request.user,kind,request.query_params.get("original")=="1")

    def change(self, request, kind):
        pending = []
        try:
            with transaction.atomic(durable=True):
                return self.update_picture(request, kind, pending)
        except Exception as exc:
            if pending:
                cleanup(*pending)
            if isinstance(exc, (APIException, Http404)):
                raise
            raise MediaUnavailable() from None

    def update_picture(self, request, kind, pending):
        if kind not in ("avatar","cover"):
            raise Http404
        user=User.objects.select_for_update().get(pk=request.user.pk)
        field=getattr(user,kind)
        old=field.name
        if request.method=="DELETE":
            setattr(user,kind,"")
            user.framing.pop(kind,None)
        else:
            upload=request.FILES.get("image")
            if upload:
                data,size=process(upload,kind)
            elif field and permitted(user,kind):
                with field.open("rb") as f:
                    size=Image.open(f).size
            else:
                raise serializers.ValidationError("Choose an image.")
            form=Frame(data=request.data)
            form.is_valid(raise_exception=True)
            frame=form.validated_data
            x,y,right,bottom=box(frame,size)
            if bottom-y<24 or abs((right-x)-(bottom-y)*(1 if kind=="avatar" else 4))>5:
                raise serializers.ValidationError("Use the required crop ratio or a larger image.")
            user.framing[kind]=frame
            if upload:
                prefix = "profile-images" if kind == "avatar" else "cover-images"
                key = f"{prefix}/{user.pk}/{uuid.uuid4().hex}.webp"
                pending.extend((field.storage, key, user.pk, kind))
                field.name = field.storage.save(key, ContentFile(data))
                pending[1] = field.name
        user.save(update_fields=[kind,"framing"])
        if old and old!=getattr(user,kind).name:
            transaction.on_commit(partial(cleanup,field.storage,old,user.pk,kind),robust=True)
        return Response(auth.profile(user))

    post=delete=change


class EmailChange(APIView):
    def post(self,request):
        verify="challenge" in request.data
        form=(Code if verify else Email)(data=request.data)
        form.is_valid(raise_exception=True)
        data=form.validated_data
        email=data["email"]
        otp.rate(request,"verify" if verify else "send",email)
        try:
            return self.change(request.user.pk,email,data)
        except IntegrityError:
            return otp.error(otp.DUPLICATE,409)

    @transaction.atomic
    def change(self,pk,email,data):
        user=User.objects.select_for_update().get(pk=pk)
        if User.for_email(email).exists():
            return otp.error(otp.DUPLICATE,409)
        now=timezone.now()
        purpose=OTPChallenge.Purpose.CHANGE
        rows=OTPChallenge.objects.filter(user=user,purpose=purpose)
        if "challenge" not in data:
            if rows.filter(last_sent_at__gt=now-timedelta(seconds=60)).exists():
                return otp.error("Wait one minute before resending.",429)
            if not otp_mail.configured():
                raise otp.DeliveryUnavailable()
            rows.filter(status="active").update(status="superseded",digest="")
            c=OTPChallenge(user=user,email=email,purpose=purpose,last_sent_at=now,expires_at=now+otp.TTL,account_binding=otp.binding(user))
            code=f"{secrets.randbelow(1000000):06d}"
            c.digest=otp.proof(c,"otp",code)
            c.save()
            transaction.on_commit(partial(otp_mail.dispatch,c.pk,user.first_name,email,purpose,code))
            return Response(otp.payload(c),status=202)
        c=rows.select_for_update().filter(pk=data["challenge"],email=email,status="active").first()
        if not c or c.expires_at<=now or c.account_binding!=otp.binding(user):
            return otp.error("This code is unavailable. Request a new one.")
        if not hmac.compare_digest(c.digest,otp.proof(c,"otp",data["code"])):
            c.attempts+=1
            if c.attempts>=5:
                c.status="locked"
                c.digest=""
            c.save()
            return otp.error(otp.INVALID)
        c.status="consumed"
        c.consumed_at=now
        c.digest=""
        c.save()
        user.email=email
        user.save(update_fields=["email"])
        OTPChallenge.objects.filter(user=user,purpose=otp.RESET).update(reset_digest="",digest="",status="superseded")
        return Response({"verified":True})

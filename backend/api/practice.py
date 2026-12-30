"""Django owns every comparison and receipt. No hidden data in responses or history."""
import json
import math
import re
from django.conf import settings
from django.db import transaction
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import User
from .practice_cases import SAMPLES, hidden, oracle, check, render
from .practice_runner import ERRORS, LIMIT, UNAVAILABLE, Unavailable, execute


class Program(serializers.Serializer):
    language=serializers.ChoiceField(["python","javascript","java","cpp"])
    code=serializers.CharField(max_length=18000,trim_whitespace=False)
    stdin=serializers.CharField(max_length=750000,trim_whitespace=False,allow_blank=True,required=False)
    requestId=serializers.UUIDField(required=False)

    def validate(self,data):
        if (set(self.initial_data)-set(self.fields) or not data["code"].strip()
                or any(not isinstance(v,str) for v in self.initial_data.values())):
            raise serializers.ValidationError("Provide only source code, language and valid execution options.")
        return data


class ConfigurationError(Exception):
    pass


def sanitize(s):
    return re.sub(r'(?:[A-Za-z]:)?(?:[/\\][^\s:/\\]+)+[/\\]',"",s[:2000]).replace("\x00","�")


def cases_for(key,submit,custom):
    public=SAMPLES.get(key)
    private=hidden().get(key)
    if not public or not private:
        raise ConfigurationError
    if custom is not None:
        text=custom.replace("\r\n","\n")
        return [(text,oracle(key,text))],1
    inputs=public+private if submit else public
    try:
        return [(text,oracle(key,text)) for text in inputs],len(public)
    except (ValueError,TypeError,IndexError,KeyError):
        raise ConfigurationError from None


def validate_row(row):
    if not isinstance(row,dict) or not all(isinstance(row.get(k),str) for k in ("stdout","stderr")):
        raise Unavailable()
    allowed={"stdout","stderr","actual","exitCode","status","timeMs","memoryKb","line","column"}
    if set(row)-allowed or "exitCode" not in row or not isinstance(row.get("actual",""),str):
        raise Unavailable()
    if row["exitCode"] is not None and type(row["exitCode"])!=int:
        raise Unavailable()
    if "status" in row:
        if row["status"] not in ERRORS:
            raise Unavailable()
    elif (type(row.get("exitCode"))!=int or row["exitCode"]!=0 or not isinstance(row.get("actual"),str)
          or len(row["actual"])>LIMIT):
        raise Unavailable()
    for k in ("line","column"):
        if k in row and (type(row[k])!=int or row[k]<1):
            raise Unavailable()
    for k in ("timeMs","memoryKb"):
        if k in row and (type(row[k]) not in (int,float) or not math.isfinite(row[k]) or row[k]<0):
            raise Unavailable()


def evaluate(key,language,code,submit,custom=None):
    cases,count=cases_for(key,submit,custom)
    if not cases or not count or (submit and (custom is not None or len(cases)<=count)):
        raise ConfigurationError
    rows=execute(language,code,[t for t,_ in cases])
    if not isinstance(rows,list) or not 0<len(rows)<=len(cases):
        raise Unavailable()
    passed=0
    tests=[]
    status=None
    hidden_failure=False
    for i,row in enumerate(rows):
        validate_row(row)
        text,expected=cases[i]
        actual=row.get("actual","")
        error=row.get("status")
        if error and i!=len(rows)-1:
            raise Unavailable()
        ok=False
        if not error:
            try:
                value=json.loads(actual)
                ok=check(key,text,value,expected)
            except (ValueError,RecursionError,OverflowError):
                pass
        passed+=ok
        if not ok:
            status=error or status or "Wrong Answer"
            hidden_failure|=i>=count
        if i>=count:
            continue
        message=""
        if error=="Time Limit Exceeded":
            message="Your program exceeded the allowed execution time. Check for a non-terminating loop or inefficient work."
        elif error:
            message=sanitize(row["stderr"]) or error
        elif not ok:
            if key=="two-sum":
                message="Return two distinct in-range indices whose values add up to the target."
            elif actual in ("","null"):
                message="No usable answer was produced. Check the return value or required stdout."
            elif len(actual)<70 and len(render(expected))<70:
                message=f"Your answer was {actual}, but the expected result is {render(expected)}."
            else:
                message="The output differs in value, order, length or type. Compare the complete results below."
        test=dict(input=text,expected=render(expected),actual=actual,passed=ok,message=message,
                  stdout=row["stdout"] if language in ("python","javascript") else "",
                  stderr=sanitize(row["stderr"]),exitCode=row.get("exitCode"))
        for k in ("timeMs","memoryKb","line","column"):
            if k in row:
                test[k]=row[k]
        tests.append(test)
    if len(rows)!=len(cases) and not rows[-1].get("status"):
        raise Unavailable()
    if not status:
        if not passed==len(rows)==len(cases):
            raise Unavailable()
        status="Accepted" if submit else ("Custom test passed." if custom is not None else "All sample test cases passed.")
    result=dict(status=status,tests=tests,passed=passed,total=len(cases),executed=len(rows),
                hiddenFailure=hidden_failure,xpEarned=0)
    if all("timeMs" in row for row in rows):
        result["timeMs"]=round(sum(row["timeMs"] for row in rows),2)
    if all("memoryKb" in row for row in rows):
        result["memoryKb"]=max(row["memoryKb"] for row in rows)
    return result


def receipt(user,key,request_id,language,code):
    old=user.activity_set.filter(kind="practice_judge",data__requestId=request_id).first()
    if old:
        if old.key!=key or old.data["language"]!=language or old.data["code"]!=code:
            return Response({"detail":"This submission ID was already used."},status=409)
        return Response(dict(old.data["result"],xpEarned=0))


@api_view(["POST"])
def judge(request,key,submit):
    if not settings.CODE_EXECUTION_ENABLED:
        return Response({"detail": "Code execution is disabled on this server."}, status=403)
    from .views import item
    problem=item("problems",key)
    form=Program(data=request.data)
    form.is_valid(raise_exception=True)
    data=form.validated_data
    language,code=data["language"],data["code"]
    rid=str(data.get("requestId",""))
    if submit:
        if not rid or "stdin" in data:
            raise serializers.ValidationError("Submit requires a request ID and the official test suite.")
        old=receipt(request.user,key,rid,language,code)
        if old is not None:
            return old
    try:
        result=evaluate(key,language,code,submit,data.get("stdin"))
    except ConfigurationError:
        return Response({"detail":"Problem Configuration Error"},status=422)
    except (Unavailable,KeyError,TypeError,OverflowError):
        return Response({"detail":UNAVAILABLE},status=503)
    except ValueError:
        return Response({"detail":"Invalid input. Check the format and constraints."},status=400)
    if submit:
        with transaction.atomic():
            user=User.objects.select_for_update().get(pk=request.user.pk)
            old=receipt(user,key,rid,language,code)
            if old is not None:
                return old
            accepted=result["status"]=="Accepted"
            if accepted and not user.activity_set.filter(kind="practice_judge",key=key,data__accepted=True).exists():
                result["xpEarned"]=problem["xp"]
            user.activity_set.create(kind="practice_judge",key=key,data=dict(requestId=rid,
                accepted=accepted,language=language,code=code,result=result,xp=result["xpEarned"]))
    return Response(result)


@api_view(["GET"])
def history(request,key):
    from .views import item
    item("problems",key)
    rows=request.user.activity_set.filter(kind__in=["submission","practice_judge"],key=key).order_by("-pk")
    output=[]
    for row in rows:
        result=row.data.get("result",{}) if row.kind=="practice_judge" else {}
        output.append(dict(id=str(row.pk),when=row.created,code=row.data.get("code",""),
            language=row.data.get("language"),status=result.get("status","Legacy · unverified"),
            **{k:result[k] for k in ("timeMs","memoryKb","passed","total") if k in result}))
    return Response(output)

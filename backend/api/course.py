import json
import os
from collections import defaultdict
from urllib.request import Request, urlopen

from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.throttling import UserRateThrottle
from rest_framework.exceptions import Throttled
from rest_framework.response import Response

from .models import Chapter, Lesson, LessonProgress
from .course_runner import run_python
from .guidance import hint
from .course_merge import revision_kind, practice_action

MODULE = "fundamentals"
RELATED = {
    "break-continue-and-traversal": ["max-subarray"],
    "trees-and-memoization": ["climbing-stairs"],
    "logarithms-and-recurrences": ["binary-search"],
    "in-place-algorithms": ["sort-colors","reverse-list"],
    "hashing-and-complementary-values": ["two-sum","valid-anagram"],
    "pointers-and-windows": ["longest-substring"],
    "choosing-and-proving-a-strategy": ["climbing-stairs"],
}


class SubmissionThrottle(UserRateThrottle):
    rate = "30/min"
    scope = "course-submissions"


def check_rate(request):
    throttle = SubmissionThrottle()
    if not throttle.allow_request(request,None):
        raise Throttled(wait=throttle.wait())


def chapters(module=MODULE):
    return Chapter.objects.filter(module=module).prefetch_related("lessons")


def module_stats(user,module=MODULE):
    lessons = Lesson.objects.filter(chapter__module=module)
    total = lessons.count()
    done = user.lessonprogress_set.filter(lesson__chapter__module=module, completed=True).count()
    stats = dict(progress=done*100//max(1,total), questions=sum(
        len(q)+len(p) for q,p in lessons.values_list("questions","problems")), xpReward=0)
    if module in ("arrays","strings","searching"):
        stats["started"] = user.lessonprogress_set.filter(lesson__chapter__module=module).exists()
        stats["lessonCount"] = total
        stats["taskCount"] = sum(map(len,lessons.values_list("problems",flat=True)))
    return stats


def public_question(q):
    return {k:q[k] for k in ("title","options","kind")}


def public_task(p, chapter):
    return dict({k:p[k] for k in ("title","id","limit","sample","extraSample","statement","bounds","difficulty") if k in p},
                hint=p.get("hint") or hint(p["solution"],chapter))


def outline(user,module=MODULE):
    states = {p.lesson_id:p for p in user.lessonprogress_set.filter(lesson__chapter__module=module)}
    last = max((p for p in states.values() if p.visited), key=lambda p:p.visited, default=None)
    prior = set()
    if module in ("arrays","strings","searching"):
        prior = {ch+"/"+slug for ch,slug in user.lessonprogress_set.filter(
            lesson__chapter__module=module+"-v1",completed=True).values_list("lesson__chapter__slug","lesson__slug")}
    rows = []
    for chapter in chapters(module):
        lessons = []
        earned = possible = 0
        for lesson in chapter.lessons.all():
            p = states.get(lesson.pk)
            q, tasks = len(lesson.questions), len(lesson.problems)
            possible += q+tasks
            if p:
                earned += (p.best or 0) + len(p.solved)
            lessons.append(dict(slug=lesson.slug, title=lesson.title, minutes=lesson.minutes,
                                aliases=lesson.content.get("aliases", []),
                                completed=bool(p and p.completed), bookmarked=bool(p and p.bookmarked),
                                visited=bool(p and p.visited), current=bool(last and last.lesson_id==lesson.pk),
                                best=p.best if p else None, solved=p.solved if p else [],
                                questions=q, tasks=tasks))
            if module in ("strings","searching"):
                lessons[-1]["sections"]=lesson.content.get("sections",{})
                lessons[-1]["revision"]=list(user.activity_set.filter(kind=revision_kind(module),data__saved=True,
                    key__in=[t["id"] for t in lesson.problems]).values_list("key",flat=True))
            if prior and not lessons[-1]["completed"]:
                lessons[-1]["previousParts"] = len(prior.intersection(lessons[-1]["aliases"]))
        done = sum(l["completed"] for l in lessons)
        rows.append(dict(slug=chapter.slug, title=chapter.title, description=chapter.description,
                         level=chapter.level.replace("Medium-Advanced","Medium to Advanced"), position=chapter.position, lessons=lessons,
                         progress=100*done//max(len(lessons),1), mastery=100*earned//max(possible,1),
                         xp=0, minutes=sum(l["minutes"] for l in lessons)))
    return rows


def grade(user, questions, answers, key, module=MODULE):
    if not isinstance(answers,list) or len(answers)!=len(questions) or any(
        type(a) is not int or not 0<=a<len(q["options"]) for a,q in zip(answers,questions)
    ):
        raise serializers.ValidationError("Answer each question once.")
    correct = sum(a==q["answer"] for a,q in zip(answers,questions))
    result = dict(module=module,correct=correct, total=len(questions), answers=answers,
                  score=round(correct*100/len(questions)))
    user.activity_set.create(kind="course_quiz", key=key, data=result)
    return dict(result, feedback=[dict(answer=q["answer"],reason=q["reason"]) for q in questions])


class Program(serializers.Serializer):
    code = serializers.CharField(max_length=16000,trim_whitespace=False)
    language = serializers.ChoiceField(["Python","Java","C","C++"])
    stdin = serializers.CharField(max_length=4000,allow_blank=True,trim_whitespace=False,default="")


def execute(user, lesson, data, final=False):
    if not settings.CODE_EXECUTION_ENABLED:
        return Response({"detail": "Code execution is disabled on this server."}, status=403)
    url = os.getenv("COURSE_JUDGE_URL")
    form = Program(data=data)
    form.is_valid(raise_exception=True)
    program = form.validated_data
    task = next((p for p in lesson.problems if p["id"]==data.get("task")),None)
    submit = data.get("action")=="submit"
    if submit and not task:
        raise NotFound()
    if submit and (not isinstance(task.get("tests"),list) or not task["tests"] or
                   any(not isinstance(c,dict) or not isinstance(c.get("input"),str) or
                       not isinstance(c.get("output"),str) for c in [task.get("sample"),*task["tests"]])):
        return Response({"detail":"Problem Configuration Error"},status=422)
    cases = [task["sample"],*task["tests"]] if submit else [dict(input=program["stdin"])]
    payload = dict(code=program["code"],language=program["language"],inputs=[c["input"] for c in cases])
    try:
        if program["language"]=="Python":
            rows = run_python(program["code"],payload["inputs"])
        elif url:
            req = Request(url,data=json.dumps(payload).encode(), headers={"Content-Type":"application/json",
                          "Authorization":"Bearer "+os.getenv("COURSE_JUDGE_TOKEN","")})
            with urlopen(req,timeout=25) as resp:
                rows = json.loads(resp.read(250000))["results"]
        else:
            return Response({"detail":"Only Python is configured."},status=503)
        if not isinstance(rows,list) or len(rows)!=len(cases) or any(
                not isinstance(r,dict) or not isinstance(r.get("stdout"),str) or
                type(r.get("exitCode")) is not int or r.get("timeout") or r.get("error") or r.get("status") not in (None,"Executed") for r in rows):
            raise ValueError()
    except (ValueError,KeyError,TypeError,OSError):
        return Response({"detail":"Judge unavailable or returned incomplete results."}, status=502)
    if not submit:
        return Response(dict(output=rows[0]["stdout"],exitCode=rows[0]["exitCode"]))
    verdicts = [r["exitCode"]==0 and r["stdout"].replace("\r\n","\n").rstrip("\n")==c["output"]
                 for c,r in zip(cases,rows)]
    passed = sum(verdicts)
    accepted = passed==len(cases)
    result = dict(passed=passed,total=len(cases),accepted=accepted,language=program["language"])
    with transaction.atomic():
        user.activity_set.create(kind="course_final_code" if final else "course_code",
                                 key=task["id"],data=dict(result,lesson=lesson.pk))
        if accepted:
            state,_ = LessonProgress.objects.select_for_update().get_or_create(user=user,lesson=lesson)
            if task["id"] not in state.solved:
                state.solved.append(task["id"])
                state.save(update_fields=["solved"])
    if lesson.chapter.module in ("arrays","strings","searching") or lesson.content.get("readings", {}).get("Python", {}).get("workshop"):
        # Never serialize private test input, output or diagnostics.
        result["visible"] = [
            dict(input=c["input"], expected=c["output"], actual=r["stdout"], exitCode=r["exitCode"],
                 passed=ok)
            for c, r, ok in zip(cases, rows, verdicts) if c == task["sample"] or c == task.get("extraSample")
        ]
    result["sampleOutput"]=rows[0]["stdout"]
    if accepted:
        result["solution"]=task["solution"]
    return Response(result)


@api_view(["GET"])
def overview(request,module=MODULE):
    return Response(dict(chapters=outline(request.user,module), runner=settings.CODE_EXECUTION_ENABLED and bool(os.getenv("COURSE_JUDGE_URL"))))


@api_view(["GET","POST"])
def detail(request, chapter, slug, module=MODULE):
    lesson = get_object_or_404(Lesson,chapter__module=module,chapter__slug=chapter,slug=slug)
    user = request.user
    if request.method=="GET":
        return Response(dict(**lesson.content,related=lesson.content.get("links",RELATED.get(lesson.slug,[])),
                             questions=list(map(public_question,lesson.questions)),
                             problems=[public_task(p,lesson.chapter.position) for p in lesson.problems]))
    if not isinstance(request.data,dict):
        raise serializers.ValidationError()
    action = request.data.get("action")
    if module in ("strings","searching") and action in ("revision","solution"):
        if module=="searching":
            from .searching.practice import EXPLAIN
        else:
            from .strings.course import EXPLAIN
        return practice_action(user,lesson,request.data,EXPLAIN)
    if action in ("submit","run"):
        check_rate(request)
        return execute(user,lesson,request.data)
    if action not in ("visit","complete","bookmark","quiz"):
        raise serializers.ValidationError()
    result = {}
    with transaction.atomic():
        state,_ = LessonProgress.objects.select_for_update().get_or_create(user=user,lesson=lesson)
        if action=="visit":
            state.visited=timezone.now()
        elif action=="complete":
            if not state.completed:
                if not user.activity_set.filter(kind="course_lesson",key=str(lesson.pk)).exists():
                    user.activity_set.create(kind="course_lesson",key=str(lesson.pk))
            state.completed=True
        elif action=="bookmark":
            if type(request.data.get("value")) is not bool:
                raise serializers.ValidationError()
            state.bookmarked=request.data["value"]
        else:
            result=grade(user,lesson.questions,request.data.get("answers"),str(lesson.pk),module)
            state.best=max(state.best or 0,result["correct"])
        state.save()
    return Response(result)


@api_view(["GET","POST"])
def final(request):
    user=request.user
    lessons=[l for c in chapters() for l in c.lessons.all()]
    if not lessons or user.lessonprogress_set.filter(lesson__in=lessons,completed=True).count()!=len(lessons):
        raise PermissionDenied("Complete all lessons first.")
    groups=defaultdict(list)
    for l in lessons:
        for q in l.questions:
            groups[q["kind"]].append((l,q))
    # Spread the sample through the whole course rather than taking the first chapters.
    selected=[]
    for kind,n in (("Concept",30),("Predict",10),("Debug",5)):
        pool=groups[kind]
        selected.extend(pool[round(i*(len(pool)-1)/(n-1))] for i in range(n))
    # Keep final assessment problems stable when lesson positions change.
    moved = {"conditions": "classify-three-sides", "loops": "count-target-occurrences",
             "mathematics": "tile-the-floor", "recursion": "recursive-search",
             "problem-solving": "peak-window-sum"}
    tasks = []
    for lesson in lessons:
        task_id = moved.get(lesson.chapter.slug)
        if task_id:
            tasks.extend((lesson, p) for p in lesson.problems if p["id"] == task_id)
    if request.method=="GET":
        passed=set(user.activity_set.filter(kind="course_final_code",data__accepted=True).values_list("key",flat=True))
        last=user.activity_set.filter(kind="course_quiz",key="final").last()
        return Response(dict(questions=[public_question(q) for _,q in selected],
                             problems=[dict(public_task(p,l.chapter.position),passed=p["id"] in passed) for l,p in tasks],
                             last=last.data if last else None))
    if not isinstance(request.data,dict):
        raise serializers.ValidationError()
    if request.data.get("action")=="submit":
        check_rate(request)
        for lesson,task in tasks:
            if request.data.get("task")==task["id"]:
                return execute(user,lesson,request.data,True)
        raise NotFound()
    result=grade(user,[q for _,q in selected],request.data.get("answers"),"final")
    by_topic=defaultdict(list)
    for (l,q),answer in zip(selected,result["answers"]):
        by_topic[l.chapter.slug].append((l,answer==q["answer"]))
    return Response(dict(result,analysis=[dict(chapter=k,correct=sum(win for _,win in pairs),
        total=len(pairs),revise=[l.slug for l,win in pairs if not win]) for k,pairs in by_topic.items()]))

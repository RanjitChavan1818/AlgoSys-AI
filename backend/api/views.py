import json
from datetime import timedelta
from pathlib import Path

from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from .auth import profile
from . import learner_metrics
from .course import module_stats

catalog = json.loads(Path(__file__).with_name("catalog.json").read_text(encoding="utf8"))


def item(kind, key):
    for row in catalog[kind]:
        if row["id"] == key:
            return row
    raise NotFound()


def topics(user):
    done = set(user.activity_set.filter(kind="lesson").values_list("key", flat=True))
    return [dict(t, locked=False, **(module_stats(user,t["id"]) if t["id"] in ("fundamentals","arrays","strings","searching","sorting","stack","queue","trees","graphs","hashing","dp","linked-lists")
            else dict(progress=100 if t["id"] in done else 0)))
            for t in catalog["topics"]]


@api_view(["GET"])
def listing(request, kind):
    if kind == "topics":
        return Response(topics(request.user))
    if kind == "problems":
        from .practice_cases import public_problem
        from collections import Counter
        from .models import Activity
        rows=request.user.activity_set.filter(kind="practice_judge").values_list("key","data__accepted")
        attempted=set()
        done=set()
        for key,ok in rows:
            attempted.add(key)
            if ok is True:
                done.add(key)
        totals=Counter()
        accepted=Counter()
        for key,ok in Activity.objects.filter(kind="practice_judge").values_list("key","data__accepted"):
            totals[key]+=1
            if ok is True:
                accepted[key]+=1
        return Response([dict(public_problem(p),status="solved" if p["id"] in done else
                         "attempted" if p["id"] in attempted else "todo",
                         acceptance=round(100*accepted[p["id"]]/totals[p["id"]]) if totals[p["id"]] else None)
                         for p in catalog[kind]])
    return Response(catalog[kind])


class Attempt(serializers.Serializer):
    answers = serializers.DictField(child=serializers.IntegerField(min_value=0))
    elapsed = serializers.IntegerField(min_value=0, max_value=86400, default=0)


def grade(data, questions):
    form = Attempt(data=data)
    form.is_valid(raise_exception=True)
    result = form.validated_data
    answers = result["answers"]
    limits = {q["id"]: len(q["options"]) for q in questions}
    if any(value >= limits.get(key, 0) for key, value in answers.items()):
        raise serializers.ValidationError("Invalid selection")
    correct = sum(answers.get(q["id"]) == q["answer"] for q in questions)
    total = len(questions)
    return dict(result, correct=correct, total=total, score=int(100 * correct / total + 0.5))


@api_view(["POST"])
def complete(request, kind, key):
    row = item(kind, key)
    if kind == "topics":
        if key in ("fundamentals","arrays","strings","searching","sorting","stack","queue","trees","graphs","hashing","dp","linked-lists"):
            raise serializers.ValidationError("Complete individual lessons in the course.")
        request.user.activity_set.get_or_create(kind="lesson", key=key)
    else:
        request.user.activity_set.create(kind="assessment", key=key,
                                         data=grade(request.data, row["questions"]))
    return Response(dict(xp=0, milestone=None, quest=None))


@api_view(["GET"])
def results(request, key):
    item("assessments", key)
    latest = request.user.activity_set.filter(kind="assessment", key=key).last()
    if not latest:
        from django.http import JsonResponse
        return JsonResponse(None, safe=False)
    return Response(dict(latest.data, completedAt=latest.created.isoformat(), xp=0))


@api_view(["GET"])
def overview(request, page):
    rows = list(request.user.activity_set.exclude(kind="practice_judge").order_by("pk"))
    lessons = topics(request.user)
    done = [t["name"] for t in lessons if t["progress"]==100]
    remaining = [t for t in lessons if t["progress"]<100]
    if page == "roadmap":
        return Response(dict(level="Learner", strong=done, weak=[], weeks=[
            dict(title=t["name"], topicId=t["id"], goal=t["description"],
                 problemIds=t["practiceIds"], progress=t["progress"]) for t in lessons
        ]))
    today = timezone.localdate()
    days = [today - timedelta(days=i) for i in reversed(range(7))]
    active = learner_metrics.calendar(request.user)
    streak = learner_metrics.streak(active)
    weekly = [dict(day=d.strftime("%a"), problems=active.get(d,{}).get("Coding",0), minutes=sum(
        r.data.get("elapsed", 0) for r in rows if timezone.localdate(r.created) == d
    ) // 60) for d in days]
    _, _, checks, solved = learner_metrics.records(request.user, [t["id"] for t in lessons])
    names = {t["id"]: t["name"] for t in lessons}
    assessments = {a["id"]: a["title"] for a in catalog["assessments"]}
    scores = [dict(name=assessments.get(r["key"],"Assessment") if r["kind"]=="assessment"
                   else names.get(r["module"],"Course quiz") if r["kind"]=="course_quiz"
                   else "AI Checkpoint", score=r["score"]) for r in checks]
    from collections import Counter
    practice=request.user.activity_set.filter(kind="practice_judge")
    titles={p["id"]:p["title"] for p in catalog["problems"]}
    recent=[dict(id=str(pk),problem=titles[key],language=lang,status=verdict,
                 time=timezone.localtime(when).strftime("%d %b %Y %H:%M"),xp=xp)
            for pk,key,lang,verdict,when,xp in practice.filter(key__in=titles).order_by("-pk").values_list(
                "pk","key","data__language","data__result__status","created","data__xp")[:5]]
    common = dict(user=profile(request.user), weeklyActivity=weekly, achievements=[],
                  streak=streak, quests=[], recentSubmissions=recent)
    if page == "progress":
        points=Counter()
        for when,xp in practice.filter(data__xp__gt=0).values_list("created","data__xp"):
            day=timezone.localdate(when)
            points[day-timedelta(days=day.weekday())]+=xp
        cumulative=0
        history=[]
        for week in sorted(points):
            cumulative+=points[week]
            history.append(dict(week=week.isoformat(),xp=cumulative))
        return Response(dict(common, solved=solved,
                             quizScores=scores, xpHistory=history, topicCompletion=[
                                 dict(name=t["name"], progress=t["progress"]) for t in lessons]))
    accuracy = learner_metrics.accuracy(scores)
    stats = [("Questions solved", solved["total"]), ("Quiz & assessment accuracy", f"{accuracy}%" if accuracy is not None else "Not attempted yet"),
             ("Modules completed", len(done)), ("Learning streak", f"{streak} days")]
    return Response(dict(common, stats=[dict(label=k, value=str(v), delta="") for k, v in stats],
                         streakWeek=[dict(label=d.strftime("%a")[0], active=d in active) for d in days],
                         dailyGoal=dict(minutesDone=weekly[-1]["minutes"], minutesTarget=0),
                         continueLearning=[], leaderboard=[], recommendedTopics=[
                             dict(t, lessons=len(t["sections"])) for t in remaining[:3]]))

"""Shared dashboard and mentor metrics. Only graded, active records count."""
from datetime import timedelta
from django.utils import timezone
from .practice_cases import MODULE


def practice_xp(user):
    from django.db.models import Sum, IntegerField
    from django.db.models.fields.json import KeyTextTransform
    from django.db.models.functions import Cast
    return user.activity_set.filter(kind="practice_judge",data__accepted=True).aggregate(
        total=Sum(Cast(KeyTextTransform("xp","data"),IntegerField())))["total"] or 0



def streak(active):
    day = timezone.localdate()
    if day not in active:
        day -= timedelta(days=1)
    count = 0
    while day in active:
        count += 1
        day -= timedelta(days=1)
    return count


def accuracy(scores):
    return round(sum(s["score"] for s in scores) / len(scores)) if scores else None


def records(user, modules):
    from .models import Lesson
    lessons = Lesson.objects.filter(chapter__module__in=modules).values_list(
        "pk", "chapter__module", "problems")
    owners = {}
    tasks = {}
    for pk, module, problems in lessons:
        owners[str(pk)] = module
        for p in problems:
            tasks[pk, p["id"]] = str(p.get("difficulty","")).lower()
    done = {(pk, key) for pk, keys in user.lessonprogress_set.filter(
        lesson__chapter__module__in=modules).values_list("lesson_id","solved")
        for key in keys if (pk,key) in tasks}
    attempted = set(done)
    scores = []
    rows = user.activity_set.filter(kind__in=["course_quiz","assessment","ai_quiz","course_code","course_final_code"])
    for kind,key,data in rows.order_by("pk").values_list("kind","key","data"):
        if data.get("simulated"):
            continue
        if kind in ("course_code","course_final_code"):
            task = data.get("lesson"), key
            if task in tasks:
                attempted.add(task)
                if data.get("accepted") is True:
                    done.add(task)
            continue
        if kind=="course_quiz" and not (key=="final" and "fundamentals" in modules):
            if key not in owners:
                continue
        if type(data.get("score")) in (int,float):
            scores.append(dict(kind=kind,key=key,module=owners.get(key,data.get("module")),score=data["score"]))
    from .views import catalog
    for p in catalog["problems"]:
        if MODULE.get(p["id"]) in modules:
            tasks["practice",p["id"]]=p["difficulty"].lower()
    for key,accepted in user.activity_set.filter(kind="practice_judge").values_list("key","data__accepted"):
        task=("practice",key)
        if task in tasks and type(accepted) is bool:
            attempted.add(task)
            if accepted:
                done.add(task)
    breakdown = {level:sum(tasks[t]==level for t in done) for level in ("easy","medium","hard")}
    return done, attempted, scores, dict(total=len(done),**breakdown)


def calendar(user):
    """One event per active item, activity type and local day, across all years."""
    from collections import defaultdict,Counter
    from django.db.models.functions import TruncDate
    from django.db.models import Count
    from .models import Lesson
    from .views import catalog
    modules={m["id"] for m in catalog["topics"]}
    tasks={str(pk):{p["id"] for p in problems} for pk,problems in Lesson.objects.filter(
        chapter__module__in=modules).values_list("pk","problems")}
    names={"practice_judge":"Coding","course_lesson":"Lessons","course_code":"Coding","course_final_code":"Coding",
           "course_quiz":"Quizzes","assessment":"Assessments","ai_quiz":"AI quizzes"}
    rows=user.activity_set.filter(kind__in=names).annotate(day=TruncDate("created")).values(
        "day","kind","key","data__lesson","data__simulated","data__accepted","data__score").annotate(events=Count("pk"))
    seen=defaultdict(set)
    for row in rows:
        kind,k=row["kind"],row["key"]
        if row["data__simulated"]:
            continue
        lesson=""
        if kind=="practice_judge":
            if k not in MODULE or row["data__accepted"] is not True:
                continue
            lesson="practice"
        elif kind.endswith("code"):
            lesson=str(row["data__lesson"])
            if type(row["data__accepted"])!=bool or k not in tasks.get(lesson,set()):
                continue
        elif kind=="course_lesson":
            if k not in tasks:
                continue
        elif type(row["data__score"]) not in (int,float) or (kind=="course_quiz" and k not in tasks and k!="final"):
            continue
        seen[row["day"]].add((names[kind],lesson,k))
    return {d:dict(Counter(x[0] for x in values)) for d,values in seen.items()}

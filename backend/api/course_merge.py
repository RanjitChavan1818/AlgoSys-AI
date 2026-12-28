"""Archive a known course revision and carry learner records to merged lessons."""
from collections import defaultdict
from django.db import transaction
from rest_framework.exceptions import NotFound
from rest_framework import serializers
from rest_framework.response import Response
from api.models import Chapter, Lesson, LessonProgress, User


def archive(old,module,active):
    current=list(Chapter.objects.select_for_update().filter(module=module))
    if not current:
        return False
    lessons=list(Lesson.objects.select_for_update().select_related("chapter").filter(chapter__in=current))
    paths={(l.chapter.slug,l.slug) for l in lessons}
    if len(current)==len({ch for ch,_ in active}) and paths==active:
        return False
    expected={(ch["slug"],l["slug"]):l for ch,rows in old for l in rows}
    if paths!=set(expected) or len(current)!=len(old) or Chapter.objects.filter(module=module+"-v1").exists():
        raise ValueError("Unexpected course, review before importing")
    for l in lessons:
        row=expected[l.chapter.slug,l.slug]
        if row["questions"]!=l.questions or row["problems"]!=l.problems:
            raise ValueError("Review local edits to "+l.slug)
    Chapter.objects.filter(pk__in=[c.pk for c in current]).update(module=module+"-v1")
    return True


def transfer(module):
    targets=list(Lesson.objects.filter(chapter__module=module))
    alias={key:l for l in targets for key in l.content["aliases"]}
    task={p["id"]:l for l in targets for p in l.problems}
    states={}
    complete=defaultdict(int)
    def state(uid,l):
        return states.setdefault((uid,l.pk),LessonProgress(user_id=uid,lesson=l))
    for p in LessonProgress.objects.select_for_update().filter(lesson__chapter__module=module+"-v1").select_related("lesson__chapter"):
        lesson=alias[p.lesson.chapter.slug+"/"+p.lesson.slug]
        dest=state(p.user_id,lesson)
        dest.bookmarked |= p.bookmarked
        if p.visited and (not dest.visited or dest.visited<p.visited):
            dest.visited=p.visited
        if p.best is not None:
            dest.best=(dest.best or 0)+p.best
        complete[p.user_id,lesson.pk]+=int(p.completed)
        dest.completed=complete[p.user_id,lesson.pk]==len(lesson.content["aliases"])
        for key in p.solved:
            target=state(p.user_id,task[key])
            if key not in target.solved:
                target.solved.append(key)
    LessonProgress.objects.bulk_create(states.values())


def practice_action(user,lesson,data,explanations):
    task=next((p for p in lesson.problems if p["id"]==data.get("task")),None)
    if not task:
        raise NotFound()
    key=task["id"]
    if data["action"]=="solution":
        return Response(dict(code=task["solution"],explanation=explanations.get(key,explanations.get(task["title"],task["hint"]))))
    if type(data.get("value")) is not bool:
        raise serializers.ValidationError("Choose a bookmark state.")
    with transaction.atomic():
        User.objects.select_for_update().get(pk=user.pk)
        user.activity_set.update_or_create(kind=revision_kind(lesson.chapter.module),key=key,defaults={"data":{"saved":data["value"]}})
    return Response(dict(saved=data["value"]))


def revision_kind(module):
    return "search_revision" if module=="searching" else "string_revision"

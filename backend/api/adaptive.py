"""Deterministic estimates over authenticated graded events, never static AI feedback."""
from collections import Counter, defaultdict
from datetime import timedelta
from hashlib import sha256
import json
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView
from .agent.learning import Curriculum
from .knowledge.sources import MODULES, catalog
from .models import DailyAssignment, StudyPlan
from .learning_memory import relevant


WEIGHTS=getattr(settings,"MASTERY_WEIGHTS",dict(assessment=30,coding=30,quiz=20,revision=10,completion=10))
INTERVALS=getattr(settings,"REVISION_DAYS",(1,3,7,14,30))
MIN_CHECKS=getattr(settings,"MIN_GRADED_CHECKS",2)
SAMPLE=getattr(settings,"DIFFICULTY_SAMPLE",5)
PROMOTE=getattr(settings,"DIFFICULTY_PROMOTE",.8)
DEMOTE=getattr(settings,"DIFFICULTY_DEMOTE",.6)
LEVELS=("Easy","Medium","Hard")


def mastery(values,n):
    weights={k:WEIGHTS[k] for k in values if values[k] is not None}
    total=sum(weights.values())
    assessed=n>=MIN_CHECKS and total>0
    score=round(sum(values[k]*w for k,w in weights.items())/total,1) if assessed else None
    category=("Not Assessed" if score is None else "Strong" if score>=85 else "Good" if score>=70
              else "Developing" if score>=50 else "Needs Revision")
    return dict(score=score,category=category,checks=n,
                confidence="Insufficient" if not assessed else "High" if n>=5 and "coding" in weights else "Moderate",
                evidence=[dict(name=k,value=round(values[k],1),weight=round(w*100/total,1)) for k,w in weights.items()])


def schedule(events,today):
    """Replay one graded result per local day. Early retries cannot advance the clock."""
    first,initial=events[0]
    reviewed=first
    due=first+timedelta(days=INTERVALS[0])
    index=count=0
    recall=None
    for stamp,score in events[1:]:
        if stamp<due:
            continue
        count+=1
        reviewed,recall=stamp,score
        index=min(index+1,len(INTERVALS)-1) if score>=80 else max(index-1,0) if score>=50 else 0
        due=stamp+timedelta(days=INTERVALS[index])
    return dict(last=reviewed.isoformat(),next=due.isoformat(),interval=INTERVALS[index],
                count=count,performance=recall,status="overdue" if due<today else "today" if due==today else "upcoming"),initial


def mean(values):
    return sum(values)/len(values) if values else None


def difficulty(samples,grade=None):
    level="Easy"
    reason="Start with Easy to build a larger sample."
    for base,higher in zip(LEVELS,LEVELS[1:]):
        history=list(samples.get(base,{}).values())
        if len(history)<SAMPLE:
            break
        # Replay distinct-task windows with a dead band to avoid a single borderline reversal.
        promoted=False
        for end in range(SAMPLE,len(history)+1):
            rows=history[max(0,end-2*SAMPLE):end]
            ratio=sum(rows)/len(rows)
            promoted=ratio>DEMOTE if promoted else ratio>=PROMOTE
        if not promoted or (grade is not None and grade<60):
            reason=f"Review {base} before moving up. {sum(rows)}/{len(rows)} recent tasks solved."
            break
        level=higher
        reason=f"{sum(rows)}/{len(rows)} recent {base} tasks solved."
    return level,reason


def insights(uid,topics,revisions,trend,repeats):
    version=sha256(json.dumps([topics,revisions,trend,repeats],sort_keys=True).encode()).hexdigest()
    key=f"adaptive:v1:{uid}:{version}"
    saved=cache.get(key)
    if saved:
        return saved
    assessed=sorted((t for t in topics if t["score"] is not None),key=lambda t:t["score"])
    due=sum(r["status"]!="upcoming" for r in revisions)
    complete=[t["title"] for t in topics if t["completion"]==100]
    observation="There are too few distinct graded checks for a mastery estimate."
    action="Take a diagnostic lesson quiz, then try another lesson in that module."
    if assessed:
        best=assessed[-1]
        observation=f"Highest assessed module · {best['title']} ({best['score']}%)."
        action="Practise "+assessed[0]["title"]+"." if assessed[0]["score"]<70 else "Continue with the next unfinished lesson."
    if due:
        action="Review "+revisions[0]["title"]+" and retake its lesson quiz."
    change=None
    if len(trend)>=6:
        change=round(mean(trend[-3:])-mean(trend[-6:-3]),1)
    result=dict(observation=observation,action=action,change=change,repeated=repeats[:3],
                completed=complete,focus=[t["title"] for t in assessed if t["score"]<70])
    cache.set(key,result,3600)
    return result


class Engine:
    def __init__(self,user,course=None):
        self.user=user
        self.today=timezone.localdate()
        self.course=course or Curriculum(user)
        self.lessons={l.pk:l for l in self.course.lessons}
        self.tasks={(l.pk,p["id"]):p for l in self.course.lessons for p in l.problems}
        self.events=defaultdict(list)
        self.samples=defaultdict(lambda:defaultdict(dict))
        self.assessments=defaultdict(dict)
        self.attempts=Counter()
        self.trend=[]
        self.saved_practice=None
        self.read()
        from .practice_cases import MODULE
        self.practice=defaultdict(set)
        for p in catalog["problems"]:
            k=p["id"]
            pair=("practice",k)
            if pair in self.course.solved:
                self.practice[MODULE[k]].add(pair)
                self.samples[MODULE[k]][p["difficulty"]][pair]=True
        self.revisions=[]
        self.topics=[self.topic(m) for m in MODULES if any(l.chapter.module==m for l in self.course.lessons)]
        self.revisions.sort(key=lambda r:r["next"])
        self.due=[r for r in self.revisions if r["status"]!="upcoming"]

    def read(self):
        tests={a["id"]:a["topic"] for a in catalog["assessments"]}
        rows=self.user.activity_set.filter(kind__in=["assessment","course_quiz","course_code","course_final_code"])
        for kind,k,dt,score,lesson,accepted,sim in rows.order_by("created","pk").values_list(
                "kind","key","created","data__score","data__lesson","data__accepted","data__simulated"):
            if sim:
                continue
            if kind.endswith("code"):
                task=(lesson,k)
                if task not in self.tasks or type(accepted)!=bool:
                    continue
                level=self.tasks[task].get("difficulty") or self.lessons[lesson].chapter.level
                bucket=self.samples[self.lessons[lesson].chapter.module][level]
                previous=bucket.pop(task,False)
                bucket[task]=previous or accepted
                self.attempts[task]+=1
            elif type(score) in (float,int) and 0<=score<=100:
                if kind=="course_quiz" and k.isdigit() and int(k) in self.lessons:
                    self.events[int(k)].append((timezone.localdate(dt),score))
                    self.trend.append(score)
                elif kind=="course_quiz" and k=="final":
                    self.assessments["fundamentals"][k]=score
                elif kind=="assessment":
                    for m,title in MODULES.items():
                        if tests.get(k) in (m,title):
                            self.assessments[m][k]=score

    def topic(self,m):
        ids={pk for pk,l in self.lessons.items() if l.chapter.module==m}
        complete=len(ids & self.course.done)*100/len(ids)
        exams=list(self.assessments[m].values())
        quizzes=[]
        recalls=[]
        for pk in sorted(ids):
            if not self.events[pk]:
                continue
            review,first=schedule(self.events[pk],self.today)
            quizzes.append(first)
            if review["count"]:
                recalls.append(review["performance"])
            self.revisions.append(dict(**review,**self.course.link(self.lessons[pk]),module=m))
        solved={t for t in self.course.solved if t[0] in ids}
        attempted={t for t in self.attempts if t[0] in ids}|solved
        solved.update(self.practice[m])
        attempted.update(self.practice[m])
        values=dict(assessment=mean(exams),quiz=mean(quizzes),revision=mean(recalls),completion=complete if ids & self.course.done else None,
                    coding=len(solved)*100/len(attempted) if attempted else None)
        level,reason=difficulty(self.samples[m],mean(exams+quizzes) if len(exams)+len(quizzes)>=MIN_CHECKS else None)
        return dict(id=m,title=MODULES[m],completion=int(complete),difficulty=level,reason=reason,
                    **mastery(values,len(exams)+len(quizzes)))

    def preferred(self):
        plan=StudyPlan.objects.filter(user=self.user).order_by("-pk").first()
        if not plan:
            return None,None
        by_route={self.course.link(l)["route"]:l for l in self.course.lessons if l.pk not in self.course.done}
        for day in plan.payload.get("days",[]):
            for item in day.get("lessons",[]):
                if item.get("route") in by_route:
                    self.saved_practice=day.get("practice")
                    return plan,by_route[item["route"]]
        return plan,None

    def report(self):
        plan,preferred=self.preferred()
        current=self.user.lessonprogress_set.filter(lesson_id__in=self.lessons,visited__isnull=False).order_by(
            "-visited","-pk").values_list("lesson_id",flat=True).first()
        active=self.lessons.get(current)
        pending=[l for l in self.course.lessons if l.pk not in self.course.done]
        focus=[t["id"] for t in self.topics if t["score"] is not None and t["score"]<50]
        next_lesson=preferred or next((l for l in pending if l.chapter.module in focus),None)
        reason="From your saved study plan." if preferred else "Review a module with low assessed mastery."
        if not next_lesson:
            next_lesson=next((l for l in pending if active and l.chapter.module==active.chapter.module),next(iter(pending),None))
            reason="Next unfinished lesson in curriculum order."
        prep=None
        if next_lesson:
            previous=[l for l in self.course.lessons[:self.course.lessons.index(next_lesson)]
                      if l.chapter.module==next_lesson.chapter.module and l.pk not in self.course.done]
            if previous:
                prep=self.course.link(previous[-1])
        repeats=[self.tasks[t]["title"] for t,n in self.attempts.most_common() if n>=2 and t not in self.course.solved]
        info=insights(self.user.pk,self.topics,self.revisions,self.trend,repeats)
        daily=self.daily(plan,next_lesson)
        levels=[]
        for level in LEVELS:
            rows=[value for module in self.samples.values() for value in module[level].values()]
            if rows:
                levels.append(dict(level=level,attempted=len(rows),solved=sum(rows)))
        return dict(topics=self.topics,revisions=self.revisions,due=len(self.due),insight=info,levels=levels,
                    trend=self.trend[-12:],daily=daily,current=self.course.link(active) if active else None,
                    next=self.course.link(next_lesson) if next_lesson else None,reason=reason,preparation=prep,
                    milestones=[self.course.link(l) for l in pending if l!=next_lesson][:3])

    def daily(self,plan,lesson):
        minutes=plan.payload.get("minutes",60) if plan else 60
        goal=plan.payload.get("goal") if plan else relevant(self.user,"learning goal",True).get("goal")
        pid=plan.pk if plan else None
        existing=DailyAssignment.objects.filter(user=self.user,day=self.today).first()
        if not existing or existing.plan_id_used!=pid or existing.tasks["minutes"]!=minutes:
            tasks=[]
            budget=minutes
            def add(kind,l,cost,p=None):
                nonlocal budget
                if budget>=cost:
                    tasks.append(dict(kind=kind,lesson=l.pk,task=p["id"] if p else None,minutes=cost))
                    budget-=cost
            if self.due:
                due=next(l for l in self.course.lessons if self.course.link(l)["route"]==self.due[0]["route"])
                add("Revision",due,10)
            if lesson:
                add("Lesson",lesson,min(minutes,15))
            ordered=sorted(self.course.lessons,key=lambda l:0 if l==lesson else 1 if lesson and l.chapter.module==lesson.chapter.module else 2)
            reserve=5 if lesson and budget>=5 and not self.events[lesson.pk] else 0
            levels={t["id"]:t["difficulty"] for t in self.topics}
            seen=set()
            if self.saved_practice and budget>=10:
                for l in ordered:
                    if self.course.link(l)["route"]!=self.saved_practice.get("route"):
                        continue
                    for p in l.problems:
                        if p["title"]==self.saved_practice.get("title") and (l.pk,p["id"]) not in self.course.solved:
                            add("Practice",l,10,p)
                            seen.add(p["title"])
                            break
                    break
            for l in ordered:
                for p in l.problems:
                    if len(seen)>=3 or budget<10+reserve:
                        break
                    if (l.pk,p["id"]) not in self.course.solved and p["title"] not in seen and (
                            p.get("difficulty") or l.chapter.level)==levels[l.chapter.module]:
                        add("Practice",l,10,p)
                        seen.add(p["title"])
            if reserve:
                add("Quiz",lesson,reserve)
            data=dict(items=tasks,minutes=minutes)
            existing,_=DailyAssignment.objects.update_or_create(user=self.user,day=self.today,
                defaults=dict(tasks=data,plan_id_used=pid))
        items=[]
        for t in existing.tasks["items"]:
            pk=t["lesson"]
            if pk not in self.lessons:
                continue
            link=self.course.link(self.lessons[pk])
            if t["kind"]=="Practice":
                pair=pk,t["task"]
                if pair not in self.tasks:
                    continue
                link["title"]=self.tasks[pair]["title"]
                done=pair in self.course.solved
            elif t["kind"]=="Lesson":
                done=pk in self.course.done
            else:
                done=any(d==self.today for d,_ in self.events[pk])
            items.append(dict(**link,kind=t["kind"],minutes=t["minutes"],done=done))
        return dict(items=items,goal=goal,minutes=minutes,saved=bool(plan))


class AdaptiveView(APIView):
    def get(self,request):
        return Response(Engine(request.user).report())

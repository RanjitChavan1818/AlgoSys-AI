"""Only provide aggregate records when a learner asks for them."""
import re
from collections import defaultdict
from . import learner_metrics
from .models import Lesson
from .views import catalog

MODULES={t["id"]:t["name"] for t in catalog["topics"]}
INTENT=re.compile(
    r"my (?:current |learning |coding |quiz |assessment |course |dsa |overall )*(?:progress|performance|score|results|weak|streak|xp|completed|solved|statistics|stats|strength)"
    r"|have i (?:already )?(?:finished|solved|completed|passed)|how (?:many|am i doing|did i do).*(?:solved|completed|doing|score|perform)"
    r"|should i (?:learn|study|practice|revise|review)|what (?:to|do i) (?:learn|study) next|revision plan|based on my progress"
    r"|am i (?:struggling|weak)|which .* (?:i completed|i solved|i struggle)|my .* (?:performance|progress|score)"
    r"|mera progress|maza progress|majhi pragati|pudhe kay|kiti .*sodav|मेरी प्रगति|माझी प्रगती|पुढे काय|किती .*सोडव|आगे क्या",re.I)


def snapshot(user,text):
    if not INTENT.search(text):
        return {}
    question=text.casefold()
    target=next((k for k,v in MODULES.items() if re.search(r"\b"+re.escape(v.casefold())+r"\b",question)),None)
    if "binary search" in question or "linear search" in question:
        target="searching"
    modules=[target] if target else list(MODULES)
    progress=user.lessonprogress_set.filter(lesson__chapter__module__in=modules)
    done=set(progress.filter(completed=True).values_list("lesson_id",flat=True))
    keys={key for row in progress.values_list("solved",flat=True) for key in row}
    if not target or target=="fundamentals":
        keys.update(user.activity_set.filter(kind="course_final_code",data__accepted=True).values_list("key",flat=True))
    facts={"scope":MODULES.get(target,"active courses"),"verified_distinct_problems":len(keys)}
    counts=defaultdict(list)
    lessons=Lesson.objects.filter(chapter__module__in=modules).order_by("chapter__position","position")
    for mid,pk,title in lessons.values_list("chapter__module","pk","title"):
        counts[mid].append((pk,title))
    total=sum(map(len,counts.values()))
    facts.update(completed_lessons=len(done),available_lessons=total,
                 completed_topics=[MODULES[k] for k,rows in counts.items() if all(pk in done for pk,_ in rows)])
    if total:
        facts["completion_percent"]=100*len(done)//total
    if target:
        facts["completed_lesson_names"]=[name for pk,name in counts[target] if pk in done][:20]
    if re.search(r"next|revise|revision|recommend|plan|पुढे|आगे|pudhe",question):
        facts["suggested_next_in_course_order"]=next((MODULES[k]+" / "+name for k in modules
            for pk,name in counts[k] if pk not in done),None)
    scores=defaultdict(dict)
    assessment={a["id"]:a["topic"] for a in catalog["assessments"]}
    solved, attempted, checks, _ = learner_metrics.records(user,modules)
    # Legacy courses may lack task definitions. Use active task placements for live courses.
    if lessons.exclude(problems=[]).exists() or any(pk=="practice" for pk,_ in attempted):
        facts["verified_distinct_problems"]=len(solved)
        facts["attempted_problems"]=len(attempted)
    for check in reversed(checks):
        kind,key,module,score=(check[k] for k in ("kind","key","module","score"))
        if kind=="assessment":
            module=assessment.get(key)
        if module not in modules and not (not target and kind in ["assessment","ai_quiz"]):
            continue
        if type(score) in (int,float):
            scores[MODULES.get(module,kind)].setdefault((kind,key),score)
    facts["assessed_topics"]={}
    weak=[]
    for topic,results in scores.items():
        avg=round(sum(results.values())/len(results),1)
        facts["assessed_topics"][topic]=dict(distinct_checks=len(results),mean_latest_percent=avg)
        if topic in MODULES.values() and len(results)>=2 and avg<60:
            weak.append(topic)
    facts["revision_candidates_below_60_on_average_with_at_least_two_distinct_checks"]=weak
    if re.search(r"\bstreak\b",question):
        dates=learner_metrics.calendar(user)
        facts["activity_streak_days"]=learner_metrics.streak(dates)
    if re.search(r"\bxp\b",question):
        facts["xp"]=learner_metrics.practice_xp(user)
    return facts

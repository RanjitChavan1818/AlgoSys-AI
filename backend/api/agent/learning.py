import re
from collections import defaultdict
from api.models import Lesson
from api import learner_metrics, learning_memory
from api.knowledge.sources import MODULES, VISUALS, route, catalog
from .registry import Problems


def key(s):
    return " ".join(re.findall("[a-z0-9]+",s.lower())).removesuffix("s")


def matches(topic,title):
    value=key(topic)
    return value in ("dsa","all","general") or bool(value and re.search(r"\b"+re.escape(value)+r"s?\b",key(title)))


class Curriculum:
    def __init__(self,user):
        self.user=user
        self.solved,self.attempted,self.scores,_=learner_metrics.records(user,MODULES)
        self.done=set(user.lessonprogress_set.filter(completed=True).values_list("lesson_id",flat=True))
        self.lessons=list(Lesson.objects.filter(chapter__module__in=MODULES).select_related("chapter").defer("content","questions"))
        self.lessons.sort(key=lambda l:(list(MODULES).index(l.chapter.module),l.chapter.position,l.position))

    def select(self,topic,module=""):
        if key(topic) in ("java","python","c","programming"):
            topic="Programming Fundamentals"
        for l in self.lessons:
            m=l.chapter.module
            if module and key(module) not in (key(m),key(MODULES[m])):
                continue
            if matches(topic,f"{m} {MODULES[m]} {l.chapter.title} {l.title}"):
                yield l

    @staticmethod
    def link(l):
        return dict(title=l.title,route=route("lesson",f"{l.chapter.module}/{l.chapter.slug}/{l.slug}",
                                              l.chapter.module,l.chapter.slug,l.slug))

    def problems(self,args):
        seen=set()
        items=[]
        def add(p,topic,url,solved,level):
            if not url or key(p["title"]) in seen or len(items)>=args.count:
                return
            if args.difficulty not in ("Any",level) or args.status not in ("all","solved" if solved else "unsolved"):
                return
            seen.add(key(p["title"]))
            items.append(dict(title=p["title"],topic=topic,difficulty=level,route=url,solved=solved))
        for l in self.select(args.topic,args.module):
            for p in l.problems:
                add(p,l.chapter.title,self.link(l)["route"],(l.pk,p["id"]) in self.solved,p.get("difficulty") or l.chapter.level)
        for p in catalog["problems"]:
            title=" ".join(p["topics"]+[p["title"]])
            if matches(args.topic,title) and (not args.module or matches(args.module,title)):
                add(p,", ".join(p["topics"]),route("practice","practice/"+p["id"]),("practice",p["id"]) in self.solved,p["difficulty"])
        return items

    def evidence(self):
        checks=defaultdict(dict)
        mapping={r["id"]:r["topic"] for r in catalog["assessments"]}
        for r in self.scores:
            m=mapping.get(r["key"]) if r["kind"]=="assessment" else r["module"]
            if m in MODULES and r["kind"]!="ai_quiz":
                checks[m][r["kind"],r["key"]]=r["score"]
        return sorted((sum(values.values())/len(values),m,len(values))
                      for m,values in checks.items() if len(values)>=2 and sum(values.values())/len(values)<60)

    def insights(self):
        weak=self.evidence()
        topics=[]
        for avg,m,n in weak:
            rows=list(self.select(MODULES[m],m))
            ids={l.pk for l in rows}
            topics.append(dict(topic=MODULES[m],accuracy=round(avg,1),checks=n,completed=len(ids & self.done),
                solved=sum(pk in ids for pk,_ in self.solved),attempted=sum(pk in ids for pk,_ in self.attempted),
                links=[self.link(l) for l in rows[:2]]+self.problems(Problems(topic=MODULES[m],count=2))))
        return topics

    def schedule(self,args,text,refs):
        prefs=learning_memory.relevant(self.user,text,True)
        goal="Placement preparation" if "placement" in text.lower() else prefs.get("goal",args.topic)
        weak=[m for _,m,_ in self.evidence()]
        rows=[l for l in self.select(args.topic) if l.pk not in self.done]
        rows.sort(key=lambda l:l.chapter.module not in weak)
        if not rows:
            return None
        days=[]
        assigned=set()
        capacity=max(1,args.minutes//30)
        offset=0
        for day in range(args.days):
            count=min(capacity,(len(rows)-offset+args.days-day-1)//(args.days-day))
            group=rows[offset:offset+count]
            offset+=count
            focus=group or [rows[day%len(rows)]]
            links=[self.link(l) for l in focus]
            practice=next((dict(title=p["title"],route=self.link(l)["route"]) for l in focus
                           for p in l.problems if (l.pk,p["id"]) not in self.solved and p["title"] not in assigned),None)
            if not practice:
                options=self.problems(Problems(topic=MODULES[focus[0].chapter.module],count=5))
                practice=next((dict(title=p["title"],route=p["route"]) for p in options if p["title"] not in assigned),None)
            if practice:
                assigned.add(practice["title"])
            review=rows[max(0,offset-count-1)]
            days.append(dict(topic=focus[0].chapter.title,lessons=links,practice=practice,checked=False,
                revision=("Revisit missed checks and " if focus[0].chapter.module in weak else "")+
                         ("explain aloud: " if "placement" in goal.lower() else "recall: ")+review.title))
        return dict(topic=args.topic,goal=goal,minutes=args.minutes,days=days,remaining=len(rows)-offset,
                    reference=refs[0]["title"] if refs else "")


def visualizer(text):
    for slug,title in VISUALS.items():
        if matches(title,text):
            return dict(title=title,route=route("visualizer","visualizer/"+slug))

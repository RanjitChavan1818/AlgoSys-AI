"""Private, deterministic answers. No profile or progress enters the course index."""
from collections import defaultdict
import re
from . import learner_metrics
from .models import Lesson, KnowledgeDocument
from .student_snapshot import MODULES


def language(user, text):
    if re.search(r"मेरा|मेरी|कितने|कितना|क्या|है|मैं|कौन|किए|\b(mera|meri|maine|kitne|kya|abhi|kiye)\b",text):
        return 3
    if re.search("[ऀ-ॿ]",text):
        return 2
    if re.search(r"\b(majh?\w*|maz\w*|mi|kiti|kay|konte|konti|a+he\w*|shiku|pudhe|zale|kele|dakhav)\b",text):
        return 1
    if user.ai_memory_enabled:
        pref=user.ai_memories.filter(category="language").values_list("value",flat=True).first()
        return {"Romanized Marathi":1,"Marathi":2,"Hindi":3}.get(pref,0)
    return 0


def answer(prompt, route):
    user = prompt.conversation.user
    text = prompt.content.casefold()
    lang = language(user,text)
    def say(*versions):
        return versions[lang]
    field = route.field
    if route.kind=="CLARIFY":
        return say("Do you mean your profile or your learning progress?", "Profile ki abhyasachi pragati?",
                   "प्रोफाइल की अभ्यासाची प्रगती?", "प्रोफ़ाइल या पढ़ाई की प्रगति?"), []
    if route.kind=="USER_PROFILE":
        labels = {
            "name":("first_name",say("Your name is","Tujha naav aahe","तुझं नाव आहे","आपका नाम है")),
            "college":("college",say("College","College","महाविद्यालय","कॉलेज")),
            "year":("year",say("Class/year","Varg/varsha","वर्ग/वर्ष","कक्षा/वर्ष")),
            "stream":("branch",say("Stream","Shakha","शाखा","शाखा")),
        }
        lines=[]
        for key in field.split(","):
            attr,label=labels[key]
            value=getattr(user,attr,"").strip() if attr else ""
            if value:
                lines.append(f"{label} {value}." if key=="name" else f"{label} · {value}")
            else:
                lines.append(f"{label} — "+say("unavailable in your profile.","profile madhe mahiti nahi.",
                            "प्रोफाइलमध्ये माहिती नाही.","प्रोफ़ाइल में जानकारी नहीं है।"))
        return "\n\n".join(lines), []

    listing = field.startswith("list:") or bool(re.search(r"\b(list|which|konte|konti)\b|कोणते|कौन से",text))
    field=field.removeprefix("list:")
    rank={m:i for i,m in enumerate(MODULES)}
    lessons=list(Lesson.objects.filter(chapter__module__in=MODULES).select_related("chapter").defer("content","questions"))
    lessons.sort(key=lambda l:(rank[l.chapter.module],l.chapter.position,l.position))
    states=user.lessonprogress_set.filter(lesson__chapter__module__in=MODULES)
    done=set(states.filter(completed=True).values_list("lesson_id",flat=True))
    current=states.filter(visited__isnull=False).order_by("-visited","-pk").values_list("lesson__chapter__module",flat=True).first()
    remaining=[l for l in lessons if l.pk not in done]
    groups=defaultdict(set)
    chapters=defaultdict(set)
    for l in lessons:
        groups[l.chapter.module].add(l.pk)
        chapters[l.chapter.title,l.chapter_id].add(l.pk)
    modules=[MODULES[m] for m,ids in groups.items() if ids<=done]
    topics=[name for (name,_),ids in chapters.items() if ids<=done]
    refs=[]
    def link(l,task=None):
        source=f"{l.chapter.module}/{l.chapter.slug}/{l.slug}"
        if task:
            source+="/problem/"+task["id"]
        doc=KnowledgeDocument.objects.filter(active=True,source=source,lesson=l).first()
        if not doc:
            return ""
        label=f"S{len(refs)+1}"
        refs.append(dict(id=source,version=doc.content_hash,label=label))
        return f" [{label}]"

    if field=="current":
        if current:
            return say("Last visited module","Shevatcha pahilela module","शेवटचा पाहिलेला मॉड्यूल","आखिरी बार देखा गया मॉड्यूल")+" · "+MODULES[current],[]
        return say("No lesson visits yet.","Ajun lesson pahila nahi.","अजून धडा पाहिलेला नाही.","अभी कोई पाठ नहीं देखा।"),[]
    if field=="xp":
        return f"{learner_metrics.practice_xp(user)} XP",[]
    if field=="streak":
        n=learner_metrics.streak(learner_metrics.calendar(user))
        return f"Streak · {n} "+say("day" if n==1 else "days","divas","दिवस","दिन"),[]
    solved,attempted,scores,_=learner_metrics.records(user,MODULES)
    if field=="quiz":
        avg=learner_metrics.accuracy(scores)
        result=say("no attempts","ajun prayatna nahi","अजून प्रयत्न नाहीत","कोई प्रयास नहीं") if avg is None else f"{avg}%"
        return f"{say('Quiz and assessment attempts','Quiz ani assessment prayatna','क्विझ व मूल्यांकन प्रयत्न','क्विज़ और मूल्यांकन प्रयास')} · {len(scores)}\n\n{say('Mean accuracy','Sarasari accuracy','सरासरी अचूकता','औसत सटीकता')} · {result}",[]
    if field=="weak":
        checks=defaultdict(dict)
        for row in scores:
            if row["kind"]=="course_quiz":
                checks[row["module"]][row["key"]]=row
        weak=[MODULES[m] for m,rows in checks.items() if m in MODULES and len(rows)>=2 and learner_metrics.accuracy(list(rows.values()))<60]
        if weak:
            return say("Review","Ujalani kar","उजळणी करा","दोहराएँ")+" · "+", ".join(weak),[]
        return say("No module has two distinct graded checks averaging below 60%.",
                   "Don veglya quiz chi sarasari 60% peksha kami aslela module nahi.",
                   "दोन वेगळ्या चाचण्यांची सरासरी 60% पेक्षा कमी असलेला मॉड्यूल नाही.",
                   "दो अलग परीक्षणों का औसत किसी मॉड्यूल में 60% से कम नहीं है।"),[]
    if field in ("next","practice","remaining"):
        target=next((m for m,title in MODULES.items() if re.search(r"\b"+re.escape(title.lower().rstrip("s"))+r"s?\b",text)),None)
        choices=[l for l in lessons if not target or l.chapter.module==target]
        if field=="practice":
            count=re.search(r"\b([1-5]|one|two|three|four|five)\b",text)
            number=dict(one=1,two=2,three=3,four=4,five=5)
            limit=(number.get(count[0]) or int(count[0])) if count else 3
            level=re.search(r"\b(easy|medium|hard)\b",text)
            lines=[]
            for l in choices:
                for p in l.problems:
                    if (l.pk,p["id"]) in solved or level and p.get("difficulty","").lower()!=level[0]:
                        continue
                    lines.append(f"- {p['title']} · {l.title}"+link(l,p))
                    if len(lines)==limit:
                        break
                if len(lines)==limit:
                    break
            if not lines:
                return say("No matching unsolved tasks.","Julnare prashna nahit.","जुळणारे प्रश्न नाहीत.","मेल खाते प्रश्न नहीं हैं।"),[]
            return say("Try these unsolved problems","He prashna sodav","हे प्रश्न सोडव","ये प्रश्न हल करें")+"\n\n"+"\n".join(lines),refs
        remaining=[l for l in choices if l.pk not in done]
        if field=="next":
            lesson=next((l for l in remaining if l.chapter.module==current),next(iter(remaining),None))
            if lesson:
                return say("Study next","Ata he shik","आता हे शिक","अब यह पढ़ें")+f" · {MODULES[lesson.chapter.module]} → {lesson.title}"+link(lesson),refs
            return say("No lessons remaining.","Dhade baki nahit.","धडे बाकी नाहीत.","पाठ बाकी नहीं हैं।"),[]

    values={
        "modules":(say("Modules completed","Purna zalele modules","पूर्ण मॉड्यूल","पूरे मॉड्यूल"),modules,len(groups)),
        "topics":(say("Topics completed (chapters)","Purna zalele topics","पूर्ण प्रकरणे","पूरे अध्याय"),topics,len(chapters)),
        "lessons":(say("Lessons completed","Purna zalele lessons","पूर्ण धडे","पूरे पाठ"),[l.title for l in lessons if l.pk in done],len(lessons)),
        "remaining":(say("Remaining lessons","Baki lessons","बाकी धडे","बाकी पाठ"),[l.title for l in remaining],None),
    }
    def metric(key):
        label,names,total=values[key]
        return f"{label} · {len(names)}"+(f"/{total}" if total else "")
    problem_line=f"{say('Problems solved','Sodavlele prashna','सोडवलेले प्रश्न','हल किए प्रश्न')} · {len(solved)} / {len(attempted)} "+say("attempted","prayatna kele","प्रयत्न केले","प्रयास किए")
    if field=="overall":
        pct=100*len(done)//len(lessons) if lessons else 0
        return "\n\n".join([metric("modules"),metric("topics"),metric("lessons")+f" ({pct}%)",problem_line]),[]
    if field=="problems":
        line=problem_line
        from .views import catalog
        names=[p["title"] for l in lessons for p in l.problems if (l.pk,p["id"]) in solved]
        names.extend(p["title"] for p in catalog["problems"] if ("practice",p["id"]) in solved)
    else:
        line=metric(field)
        names=values[field][1]
    if field=="modules" and listing and not names:
        return say("You haven't completed a module yet.","Ajun ekahi module purna zala nahi.",
                   "अजून एकही मॉड्यूल पूर्ण झालेला नाही.","अभी कोई मॉड्यूल पूरा नहीं हुआ।")+f" (0/{len(groups)})",[]
    if names and (listing or field=="remaining"):
        line+="\n\n"+"\n".join("- "+n for n in names[:20])
        if len(names)>20:
            line+=f"\n\n… (+{len(names)-20})"
    return line,[]

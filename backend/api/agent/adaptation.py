"""Adaptive answers are rendered from account-scoped evidence without a model call."""
from datetime import timedelta
import re
from api.adaptive import Engine
from api.account_answers import language
from .learning import matches

MASTERY="get_topic_mastery"
DAILY="get_daily_learning_plan"
DUE="get_due_revisions"
NEXT="recommend_next_topic"
REPORT="analyze_learning_performance"
ADAPTIVE={MASTERY,DAILY,DUE,NEXT,REPORT}


def detect(text):
    if re.search(r"today|aaj|आज",text) and re.search(r"challenge|task|problem|study|learn|plan|shiku|karu|शिक|करू|पढ़|अभ्यास|चुनौती|करना|करूं|करूँ",text):
        return DAILY
    if re.search(r"revision plan|should i revise|due revision|revision due|kay revise|ujalani|उजळणी|दोहर|रिवीजन|रिविजन|revise kar|what .*revise",text):
        return DUE
    if re.search(r"my mastery|mastery (?:in|of|score)|am i ready|ready (?:for|aahe|ahe)|tayyar|tayar|तैयार|तयार|प्रभुत्व",text):
        return MASTERY
    if re.search(r"improved|my improvement|improvement zali|pragati zali|सुधार|सुधारणा|my performance trend|analyse my performance|analyze my performance",text):
        return REPORT
    if re.search(r"next topic|next module|pudhcha topic|पुढचा विषय|अगला विषय",text):
        return NEXT


def run(state,name,args):
    engine=state.get("engine")
    if engine is None:
        engine=state["engine"]=Engine(state["user"],state.get("course"))
    text=state["text"].lower()
    lang=language(state["user"],text)
    def say(*options):
        return options[lang]
    links=[]
    if name==MASTERY:
        topics=[t for t in engine.topics if matches(args.topic,t["title"])]
        if not topics:
            return say("Which module?","Konta module?","कोणता विषय?","कौन सा विषय?"),None
        label=say("Recommended difficulty","Saravasathi patali","सरावाची पातळी","अभ्यास का स्तर")
        return "\n\n".join(f"{t['title']} · {t['category']}"+
            (f" ({t['score']}%)" if t['score'] is not None else "")+
            f" · {t['checks']} checks. {label} · {t['difficulty']}. {t['reason']}" for t in topics),None
    if name==DUE:
        weekly=bool(re.search(r"week|hafta|आठवड|सप्ताह",text))
        until=(engine.today+timedelta(days=6 if weekly else 0)).isoformat()
        for row in engine.revisions:
            if row["next"]<=until:
                links.append(dict(title=row["next"]+" · "+row["title"],route=row["route"]))
        reply=(str(len(links))+" "+say("scheduled reviews including overdue lessons. Retake each lesson quiz.",
            "dhadyanchi ujalani kar. Quiz punha de.","धड्यांची उजळणी करा. चाचणी पुन्हा द्या.",
            "पाठ दोहराएँ और क्विज़ फिर से दें.")) if links else say(
            "No reviews due in this period. A first graded lesson quiz starts the review schedule.",
            "Ata ujalani baki nahi. Pahilya quiz nantar velapatrak suru hote.",
            "सध्या उजळणी बाकी नाही. पहिल्या चाचणीनंतर वेळापत्रक सुरू होते.",
            "अभी कोई पुनरावृत्ति बाकी नहीं है। पहली क्विज़ से समय तय होगा।")
    else:
        report=engine.report()
        if name==DAILY:
            tasks=report["daily"]["items"]
            if re.search(r"challenge|coding|problem|चुनौती",text):
                tasks=[t for t in tasks if t["kind"]=="Practice" and not t["done"]][:1]
            links=[dict(title=("✓ " if t["done"] else "")+f"{t['kind']} · {t['title']} · {t['minutes']} min",route=t["route"]) for t in tasks]
            reply=say("Today's suggested work","Aajcha abhyas","आजचा अभ्यास","आज की पढ़ाई") if links else say(
                "No matching tasks left for today.","Aajche kaam baki nahi.","आजचे काम बाकी नाही.","आज का काम बाकी नहीं है।")
        elif name==NEXT:
            reply=say(report["reason"],"Pudhcha dhada","पुढचा धडा","अगला पाठ") if report["next"] else say(
                "No remaining lessons.","Dhade baki nahit.","धडे बाकी नाहीत.","कोई पाठ बाकी नहीं है।")
            links=[report["next"]] if report["next"] else []
        else:
            info=report["insight"]
            reply=info["observation"]+" "+info["action"]
            reply+=say(" Complete six lesson quizzes to compare two groups of three.",
                " Tulana karayla saha quiz de."," तुलनेसाठी सहा चाचण्या द्या."," तुलना के लिए छह क्विज़ दें।") if info["change"] is None else (
                say(" Latest three quiz scores vs previous three"," Magil teen quiz chya tulanet",
                    " मागील तीन चाचण्यांच्या तुलनेत"," पिछली तीन क्विज़ की तुलना में")+f" · {info['change']:+} percentage points.")
    return reply,dict(links=links) if links else None

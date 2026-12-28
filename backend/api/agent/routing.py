"""Conservative triggers keep ordinary tutoring and memory operations on their original paths."""
import re
from api.knowledge.sources import MODULES, VISUALS
from . import provider, adaptation

PROGRESS="get_learning_progress"
SEARCH="search_curriculum"
QUIZ="generate_quiz"
PLAN="create_study_plan"
WEAK="analyze_weak_topics"
PRACTICE="recommend_problems"
INTERVIEW="mock_interview"
CODE="review_code"
ERROR="explain_error"
VISUAL="find_visualizer"
PROFILE="get_user_profile"


def tools(text,route):
    if route.kind in ("MEMORY_OPERATION","CASUAL_CHAT","CLARIFY"):
        return []
    s=text.casefold()
    if route.kind=="USER_PROFILE" and "," not in route.field:
        return [PROFILE]
    if re.search(r"saved (?:study )?plans?|my study plans",s):
        return []
    if route.kind=="INTERVIEW_DETAILS":
        return [INTERVIEW]
    names=[]
    practice=re.search(r"problems?|questions?|exercises?|प्रश्न",s) and re.search(
        r"\b(give|recommend|suggest|pick|practice|unsolved|show|find|de|nahit|provide)\b|द्या|दे दो",s)
    if re.search(r"review (?:my |this |the )?(?:code|solution|function|snippet)|code review|review.*\n|code.*review",s):
        names.append(CODE)
    if re.search(r"traceback|exception|error|bug|debug|doesn.t compile|wrong output",s) and (
            "\n" in s or re.search(r"explain|fix|debug|why|my code|traceback|error:",s)):
        names.append(ERROR)
    adaptive=adaptation.detect(s)
    if names:
        return names+([adaptation.DUE] if "revise" in s else [])
    if adaptive:
        return [adaptive]
    if re.search(r"\b(?:visualiz\w*|visualis\w*|animate)\b",s):
        return [VISUAL]
    if re.search(r"\binterview\b|मुलाखत",s) and re.search(r"mock|take|conduct|start|ghe|घे|interview me",s):
        return [INTERVIEW]
    if re.search(r"mcqs?|quiz|test my knowledge|क्विझ",s) and not re.search(
            r"attempt|accuracy|score|result|how many|performance|last quiz|completed",s):
        return ([SEARCH] if re.search(r"explain|teach|samja|समज",s) else [])+[QUIZ]
    if re.search(r"study plan|learning plan|timetable|schedule|days?.*plan|plan.*days?|complete .*in \d+|hour daily|minutes? daily|दिवस.*प्लॅन",s):
        return [PROGRESS,SEARCH,PLAN]
    if "weak" in s or "कमजोर" in s:
        if "my" in s or "topics" in s or "weakest" in s or route.field=="weak":
            return [PROGRESS,WEAK]+([PRACTICE] if practice else [])
    if practice and not re.search(r"how many|kiti|kitne|किती",s):
        return ([PROGRESS] if "progress" in s else [])+[PRACTICE]
    if route.kind=="LEARNING_PROGRESS" and route.field in ("modules","topics","lessons","overall","remaining","quiz","problems","xp","streak","current"):
        return [PROGRESS]
    if re.search(r"where (?:can|do) i (?:learn|study)|find (?:me )?(?:a )?lesson",s):
        return [SEARCH]
    if re.search(r"drill me|check my understanding|prepare a checkpoint|set up .*practice",s):
        return ["choose"]
    return []


def topic_of(text):
    s=text.lower()
    names=["Binary Search","Sliding Window","Linear Search","Merge Sort","Quick Sort","BFS","DFS","Python","Java",
           "Recursion",*VISUALS.values(),*MODULES.values(),"DSA"]
    for name in names:
        if re.search(r"\b"+re.escape(name.lower().removesuffix("s"))+r"s?\b",s):
            return name
    match=re.search(r"(?:on|about|covering|for)\s+([^?.!,\n]{2,90})",s)
    if match:
        return re.split(r" in \d| and | with | for \d",match[1])[0].strip()
    return ""


def select(state):
    names=state["names"]
    text=state["text"]
    s=text.lower()
    topic=topic_of(s)
    if not topic and any(n in names for n in [QUIZ,INTERVIEW,PRACTICE]):
        topic=next((topic_of(t) for t in state["history"] if topic_of(t)),"")
    if INTERVIEW in names and not topic:
        return [(INTERVIEW,dict(topic="unspecified"))],0
    count=re.search(r"\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b",s)
    numbers="zero one two three four five six seven eight nine ten".split()
    num=(int(count[0]) if count[0].isdigit() else numbers.index(count[0])) if count else None
    difficulty=re.search(r"\b(easy|medium|hard)\b",s)
    level=difficulty[0].title() if difficulty else None
    if names==["choose"]:
        allowed=[QUIZ,PRACTICE,INTERVIEW]
        calls=provider.choose(text,allowed)
        if len(calls)!=1 or calls[0][0] not in allowed:
            raise ValueError()
        return calls,1
    complex_request=len(names)>1 and (PLAN in names or QUIZ in names) and (
        re.search(r"based on|and then|remaining|according to|depending",s) or not topic)
    chosen={}
    if complex_request:
        try:
            calls=provider.choose(text,[n for n in names if n!=PROGRESS])
            if len(calls)>5 or any(n not in names for n,_ in calls):
                raise ValueError()
            chosen=dict(calls)
        except Exception:
            if not topic:
                raise
    result=[]
    for name in names:
        args=dict(chosen.get(name,{}))
        if name==PROFILE:
            args["field"]=state["route"].field
        if name==PROGRESS:
            args["field"]=state["route"].field if len(names)==1 else "overall"
        if name in [QUIZ,INTERVIEW,PLAN,SEARCH,PRACTICE,VISUAL,adaptation.MASTERY]:
            args["topic"]=topic or args.get("topic","DSA")
        if name in [QUIZ,INTERVIEW,PRACTICE]:
            if level:
                args["difficulty"]=level
            if num is not None:
                args["count"]=num
        if name==PRACTICE:
            explicit_module=next((v for v in MODULES.values() if re.search(r"\b"+re.escape(v.lower().removesuffix("s"))+r"s?\b",s)),None)
            if explicit_module:
                args["module"]=explicit_module
            if re.search(r"\b(?:already solved|solved only|i solved|have solved|solved problems|solved questions)\b",s):
                args["status"]="solved"
            elif "unsolved" in s or "nahit" in s:
                args["status"]="unsolved"
        if name==PLAN:
            days=re.search(r"(\d+)[ -]*(?:days?|divas|दिवस)",s)
            minutes=re.search(r"(\d+|one|two)\s*(minutes?|mins?|hours?|hrs?)",s)
            if days:
                args["days"]=int(days[1])
            if minutes:
                args["minutes"]=(int(minutes[1]) if minutes[1].isdigit() else numbers.index(minutes[1]))*(60 if minutes[2].startswith("h") else 1)
        result.append((name,args))
    return result,int(bool(complex_request))

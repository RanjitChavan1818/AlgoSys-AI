"""Route each turn before consulting personal data or the public index."""
from dataclasses import dataclass
from functools import lru_cache
import re
from . import learning_memory
from .knowledge import retrieval, embeddings
from .student_snapshot import INTENT


@dataclass(frozen=True)
class Route:
    kind: str
    field: str = ""
    operation: tuple | None = None


PROFILE = {
    "college":r"\b(colle?ge|colege|clg|university|institute|school)\b|कॉलेज|महाविद्यालय",
    "year":r"\b(class|year|grade|standard|varg)\b|वर्ग|कक्षा|वर्ष",
    "stream":r"\b(stream|branch|major|faculty)\b|शाखा|ब्रांच",
    "name":r"\b(name|nmae|na+[vw]|na+m|identity|who am i|know me|mi kon|main kaun)\b|नाव|नाम|मी कोण|मैं कौन",
}
FIELDS = {
    "weak":r"\bweak\w*|कमजोर|कच्चे",
    "xp":r"\bxp\b|experience points",
    "streak":r"streak|सलग",
    "quiz":r"quiz|quizzes|accuracy|assessment|test score|क्विझ|अचूकता",
    "current":r"currently learning|current module|learning now|last (visited|studied)|sadhya|सध्या",
    "remaining":r"(?:lessons?|modules?|topics?) .*?(?:remain|pending|left|baki)|(?:remain\w*|pending|baki) (?:lessons?|modules?|topics?)|बाकी|उरले",
    "problems":r"problem|question|submission|solv|attempt|sodav|प्रश्न|सोडव|हल किए|सवाल",
    "lessons":r"less?ons?|धडे|पाठ",
    "topics":r"topics?|chapters?|विषय|प्रकरण|टॉपिक",
    "modules":r"modu?les?|moduls?|courses?|मॉड्यूल|मॉड्युल|कोर्स",
    "overall":r"prog+r?ess|progres|pragati|performance|stats|प्रगती|प्रगति|completed so far",
}
SELF = r"\b(my|mine|i|me|mi|maine|mera|meri|mere|majh?[a-z]*|maz[a-z]*|mala|kit[iy]|kitn[aei])\b|माझ|माझं|मी |मेरे|मेरी|मेरा|मैं|किती|कितने|कितना"
STATUS = r"complet|finish|done|solv|attempt|passed|zale|zhale|kele|keli|kiye|sodav|purn|पूर्ण|झाले|केले|किए|पूरे|सोडव|studying|learning$"
NEXT = r"should i (?:study|learn|practice|do|review)|learn next|study next|what next|pudhe kay|kay (?:shik|karu)|kya (?:padhu|karu|sikhu)|पुढे काय|काय शिक|आगे क्या|क्या पढ़|next (?:lesson|module|step)"
FOLLOW = r"(?:which (?:ones?|ones are they)|list (?:them|those)|what are they|konte(?: konte)?|konti(?: konti)?|kaun se|कोणते(?: कोणते)?|कौन से|कोणती)(?: aahet| ahet| आहेत)?"
CASUAL = r"(?:hi+|hello|hey+|thanks|thank you|how are you|good (?:morning|evening|night)|namaste|नमस्कार|marathi yete ka|मराठी येते का|kasa ahes)(?: there| algosys| how are you)?"

@lru_cache(maxsize=1)
def anchors():
    return embeddings.encode(["My learning progress and course completion statistics",
                              "My account profile and personal details",
                              "Explain programming and help me with my code",
                              "Everyday conversation about my life"])


def ambiguous(s):
    # Similarity may request clarification, never authorize account disclosure.
    try:
        sims = anchors() @ embeddings.encode([s],query=True)[0]
        return max(sims[:2]) > .82 and max(sims[:2]) > max(sims[2:]) + .025
    except Exception:
        return False


def classify(prompt):
    text = prompt.content
    s = retrieval.normalize(text).strip("। ")
    s = re.sub(r"\b(?:i've|ive)\b","i have",s)
    operation = learning_memory.parse(text)
    if operation:
        return Route("MEMORY_OPERATION",operation=operation)
    if re.fullmatch(CASUAL,s):
        return Route("CASUAL_CHAT")
    if re.fullmatch(FOLLOW,s):
        model = prompt.conversation.messages.filter(role="assistant",status="complete",id__lt=prompt.pk
            ).order_by("-id").values_list("model",flat=True).first() or ""
        if model.startswith("account:"):
            field = model.split(":")[-1]
            if field in ("modules","topics","lessons","problems","remaining"):
                return Route("LEARNING_PROGRESS","list:"+field)
            return Route("CLARIFY")
    personal = re.search(SELF,s)
    if len(s)<260 and "\n" not in text:
        if re.search(r"\b(friend|sister|brother|someone else|another user|classmate|his|her|their)\b|['’]s (?:name|progress|class|college)",s):
            return Route("GENERAL_CONVERSATION")
        if re.search(r"\b(my|my own|mera|meri|mere|majh?\w*|maz\w*)\b|माझ|मेर|who am i|know me|mi kon|मी कोण|मैं कौन|which .* am i|main kaun",s) and not re.search(
                r"\b(code|python|java|object|variable|function|file|algorithm|example|error|program|print|write|debug)\b",s):
            fields = [f for f,p in PROFILE.items() if re.search(p,s)]
            if fields and not re.search(r"\b(module|topic|lesson|problem|progress|course)\b",s):
                return Route("USER_PROFILE",",".join(fields))
        if re.search(NEXT,s) or (re.search(r"suggest|recommend|give me|practice",s) and
                re.search(r"based on|my progress|unsolved",s)):
            return Route("LEARNING_RECOMMENDATION","practice" if re.search(r"problems?|questions?|exercises?",s) else "next")
        field = next((k for k,p in FIELDS.items() if re.search(p,s)),None)
        status = re.search(STATUS,s)
        if re.search(r"\b(?:how (?:can|do|should) i|help me|teach me|can you|please) (?:solve|complete|finish|attempt)\b",s):
            return Route("CODING_HELP")
        if field=="problems" and re.search(r"\bsolve\b",s) and not re.search(r"how many|kiti|kitne|kele|kiye|किती|कितने|my progress",s):
            return Route("CODING_HELP")
        if INTENT.search(s) or (field and (personal or field in ("remaining","weak","current")) and
                (status or field not in ("modules","topics","lessons","problems") or re.search(r"kiti|kitne|how many|किती|कितने",s))):
            if "struggling" in s or "performance in" in s or "revision plan" in s:
                return Route("LEARNING_PROGRESS","analysis")
            if field=="problems" and not status and re.search(r"give|show|suggest|find",s):
                return Route("RESOURCE_DISCOVERY")
            return Route("LEARNING_PROGRESS",field or "overall")
    if re.search(r"\b(debug|error|traceback|fix|compile|code)\b",s):
        return Route("CODING_HELP")
    if retrieval.resolve(text):
        return Route("RESOURCE_DISCOVERY" if retrieval.DISCOVER.search(s) else "CURRICULUM_QUESTION")
    if personal and len(s)<120 and re.search(r"account|learning|studies|results|profile|journey|अभ्यास",s) and ambiguous(s):
        return Route("CLARIFY")
    return Route("GENERAL_CONVERSATION")

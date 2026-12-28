"""Only canonical learning labels can enter memory. Never save raw prompt text."""
import re
from django.db import transaction
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import AIUserMemory, User

OPTIONS = {
    "programming": ["Python","Java","JavaScript","C++","C","C#","TypeScript","Go","Rust","Kotlin","SQL"],
    "language": ["Marathi","Romanized Marathi","Hindi","English"],
    "style": ["Simple examples","Step by step","Concise","Detailed","Visual explanations","Hints first"],
    "experience": ["Beginner","Intermediate","Advanced"],
    "goal": ["Learn DSA","Competitive programming","Coding interviews","Problem solving","Learn programming","Revision"],
    "placement": ["Campus placements","Coding interviews","Technical interviews","Internships","Aptitude tests"],
    "difficulty": ["Recursion","Arrays","Strings","Searching","Binary search","Sorting","Loops","Functions",
                   "Linked lists","Stacks","Queues","Trees","Graphs","Dynamic programming","Time complexity",
                   "Space complexity","Pointers","Hashing","Mathematics","Backtracking","Greedy algorithms"],
}


def state(user):
    return Response(dict(enabled=user.ai_memory_enabled, options=OPTIONS,
                         items=list(user.ai_memories.order_by("category").values("category","value","source","updated"))))


def save(user, category, value, source):
    if category not in OPTIONS or value not in OPTIONS[category]:
        raise serializers.ValidationError("Choose a supported learning preference.")
    if not user.ai_memory_enabled:
        raise serializers.ValidationError("Enable memory before saving.")
    user.ai_memories.update_or_create(category=category,defaults={"value":value,"source":source})


class Memory(APIView):
    def get(self, request, category=None):
        if category is not None:
            raise serializers.ValidationError('Use the memory list.')
        return state(request.user)

    @transaction.atomic
    def patch(self, request, category=None):
        if category is not None:
            raise serializers.ValidationError('Use the memory settings.')
        if not isinstance(request.data,dict) or type(request.data.get("enabled")) is not bool:
            raise serializers.ValidationError("Choose a memory setting.")
        user=User.objects.select_for_update().get(pk=request.user.pk)
        user.ai_memory_enabled=request.data["enabled"]
        user.save(update_fields=["ai_memory_enabled"])
        return state(user)

    @transaction.atomic
    def put(self, request, category=None):
        if category is not None:
            raise serializers.ValidationError('Use the memory list.')
        if not isinstance(request.data,dict) or not isinstance(request.data.get("category"),str):
            raise serializers.ValidationError("Choose a category.")
        user=User.objects.select_for_update().get(pk=request.user.pk)
        save(user,request.data["category"],request.data.get("value"),"settings")
        return state(user)

    @transaction.atomic
    def delete(self, request, category=None):
        user=User.objects.select_for_update().get(pk=request.user.pk)
        rows=user.ai_memories.all()
        if category is not None:
            rows=rows.filter(category=category)
        rows.delete()
        return state(user)


# Match intent separately from the data. A one-off example never changes preferences.
TEMP=r"\b(this time|this (particular )?(example|question|answer|problem|chat)|only today|for now|just once|ya veli|ya example|fakt|sirf|aaj|abhi)\b|इस बार|सिर्फ|फक्त|यावेळी|या उदाहरण|आजच"
FORGET=r"\b(forget|remove my|delete my|visar|visrun ja|bhul jao|bhool jao|hata do)\b|विसर|भूल जाओ|हटा दो|काढून टाक"
REMEMBER=r"\b(remember|save my|save this|from now on|always|i prefer|my preferred|my preference|update my|change my|switch my|karat ja|nehmi|nehemi|lakshat (thev|theva)|yaad rakho|hamesha|aage se|pudhe|ab se)\b|लक्षात ठेव|नेहमी|करत जा|यापुढे|याद रख|हमेशा|अब से|पसंद है|पसंती"
PRIVATE=r"password|passcode|credential|api.?key|secret|token|otp|@|https?://|phone|address|पासवर्ड|पत्ता|मोबाइल|गुप्त|संकेतशब्द|\d{5}|[a-z0-9_-]{28}"
CATEGORIES={
    "difficulty":r"struggl|difficult|weak|hard for me|trouble|samjat nahi|avghad|mushkil|कठीण|अडचण|समजत नाही|मुश्किल|दिक्कत",
    "placement":r"placement|campus|नोकरी|प्लेसमेंट",
    "goal":r"goal|prepar|aim|ध्येय|लक्ष्य|तयारी",
    "experience":r"level|experience|अनुभव|पातळी",
    "style":r"style|शैली",
    "programming":r"programming|coding language|प्रोग्रामिंग|कोडिंग",
    "language":r"language|भाषा|bhasha",
}
ALIASES={
    "Romanized Marathi":r"roman(?:ized)? marathi|marathi (?:in english|english script)|रोमन मराठी",
    "Marathi":r"मराठी", "Hindi":r"हिंदी|हिन्दी", "English":r"इंग्रजी|अंग्रेजी",
    "Python":r"पायथन|पायथॉन", "Java":r"जावा", "C++":r"सी प्लस प्लस",
    "Beginner":r"new to programming|नवशिक|शुरुआती|beginner",
    "Simple examples":r"simple|easy examples|सोप|आसान|sopya|saral",
    "Step by step":r"step-by-step|टप्प्याटप्प्याने|कदम दर कदम",
    "Detailed":r"detail|सविस्तर|विस्तार", "Concise":r"short|brief|थोडक्यात|संक्षेप",
    "Recursion":r"रिकर्शन|पुनरावृत्ती", "Dynamic programming":r"\bdp\b",
    "Learn DSA":r"\bdsa\b|data structures|डीएसए", "Campus placements":r"placement|प्लेसमेंट",
    "Coding interviews":r"coding interview|कोडिंग इंटरव्यू|कोडिंग मुलाखत",
    "Technical interviews":r"technical interview|तांत्रिक मुलाखत",
    "Internships":r"internship|इंटर्नशिप",
}


def parse(text):
    s=" ".join(text.casefold().split())
    if re.search(TEMP,s) or re.search(r"don't (remember|save|forget)|do not|never remember|मत रख|ठेवू नको|विसरू नको",s):
        return None
    if re.search(r"\b(?:don't|dont|never|cannot|can't|not|no longer)\b",s):
        return None
    if re.search(r"\balways\b",s) and not re.search(r"(?:^|please |you )always (?:use|give|show|respond|reply|explain|answer|write|teach)|remember|i prefer",s):
        return None
    forget=re.search(FORGET,s)
    if not forget and not re.search(REMEMBER,s):
        return None
    if re.search(PRIVATE,s) or len(s)>260 or "\n" in text:
        return ("blocked",None,None)
    if re.match(r"(what|why|how|can you tell|do you|does|why do you|did you)\b",s):
        return None
    if forget and re.search(r"all (my )?(memories|preferences)|everything|सर्व|सब कुछ",s):
        return ("clear",None,None)
    s=re.split(r"\binstead of\b|rather than|के बजाय|च्या ऐवजी",s)[0]
    s=re.split(r"\b(?:change|update|switch) my .+? to |->",s)[-1]
    category=next((k for k,v in CATEGORIES.items() if re.search(v,s)),None)
    if not forget and category=="difficulty" and re.search(r"programming language",s):
        return ("blocked",None,None)
    if forget and category:
        return ("forget",category,None)
    order=list(dict.fromkeys(([category] if category else [])+["language","programming","style","experience","goal","placement","difficulty"]))
    for k in order:
        matches=[]
        for v in OPTIONS[k]:
            pattern=r"(?<![a-z])"+re.escape(v.lower())+r"(?![a-z+#])"
            if re.search(pattern,s) or (v in ALIASES and re.search(ALIASES[v],s)):
                matches.append(v)
        if "Romanized Marathi" in matches:
            matches=["Romanized Marathi"]
        if len(matches)>1:
            return ("blocked",None,None)
        if matches:
            if k=="difficulty" and category!="difficulty":
                continue
            if k=="programming" and matches[0]=="Go" and not re.search(r"programming|golang|prefer go",s):
                continue
            return ("forget" if forget else "save",k,matches[0])
    return ("blocked",None,None) if forget or re.search(r"remember|save my|लक्षात ठेव|याद रख",s) else None


MESSAGES={
    "en":["Memory saved","Memory removed.","No matching memory.","Enable Memory Settings to save preferences.","Nothing saved. Choose a learning preference in Memory Settings.","Use Clear all in Memory Settings to confirm."],
    "mr":["पसंती जतन केली","पसंती काढली.","अशी पसंती नाही.","आधी Memory Settings मध्ये मेमरी सुरू करा.","काही जतन केले नाही. Memory Settings मध्ये पसंती निवडा.","Memory Settings मध्ये Clear all निवडा."],
    "hi":["पसंद सहेजी गई","पसंद हटा दी।","ऐसी कोई पसंद नहीं है।","पहले Memory Settings में मेमोरी चालू करें।","कुछ नहीं सहेजा। Memory Settings में पसंद चुनें।","Memory Settings में Clear all चुनें।"],
    "roman":["Pasanti lakshat thevli","Pasanti kadhli.","Ashi pasanti nahi.","Adhi Memory Settings madhye memory suru kara.","Kahi save kele nahi. Memory Settings madhye pasanti nivda.","Memory Settings madhye Clear all nivda."],
}


@transaction.atomic
def operate(uid,text,intent):
    action,category,value=intent
    s=text.lower()
    lang=("hi" if re.search("याद|हमेशा|हिंदी|भूल|मुझे|yaad|hamesha|bhool",s) else
          "mr" if re.search("[ऀ-ॿ]",s) else "roman" if re.search("mala|lakshat|karat ja|visar|madhe",s) else "en")
    msg=MESSAGES[lang]
    if action in ("blocked","clear"):
        return msg[4 if action=="blocked" else 5]
    user=User.objects.select_for_update().get(pk=uid)
    if action=="forget":
        rows=user.ai_memories.filter(category=category)
        if value:
            rows=rows.filter(value=value)
        return msg[1 if rows.delete()[0] else 2]
    if not user.ai_memory_enabled:
        return msg[3]
    updated=user.ai_memories.filter(category=category).exists()
    save(user,category,value,"chat")
    if updated and lang=="en":
        return "Memory updated. "+value
    return msg[0]+" · "+value


def relevant(user,text,planning):
    if not user.ai_memory_enabled or re.fullmatch(r"(hi+|hey+|hello+|thanks|how are you|नमस्कार|नमस्ते|कसा आहेस|kasa ahes)[ !?.,]*",text.lower()):
        return {}
    if re.fullmatch(r"(?:hi+|hey+|hello+|good morning|thanks|thank you)[!,. ]*(?:there|how are you|how are you doing|algosys)?[!?. ]*",text.lower()):
        return {}
    keys=["language","style","experience"]
    if planning or re.search(r"\b(?:practice|interview|goal|struggle|difficulty|plan|placement|revision|preferences)\b",text,re.I):
        keys.extend(["goal","placement","difficulty"])
    if planning or re.search(r"preference|code|program|example|implement|algorithm|complexity|explain|teach|stack|queue|array|tree|graph|search|recursion|sort|loop|function|dsa|समज|समझ|उदाहरण|कोड|shikav|samj",text,re.I):
        keys.append("programming")
    return dict(user.ai_memories.filter(category__in=keys).values_list("category","value"))

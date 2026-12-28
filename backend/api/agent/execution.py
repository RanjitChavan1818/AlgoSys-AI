import re
from api import account_answers, ai, learning_memory, mentor_intent
from api.knowledge import grounding
from api.mentor_tokens import estimate
from . import activities, adaptation, provider, routing as r
from .learning import visualizer
from .registry import Problems


def language(state):
    prefs=learning_memory.relevant(state["user"],state["text"],False)
    idx=account_answers.language(state["user"],state["text"].casefold())
    return ("English","Romanized Marathi","Marathi","Hindi")[idx] if idx else prefs.get("language","English")


def generate(state,instruction,data):
    if state["rounds"]>=3:
        raise ValueError("Generation budget")
    state["rounds"]+=1
    return provider.request(instruction,dict(data,language=language(state)))


def run(state,name,args):
    text=state["text"]
    course=state.get("course")
    prompt=state["answer"].prompt
    if name in adaptation.ADAPTIVE:
        return adaptation.run(state,name,args)
    if name in (r.PROFILE,r.PROGRESS):
        route=mentor_intent.Route("USER_PROFILE" if name==r.PROFILE else "LEARNING_PROGRESS",args.field)
        reply,_=account_answers.answer(prompt,route)
        return reply,None
    if name==r.SEARCH:
        refs=grounding.references("Explain "+args.topic,[],1600,lambda rows:estimate(str(rows)))
        state["refs"]=refs
        if r.PLAN in state["names"]:
            return "",None
        if not refs:
            return "I couldn't verify a matching lesson.",None
        if r.QUIZ in state["names"]:
            result=generate(state,"Return JSON with explanation (a brief explanation in the requested language citing only relevant [S1] style labels). No links.",
                            dict(topic=args.topic,references=[dict(label=x["label"],text=x["text"]) for x in refs[:2]]))
            return result["explanation"],None
        return "\n\n".join(x["title"]+" ["+x["label"]+"]" for x in refs[:3]),None
    if name==r.VISUAL:
        link=visualizer(text)
        return ("Open the visualizer and select "+link["title"]+".",link) if link else (
            "Available visualizers cover bubble, insertion and selection sort, plus linear and binary search.",None)
    if name==r.WEAK:
        topics=course.insights()
        state["weak"]=topics
        return ("Review these areas based on your latest distinct checks." if topics else
                "I need at least two distinct checks averaging below 60% to flag a module. Try a diagnostic quiz.",dict(topics=topics))
    if name==r.PRACTICE:
        if r.WEAK in state["names"]:
            if not state.get("weak"):
                return "",None
            args=args.model_copy(update=dict(topic=state["weak"][0]["topic"]))
        rows=[]
        if args.difficulty=="Any" and args.status=="unsolved":
            module=next((l.chapter.module for l in course.select(args.topic,args.module)),None)
            if module:
                engine=adaptation.Engine(state["user"],course)
                level=next(t["difficulty"] for t in engine.topics if t["id"]==module)
                rows=course.problems(args.model_copy(update={"difficulty":level}))
        if not rows:
            rows=course.problems(args)
        if not rows:
            return "I found no matching verified problems.",None
        return f"Found {len(rows)} matching problem(s).",dict(items=rows)
    if name==r.PLAN:
        plan=course.schedule(args,text,state["refs"])
        return (f"Your {args.days}-day draft is ready to review.",plan) if plan else ("No matching remaining lessons were found.",None)
    if name==r.QUIZ:
        data=args.model_dump()
        if state["refs"]:
            data["context"]=[ref["text"] for ref in state["refs"][:2]]
        result=generate(state,ai.instructions["quizzes"]+" Use the requested language. Each question must be unique with exactly one correct answer. Do not include hints or answers in the question or options.",data)
        rows=ai.validated_questions(result,data)
        if len({q["question"].casefold() for q in rows})!=args.count or any(len(set(q["options"]))!=4 for q in rows):
            raise ValueError()
        return "Choose one answer per question.",dict(**args.model_dump(),bank=rows,answers={},index=0)
    if name==r.INTERVIEW:
        if state["active"]:
            return "You already have an active interview in this chat. Resume it in its card or end it before starting another.",None
        if args.topic=="unspecified":
            return "Which topic and difficulty would you like for your interview?",None
        data=dict(**args.model_dump(),language=language(state),history=[],previous=[],state="active")
        if state["rounds"]>=3:
            raise ValueError()
        state["rounds"]+=1
        data["question"]=activities.question(data)
        return "Answer one question at a time. Feedback and scores are AI estimates.",data
    if name in (r.CODE,r.ERROR):
        review=name==r.CODE
        if not re.search(r"\n|[(){};=]|error:|traceback|exception:",text,re.I):
            blocks=next((q for q in state["history"] if "```" in q),None)
            if blocks:
                text+="\n"+blocks
        if not re.search(r"\n|[(){};=]|error:|traceback|exception:",text,re.I):
            return "Please paste the code and any error message.",None
        instruction=ai.instructions["review" if review else "explain-error"]+" Use the requested explanation language. Static analysis only. Return code without Markdown fences."
        if review:
            instruction+=" Cover logic, potential bugs, time and space complexity, edge cases, readability and optimization in separate sections."
        output=generate(state,instruction,dict(student_input=text))
        form=(ai.Review if review else ai.Explanation)(data=output)
        form.is_valid(raise_exception=True)
        data=dict(form.validated_data)
        language_hint=re.search(r"\b(python|java|cpp|javascript|typescript|c\+\+|c)(?!\w)",text.lower())
        data["syntax"]=language_hint[1].replace("c++","cpp") if language_hint else (
            "python" if re.search(r"\bdef |print\(",text) else "text")
        return "Static review · code was not executed." if review else "Error diagnosis · code was not executed.",data
    raise ValueError("Unknown tool")

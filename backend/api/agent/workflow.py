"""Acyclic graph. No checkpointer, model-controlled dispatch or cross-request state."""
import json
from time import monotonic
from typing import TypedDict
from django.db import transaction
from django.utils import timezone
from langgraph.graph import StateGraph, START, END
from api.knowledge import citations
from api.models import AIMessage, AIConversation, ChatActivity, Quiz, User
from api.mentor_intent import Route
from . import routing, execution, registry, activities
from .learning import Curriculum


class State(TypedDict,total=False):
    user: User
    conversation: str
    answer: AIMessage
    text: str
    route: Route
    history: list
    active: list
    names: list
    selected: list
    validated: list
    failures: dict
    results: list
    refs: list
    weak: list
    course: Curriculum
    rounds: int
    status: str
    error: str
    reply: str
    links: list


def validate_request(s):
    a=s["answer"]
    if (not s["user"].is_authenticated or not s["user"].is_active or
        a.conversation.user_id!=s["user"].pk or a.conversation_id!=a.prompt.conversation_id or
        str(a.conversation_id)!=s["conversation"] or a.prompt.role!="user" or not s["text"].strip()):
        raise PermissionError()
    return {"status":"validated","refs":[],"rounds":0}


def context(s):
    chat=s["answer"].conversation
    history=list(chat.messages.filter(role="user",pk__lt=s["answer"].prompt_id
        ).order_by("-pk").values_list("content",flat=True)[:4])
    active=list(ChatActivity.objects.filter(message__conversation=chat,kind="mock_interview",
                payload__state="active").values_list("pk",flat=True)[:1])
    return {"history":[q for q in history if len(q)<180],"active":active}


def intent(s):
    return {"names":routing.tools(s["text"],s["route"])}


def select(s):
    try:
        selected,rounds=routing.select(s)
        return {"selected":selected,"rounds":rounds}
    except Exception:
        return {"error":"Please specify the learning activity and topic."}


def validate_args(s):
    try:
        calls=s["selected"]
        if not 1<=len(calls)<=5 or len(set(n for n,_ in calls))!=len(calls):
            raise ValueError()
        validated=[(n,registry.validate(n,args)) for n,args in calls]
        return {"validated":validated,"names":[n for n,_ in validated]}
    except Exception:
        return {"error":"Check the requested values. Use 1–5 problems, 1–10 questions or 1–60 days with 10–300 minutes daily."}


def execute(s):
    results=[]
    failures={}
    if set(s["names"]) & {routing.PLAN,routing.WEAK,routing.PRACTICE}:
        s["course"]=Curriculum(s["user"])
    for name,args in s["validated"]:
        if not AIMessage.objects.filter(pk=s["answer"].pk,status="pending").exists():
            raise InterruptedError()
        tool=registry.TOOLS[name]
        started=monotonic()
        try:
            if tool.permission!="authenticated:self":
                raise PermissionError()
            reply,data=execution.run(s,name,args)
            if monotonic()-started>tool.timeout:
                raise TimeoutError()
            if not isinstance(reply,str) or data is not None and not isinstance(data,dict):
                raise ValueError()
            results.append((name,reply,data))
        except Exception as exc:
            failures[name]=type(exc).__name__
            results.append((name,tool.status.rstrip("…")+" failed. Please retry.",None))
    return {"results":results,"failures":failures,"refs":s["refs"],"rounds":s["rounds"]}


def validate_results(s):
    if len(s["results"])!=len(s["validated"]) or s["rounds"]>3 or len(json.dumps(s["results"]))>500000:
        return {"error":"The activity could not be verified. Try a smaller request."}
    return {"status":"checked"}


def failure(s):
    return {"results":[],"reply":s["error"],"refs":[]}


def respond(s):
    return {"reply":"\n\n".join(message for _,message,_ in s["results"] if message) or "No matching resources found."}


@transaction.atomic
def persist(s):
    answer=s["answer"]
    pending=AIMessage.objects.select_for_update().filter(pk=answer.pk,status="pending")
    if not pending.exists():
        raise InterruptedError()
    for name,_,data in s["results"]:
        if data is None:
            continue
        payload=data.copy()
        bank=payload.pop("bank",None)
        quiz=Quiz.objects.create(user=s["user"],questions=bank) if bank else None
        ChatActivity.objects.create(message=answer,kind=name,payload=payload,quiz=quiz)
    reply,links=citations.attach(answer,s["refs"],s["reply"])
    private=s["names"]==[routing.PROFILE] or s["names"]==[routing.PROGRESS]
    model="account:"+s["route"].field if private else "agent"
    if any(n==routing.INTERVIEW and args.topic=="unspecified" for n,args in s.get("validated",[])):
        model="agent:interview-details"
    pending.update(status="complete",model=model,content=reply,usage=dict(failures=s.get("failures",{}),tools=[n for n,_,_ in s["results"]],rounds=s["rounds"]))
    AIConversation.objects.filter(pk=answer.conversation_id).update(updated=timezone.now())
    return {"reply":reply,"links":links,"status":"complete"}


def build():
    g=StateGraph(State)
    nodes=[validate_request,context,intent,select,validate_args,execute,validate_results,respond,persist]
    for node in nodes+[failure]:
        g.add_node(node.__name__,node)
    g.add_edge(START,"validate_request")
    for a,b in zip(nodes,nodes[1:]):
        if a in (select,validate_args,validate_results):
            g.add_conditional_edges(a.__name__,lambda s:"failure" if s.get("error") else "ok",
                                    {"failure":"failure","ok":b.__name__})
        else:
            g.add_edge(a.__name__,b.__name__)
    g.add_edge("failure","persist")
    g.add_edge("persist",END)
    return g.compile()


GRAPH=build()


def stream(answer,route):
    from api.chat import event
    state=State(answer=answer,conversation=str(answer.conversation_id),user=answer.conversation.user,
                text=answer.prompt.content,route=route)
    for step in GRAPH.stream(state,config={"recursion_limit":15},stream_mode="updates"):
        if "validate_args" in step:
            for name,_ in step["validate_args"].get("validated",[]):
                yield event(status=registry.TOOLS[name].status)
        if "persist" in step:
            row=step["persist"]
            yield event(delta=row["reply"])
            yield event(done=True,sources=row["links"],cards=[activities.serialize(c) for c in answer.cards.select_related("quiz")])

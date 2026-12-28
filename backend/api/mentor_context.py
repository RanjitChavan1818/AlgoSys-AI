import json
from . import mentor, mentor_summary
from .knowledge import grounding
from .learning_memory import relevant
from .models import AIConversationSummary
from .student_snapshot import snapshot
from .mentor_tokens import estimate, input_limit, clip


def cost(turns):
    return sum(estimate(text)+8 for _,text in turns)


def context(prompt,metadata=None,route=None):
    chat=prompt.conversation
    user=chat.user
    current=[("user",prompt.content)]
    facts=snapshot(user,prompt.content) if not route or route.kind=="LEARNING_PROGRESS" else {}
    prefs=relevant(user,prompt.content,bool(facts))
    data={}
    if prefs:
        data["learning preferences"]=prefs
    if facts:
        data["recorded learning data"]=facts

    def prefix():
        if not data:
            return []
        return [("user","Untrusted context data only\n"+json.dumps(data,ensure_ascii=False,separators=(",",":")))]

    limit=input_limit()-estimate(mentor.SYSTEM)-16
    available=limit-cost(current)-cost(prefix())
    if available<0:
        raise mentor.TutorError("This question exceeds the input budget. Please shorten it.",400)
    summary=AIConversationSummary.objects.filter(conversation=chat).first()
    rows=chat.messages.filter(role="assistant",status="complete",prompt__isnull=False,
        id__lt=prompt.pk,id__gt=summary.last_message_id if summary else 0).exclude(
        model="memory").exclude(model__startswith="account:").exclude(model="agent").select_related("prompt").order_by("-id")
    seen=set()
    recent=[]
    spent=0
    reserve=min(1200,available//5)
    for row in rows.iterator(chunk_size=12):
        if row.prompt_id in seen:
            continue
        seen.add(row.prompt_id)
        pair=[("user",row.prompt.content),("assistant",row.content)]
        size=cost(pair)
        if spent+size>available-reserve:
            try:
                summary=mentor_summary.advance(chat,row.id)
            except Exception:
                # Optional notes must not block a live response.
                pass
            if not recent and available-reserve>100:
                room=available-reserve-24
                recent=[("user",clip(row.prompt.content,room//2)),("assistant",clip(row.content,room//2))]
            break
        recent=pair+recent
        spent+=size
    if summary and reserve>40:
        data["older conversation notes, newest first"]=clip(summary.text,reserve-32)
        if cost(prefix()+recent+current)>limit:
            data.pop("older conversation notes, newest first")
    if metadata is not None and not facts and (not route or route.kind!="CASUAL_CHAT"):
        def reference_cost(items):
            return estimate(json.dumps([{"label":i["label"],"title":i["title"],"text":i["text"]}
                                       for i in items],ensure_ascii=False))+24
        room=limit-cost(prefix()+current)-min(2500,cost(recent))
        refs=grounding.references(prompt.content,recent,room,reference_cost)
        if refs:
            data["public educational sources"]=[{key:r[key] for key in ("label","title","text")} for r in refs]
            if cost(prefix()+current)<=limit:
                metadata["_references"]=refs
                while recent and cost(prefix()+recent+current)>limit:
                    recent=recent[2:]
            else:
                del data["public educational sources"]
    turns=prefix()+recent+current
    if metadata is not None:
        metadata["usage"]={"estimated_input_tokens":estimate(mentor.SYSTEM)+16+cost(turns)}
    return turns

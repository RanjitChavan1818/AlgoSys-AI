"""Incremental extractive notes from evicted complete exchanges, scoped to one chat."""
import re
from django.db import transaction
from .models import AIConversation, AIConversationSummary
from .mentor_tokens import clip


def extract(question,answer):
    def tidy(s):
        return " ".join(s.split())
    parts=re.split(r"(?<=[.!?।])\s+|\n+",answer)
    highlights=[p for p in parts[1:] if re.search(
        r"approach|instead|choose|use |decid|complexity|next |unresolved|O\(|\?|\x60{3}|जटिलता|पुढे",p,re.I)]
    tail=" ".join(dict.fromkeys(highlights[-3:]))
    return "Q "+clip(tidy(question),100)+"\nA "+clip(tidy(parts[0]),80)+" "+clip(tidy(tail),80)


@transaction.atomic
def advance(chat,through):
    locked=AIConversation.objects.select_for_update().get(pk=chat.pk)
    previous=AIConversationSummary.objects.filter(conversation=locked).first()
    cursor=previous.last_message_id if previous else 0
    if cursor>=through:
        return previous
    rows=locked.messages.filter(id__gt=cursor,id__lte=through,role="assistant",
        status="complete",prompt__isnull=False).exclude(model="memory").exclude(model__startswith="account:").exclude(model="agent").select_related("prompt").order_by("-id")
    notes={}
    for row in rows[:32]:
        if row.prompt_id not in notes:
            notes[row.prompt_id]=extract(row.prompt.content,row.content)
    if not notes:
        return previous
    text="\n".join([*notes.values(),previous.text if previous else ""]).strip()
    result,_=AIConversationSummary.objects.update_or_create(conversation=locked,
        defaults={"text":clip(text,1200),"last_message_id":through})
    return result

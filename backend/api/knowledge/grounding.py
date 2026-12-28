import logging
from django.conf import settings
from api.models import KnowledgeChunk
from . import retrieval
from .citations import valid

log=logging.getLogger(__name__)


def references(question,history,room,cost):
    if room<80:
        return []
    result=[]
    try:
        query=retrieval.resolve(question,history)
        if not query:
            return []
        hits=retrieval.search(query)
        rows={c.pk:c for c in KnowledgeChunk.objects.filter(pk__in=[h[0] for h in hits],active=True)
              .defer("embedding", "search").select_related("document__lesson__chapter")}
        for pk,source,body in hits:
            chunk=rows.get(pk)
            if not chunk or chunk.text!=body or chunk.document.source!=source or not valid(chunk.document):
                continue
            item=dict(label="S"+str(len(result)+1),id=source,version=chunk.document.content_hash,
                      text=body,title=chunk.document.title)
            if cost(result+[item])<=min(settings.KNOWLEDGE_TOKENS,room):
                result.append(item)
    except Exception as exc:
        log.warning("Course retrieval unavailable (%s)",type(exc).__name__)
        return []
    return result

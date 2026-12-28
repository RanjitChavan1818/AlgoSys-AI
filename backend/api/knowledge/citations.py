"""Only canonical, current, server-owned routes may become source links."""
import re
from api.models import KnowledgeDocument, AIMessageSource
from .sources import route


def valid(doc):
    if not doc.active:
        return False
    lesson=doc.lesson
    slug=""
    if doc.kind in ("problem","lesson"):
        if not lesson or (lesson.chapter.module,lesson.chapter.slug)!=(doc.module,doc.chapter):
            return False
        slug=lesson.slug
        if doc.kind=="problem" and not any(
            doc.source==f"{doc.module}/{doc.chapter}/{slug}/problem/{p['id']}" for p in lesson.problems):
            return False
    return bool(doc.route) and doc.route==route(doc.kind,doc.source,doc.module,doc.chapter,slug)


def verified(ref):
    return (ref.route==ref.document.route and ref.version==ref.document.content_hash
            and valid(ref.document))


def public(refs):
    return [dict(label=r.label,title=r.title,route=r.route,kind=r.document.kind)
            for r in refs if verified(r)]


def sanitize(text,labels):
    text=re.sub(r"\[S(\d+)\]",lambda m:m[0] if m[0][1:-1] in labels else "",text)
    text=re.sub(r"\[([^\]\n]+)\]\([^)\n]+\)",r"\1",text)
    return re.sub(r"(?<![\w/])(?:https?://[^/\s]+)?/(?:learn|practice|visualizer|roadmap)\b[^\s<>\x60)\]]*",
                  "",text,flags=re.I)


def attach(answer,refs,text):
    docs={d.source:d for d in KnowledgeDocument.objects.filter(source__in=[r["id"] for r in refs])
          .select_related("lesson__chapter")}
    links=[]
    for item in refs:
        d=docs.get(item["id"])
        if d and d.content_hash==item["version"] and valid(d):
            links.append(AIMessageSource(message=answer,document=d,title=d.title,route=d.route,
                                         version=d.content_hash,label=item["label"]))
    cited=set(re.findall(r"\[(S\d+)\]",text))
    links=[r for r in links if r.label in cited] if cited else links[:1]
    if links:
        AIMessageSource.objects.bulk_create(links)
    return sanitize(text,{r.label for r in links}),public(links)

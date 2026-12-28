"""Prepare the entire snapshot before publishing it in one transaction."""
import json
import time
from collections import Counter
from django.contrib.postgres.search import SearchVector
from django.db import connection,transaction
from django.utils import timezone
from api.models import KnowledgeDocument as Doc, KnowledgeChunk as Chunk, KnowledgeIndexRun as Run
from .chunks import chunks
from .sources import documents,digest,expected_sources
from .embeddings import MODEL,VERSION,DIM,encode


def plan(stats):
    sources={}
    for doc in documents(stats):
        if not doc.url() or doc.source in sources:
            raise ValueError("Invalid source: "+doc.source)
        parts=list(chunks(doc,stats))
        if not parts:
            raise ValueError("Empty source: "+doc.source)
        version=digest(json.dumps([doc.source,doc.title,doc.url(),parts],sort_keys=True))
        sources[doc.source]=(doc,parts,version)
        stats[doc.kind]+=1
        stats["chunks"]+=len(parts)
    stats["documents"]=len(sources)
    stats["unique_vectors"]=len({p["content_hash"] for _,parts,_ in sources.values() for p in parts})
    return sources


def index(log,dry=False,rebuild=False):
    from django.conf import settings
    if settings.KNOWLEDGE_PROVIDER != "local-e5":
        raise ValueError("Index publication requires local-e5")
    started=time.monotonic()
    stats=Counter()
    if dry:
        plan(stats)
        log(json.dumps(stats,sort_keys=True))
        return
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_try_advisory_lock(72190312)")
        if not cursor.fetchone()[0]:
            raise RuntimeError("Knowledge indexing is already running")
    run=None
    try:
        run=Run.objects.create(status="running")
        sources=plan(stats)
        log(json.dumps(stats,sort_keys=True))
        run.processed=len(sources)
        existing=Doc.objects.in_bulk(field_name="source")
        compatible=Chunk.objects.filter(embedding_model=MODEL,version=VERSION,dimensions=DIM)
        cached={} if rebuild else dict(compatible.values_list("content_hash","id"))
        needed={p["content_hash"]:p["text"] for _,parts,_ in sources.values() for p in parts if p["content_hash"] not in cached}
        vectors={}
        keys=sorted(needed,key=lambda k:len(needed[k]))
        for i in range(0,len(keys),96):
            batch=keys[i:i+96]
            values=encode([needed[k] for k in batch])
            vectors.update(zip(batch,values.tolist(),strict=True))
            stats["generated"]=len(vectors)
            log(f"Embedded {len(vectors)}/{len(keys)} in {time.monotonic()-started:.1f}s")
        old={(d,p):(pk,h,active) for d,p,pk,h,active in compatible.values_list("document_id","position","pk","content_hash","active")}
        with transaction.atomic():
            if sources.keys()!=expected_sources():
                raise ValueError("Incomplete or changed course snapshot")
            active_ids=[]
            writes=[]
            for key,(doc,parts,version) in sources.items():
                db=existing.get(key)
                if not db or db.content_hash!=version or not db.active or db.lesson_id!=doc.lesson_id:
                    db,_=Doc.objects.update_or_create(source=key,defaults=dict(kind=doc.kind,title=doc.title,
                        lesson_id=doc.lesson_id,module=doc.module,chapter=doc.chapter,route=doc.url(),content_hash=version,active=True))
                for pos,p in enumerate(parts):
                    previous=old.get((db.pk,pos))
                    h=p["content_hash"]
                    if not rebuild and previous and previous[1]==h and previous[2] and key in existing and existing[key].content_hash==version:
                        active_ids.append(previous[0])
                        run.skipped+=1
                        continue
                    if h not in vectors:
                        vectors[h]=Chunk.objects.values_list("embedding",flat=True).get(pk=cached[h])
                    writes.append(Chunk(document=db,position=pos,embedding=vectors[h],embedding_model=MODEL,
                                        version=VERSION,dimensions=DIM,**p))
                    if previous:
                        run.updated+=1
                    else:
                        run.created+=1
            if writes:
                Chunk.objects.bulk_create(writes,batch_size=48,update_conflicts=True,
                    unique_fields=["document","position"],update_fields=["text","kind","language","difficulty","embedding",
                    "embedding_model","dimensions","content_hash","version","metadata","active"])
                ids=[w.pk for w in writes]
                Chunk.objects.filter(pk__in=ids).update(search=SearchVector("text",config="simple"))
                active_ids.extend(ids)
            if len(set(active_ids))!=stats["chunks"]:
                raise ValueError("Incomplete index")
            stats["retired_chunks"]=Chunk.objects.filter(active=True).exclude(pk__in=active_ids).update(active=False)
            stats["retired_docs"]=Doc.objects.filter(active=True).exclude(source__in=sources).update(active=False)
            run.status="complete"
            run.finished=timezone.now()
            stats["seconds"]=round(time.monotonic()-started,2)
            run.stats=dict(stats)
            run.save()
        log(f"Created {run.created}, updated {run.updated}, skipped {run.skipped}, generated {stats['generated']}, seconds {stats['seconds']}")
    except BaseException as exc:
        if run:
            Run.objects.filter(pk=run.pk).update(status="failed",error=type(exc).__name__,finished=timezone.now(),stats=dict(stats))
        raise
    finally:
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_unlock(72190312)")

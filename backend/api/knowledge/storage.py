"""Exact cosine over normalized vectors. Only public chunk data is cached."""
from functools import lru_cache
from django.contrib.postgres.search import SearchQuery, SearchRank
from django.db.models import F
from api.models import KnowledgeChunk, KnowledgeIndexRun
from .embeddings import MODEL, VERSION, DIM


def active():
    return KnowledgeChunk.objects.filter(active=True,document__active=True,
        embedding_model=MODEL,version=VERSION,dimensions=DIM)


@lru_cache(maxsize=1)
def snapshot(run):
    import numpy as np
    records={}
    vectors=[]
    for pk,source,title,kind,module,level,text,heading,vector in active().order_by("pk").values_list(
        "pk","document__source","document__title","document__kind","document__module","difficulty",
        "text","metadata__section","embedding").iterator(chunk_size=128):
        records[pk]=(source,title,kind,module,level,text,heading)
        vectors.append(vector)
    return records,np.asarray(vectors,dtype=np.float32)


def current():
    run=KnowledgeIndexRun.objects.filter(status="complete").order_by("-id").values_list("pk",flat=True).first()
    return snapshot(run) if run else ({},None)


def cosine(matrix,query):
    import numpy as np
    return np.concatenate([np.einsum("ij,j->i",matrix[i:i+512],query)
                           for i in range(0,len(matrix),512)])


def keyword(words):
    if not words:
        return {}
    query=SearchQuery(" | ".join(words),search_type="raw",config="simple")
    return dict(active().filter(search=query).annotate(weight=SearchRank(F("search"),query))
                .values_list("pk","weight"))

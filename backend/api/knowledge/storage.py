"""Exact cosine over normalized vectors. Only public chunk data is cached."""
from threading import Lock
from functools import lru_cache
from django.contrib.postgres.search import SearchQuery, SearchRank
from django.db.models import Count, F, Window
from api.models import KnowledgeChunk, KnowledgeIndexRun
from .embeddings import MODEL, VERSION, DIM


def active():
    return KnowledgeChunk.objects.filter(active=True,document__active=True,
        embedding_model=MODEL,version=VERSION,dimensions=DIM)


_lock = Lock()


@lru_cache(maxsize=1)
def snapshot(run, semantic):
    fields = ["pk", "document__source", "document__title", "document__kind",
              "document__module", "difficulty", "text", "metadata__section"]
    rows = active().order_by("pk")
    records = {}
    matrix = None
    if semantic:
        import numpy as np
        # Size and data come from the same statement even during a new publication.
        rows = rows.annotate(total=Window(Count("pk")))
        fields.extend(["embedding", "total"])
    for i, row in enumerate(rows.values_list(*fields).iterator(chunk_size=64)):
        records[row[0]] = row[1:8]
        if semantic:
            if matrix is None:
                matrix = np.empty((row[9], DIM), dtype=np.float32)
            matrix[i] = row[8]
    if matrix is not None:
        matrix.flags.writeable = False
    return records, matrix


def current(semantic=False):
    # Index publication and completion are atomic. Serialize cold cache fills.
    with _lock:
        run = KnowledgeIndexRun.objects.filter(status="complete").order_by("-id").values_list("pk", flat=True).first()
        return snapshot(run, semantic) if run else ({}, None)


def cosine(matrix, query):
    import numpy as np
    return np.einsum("ij,j->i", matrix, query)


def keyword(words):
    if not words:
        return {}
    query=SearchQuery(" | ".join(words),search_type="raw",config="simple")
    return dict(active().filter(search=query).annotate(weight=SearchRank(F("search"),query))
                .values_list("pk","weight"))

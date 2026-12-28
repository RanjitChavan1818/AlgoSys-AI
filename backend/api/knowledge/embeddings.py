"""Local-only E5. Provision the pinned snapshot once, outside the request path."""
import os
from functools import lru_cache
from threading import RLock

from django.conf import settings

REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
MODEL = "intfloat/multilingual-e5-small@" + REVISION
VERSION = "e5-v1"
DIM = 384
LOCK = RLock()


def directory():
    if settings.KNOWLEDGE_PROVIDER != "local-e5":
        raise ValueError("Local E5 provider disabled")
    path = settings.BASE_DIR / ".venv" / "models" / REVISION
    if not (path/"tokenizer.json").is_file():
        raise FileNotFoundError("Provision the pinned multilingual E5 model first")
    return str(path)


@lru_cache(maxsize=1)
def tokenizer():
    from tokenizers import Tokenizer
    t = Tokenizer.from_file(directory() + "/tokenizer.json")
    t.no_truncation()
    t.no_padding()
    return t


@lru_cache(maxsize=1)
def encoder():
    import torch
    from sentence_transformers import SentenceTransformer
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    model = SentenceTransformer(directory(), device="cpu", local_files_only=True)
    if model.get_embedding_dimension()!=DIM or model.max_seq_length<512:
        raise ValueError("Unexpected E5 model")
    return model


def encode(texts, query=False):
    import numpy as np
    prefix = "query: " if query else "passage: "
    inputs = [prefix+t for t in texts]
    if any(len(x.ids)>512 for x in tokenizer().encode_batch(inputs)):
        raise ValueError("E5 input exceeds 512 tokens")
    with LOCK:
        vectors = encoder().encode(inputs, batch_size=16, normalize_embeddings=True,
                                   convert_to_numpy=True, show_progress_bar=False)
    if vectors.shape!=(len(inputs),DIM) or not np.allclose(np.linalg.norm(vectors,axis=1),1,atol=.001):
        raise ValueError("Invalid local embeddings")
    return vectors

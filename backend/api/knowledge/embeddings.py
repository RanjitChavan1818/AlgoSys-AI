"""E5 providers share prefixes and tokenizer. Only local-e5 publishes vectors."""
import hashlib
import os
from functools import lru_cache
from threading import RLock

from django.conf import settings

from .artifacts import REVISION, TOKENIZER_HASH, GRAPH_HASH
MODEL = "intfloat/multilingual-e5-small@" + REVISION
VERSION = "e5-v1"
DIM = 384
LOCK = RLock()


def directory():
    if settings.KNOWLEDGE_PROVIDER == "onnx-e5":
        return str(settings.BASE_DIR / "e5-cache" / REVISION)
    if settings.KNOWLEDGE_PROVIDER != "local-e5":
        raise ValueError("Local E5 provider disabled")
    path = settings.BASE_DIR / ".venv" / "models" / REVISION
    if not (path/"tokenizer.json").is_file():
        raise FileNotFoundError("Provision the pinned multilingual E5 model first")
    return str(path)


@lru_cache(maxsize=1)
def _tokenizer(path):
    from tokenizers import Tokenizer
    t = Tokenizer.from_file(path)
    t.no_truncation()
    t.no_padding()
    return t


def tokenizer():
    with LOCK:
        return _tokenizer(directory() + "/tokenizer.json")


@lru_cache(maxsize=1)
def _session():
    from pathlib import Path
    root = Path(directory())
    for name, digest in [("portable.onnx", GRAPH_HASH), ("tokenizer.json", TOKENIZER_HASH)]:
        with (root / name).open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                raise ValueError("Invalid ONNX artifact")
    import onnxruntime as ort
    options = ort.SessionOptions()
    options.intra_op_num_threads = options.inter_op_num_threads = 1
    options.enable_cpu_mem_arena = False
    options.enable_mem_pattern = False
    options.add_session_config_entry("session.disable_prepacking", "1")
    return ort.InferenceSession(str(root / "portable.onnx"), options, providers=["CPUExecutionProvider"])


def portable(inputs):
    import numpy as np
    session = _session()
    vectors = []
    for text in inputs:
        tokens = tokenizer().encode(text)
        if len(tokens.ids) > 512:
            raise ValueError("ONNX input exceeds E5 limit")
        mask = np.asarray([tokens.attention_mask], dtype=np.int64)
        data = {"input_ids": np.asarray([tokens.ids], dtype=np.int64),
                "attention_mask": mask, "token_type_ids": np.zeros_like(mask)}
        hidden = session.run(None, {i.name: data[i.name] for i in session.get_inputs()})[0]
        vector = np.average(hidden[0], axis=0, weights=mask[0].astype(np.float32))
        vectors.append(vector / np.linalg.norm(vector))
    return np.asarray(vectors, dtype=np.float32)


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
    if settings.KNOWLEDGE_PROVIDER == "onnx-e5":
        with LOCK:
            vectors = portable(inputs)
    elif settings.KNOWLEDGE_PROVIDER != "local-e5":
        raise ValueError("Embeddings disabled")
    elif any(len(x.ids)>512 for x in tokenizer().encode_batch(inputs)):
        raise ValueError("E5 input exceeds 512 tokens")
    else:
        with LOCK:
            vectors = encoder().encode(inputs, batch_size=16, normalize_embeddings=True,
                                   convert_to_numpy=True, show_progress_bar=False)
    if vectors.shape!=(len(inputs),DIM) or not np.allclose(np.linalg.norm(vectors,axis=1),1,atol=.001):
        raise ValueError("Invalid local embeddings")
    return vectors

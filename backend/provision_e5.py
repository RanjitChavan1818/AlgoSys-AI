"""Build-only portable CPU graph. Never called by web processes."""
import hashlib
from pathlib import Path
from urllib.request import urlopen
from shutil import copyfileobj

from api.knowledge.artifacts import REVISION, TOKENIZER_HASH, GRAPH_HASH

root = Path(__file__).resolve().parent / "e5-cache" / REVISION
root.mkdir(parents=True, exist_ok=True)


def valid(path, digest):
    if not path.is_file():
        return False
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() == digest


def fetch(name, digest):
    path = root / Path(name).name
    if not valid(path, digest):
        tmp = path.with_suffix(".part")
        with urlopen(f"https://huggingface.co/intfloat/multilingual-e5-small/resolve/{REVISION}/{name}",
                     timeout=120) as response, tmp.open("wb") as out:
            copyfileobj(response, out)
        if not valid(tmp, digest):
            raise ValueError("E5 download integrity failure")
        tmp.replace(path)
    return path


if __name__ == "__main__":
    fetch("tokenizer.json", TOKENIZER_HASH)
    graph = root / "portable.onnx"
    if not valid(graph, GRAPH_HASH):
        from onnxruntime.quantization import quantize_dynamic, QuantType
        source = fetch("onnx/model.onnx", "ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665")
        tmp = root / "building.onnx"
        quantize_dynamic(source, tmp, weight_type=QuantType.QUInt8, op_types_to_quantize=["MatMul", "Gather"])
        if not valid(tmp, GRAPH_HASH):
            raise ValueError("Unexpected export. Check pinned toolchain.")
        tmp.replace(graph)
        source.unlink()
    print("Validated E5 CPU artifacts")

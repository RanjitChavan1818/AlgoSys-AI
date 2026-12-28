"""Run in a fresh Python process per provider, with psutil installed. No live AI calls."""
import time
import os
import sys
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
from types import SimpleNamespace

import psutil

process = psutil.Process()
phase = "startup"
peaks = {}
stop = threading.Event()


def sample():
    while not stop.is_set():
        name = phase
        child = 0
        for proc in process.children(recursive=True):
            try:
                child += proc.memory_info().rss
            except psutil.Error:
                pass
        total = child + process.memory_info().rss
        peaks[name] = max(peaks.get(name, 0), total)
        peaks["children"] = max(peaks.get("children", 0), child)
        stop.wait(.01)


def run(name, fn):
    global phase
    previous = phase
    phase = name
    start = time.perf_counter()
    result = fn()
    ms = (time.perf_counter() - start) * 1000
    rss = process.memory_info().rss
    peaks[name] = max(peaks.get(name, 0), rss)
    print(f"{name}: {ms:.1f} ms, end {rss/2**20:.1f} MiB, tree peak {peaks[name]/2**20:.1f} MiB", flush=True)
    phase = previous
    return result


def startup():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    from config.wsgi import application
    from django.urls import get_resolver
    get_resolver().url_patterns
    return application


def question(text):
    from api.knowledge import grounding
    refs = grounding.references(text, [], 2000, lambda rows: sum(len(r["text"]) for r in rows)//4)
    if not refs:
        raise RuntimeError("Expected verified course references")
    return refs


def parallel(text):
    from django.db import connections
    try:
        return question(text)
    finally:
        connections.close_all()


def stream():
    from api import mentor
    part = SimpleNamespace(text="fixture", thought=False)
    candidate = SimpleNamespace(content=SimpleNamespace(parts=[part]), finish_reason=None)
    chunk = SimpleNamespace(usage_metadata=None, candidates=[candidate])
    with patch.object(mentor, "settings", return_value=("offline", "fixture")), patch.object(
        mentor, "verify"
    ), patch.object(mentor, "client") as client:
        client.return_value.__enter__.return_value.models.generate_content_stream.return_value = [chunk]*50
        turns = [("user", str(question("Explain Binary Search")))]
        assert len(list(mentor.stream(turns, {}))) == 50


def review():
    from api import code_mentor
    data = dict(summary="fixture", issues=[], complexity=None, edge_cases=[],
                suggestions=[], corrected_code="", limitations=[])
    with patch.object(code_mentor.provider, "request", return_value=data):
        code_mentor.analyze(None, dict(explanation_language="English", code="print(1)", mode="review"))


def quiz():
    from api import ai
    data = dict(topic="Arrays", count=5, difficulty="Easy")
    row = dict(question="fixture", options=list("abcd"), answer=0, explanation="fixture")
    message = dict(content=json.dumps(dict(questions=[row]*5)))
    with patch.object(ai, "urlopen") as response:
        response.return_value.__enter__.return_value.read.return_value = json.dumps(dict(choices=[dict(message=message)]))
        ai.validated_questions(ai.generate("quizzes", data, "offline"), data)


def python_judge():
    from api.practice_runner import Monty, python_case
    with Monty(max_processes=1, request_timeout=6) as engine:
        for _ in range(5):
            assert not python_case(engine, "def solve(lines): return len(lines)", "a\nb")["exitCode"]


def javascript_judge():
    from api.practice_runner import javascript
    rows = javascript("function solve(lines){return lines.length}", [["a","b"]]*10)
    assert len(rows) == 10 and all(not row["exitCode"] for row in rows)


if __name__ == "__main__":
    thread = threading.Thread(target=sample, daemon=True)
    thread.start()
    run("startup", startup)
    from django.test import Client
    from django.conf import settings
    from api.knowledge import embeddings
    print(settings.KNOWLEDGE_PROVIDER)
    assert run("health", lambda: Client(HTTP_HOST="localhost").get("/api/health/")).status_code == 200
    assert not {"torch", "onnxruntime", "sentence_transformers"}.intersection(sys.modules)
    questions = ["Explain Binary Search", "How does BFS work?", "Explain KMP", "DFS graph traversal"]
    original = embeddings.encode
    def first_encode(*args, **kwargs):
        return run("cold encode", lambda: original(*args, **kwargs))
    with patch.object(embeddings, "encode", first_encode):
        run("first", lambda: question(questions[0]))
    if settings.KNOWLEDGE_PROVIDER == "onnx-e5":
        assert embeddings._session.cache_info().currsize == 1, "ONNX unavailable"
    run("second", lambda: question(questions[1]))
    run("20 sequential", lambda: [question(q) for q in questions*5])
    with ThreadPoolExecutor(max_workers=4) as pool:
        run("4 concurrent", lambda: list(pool.map(parallel, questions)))
    for task in (stream, review, quiz, python_judge, javascript_judge):
        run(task.__name__, task)
    stop.set()
    thread.join()
    print("Tree peak %.1f MiB, child peak %.1f MiB" % (max(peaks.values())/2**20, peaks["children"]/2**20))
    print("Loaded", sorted({"torch","onnxruntime","sentence_transformers","numpy"} & sys.modules.keys()))

"""Execution adapters. Only student source and one input per guest, never answers."""
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.request import Request, urlopen
from pydantic_monty import Monty, MontyError
from .course_runner import LIMITS
from .practice_cases import render

UNAVAILABLE="Execution service unavailable. Please try again."
ERRORS={"Compilation Error","Runtime Error","Time Limit Exceeded","Memory Limit Exceeded","Output Limit Exceeded"}
LIMIT=256000


class Unavailable(Exception):
    pass


def python_case(engine,code,text):
    start=time.perf_counter()
    row=dict(stdout="",stderr="",exitCode=0)
    overflow=False

    def write(stream,s):
        nonlocal overflow
        if len(s)+len(row[stream])>32000:
            overflow=True
            raise ValueError("Output limit exceeded")
        row[stream]+=s
    try:
        limits=dict(LIMITS,max_memory=48000000,max_feed_duration_secs=1.5,max_turn_duration_secs=1.5)
        with engine.checkout(limits=limits) as session:
            session.feed_run(code+"\nNone",print_callback=write)
            value=session.feed_run("solve(case_lines)",inputs={"case_lines":text.split("\n")},print_callback=write)
        if type(value) in (int,bool,str,type(None)) or (type(value)==list and len(value)<=10000 and all(type(n)==int for n in value)):
            row["actual"]=render(value)
        else:
            row["actual"]="null"
            row["stderr"]+="Expected a boolean, integer or list of integers."
    except (MontyError,ValueError,OverflowError,TypeError) as exc:
        detail=str(exc)
        status="Runtime Error"
        if type(exc).__name__=="MontySyntaxError":
            status="Compilation Error"
            detail="SyntaxError: "+detail
        elif detail.startswith("TimeoutError:"):
            status="Time Limit Exceeded"
        elif detail.startswith("MemoryError:"):
            status="Memory Limit Exceeded"
        if isinstance(exc,MontyError):
            lines=re.findall(r'File "<python-input-0>", line (\d+)',exc.display()[:6000])
            if lines:
                row["line"]=int(lines[-1])
        row.update(exitCode=1,status=status,stderr=detail[:500])
    if overflow or len(row.get("actual",""))>LIMIT:
        row.update(exitCode=1,status="Output Limit Exceeded",actual="")
    row["timeMs"]=round((time.perf_counter()-start)*1000,2)
    return row


def javascript(code,inputs):
    script=Path(__file__).resolve().parents[1]/"judge"/"quick.cjs"
    env={k:os.environ[k] for k in ("PATH","SYSTEMROOT","WINDIR") if k in os.environ}
    result=subprocess.run(["node","--max-old-space-size=96",str(script)],cwd=script.parent,
        env=env,input=json.dumps(dict(code=code,inputs=inputs)).encode(),capture_output=True,
        timeout=20,check=True)
    return json.loads(result.stdout)


def native(language,code,text):
    """Opt-in self-hosted Judge0 CE. The operator must disable guest network access."""
    base=os.getenv("PRACTICE_JUDGE_URL","").rstrip("/")
    if not base:
        raise Unavailable()
    token=os.getenv("PRACTICE_JUDGE_TOKEN","")
    headers={"Content-Type":"application/json"}
    if token:
        headers["X-Auth-Token"]=token
    lang=int(os.getenv("PRACTICE_"+language.upper()+"_ID","62" if language=="java" else "54"))
    data=dict(language_id=lang,source_code=code,stdin=text+"\n",cpu_time_limit=2,wall_time_limit=4,
              memory_limit=262144,max_file_size=512,enable_network=False,redirect_stderr_to_stdout=False)
    req=Request(base+"/submissions?wait=true&base64_encoded=false",data=json.dumps(data).encode(),headers=headers)
    with urlopen(req,timeout=12) as resp:
        r=json.loads(resp.read(1200000))
    status=r["status"]["id"]
    if type(status)!=int or status not in (3,5,6,7,8,9,10,11,12,14):
        raise Unavailable()
    row=dict(stdout=r["stdout"] if r["stdout"] is not None else "",
             stderr=r["stderr"] if r["stderr"] is not None else "",exitCode=r["exit_code"])
    if r.get("time") is not None:
        row["timeMs"]=float(r["time"])*1000
    if r.get("memory") is not None:
        row["memoryKb"]=r["memory"]
    if status==3:
        if r.get("exit_signal") or row["exitCode"]!=0 or r.get("message"):
            raise Unavailable()
        row["actual"]=row["stdout"]
    else:
        row["status"]={5:"Time Limit Exceeded",6:"Compilation Error",7:"Runtime Error",8:"Output Limit Exceeded"}.get(status,"Runtime Error")
        if row["stderr"]=="" and status==7:
            row["stderr"]="Segmentation Fault"
        if status==6:
            row["stderr"]=r["compile_output"] or "Compilation failed"
        if status!=6 and re.search("OutOfMemoryError|bad_alloc|Memory limit exceeded",row["stderr"],re.I):
            row["status"]="Memory Limit Exceeded"
        match=re.search(r"(?:Main\.java|main\.cpp):(\d+)(?::(\d+))?",row["stderr"])
        if match:
            row.update(line=int(match[1]),column=int(match[2] or 1))
    if len(row["stdout"])>LIMIT:
        row.update(status="Output Limit Exceeded",actual="",stdout="")
    return row


def execute(language,code,inputs):
    try:
        if language=="javascript":
            return javascript(code,inputs)
        rows=[]
        if language=="python":
            with Monty(max_processes=1,request_timeout=6) as engine:
                for text in inputs:
                    row=python_case(engine,code,text)
                    rows.append(row)
                    if row["exitCode"]:
                        break
        else:
            for text in inputs:
                row=native(language,code,text)
                rows.append(row)
                if "status" in row:
                    break
        return rows
    except Exception as exc:
        raise Unavailable() from exc

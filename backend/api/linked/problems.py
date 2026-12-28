"""Compose runnable lessons from trusted repository sources only."""
import ast
from pathlib import Path
from django.utils.text import slugify

ROOT=Path(__file__).parent
STRUCTURES=(ROOT/"structures.py").read_text(encoding="utf8")
BLOCKS={
"GAP":"fast=c.head;slow=c.head;for _ in range(k):;    if not fast:;        slow=None;        break;    fast=fast.next;if k==0:;    slow=None;while fast and slow:;    fast=fast.next;    slow=slow.next",
"FLOYD":"slow=c.head;fast=c.head;meet=None;while fast and fast.next:;    slow=slow.next;    fast=fast.next.next;    if slow is fast:;        meet=slow;        break",
"REV":"def rev(p):;    previous=None;    while p:;        following=p.next;        p.next=previous;        previous=p;        p=following;    return previous",
"GROUPS":"dummy=Node(0);dummy.next=c.head;before=dummy;while True:;    end=before;    for _ in range(k):;        end=end.next;        if not end:;            break;    if not end:;        break;    stop=end.next;    previous=stop;    current=before.next;    tail=current;    while current is not stop:;        q=current.next;        current.next=previous;        previous=current;        current=q;    before.next=end;    before=tail;emit(dummy.next)",
"MERGE":"def merge(p,q):;    dummy=Node(0);    tail=dummy;    while p and q:;        if p.value<=q.value:;            tail.next=p;            p=p.next;        else:;            tail.next=q;            q=q.next;        tail=tail.next;    tail.next=p if p else q;    return dummy.next",
"LRU":"front=Node(0);back=Node(0);front.next=back;back.prev=front;items={};def unlink(p):;    p.prev.next=p.next;    p.next.prev=p.prev;for x in values:;    if x in items:;        p=items[x];        unlink(p);    else:;        p=Node(x);        items[x]=p;    p.next=front.next;    p.prev=front;    front.next.prev=p;    front.next=p;    if len(items)>k:;        old=back.prev;        unlink(old);        items.pop(old.value);out=[];p=front.next;while p is not back:;    out.append(p.value);    p=p.next;show(out)",
}
BASE="""def read():
    line = input()
    return [] if line == "EMPTY" else list(map(int,line.split()))

def show(values):
    print(" ".join(str(x) for x in values) if values else "EMPTY")

def emit(p):
    result = []
    while p:
        result.append(p.value)
        p = p.next
    show(result)"""
SPECIAL={
"cycle":"i=int(input());if i>=0:;    c.tail.next=c.at(i)",
"intersect":"b=Chain(read());shared=Chain(read());if c.tail:;    c.tail.next=shared.head;else:;    c.head=shared.head;if b.tail:;    b.tail.next=shared.head;else:;    b.head=shared.head",
"random":"links=read();nodes=[];p=c.head;while p:;    nodes.append(p);    p=p.next;for i,t in enumerate(links):;    nodes[i].random=nodes[t] if t>=0 else None",
"child":"p=c.head;while p:;    p.child=None;    p=p.next;for _ in range(int(input())):;    i=int(input());    child=Chain(read(),True);    c.at(i).child=child.head;    p=child.head;    while p:;        p.child=None;        p=p.next",
"pair":"b=Chain(read())","digits":"b=Chain(read())",
"edit":"i,x=map(int,input().split())","pos":"i=int(input())","value":"x=int(input())",
"sorted":"x=int(input())","range":"i,j=map(int,input().split())",
"step":"k=int(input())","positive":"k=int(input())","cache":"k=int(input())"
}
FORMATS={
"plain":"","pos":"Then an index i.","value":"Then an integer x.","edit":"Then i and x on one line.",
"sorted":"The list is nondecreasing. Then read x.","range":"Then inclusive indices i j.",
"step":"Then k from 0 to 100.","positive":"Then k from 1 to 100.",
"cycle":"Then the index linked from the tail, or -1 for no cycle. Only -1 for empty.",
"intersect":"Three lists on three lines, private prefix A, private prefix B, then one shared suffix.",
"pair":"Two sorted lists on separate lines.","many":"First read K (0–8), then K sorted lists, one per line.",
"random":"Second line gives one random destination per node, as an index or -1 for null. Use EMPTY for zero nodes.",
"child":"Then a count of child chains. For each read a distinct top-level parent index and a child list on separate lines. Child lists have no children.",
"digits":"Two nonempty lists of base-ten digits, least significant first. No leading zeros except zero itself.",
"cache":"Then capacity from 0 to 10."
}
CASES={
"cycle":["8 4 8 2/1","EMPTY/-1","1/0","1/-1","1 1/-1","1 1/0","2 3/1","-1 2 3 4/0","1 2 3 4/3"],
"intersect":["1 2/3/7 9","EMPTY/EMPTY/EMPTY","1/1/EMPTY","EMPTY/4/2","EMPTY/EMPTY/1","1/EMPTY/2 2","-1 0 4/4/7","1 2 3/2 3/EMPTY"],
"random":["7 7 4/2 -1 0","EMPTY/EMPTY","1/0","1/-1","2 2/1 0","4 5/-1 -1","3 2 1/1 1 1","-4 7 9 2/3 0 2 1"],
"pair":["1 3/2 4","EMPTY/EMPTY","1/EMPTY","EMPTY/-2","1/1","2 3/0 1","-3 -1/-2 0","1 1/1 1 2"],
"many":["3/1 4 5/1 3 4/2 6","0","1/EMPTY","2/1/EMPTY","3/EMPTY/-1 2/3","1/1 2 3","2/1 1/1","4/-3/1/0/-2 1"],
"digits":["2 4 3/5 6 4","0/0","9/1","9 9/1","0/9 9","1 2/9 9 9","5/5","9 1/1 8"],
"child":["1 2 3/1/1/8 9","EMPTY/0","1/0","1/1/0/2","4 3/2/0/1/1/5","-2 3/1/1/EMPTY","7 7/1/0/7 7","1 2 3/2/2/9/0/5 6"],
"cache":["1 2 1 3/2","EMPTY/0","1/0","1/1","1 1/2","2 3 1/5","-2 1 -2/1","1 2 3 1 4/3"],
}
SAMPLES=["3 1 3 2","EMPTY","1","-2","1 2","2 1","5 5","-3 0 -3","2 2 2","1 2 1","1 2 2 1","3 4 5 6 7"]
ARGS={"value":[3,0,1,-2,0,1,5,-3,2,1,2,7],"pos":[1,0,0,1,-1,1,2,0,2,1,3,6],
      "edit":["1 9","0 1","1 0","0 -4","-1 2","2 7","3 2","0 6","2 1","1 5","3 8","4 0"],
      "range":["1 3","0 0","0 0","0 1","0 1","1 0","-1 1","1 2","0 2","1 1","0 3","2 5"],
      "step":[2,1,0,1,2,3,1,2,5,3,2,12]}


def rows(name):
    for row in (ROOT/name).read_text(encoding="utf8").splitlines():
        if row.strip():
            yield row.split("|")


def cases(fmt):
    if fmt in CASES:
        return CASES[fmt]
    result=[]
    for j,raw in enumerate(SAMPLES):
        if fmt=="plain":
            result.append(raw)
            continue
        if fmt=="sorted" and raw!="EMPTY":
            raw=" ".join(map(str,sorted(map(int,raw.split()))))
        arg=ARGS[{"positive":"step","sorted":"value"}.get(fmt,fmt)][j]
        result.append(raw+"/"+str(max(1,arg) if fmt=="positive" else arg))
    return result


def source(key,fmt,body):
    double=key in ("both","splice","dedup","double","cache")
    circular=key in ("ring","double","games")
    setup=f"values=read();c=Chain(values,{double},{circular})"
    if fmt=="many":
        setup="heads=[Chain(read()).head for _ in range(int(input()))]"
    elif fmt=="cache":
        setup="values=read();k=int(input())"
    elif fmt in SPECIAL:
        setup+=";"+SPECIAL[fmt]
    program=(setup+";"+";".join(BLOCKS.get(t,t) for t in body.split(";"))).replace(";","\n")
    # Keep only the methods used by this example, including their dependencies.
    tree=ast.parse(STRUCTURES)
    needed={"__init__"}
    methods=tree.body[-1].body
    for _ in range(len(methods)):
        code=program+"\n"+"\n".join(ast.unparse(m) for m in methods if m.name in needed)
        more={m.name for m in methods if "."+m.name+"(" in code}
        if more<=needed:
            break
        needed.update(more)
    tree.body[-1].body=[m for m in methods if m.name in needed]
    helpers=BASE if "emit(" in program else BASE.split("\ndef emit")[0]
    return ast.unparse(ast.Module(body=tree.body[1:],type_ignores=[]))+"\n"+helpers+"\n"+program


def tasks():
    from .oracles import expected
    for number,(key,level,fmt,title,prompt,hint,body) in enumerate(rows("tasks.txt"),1):
        code=source(key,fmt,body)
        checks=[]
        raw_cases=cases(fmt)
        if title=="Reverse Linked List":
            raw_cases=["1 2 3 4 5",*raw_cases]
        for raw in raw_cases:
            checks.append(dict(input=raw.replace("/","\n"),output=expected(number,raw)))
        contract="One list on the first line. " if fmt not in ("many","pair","digits","intersect") else ""
        bounds=contract+FORMATS[fmt]+" Each list has 0–32 space-separated integers (−100 to 100) unless restricted above. Use EMPTY for an empty list. Indices start at 0. Print lists with single spaces or EMPTY."
        yield key,dict(id="linked-"+slugify(title),title=title,statement=prompt,bounds=bounds,hint=hint,
                       solution=code,sample=checks[0],tests=checks[1:],difficulty={"E":"Easy","M":"Medium","H":"Hard"}[level])

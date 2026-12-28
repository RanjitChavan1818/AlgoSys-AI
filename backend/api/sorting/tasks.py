from pathlib import Path
from django.utils.text import slugify
from api.arrays.tasks import problems

ROOT=Path(__file__).parent
MERGE="def merge(l,r):;    out=[];    i=0;    j=0;    while i<len(l) and j<len(r):;        if l[i]<=r[j]:;            out.append(l[i]);            i+=1;        else:;            out.append(r[j]);            j+=1;    return out+l[i:]+r[j:]"
SIFT="def sift(i,n):;    while 2*i+1<n:;        c=2*i+1;        if c+1<n and a[c+1]>a[c]:;            c+=1;        if a[i]>=a[c]:;            break;        swap(i,c);        i=c"
BLOCKS={"MERGE":MERGE,"MERGECOUNT":MERGE.replace("        if l[i]","        ticks[0]+=1;        if l[i]"),
        "SIFT":SIFT,"MINSIFT":SIFT.replace(">", "<"),
        "BUILD":"for root in range(len(a)//2-1,-1,-1):;    sift(root,len(a))"}
INPUTS=["4 1 3 2","7","0 0 0","-3 -1 0 2","5 4 3 2 1","-2 4 -2 1 0","2 1","1 2","1 5 2 4 2 1","100 -100 0 100","8 6 7 3 4 5 1","4 1 2 4 3","9 1 2 3 4 5 6 7 8"]


def rows(name):
    for line in (ROOT/name).read_text(encoding="utf8").splitlines():
        if line.strip():
            yield line.split("|")


def oracle(kind,a):
    n=len(a)
    order=sorted(a)
    indices=sorted(range(n),key=lambda i:a[i])
    if kind=="bubblecount":
        passes=min(n-1,1+max(i-rank for rank,i in enumerate(indices)))
        return sum(n-i-1 for i in range(passes))
    if kind=="mergecount":
        if n<2:
            return 0
        m=n//2
        # The last comparison consumes the last member of the first exhausted run.
        limit=min(max(indices.index(i) for i in group) for group in (range(m),range(m,n)))
        return limit+1+oracle(kind,a[:m])+oracle(kind,a[m:])
    if kind=="max":
        b=a.copy()
        i=b.index(max(b))
        b[0],b[i]=b[i],b[0]
        return b
    return {
        "asc":order,"desc":order[::-1],"indices":indices,"two":order[:2],
        "inv":sum(v>w for i,v in enumerate(a) for w in a[i+1:]),
        "pair":sorted(a[:2])+a[2:],"pairs":sum((sorted(a[i:i+2]) for i in range(0,n,2)),[]),
        "ranks":[sum(x<=v for x in a[:i]) for i,v in enumerate(a)],
        "minima":[min(a[:i+1]) for i in range(n)],
        "width":[2**i for i in range((n-1).bit_length())] or [0],
        "pivot":sum(v<=a[-1] for v in a)-1,
        "median":sorted([a[0],a[(n-1)//2],a[-1]])[1],
        "bands":[sum(x<a[0] for x in a),a.count(a[0]),sum(x>a[0] for x in a)],
        "parent":max(((i-1)//2 for i in range(1,n)),default=-1),
        "valid":"YES" if all(v>=child for i,v in enumerate(a) for child in a[2*i+1:2*i+3]) else "NO",
        "second":order[-2] if n>=2 else "NONE",
    }[kind]


def tasks(example):
    shared={p["title"]:p for _,_,p in problems(example)}
    for key,title,*fields in rows("tasks.txt"):
        if not fields:
            yield key,shared[title]
            continue
        prompt,hint,source,kind=fields
        body=";".join(BLOCKS.get(token,token) for token in source.split(";"))
        if "swap(" in body:
            body="def swap(i,j):;    a[i],a[j]=a[j],a[i];"+body
        code="a=list(map(int,input().split()))\n"+body.replace(";","\n")
        cases=[]
        for raw in INPUTS:
            result=oracle(kind,list(map(int,raw.split())))
            expected=" ".join(map(str,result)) if isinstance(result,list) else str(result)
            cases.append(dict(input=raw,output=expected))
        yield key,dict(title=title,id="sort-"+slugify(title),statement=prompt,hint=hint,
            bounds="Read one line of 1–20 space-separated integers from −100 to 100. Separate output values by single spaces.",
            sample=cases[0],tests=cases[1:],solution=code,
            difficulty="Easy" if key in ("bubble","selection","insertion") else "Medium")

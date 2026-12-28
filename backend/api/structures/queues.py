from collections import deque
from .bank import FORMATS,READ
blocks={}
formats={**FORMATS,
"R":("First line positive k up to 10, second line 1–12 positive integers up to 20.",["2/4 3 2","1/6","3/1 1","1/1 2 3 4","4/2 6 3 2","2/2 2 2","3/8 7 5 9 1"],"k=int(input());"+READ),
"N":("Read one integer n from 1 to 32.",["5","1","2","7","10","16","31"],"n=int(input())")}
def oracle(title,raw):
    if title=="Binary tickets":
        return [bin(i)[2:] for i in range(1,int(raw)+1)]
    if title=="Unique stream":
        return [next((c for c in raw[:i] if raw[:i].count(c)==1),"_") for i in range(1,len(raw)+1)]
    if title in ("FIFO log","Priority log","Stack rotation","Two stacks FIFO","Double removal"):
        q=[]
        out=[]
        for t in raw.split():
            if t!="P": q.append(int(t))
            elif not q: out.append("NONE")
            else: out.append(q.pop(q.index(min(q)) if title=="Priority log" else -1 if title=="Stack rotation" or (title=="Double removal" and len(out)%2) else 0))
        return out
    k=int(raw.split("/")[0]) if "/" in raw else 0
    line=raw.split("/")[-1]
    a=[] if line=="EMPTY" else list(map(int,line.split()))
    n=len(a)
    if title=="Round robin":
        return sorted(range(n),key=lambda i:((a[i]-1)//k,i))
    if title=="Josephus order":
        out=[]
        i=0
        while a:
            i=(i+k-1)%len(a)
            out.append(a.pop(i))
        return out
    return {
        "Service order":a,"Queue endpoints":[a[0],a[-1]] if a else [],
        "After two departures":a[2:],"Capacity losses":max(n-k,0),
        "Tail slots":max(k-n,0),"Last arrivals":a[max(0,n-k):],
        "Deque weave":a[1::2][::-1]+a[::2],"Priority drain":sorted(a),
        "Reverse waiting line":a[::-1],"Reverse prefix":a[:k][::-1]+a[k:],
        "Interleave pairs":[x for pair in zip(a[:n//2],a[n//2:]) for x in pair]+(a[-1:] if n%2 else []),
        "Window peaks":[max(a[i:i+k]) for i in range(n-k+1)] if k else [],
        "Window lows":[min(a[i:i+k]) for i in range(n-k+1)] if k else []
    }[title]

"""Independent small-input oracles for the course fixtures."""
from itertools import combinations
from math import isqrt
from statistics import median


def expected(fmt,title,stdin):
    lines=stdin.splitlines()
    if fmt=="T":
        return str(lines[1].find(lines[0]))
    if fmt=="I":
        return str(isqrt(int(stdin)))
    if fmt=="N":
        return str(float(median(list(map(int,stdin.split())))))
    if fmt in "GH":
        x=int(lines[0])
        grid=[list(map(int,line.split())) for line in lines[2:]]
        for i,row in enumerate(grid):
            if x in row:
                return "YES" if fmt=="H" else f"{i} {row.index(x)}"
        return "NO" if fmt=="H" else "-1 -1"
    if fmt=="B":
        lines.reverse()
    a=list(map(int,lines[-1].split()))
    if fmt=="V":
        if title=="First negative number":
            return next((str(v) for v in a if v<0),"NONE")
        repeat=title=="Earliest repeating element"
        return next((str(v) for v in a if (a.count(v)>1)==repeat),"NONE")
    if fmt=="M":
        return str(min(a))
    if fmt=="P":
        return str(a.index(max(a)))
    if fmt=="U":
        return str(next(v for v in a if a.count(v)==1))
    x=int(lines[0])
    if fmt=="K":
        return str(next(speed for speed in range(1,max(a)+1) if sum(-(-v//speed) for v in a)<=x))
    if fmt=="C":
        return str(max(min(b-a for a,b in zip(group,group[1:])) for group in combinations(a,x)))
    if fmt in "DEF":
        if fmt=="E" and x>len(a):
            return "-1"
        costs=[]
        for cuts in combinations(range(1,len(a)),min(x,len(a))-1):
            edges=(0,*cuts,len(a))
            costs.append(max(sum(a[i:j]) for i,j in zip(edges,edges[1:])))
        return str(min(costs))
    hits=[i for i,v in enumerate(a) if v==x]
    if title=="Find an element":
        return "YES" if hits else "NO"
    if title=="All matching indices":
        return " ".join(map(str,hits)) or "-1"
    if title=="Sorted multiplicity":
        return str(len(hits))
    if title in ("Lower bound","Search insert position"):
        return str(sum(v<x for v in a))
    if title=="Upper bound":
        return str(sum(v<=x for v in a))
    if title=="Floor and ceiling":
        floor=max((v for v in a if v<=x),default="NONE")
        ceiling=min((v for v in a if v>=x),default="NONE")
        return f"{floor} {ceiling}"
    return str(hits[-1 if title.startswith("Last") else 0] if hits else -1)

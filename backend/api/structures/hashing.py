from collections import Counter
from itertools import combinations
from .bank import FORMATS,READ,ARRAYS
formats={**FORMATS,"M":("Read capacity k from 2 to 9 then 0–32 integers from −100 to 100.",[str(i%5+2)+"/"+a for i,a in enumerate(ARRAYS)],"k=int(input());"+READ),
"P":("Read 0–32 integers from −100 to 100 on each of two lines.",[a+"/"+b for a,b in zip(ARRAYS,ARRAYS[::-1])],READ+";b=a;"+READ+";a,b=b,a"),
"S":("Read two lowercase words of lengths 1–30 on separate lines.",["ababa/ab","a/a","bb/ab","cat/act","egg/add","ab/aa","aba/aba","aaaa/aa","b/abc"],"s=input();t=input()")}
blocks={"COUNT":"d={};for x in a: d[x]=d.get(x,0)+1",
"LINEAR":"table=[None]*k;for x in a:;    for i in range(k):;        j=(x+i)%k;        if table[j] is None or table[j]==x:;            table[j]=x;            break"}
def oracle(title,raw):
    if title in ("Anagram test","Isomorphism","Anagram starts","Exact matches"):
        s,t=raw.split("/")
        return {"Anagram test":int(sorted(s)==sorted(t)),"Isomorphism":int(len(s)==len(t) and all((s[i]==s[j])==(t[i]==t[j]) for i,j in combinations(range(min(len(s),len(t))),2))),
        "Anagram starts":[i for i in range(len(s)) if sorted(s[i:i+len(t)])==sorted(t)],
        "Exact matches":[i for i in range(len(s)) if s.startswith(t,i)]}[title]
    if title=="Distinct window": return max(j-i for i,j in combinations(range(len(raw)+1),2) if len(set(raw[i:j]))==j-i)
    def vals(s): return [] if s=="EMPTY" else list(map(int,s.split()))
    first,_,line=raw.rpartition("/")
    if title in ("Common values","Combined values","Exclusive values"):
        a,b=set(vals(first)),set(vals(line))
        return sorted({"Common values":a&b,"Combined values":a|b,"Exclusive values":a^b}[title])
    a=vals(line)
    k=int(first or 1)
    n=len(a)
    counts=Counter(a)
    buckets=Counter(x%k for x in a) if k else {}
    ranges=[(sum(a[i:j]),j-i) for i,j in combinations(range(n+1),2)]
    if title=="Linear slots":
        table={}
        for x in a:
            if x not in table.values() and len(table)<k:
                j=min(set(range(k))-table.keys(),key=lambda i:(i-x)%k)
                table[j]=x
        return [table.get(i,"_") for i in range(k)]
    runs=[j-i for i,j in combinations(range(len(counts)+1),2) if sorted(counts)[j-1]-sorted(counts)[i]==j-i-1]
    return {"Bucket IDs":[x%k for x in a] if k else [],"Occupied buckets":len(buckets),"Collision arrivals":n-len(buckets),
    "Rehashed positions":[x%(2*k) for x in a] if k else [],"Moved entries":sum(x%k!=x%(2*k) for x in a) if k else 0,
    "Distinct count":len(counts),"Sorted frequencies":[a.count(x) for x in sorted(counts)],
    "Longest chain":max(buckets.values(),default=0),"Repeated keys":sorted(x for x in counts if counts[x]>1),
    "First singleton":next((x for x in a if a.count(x)==1),"NONE"),"Strict majority":next((x for x in a if a.count(x)*2>n),"NONE"),
    "Pair count":sum(x+y==k for x,y in combinations(a,2)),"Nearby duplicates":int(any(a[i]==a[j] and j-i<=k for i,j in combinations(range(n),2))),
    "Consecutive length":max(runs,default=0),"Target ranges":sum(x==k for x,l in ranges),"Longest target":max([0]+[l for x,l in ranges if x==k]),
    "Divisible ranges":sum(x%k==0 for x,l in ranges) if k else 0}[title]

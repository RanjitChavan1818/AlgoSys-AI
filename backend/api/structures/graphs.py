from itertools import combinations
from .bank import FORMATS

data=["5 5/0 1 3/0 2 1/2 1 1/1 3 2/2 3 6","1 0","3 0","3 3/0 1 0/1 2 1/2 0 2","4 3/1 2 3/2 1 2/3 0 1","4 4/0 1 5/0 2 2/2 1 1/1 3 1","5 4/0 1 2/1 2 2/3 4 1/2 0 2","4 3/3 2 2/2 1 2/1 0 2","2 1/0 1 9"]
und=[s for s in data if "2 1 2/3 0" not in s]
neg=data+["3 3/0 1 -2/1 2 1/2 0 0","4 3/0 1 -1/2 3 -2/3 2 1","3 2/0 1 -3/1 2 1"]
read="n,m=map(int,input().split());e=[list(map(int,input().split())) for _ in range(m)];g=[[] for _ in range(n)];for u,v,w in e:;    g[u].append(v)"
def spec(kind,inputs):
    return ("First line n m with 1–8 vertices, 0–12 edges. Next m lines u v w in input order. Simple "+("undirected" if kind=="U" else "directed")+" graph on 0..n−1. Integer weights "+("−9" if kind=="N" else "0")+" to 9. Ignore weights unless requested.",inputs,read+(";    g[v].append(u)" if kind=="U" else ""))
formats={k:spec(k,s) for k,s in [("D",data),("U",und),("N",neg)]}
blocks={
"BFS":"d=[-1]*n;d[0]=0;q=[0];i=0;while i<len(q):;    u=q[i];    i+=1;    for v in g[u]:;        if d[v]<0:;            d[v]=d[u]+1;            q.append(v)",
"DFS":"order=[];def walk(u):;    order.append(u);    for v in g[u]:;        if v not in order: walk(v);walk(0)",
"DIJK":"d=[999]*n;d[0]=0;done=[];for step in range(n):;    best=999;    u=-1;    for v in range(n):;        if v not in done and d[v]<best:;            best=d[v];            u=v;    if u<0: break;    done.append(u);    for x,y,w in e:;        if x==u: d[y]=min(d[y],best+w)",
"BF":"d=[999]*n;d[0]=0;for i in range(n):;    changed=False;    for u,v,w in e:;        if d[u]!=999 and d[u]+w<d[v]:;            changed=True;            d[v]=d[u]+w;    if not changed: break",
"FW":"d=[[999]*n for _ in range(n)];for i in range(n): d[i][i]=0;for u,v,w in e: d[u][v]=w;for k in range(n):;    for i in range(n):;        for j in range(n):;            if d[i][k]!=999 and d[k][j]!=999: d[i][j]=min(d[i][j],d[i][k]+d[k][j])",
"PRIM":"used=[];weights=[];for start in range(n):;    if start in used: continue;    used.append(start);    while True:;        best=999;        for u,v,w in e:;            if (u in used)!=(v in used) and w<best:;                best=w;                x=v if u in used else u;        if best==999: break;        used.append(x);        weights.append(best)",
"DSU":"parent=list(range(n));def find(i):;    while i!=parent[i]:;        parent[i]=parent[parent[i]];        i=parent[i];    return i;weights=[];for w,u,v in sorted([(w,u,v) for u,v,w in e]):;    x=find(u);    y=find(v);    if x!=y:;        parent[x]=y;        weights.append(w)",
"KAHN":"deg=[0]*n;for u,v,w in e: deg[v]+=1;q=[i for i in range(n) if not deg[i]];order=[];while q:;    u=min(q);    q.remove(u);    order.append(u);    for v in g[u]:;        deg[v]-=1;        if deg[v]==0: q.append(v)",
"REACH":"reach=[];for start in range(n):;    q=[start];    i=0;    while i<len(q):;        for v in g[q[i]]:;            if v not in q: q.append(v);        i+=1;    reach.append(q)"
}

def oracle(title,raw):
    head,*lines=raw.split("/")
    n,m=map(int,head.split())
    e=[tuple(map(int,l.split())) for l in lines]
    V=range(n)
    g=[[v for u,v,w in e if u==i] for i in V]
    def groups(edges,skip=-1):
        labels=[{i} for i in V if i!=skip]
        for u,v,w in edges:
            if skip in (u,v): continue
            a,b=[next(z for z in labels if i in z) for i in (u,v)]
            if a!=b:
                a.update(b)
                labels.remove(b)
        return labels
    groups0=groups(e)
    c=len(groups0)
    forest=min((sorted(w for u,v,w in s) for s in combinations(e,n-c) if len(groups(s))==c),key=sum)
    indeg=[sum(i in a for a in g) for i in V]
    deg=[len(g[i])+indeg[i] for i in V]
    dist=[[float("inf")]*n for i in V]
    hops=[-1]*n
    bfs=[]
    dfs=[]
    def visit(path,cost):
        i,j=path[0],path[-1]
        dist[i][j]=min(dist[i][j],cost)
        if i==0:
            if j not in dfs: dfs.append(j)
            if hops[j]<0 or len(path)-1<hops[j]: hops[j]=len(path)-1
        for u,v,w in e:
            if u==j:
                if v==i: dist[i][i]=min(dist[i][i],cost+w)
                if v not in path: visit(path+[v],cost+w)
    for i in V: visit([i],0)
    for level in V:
        for i in ([0] if not level else [v for u in bfs[:] if hops[u]==level-1 for v in g[u]]):
            if hops[i]==level and i not in bfs: bfs.append(i)
    d=dist[0]
    finite=lambda x:x!=float("inf")
    neg=any(finite(d[i]) and dist[i][i]<0 for i in V)
    cyc=any(finite(dist[v][u]) for u,v,w in e)
    scc=[{j for j in V if finite(dist[i][j]) and finite(dist[j][i])} for i in V]
    order=[]
    while len(order)<n:
        options=[i for i in V if i not in order and all(u in order for u,v,w in e if v==i)]
        if not options: break
        order.append(min(options))
    return {
    "Degrees":deg,"Incoming":indeg,"Outgoing":list(map(len,g)),"Isolated IDs":[i for i in V if not deg[i]],
    "First row":[int(i in g[0]) for i in V],"Transpose neighbors":[u for u,v,w in e if v==0],"Edge budget":n*(n-1)//2-m,
    "BFS order":bfs,"Hop counts":hops,"Last layer":max(hops),"Reachable vertices":len(bfs),
    "DFS order":dfs,"Component count":c,"Two colors":int(any(all(((b>>u)^(b>>v))&1 for u,v,w in e) for b in range(2**n))),
    "Travel labels":[x if finite(x) else -1 for x in d],"Delay":max(d) if all(map(finite,d)) else -1,
    "Last fare":d[-1] if finite(d[-1]) else -1,"Reachable negative cycle":int(neg),
    "Signed fares":"CYCLE" if neg else [x if finite(x) else "INF" for x in d],
    "Any negative cycle":int(any(dist[i][i]<0 for i in V)),"All pairs total":sum(x for a in dist for x in a if finite(x)),
    "Forest cost":sum(forest),"Tree budget":sum(forest) if c==1 else -1,"Bottleneck":max(forest,default=0),
    "Forest weights":forest,"Redundant count":m-n+c,"Set sizes":sorted(map(len,groups0)),"Joining links":c-1,
    "Schedule":order if not cyc else "CYCLE","Feasible":int(not cyc),"Initial courses":[i for i in V if not indeg[i]],
    "SCC count":len({frozenset(s) for s in scc}),"Mutual partners":sorted(scc[0]),
    "Critical links":[i for i in range(m) if len(groups(e[:i]+e[i+1:]))>c],
    "Cut vertices":[i for i in V if len(groups(e,i))>c]
    }[title]

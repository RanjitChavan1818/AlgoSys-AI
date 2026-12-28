from collections import deque
from .bank import READ

samples=["4 2 6 1 3 5 7","EMPTY","0","1 null 2 3","-5 -8 -2","3 1 6 null 4","1 1 1","1 2 2 3 4 4 3","8 3 null 2 null 1","2 null 3 null 4","-3 -5 7 null null 6","2 1","9 2 7 4 null null 8"]
bounds="Compact level order with up to 20 nodes (−100 to 100). Give left then right for each real parent. Use null for gaps, omit trailing nulls. EMPTY means no tree."
setup='line=input();tokens=[] if line=="EMPTY" else line.split();a=[];l=[];r=[];if tokens: a.append(int(tokens[0]));p=1;i=0;while i<len(a):;    for side in [l,r]:;        if p<len(tokens) and tokens[p]!="null":;            side.append(len(a));            a.append(int(tokens[p]));        else: side.append(-1);        p+=1;    i+=1;root=0 if a else -1'
bst=[samples[i] for i in [0,1,2,4,8,9,10,11]]
formats={"T":(bounds,samples,setup),
"B":("Strict BST. "+bounds,bst,setup),
"K":("First line target k in −100..100. Next line a strict BST. "+bounds,[str(k)+"/"+s for k,s in zip([4,1,-2,-4,9,3,0,1],bst)],"k=int(input());"+setup),
"V":("Read 0–20 integer keys from −100 to 100 in insertion order.",["5 2 1 3 7","EMPTY","1","3 3 2","-1 -4 2 0","4 3 2 1","1 2 3 4","2 2 2"],READ)}
blocks={
"HEIGHT":"def h(i):;    if i<0: return -1;    return 1+max(h(l[i]),h(r[i]))",
"LEVELS":"levels=[];q=[] if root<0 else [root];while q:;    levels.append([a[i] for i in q]);    nxt=[];    for i in q:;        for j in [l[i],r[i]]:;            if j>=0: nxt.append(j);    q=nxt",
"INORDER":"out=[];def visit(i):;    if i<0: return;    visit(l[i]);    out.append(a[i]);    visit(r[i]);visit(root)",
}


def oracle(title,raw):
    data=raw.split("/")[-1]
    k=int(raw.split("/")[0]) if "/" in raw else 0
    tokens=[] if data=="EMPTY" else data.split()
    if title=="Distinct BST keys": return sorted(set(map(int,tokens)))
    if title=="Heap departures": return sorted(map(int,tokens))
    # Binary path strings independently identify positions, including holes.
    paths=deque([""])
    d={}
    for t in tokens:
        path=paths.popleft()
        if t!="null":
            d[path]=int(t)
            paths.extend([path+"0",path+"1"])
    a=list(d.values())
    leaves=[p for p in d if p+"0" not in d and p+"1" not in d]
    height=max(map(len,d),default=-1)
    levels=[[v for p,v in d.items() if len(p)==i] for i in range(height+1)]
    inorder=[d[p] for p in sorted(d,key=lambda p:p.replace("1","2")+"1")]
    def depth(p):
        return max([len(s)-len(p) for s in d if s.startswith(p)],default=-1)
    def between(p,q):
        while not q.startswith(p):
            yield p
            p=p[:-1]
        for i in range(len(p),len(q)+1): yield q[:i]
    routes=[list(between(p,q)) for p in d for q in d]
    sums=[sum(d[x] for x in between("",p)) for p in leaves]
    return {
        "Node count":len(d),"Leaves":[d[p] for p in leaves],"Tree degree":max([0]+[int(p+"0" in d)+int(p+"1" in d) for p in d]),
        "Full shape":int(all((p+"0" in d)==(p+"1" in d) for p in d)),
        "Complete shape":int(all(int("1"+p,2)==i+1 for i,p in enumerate(d))),
        "Perfect shape":int(len(d)==2**(height+1)-1),
        "Level values":a,"Last node":a[-1] if a else "EMPTY",
        "Mirror levels":[v for g in levels for v in reversed(g)],
        "Height":height,"Internal count":len(d)-len(leaves),"Tree sum":sum(a),
        "Tree extremes":[min(a),max(a)] if a else [],
        "Balanced":int(all(abs(depth(p+"0")-depth(p+"1"))<=1 for p in d)),
        "Symmetric":int(all(d.get(p.translate(str.maketrans("01","10")))==v for p,v in d.items())),
        "Preorder":[d[p] for p in sorted(d)],"Inorder":inorder,"Postorder":[d[p] for p in sorted(d,key=lambda p:p+"2")],
        "Zigzag":[v for i,g in enumerate(levels) for v in g[::1 if i%2==0 else -1]],
        "Left view":[g[0] for g in levels],"Right view":[g[-1] for g in levels],"Reverse levels":[v for g in reversed(levels) for v in g],
        "Contains key":int(k in a),"Minimum key":min(a,default="EMPTY"),
        "Strict validation":int(inorder==sorted(set(a))),
        "Floor key":max((v for v in a if v<=k),default="NONE"),
        "Ceiling key":min((v for v in a if v>=k),default="NONE"),
        "Descending keys":sorted(a,reverse=True),
        "Diameter":max([0]+[len(s)-1 for s in routes]),
        "Best path":max((sum(d[x] for x in s) for s in routes),default="EMPTY"),
        "Nearest leaf":min(map(len,leaves),default=-1),
        "Branch sums":sums,"Min heap check":int(all(d[p[:-1]]<=v and int("1"+p,2)==i+1 for i,(p,v) in enumerate(d.items()) if p)),
        "AVL check":int(inorder==sorted(set(a)) and all(abs(depth(p+"0")-depth(p+"1"))<=1 for p in d))
    }[title]

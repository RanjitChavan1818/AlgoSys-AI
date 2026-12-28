from pathlib import Path
from django.utils.text import slugify
ROOT=Path(__file__).parent
ARRAYS=["4 2 2 5 1","EMPTY","8","0","-2 -2 -1","1 2 3 4","5 4 3 2","2 2 2","5 -3 2 -2 8 -10","0 2 0 4 1 3","2 1 5 6 2 3","1 0 1 0 1"]
EVENTS=["3 1 P 2 P P P","P","1","1 2 3 4 P P P P","2 2 P P","P P 0 P","-2 0 -4 P","7 1 5 9 2 P P"]
FORMATS={
"A":("Read one line of 0–32 integers from −100 to 100.",ARRAYS),
"H":("Read 0–32 heights from 0 to 100.",[a for a in ARRAYS if "-" not in a]),
"Z":("Read 0–32 nonzero signed integers of magnitude at most 100.",["5 10 -5","EMPTY","8 -8","-1","10 2 -5","-2 -1 1 2","3 4 -9","1 -1 1","5 -4 -5 2"]),
"K":("Read k from 0 to 32 on line one, then 0–32 integers from −100 to 100.",[str(k)+"/"+a for k,a in zip([2,0,0,1,3,2,4,1,5,3,9,0],ARRAYS)]),
"O":("Read 1–32 tokens. Integers from −100 to 100 add an item. P requests removal.",EVENTS),
"B":("Read 1–64 characters from ()[]{}.",["()[]{}","(]","([)]","([])","(","}","{}[]","((()))","[[]"]),
"X":("Read space-separated postfix tokens, 1–12 digits as operands and binary + - * operators.",["7 3 2 * -","8","5 3 -","3 5 -","1 2 + 3 *","0 8 *","9 2 1 - -"]),
"Y":("Read space-separated prefix tokens, 1–12 digits as operands and binary + - * operators.",["- 7 * 3 2","8","- 5 3","- 3 5","* + 1 2 3","* 0 8","- 9 - 2 1"]),
"W":("Read one word of 1–64 lowercase English letters.",["abbaca","a","aa","abba","azxxzy","aaaaa","abc","aabbcc"]),
"D":("Read valid lowercase text with single-digit repeats 1–9 and square brackets. Both input and expanded output have 1–100 characters.",["3[a2[c]]","abc","1[a]","2[ab]3[c]","a2[b]d","2[3[x]]","9[z]"]),
}
SHOW='def show(values):;    print(" ".join(str(v) for v in values) or "EMPTY")'
READ='line=input();a=[] if line=="EMPTY" else list(map(int,line.split()))'


def rows(module,suffix=""):
    for line in (ROOT/(module+suffix+".txt")).read_text(encoding="utf8").splitlines():
        if line.strip():
            yield line.split("|")


def stack_expected(title,raw):
    if title in ("Evaluate prefix","Evaluate postfix"):
        fmt="X" if "postfix" in title else "Y"
        return str([1,8,2,-2,9,0,8][FORMATS[fmt][1].index(raw)])
    if title=="Decode nested repetitions":
        return ["accaccacc","abc","a","ababccc","abbd","xxxxxx","zzzzzzzzz"][FORMATS["D"][1].index(raw)]
    if title=="Valid Parentheses":
        for _ in range(len(raw)):
            raw=raw.replace("()","").replace("[]","").replace("{}","")
        return str(not raw).lower()
    if title=="Cancel neighboring pairs":
        for _ in range(len(raw)):
            for i in range(len(raw)-1):
                if raw[i]==raw[i+1]:
                    raw=raw[:i]+raw[i+2:]
                    break
        return raw or "EMPTY"
    if title in ("Bounded stack events","Undo log","Min stack history"):
        s=[]
        out=[]
        for token in raw.split():
            if token=="P":
                out.append(s.pop() if s else "UNDER")
            elif title=="Bounded stack events" and len(s)==3:
                out.append("FULL")
            else:
                s.append(int(token))
            if title=="Min stack history":
                if token=="P": out.pop()
                out.append(min(s,default="NONE"))
        return s if title=="Undo log" else out
    line=raw.split("/")[-1]
    a=[] if line=="EMPTY" else list(map(int,line.split()))
    n=len(a)
    if title=="Asteroid collisions":
        while True:
            for i in range(len(a)-1):
                if a[i]>0>a[i+1]:
                    v,w=a[i:i+2]
                    a[i:i+2]=[v] if v>-w else [w] if v<-w else []
                    break
            else: return a
    return {
        "Pop order":a[::-1],"Peek without removal":[a[-1],n] if n else [],"Stack after two pops":a[:-2],
        "Rejected pushes":max(0,n-int(raw.split("/")[0])) if "/" in raw else 0,
        "Linked stack endpoints":a[::-1]+[n],
        "Next greater values":[next((x for x in a[i+1:] if x>v),"NONE") for i,v in enumerate(a)],
        "Previous smaller values":[next((x for x in a[:i][::-1] if x<v),"NONE") for i,v in enumerate(a)],
        "Daily temperatures":[next((j-i for j in range(i+1,n) if a[j]>v),0) for i,v in enumerate(a)],
        "Stock spans":[i-max((j for j in range(i) if a[j]>v),default=-1) for i,v in enumerate(a)],
        "Largest rectangle":max([0]+[min(a[i:j])*(j-i) for i in range(n) for j in range(i+1,n+1)]),
        "Stack rainwater":sum(min(max(a[:i+1]),max(a[i:]))-v for i,v in enumerate(a)),
    }[title]


def tasks(module):
    formats,oracle,blocks=FORMATS,stack_expected,{}
    if module=="queue":
        from .queues import formats,oracle,blocks
    if module=="graphs":
        from .graphs import formats,oracle,blocks
    if module=="hashing":
        from .hashing import formats,oracle,blocks
    if module=="dp":
        from .dp import formats,oracle,blocks
    if module=="trees":
        from .trees import formats,oracle,blocks
    for key,fmt,title,prompt,hint,body in rows(module,"_tasks"):
        bounds,inputs=formats[fmt][:2]
        read=formats[fmt][2] if len(formats[fmt])>2 else (
            "a=input().split()" if fmt=="O" else "k=int(input());"+READ if fmt=="K"
            else READ if fmt in ("A","Z","H") else "text=input()")
        body=";".join(blocks.get(token,token) for token in body.split(";"))
        code=((SHOW+";" if "show(" in body else "")+read+";"+body).replace(";","\n")
        checks=[]
        for raw in inputs:
            output=oracle(title,raw)
            if isinstance(output,list):
                output=" ".join(map(str,output)) or "EMPTY"
            checks.append(dict(input=raw.replace("/","\n"),output=str(output)))
        yield key,dict(id=module+"-"+slugify(title),title=title,statement=prompt,hint=hint,
                       bounds=bounds+" Separate items by single spaces. Use EMPTY for empty sequences. Indices start at zero.",
                       sample=checks[0],extraSample=checks[1],tests=checks[1:],solution=code)

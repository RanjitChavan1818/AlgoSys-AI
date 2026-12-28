from itertools import combinations,product
from math import factorial,comb
from functools import cache
from .bank import READ
nums=["6","0","1","2","3","8","10","12"]
arrays=["2 7 9 3 1","EMPTY","0","4","1 2","2 2 2","3 2 1 4","1 0 1 0","5 1 2 8 4 6","4 3 2 1"]
grids=["1 2 3/4 5 6","0","1","1 0/0 1","1 1/1 1","1 0 2","2/1/3","0 1 2/3 0 2/2 2 1","1 1 1/1 1 1/1 1 1"]
formats={
"N":("Read n from 0 to 12.",nums,"n=int(input())"),
"A":("Read 0–12 integers from 0 to 20.",arrays,READ),
"L":("Read 1–12 integers from −20 to 20.",arrays[2:]+["-7 -2 -5","-1 3 -2 5"],READ),
"K":("Read target k from 0 to 20 then 0–12 integers from 0 to 20.",[str(k)+"/"+s for k,s in zip([10,0,0,3,3,4,5,1,12,7],arrays)],"k=int(input());"+READ),
"C":("Read amount k from 0 to 20 then 1–6 distinct positive denominations up to 20.",["5/1 2 5","0/3","3/2","8/3 4","4/2 3","7/5 2 1","2/4 5"],"k=int(input());"+READ),
"G":("First line rows R and columns C from 1 to 5. Then R rows of C digits 0–9 separated by spaces.",[str(len(s.split("/")))+" "+str(len(s.split("/")[0].split()))+"/"+s for s in grids],"R,C=map(int,input().split());a=[list(map(int,input().split())) for _ in range(R)]"),
"S":("Two lowercase words of length 1–10 on separate lines.",["abcde/ace","a/b","a/a","aaaa/aa","ab/ba","ab/abc","kitten/sitting","banana/ana"],"s=input();t=input()"),
"D":("One digit string of length 1–12.",["226","0","10","1111","06","100","27","301","110"],"s=input()"),
"B":("First line capacity k from 0 to 20. Next two lines contain 1–8 positive weights then corresponding nonnegative values, all at most 20.",["5/2 3 4/3 5 6","0/1/1","6/2/3","1/2/8","3/1 1 1/1 3 4","4/2 3/0 2","8/3 4/4 7"],"k=int(input());w=list(map(int,input().split()));v=list(map(int,input().split()))"),
"M":("Read 2–8 positive dimensions up to 20. Consecutive pairs define matrix shapes.",["10 20 5 10","1 1","2 3 4","3 1 4 2","4 4 4 4","1 2 3 4 5","10 2 5 3 1"],READ)}
blocks={
"ROB":"def best(b):;    x=y=0;    for v in b: x,y=y,max(y,x+v);    return y",
"SUB":"d=[0]*(k+1);d[0]=1;for x in a:;    for j in range(k,x-1,-1): d[j]+=d[j-x]",
"TABLE":"d=[[0]*(C+1) for _ in range(R+1)]",
"LCS":"d=[[0]*(len(t)+1) for _ in range(len(s)+1)];for i in range(1,len(s)+1):;    for j in range(1,len(t)+1):;        d[i][j]=1+d[i-1][j-1] if s[i-1]==t[j-1] else max(d[i-1][j],d[i][j-1])",
"PAL":"n=len(a);d=[[0]*n for _ in range(n)];for i in range(n-1,-1,-1):;    d[i][i]=1;    for j in range(i+1,n):;        d[i][j]=2+d[i+1][j-1] if a[i]==a[j] else max(d[i+1][j],d[i][j-1]);length=d[0][-1] if n else 0"}
def subs(a):
    for i in range(len(a)+1): yield from combinations(a,i)
def oracle(title,raw):
    head,*tail=raw.split("/")
    if title in ["Fibonacci","Factorial","Stairs","Binary strings","Domino tilings"]:
        n=int(raw)
        def ways(n): return sum(comb(n-i,i) for i in range(n//2+1))
        return factorial(n) if title=="Factorial" else ways(n-1) if title=="Fibonacci" else ways(n+1) if title=="Binary strings" else ways(n)
    if title=="Decode count":
        def solve(s):
            if not s:return 1
            if s.startswith("0"):return 0
            return solve(s[1:])+(solve(s[2:]) if len(s)>1 and int(s[:2])<=26 else 0)
        return solve(head)
    if title in ("Common subsequence","Common block","Edit cost","Subsequence count","Supersequence length"):
        s,t=head,tail[0]
        @cache
        def edit(a,b):
            if not a or not b:return len(a+b)
            if a[0]==b[0]:return edit(a[1:],b[1:])
            return 1+min(edit(a[1:],b),edit(a,b[1:]),edit(a[1:],b[1:]))
        l=max(map(len,set(subs(s))&set(subs(t))))
        return {"Common subsequence":l,"Common block":max([0]+[j-i for i,j in combinations(range(len(s)+1),2) if s[i:j] in t]),"Edit cost":edit(s,t),"Subsequence count":list(subs(s)).count(tuple(t)),"Supersequence length":len(s+t)-l}[title]
    if " " in head and tail:
        R,C=map(int,head.split())
        a=[list(map(int,row.split())) for row in tail]
        def paths(i,j):
            if i==R or j==C:return
            if i==R-1 and j==C-1:yield [a[i][j]]
            else:
                for b in [*paths(i+1,j),*paths(i,j+1)]:yield [a[i][j]]+b
        routes=list(paths(0,0))
        falling=[sum(a[r][col] for r,col in enumerate(p)) for p in product(range(C),repeat=R) if all(abs(x-y)<=1 for x,y in zip(p,p[1:]))]
        squares=[l*l for l in range(1,min(R,C)+1) for i in range(R-l+1) for j in range(C-l+1) if all(a[r][c] for r in range(i,i+l) for c in range(j,j+l))]
        return {"Grid paths":len(routes),"Open routes":sum(all(p) for p in routes),"Cheapest route":min(map(sum,routes)),"Richest route":max(map(sum,routes)),
        "Falling minimum":min(falling),"Falling maximum":max(falling),"Square area":max(squares,default=0),"Square count":len(squares)}[title]
    k=int(head) if tail else 0
    values=tail[0] if tail else head
    a=[] if values=="EMPTY" else list(map(int,values.split()))
    n=len(a)
    if len(tail)==2:
        v=list(map(int,tail[1].split()))
        def bag(i,c):
            if i==n:return 0
            return max(j*v[i]+bag(i+1,c-j*a[i]) for j in range(1+(min(1,c//a[i]) if title=="Once per item" else c//a[i])))
        return bag(0,k)
    if title in ("Coin minimum","Coin combinations"):
        def combos(i,c):
            if not c:yield 0
            elif i<n:
                yield from combos(i+1,c)
                if a[i]<=c:
                    for count in combos(i,c-a[i]):yield count+1
        counts=list(combos(0,k))
        return min(counts,default=-1) if title=="Coin minimum" else len(counts)
    if title=="Matrix chain":
        def chain(d):
            if len(d)==2:return 0
            return min(d[i-1]*d[i]*d[i+1]+chain(d[:i]+d[i+1:]) for i in range(1,len(d)-1))
        return chain(a)
    idx=list(subs(range(n)))
    independent=[s for s in idx if all(i+1 not in s for i in s)]
    chains=[s for s in subs(a) if all(x<y for x,y in zip(s,s[1:]))]
    pal=max(len(s) for s in subs(a) if s==s[::-1])
    def frog(i,jump):
        if not i:return 0
        return min(frog(j,jump)+abs(a[i]-a[j]) for j in range(max(0,i-jump),i))
    def climb(i):return 0 if i>=n else a[i]+min(climb(i+1),climb(i+2))
    reach={0}
    jumps=0
    while n>1 and n-1 not in reach:
        new=reach|{j for i in reach for j in range(i+1,min(n,i+a[i]+1))}
        if new==reach:jumps=-1;break
        reach=new;jumps+=1
    return {"Stair cost":min(climb(0),climb(1)),"Frog energy":frog(n-1,2) if n else 0,"Three jumps":frog(n-1,3) if n else 0,
    "Rob houses":max(sum(a[i] for i in s) for s in independent),"Circular houses":max(sum(a[i] for i in s) for s in independent if n<=1 or not (0 in s and n-1 in s)),
    "Minimum jumps":jumps,"Best segment":max((sum(a[i:j]) for i,j in combinations(range(n+1),2)),default=0),
    "Subset possible":int(any(sum(s)==k for s in subs(a))),"Subset count":sum(sum(s)==k for s in subs(a)),
    "Equal halves":int(any(2*sum(s)==sum(a) for s in subs(a))),"Increasing length":max(map(len,chains)),
    "Palindromic length":pal,"Palindrome additions":n-pal,"One trade":max([0]+[y-x for x,y in combinations(a,2)]),
    "Trade freely":sum(max(0,y-x) for x,y in zip(a,a[1:])),"Trade fee":max(sum(a[j]-a[i]-2 for i,j in zip(s[::2],s[1::2])) for s in idx if len(s)%2==0),
    "Tree rewards":max(sum(a[i] for i in s) for s in idx if all((i-1)//2 not in s for i in s if i))
    }[title]

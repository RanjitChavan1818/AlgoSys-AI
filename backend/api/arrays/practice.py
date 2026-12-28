"""Additional tasks with independently specified public and private fixtures."""
from django.utils.text import slugify
from .tasks import SINGLE, ROWS

EXERCISES = [
    ("pair","Container with most water","Medium",
     "Use absolute values as heights at unit spacing. Print the greatest area between two bars, or 0 for fewer than two.",
     "The shorter wall limits the height. Move it inward because a smaller width cannot improve that wall.",
     """l,r,best=0,len(a)-1,0
while l<r:
    best=max(best,(r-l)*min(abs(a[l]),abs(a[r])))
    if abs(a[l])<abs(a[r]): l+=1
    else: r-=1
print(best)""",
     "1 8 6 2 5 4 8 3 7:49;5:0;0 0:0;1 -3 2:2;4 0 4:8;2 2 2 2:6;1 2 3 4:4;9 1 1 9:27"),
    ("pair","Distinct zero-sum triples","Medium",
     "Print the number of different value triples summing to zero at three distinct indices. Ignore order.",
     "Sort first. For each first position, move the two remaining ends toward the target. Store matching triples once.",
     """a.sort()
seen=set()
for i in range(len(a)-2):
    l,r=i+1,len(a)-1
    while l<r:
        s=a[i]+a[l]+a[r]
        if s==0: seen.add((a[i],a[l],a[r]))
        if s<=0: l+=1
        else: r-=1
print(len(seen))""",
     "-1 0 1 2 -1 -4:2;0 0 0 0:1;0:0;1 2 3:0;-2 1 1:1;-2 0 2 2:1;-3 -2 -1 0 1 2 3:5"),
    ("difference","Product except self","Medium",
     "For each index print the product of all other entries, separated by spaces. The empty product is 1.",
     "Store the left product before multiplying by the current item. Repeat from the right.",
     """out=[]
p=1
for x in a:
    out.append(p)
    p*=x
p=1
for i in range(len(a)-1,-1,-1):
    out[i]*=p
    p*=a[i]
print(*out)""",
     "1 2 3 4:24 12 8 6;0:1;0 -2 3:-6 0 0;0 0:0 0;-1 -2 -3:6 3 2;1 1 1:1 1 1;2 3:3 2"),
    ("frequency","Longest zero-sum interval","Medium",
     "Print the largest length of a nonempty range summing to zero. Print 0 when none exists.",
     "Equal prefix sums enclose zero. Keep the earliest index for each prefix.",
     """first={0:-1}
s=best=0
for i,x in enumerate(a):
    s+=x
    if s in first: best=max(best,i-first[s])
    else: first[s]=i
print(best)""",
     "1 -1 2 -2 3:4;0:1;1:0;-2 2:2;5 1 -1 0:3;0 0 0:3;-4 -1 -1:0;1 1 -1 -1:4"),
    ("product","Best single stock trade","Easy",
     "Values are daily prices, which may be negative. Buy before selling at most once. Print the maximum profit or 0 if no trade improves it.",
     "Track the cheapest earlier day. Update profit before moving the minimum.",
     """low=a[0]
profit=0
for x in a:
    profit=max(profit,x-low)
    low=min(low,x)
print(profit)""",
     "7 1 5 3 6 4:5;4:0;5 4 3:0;4 4:0;-8 -3:5;1 2 3 4:3;8 3 9 1:6"),
    ("matrix","Column totals","Easy","Print one total per column from left to right, separated by spaces.",
     "Create one counter per column. Add each row into those same counters.",
     """totals=[0]*len(a[0])
for row in a:
    for j,x in enumerate(row):
        totals[j]+=x
print(*totals)""",
     "2/1 2 3/4 5 6:5 7 9;1/4:4;3/1/-1/5:5;1/0 0:0 0;2/-2 3/2 -3:0 0;2/8/1:9;2/1 0/0 1:1 1"),
    ("window","First negative in each pair","Easy",
     "Print the first negative value of every length-two window, or 0 for a window without one. Separate values by spaces. Print NONE if the input is too short.",
     "Check the outgoing end first. A later negative only wins if the left entry is nonnegative.",
     """out=[]
for i in range(1,len(a)):
    out.append(a[i-1] if a[i-1]<0 else min(0,a[i]))
if out: print(*out)
else: print("NONE")""",
     "3 -2 -5 4:-2 -2 -5;1:NONE;1 2:0;0 -1:-1;-3 -4:-3;1 0 3:0 0;-2 0 2:-2 0"),
]


def additions():
    for mode,title,level,statement,hint,body,fixtures in EXERCISES:
        grid = mode=="matrix"
        spec = "Read the row count followed by one line per row of a rectangular matrix. " if grid else "Read one line of space-separated integers. "
        tests = [dict(zip(("input","output"),raw.replace("/","\n").split(":"))) for raw in fixtures.split(";")]
        yield mode,dict(id="arr-"+slugify(title),title=title,statement=spec+statement,
             bounds=("1 to 12 rows and columns." if grid else "1 to 12 values.")+" Entries from −100 to 100.",
             hint=hint,solution=(ROWS if grid else SINGLE)+"\n"+body,
             sample=tests[0],extraSample=tests[1],tests=tests[1:],difficulty=level)

"""New contracts and independently calculated examples for gaps in the old bank."""
from .tasks import KEY, READ, LOW
from django.utils.text import slugify

EXTRA = [
    ("bounds","First and Last Occurrence","Easy",
     "Read the target and then a nondecreasing array on the next line. Print the first and last matching indices separated by a space, or -1 -1.",
     "Locate the first equal value and the first strictly greater one.",
     KEY+";"+LOW+";left=lo;"+LOW.replace("a[m]<x","a[m]<=x")+";print(left,lo-1) if left<lo else print(-1,-1)",
     "4/1 2 4 4 4 6 8:2 4;1/1:0 0;3/2:-1 -1;5/5 5 5:0 2;2/1 3:-1 -1;-4/-4 -4 -2:0 1;9/1 2:-1 -1;1/2 3:-1 -1"),
    ("bounds","Search in Rotated Sorted Array with Duplicates","Medium",
     "Read a target followed by a rotation of a nondecreasing array on the next line. Print YES if present and NO otherwise.",
     "When both ends and the middle agree on a nonmatch, shrink both ends.",
     KEY+""";l,r=0,len(a)-1
ans="NO"
while l<=r:
    m=(l+r)//2
    if a[m]==x:
        ans="YES"
        break
    if a[l]==a[m]==a[r]:
        l+=1
        r-=1
    elif a[l]<=a[m]:
        if a[l]<=x<a[m]: r=m-1
        else: l=m+1
    elif a[m]<x<=a[r]: l=m+1
    else: r=m-1
print(ans)""",
     "0/2 5 6 0 0 1 2:YES;3/2 5 6 0 0 1 2:NO;2/1 1 1 2 1:YES;1/1:YES;2/1 1 1:NO;0/1 0 1 1 1:YES;-3/2 2 -3 -3 0:YES;8/1 2 3:NO"),
    ("bounds","Find Rotation Count","Medium",
     "Read a right rotation of a strictly increasing array. Print the smallest nonnegative number of right shifts that produced it.",
     "The position of the minimum is the rotation count.",
     READ+"""
l,r=0,len(a)-1
while l<r:
    m=(l+r)//2
    if a[m]>a[r]: l=m+1
    else: r=m
print(l)""",
     "4 5 1 2 3:2;1:0;1 2 3:0;3 1 2:1;2 3 4 1:3;-1 0 -4 -3:2;5 2:1"),
    ("capacity","Minimum Days to Make Bouquets","Medium",
     "Read positive bouquet count m and flowers per bouquet k on one line, then positive bloom days. Each bouquet needs k adjacent flowers, each used once. Print the earliest day or -1.",
     "Count disjoint runs in the original order. A closed flower breaks a run.",
     """m,k=map(int,input().split())
a=list(map(int,input().split()))
if m*k>len(a):
    print(-1)
else:
    l,r=min(a),max(a)
    while l<r:
        day=(l+r)//2
        made=run=0
        for bloom in a:
            run=run+1 if bloom<=day else 0
            if run==k:
                made+=1
                run=0
        if made>=m: r=day
        else: l=day+1
    print(l)""",
     "3 1/1 10 3 10 2:3;3 2/1 10 3 10 2:-1;2 3/7 7 7 7 12 7 7:12;1 1/8:8;1 2/1 9 1:9;2 2/2 2 2 2:2;1 3/3 1 2 1:2"),
    ("capacity","Kth Element of Two Sorted Arrays","Hard",
     "Read a one-based rank k, then two nonempty nondecreasing arrays on separate lines. Print the kth smallest value including duplicates. 1 ≤ k ≤ combined length.",
     "Cut the shorter array after i elements and the other after k−i. Both left parts must be no larger than either right part.",
     KEY+"""
b=list(map(int,input().split()))
if len(a)>len(b): a,b=b,a
l,r=max(0,x-len(b)),min(x,len(a))
while l<=r:
    i=(l+r)//2
    j=x-i
    if i and j<len(b) and a[i-1]>b[j]: r=i-1
    elif j and i<len(a) and b[j-1]>a[i]: l=i+1
    else:
        print(b[j-1] if not i else a[i-1] if not j else max(a[i-1],b[j-1]))
        break""",
     "4/1 4 7/2 3 5:4;1/1/2:1;2/1/2:2;3/2 2/2 2:2;2/-5 -1 0/-3:-3;4/2/1 3 5:5;1/7 8/-9:-9;3/1 2 3/5:3"),
]


def additions(example):
    for lesson,title,level,statement,hint,source,fixtures in EXTRA:
        solution=source.replace(";","\n")
        cases=[]
        for fixture in fixtures.split(";"):
            stdin,out=fixture.replace("/","\n").split(":")
            if example(solution,stdin,False)["output"]!=out:
                raise ValueError((title,stdin))
            cases.append(dict(input=stdin,output=out))
        yield lesson,dict(id="search-"+slugify(title),title=title,statement=statement,
            bounds="1–40 entries per array. Space-separated integers from −1000 to 1000. Indices start at zero.",
            hint=hint,solution=solution,difficulty=level,sample=cases[0],tests=cases[1:])


EXPLAIN = {
    "Integer square root":"Keep the greatest feasible integer. For positive guesses compare mid with x divided by mid, avoiding a potentially overflowing square.",
    "Koko Eating Bananas":"Each pile takes a whole number of hours rounded up. Sum these separately. As speed increases the total never rises, so keep the first speed meeting the deadline.",
    "Minimum Days to Make Bouquets":"For each candidate day, take a bouquet as soon as k adjacent flowers are ready. Taking the earliest possible group leaves the longest suffix. Search for the first day making enough groups.",
    "Aggressive Cows":"Place the first cow at the first stall. Take the next possible stall at least d away. If the greedy placement fits all cows, try a larger distance. The last feasible distance wins.",
    "Allocate Books":"Reject more students than books. For a candidate page cap, fill each consecutive block greedily. If at most the allowed number of blocks suffices, further splits can give every student a block without increasing the cap.",
    "Split array largest sum":"Search between the maximum and total. Fill each block until adding another element would exceed the cap. Nonnegative values let you split further to reach exactly K blocks.",
    "Ship within D days":"A capacity below the heaviest item cannot work. A total-weight capacity takes one day. Fill days in order and keep the first capacity requiring at most D days.",
    "Median of two sorted arrays":"Partition the shorter array and choose a complementary cut so the left contains half the items, rounded up. Move the cut until both left endpoints fit before both right endpoints. Use the largest left value for odd sizes and average the two central values otherwise.",
    "Kth Element of Two Sorted Arrays":"Keep exactly k items on the left. If either left edge exceeds the opposite right edge, move that cut left. At a valid partition the larger existing left edge is the kth element.",
    "First and Last Occurrence":"The half-open interval from lower to upper contains exactly the equal values. Equal endpoints mean absence. Otherwise the final included index is upper minus one.",
    "Find Rotation Count":"Compare the midpoint to the final value. A larger midpoint lies before the pivot. Otherwise keep the midpoint and everything to its left. Distinct keys ensure the pivot is unique.",
    "Search in Rotated Sorted Array with Duplicates":"Test the midpoint first. When endpoints and midpoint tie, remove the two known nonmatches. Otherwise one side is ordered and its endpoints tell whether it can contain the target. Ties can require linear work.",
    "Search a sorted matrix":"Treat the grid as one sorted row. Divide a flat midpoint by the column count for its row and take the remainder for its column. No flattening copy is needed.",
}

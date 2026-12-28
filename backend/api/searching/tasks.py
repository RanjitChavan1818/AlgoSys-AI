from pathlib import Path
from .checks import expected as oracle
from django.utils.text import slugify

ROOT=Path(__file__).parent
READ="a=list(map(int,input().split()))"
KEY="x=int(input());"+READ
MATRIX="x=int(input());a=[list(map(int,input().split())) for _ in range(int(input()))]"
FORMATS={
"A":(KEY,"Read the target then a line of integers.","2/5 2 7 2;1/1;1/2;0/0 0 0;-2/4 5 -2;9/9 2 9 3;3/1 2 4;4/4 4;6/0 -1 6 6 6"),
"V":(READ,"Read a line of integers.","4 -2 4 7;0;3 3;1 2 3;-5;-2 0 -1 -2;8 4 4 8;0 1 0 2 1;3 4 -1 -1"),
"T":("x=input();a=input()","Read one lowercase English letter then a lowercase English word of length 1–40.","n/banana;a/a;b/a;x/abx;y/yy;t/test;z/abcdefghijkl;z/zzzz"),
"G":(MATRIX,"Read target, row count, then one row per line. Rectangular grid, at most 6 by 6.","4/2/9 4/4 2;1/1/1;2/1/1;3/3/1/2/3;4/1/2 3 4;0/2/-1 -1/0 0;7/2/3 4/5 6;2/2/2 2/2 2"),
"B":(READ+";x=int(input())","Read strictly increasing integers then the target.","-1 0 3 5 9 12/9;1/1;1/2;1 2/1;1 2/2;-5 -2 1/-2;2 3 4/0;0 1 2 5/3;1 2 3/8"),
"S":(KEY,"Read the target then a nondecreasing line of integers.","3/1 3 3 3 7;2/2;0/1;9/1 4;3/1 5;2/2 2 2;-1/-4 -1 0;3/3 3 4;4/1 4 4;0/-1 1;5/0 1 2 3 4 6 7"),
"I":("x=int(input())","Read one integer from 0 to 1000000000.","19;0;1;2;4;8;9;10;99;100;1000000000"),
"R":(KEY,"Read target then a rotation of strictly increasing integers.","0/4 5 6 7 0 1 2;1/1;2/1;4/1 2 3 4;3/3 1 2;1/2 1;8/4 5 1 2;5/4 5 1 2;2/3 4 5 1 2;-2/0 2 -2"),
"M":(READ,"Read a rotation of strictly increasing integers.","4 5 0 1 2;1;1 2;2 1;2 3 4 1;-1 0 -3 -2;9 1 3 5;1 3 4 5"),
"P":(READ,"Read a strictly rising then strictly falling sequence. Either slope may be empty.","1 3 7 2;1;1 2;2 1;1 2 3;3 2 1;0 5 4 3 2;-4 -3 -1 -2"),
"U":(READ,"Read sorted integers. One occurs once, every other value twice.","1 1 2 3 3;1;1 2 2;1 1 2;0 0 2 2 4;-2 -1 -1 0 0;1 1 2 2 3 5 5;1 1 3 4 4 8 8"),
"H":(MATRIX,"Read target, row count, then one row per line. Rectangular grid at most 6 by 6, strictly increasing in row-major order.","7/2/1 3 5/7 9 11;1/1/1;3/2/1/2;3/3/1/2/3;4/1/2 3 4;0/2/-2 -1/1 2;7/2/3 4/5 6;2/2/2 3/4 5"),
"K":(KEY,"Read hours H then positive piles. H ≥ pile count.","8/3 6 7 11;1/1;6/1 2 3;2/7 2;5/30 11 23 4 20;6/30 11 23 4 20;10/10;3/8 8 8;5/4 4"),
"D":(KEY,"Read positive D then positive package weights.","3/3 2 2 4 1 4;1/5;1/2 3;4/2 3;2/4 4 4;3/1 2 3 1 1;2/10 1 1 10;5/1 2 3 4 5 6 7 8 9 10"),
"E":(KEY,"Read positive student count then positive page counts.","2/12 34 67 90;1/7;2/7;3/2 4 1;2/10 20 30 40;1/1 2 3;2/3 3 3;4/1 2"),
"F":(KEY,"Read K then nonnegative integers. 1 ≤ K ≤ length.","2/7 2 5 10 8;1/0;2/0 0;1/1 2 3;3/1 2 3;2/0 0 9 0;2/4 4 4;3/1 2 3 4 5"),
"C":(KEY,"Read C then strictly increasing stall coordinates. 2 ≤ C ≤ stall count.","3/1 2 4 8 9;2/1 2;2/0 5 10;3/0 5 10;4/1 3 4 9;3/-5 0 5;3/1 2 3 4 5 6;2/-8 100"),
"N":(READ+";b=list(map(int,input().split()))","Read two nonempty nondecreasing arrays, one per line.","1 3/2;1/2;1 2/3 4;0/0;-5 -3/-2 -1;1/2 3 4 5 6;2 2 2/2 2;4 5/1 2 3;-1/0"),
}
LOW="lo=0;hi=len(a);while lo<hi:;    m=lo+(hi-lo)//2;    if a[m]<x:;        lo=m+1;    else:;        hi=m"
BLOCKS={"LOW":LOW,"UP":LOW.replace("a[m]<x","a[m]<=x"),
"FREQ":'d={};for v in a:;    d[v]=d.get(v,0)+1;ans="NONE"',
"GROUP":"lo=max(a);hi=sum(a);while lo<hi:;    m=lo+(hi-lo)//2;    used=1;    load=0;    for v in a:;        if load+v>m:;            used+=1;            load=0;        load+=v;    if used<=x:;        hi=m;    else:;        lo=m+1"}


def rows(file):
    for line in (ROOT/file).read_text(encoding="utf8").splitlines():
        if line.strip():
            yield line.split("|")


def tasks(example):
    for key,fmt,title,statement,hint,body,expected in rows("tasks.txt"):
        read,contract,inputs=FORMATS[fmt]
        for name,block in BLOCKS.items():
            body=";".join(block if token==name else token for token in body.split(";"))
        source=(read+";"+body).replace(";","\n")
        cases=[]
        for raw in inputs.split(";"):
            stdin=raw.replace("/","\n")
            answer=oracle(fmt,title,stdin)
            if example(source,stdin,False)["output"]!=answer:
                raise ValueError(f"Reference mismatch in {title} for {stdin}")
            cases.append(dict(input=stdin,output=answer))
        if cases[0]["output"]!=expected:
            raise ValueError(title)
        bounds=contract
        if fmt not in "IT":
            bounds+=" 1–40 entries per array. Integers from −1000 to 1000. All indices start at zero."
        yield key,dict(id="search-"+slugify(title),title=title,statement=statement,hint=hint,
            bounds=bounds,sample=cases[0],tests=cases[1:],solution=source,
            difficulty="Hard" if fmt in "ECNF" else "Medium" if fmt in "RMPUHKD" else "Easy")

"""Authored inputs and independent expected output fixtures for Arrays."""
from pathlib import Path
from django.utils.text import slugify

ROOT = Path(__file__).parent
READ = "list(map(int,input().split()))"
SINGLE = "a="+READ
PARAM = "k=int(input())\n"+SINGLE
ROWS = "a=["+READ+" for _ in range(int(input()))]"
FORMATS = {
    "A": ("Read one line of integers.", SINGLE, "3 -1 3 0;5;-3 -1 -2;0 0;1 2 3 4;4 3 2 1"),
    "B": ("Read one nondecreasing line of integers.", SINGLE, "1 2 2 4;2;-5 -2;0 0;1 3 5;2 2 3 7"),
    "D": ("Read two nondecreasing arrays, one line each.", SINGLE+"\nb="+READ,
          "1 2 4/2 3 5;1/1;-3 -1/0 2;1 2/3 4;0 0/0 0;5 6/1 2"),
    "F": ("Read one line containing only 0, 1 and 2.", SINGLE, "2 0 1 2 0;2;0 0;1 1 1;0 1 2;2 2 0 1"),
    "G": ("Read the row count then one line per row of a rectangular matrix.", ROWS,
          "2/1 2/3 4;1/7;1/1 2 3;3/-1/5/0;2/1 2 3/4 5 6;2/1 0 2/0 3 0"),
    "J": ("Read the row count then one line per nonempty row. Row lengths may differ.", ROWS,
          "2/1/2 3 4;1/8;2/1 3/2 4;3/2/1/3 4 5;2/1 2 3/4;2/0/7 8"),
    "K": ("Read k (0 to 100) then an array on the next line.", PARAM, "2/1 2 3 4;9/8;0/3 2 1;4/0 0;4/3 4 -1;3/1 2 3"),
    "P": ("Read positive k then a line of nonnegative integers.", PARAM, "6/1 2 1 5;4/8;3/1 1;1/0 0;3/3 1 3;6/2 2 2"),
}
LEVEL = {"E":"Easy", "M":"Medium", "H":"Hard"}
BOUNDARIES = {
    "A":["0", "0 -1 -1 0 1 0 1", "100 -100 3 -7 0 4 -8 7 2 -2 5 -1", "2 2 2 2 2 2"],
    "B":["2 2 2 2", "-100 -5 0 1 2 2 2 3 4 8 15 100", "100"],
    "D":["-100 -100 -5 0/0 0 100","2 3/1","1/2 3 4 5"],
    "F":["1","2 2 2 2 2 2 2 2 2 2 2 2","0 2 0 1 2 0 2 0 1 1 0 2"],
    "G":["1/0","3/1 -1 2/-1 1 -2/0 0 0","2/100 -100/0 0"],
    "J":["2/1 2 3 4/99","3/1/2/3","2/0/1 2 3 4 5 6 7 8 9 10 11 12"],
    "K":["100/1 2 3 4 5 6 7","0/0","1/-100 100"],
    "P":["100/0 100 0 100 0","2/0 1 0 1 0","1/0 0 0"],
}


def problems(reference):
    shared={}
    bank=ROOT.parent/"management"/"commands"/"challenges.txt"
    for line in bank.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        _,_,title,statement,bounds,hint,source,*cases=line.split("|")
        checks=[dict(zip(("input","output"),case.replace("/","\n").split(":"))) for case in cases]
        shared[title]=(statement,bounds,hint,source.replace(";","\n"),checks)
    for line in (ROOT/"problems.txt").read_text(encoding="utf-8-sig").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        header,title,*body=line.split("|")
        link,level,*fmt=header.split()
        chapter,lesson=map(int,link.split("."))
        if fmt:
            statement,hint,code,outputs=body
            spec,setup,inputs=FORMATS[fmt[0]]
            if "Trapped rain" in title:
                spec="Read bar width k followed by a line of heights."
            statement=spec+" "+statement
            bounds="Each line has 1–12 space-separated integers from −100 to 100. At most 12 rows. Separate output values by spaces unless specified."
            source=setup+"\n"+code.replace(";","\n")
            checks=[dict(input=x.replace("/","\n"),output=y.replace("/","\n"))
                    for x,y in zip(inputs.split(";"),outputs.split(";"),strict=True)]
            # Supplement the manually keyed cases with larger boundary fixtures.
            for raw in BOUNDARIES[fmt[0]]:
                stdin=raw.replace("/","\n")
                checks.append(dict(input=stdin,output=reference(source,stdin,False)["output"]))
        else:
            statement,bounds,hint,source,checks=shared[title]
        yield chapter,lesson,dict(id="arr-"+slugify(title),title=title,statement=statement,
                    bounds=bounds,hint=hint,solution=source,sample=checks[0],tests=checks[1:],difficulty=LEVEL[level])


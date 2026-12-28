"""Import trusted Strings lessons. Only repository-authored code runs at import."""
import json
from collections import Counter
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify
from api.models import Chapter, Lesson
from api.strings.portable import portable
from .seed_course import example, question

ROOT = Path(__file__).parents[2]/"strings"
TOPICS = [
    ("fundamentals", "String Fundamentals & Operations", "Easy",
     "Read text in different representations, navigate its characters and transform it efficiently.", 6, 15, 20, "Predict"),
    ("algorithms", "String Algorithms & Problem Solving", "Medium",
     "Choose between counts, pointer scans and sliding windows to solve text problems.", 7, 20, 25, "Dry run"),
    ("advanced", "Advanced String Techniques", "Advanced",
     "Search large texts, reuse prefix matches and solve alignment problems with dynamic programming.", 8, 15, 25, "Analysis"),
]
BLOCKS = {
    "LPS": "b=[0]*len(p);j=0;for i in range(1,len(p)):;    while j and p[i]!=p[j]:;        j=b[j-1];    if p[i]==p[j]:;        j+=1;    b[i]=j",
    "ZBOX": "z=[0]*len(s);l=0;r=0;for i in range(1,len(s)):;    if i<r:;        z[i]=min(r-i,z[i-l]);    while i+z[i]<len(s) and s[z[i]]==s[i+z[i]]:;        z[i]+=1;    if i+z[i]>r:;        l=i;        r=i+z[i]",
    "LCS": "row=[0]*(len(b)+1);for x in a:;    nxt=[0];    for j,y in enumerate(b):;        nxt.append(row[j]+1 if x==y else max(row[j+1],nxt[j]));    row=nxt",
}


def read(name):
    for line in (ROOT/name).read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            yield line.split("|")


def exercises():
    bank=json.loads((ROOT.parent/"catalog.json").read_text(encoding="utf8"))["problems"]
    catalog={row["id"]:row for row in bank}
    for key,title,prompt,hint,source,sample,expected in read("tasks.txt"):
        for name,block in BLOCKS.items():
            source=source.replace(name,block)
        source=source.replace(";","\n")
        if "/" in sample:
            fmt="Read two words on separate lines."
            inputs=["a/a","x/y","a/aa","aaaa/aa","abba/ba","abababa/aba","abc/bca","Aa/a","ab/aa","aabb/ab","abcde/ace","aab/abb","bbacba/abc","ab/ac","aba/baa","z"*30+"/zzz"]
        elif " " in sample:
            fmt="Read one line of space-separated words. Spaces may repeat."
            inputs=["a b","a  a aa ab","act cat tac dog","no noon north","race car","A a A","x yy zzz","ab abc abd","a b a","one one two","civic level"]
        else:
            fmt="Read a single word."
            inputs=["a","Z","aaaa","aba","abba","banana","aAa","ababcabab","abcdefgh","aaaabaaa","abacaba","aeiou","bcd","cccbbaaa","a"*30]
        if title=="Prefix suggestions":
            fmt+=" At least two words."
        elif " " in sample:
            inputs+=["Solo"]
        bounds="1–30 characters per line. Words contain ASCII letters only. Case-sensitive unless specified."
        if title=="Valid Anagram":
            inputs=[x.lower() for x in inputs]+["rat/car"]
            bounds="1–30 lowercase English letters per line."
        checks=[]
        for raw in dict.fromkeys([sample,*inputs]):
            stdin=raw.replace("/","\n")
            checks.append(dict(input=stdin,output=example(source,stdin,False)["output"]))
        shared={"Valid Anagram":"valid-anagram","Longest substring without repeats":"longest-substring"}.get(title)
        if shared:
            entry=catalog[shared]
            title=entry["title"]
            for fixture in entry["examples"]:
                assert any(c["input"]==fixture["input"] and c["output"]==fixture["output"] for c in checks)
        if checks[0]["output"]!=expected:
            raise CommandError(title+" failed its sample")
        yield key,title,fmt+" "+prompt,bounds,hint,source,checks

    for _,_,title,prompt,bounds,hint,source,*cases in read_bank():
        key={"Mirror word":"pal","Character frequencies":"freq"}.get(title)
        if key:
            checks=[dict(zip(("input","output"),c.replace("/","\n").split(":"))) for c in cases]
            yield key,title,prompt,bounds,hint,source.replace(";","\n"),checks


def read_bank():
    for line in Path(__file__).with_name("challenges.txt").read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            yield line.split("|")


def original_strings():
    rows={}
    chapters=[]
    texts=iter(read("lessons.txt"))
    for i,(slug,title,level,description,count,*_) in enumerate(TOPICS,1):
        lessons=[]
        chapters.append((dict(slug=slug,title=title,level=level,description=description,position=i),lessons))
        for pos in range(1,count+1):
            key,name,theory,cost,application,bad,fix,why=next(texts)
            content=dict(theory=theory,cost=cost,application=application,bad=bad,fix=fix,why=why,
                         examples=[],translations=portable(key),lab="str-"+key,links=[])
            rows[key]=dict(slug=slugify(name),title=name,position=pos,content=content,questions=[],problems=[])
            lessons.append(rows[key])
    for label,prompt,a,b,c,reason in read("quiz.txt"):
        key,_,kind=label.partition("!")
        rows[key]["questions"].append(question(kind or "Concept",prompt,[a,b,c],reason))
    for key,title,prompt,bounds,hint,source,checks in exercises():
        row=rows[key]
        for case in checks:
            if example(source,case["input"],False)["output"]!=case["output"]:
                raise CommandError(title)
        demo=example(source,checks[0]["input"])
        demo.update(label=title,explanation=hint)
        row["content"]["examples"].append(demo)
        if title in ("Suffix similarity","Length encoding"):
            continue
        difficulty="Easy" if row in chapters[0][1] else "Medium" if row in chapters[1][1] else "Hard"
        row["problems"].append(dict(id="str-"+slugify(title),title=title,statement=prompt,bounds=bounds,
            hint=hint,solution=source,difficulty=difficulty,sample=checks[0],tests=checks[1:]))
    for key,title,code,note in [
        ("subs","Enumerate subsequences",'parts=[""];for c in "abc":;    parts=parts+[w+c for w in parts];print(parts)',"Each previous choice can skip or include the new symbol."),
        ("trie","Decode length-prefixed words",'s="3:cat2:to";i=0;while i<len(s):;    j=s.index(":",i);    size=int(s[i:j]);    i=j+1;    print(s[i:i+size]);    i+=size',"Read a decimal header then advance by the exact payload length."),
        ("concat","Parse and format a number",'digits="007";value=int(digits);print(str(value));print(f"{value:03d}")',"The integer loses leading zeroes. Width three restores them in the output."),
        ("slice","Extract a substring",'s="planet";print(s[1:4])',"Start at l and stop before e to obtain lan."),
    ]:
        demo=example(code.replace(";","\n"))
        demo.update(label=title,explanation=note)
        rows[key]["content"]["examples"].append(demo)
    for row in rows.values():
        row["content"]["note"]=row["content"]["examples"][0]["explanation"]+" "+row["content"]["why"]
        row["minutes"]=5+3*len(row["content"]["examples"])+2*len(row["questions"])+5*len(row["problems"])
    for (_,lessons),(*_,tasks,concepts,kind) in zip(chapters,TOPICS):
        counts=Counter(q["kind"] for l in lessons for q in l["questions"])
        if counts!={"Concept":concepts,kind:5 if kind=="Predict" else 10} or sum(len(l["problems"]) for l in lessons)!=tasks:
            raise CommandError(str(counts))
    return chapters


def build_strings():
    from api.strings.course import assemble
    return assemble(original_strings(),example)


class Command(BaseCommand):
    help="Import Strings by stable chapter and lesson slugs."

    @transaction.atomic
    def handle(self,**options):
        from api.strings.course import archive, assemble, transfer
        old = original_strings()
        chapters = assemble(old,example)
        migrating = archive(old)
        for meta,lessons in chapters:
            chapter,_=Chapter.objects.update_or_create(module="strings",slug=meta["slug"],defaults=meta)
            for row in lessons:
                Lesson.objects.update_or_create(chapter=chapter,slug=row["slug"],defaults=row)
            self.stdout.write(f"{chapter.title} · {len(lessons)} lessons")
        if migrating:
            transfer()

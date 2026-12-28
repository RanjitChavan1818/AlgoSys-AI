"""Explicit public fields only. No question, attempt, transcript or test data."""
import hashlib
import re
import unicodedata
from dataclasses import dataclass, field

from api.models import Lesson
from api.views import catalog

MODULES = {t["id"]:t["name"] for t in catalog["topics"]}
PRACTICE = {p["id"] for p in catalog["problems"]}
VISUALS = {
    "bubble":"Bubble Sort", "selection":"Selection Sort", "insertion":"Insertion Sort",
    "linear":"Linear Search", "binary":"Binary Search"
}


def digest(text):
    return hashlib.sha256(unicodedata.normalize("NFC", text.replace("\r\n","\n").strip()).encode()).hexdigest()


def route(kind,source,module="",chapter="",lesson=""):
    if kind=="practice" and source.removeprefix("practice/") in PRACTICE and source.startswith("practice/"):
        return "/"+source
    if kind=="visualizer" and source.startswith("visualizer/") and source[11:] in VISUALS:
        return "/visualizer"
    if kind=="roadmap" and source=="roadmap":
        return "/roadmap"
    if module not in MODULES or not all(re.fullmatch("[a-z0-9_-]+",v) for v in [module,chapter,lesson]):
        return ""
    base=f"{module}/{chapter}/{lesson}"
    if (kind=="lesson" and source==base) or (kind=="problem" and source.startswith(base+"/problem/")):
        slug="programming-fundamentals" if module=="fundamentals" else module
        return f"/learn/{slug}/{chapter}?lesson={lesson}"
    return ""


@dataclass
class Document:
    source: str
    title: str
    kind: str
    module: str=""
    chapter: str=""
    slug: str=""
    lesson_id: int|None=None
    difficulty: str=""
    sections: list=field(default_factory=list)

    def add(self,kind,heading,*values,language=""):
        text="\n".join(x.strip() for x in values if isinstance(x,str) and x.strip())
        if text:
            self.sections.append((kind,heading,text,language))

    def url(self):
        return route(self.kind,self.source,self.module,self.chapter,self.slug)


def norm(code):
    return "".join(code.split())


def examples(doc,content,blocked,stats):
    for item in content.get("examples",[]):
        code=item.get("code","")
        if norm(code) in blocked:
            stats["solution_examples_excluded"]+=1
            continue
        if not code or item.get("restricted") or item.get("private"):
            continue
        stats["public_examples"]+=1
        doc.add("code",item.get("label") or "Example",code,
                "Output\n"+str(item["output"]) if item.get("output") else "",language="Python")


def reading(doc,page):
    doc.add("concept","Introduction",page.get("lead"))
    for b in page.get("blocks",[]):
        table=[" | ".join(str(v) for v in row) for row in b.get("table") or [] if isinstance(row,list)
               and all(isinstance(v,(str,int,float)) for v in row)]
        doc.add("concept",b["heading"],b.get("text"),b.get("formula"),*table)
        doc.add("algorithm",b["heading"],b.get("pseudocode"))
    for item in page.get("cases") or [page]:
        details=[" — ".join(pair) for pair in item.get("details") or [] if isinstance(pair,list)
                 and all(isinstance(v,str) for v in pair)]
        doc.add("algorithm",item.get("title") or "Method",item.get("intro"),item.get("explanation"),*details)
    doc.add("interview","Review",*(page.get("review") or []))


def lesson_document(row,blocked,stats):
    ch=row.chapter
    doc=Document(f"{ch.module}/{ch.slug}/{row.slug}",row.title,"lesson",ch.module,ch.slug,row.slug,row.pk,ch.level)
    p=row.content
    doc.add("concept",ch.title,p.get("theory"),p.get("application"))
    doc.add("complexity","Complexity",p.get("cost"))
    doc.add("mistake","Common mistake",p.get("why"))
    page=p.get("readings",{}).get("Python") or p.get("reading")
    if page:
        reading(doc,page)
    guide=p.get("dsa") or p.get("linked") or p.get("sorting") or {}
    doc.add("algorithm","Algorithm",guide.get("algorithm"),guide.get("diagram"))
    for mistake in guide.get("mistakes",[]):
        if isinstance(mistake,list) and len(mistake)==3:
            doc.add("mistake","Common mistake",mistake[-1])
    for entry in guide.get("interviews",[]) + p.get("interviews",[]):
        if isinstance(entry,list) and len(entry)==2:
            doc.add("interview",entry[0],entry[1])
    examples(doc,p,blocked,stats)
    return doc


def samples(items):
    return [f"Sample input\n{s['input']}\nSample output\n{s['output']}" for s in items
            if isinstance(s,dict) and "input" in s and "output" in s]


def expected_sources():
    keys={"roadmap", *("practice/"+key for key in PRACTICE), *("visualizer/"+key for key in VISUALS)}
    rows=Lesson.objects.filter(chapter__module__in=MODULES).values_list(
        "chapter__module","chapter__slug","slug","problems")
    for module,chapter,slug,problems in rows:
        owner=f"{module}/{chapter}/{slug}"
        keys.add(owner)
        keys.update(owner+"/problem/"+p["id"] for p in problems)
    return keys


def documents(stats):
    rows=list(Lesson.objects.filter(chapter__module__in=MODULES).select_related("chapter").defer("questions").order_by("id"))
    if {r.chapter.module for r in rows}!=set(MODULES):
        raise ValueError("Incomplete course catalog")
    blocked={norm(p["solution"]) for r in rows for p in r.problems if p.get("solution")}
    for row in rows:
        owner=lesson_document(row,blocked,stats)
        yield owner
        for p in row.problems:
            doc=Document(owner.source+"/problem/"+p["id"],p["title"],"problem",owner.module,
                         owner.chapter,owner.slug,row.pk,p.get("difficulty") or owner.difficulty)
            bounds=p.get("bounds")
            if not bounds and isinstance(p.get("limit"),int):
                bounds=f"One integer n, 1 ≤ n ≤ {p['limit']}."
            doc.add("problem",row.title,p.get("statement"),bounds,*samples([p.get("sample"),p.get("extraSample")]))
            yield doc
    for p in catalog["problems"]:
        doc=Document("practice/"+p["id"],p["title"],"practice",difficulty=p["difficulty"])
        constraints=p.get("constraints")
        doc.add("problem",", ".join(p["topics"]),p["description"],p.get("inputFormat"),p.get("outputFormat"),
                *(constraints if isinstance(constraints,list) else [constraints]),*samples(p["examples"]))
        yield doc
    for key,title in VISUALS.items():
        doc=Document("visualizer/"+key,title+" visualizer","visualizer")
        doc.add("visualizer",title,"Trace "+title+" step by step on an array and inspect comparisons.")
        yield doc
    doc=Document("roadmap","Learning Roadmap","roadmap")
    doc.add("roadmap","DSA learning path","Weekly learning goals and practice problems for "+", ".join(MODULES.values()))
    yield doc

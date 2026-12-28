"""Build trusted Linked Lists lessons. No request or database code runs here."""
from collections import Counter,defaultdict
from django.core.management.base import BaseCommand,CommandError
from django.db import transaction
from api.models import Chapter,Lesson
from api.linked.problems import STRUCTURES,rows,source,tasks
from api.linked.portable import portable
from .seed_course import example,question

DIAGRAMS={
    "single":"head → A@100 [4 | @356] → B@356 [7 | ∅] ← tail",
    "double":"head → A@100 [∅ | 4 | B] ⇄ B@356 [A | 7 | ∅] ← tail",
    "ring":"head → A@100 [4 | B] → B@356 [7 | A] ← tail\n       ↑_____________________↓",
    "both":"head → A@100 [B | 4 | B] ⇄ B@356 [A | 7 | A] ← tail\n       ↑_________wrap___________↓",
}
COMPANIONS={"fundamentals":["single"],"singly":["single","reverse"],"doubly":["double"],
            "circular":["ring","both"],"algorithms":["middle","reverse"]}


def worked(title,code,stdin,output,note):
    # Assign short, deterministic node labels without following cycles.
    identities={}
    def label(v):
        if v is None:
            return "∅"
        if type(v).__name__=="Node":
            identities.setdefault(v,len(identities))
            return "N"+str(identities[v])
        if type(v) in (int,str,bool,float):
            return repr(v)[:60]
        if type(v) in (list,tuple):
            return "["+", ".join(label(x) for x in v[:10])+"]"
        return type(v).__name__

    def snapshot(env):
        state={}
        for name,v in env.items():
            if name.startswith(("_",".")) or callable(v):
                continue
            if type(v).__name__=="Node":
                state[name]=f"{label(v)}({getattr(v,'value','?')}) → {label(getattr(v,'next',None))}"
            elif type(v).__name__=="Chain":
                state[name]=f"head {label(getattr(v,'head',None))}, tail {label(getattr(v,'tail',None))}"
            else:
                state[name]=label(v)
        return state

    demo=example(code,stdin,trace_limit=1100,snapshot_values=snapshot)
    if demo["output"]!=output or demo["steps"][-1]["event"]!="return":
        raise CommandError("Incorrect or truncated example "+title)
    demo.update(label=title,explanation=note)
    return demo


def build_linked():
    chapters=[]
    by_key={}
    methods=defaultdict(list)
    for key,name,text in rows("methods.txt"):
        methods[key].append([name,text])
    for family,keys in [("both",["nodes","types","walk","insert","delete","reverse","dedup"]),
                        ("ring",["nodes","types","walk","insert","delete"]),
                        ("double",["nodes","types","walk","insert","delete"])]:
        methods[family]=[item for key in keys for item in methods[key]]
    for row in rows("lessons.txt"):
        if row[0].startswith("#"):
            tag,title,level,desc=row
            # Keep the stored range inside Chapter.level's 16-character limit.
            if level=="Medium to Advanced":
                level="Medium-Advanced"
            slug=tag[1:]
            group=[]
            chapters.append((dict(slug=slug,title=title,level=level,description=desc,position=len(chapters)+1),group))
            demos=[portable(k) for k in COMPANIONS[slug]]
            continue
        key,title,mode,theory,app,algorithm,cost,bad,fix,why,note=row
        fix=fix.replace("\\n","\n")
        layout=mode.split(":")[1]
        guide=dict(mode=mode,diagram=DIAGRAMS[layout],methods=methods[key],algorithm=algorithm.replace(";","\n"),
                   mistakes=[[bad,fix,why]],interviews=[],portable=demos)
        if key=="memory":
            guide["diagram"]="Array   @100 [4]  @104 [7]   (four-byte slots)\nList    "+guide["diagram"]
        if key=="cycles":
            guide["diagram"]="head → A@100 → B@356 → C@180 → D@232\n                 ↑_______________↓"
        content=dict(lab="linked-"+key,linked=guide,examples=[],links=[],theory=theory,application=app,cost=cost,
                     note=note,bad=bad,fix=fix,why=why,translations=dict(**demos[0]["code"],output=demos[0]["output"]))
        lesson=dict(slug=key,title=title,position=len(group)+1,content=content,questions=[],problems=[])
        group.append(lesson)
        by_key[key]=lesson
    for tag,title,a,b,c,why in rows("questions.txt"):
        key=tag.rstrip("!")
        by_key[key]["questions"].append(question("Dry run" if key!=tag else "Concept",title,[a,b,c],why))
    for key,title,answer in rows("interviews.txt"):
        by_key[key]["content"]["linked"]["interviews"].append([title,answer])
    strategies={name:(baseline,steps,cost) for name,baseline,steps,cost in rows("strategies.txt")}
    levels=Counter()
    for key,task in tasks():
        levels[task["difficulty"]]+=1
        lesson=by_key[key]
        lesson["problems"].append(task)
        for case in task["tests"]:
            if example(task["solution"],case["input"],False)["output"]!=case["output"]:
                raise CommandError(f"Invalid fixture for {task['title']} {case}")
        if task["title"] in strategies:
            baseline,steps,cost=strategies[task["title"]]
            lesson["content"]["linked"]["methods"].append([task["title"]," ".join([task["statement"],"Baseline approach.",baseline,"Pointer algorithm.",steps,cost])])
        sample=task["sample"]
        demo=worked(task["title"],task["solution"],sample["input"],sample["output"],task["statement"]+" "+task["hint"])
        lesson["content"]["examples"].append(demo)
    for key,title,body,raw,expected,note in rows("extra.txt"):
        code=source(key,"cycle" if key=="cycles" else "plain",body)
        by_key[key]["content"]["examples"].append(worked(title,code,raw.replace("/","\n"),expected,note))
    for key,double,ring,title in [("walk",False,False,"Singly linked"),("both",True,False,"Doubly linked"),
                                  ("ring",False,True,"Circular singly linked"),("double",True,True,"Circular doubly linked")]:
        driver=f"\nc = Chain([2, 5], {double}, {ring})\nc.insert(1, 3)\nprint(c.values())\nc.remove(0)\nc.reverse()\nprint(c.values())"
        demo=worked(title+" · full implementation",STRUCTURES+driver,"","[2, 3, 5]\n[5, 3]",
                    "The flags select the layout. Insert 3 between 2 and 5, remove the head, then reverse the two survivors.")
        by_key[key]["content"]["examples"].append(demo)
    if levels!={"Easy":20,"Medium":20,"Hard":10} or len(by_key)!=20:
        raise CommandError("Unexpected coverage")
    for row in by_key.values():
        if not row["problems"] or not row["content"]["linked"]["interviews"] or len(row["questions"])!=4:
            raise CommandError(row["title"])
        row["minutes"]=10+5*len(row["problems"])+3*len(row["content"]["examples"])
    return chapters


class Command(BaseCommand):
    help="Import the Linked Lists module by stable chapter and lesson slugs."

    @transaction.atomic
    def handle(self,**options):
        for meta,group in build_linked():
            chapter,_=Chapter.objects.update_or_create(module="linked-lists",slug=meta["slug"],defaults=meta)
            for row in group:
                Lesson.objects.update_or_create(chapter=chapter,slug=row["slug"],defaults=row)
            self.stdout.write(f"{chapter.title}: {len(group)} lessons")

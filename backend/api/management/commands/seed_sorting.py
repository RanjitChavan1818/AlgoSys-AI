"""Import trusted sorting lessons and check every authored grading fixture."""
from collections import defaultdict
from django.core.management.base import BaseCommand,CommandError
from django.db import transaction
from api.models import Chapter,Lesson
from api.sorting.portable import portable
from api.sorting.tasks import rows,tasks,MERGE
from .seed_course import example,question


def build_sorting():
    chapters=[]
    groups={}
    for fields in rows("lessons.txt"):
        if fields[0].startswith("#"):
            tag,title,description,cost,algorithm=fields
            key=tag[1:]
            level="Easy" if key in ("bubble","selection","insertion") else "Medium"
            chapter=dict(slug=key+"-sort",title=title,description=description,level=level,position=len(chapters)+1)
            group=groups[key]=[]
            chapters.append((chapter,group))
            demo=portable(key)
            continue
        name,theory,application,bad,fix,why,note=fields
        guide=dict(id=key,algorithm=algorithm.replace(";","\n"),portable=[demo],interviews=[],mistakes=[[bad,fix,why]])
        content=dict(theory=theory,application=application,bad=bad,fix=fix,why=why,note=note,cost=cost,
                     sorting=guide,examples=[],lab="sort-"+key,links=[],
                     translations=dict(**demo["code"],output=demo["output"]))
        group.append(dict(slug="techniques" if group else "principles",position=len(group)+1,title=name,
                          questions=[],problems=[],content=content))

    counts=defaultdict(int)
    for tag,prompt,a,b,c,why in rows("quiz.txt"):
        key=tag.rstrip("!")
        dry=tag!=key
        position=int(counts[tag]>=(1 if dry else 5))
        groups[key][position]["questions"].append(question("Dry run" if dry else "Concept",prompt,[a,b,c],why))
        counts[tag]+=1
    for key,prompt,answer in rows("interviews.txt"):
        pos=int(counts[key+"-qa"]>=2)
        groups[key][pos]["content"]["sorting"]["interviews"].append([prompt,answer])
        counts[key+"-qa"]+=1
    for key,task in tasks(example):
        for case in [task["sample"],*task["tests"]]:
            if example(task["solution"],case["input"],False)["output"]!=case["output"]:
                raise CommandError(f"Invalid fixture for {task['title']} on {case['input']}")
        row=groups[key][int(counts[key+"-tasks"]>=3)]
        counts[key+"-tasks"]+=1
        row["problems"].append(task)
        demo=example(task["solution"],task["sample"]["input"],trace_limit=500)
        if demo["steps"][-1]["event"]!="return":
            raise CommandError("Trace truncated for "+task["title"])
        demo.update(label=task["title"],explanation=task["statement"]+" "+task["hint"])
        row["content"]["examples"].append(demo)

    for key,title,source,note in rows("variants.txt"):
        program="a=list(map(int,input().split()))\n"+source.replace("MERGE",MERGE).replace(";","\n")
        record=example(program,"4 1 3 2",trace_limit=500)
        if record["output"]!="1 2 3 4" or record["steps"][-1]["event"]!="return":
            raise CommandError(title)
        record.update(label=title,explanation=note)
        groups[key][1]["content"]["examples"].insert(0,record)
    for key,group in groups.items():
        if (len(group)!=2 or counts[key]!=10 or counts[key+"!"]!=3 or
            counts[key+"-tasks"]!=5 or counts[key+"-qa"]!=5):
            raise CommandError("Unexpected curriculum totals for "+key)
        for row in group:
            row["minutes"]=6+8*len(row["problems"])+2*len(row["questions"])
    return chapters


class Command(BaseCommand):
    help="Upsert the six Sorting chapters by stable slugs."

    @transaction.atomic
    def handle(self,**options):
        for meta,group in build_sorting():
            chapter,_=Chapter.objects.update_or_create(module="sorting",slug=meta["slug"],defaults=meta)
            for row in group:
                Lesson.objects.update_or_create(chapter=chapter,slug=row["slug"],defaults=row)
            self.stdout.write(f"{chapter.title}: {len(group)} lessons")

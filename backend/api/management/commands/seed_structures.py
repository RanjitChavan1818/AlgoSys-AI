"""Upsert trusted repository lessons, with separate input and answer fixtures."""
from collections import Counter
from django.core.management.base import BaseCommand,CommandError
from django.db import transaction
from api.models import Chapter,Lesson
from api.structures.bank import rows,tasks
from api.structures.portable import portable
from .seed_course import example,question


def build(module):
    chapters=[]
    index={}
    for fields in rows(module):
        if fields[0].startswith("#"):
            tag,title,level,desc=fields
            group=[]
            meta=dict(slug=tag[1:],title=title,description=desc,level=level,position=len(chapters)+1)
            chapters.append((meta,group))
            demo=portable(module+"-"+meta["slug"])
            continue
        key,title,mode,theory,application,algorithm,cost,bad,fix,why,note,diagram=fields
        guide=dict(mode=mode,diagram=diagram.replace("~","\n"),algorithm=algorithm.replace(";","\n"),
                   mistakes=[[bad,fix,why]],interviews=[],portable=[demo])
        content=dict(dsa=guide,theory=theory.replace("~","\n"),application=application,cost=cost,bad=bad,fix=fix,why=why,note=note,
                     examples=[],lab=module,links=[],translations=dict(**demo["code"],output=demo["output"]))
        lesson=dict(slug=key,position=len(group)+1,title=title,content=content,problems=[],questions=[])
        group.append(lesson)
        index[key]=lesson
    for tag,prompt,*rest in rows(module,"_qa"):
        row=index[tag.rstrip("?")]
        if tag.endswith("?"):
            row["content"]["dsa"]["interviews"].append([prompt,rest[0]])
        else:
            row["questions"].append(question("Concept",prompt,rest[:-1],rest[-1]))
    for key,task in tasks(module):
        lesson=index[key]
        for case in [task["sample"],*task["tests"]]:
            actual=example(task["solution"],case["input"],False)["output"]
            if actual!=case["output"]:
                raise CommandError(f"{task['title']} on {case['input']}: {actual} vs {case['output']}")
        demo=example(task["solution"],task["sample"]["input"],trace_limit=1200)
        if demo["steps"][-1]["event"]!="return":
            raise CommandError("Truncated trace "+task["title"])
        demo.update(label=task["title"],explanation=task["statement"]+" "+task["hint"])
        lesson["content"]["examples"].append(demo)
        lesson["problems"].append(task)
    for meta,group in chapters:
        if sum(len(l["questions"]) for l in group)!=10 or sum(len(l["content"]["dsa"]["interviews"]) for l in group)!=5:
            raise CommandError(meta["title"])
        for row in group:
            if not row["problems"] or not row["questions"]:
                raise CommandError(row["title"])
            for p in row["problems"]:
                p["difficulty"]="Hard" if meta["level"]=="Medium-Advanced" else "Medium" if meta["level"]=="Easy to Medium" else meta["level"]
            row["minutes"]=7+6*len(row["problems"])+2*len(row["questions"])
    return chapters


class Command(BaseCommand):
    help="Load data structures and algorithms with stable lesson identifiers."
    def add_arguments(self,parser):
        parser.add_argument("modules",nargs="+",choices=["stack","queue","trees","graphs","hashing","dp"])

    @transaction.atomic
    def handle(self,modules,**options):
        for module in modules:
            for meta,group in build(module):
                chapter,_=Chapter.objects.update_or_create(module=module,slug=meta["slug"],defaults=meta)
                for row in group:
                    Lesson.objects.update_or_create(chapter=chapter,slug=row["slug"],defaults=row)
                self.stdout.write(f"{chapter.title}: {len(group)} lessons")

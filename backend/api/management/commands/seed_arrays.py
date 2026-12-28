"""Seed reviewed repository content only. No program is read from a request or the database."""
from collections import Counter
import re

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.text import slugify

from api.arrays.portable import portable
from api.arrays.tasks import problems, ROOT
from api.models import Chapter, Lesson
from .seed_course import example, question


def lines(file):
    for line in (ROOT/file).read_text(encoding="utf-8-sig").splitlines():
        if line.strip():
            yield line


def predictions(output):
    # Keep alternatives in the same format as the actual output.
    numbers=list(re.finditer(r"-?\d+",output))
    choices=[output]
    if numbers:
        for match,delta in ((numbers[0],1),(numbers[-1],-1),(numbers[-1],2)):
            choices.append(output[:match.start()]+str(int(match.group())+delta)+output[match.end():])
    else:
        choices.extend(["False" if output=="True" else "True","None","IndexError"])
    return choices


def original_arrays():
    chapters=[]
    rows={}
    for line in lines("lessons.txt"):
        if line.startswith("#"):
            slug,title,desc,level,application,bad,fix,why,lab,*links=line[1:].split("|")
            chapter=dict(slug=slug,title=title,description=desc,level=level,position=len(chapters)+1)
            lessons=[]
            chapters.append((chapter,lessons))
            continue
        title,theory,code,note,cost,q=line.split("|")
        prompt,*choices=q.split("~")
        demo=example(code.replace(";","\n"))
        num=len(chapters),len(lessons)+1
        content=dict(theory=theory,examples=[demo],cost=cost,note=note,translations=portable(num[0]),
                     application=application,bad=bad,fix=fix,why=why,lab={(3,1):"update",(3,3):"delete",(5,1):"linear",(6,2):"insertion",(7,1):"reverse",(7,3):"traverse",(14,2):"turn"}.get(num,lab),links=links[0].split(",") if links else [])
        row=dict(slug=slugify(title),title=title,position=num[1],content=content,
                 questions=[question("Concept",prompt,choices,theory)],problems=[])
        rows[num]=row
        lessons.append(row)
        if num[1]==1 or num[1]==2 and num[0] not in (2,16):
            row["questions"].append(question("Predict","Predict the Python output.\n"+demo["code"],
                predictions(demo["output"]),note))
    for line in lines("worked.txt"):
        key,label,source,note=line.split("|")
        row=rows[tuple(map(int,key.split(".")))]
        demo=example(source.replace(";","\n"))
        demo.update(label=label,explanation=note)
        row["content"]["examples"].append(demo)
    for line in lines("review.txt"):
        header,prompt,a,b,c,reason=line.split("|")
        key,*kind=header.split()
        row=rows[tuple(map(int,key.split(".")))]
        row["questions"].append(question("Complexity" if kind else "Concept",prompt,[a,b,c],reason))
    for ch,ls,task in problems(example):
        for case in [task["sample"],*task["tests"]]:
            if example(task["solution"],case["input"],False)["output"]!=case["output"]:
                raise CommandError(f"Reference mismatch: {task['title']} for {case['input']}")
        rows[ch,ls]["problems"].append(task)
    for row in rows.values():
        if not row["problems"]:
            raise CommandError("No practice for "+row["title"])
        row["minutes"]=5+3*len(row["content"]["examples"])+2*len(row["questions"])+5*len(row["problems"])
    return chapters


def build_arrays():
    from api.arrays.curriculum import assemble
    return assemble(original_arrays(), example, question)


class Command(BaseCommand):
    help="Upsert Arrays by module, chapter and lesson slug. Retain learner history."

    def handle(self,**options):
        from api.arrays.curriculum import assemble, archive, transfer
        old = original_arrays()
        chapters = assemble(old, example, question)
        questions,levels=Counter(),Counter()
        with transaction.atomic():
            migrating = archive(old)
            for meta,lessons in chapters:
                chapter,_=Chapter.objects.update_or_create(module="arrays",slug=meta["slug"],defaults=meta)
                for row in lessons:
                    Lesson.objects.update_or_create(chapter=chapter,slug=row["slug"],defaults=row)
                    questions.update(q["kind"] for q in row["questions"])
                    levels.update(p["difficulty"] for p in row["problems"])
            if migrating:
                transfer()
        self.stdout.write(f"{len(chapters)} chapters, {sum(len(ls) for _,ls in chapters)} lessons. {questions} {levels}")


"""Upsert trusted Searching content without touching learner records."""
from collections import Counter
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from api.models import Chapter, Lesson
from api.arrays.tasks import problems
from api.searching.tasks import rows,tasks,KEY
from api.searching.portable import portable
from .seed_course import example,question

TOPICS=[
    ("linear-search","Linear Search","Easy","Trace a sequential scan and choose the right stopping rule for duplicates, strings and grids.",5),
    ("binary-search","Binary Search","Easy to Advanced","Prove which candidates can be discarded, from exact lookups to monotone optimization.",10),
]
MISTAKES=[
("scan","for i in range(len(a)+1):","for i in range(len(a)):","The final valid position is n−1. A miss must never read a[n]."),
("scan","if a[i]!=x: return -1","if a[i]==x: return i\n# return -1 after the loop","A single mismatch rules out only that position."),
("repeat","if a[i]==x: return a[i]","if a[i]==x: return i","The contract requests a location rather than the key itself."),
("repeat","if a[i]==x: return i  # last","if a[i]==x: last=i","Initialize last to −1 and return it after every position has been checked."),
("recursive","tail=a[-1]","if not a: return -1\ntail=a[-1]","An empty input has no sentinel slot."),
("recursive","find(i+1)","return find(i+1)","Propagate the index through all recursive frames."),
("halves","lo,hi=1,len(a)","lo,hi=0,len(a)-1","A closed interval must include index zero and exclude index n."),
("halves","int m=(lo+hi)/2;","int m=lo+(hi-lo)/2;","In fixed-width arithmetic the sum of large indices can overflow."),
("halves","if a[m]<x: lo=m","if a[m]<x: lo=m+1","A failed probe must leave the closed interval, even for two candidates."),
("directions","if a[m]<x: lo=m+1  # descending","if a[m]<x: hi=m-1","Descending order puts larger values to the left."),
("directions","binary(unsorted,x)","linear(unsorted,x)","Standard binary elimination requires ordered input. Sorting may lose original positions."),
("bounds","while lo<=hi:  # hi=n","while lo<hi:","Half-open bounds stop on equality to avoid reading slot n."),
("bounds","if a[m]<=x: lo=m+1  # lower","if a[m]<x: lo=m+1","Lower bound keeps equal items while upper bound skips them."),
("duplicates","if a[m]==x: return m  # first","if a[m]>=x: hi=m  # half-open","Retain equal values and verify the final lower bound."),
("neighbors","floor=a[upper-1]","floor=a[upper-1] if upper else None","Python index −1 would silently select the maximum."),
("capacity","ok = hours == deadline","ok = hours <= deadline","Exact equality can revert to false as speed rises. A deadline allows earlier completion."),
]
EXTRA=[
("scan","Basic linear search","Return the first index or −1.","7/8 2 7 4",KEY+";def find():;    for i in range(len(a)):;        if a[i]==x:;            return i;    return -1;print(find())","Only return failure after the loop finishes."),
("recursive","Recursive scan","Return the first matching index or −1.","2/4 1 2 2",KEY+";def find(i):;    if i==len(a):;        return -1;    if a[i]==x:;        return i;    return find(i+1);print(find(0))","Stop at the end before indexing. Return the result of each smaller suffix."),
("recursive","Sentinel scan","Find a match while restoring the original array.","5/1 2 3",KEY+";def find():;    if not a:;        return -1;    last=a[-1];    a[-1]=x;    i=0;    while a[i]!=x:;        i+=1;    a[-1]=last;    return i if i<len(a)-1 or last==x else -1;print(find())","Reject an artificial hit after restoring the original last value."),
("directions","Descending order","Find a matching index in descending data.","7/9 7 4 2",KEY+";lo=0;hi=len(a)-1;ans=-1;while lo<=hi:;    m=lo+(hi-lo)//2;    if a[m]==x:;        ans=m;        break;    if a[m]<x:;        hi=m-1;    else:;        lo=m+1;print(ans)","Reverse the elimination direction because large keys appear earlier."),
]


def original_searching():
    chapters=[]
    index={}
    lessons=iter(rows("lessons.txt"))
    for i,(slug,title,level,desc,n) in enumerate(TOPICS,1):
        group=[]
        chapters.append((dict(slug=slug,title=title,level=level,description=desc,position=i),group))
        for pos in range(1,n+1):
            key,name,mode,theory,cost,application,algorithm=next(lessons)
            demos=portable(key)
            errors=[item[1:] for item in MISTAKES if item[0]==key]
            qa=[item[1:] for item in rows("interviews.txt") if item[0]==key]
            search=dict(algorithm=algorithm.replace(";","\n"),portable=demos,interviews=qa,mistakes=errors)
            content=dict(theory=theory,application=application,cost=cost,lab="search-"+mode,links=[],
                translations=dict(**demos[0]["code"],output=demos[0]["output"]),search=search,
                examples=[],note=qa[0][1],bad="",fix="",why="")
            index[key]=dict(slug=key,title=name,position=pos,questions=[],problems=[],content=content)
            group.append(index[key])
    for label,prompt,a,b,c,why in rows("quiz.txt"):
        key=label.rstrip("!")
        index[key]["questions"].append(question("Dry run" if label!=key else "Concept",prompt,[a,b,c],why))

    def worked(key,title,prompt,code,stdin,hint):
        demo=example(code,stdin,trace_limit=500)
        demo.update(label=title,explanation=prompt+" "+hint)
        if demo["steps"][-1]["event"]!="return":
            raise CommandError("Incomplete trace for "+title)
        index[key]["content"]["examples"].append(demo)
        return demo

    for key,task in tasks(example):
        index[key]["problems"].append(task)
    for _,_,task in problems(example):
        if task["title"]=="Count target occurrences":
            index["repeat"]["problems"].append(task)
        if task["title"]=="Recursive search":
            worked("directions",task["title"],task["statement"],task["solution"],task["sample"]["input"],task["hint"])
    for key,title,prompt,stdin,source,hint in EXTRA:
        worked(key,title,prompt,source.replace(";","\n"),stdin.replace("/","\n"),hint)
    for key,row in index.items():
        for task in row["problems"]:
            sample=task["sample"]
            demo=worked(key,task["title"],task["statement"],task["solution"],sample["input"],task["hint"])
            if demo["output"]!=sample["output"]:
                raise CommandError(task["title"])
        row["minutes"]=6+3*len(row["content"]["examples"])+2*len(row["questions"])+5*len(row["problems"])
    for (_,group),(nt,nq,nd,ni) in zip(chapters,[(10,15,5,5),(20,25,10,15)]):
        counts=Counter(q["kind"] for l in group for q in l["questions"])
        if (counts!={"Concept":nq,"Dry run":nd} or sum(len(l["problems"]) for l in group)!=nt
            or sum(len(l["content"]["search"]["interviews"]) for l in group)!=ni):
            raise CommandError(str(counts))
    return chapters


def build_searching():
    from api.searching.readings import assemble
    return assemble(original_searching(),example)


class Command(BaseCommand):
    help="Import the two Searching chapters by stable slugs."

    @transaction.atomic
    def handle(self,**options):
        from api.course_merge import archive,transfer
        from api.searching.readings import assemble
        old=original_searching()
        chapters=assemble(old,example)
        active={(ch["slug"],row["slug"]) for ch,group in chapters for row in group}
        migrating=archive(old,"searching",active)
        for meta,group in chapters:
            chapter,_=Chapter.objects.update_or_create(module="searching",slug=meta["slug"],defaults=meta)
            for row in group:
                Lesson.objects.update_or_create(chapter=chapter,slug=row["slug"],defaults=row)
            self.stdout.write(f"{chapter.title}: {len(group)} lessons")

        if migrating:
            transfer("searching")

"""Import only trusted, version-controlled course sources. No database or request code runs here."""
import contextlib
import ast
import io
import sys
from collections import defaultdict
from pathlib import Path
from random import Random

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify
from ..introduction import reading
from .. import variables, operators, input_output, control_flow, dsa_math, patterns, recursion_lessons, complexity, workshops

from api.models import Chapter, Lesson, LessonProgress

ROOT = Path(__file__).parent
COUNTS = [10, 15, 20, 10, 15, 20, 15, 25, 10, 20, 25, 15, 20, 20]
# Each row contains a faulty expression, its repair, a reason, and a portable worked example.
NOTES = [
("print(Hello)", 'print("Hello")', "Without quotes Hello names a variable. Print a string literal for a fixed greeting.", "int width=4, height=3;", "width*height", 12),
("a = b\nb = a", "temp = a\na = b\nb = temp", "The first assignment destroys the old a, so save it before overwriting.", "int a=3,b=5,temp=a; a=b; b=temp;", "a", 5),
("if n = 4:", "if n == 4:", "Equality tests values. A single equals sign cannot serve as this Python test.", "int n=13;", "n & 1", 1),
("input() + 1", "int(input()) + 1", "Read digits as text and convert before arithmetic.", "int a=12,b=8;", "a+b", 20),
("if age > 18:", "if age >= 18:", "An inclusive cutoff must include the exact boundary.", "int age=18;", "age>=18 ? 1 : 0", 1),
("range(1, n)", "range(1, n+1)", "The stop value is excluded. Include n when adding 1 through n.", "int s=0;\nfor(int i=1;i<=4;i++){s+=i;}", "s", 10),
("def double(x):\n    print(x*2)", "def double(x):\n    return x*2", "A caller needing a result cannot use the return value of print.", "int x=4;", "twice(x)", 8),
("while d*d < n:", "while d*d <= n:", "A strict bound misses the square root of a perfect square during trial division.", "int a=18,b=12;\nwhile(b!=0){int r=a%b;a=b;b=r;}", "a", 6),
('"*" * row', '"*" * (row+1)', "With zero-based rows, the first increasing row needs one symbol.", "int row=3;", "2*row+1", 7),
("def f(n): return n*f(n-1)", "def f(n): return 1 if n==0 else n*f(n-1)", "A nonnegative factorial needs a stopping case and a multiplicative identity.", "int n=4;", "fact(n)", 24),
("while n>1: n-=1", "while n>1: n//=2", "Decrementing visits every size. Halving gives logarithmic reductions.", "int n=16,k=0;\nwhile(n>1){n/=2;k++;}", "k", 4),
("grid = [[0]*3]*2", "grid = [[0]*3 for _ in range(2)]", "Repeating a list of references aliases the same mutable row.", "int total=0;\nfor(int x=1;x<=3;x++){total+=x;}", "total", 6),
("best = 0", "best = sum(a[:k])", "Initialize a maximum window from a valid window to handle entirely negative arrays.", "int a=3,b=-1,c=6;", "a+b>b+c ? a+b : b+c", 5),
("a[len(a)]", "a[len(a)-1]", "For a nonempty sequence the last index is one below its length.", "int length=4;", "length-1", 3),
]


def translations(index):
    _, _, _, setup, expression, output = NOTES[index-1]
    fn = {7: "int twice(int x){return x*2;}\n", 10: "int fact(int n){return n==0?1:n*fact(n-1);}\n"}.get(index, "")
    body = setup.replace("\n", "\n    ")
    return {
        "C": f'#include <stdio.h>\n{fn}int main(void){{\n    {body}\n    printf("%d\\n", {expression});\n    return 0;\n}}',
        "C++": f'#include <iostream>\n{fn}int main(){{\n    {body}\n    std::cout << ({expression}) << "\\n";\n}}',
        "Java": "class Main {\n" + ("static "+fn if fn else "") +
                f'public static void main(String[] args){{\n    {body}\n    System.out.println({expression});\n}}\n}}',
        "output": str(output),
    }


def example(source, n=None, trace=True, *, trace_limit=150, snapshot_values=None):
    # Build-time only. The source is a literal in the reviewed curriculum files.
    stream, steps = io.StringIO(), []
    program = compile(source, "<authored>", "exec")
    def snapshot(frame, event, arg):
        if frame.f_code.co_filename != "<authored>":
            return None
        if event in ("line", "return") and len(steps) < trace_limit:
            values = snapshot_values(frame.f_locals) if snapshot_values else {k: repr(v)[:100] for k,v in frame.f_locals.items()
                      if not k.startswith(("_", ".")) and type(v) in (int,float,bool,str,list,tuple,dict,type(None))}
            steps.append(dict(line=frame.f_lineno, frame=frame.f_code.co_name, values=values,
                              output=stream.getvalue().rstrip(), event=event))
        return snapshot
    before = sys.gettrace()
    try:
        with contextlib.redirect_stdout(stream):
            if trace:
                sys.settrace(snapshot)
            inputs = iter(str(n).splitlines())
            env = {"input": lambda: next(inputs)}
            exec(program, env)
    finally:
        sys.settrace(before)
    return dict(code=source, output=stream.getvalue().rstrip(), steps=steps,
                lines=explain(source) if trace else [], stdin="" if n is None else str(n))


def explain(source):
    notes = {}
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node,ast.stmt):
            continue
        if isinstance(node,ast.Assign):
            text=f"Evaluate {ast.unparse(node.value)} first, then bind {ast.unparse(node.targets[0])} to the result."
        elif isinstance(node,ast.AugAssign):
            text=f"Update {ast.unparse(node.target)} using its previous value and {ast.unparse(node.value)}."
        elif isinstance(node,ast.For):
            text=f"Take each value from {ast.unparse(node.iter)} in turn and bind it to {ast.unparse(node.target)}."
        elif isinstance(node,ast.While):
            text=f"Check {ast.unparse(node.test)} before every pass. Stop when it becomes false."
        elif isinstance(node,ast.If):
            text=f"Run this branch only if {ast.unparse(node.test)} is true."
        elif isinstance(node,ast.Return):
            text="Finish this call and pass "+(ast.unparse(node.value) if node.value else "None")+" back to its caller."
        elif isinstance(node,ast.FunctionDef):
            text=f"Define {node.name} with parameters {ast.unparse(node.args)}. Its body runs on a call."
        elif isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and ast.unparse(node.value.func)=="print":
            text="Write "+", ".join(ast.unparse(arg) for arg in node.value.args)+" to standard output."
        else:
            text={ast.Break:"Exit the nearest loop immediately.",ast.Continue:"Skip to the next iteration.",
                  ast.Import:"Load the named standard library module.",ast.Assert:"Check the condition and stop if it fails.",
                  ast.Match:"Compare the value to the patterns below in order."}.get(type(node),"Run this operation for its effect on the current state.")
        notes[node.lineno]=text
    return [notes.get(i,"Select the alternative branch if the preceding test did not match.")
            for i in range(1,len(source.splitlines())+1)]


def tasks():
    groups = defaultdict(list)
    for line in (ROOT/"practice.txt").read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#"):
            i = int(line[1:])
            continue
        title, code = line.split("|",1)
        code = code.replace(";", "\n")
        imports = "".join("import "+lib+"\n" for lib in ("math","functools","itertools") if lib+"." in code)
        code = imports + "n = int(input())\n" + code
        limit = 9 if i==9 else 20 if i in (6,7,10,11,14) else 100 if i in (2,3,4,5,8,13) else 30
        cases = [dict(input=str(n), output=example(code,n,False)["output"])
                 for n in dict.fromkeys([4, 7, 1, limit, 2, 3, 5, 8, 9, min(limit,18), limit-1, min(limit,11)])]
        groups[i].append(dict(id=slugify(title)[:85], title=title, limit=limit,
                              sample=cases[0], tests=cases[1:], solution=code))
    return groups


def question(kind, title, answers, reason):
    options = list(dict.fromkeys(answers))
    Random(title).shuffle(options)
    return dict(kind=kind, title=title, options=options, answer=options.index(answers[0]), reason=reason)


PAIR_GROUPS = {
    "patterns": [
        ("Star and Shape Patterns", True, ("rows-columns-and-alignment", "symmetry-and-hollow-shapes")),
        ("Number and Alphabet Patterns", False, ("number-triangles", "alphabet-patterns")),
    ],
    "recursion": [
        ("Introduction to Recursion", True, ("base-cases-and-progress", "call-order-and-frames")),
        ("Recursive Problem Solving", False, ("trees-and-memoization", "backtracking-and-hanoi")),
    ],
}


def combine_pairs(slug, rows):
    sources = {r["slug"]: r for r in rows}
    merged = []
    for title, first, (keep, retire) in PAIR_GROUPS[slug]:
        row, other = sources.pop(keep), sources.pop(retire)
        row["title"] = title
        for field in ("questions", "problems"):
            row[field].extend(other[field])
        if slug == "patterns":
            keys = patterns.SHAPES if first else patterns.SYMBOLS
            outputs = {k: example(patterns.code(k, "Python"), trace=False)["output"] for k in keys}
            pages = {lang: patterns.reading(lang, first, outputs) for lang in dsa_math.LANGUAGES}
        else:
            pages = {lang: recursion_lessons.reading(lang, first) for lang in dsa_math.LANGUAGES}
        page = pages["Python"]
        row["content"].update(readings=pages, aliases=[retire], theory=page["lead"],
                              examples=[example(page["code"])])
        merged.append(row)
    if sources:
        raise ValueError(f"Unexpected lessons in {slug}")
    rows[:] = merged


def build(*, legacy_math=False, legacy_pairs=False, legacy_complexity=False, legacy_workshops=False):
    bank = tasks()
    notes = (ROOT/"notes.txt").read_text(encoding="utf-8-sig").splitlines()
    # Map task order to the most relevant subtopic, using one-based lesson numbers.
    assignments = {
        1:"12334", 2:"3343212132", 3:"1134444122", 4:"1313232234",
        5:"111323443412232", 6:"11113322224342535423",
        7:"111223344223314", 8:"1112553344425224433333442", 9:"1111112222222333333344442",
        10:"221134244433221", 11:"11222223344344332244",12:"1124133242",
        13:"1213222344232432113434231",14:"132214141312413"
    }
    offset=0
    chapters = []
    for line in (ROOT/"lessons.txt").read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#"):
            slug, name, desc = line[1:].split("|")
            lessons = []
            chapters.append((slug,name,desc,lessons))
            continue
        title, theory, quiz, rest = line.split("|",3)
        code, note = rest.rsplit("|",1)
        prompt, *answers = quiz.split("~")
        basic = example(code.replace(";", "\n"))
        lessons.append(dict(title=title, slug=slugify(title), problems=[],
                            content=dict(theory=theory,note=note,examples=[basic]),
                            questions=[question("Concept",prompt,answers,theory)]))
    for i, (_,_,_,lessons) in enumerate(chapters,1):
        bad, fix, why = NOTES[i-1][:3]
        for pos,task in zip(assignments[i],bank[i],strict=True):
            lessons[int(pos)-1]["problems"].append(task)
        for j, lesson in enumerate(lessons):
            content, questions = lesson["content"], lesson["questions"]
            application, cost = notes[offset].split("|")
            offset+=1
            content.update(application=application,cost=cost)
            content.update(bad=bad,fix=fix,why=why,translations=translations(i))
            for task in lesson["problems"][:2]:
                demo = example(task["solution"],4)
                demo["label"] = task["title"]
                content["examples"].append(demo)
            base = content["examples"][0]
            if len(content["examples"])<3:
                task=lesson["problems"][0]
                demo=example(task["solution"],7)
                demo["label"]=task["title"]
                content["examples"].append(demo)
            questions.append(question("Predict", "What does this Python program print?\n"+base["code"],
                                      [base["output"],"No output","A syntax error","A runtime exception"],
                                      content["note"]))
            if j==0:
                questions.append(question("Debug", "Which replacement fixes this issue?\n"+bad+"\n"+why.split(".")[0],
                                          [fix,bad,"pass"],why))
            count = COUNTS[i-1] // len(lessons) + int(j < COUNTS[i-1] % len(lessons))
            for k in range(count-len(questions)):
                task = lesson["problems"][k % len(lesson["problems"])]
                cases = [task["sample"],*task["tests"]]
                case = cases[(k//len(lesson["problems"])+1)%len(cases)]
                distractors = [c["output"] for c in cases if c["output"]!=case["output"]]
                choices = list(dict.fromkeys([case["output"],*distractors,"No output","TypeError"]))[:4]
                questions.append(question("Apply", task["title"]+f"\nInput: {case['input']}", choices,
                                          "Trace the reference calculation:\n"+task["solution"]))
            lesson["minutes"] = 6+2*len(questions)+3*len(lesson["problems"])
    for line in (ROOT/"drills.txt").read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#"):
            index,kind=line[1:].split(" ",1)
            continue
        position,prompt,right,second,third,reason=line.split("|")
        row=chapters[int(index)-1][3][int(position)-1]
        row["questions"].append(question(kind,prompt,[right,second,third],reason))
        row["minutes"]+=2
    for line in (ROOT/"challenges.txt").read_text(encoding="utf-8-sig").splitlines():
        chapter,lesson,title,statement,bounds,hint,source,*cases=line.split("|")
        checks=[]
        for case in cases:
            stdin,output=case.replace("/","\n").split(":")
            checks.append(dict(input=stdin,output=output))
        source=source.replace(";","\n")
        for case in checks:
            if example(source,case["input"],False)["output"]!=case["output"]:
                raise ValueError(f"Reference mismatch for {title}")
        row=chapters[int(chapter)-1][3][int(lesson)-1]
        row["problems"].append(dict(id=slugify(title),title=title,statement=statement,
                               bounds=bounds,hint=hint,sample=checks[0],tests=checks[1:],solution=source))
        row["minutes"]+=6
        if chapter=="13":
            trace=example(source,checks[0]["input"])
            trace.update(label=title,explanation=hint)
            row["content"]["examples"].append(trace)
    for line in (ROOT/"worked.txt").read_text(encoding="utf-8-sig").splitlines():
        chapter,lesson,title,code,note=line.split("|")
        demo=example(code.replace(";","\n"))
        demo.update(label=title,explanation=note)
        chapters[int(chapter)-1][3][int(lesson)-1]["content"]["examples"].append(demo)
    assert offset==len(notes)
    for row in chapters[0][3]:
        content = row["content"]
        content.update(reading(row["slug"], content["examples"][0]["output"]))
    for index, (slug, name, _, rows) in enumerate(chapters):
        if slug in workshops.GROUPS and not legacy_workshops:
            workshops.combine(slug, rows, question, example)
            chapters[index] = (slug, name, workshops.DESCRIPTIONS[slug], rows)
        if slug in complexity.GROUPS and not legacy_complexity:
            complexity.combine(slug, rows, question, example)
            chapters[index] = (slug, name, complexity.DESCRIPTIONS[slug], rows)
        if slug in PAIR_GROUPS and not legacy_pairs:
            combine_pairs(slug, rows)
            description = ("Derive 18 patterns from row counts, spacing and simple column rules." if slug == "patterns"
                           else "Follow calls and returns, then solve ten problems by shrinking the input.")
            chapters[index] = (slug, name, description, rows)
        if slug == dsa_math.CHAPTER and not legacy_math:
            dsa_math.combine(rows, question)
            chapters[index] = (slug, name, dsa_math.DESCRIPTION, rows)
        if slug in control_flow.GROUPS:
            control_flow.combine(slug, rows)
            chapters[index] = (slug, name, control_flow.DESCRIPTIONS[slug], rows)
        if slug == input_output.CHAPTER:
            input_output.combine(rows)
            chapters[index] = (slug, name, input_output.DESCRIPTION, rows)
        if slug == "operators":
            operators.combine(rows)
            chapters[index] = (slug, name, operators.DESCRIPTION, rows)
        if slug == variables.CHAPTER:
            for row in rows:
                variables.enrich(row)
            chapters[index] = (slug, name, variables.DESCRIPTION, rows)
    return chapters


def merge_math(chapter, rows):
    existing = {l.slug: l for l in chapter.lessons.select_for_update()}
    if not existing:
        return
    current = {row["slug"] for row in rows}
    if set(existing) == current:
        return
    if set(existing) != set(dsa_math.ROUTES):
        raise ValueError("Unexpected mathematics lessons. Review before importing.")
    original = next(c[3] for c in build(legacy_math=True) if c[0] == dsa_math.CHAPTER)
    for row in original:
        lesson = existing[row["slug"]]
        if lesson.questions != row["questions"] or lesson.problems != row["problems"]:
            raise ValueError("Mathematics assessments differ from the source. Review before merging.")

    by_user = defaultdict(dict)
    for state in LessonProgress.objects.select_for_update().filter(lesson__in=existing.values()):
        by_user[state.user_id][state.lesson_id] = state
    known = {p["id"] for row in rows for p in row["problems"]}
    for user_id, states in by_user.items():
        solved = {task for s in states.values() for task in s.solved}
        if solved - known:
            raise ValueError("Unmapped mathematics problem")
        for row in rows:
            sources = [existing[key] for key in row["content"]["aliases"]]
            records = [states[l.pk] for l in sources if l.pk in states]
            completed_tasks = [p["id"] for p in row["problems"] if p["id"] in solved]
            if not records and not completed_tasks:
                continue
            scores = [s.best for s in records if s.best is not None]
            if sum(scores) > len(row["questions"]):
                raise ValueError("Mathematics score exceeds available questions")
            dest = next((s for s in records if s.lesson_id == sources[0].pk), None)
            if dest is None:
                dest = records[0] if records else LessonProgress(user_id=user_id)
            dest.lesson = sources[0]
            dest.completed = len(records) == len(sources) and all(s.completed for s in records)
            dest.bookmarked = any(s.bookmarked for s in records)
            dest.visited = max((s.visited for s in records if s.visited), default=None)
            dest.best = sum(scores) if scores else None
            dest.solved = completed_tasks
            dest.save()
            for s in records:
                if s is not dest:
                    s.delete()
    for row in rows:
        keep, *retired = row["content"]["aliases"]
        existing[keep].slug = row["slug"]
        existing[keep].save(update_fields=["slug"])
        for key in retired:
            existing[key].delete()


def merge_grouped_lessons(chapter, rows, groups):
    existing = {lesson.slug: lesson for lesson in chapter.lessons.select_for_update()}
    if not existing:
        return
    old_keys = {key for _, _, keys in groups for key in keys}
    new_keys = {keys[0] for _, _, keys in groups}
    if set(existing) not in (old_keys, new_keys):
        raise ValueError(f"Unexpected lesson set for {chapter.slug}")
    legacy = {}
    if chapter.slug in workshops.GROUPS and set(existing) == old_keys:
        original = next(c[3] for c in build(legacy_workshops=True) if c[0] == chapter.slug)
        legacy = {r["slug"]: r["questions"] for r in original}
    if chapter.slug in complexity.GROUPS and set(existing) == old_keys:
        original = next(c[3] for c in build(legacy_complexity=True) if c[0] == chapter.slug)
        legacy = {r["slug"]: r["questions"] for r in original}
    for row, (_, _, keys) in zip(rows, groups, strict=True):
        sources = [existing[k] for k in keys if k in existing]
        for field in ("questions", "problems"):
            values = [v for lesson in sources for v in getattr(lesson, field)]
            if chapter.slug == "functions" and field == "questions":
                values = list(map(control_flow.beginner_question, values))
            expected = row[field]
            if legacy and field == "questions":
                expected = [q for key in keys for q in legacy[key]]
            if values != expected:
                raise ValueError(f"Review {chapter.slug} {field} before merging")
        if len(sources) == 1:
            continue
        states = defaultdict(list)
        for state in LessonProgress.objects.select_for_update().filter(lesson__in=sources):
            states[state.user_id].append(state)
        for records in states.values():
            dest = next((s for s in records if s.lesson_id == sources[0].pk), records[0])
            dest.lesson = sources[0]
            dest.completed = len(records) == len(keys) and all(s.completed for s in records)
            dest.bookmarked = any(s.bookmarked for s in records)
            dest.visited = max((s.visited for s in records if s.visited), default=None)
            scores = [s.best for s in records if s.best is not None]
            dest.best = sum(scores) if scores else None
            dest.solved = list(dict.fromkeys(task for s in records for task in s.solved))
            dest.save()
            for state in records:
                if state is not dest:
                    state.delete()
        for old in sources[1:]:
            old.delete()


def merge_operators(chapter, rows):
    """Transfer each retired lesson into its partner while holding the chapter lock."""
    existing = {l.slug: l for l in chapter.lessons.select_for_update()}
    expected = {slug for keep, retire, _ in operators.GROUPS for slug in (keep, retire)}
    if set(existing) - expected:
        raise ValueError("Unexpected operator lessons")
    for row, (keep, retire, _) in zip(rows, operators.GROUPS, strict=True):
        if retire not in existing:
            continue
        target, old = existing[keep], existing[retire]
        for field in ("questions", "problems"):
            if getattr(target, field) + getattr(old, field) != row[field]:
                raise ValueError(f"Unexpected operator {field}. Review before merging.")
        transfer_progress(target, old)
        old.delete()


def merge_input_output(chapter, row):
    sources = list(chapter.lessons.select_for_update().order_by("position"))
    if not sources:
        return
    slugs = tuple(l.slug for l in sources)
    if slugs not in (input_output.SLUGS, input_output.SLUGS[:1]):
        raise ValueError("Unexpected input and output lessons")
    for field in ("questions", "problems"):
        if [item for l in sources for item in getattr(l, field)] != row[field]:
            raise ValueError(f"Review input and output {field} before importing")
    for old in sources[1:]:
        transfer_progress(sources[0], old)
        old.delete()


def transfer_progress(target, old):
    for state in LessonProgress.objects.select_for_update().filter(lesson=old):
        dest = LessonProgress.objects.select_for_update().filter(lesson=target, user_id=state.user_id).first()
        if dest is None:
            state.lesson = target
            state.save(update_fields=["lesson"])
            continue
        dest.completed |= state.completed
        dest.bookmarked |= state.bookmarked
        if state.visited and (not dest.visited or state.visited > dest.visited):
            dest.visited = state.visited
        dest.solved = list(dict.fromkeys(dest.solved + state.solved))
        if state.best is not None:
            dest.best = (dest.best or 0) + state.best
        dest.save()
        state.delete()


class Command(BaseCommand):
    help = "Upsert the trusted fundamentals syllabus without touching user records"

    def add_arguments(self, parser):
        group = parser.add_mutually_exclusive_group()
        group.add_argument("--introduction-only", action="store_true")
        group.add_argument("--variables-only", action="store_true")
        group.add_argument("--operators-only", action="store_true")
        group.add_argument("--input-output-only", action="store_true")
        group.add_argument("--control-flow-only", action="store_true")
        group.add_argument("--mathematics-only", action="store_true")
        group.add_argument("--patterns-recursion-only", action="store_true")
        group.add_argument("--workshops-only", action="store_true")
        group.add_argument("--complexity-only", action="store_true")

    @transaction.atomic
    def handle(self, **kwargs):
        chapters = build()
        if kwargs.get("variables_only"):
            chapter = Chapter.objects.select_for_update().get(module="fundamentals", slug=variables.CHAPTER)
            chapter.description = variables.DESCRIPTION
            chapter.save(update_fields=["description"])
            for slug in variables.TITLES:
                lesson = Lesson.objects.select_for_update().get(chapter=chapter, slug=slug)
                row = dict(slug=slug, content=lesson.content)
                variables.enrich(row)
                lesson.title = row["title"]
                lesson.save(update_fields=["title", "content"])
            return
        if kwargs.get("introduction_only"):
            for row in chapters[0][3]:
                lesson = Lesson.objects.select_for_update().get(
                    chapter__module="fundamentals", chapter__slug="introduction", slug=row["slug"])
                if lesson.content["examples"][0]["code"] != row["content"]["examples"][0]["code"]:
                    raise ValueError("Unexpected example in " + row["slug"])
                lesson.content.update({k: row["content"][k] for k in ("theory", "reading", "translations")})
                lesson.save(update_fields=["content"])
            return
        for i, (slug,title,description,lessons) in enumerate(chapters,1):
            if kwargs.get("workshops_only") and slug not in workshops.GROUPS:
                continue
            if kwargs.get("complexity_only") and slug not in complexity.GROUPS:
                continue
            if kwargs.get("patterns_recursion_only") and slug not in PAIR_GROUPS:
                continue
            if kwargs.get("mathematics_only") and slug != dsa_math.CHAPTER:
                continue
            if kwargs.get("control_flow_only") and slug not in control_flow.GROUPS:
                continue
            if kwargs.get("input_output_only") and slug != input_output.CHAPTER:
                continue
            if kwargs.get("operators_only") and slug != "operators":
                continue
            chapter,_ = Chapter.objects.update_or_create(module="fundamentals",slug=slug,defaults=dict(
                title=title,description=description,position=i,level="Easy" if i<7 else "Medium"))
            if slug == "operators":
                merge_operators(chapter, lessons)
            if slug == dsa_math.CHAPTER:
                merge_math(chapter, lessons)
            if slug in control_flow.GROUPS:
                merge_grouped_lessons(chapter, lessons, control_flow.GROUPS[slug])
            if slug in PAIR_GROUPS:
                merge_grouped_lessons(chapter, lessons, PAIR_GROUPS[slug])
            if slug in workshops.GROUPS:
                merge_grouped_lessons(chapter, lessons, workshops.GROUPS[slug])
            if slug in complexity.GROUPS:
                merge_grouped_lessons(chapter, lessons, complexity.GROUPS[slug])
            if slug == input_output.CHAPTER:
                merge_input_output(chapter, lessons[0])
            for j,row in enumerate(lessons,1):
                Lesson.objects.update_or_create(chapter=chapter,slug=row["slug"],defaults=dict(row,position=j))
        if any(kwargs.get(f"{key}_only") for key in ("operators", "input_output", "control_flow", "mathematics", "patterns_recursion", "complexity", "workshops")):
            return
        rows = [r for *_, ls in chapters for r in ls]
        print(len(chapters),"chapters",len(rows),"lessons",sum(len(r["questions"]) for r in rows),
              "questions",sum(len(r["problems"]) for r in rows),"problems",
              sum(len(r["content"]["examples"]) for r in rows),"Python examples")



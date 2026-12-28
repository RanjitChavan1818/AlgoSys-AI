"""The numeric source keys are original chapter number × 10 + lesson number."""
from collections import defaultdict
from django.utils.text import slugify
from .readings import reading
from .practice import additions

TOPICS = [
    ("introduction", "Array Fundamentals", "Understand how arrays store, organize and access data.", [
        ("Introduction to Arrays", "memory", [11,12,13]),
        ("Types of Arrays and Memory Management", "update", [21,22,23,162])]),
    ("operations", "Array Operations & Manipulation", "Learn to access, modify and rearrange array elements.", [
        ("Basic Array Operations", "insert", [31,32,33,41,42,43,51,161]),
        ("Array Manipulation", "rotate", [71,72,73,61,63])]),
    ("subarrays", "Subarrays & Kadane's Algorithm", "Understand contiguous sequences and maximum subarray problems.", [
        ("Subarrays, Subsequences and Subsets", "ranges", [81,82,83]),
        ("Kadane's Algorithm", "kadane", [121,122,123])]),
    ("prefix-suffix", "Prefix & Suffix Techniques", "Answer repeated range queries efficiently.", [
        ("Prefix Sum and Suffix Sum", "prefix", [91,92]),
        ("Applications of Prefix Techniques", "difference", [93,133])]),
    ("two-pointers", "Two Pointers", "Solve array problems using two moving indices.", [
        ("Two Pointer Technique", "pair", [101,102,103])]),
    ("sliding-window", "Sliding Window", "Process contiguous ranges efficiently.", [
        ("Fixed Size Sliding Window", "window", [111]),
        ("Variable Size Sliding Window", "variable", [112,113])]),
    ("hashing", "Hashing in Arrays", "Use additional memory to reduce repeated searching.", [
        ("Hashing for Array Problems", "frequency", [131,132,163])]),
    ("matrices", "Matrix & 2D Arrays", "Learn multidimensional data and matrix algorithms.", [
        ("Matrix Fundamentals and Operations", "matrix", [141]),
        ("Matrix Algorithms", "spiral", [142,143,52,53])]),
    ("advanced", "Advanced Array Algorithms", "Master important array algorithms for coding interviews.", [
        ("Essential Array Algorithms", "flag", [151,152]),
        ("Advanced Array Problem Solving", "product", [153,62])]),
]

# Replace sorting-specific recall questions without changing saved score denominators.
REVIEW = {
    61: ("How many swaps rotate [1,2,3,4] left by two using three reversals?",["4","2","6"],"Reverse each half once, then swap two pairs in the full range."),
    62: ("Why compare a[i] > 2*a[j] in a wider type?",["Doubling can overflow","Sorting requires it","To handle equal indices"],"Overflow can reverse the comparison before the count is updated."),
    63: ("Which input breaks adjacent-only duplicate removal?",["1,2,1","1,1,2","2,2,2"],"Equal keys must be grouped first."),
    52: ("Can rows sorted individually guarantee a sorted flattened matrix?",["No","Always","Only when square"],"Rows [1,9] and [2,8] give a decrease at the row boundary."),
    53: ("Which cell starts a staircase search that moves left or down?",["Top right","Top left","Bottom right"],"A large probe removes its column and a small probe removes its row."),
}
FOLLOW_UP = {
    52: ("What ordering permits a staircase search?", ["Sorted rows and columns","Sorted rows only","Sorted diagonal only"],"The two directions each depend on one ordering."),
    53: ("What must stay constant during reshape?", ["Total entries","Row count","Column count"],"Each original slot maps to one destination slot."),
    61: ("Why copy nonzeros from left to right?",["To preserve relative order","To reverse nonzeros","To sort by size"],"The write index never overtakes the next unread value."),
    62: ("How many inversions does [3,1,2] contain?",["2","1","3"],"3 exceeds each later value. The last two are already ordered."),
    63: ("What protects a left rotation of an empty array?",["Check length before modulo","Set k to one","Reverse the first slot"],"Modulo by zero is invalid."),
}
MOVE = {"Best adjacent sum":"window","Exactly two distinct values":"variable",
        "Missing integer":"flag","Minimum largest contiguous workload":"product",
        "Count significant inversions":"product","Circular maximum":"product",
        "Keep nonzero values":"rotate"}


def assemble(old, example, question):
    sources = {c["position"]*10+l["position"]:(c["slug"]+"/"+l["slug"],l) for c,ls in old for l in ls}
    bank = defaultdict(list)
    result = []
    for i,(slug,title,description,groups) in enumerate(TOPICS,1):
        lessons = []
        for j,(name,mode,keys) in enumerate(groups,1):
            aliases,quiz = [],[]
            for key in keys:
                alias,source = sources.pop(key)
                aliases.append(alias)
                questions = source["questions"][:]
                if key in REVIEW:
                    questions[0] = question("Concept",*REVIEW[key])
                    follow = next(i for i,q in enumerate(questions) if i and q["kind"]=="Concept")
                    questions[follow] = question("Concept",*FOLLOW_UP[key])
                quiz.extend(questions)
                for task in source["problems"]:
                    bank[MOVE.get(task["title"],mode)].append(task.copy())
            pages = {lang:reading(mode,lang) for lang in ("Python","Java","C","C++")}
            page = pages["Python"]
            content = dict(aliases=aliases,readings=pages,lab=mode,theory=page["lead"],
                           examples=[example(page["code"])],links={"pair":["two-sum"],"kadane":["max-subarray"],
                           "flag":["sort-colors"]}.get(mode,[]))
            lessons.append(dict(slug=slugify(name),title=name,position=j,minutes=0,content=content,
                                problems=bank[mode],questions=quiz))
        result.append((dict(slug=slug,title=title,description=description,level="Easy" if i<=2 else "Hard" if i==9 else "Medium",position=i),lessons))
    if sources:
        raise ValueError("Unmapped Arrays lesson")
    for mode,task in additions():
        bank[mode].insert(0,task)
    for tasks in bank.values():
        for p in tasks:
            if p["id"]=="arr-trapped-rain-after-a-storm":
                p["statement"]="Read a positive bar width k on line one, then one line of nonnegative heights. Print the trapped volume."
            if not p["tests"] or not any(c["output"]!=p["sample"]["output"] for c in p["tests"]):
                raise ValueError(p["title"])
    return result


def archive(old):
    from api.models import Chapter, Lesson
    current = list(Chapter.objects.select_for_update().filter(module="arrays"))
    if not current:
        return False
    if {c.slug for c in current} == {s for s,*_ in TOPICS}:
        return False
    expected = {(c["slug"],l["slug"]):l for c,ls in old for l in ls}
    for l in Lesson.objects.select_for_update().filter(chapter__in=current).select_related("chapter"):
        row = expected.pop((l.chapter.slug,l.slug))
        if l.questions!=row["questions"] or l.problems!=row["problems"]:
            raise ValueError("Unexpected local edits to "+l.slug)
    if expected or len(current)!=len(old):
        raise ValueError("Incomplete legacy course")
    Chapter.objects.filter(pk__in=[c.pk for c in current]).update(module="arrays-v1")
    return True


def transfer():
    from api.models import Lesson, LessonProgress
    active = list(Lesson.objects.filter(chapter__module="arrays"))
    by_alias = {alias:l for l in active for alias in l.content["aliases"]}
    by_task = {p["id"]:l for l in active for p in l.problems}
    states = {}
    def state(uid,l):
        return states.setdefault((uid,l.pk),LessonProgress(user_id=uid,lesson=l))
    for p in LessonProgress.objects.select_for_update().filter(lesson__chapter__module="arrays-v1").select_related("lesson__chapter"):
        dest = state(p.user_id,by_alias[p.lesson.chapter.slug+"/"+p.lesson.slug])
        dest.bookmarked |= p.bookmarked
        if p.visited and (not dest.visited or p.visited>dest.visited):
            dest.visited = p.visited
        if p.best is not None:
            dest.best = (dest.best or 0)+p.best
        if p.completed:
            dest.parts = getattr(dest,"parts",0)+1
            dest.completed = dest.parts==len(dest.lesson.content["aliases"])
        for key in p.solved:
            target = state(p.user_id,by_task[key])
            if key not in target.solved:
                target.solved.append(key)
    LessonProgress.objects.bulk_create(states.values())

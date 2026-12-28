"""Four lessons share the original assessments, task IDs and routing aliases."""
from collections import defaultdict
from django.utils.text import slugify
from .examples import sample
from .practice import additions

TOPICS = [
    ("Linear Search","Easy","Learn how to find an element by checking each item sequentially.",[
        ("linear","Linear Search Algorithm","scan repeat recursive grid frequency"),
    ]),
    ("Binary Search","Medium","Find elements efficiently by repeatedly dividing a sorted search range in half.",[
        ("binary","Binary Search Algorithm","halves directions"),
        ("lower","Lower Bound, Upper Bound and Variations","bounds duplicates neighbors rotation structure"),
        ("sqrt","Binary Search on Answer","virtual capacity partition"),
    ]),
]


def block(heading,text,table=None,fold=False,practice=None):
    return dict(heading=heading,text=text,table=table,fold=fold,practice=practice)


def page(mode,lang):
    def case(key,title,intro,explanation,lab=None,details=None):
        code,output=sample(key,lang)
        return dict(key=key,title=title,intro=intro,explanation=explanation,code=code,
                    output=output,searchMode=lab or key,details=details)

    if mode=="linear":
        lead="Linear search checks one item at a time, in order. That’s why it’s also called sequential search. It works on sorted and unsorted arrays."
        blocks=[
            block("Where is 4?","[15] → [8] → [23] → [4]   ·   [19] stays untouched. Count positions from zero.",[
                ["Step","Index","Value","Action"],["1","0","15","Skip"],["2","1","8","Skip"],
                ["3","2","23","Skip"],["4","3","4","Return index 3"]]),
            block("Stop at the first match","For i from 0 through n − 1 → if a[i] equals target, return i. After the loop, return −1. A mismatch rules out just one item. Searching for 7 here takes all five checks. An empty array takes zero."),
            block("How many checks?","A scan needs no preparation and O(1) extra space. It suits small inputs or one lookup. Repeated misses on large arrays are expensive.",[
                ["Case","Comparisons","Time"],["First item","1","O(1)"],["Hit equally likely at each index","(n + 1) / 2","Θ(n)"],["Last or absent","n","Θ(n)"]]),
            block("When values repeat","In [4, 8, 4], stopping early gives 0. To collect more information, finish the scan.",[
                ["Goal","On a match","Result"],["Last","Replace the saved index, initially −1","2"],["All","Append the index to a list","[0, 2]"],["Count","Add one to a counter starting at zero","2"]],True,["All matching indices","Last occurrence by scan","Count target occurrences"]),
        ]
        cases=[case("linear","Iterative scan","Search [15, 8, 23, 4, 19] for 4.","The first line is the index. The second counts four comparisons, including the match.")]
        recursive=case("linear-rec","Recursive scan","Try one index per call. Check the end before reading the array.","Each call passes the next index and returns its result. Worst case O(n) time and O(n) stack space. Prefer a loop for long arrays.","linear")
        review=["Can a sorted scan stop early?","Yes. In ascending order, once a value exceeds the target, all later values are too large."]
    elif mode=="binary":
        lead="Binary search finds a target in an ordered array by checking the middle of the remaining range. One comparison can rule out half the candidates."
        blocks=[
            block("Search for 23","[2, 5, 8, 12, 16, 23, 38, 56] → [16, 23, 38, 56] → 23. Low and high are the first and last possible indices. Mid is the index halfway between them.",[
                ["Step","Low","High","Mid","arr[mid]","Action"],["1","0","7","3","12","12 < 23 → low = 4"],["2","4","7","5","23","Return 5"]]),
            block("Keep both endpoints","Start low = 0, high = n − 1. While low ≤ high, compute mid = low + ⌊(high − low)/2⌋. This avoids adding two large indices. If equal, return mid. If the middle value is smaller, set low = mid + 1. Otherwise set high = mid − 1. Return −1 when the interval is empty."),
            block("Why the loop matters","For 17, inspect 12 → 23 → 16. Low becomes 5 and high becomes 4, so there is no match. Using < would miss the last candidate when low equals high. Use < for a half-open interval [low, high) instead. Keeping a rejected mid can stall the loop."),
            block("Why logarithmic?","At most 8 → 4 → 2 → 1 candidates remain. For n ≥ 1, at most ⌊log₂ n⌋ + 1 probes suffice. The best case takes one probe. Average time for equally likely hits and worst time are Θ(log n). Iteration uses O(1) extra space. Recursion uses up to O(log n) stack space."),
            block("Check the order first","Unsorted data breaks the elimination rule. Sorting costs time and changes indices. With duplicates, an exact search can return any matching index. Use bounds for the first or last match.",fold=True),
        ]
        cases=[case("binary","Ascending order","Find 23 using a closed interval.","The second probe finds index 5."),
               case("descending","Descending order","Search [56, 38, 23, 16, 12, 8, 5, 2]. Larger values are now on the left.","16 is too small, then 38 is too large. Index 2 holds 23.")]
        recursive=case("binary-rec","Recursive binary search","Pass only the remaining endpoints. Stop when low exceeds high.","Returning the smaller search’s result carries index 5 back to the caller.","binary")
        review=["Why discard mid after a mismatch?","The comparison has ruled it out. Removing it also guarantees the range shrinks."]
    elif mode=="lower":
        lead="A bound is an insertion index in a sorted array. Lower bound stops before equal values. Upper bound stops after them."
        blocks=[
            block("Find the block of 4s","[1, 2 | 4, 4, 4 | 6, 8]   ·   indices [2, 5) contain every match. Index 5 holds the value 6.",[
                ["Result","Rule","For 4"],["Lower bound L","First index with value ≥ target","2"],["Upper bound U","First index with value > target","5"],["First and last","If L < U, use L and U − 1","2 and 4"],["Count","U − L","3"]]),
            block("Keep an insertion slot","Start with [0, n). While low < high, move high to mid if the test holds. Otherwise move low to mid + 1. Return low. Both bounds take O(log n) time and O(1) extra space. For 3 both return 2, so the count is zero and both occurrences are −1. For 0 both return 0. For 9 both return n. Never read a[n]."),
            block("Insert, floor and ceil","Insert at L to keep ascending order. The floor is the value a[U − 1] if U > 0. The ceil is a[L] if L < n. For 3 the neighboring values are 2 and 4. Outside the range one neighbor is missing.",fold=True,practice=["Search insert position","Floor and ceiling"]),
            block("Rotated order","In [6, 8, 1, 3, 5], one side of the midpoint is sorted. Test its endpoints to decide where to look. To find the minimum with distinct keys, compare mid with the rightmost item. If larger, go right past mid. Otherwise keep mid as a candidate on the left. Its final index counts right rotations. With ties such as [2, 2, 2, 1, 2], equal ends and middle can hide the pivot. Shrinking by one can take O(n) time.",fold=True,practice=["Rotated array search","Rotated minimum","Find Rotation Count","Search in Rotated Sorted Array with Duplicates"]),
            block("Peaks and unpaired values","For distinct neighbors, follow the rising side by comparing mid with mid + 1 while low < high. A peak exists in that direction if edges count. In sorted pairs with one singleton, round mid down to an even index. A matching pair lets you skip both. A mismatch puts the singleton at or before mid.",fold=True,practice=["Peak index","Single element in sorted pairs"]),
        ]
        cases=[case("lower","Lower bound","Find the first value at least 4.","Probe indices 3 → 1 → 2. Keep equality on the left."),
               case("upper","Upper bound","Find the first value greater than 4.","Probe indices 3 → 5 → 4. Skip equality to reach 5."),
               case("range","First, last and count","Run both searches on the same input.","The three lines give the first index, last index and number of matches.","first")]
        recursive=None
        review=["What if the array is empty?","Both insertion positions are 0. There are no matching indices, floor or ceil."]
    else:
        lead="Binary search on answer tests possible answers instead of array positions. Use it when a yes/no test changes direction only once as guesses increase. This property is called monotonicity."
        blocks=[
            block("Choose the boundary","Bound the smallest and largest possible answers. Make sure a feasible candidate exists. While low < high, use the rule that keeps the answer inside [low, high].",[
                ["Goal","Middle","If feasible / otherwise"],["First yes · no → yes","Round down","high = mid / low = mid + 1"],["Last yes · yes → no","Round up","low = mid / high = mid − 1"]]),
            block("Return the last candidate","When low equals high, return low. Rounding up when keeping low = mid avoids getting stuck on two values. For R possible integers and a check costing T, allow O(T log(R + 1)) work plus setup."),
            block("More feasibility problems","Count adjacent flower groups by day, pack weights under a capacity, or split pages or numbers under a maximum sum. These ask for the first feasible limit. For cows, maximize the distance that still lets every cow fit.",fold=True,practice=["Minimum Days to Make Bouquets","Ship within D days","Aggressive Cows","Allocate Books","Split array largest sum"]),
        ]
        cases=[case("sqrt","Integer square root","Find the greatest integer whose square is at most 19.","4² ≤ 19 < 5². The answer is 4. For 0 the loop never runs.",details=[
            ["Scan","Try 0, 1, … until the square exceeds x. This takes O(√x + 1) time."],
            ["Last feasible","For x ≥ 0 use [0, x]. The upper middle is positive in the loop. Test mid ≤ ⌊x / mid⌋ to avoid overflow."],
            ["Guess → remaining range","10 fails → [0, 9] · 5 fails → [0, 4] · 2 fits → [2, 4] · 3 fits → [3, 4] · 4 fits → [4, 4]"],
            ["Cost","O(log(x + 2)) time and O(1) extra space for machine integers."]]),
            case("answer","Koko Eating Bananas","Koko eats from one pile per hour at speed k, leaving any unused time idle. Find the minimum whole speed to finish [3, 6, 7, 11] in 8 hours.","At speed 4 the piles take 1 + 2 + 2 + 3 hours. Speed 3 misses the deadline.",details=[
            ["Scan","Try speeds from 1 through the largest pile M. Checking n piles each time costs O(nM) in the worst case."],
            ["First feasible","Use [1, 11]. Sum ⌈pile / k⌉ for each pile. The total never increases as speed rises. Fewer hours than positive piles makes the problem impossible."],
            ["Speed → hours → range","6 → 6 → [1, 6] · 3 → 10 → [4, 6] · 5 → 8 → [4, 5] · 4 → 8 → [4, 4]"],
            ["Cost","O(n log(M + 1)) time and O(1) extra space. Use a wide total for large inputs."]])]
        recursive=None
        review=["Why test hours ≤ 8 instead of hours = 8?","Faster speeds can finish early. Equality could switch from false to true and back again."]
    pseudocode={
        "linear":"""for i from 0 to n - 1
    if a[i] = target then return i
return -1""",
        "binary":"""low = 0, high = n - 1
while low <= high
    mid = low + floor((high - low) / 2)
    if a[mid] = target then return mid
    if a[mid] < target then low = mid + 1
    else high = mid - 1
return -1""",
    }
    if mode in pseudocode:
        blocks[1]["pseudocode"]=pseudocode[mode]
    return dict(searchPage=True,lead=lead,blocks=blocks,cases=cases,recursive=recursive,review=review,**cases[0])


def assemble(old,example):
    source={l["slug"]:(ch["slug"]+"/"+l["slug"],l) for ch,rows in old for l in rows}
    tasks=defaultdict(list)
    for key,problem in additions(example):
        tasks[{"bounds":"lower","capacity":"sqrt"}[key]].append(problem)
    result=[]
    for pos,(name,level,description,lessons) in enumerate(TOPICS,1):
        group=[]
        result.append((dict(slug=slugify(name),title=name,level=level,description=description,position=pos),group))
        for i,(mode,title,legacy) in enumerate(lessons,1):
            aliases,questions,sections=[],[],{}
            interviews=[]
            for key in legacy.split():
                alias,row=source.pop(key)
                aliases.append(alias)
                sections[alias]={"capacity":"answer","duplicates":"range","directions":"descending"}.get(key,mode)
                questions.extend(row["questions"])
                interviews.extend(row["content"]["search"]["interviews"])
                for task in row["problems"]:
                    target={"Search insert position":"lower","Search a sorted matrix":"binary"}.get(task["title"],mode)
                    if task["title"]=="Integer square root":
                        task=dict(task,difficulty="Medium")
                    tasks[target].append(task)
            readings={lang:page(mode,lang) for lang in ("Python","C","C++","Java")}
            examples=[example(c["code"]) for c in readings["Python"]["cases"]]
            content=dict(theory=readings["Python"]["lead"],aliases=aliases,sections=sections,lab="search-"+mode,
                         readings=readings,examples=examples,links=[],interviews=interviews)
            group.append(dict(slug=slugify(title),title=title,position=i,minutes=0,questions=questions,
                              problems=tasks[mode],content=content))
    if source or set(tasks)!={"linear","binary","lower","sqrt"}:
        raise ValueError("Review unmapped Searching content")
    for bank in tasks.values():
        bank.sort(key=lambda p:("Easy","Medium","Hard").index(p["difficulty"]))
    return result

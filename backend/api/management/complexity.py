"""Complexity readings. Examples count work or demonstrate a storage strategy."""
from .variables import program
from .control_flow import display


GROUPS = {
    "time-complexity": [
        ("Time Complexity and Asymptotic Notations", "growth", ("input-size-and-bounds", "explosive-and-amortized-growth")),
        ("Calculating Time Complexity", "operations", ("adding-and-multiplying-costs", "logarithms-and-recurrences")),
    ],
    "space-complexity": [
        ("Space Complexity and Memory Analysis", "tradeoff", ("input-and-auxiliary-memory", "in-place-algorithms")),
        ("Calculating Space Complexity", "memory", ("copies-and-matrices", "stack-space-and-caching")),
    ],
}
DESCRIPTIONS = {
    "time-complexity": "Count the work a program does, compare growth rates and choose an algorithm for a given input limit.",
    "space-complexity": "Track the storage that stays live at the busiest moment and decide when extra memory saves work.",
}

BUILTINS = {
    "Python": "For a CPython list, indexing is constant time, append is amortized constant and inserting at the front shifts n references. A slice of k elements copies k references. Dictionary lookup is expected O(1) for cheap keys, worst O(n). Python integers grow with their bit length.",
    "C": "Array indexing is constant time. strlen scans to the terminating zero, so calling it on every loop test can turn a linear scan quadratic. Copying k bytes takes Θ(k). C has no standard growable array or hash map. Check integer bounds before multiplying sizes.",
    "C++": "For std::vector<int>, indexing is constant time, push_back is amortized constant and inserting at the front moves n elements. Copying a vector of k integers costs Θ(k). unordered_map lookup averages O(1) with well-distributed hashes but can take O(n).",
    "Java": "Array access and ArrayList.get are constant time. ArrayList.add at the end is amortized constant. Inserting at index zero shifts n references. Arrays.copyOf creates a new array. HashMap lookup is expected O(1) with well-distributed hashes. Fixed-width int arithmetic can wrap.",
}
STORAGE = {
    "Python": "A list holds references. A slice copies its references, while another name for the same list uses one reference. A proper substring usually copies characters. A Python integer needs more digits as its value grows. These examples assume counters fit a word.",
    "C": "Passing an array to a function passes a pointer to its first element. A pointer plus a length can describe a range without copying. A separate string buffer needs space for its characters and the terminating zero. Free dynamically allocated buffers when finished.",
    "C++": "Passing a vector by value can copy all n elements. A const reference avoids this copy. A string substring owns its characters while a string_view borrows them and must not outlive them. A vector can retain its capacity after clear().",
    "Java": "Passing an array copies a reference. Arrays.copyOfRange allocates a new array. Modern Java usually copies a proper substring. ArrayList<Integer> can also store boxed numbers. An unreachable object may occupy heap space until garbage collection.",
}


def case(key, title, intro, code, output, details, edge):
    return dict(key=key, title=title, intro=intro, code=code, output=str(output), details=details, explanation=edge)


def page(kind, lead, blocks, cases, review):
    return dict(explorer="analysis", analysis=kind, lead=lead, blocks=blocks, cases=cases, **cases[0], review=review)


def growth(lang):
    code = program(lang, """a = [8, 3, 6, 2]
checks = 0
for value in a:
    checks += 1
    if value == 6:
        break
print(checks)""" if lang == "Python" else
        ("int[] a" if lang == "Java" else "int a[]") + """ = {8, 3, 6, 2};
int checks = 0;
for (int i = 0; i < 4; i++) {
    checks++;
    if (a[i] == 6) break;
}
""" + display(lang,"checks"))
    return page("growth",
        "Time complexity describes how the work of an algorithm grows with its input. A stopwatch measures one run on one machine. Counting operations lets you compare approaches before writing a full solution.",
        [
            dict(heading="Pick a size and a unit of work", text="For an array of n items, count comparisons with a target. For a graph, count vertices V and edges E separately. For a positive integer x, the input length in bits is roughly log₂ x. State which meaning of size you use."),
            dict(heading="One search, three cases", text="Scan n distinct items from left to right. Count one comparison per item. An average needs a probability model.",
                 table=[["Case","Assumption","Comparisons"],["Best","Target comes first","1"],["Average","Successful search, equally likely positions","(n + 1)/2"],["Worst","Target missing or last","n"]]),
            dict(heading="Bounds describe a chosen cost function",
                 text="First choose a case. Then bound its growth for sufficiently large n with positive constants. Big O is an upper bound, Ω a lower bound and Θ a matching pair. All three can describe the very same worst-case function.",
                 formula=r"f(n)\in\Theta(g(n))\iff c_1g(n)\le f(n)\le c_2g(n)\quad(n\ge n_0)",
                 table=[["Notation","Meaning","Example for f(n) = 3n + 2"],["O","Grows at most this fast","O(n) and also O(n²)"],["Ω","Grows at least this fast","Ω(n) and also Ω(1)"],["Θ","Tight growth rate","Θ(n)"]]),
            dict(heading="Simplify after counting", formula=r"4n^2+20n+1\le25n^2\quad(n\ge1)",
                 text="The same expression is at least 4n². These bounds justify dropping the constant factor and lower-order terms to get Θ(n²). Keep independent sizes such as n and m. Constants can still decide which implementation wins on small inputs."),
            dict(heading="Choose a strategy from the constraints",
                 text="For 100,000 items a full pair scan visits 10 billion cells. A model of n log₂ n gives about 1.66 million units. Sorting may be worth it if it replaces repeated scans. Check the number of test cases, memory budget and actual operation costs before predicting a time limit.",
                 table=[["Growth","Typical work"],["O(1)","Read one array slot"],["O(log n)","Halve a search interval"],["O(√n)","Test divisors up to √n"],["O(n)","Scan an array"],["O(n log n)","Merge sort"],["O(n²)","Compare every pair"],["O(n³)","Check all triples"],["O(2ⁿ)","Visit every subset with constant work per leaf"],["O(n!)","Visit every permutation with constant work per leaf"]]),
        ],
        [case("linear","Count comparisons in a search","Search [8, 3, 6, 2] for 6. The example uses four elements. For a general array the loop bound is n.",
              code,3,[["Count","Compare 8, then 3, then 6. Stop on the third comparison."],["Generalize","A match at position k takes k comparisons. A miss takes n."],["Bound","Best Θ(1), uniform successful average Θ(n), worst Θ(n)."]],
              "An empty input takes zero element comparisons and constant setup work.")],
        ["Can the best case have a Big O bound?", "Yes. The best-case comparison count for a successful linear search is 1. It is O(1), Ω(1) and Θ(1)."])


# Each counter counts the indicated body action. n and m are adjustable parameters in the lesson.
LOOPS = [
    ("constant","O(1) · Update a counter","Increment a counter once, independent of the number of records.", [], "One increment, no loop.", "1", 1, "A constant number of operations stays constant even when n is zero."),
    ("single","O(n) · Scan records","Charge one visit per record.", ["n"], "i visits 0, 1, 2 and 3.", "n",4,"With n = 0 the body never runs."),
    ("separate","O(n + m) · Scan two collections","Process the two collections separately.", ["n","+m"], "Finish four visits before starting the next three.", "n + m",7,"Neither size can be discarded without a relationship between them."),
    ("product","O(n × m) · Compare two collections","Compare each item in the first collection with every item in the second.", ["n","m"], "Each of four outer passes has three inner visits.", "n × m",12,"If m is fixed, this is linear in n. For m = 0 the outer loop still runs."),
    ("square","O(n²) · Full grid","Visit all cells of an n by n grid.", ["n","n"], "Every row has n visits, including its diagonal.", "n × n",16,"Testing only distinct pairs changes the count but still gives quadratic growth."),
    ("triangle","O(n²) · Distinct pairs","Compare only indices j below i.", ["n","i"], "Inner lengths are 0, 1, 2 and 3. Add them instead of treating the inner loop as fixed.", "n(n − 1)/2",6,"For n = 1 there is no pair."),
    ("cube","O(n³) · All triples","Count all ordered triples with repetition.", ["n","n","n"], "Four choices for each of three independent indices give 4 × 4 × 4.", "n³",64,"A fixed third dimension would leave only quadratic growth."),
    ("halve","O(log n) · Repeated halving","Count reductions to one using integer division.", ["half"], "4 → 2 → 1 gives two updates.", "floor(log₂ n) for n ≥ 1",2,"At n = 1 there are no updates. Rounding down still makes progress."),
    ("double","O(log n) · Double a stride","Start at 1 and double while the stride is below n.", ["double"], "1 → 2 → 4. Stop when the stride reaches or exceeds n.", "ceil(log₂ n) for n ≥ 1",2,"Starting at zero would never make progress. Guard against overflow for large fixed-width inputs."),
    ("root","O(√n) · Divisor candidates","Count possible smaller factors, including the square root.", ["root"], "Try 1 and 2 for n = 4. Stop before 3.", "floor(√n)",2,"Start at 1 to avoid division by zero. Comparing with the quotient avoids squaring a large integer."),
    ("levels","O(n log n) · Visit every item per level","Scan n items each time the working size halves.", ["half","n"], "The two levels each visit all four original items.", "n × floor(log₂ n) for n ≥ 1",8,"If the inner loop also shrinks with the working size, n + n/2 + … is linear."),
    ("subsets","O(2ⁿ) · Enumerate subset masks","Count one visit for each subset, including the empty one.", ["mask"], "Each of four elements can be in or out. Four independent binary choices give 16 masks.", "2ⁿ",16,"Zero items have one subset. Printing every member would add work. Use small n so shifts and counters fit."),
]


def counted(lang, bounds):
    py = lang == "Python"
    lines = ["n, m = 4, 3", "visits = 0"] if py else ["int n = 4, m = 3;", "int visits = 0;"]
    def loops(bounds, depth):
        prefix = "    " * depth
        if not bounds:
            lines.append(prefix + ("visits += 1" if py else "visits++;"))
            return
        end = bounds[0]
        var = "ijk"[depth]
        end = "(1 << n)" if end == "mask" else end
        special = {"half": ("n","i > 1","i //= 2","i /= 2"),"double": ("1","i < n","i *= 2","i *= 2"),
                   "root":("1","i <= n // i","i += 1","i++")}
        if end in special:
            start, test, update, other = special[end]
            if py:
                lines.extend(["i = "+start,"while "+test+":"])
            else:
                lines.append("for (int i = "+start+"; "+test.replace("//","/")+"; "+other+") {")
        else:
            lines.append(prefix + (f"for {var} in range({end}):" if py else f"for (int {var} = 0; {var} < {end}; {var}++) {{"))
        loops(bounds[1:], depth+1)
        if not py:
            lines.append(prefix+"}")
        elif end in special:
            lines.append("    "+update)
    if "+m" in bounds:
        loops(["n"],0)
        loops(["m"],0)
    else:
        loops(bounds,0)
    lines.append(display(lang,"visits"))
    return program(lang,"\n".join(lines))


def operations(lang):
    cases = [case(key,title,intro,counted(lang,bounds),result,
                  [["Trace for n = 4, m = 3",trace],["Body visits",formula],["Tight time for growing positive sizes",title.split(" · ")[0].replace("O(","Θ(")]],edge)
             for key,title,intro,bounds,trace,formula,result,edge in LOOPS]
    return page("operations","Choose one repeated operation. Count how many times it executes, including all calls that perform it. Then simplify the count. The examples assume constant-time machine-word operations.",
        [
            dict(heading="Add stages, sum the inner work",text="Two consecutive scans of n items cost n + n = 2n visits. For nesting, add the actual inner length for each outer pass. A loop that always checks three neighbours costs 3n visits. A loop over all earlier indices costs much more.",
                 formula=r"\sum_{i=0}^{n-1} i=0+1+\cdots+(n-1)=\frac{n(n-1)}{2}"),
            dict(heading="Follow branches and calls",text="For an if-else, include the test and the branch that runs. If one branch scans n records and the other reads a single item, the worst case is linear. A helper that scans n items costs Θ(n) per call. Calling it once per item gives Θ(n²)."),
            dict(heading="Turn recursion into a count",text="Write T(n) for the cost of one call, including its children. Stop at a constant-size base case. The bounds below assume the stated work is tight.",
                 table=[["Recurrence","Reasoning","Result"],["T(n) = T(n−1) + Θ(1)","One smaller call and constant work, n times","Θ(n)"],["T(n) = T(⌊n/2⌋) + Θ(1)","One half survives each level","Θ(log n)"],["T(n) = 2T(n/2) + Θ(n)","Two halves share n work per level across log₂ n levels","Θ(n log n)"]]),
            dict(heading="When a costly append is still amortized constant",text="Start with capacity 1. On each full array, double capacity and copy the existing items. Eight appends write eight new values and copy 1 + 2 + 4 = 7 old ones. For n appends, fewer than 2n old values move. One append can cost Θ(n), but the full sequence costs Θ(n). This guarantee needs no probability assumption."),
            dict(heading=f"Count the work hidden in {lang}",text=BUILTINS[lang]),
        ],cases,["Do two nested loops always take quadratic time?", "No. If the inner loop doubles its index up to n for each of n outer iterations, the count is Θ(n log n). If the inner bound is fixed, it is Θ(n)."])

def two_sum(lang, hashed):
    if lang == "Python":
        code = """a = [4, 7, 1, 8]
target = 9
""" + ("""seen = {}
for i, x in enumerate(a):
    if target - x in seen:
        print(seen[target - x], i)
        break
    seen[x] = i""" if hashed else """found = False
for i in range(len(a)):
    for j in range(i + 1, len(a)):
        if a[i] + a[j] == target:
            print(i, j)
            found = True
            break
    if found:
        break""")
        return code
    java = lang == "Java"
    cpp = lang == "C++"
    data = ("int[] a" if java else "int a[]") + " = {4, 7, 1, 8};\nint target = 9;\n"
    stop = "return;" if java else "return 0;"
    def emit(a,b):
        return {"Java":f'System.out.println({a} + " " + {b});', "C":f'printf("%d %d\\n", {a}, {b});',
                "C++":f'std::cout << {a} << " " << {b} << "\\n";'}[lang]
    if not hashed:
        return program(lang, data + """for (int i = 0; i < 4; i++) {
    for (int j = i + 1; j < 4; j++) {
        if (a[i] + a[j] == target) {
            """+emit("i","j")+"\n            "+stop+"\n        }\n    }\n}")
    if java or cpp:
        start = ("java.util.HashMap<Integer, Integer> seen = new java.util.HashMap<>();" if java else "std::unordered_map<int, int> seen;")
        test = "seen.containsKey(need)" if java else "seen.count(need)"
        value = "seen.get(need)" if java else "seen[need]"
        update = "seen.put(a[i], i);" if java else "seen[a[i]] = i;"
        return program(lang, data+start+"\nfor (int i = 0; i < 4; i++) {\n    int need = target - a[i];\n    if ("+test+") {\n        "+emit(value,"i")+"\n        "+stop+"\n    }\n    "+update+"\n}", "" if java else "unordered_map")
    return program(lang,data+"""int keys[9], slot[9] = {0};
for (int i = 0; i < 4; i++) {
    int need = target - a[i];
    int p = (unsigned)need % 9;
    while (slot[p] && keys[p] != need)
        p = (p + 1) % 9;
    if (slot[p]) {
        printf("%d %d\\n", slot[p] - 1, i);
        return 0;
    }
    p = (unsigned)a[i] % 9;
    while (slot[p] && keys[p] != a[i])
        p = (p + 1) % 9;
    keys[p] = a[i];
    slot[p] = i + 1;
}""")


def tradeoff(lang):
    common = "Find two distinct indices adding to 9 in [4, 7, 1, 8]. Print the first pair found. The example prints nothing if there is no pair."
    return page("tradeoff",
        "Space complexity describes how much storage a program needs as its input grows. Count what must coexist at the busiest instant. Here auxiliary space excludes both the original input and required output. Total space includes both.",
        [
            dict(heading="Separate the three budgets",
                 flow=[["Input","n values"],["Workspace","counters or a map"],["Output","2 indices"]],
                 text="For a scan returning two indices, the input takes n slots and the output takes two. A few counters add constant auxiliary space. Total storage is Θ(n) even though the extra work uses Θ(1). Count shared storage once."),
            dict(heading="What grows with the input?",
                 table=[["Storage","Example","Logical size"],["Fixed","Index, flag, current best","Θ(1) words"],["Variable","Copy of n elements","Θ(n) slots"],["Keyed","Set of k distinct keys","Typically Θ(k) entries"],["Call stack","d active calls with fixed locals","Θ(d) frames"]]),
            dict(heading="Stack and heap",text="A call frame keeps local state and the point where execution resumes. Returning releases that frame. Dynamic containers often keep their elements on a heap. A local reference may be only one word while the array it reaches has n slots. Exact placement and overhead depend on the language and runtime."),
            dict(heading="In place or a separate result?",text="To reverse a mutable array, swap the two ends and move inward. This needs Θ(1) auxiliary space and reuses the input for output. Returning a new reversed array needs Θ(n) output space. If it is built directly with two indices, auxiliary space still stays Θ(1). If the copy is temporary, count it as workspace."),
            dict(heading="Two Sum · trade memory for fewer comparisons",text="Try each pair, or remember earlier values and their indices. For each new x, look up target − x before storing x. That order prevents reusing one element twice. Both approaches assume fixed-size keys and arithmetic that fits."),
        ],[
            case("pairs","Two Sum · inspect pairs",common,two_sum(lang,False),"2 3",
                 [["Work","Try (0,1), (0,2), (0,3), (1,2), (1,3), then (2,3). At most n(n − 1)/2 comparisons."],
                  ["Time","Θ(n²) worst case. A match at the first pair needs constant search work."],
                  ["Peak space","Two indices plus fixed locals. Θ(1) auxiliary, Θ(1) output and Θ(n) total including the array."]],
                 "Use j = i + 1 to exclude self-pairs and reversed duplicates."),
            case("map","Two Sum · remember earlier values",common,two_sum(lang,True),"2 3",
                 [["Work","Store 4, 7 and 1. At 8 the missing value is 1, stored at index 2."],
                  ["Time","Expected Θ(n) for a full scan with well-distributed hashes and amortized constant inserts. Linear probes per operation can produce quadratic time under heavy collisions. Some libraries mitigate collisions."],
                  ["Peak space","Up to n entries, Θ(n) worst-case auxiliary space. Θ(1) output, Θ(n) total."]],
                 ("C has no standard hash map. This small linear-probing table uses 2n + 1 slots for n = 4. Zero marks an empty slot. Change the capacity with n. The simple hash has no unconditional constant-time guarantee." if lang=="C" else BUILTINS[lang])),
        ],["When would you choose the pair scan?", "If extra memory is tightly limited and the input is small, the pair scan avoids a growing table. On large inputs with enough memory, a hash table often saves substantial work."])


def memory_code(lang, key):
    py, java, cpp = lang=="Python", lang=="Java", lang=="C++"
    if key=="stack":
        if py:
            return "def levels(n):\n    if n <= 1:\n        return 1\n    return 1 + levels(n // 2)\n\nprint(levels(8))"
        fn = ("static " if java else "")+"int levels(int n) {\n    if (n <= 1) return 1;\n    return 1 + levels(n / 2);\n}\n\n"
        return program(lang, display(lang,"levels(8)"),outer=fn)
    if py:
        return {"fixed":"n = 8\ncount = 1\nwhile n > 1:\n    n //= 2\n    count += 1\nprint(count)",
                "array":"n = 4\nsquares = [i * i for i in range(n)]\nprint(sum(squares))",
                "both":"n, m = 4, 3\nleft = [0] * n\nright = [0] * m\nprint(len(left) + len(right))",
                "matrix":"n = 4\ngrid = [[0] * n for _ in range(n)]\nprint(sum(len(row) for row in grid))",
                "temp":"n = 4\ntotal = 0\nfor i in range(n):\n    row = [i] * n\n    total += row[0]\n    row = None\nprint(total)"}[key]
    if key=="fixed":
        return program(lang,"int n = 8, count = 1;\nwhile (n > 1) {\n    n /= 2;\n    count++;\n}\n"+display(lang,"count"))
    def array(name,size,p=""):
        if java:
            return f"int[] {name} = new int[{size}];"
        if cpp:
            return f"std::vector<int> {name}({size});"
        return f"int *{name} = calloc({size}, sizeof(int));\n{p}if (!{name}) return 1;"
    def release(name):
        return f"\nfree({name});" if lang=="C" else ""
    header = "" if java else "vector" if cpp else "stdlib.h"
    if key=="array":
        body = array("squares","n") + "\nint total = 0;\nfor (int i = 0; i < n; i++) squares[i] = i*i;\nfor (int i = 0; i < n; i++) total += squares[i];\n"+display(lang,"total")+release("squares")
    elif key=="both":
        body = "int m = 3;\n"+array("left","n")+"\n"+array("right","m")+"\nleft[0] = n;\nright[0] = m;\n"+display(lang,"left[0] + right[0]")+release("left")+release("right")
    elif key=="matrix":
        body=array("grid","n * n")+"\nint cells = 0;\nfor (int r = 0; r < n; r++) {\n    for (int c = 0; c < n; c++) {\n        grid[r*n+c] = 1;\n        cells += grid[r*n+c];\n    }\n}\n"+display(lang,"cells")+release("grid")
    else:
        body="int total = 0;\nfor (int i = 0; i < n; i++) {\n    "+array("row","n","    ")+"\n    row[0] = i;\n    total += row[0];"+release("row").replace("\n","\n    ")+"\n}\n"+display(lang,"total")
    return program(lang,"int n = 4;\n"+body,headers=header)


def memory(lang):
    rows=[
        ("fixed","Θ(1) · Iterative halving","Count the levels from 8 down to 1.","8 → 4 → 2 → 1. Overwrite the same two counters.","Two fixed-size words regardless of the number of halvings.","Θ(1)",4,"Start with a positive input. Counting iterations as memory would overstate the peak."),
        ("stack","Θ(log n) · Recursive halving","Compute the same count using calls.","At 1 the calls for 8, 4 and 2 are waiting. Return through 1, 2, 3 and 4.","One frame per level gives floor(log₂ n) + 1 active frames.","Θ(1 + log n)",4,"Assume ordinary calls without compiler elimination. The addition waits until the child returns."),
        ("array","Θ(n) · Saved squares","Store the first n squares starting at zero, then add them.","The list holds 0, 1, 4 and 9. Their sum is 14.","n stored values and a fixed set of counters.","Θ(n)",14,"If only the sum is needed, add each square immediately and avoid the array."),
        ("both","Θ(n + m) · Independent buffers","Keep two buffers live and report their combined size.","Four slots and three slots coexist. At the peak all seven are live.","Add n and m because both buffers are needed at once.","Θ(n + m)",7,"The example uses positive sizes. Neither length is assumed to bound the other."),
        ("matrix","Θ(n²) · Grid storage","Allocate a square work grid and count its cells.","Four rows of four cells give 16 cells.","n rows times n columns. A rectangular r by c grid takes Θ(rc) slots.","Θ(n²)",16,"A flat grid uses index r × n + c. Check that the size product fits before allocating."),
        ("temp","Θ(n) · Temporary rows","Make a fresh row in each pass and use its first value.","Four allocations of four slots, one at a time. The first values sum to 6.","The previous row is no longer needed when the next starts. Peak live row storage is n, despite n² total allocated slots.","Θ(n)",6,"Retaining all rows would cost Θ(n²). Actual reserved memory may stay higher than live storage."),
    ]
    cases = [case(key,title,desc,memory_code(lang,key),out,
                  [["Trace",trace],["Peak auxiliary",peak],["Total",total+" including scalar inputs and one scalar output. Output is excluded from auxiliary space."]],edge)
             for key,title,desc,trace,peak,total,out,edge in rows]
    return page("memory",
        "Draw a timeline of allocations. At each step count the values, buffers and calls that are still needed. Space complexity follows the largest simultaneous total. We count machine words and live objects, excluding allocator overhead.",
        [dict(heading="Check what survives each step",text="A scan with one running sum uses a fixed number of words. Saving every prefix sum needs n + 1 slots. A set of distinct values needs space for the number of unique keys. If all values repeat, that can be just one entry."),
         dict(heading="Follow the deepest active path",text="Two recursive calls made one after another can reuse stack space. A balanced tree with n nodes can require Θ(n) visits but only Θ(log n) active frames. A chain of n nodes needs Θ(n) frames. Count local buffers as well as frames."),
         dict(heading="Watch for hidden copies",text=STORAGE[lang]+" A recursive binary search using only index bounds can use Θ(log n) stack. Keeping copies of successively halved ranges live adds n/2 + n/4 + … = Θ(n) temporary elements."),
         dict(heading="Account for strings",text="A required new string of length n counts as Θ(n) output. A temporary character array of the same length also adds Θ(n) auxiliary space. Repeatedly rebuilding a growing string may copy Θ(n²) characters in total while only Θ(n) characters are live at one time.")],
        cases,["Do two successive buffers cost n + m slots at peak?", "Only if their lifetimes overlap. If the first is released before the second is allocated, peak buffer storage is max(n, m). Count other live objects separately."])


# Replace duplicate counting drills in place so saved best scores retain their denominator.
CHECKS = {
    "growth": [
        (5, "How many additions as n grows?\nfor i in range(n):\n    total += i", ["Θ(n)", "Θ(1)", "Θ(n²)"], "There is one addition for each of the n values of i."),
        (6, "What is the tight worst-case time?\nfor x in a:\n    if x == target: break", ["Θ(n)", "Θ(1)", "Θ(log n)"], "A missing target requires every one of n comparisons."),
        (16, "Which upper bound also holds for a Θ(n) scan?", ["O(n²)", "O(1)", "O(log n)"], "For n ≥ 1, n² grows at least as fast as n. An upper bound can be loose."),
        (17, "What affects measured time without changing the growth class of the same algorithm?", ["Processor speed", "Replacing a scan with a constant-time lookup", "Adding a full nested scan"], "The clock rate can change elapsed seconds while leaving the work function unchanged."),
    ],
    "operations": [
        (3, "Count visits for independent sizes.\nfor i in range(n):\n    for j in range(m):\n        visit()", ["n × m", "n + m", "n² for all m"], "Each of n outer passes runs all m visits."),
        (5, "How many visits?\nfor i in range(n):\n    for j in range(i):\n        visit()", ["n(n−1)/2", "n²", "n(n+1)/2"], "Add 0 through n−1. The first pass contributes nothing."),
        (13, "For positive n, find the tight iteration count.\ni = 1\nwhile i < n:\n    i *= 2", ["Θ(log n)", "Θ(n)", "Θ(√n)"], "After k passes i is 2 to the power k. Stop when it reaches n."),
        (16, "Find the time for nonnegative n.\ndef f(n):\n    if n == 0: return 0\n    return 1 + f(n-1)", ["Θ(n)", "Θ(log n)", "Θ(2ⁿ)"], "The chain shrinks by one and each frame does constant work, assuming word-sized values."),
    ],
    "tradeoff": [
        (7, "Which storage buys faster expected Two Sum lookup?\nseen = {}\nfor i, x in enumerate(a):\n    if target-x in seen: break\n    seen[x] = i", ["Up to n table entries", "A fixed pair of indices only", "An n by n grid"], "Without a match, n distinct keys can all remain live. Well-distributed hashes give expected constant lookup per item."),
        (8, "For a list a of length n, what is auxiliary space excluding the returned output?\ndef copy(a):\n    return a[:]", ["Θ(1)", "Θ(n)", "Θ(n²)"], "The slice itself is the required shallow output. Include its n references when reporting total space."),
    ],
    "memory": [
        (2, "What is peak live auxiliary space?\nfor i in range(n):\n    row = [0] * n\n    consume(row)\n    del row", ["Θ(n)", "Θ(n²)", "Θ(1)"], "Assume consume uses constant space and retains nothing. Only one row of n slots is live at a time."),
        (7, "How deep is this stack for positive n?\ndef depth(n):\n    if n <= 1: return 1\n    return 1 + depth(n // 2)", ["Θ(log n)", "Θ(n)", "Θ(1)"], "Each pending call halves the argument. There are floor(log₂ n) + 1 active frames at the base."),
        (9, "How much auxiliary storage remains after this loop?\nrows = []\nfor i in range(n):\n    rows.append([0] * n)", ["Θ(n²)", "Θ(n)", "Θ(log n)"], "The list retains all n separate rows, each with n references."),
    ],
}


def combine(slug, rows, question, example):
    sources = {r["slug"]: r for r in rows}
    merged = []
    for title, kind, (keep, retire) in GROUPS[slug]:
        row, extra = sources.pop(keep), sources.pop(retire)
        row["title"] = title
        for field in ("questions","problems"):
            row[field].extend(extra[field])
        for index, prompt, choices, reason in CHECKS[kind]:
            row["questions"][index] = question("Code analysis", prompt, choices, reason)
        maker = {"growth":growth,"operations":operations,"tradeoff":tradeoff,"memory":memory}[kind]
        pages = {lang:maker(lang) for lang in ("Python","C","C++","Java")}
        row["content"].update(readings=pages, aliases=[retire], theory=pages["Python"]["lead"],
                              examples=[example(pages["Python"]["code"])])
        merged.append(row)
    if sources:
        raise ValueError("Unmapped complexity lessons")
    rows[:] = merged

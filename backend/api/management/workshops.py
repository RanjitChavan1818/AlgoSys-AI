"""Practical problem solving, debugging and testing."""
from .variables import program
from .control_flow import display
from .complexity import case

GROUPS = {
    "problem-solving": [
        ("Problem-Solving Approach", "plan", ("contracts-and-decomposition", "choosing-and-proving-a-strategy")),
        ("Essential Problem-Solving Techniques", "tools", ("hashing-and-complementary-values", "pointers-and-windows")),
    ],
    "debugging": [
        ("Debugging and Common Programming Errors", "bugs", ("classifying-errors", "inspecting-execution")),
        ("Testing and Edge Cases", "tests", ("assertions-and-test-design", "judge-feedback-and-performance")),
    ],
}
DESCRIPTIONS = {
    "problem-solving": "Turn constraints into a plan, compare solutions and prove your choice with examples.",
    "debugging": "Locate the first wrong step, fix its cause and build tests that catch it next time.",
}


def reading(lead, blocks, cases, review):
    return dict(workshop=True, lead=lead, blocks=blocks, cases=cases, **cases[0], review=review)


def arrays(lang, values):
    if lang == "Python":
        return f"a = [{values}]\nn = len(a)\n"
    n = len(values.split(","))
    return ("int[] a = " if lang == "Java" else "int a[] = ") + "{" + values + "};\n" + f"int n = {n};\n"


def scan(lang, key):
    py = lang == "Python"
    body = {
        "pair": ("1, 3, 4, 8", """target = 11
left, right = 0, n - 1
while left < right:
    total = a[left] + a[right]
    if total == target:
        break
    if total < target:
        left += 1
    else:
        right -= 1
print(1 if left < right else 0)""", """int target = 11, left = 0, right = n - 1;
while (left < right) {
    int total = a[left] + a[right];
    if (total == target) break;
    if (total < target) left++;
    else right--;
}
""", "left < right ? 1 : 0"),
        "window": ("4, -2, 5, 3", """k = 2
total = 0
for i in range(k):
    total += a[i]
best = total
for i in range(k, n):
    total += a[i] - a[i-k]
    best = max(best, total)
print(best)""", """int k = 2, total = 0;
for (int i = 0; i < k; i++) total += a[i];
int best = total;
for (int i = k; i < n; i++) {
    total += a[i] - a[i-k];
    if (total > best) best = total;
}
""", "best"),
        "prefix": ("4, -2, 5, 3", """p = [0] * (n + 1)
for i in range(n):
    p[i+1] = p[i] + a[i]
print(p[3] - p[1])""", ("int[] p = new int[n+1];" if lang == "Java" else "int p[5] = {0};") + """
for (int i = 0; i < n; i++) p[i+1] = p[i] + a[i];
""", "p[3] - p[1]"),
        "counts": ("2, 1, 2, 0", """freq = [0] * 3
for x in a:
    freq[x] += 1
print(freq[2])""", ("int[] freq = new int[3];" if lang == "Java" else "int freq[3] = {0};") + """
for (int i = 0; i < n; i++) freq[a[i]]++;
""", "freq[2]"),
    }[key]
    return program(lang, arrays(lang, body[0]) + (body[1] if py else body[2] + display(lang, body[3])))


def plan(lang):
    return reading("Before writing code, restate the question in one sentence. Identify what goes in, what must come out and which answers count. Can two positions hold equal values? Must you return indices or just say whether a match exists?", [
        dict(heading="From question to working program", flow=[["Clarify","Inputs and limits"],["Split","Small tasks"],["Plan","Pseudocode"],["Check","Dry run and cost"],["Build","Code and test"]]),
        dict(heading="Estimate a work budget", text="These are rough starting points for one input, never guaranteed execution limits. Add work across test cases. Check time, memory, language and the cost of each operation. Here n counts elements and values fit machine words.",
             table=[["Approximate n","Consider","Work at this size"],["20","Subset search","2²⁰ ≈ 1 million subsets before processing each"],["1,000","Pair scan","About 500,000 distinct pairs"],["100,000","Sort or scan","n log₂ n ≈ 1.7 million vs 5 billion pairs"],["1,000,000","Linear pass","A million visits. Check auxiliary arrays fit."]]),
        dict(heading="Keep a simple reference",text="Solve the smallest case by hand. Write the obvious exhaustive solution first. Find repeated work or an ordering rule, then explain why the faster version cannot skip an answer. Compare both on small inputs before trying the largest one."),
    ], [
        case("pair","Two Sum on sorted numbers","Given up to 100,000 sorted integers, print 1 if two distinct positions sum to the target, otherwise 0. Values and target lie between −1,000 and 1,000.",scan(lang,"pair"),1,[
            ["Baseline","For each i try every j > i. Worst case Θ(n²) time, O(1) extra space."],
            ["Split the task","Start at both ends → compare the sum → discard one end → repeat until a match or the indices meet."],
            ["Why it works","Too small? Even the largest partner failed for the left value. Too large? Even the smallest partner failed for the right value."],
            ["Dry run","Target 11. 1 + 8 = 9 → move left → 3 + 8 = 11 → print 1."],
            ["Cost","Each miss removes one candidate. Worst case Θ(n) time and O(1) extra space. Unsorted input needs sorting or a different strategy."]],
            "Test target 6 with [] → 0, [3] → 0 and [3,3] → 1. The strict left < right prevents using one position twice."),
        case("window","Best consecutive k-day total","Given n daily changes from −100 to 100, return the largest total over exactly k consecutive days. Assume 1 ≤ k ≤ n ≤ 100,000 and at least 32-bit int.",scan(lang,"window"),8,[
            ["Baseline","For each start, add k entries. Θ((n−k+1)k) time and O(1) extra space. This can be quadratic when k is near n/2."],
            ["Pseudocode","Sum the first k → save as best → for each new day subtract the departing value and add the incoming one → update best."],
            ["Why it works","The middle k−1 days stay in the window. Reuse their contribution."],
            ["Dry run","k = 2. [4,−2] → 2. Remove 4 and add 5 → 3. Remove −2 and add 3 → 8."],
            ["Cost","k initial visits plus n−k updates take Θ(n) time and O(1) extra space."]],
            "Test [−5,−2] with k = 1 → −2, k = 2 → −7. Starting best at zero would silently allow an empty window.")
    ],["What would you ask before using two pointers for Two Sum?","Is the input sorted? If you need original indices, sorting must preserve them. A map of earlier values can avoid sorting."])


def tools(lang):
    return reading("Look for a clue in the question, then check the assumptions. Costs below describe the example, assuming constant-time word operations and excluding the input.", [
        dict(heading="Choose a technique by the work it saves",table=[
            ["Technique and clue","Small example","Time · extra space · limit"],
            ["Brute force · try every candidate for small n","Two Sum [2,5,7] → try 2+5, 2+7, 5+7","O(n²) · O(1). Too many pairs for large n."],
            ["Hashing · remember earlier values for fast lookup","Duplicate? 4 → {4} → {4,9} → 4 already seen","Expected O(n) · O(n). Poor hashes can lead to O(n²)."],
            ["Frequency counting · count repeats in a small domain","2,1,2,0 → counts [1,1,2]","O(n+d) · O(d) for d possible keys. Sparse keys favor a map."],
            ["Two pointers · compare opposite ends","Palindrome: level → eve → v. Stop on mismatch.","O(n) · O(1) with indices and constant-time character access. Decide case and spacing first."],
            ["Sliding window · update a consecutive range","[4,−2] 5 → 4 [−2,5]. Total 2 → 3.","O(n) · O(1) for fixed k with random access. A variable window needs a valid shrinking rule."],
            ["Prefix sum · cache totals for repeated range queries","[2,5,1] → [0,2,7,8]. Last two sum to 8−2.","O(n) build · O(n) space · O(1) per query vs scanning. Updates can change every later total."],
            ["Sorting · bring equal values together","3,1,3 → 1,3,3 → adjacent match","Merge sort then scan: O(n log n) · O(n). Keep original indices if order matters."],
            ["Divide and conquer · solve independent halves and combine","Merge sort: [4,1 | 3,2] → [1,4] + [2,3] → [1,2,3,4]","O(n log n) · O(n) for balanced splits and linear merges."],
            ["Greedy · take a locally safe choice","Most non-overlapping meetings: [1,3), [2,5), [3,4) → first and third. Earliest finish leaves maximal room.","O(n) · O(1) after sorting by finish. Unequal rewards can invalidate this rule."],
            ["Recursion · solve a smaller instance with a base case","Sum first n values: S(2) → a[1]+S(1) → a[1]+a[0]+0","O(n) · O(n) stack with ordinary calls. Deep inputs risk stack exhaustion."],
            ["Backtracking · try a choice, undo it and try another","Subsets of {a,b}: ∅ → {a}, {b}, {a,b}. Include or skip each item.","O(2ⁿ) visits · O(n) path. Copying each subset raises total work to O(n·2ⁿ)."],
            ["Dynamic programming · save repeated subproblem answers","Steps of 1 or 2: ways[i] = ways[i−1]+ways[i−2] → 1,1,2,3,5","O(n) · O(n) table vs exponential repeated calls. Start at ways[0]=ways[1]=1. Large counts need wider arithmetic."],
        ]),
    ],[
        case("counts","Count a bounded set of values","Count occurrences of 2 when all keys are 0, 1 or 2.",scan(lang,"counts"),2,[["Trace","[0,0,0] → [0,0,1] → [0,1,1] → [0,1,2] → [1,1,2]"]],"Each key selects a counter directly. Check the domain before indexing."),
        case("prefix","Answer a range sum","Sum indices 1 up to but excluding 3. Store the total before each index.",scan(lang,"prefix"),3,[["Prefixes","0 → 4 → 2 → 7 → 10"],["Query","p[3] − p[1] = 7 − 4 = 3. The earlier elements cancel."]],"Reserve n + 1 slots, including the empty prefix. The example has four inputs."),
        case("window","Reuse a fixed window","Find the greatest sum of two consecutive values.",scan(lang,"window"),8,[["Totals","2 → 3 → 8"]],"Subtract the element k places behind the new right edge."),
        case("pair","Discard impossible pairs","Check for a sum of 11 in a sorted array.",scan(lang,"pair"),1,[["Ends","1 + 8 < 11 → 3 + 8 = 11"]],"Move the smaller end inward when the sum is too small.")
    ],["Why can greedy coin selection fail?","For 6 with coins 1, 3, 4, taking 4 first needs three coins. Two 3s suffice. Dynamic programming can compare all possible last coins."])

def bugs(lang):
    py, java = lang == "Python", lang == "Java"
    say = lambda x: display(lang,x)
    cases = []

    def bug(key,title,intro,bad,actual,good,out,cause,tip):
        item = case(key,title,intro,program(lang,good),out,[["Cause",cause]],tip)
        item.update(broken=bad, symptom=actual)
        cases.append(item)

    total = "s = 0\nfor i in range(1, 5):\n    s += i\nprint(s)" if py else "int s = 0;\nfor (int i = 1; i <= 4; i++) s += i;\n"+say("s")
    bug("loop","Off by one","Add every integer from 1 through 4. Predict which term is missing.",
        total.replace("1, 5","1, 4").replace("<= 4","< 4"),"6",total,10,
        "The loop stops before adding 4. The missing difference is exactly 4.","Write down the first and last included values. Try fixing the inclusive sum in Practice.")
    bug("syntax","Syntax error","Print the value 7.", "if True\n    print(7)" if py else say("7")[:-1],
        "SyntaxError: expected ':'" if py else "Compilation fails at the missing semicolon.",
        "if True:\n    print(7)" if py else say("7"),7,"The statement is incomplete.","Check punctuation on the previous line too.")
    if not py:
        bug("compile","Undeclared name","Print the number of seats.","int seats = 4;\n"+say("seat"),"Compilation fails because seat is undeclared.",
            "int seats = 4;\n"+say("seats"),4,"The identifier differs by one letter.","Check spelling and the scope of the declaration.")
    a = arrays(lang,"5, 9")
    bug("index","Out of bounds","Read the final element of a nonempty array.",a+say("a[n]"),
        "IndexError: list index out of range" if py else "ArrayIndexOutOfBoundsException" if java else "Undefined behavior. No reliable output or required diagnostic.",
        a+say("a[n-1]"),9,"Two elements occupy indices 0 and 1.","Handle an empty array before subtracting one.")
    bug("zero","Division by zero","Print an integer quotient or −1 when the divisor is zero.",
        "d = 0\nprint(12 // d)" if py else "int d = 0;\n"+say("12 / d"),
        "ZeroDivisionError" if py else "ArithmeticException: / by zero" if java else "Undefined behavior for integer division by zero.",
        "d = 0\nprint(-1 if d == 0 else 12 // d)" if py else "int d = 0;\n"+say("d == 0 ? -1 : 12 / d"),-1,
        "The divisor is zero before division.","Check the divisor first and use the problem’s specified fallback.")
    start = "i = 2\nwhile i > 0:\n    i += 1\nprint(i)" if py else "int i = 2;\nwhile (i > 0) i++;\n"+say("i")
    bug("hang","Loop makes no progress","Count down to zero.",
        start.replace("i += 1","i = i").replace("i++;","i = i;"),"The counter stays at 2. The loop cannot reach its exit.",
        start.replace("+=", "-=").replace("++","--"),0,"Each pass writes back the same value.","Trace two passes. Check every branch moves toward termination.")
    age = "age = 18\nprint(1 if age >= 18 else 0)" if py else "int age = 18;\n"+say("age >= 18 ? 1 : 0")
    bug("condition","Incorrect condition","Accept ages 18 and above with a 1.",age.replace(">=",">"),"0",age,1,
        "A strict comparison excludes the boundary.","Test ages 17, 18 and 19.")
    best = arrays(lang,"-8, -3")+("best = a[0]\nfor x in a:\n    best = max(best, x)\nprint(best)" if py else
        "int best = a[0];\nfor (int i = 1; i < n; i++)\n    if (a[i] > best) best = a[i];\n"+say("best"))
    bug("init","Wrong starting value","Find the largest value in a nonempty array.",best.replace("a[0]","0"),"0",best,-3,
        "Zero beats both negative inputs but is absent from the array.","Choose an actual candidate for a maximum.")
    if not py:
        wide = "long" if java else "long long"
        bug("overflow","Integer overflow","Square 50,000 assuming a 32-bit signed int.",
            "int x = 50000;\n"+say("x * x"),"−1794967296" if java else "Signed overflow has undefined behavior.",
            f"{wide} x = 50000;\n"+('printf("%lld\\n", x * x);' if lang=="C" else say("x * x")),2500000000,
            "The product exceeds 2,147,483,647.","Widen an operand before multiplying. A wider destination alone is too late.")
    return reading("Debugging means finding why a program behaves differently from its specification. A repeatable failure lets you change one thing at a time and verify the fix.",[
        dict(heading="Find the first wrong step",flow=[["Reproduce","Small failing input"],["Locate","First mismatch"],["Explain","Which assumption broke?"],["Fix","Small change"],["Verify","Rerun tests"]]),
        dict(heading="Read the first useful diagnostic",text=("Python rejects invalid syntax before execution. Python integers grow to hold large products." if py else "The compiler catches syntax errors and can also reject valid syntax with unknown names or incompatible types.")+" A runtime error occurs during execution. A logic error can finish normally with the wrong answer. Read the file, line, message and named value. Fix the first cause before chasing later messages."),
        dict(heading="Follow a call back to its source",text=("In a Python traceback, read the exception at the bottom, then the nearest frame above it." if py else "In Java, read the exception followed by the first relevant application frame." if java else "For a native crash, inspect a debugger backtrace with debug symbols. Invalid memory access can also silently corrupt results.")+" If main calls solve and solve calls lookup, inspect the failing index in lookup, then check what solve passed. A stack trace records active calls."),
        dict(heading="Compare a dry run with the program",text="Write the expected running totals 1 → 3 → 6 → 10. Temporarily print the index and sum after each addition with "+("print(i, s)" if py else 'printf("%d %d\\n", i, s);' if lang=="C" else 'std::cout << i << " " << s << "\\n";' if lang=="C++" else 'System.out.println(i + " " + s);')+" Remove extra output before submitting."),
        dict(heading="In an IDE debugger",text="Set a breakpoint before the suspicious line to pause there. Inspect local variables. Step Into follows a call, Step Over runs it and pauses at the next line, and Step Out finishes the current call. Compare the arguments with the returned value."),
    ],cases,["The program fails only on a large input. Where do you start?","Record the failure type, reduce the input while preserving it, then check numeric bounds, memory and loop progress. Save the failing input as a regression test."])


def tests(lang):
    py = lang == "Python"
    check = "assert eligible(18)\nassert not eligible(17)\nprint(1)" if py else (
        'if (!eligible(18) || eligible(17)) throw new AssertionError();' if lang=="Java" else
        "assert(eligible(18));\nassert(!eligible(17));")+"\n"+display(lang,"1")
    fn = "def eligible(age):\n    return age >= 18\n" if py else (
        {"Java":"static boolean","C":"int","C++":"bool"}[lang]+" eligible(int age) {\n    return age >= 18;\n}\n")
    code = program(lang,fn+check if py else check,{"C":"assert.h","C++":"cassert"}.get(lang,""),fn)
    return reading("A test case pairs an input with an independently predicted result. Run the code and compare its actual output, including formatting. A mismatch gives you a specific bug to investigate. Passing the visible sample alone proves very little.",[
        dict(heading="Design tests from the contract",text="Positive tests check valid behavior, including negative numbers if allowed. Negative tests check rejection of invalid input only when validation is required. Boundary tests probe just below, at and just above a limit. An edge case hits one extreme. A corner case combines several.",
             table=[["Input","Expected for ascending sort","What it catches"],["[] and [7]","[] and [7]","Minimum length if empty is allowed, then one element"],["[2,1,2] and [4,4]","[1,2,2] and [4,4]","Lost duplicates or no progress on equal keys"],["[0,−2,1]","[−2,0,1]","Sign and zero handling"],["[1,2,3] and [3,2,1]","[1,2,3] for both","Order assumptions"],["Maximum length, all minimum keys","Same length and contents","Allocation and repeated keys"],["[2147483647,−2147483648]","Minimum first, maximum last","32-bit comparator subtraction can overflow"],["Length above limit","Reject if specified","Validation before allocation"]]),
        dict(heading="Build confidence in layers",text="A unit test isolates one function. An assertion checks a condition and signals failure if false. Keep each fixed bug as a regression test. Hidden judge cases check additional inputs. Stress test near the maximum size to expose slow paths or memory spikes. For differential testing, generate many small inputs and compare a fast solution with a simple trusted one. Save any mismatch."),
        dict(heading="Use the verdict to choose your next check",table=[
            ["Verdict","Possible cause","Next check"],["AC · Accepted","All judged cases passed","Review assumptions beyond those cases"],["WA · Wrong Answer","Missed boundary or extra prompt","Compare exact output on the smallest failure"],["TLE · Time Limit Exceeded","Loop stalls or repeats work","Check updates and worst-case cost"],["MLE · Memory Limit Exceeded","Large tables or copies","Estimate peak storage and reuse buffers"],["RE · Runtime Error","Invalid access or zero divisor","Read the trace and reproduce locally"],["CE · Compilation Error","Syntax, name or language mismatch","Check selected language and first diagnostic"]]),
    ],[
        case("assert","Catch a boundary bug","An age check using > 18 passes at 17 and 25 but returns false at 18. The rule includes 18. Change >= back to > to see the test fail.",code,1,[["Expected","18 passes and 17 fails. Print 1 after both checks."]],
             "Use normal Python mode. Optimization can remove assertions." if py else "Throwing AssertionError explicitly works even when Java assertions are disabled." if lang=="Java" else "Compile without NDEBUG to keep assert checks active."),
        case("compare","Compare against a slower solution","Check every window width on an all-negative array. Compare a fresh sum at each position with a running total.",differential(lang),1,[["Dry run","[−4,−1,−3] → best totals −1, −4, −8 for widths 1, 2, 3. A best value initialized to zero fails."]],
             "1 means the two methods agree on every width here. For one width k, rescanning takes O(nk) time versus O(n) rolling time. Both use constant extra space. Repeat on other small arrays.")
    ],["Can two implementations agree and both be wrong?","Yes. They can share a mistaken assumption. Include hand-calculated cases and check independent properties such as preserving every frequency after sorting."])


def differential(lang):
    return program(lang,arrays(lang,"-4, -1, -3")+("""ok = 1
for k in range(1, n+1):
    slow = None
    for start in range(n-k+1):
        s = 0
        for j in range(start, start+k):
            s += a[j]
        if slow is None or s > slow:
            slow = s
    total = 0
    for i in range(k):
        total += a[i]
    best = total
    for i in range(k, n):
        total += a[i] - a[i-k]
        best = max(best, total)
    if best != slow:
        ok = 0
print(ok)""" if lang=="Python" else """int ok = 1;
for (int k = 1; k <= n; k++) {
    int slow = 0;
    for (int start = 0; start <= n-k; start++) {
        int s = 0;
        for (int j = start; j < start+k; j++) s += a[j];
        if (start == 0 || s > slow) slow = s;
    }
    int total = 0;
    for (int i = 0; i < k; i++) total += a[i];
    int best = total;
    for (int i = k; i < n; i++) {
        total += a[i] - a[i-k];
        if (total > best) best = total;
    }
    if (best != slow) ok = 0;
}
"""+display(lang,"ok")))


CHECKS = {
    "plan": (3,"For n = 100,000 sorted values, why avoid testing every pair for a target sum?",["Nearly five billion pairs","Sorted input cannot have duplicates","Two indices require quadratic space"],"n(n−1)/2 grows quadratically. Comparing the two ends eliminates a candidate at each miss."),
    "tools": (2,"Which technique answers many sum queries on an unchanged array in constant time after preprocessing?",["Prefix sums","Recount each interval","Sort each interval"],"Subtract two cumulative totals. Sorting would also destroy the original positions."),
    "bugs": (7,"A loop visits 1, 2 and 3 but should include 4. What would you inspect first?",["The stopping comparison","The output font","The call stack depth"],"The missing final value suggests an exclusive bound where an inclusive one was needed."),
    "tests": (3,"A correct sample is followed by TLE on sorted data. What should you measure?",["Worst-case iterations as size grows","Only the final newline","The number of print digits in the sample"],"An order-sensitive algorithm may become quadratic. Compare counts as sorted input doubles."),
}


def combine(slug, rows, question, example):
    sources = {row["slug"]:row for row in rows}
    merged = []
    for title, kind, (keep, retire) in GROUPS[slug]:
        row, extra = sources.pop(keep), sources.pop(retire)
        row["title"] = title
        for field in ("questions","problems"):
            row[field].extend(extra[field])
        i, prompt, choices, reason = CHECKS[kind]
        row["questions"][i] = question(row["questions"][i]["kind"],prompt,choices,reason)
        make = {"plan":plan,"tools":tools,"bugs":bugs,"tests":tests}[kind]
        pages = {lang:make(lang) for lang in ("Python","C","C++","Java")}
        row["content"].update(readings=pages,aliases=[retire],theory=pages["Python"]["lead"],
                              examples=[example(pages["Python"]["code"])])
        merged.append(row)
    if sources:
        raise ValueError("Unexpected workshop lessons")
    rows[:] = merged

"""Runnable recursion examples. The fixed inputs keep demonstration calls small."""
from .variables import program

# Name, task, argument, output, base case, recursive step, dry run, costs, edge case.
PROBLEMS = {
    "print": ("Print numbers from 1 to N", "Display the integers in increasing order, one per line.", "n = 4", "1\n2\n3\n4",
              "At 0 there is nothing to print.", "Print 1 through n − 1 first. Print n as that call returns.",
              "4 → 3 → 2 → 1 → 0. Returning prints 1, 2, 3, 4.",
              "O(n) calls and O(n) stack. Writing all decimal digits takes O(n log(n + 1)) characters.",
              "With n = 0 the output is empty. Printing before the call reverses the order."),
    "sum": ("Sum of first N natural numbers", "Find the sum from 1 to n.", "n = 4", "10",
            "The sum of no terms is 0.", "Keep n and ask for the sum through n − 1.",
            "sum(4) → 4 + sum(3) → 4 + 3 + 2 + 1 + 0. Return 0, 1, 3, 6, 10.",
            "O(n) time and O(n) stack.", "Use nonnegative n. For large n the formula n(n + 1)/2 avoids the call stack."),
    "factorial": ("Factorial", "Count the orders of n distinct objects.", "n = 4", "24",
                  "Return 1 for 0. There is one empty ordering.", "Multiply n by the number of ways to order the remaining n − 1 objects.",
                  "fact(4) waits for fact(3). The returns are 1 → 1 → 2 → 6 → 24.",
                  "O(n) multiplications and O(n) stack. Large results increase the cost of each multiplication.",
                  "Reject negative input. Returning 0 at the base would make every product zero."),
    "digits": ("Sum of digits", "Add the decimal digits of a nonnegative integer.", "n = 507", "12",
               "A single digit is its own sum.", "Add the final digit to the sum of the digits left after integer division by 10.",
               "507 → 7 + digits(50) → 7 + 0 + digits(5) → 12.",
               "For d digits, O(d) time and O(d) stack.", "Zero returns zero. Use a nonnegative input so the remainder represents a digit."),
    "fib": ("Fibonacci using naive recursion", "Find term n with terms 0 and 1 starting the sequence.", "n = 5", "5",
            "For n = 0 or 1 return n.", "Add the results for n − 1 and n − 2.",
            "fib(5) calls fib(4) and fib(3). The first also calls fib(3). The second computation repeats the same work. Memoization means remembering a result for the next request.",
            "Θ(φⁿ) time, with φ about 1.618. The deepest path uses O(n) stack because the branches run one after another.",
            "Use only small nonnegative inputs. Increasing n by one can add many calls."),
    "reverse": ("Reverse a string", "Display the characters in reverse order without creating a shorter string on each call.", 's = "CODE"', "EDOC",
                "Stop when the index reaches the length.", "Move one position right. Emit the saved character on return.",
                "C → O → D → E → end. Return through E, D, O, C.",
                "O(n) time and O(n) stack for n characters. No substring copies. Output storage is separate.",
                "An empty input produces an empty line. This example uses plain English letters."),
    "palindrome": ("Check palindrome", "Decide whether a word reads the same in both directions. Print 1 for yes and 0 for no.", 's = "level"', "1",
                   "When the indices meet or cross, return 1. On a mismatch return 0.",
                   "Compare the two ends and move both indices inward.",
                   "level → compare l and l → compare e and e → centre v → 1.",
                   "O(n) worst-case time and O(n) stack. Passing indices avoids repeated string copies.",
                   "Empty and one-character strings pass. This comparison respects case and spaces."),
    "search": ("Recursive binary search", "Return the zero-based index of a target in a sorted array, or −1 if absent.",
               "[2, 4, 7, 9, 12], target = 9", "3",
               "Return −1 for an empty interval. Return the midpoint if it matches.",
               "A smaller target must be on the left. Otherwise search the right. Discard the midpoint from the next interval.",
               "[0,4] → middle 2 holds 7 → search [3,4] → middle 3 holds 9 → return 3.",
               "O(log n) time and O(log n) stack for nonempty arrays. Only indices change. No array copies.",
               "An empty array starts with high = −1. Duplicates can produce any matching index."),
    "subsets": ("Generate all subsets", "List all selections of the two letters, including the empty selection.", 's = "AB"', "{}\n{B}\n{A}\n{AB}",
                "At the end, print the chosen prefix between braces.", "At each position, first skip its letter. Then include it and solve the remaining suffix.",
                "Skip A → {} and {B}. Take A → {A} and {AB}.",
                "Θ(n · 2ⁿ) time including output. O(n) stack and O(n) reusable buffer. Saving all outputs would need Θ(n · 2ⁿ) space.",
                "An empty input has one subset. Equal letters at distinct positions can print identical selections."),
    "hanoi": ("Tower of Hanoi", "Move the stack from A to C using B. Move one disk at a time and never place a larger disk on a smaller one.", "n = 3", "A -> C\nA -> B\nC -> B\nA -> C\nB -> A\nB -> C\nA -> C",
              "Zero disks require no moves.", "Move n − 1 disks to the spare peg. Move the largest disk to the destination. Move the smaller stack onto it.",
              "For three disks, move two to B in three moves, the largest to C in one, then two to C in three. Total 7.",
              "Exactly 2ⁿ − 1 moves, Θ(2ⁿ) time and O(n) stack. Moves are printed as they occur.",
              "One disk moves directly. Check the peg order in both calls and avoid printing large move lists."),
}

PYTHON = {
    "print": """def show(n):
    if n == 0:
        return
    show(n - 1)
    print(n)

show(4)""",
    "sum": """def total(n):
    if n == 0:
        return 0
    return n + total(n - 1)

print(total(4))""",
    "factorial": """def fact(n):
    if n == 0:
        return 1
    return n * fact(n - 1)

print(fact(4))""",
    "digits": """def digits(n):
    if n < 10:
        return n
    return n % 10 + digits(n // 10)

print(digits(507))""",
    "fib": """def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

print(fib(5))""",
    "reverse": """def reverse(s, i, out):
    if i == len(s):
        return
    reverse(s, i + 1, out)
    out.append(s[i])

out = []
reverse("CODE", 0, out)
print("".join(out))""",
    "palindrome": """def same(s, left, right):
    if left >= right:
        return 1
    if s[left] != s[right]:
        return 0
    return same(s, left + 1, right - 1)

s = "level"
print(same(s, 0, len(s) - 1))""",
    "search": """def find(a, lo, hi, target):
    if lo > hi:
        return -1
    mid = lo + (hi - lo) // 2
    if a[mid] == target:
        return mid
    if target < a[mid]:
        return find(a, lo, mid - 1, target)
    return find(a, mid + 1, hi, target)

a = [2, 4, 7, 9, 12]
print(find(a, 0, len(a) - 1, 9))""",
    "subsets": """def subsets(s, i, buf, used):
    if i == len(s):
        print("{" + "".join(buf[:used]) + "}")
        return
    subsets(s, i + 1, buf, used)
    buf[used] = s[i]
    subsets(s, i + 1, buf, used + 1)

s = "AB"
subsets(s, 0, [""] * len(s), 0)""",
    "hanoi": """def move(n, src, dst, spare):
    if n == 0:
        return
    move(n - 1, src, spare, dst)
    print(src, "->", dst)
    move(n - 1, spare, dst, src)

move(3, "A", "C", "B")""",
}


def code(key, lang):
    if lang == "Python":
        return PYTHON[key]
    java = lang == "Java"
    def write(value):
        return {"Java":f"System.out.println({value});", "C":f'printf("%d\\n", {value});',
                "C++":f"std::cout << {value} << '\\n';"}[lang]
    string = "String s" if java else "const char *s"
    char = lambda i: f"s.charAt({i})" if java else f"s[{i}]"
    length = "s.length()" if java else "(int)strlen(s)"
    headers = "string.h" if not java and key in ("palindrome", "reverse", "subsets") else ""
    if key == "print":
        fn = "void show(int n) {\n    if (n == 0) return;\n    show(n - 1);\n    " + write("n") + "\n}"
        call = "show(4);"
    elif key in ("sum","factorial","digits","fib"):
        name, test, base, step, value = {
            "sum": ("total","n == 0","0","n + total(n - 1)",4),
            "factorial": ("fact","n == 0","1","n * fact(n - 1)",4),
            "digits": ("digits","n < 10","n","n % 10 + digits(n / 10)",507),
            "fib": ("fib","n < 2","n","fib(n - 1) + fib(n - 2)",5),
        }[key]
        fn = f"int {name}(int n) {{\n    if ({test}) return {base};\n    return {step};\n}}"
        call = write(f"{name}({value})")
    elif key == "reverse":
        emit = {"C":"putchar(s[i]);", "C++":"std::cout << s[i];", "Java":"System.out.print(s.charAt(i));"}[lang]
        fn = f"""void reverse({string}, int i, int size) {{
    if (i == size) return;
    reverse(s, i + 1, size);
    {emit}
}}"""
        call = f'{string} = "CODE";\nreverse(s, 0, {length});\n' + {"C":"putchar('\\n');","C++":"std::cout << '\\n';","Java":"System.out.println();"}[lang]
    elif key == "palindrome":
        fn = f"""int same({string}, int left, int right) {{
    if (left >= right) return 1;
    if ({char('left')} != {char('right')}) return 0;
    return same(s, left + 1, right - 1);
}}"""
        call = f'{string} = "level";\n' + write(f"same(s, 0, {length} - 1)")
    elif key == "search":
        array = "int[] a" if java else "int a[]"
        fn = f"""int find({array}, int lo, int hi, int target) {{
    if (lo > hi) return -1;
    int mid = lo + (hi - lo) / 2;
    if (a[mid] == target) return mid;
    if (target < a[mid])
        return find(a, lo, mid - 1, target);
    return find(a, mid + 1, hi, target);
}}"""
        call = array + " = {2, 4, 7, 9, 12};\n" + write("find(a, 0, 4, 9)")
    elif key == "subsets":
        buf = "char[] buf" if java else "char buf[]"
        emit = {"C":'printf("{%.*s}\\n", used, buf);',
                "C++":'std::cout << "{";\n        std::cout.write(buf, used);\n        std::cout << "}\\n";',
                "Java":'System.out.println("{" + new String(buf, 0, used) + "}");'}[lang]
        fn = f"""void subsets({string}, int size, int i, {buf}, int used) {{
    if (i == size) {{
        {emit}
        return;
    }}
    subsets(s, size, i + 1, buf, used);
    buf[used] = {char('i')};
    subsets(s, size, i + 1, buf, used + 1);
}}"""
        call = f'{string} = "AB";\n' + ("char[] buf = new char[s.length()];" if java else "char buf[sizeof(\"AB\")];") + f"\nsubsets(s, {length}, 0, buf, 0);"
    else:
        emit = {"C":'printf("%c -> %c\\n", src, dst);',"C++":'std::cout << src << " -> " << dst << "\\n";',
                "Java":'System.out.println(src + " -> " + dst);'}[lang]
        fn = f"""void move(int n, char src, char dst, char spare) {{
    if (n == 0) return;
    move(n - 1, src, spare, dst);
    {emit}
    move(n - 1, spare, dst, src);
}}"""
        call = "move(3, 'A', 'C', 'B');"
    return program(lang, call, headers, ("static " if java else "") + fn + "\n\n")


def reading(lang, intro):
    limit = {
        "Python":"Python raises RecursionError when it reaches its recursion limit. It does not remove tail calls. Integers can grow, so large products cost more.",
        "Java":"Deep calls can throw StackOverflowError. Java int is signed 32-bit and wraps on overflow. The factorial example is safe through 12.",
        "C":"Deep calls can exhaust stack memory. Signed overflow is undefined in C. Check the range of int before increasing these inputs.",
        "C++":"Deep calls can exhaust stack memory. Signed overflow is undefined in C++. Check the range of int before increasing these inputs.",
    }[lang]
    cases = []
    for key, (name, task, value, output, base, step, run, cost, edge) in PROBLEMS.items():
        if intro and key != "factorial":
            continue
        if key in ("reverse","palindrome","subsets"):
            edge += " " + {
                "Python":"Strings are immutable. Indexing avoids creating a fresh substring per call.",
                "C":"Each call receives a pointer to the same byte sequence. Compute the length once before descending.",
                "C++":"A pointer to the original text avoids copying a string at each step.",
                "Java":"Each call uses the same String reference. charAt reads a UTF-16 code unit.",
            }[lang]
        if key == "reverse" and lang=="Python":
            cost += " The output list and final join take O(n) space. Repeated string concatenation could take quadratic time."
        if key == "subsets":
            edge += " At a leaf, printing the chosen prefix costs time proportional to its length."
        if key == "subsets" and lang in ("C","C++"):
            edge += " If you change the example string, resize the buffer to fit it."
        if key == "fib" and lang in ("C","C++"):
            edge += " The two calls may run in either order. The diagram follows the left branch first."
        cases.append(dict(key=key,title=name,intro=task,argument=value,output=output,code=code(key,lang),
                          details=[["Base case",base],["Smaller problem",step],["Dry run",run],["Cost",cost]],
                          explanation=edge))
    if intro:
        blocks = [
            dict(heading="Two parts of a recursive function",
                 text="Imagine arranging four books. Choose one of four for the first position. The remaining three books form a smaller version of the same problem. This is useful whenever a task repeats on smaller inputs.",
                 table=[["Part","Factorial rule"],["Base case","fact(0) returns 1 without another call."],
                        ["Recursive case","fact(n) returns n × fact(n − 1). The nonnegative input moves one step toward zero."]]),
            dict(heading="What waits on the call stack?",
                 text="Each call gets a stack frame holding its arguments, local values and where to resume. A new frame goes on top. The most recent call returns first. Removing frames and finishing the waiting multiplications is called unwinding.",
                 flow=[["Call","fact(3)"],["Wait","3 × fact(2)"],["Resume","3 × 2 = 6"]]),
            dict(heading="Direct and indirect calls",
                 text="Factorial calls itself directly. In indirect recursion one function calls another that eventually calls the first. For example, even(3) can ask odd(2), then even(1), then odd(0). At zero, even returns true and odd returns false."),
            dict(heading="Recursion or a loop?",
                 text="With recursion the pending work is stored in frames. A loop can multiply the same numbers into a running product. Both use n multiplications, but the loop needs only one extra number while the recursive version keeps n + 1 frames.",
                 table=[["Choice","When it helps"],["Recursion","A problem naturally splits into smaller calls, such as visiting child nodes."],
                        ["Iteration","The next step needs only a few running values, or the chain could be very deep."]]),
            dict(heading="Make the stopping point reachable",
                 text="A missing base case or a call that repeats the same input causes infinite recursion. Even a correct but very deep chain can cause stack overflow. " + limit),
        ]
        return dict(lead="Recursion means solving a problem by calling the same function on a smaller input until the answer is known directly.",
                    blocks=blocks, explorer="stack", cases=cases, **cases[0],
                    review=["Why does fact(4) need five frames?", "There is one call each for 4, 3, 2, 1 and 0. The base case needs its own frame too."])
    return dict(lead="First describe the answer for the smallest input. Then choose a smaller problem and decide what to do with its answer. Check that every possible call moves toward the stopping point.",
                blocks=[dict(heading="Choose what gets smaller",
                    text="For a number, decrease it or remove a digit. For an array, shrink the search interval. For a string, move an index toward the end. Count all calls for time and only the deepest active chain for stack space.",
                    table=[["Assumption","Meaning"],["Numeric inputs","Use nonnegative integers. Arithmetic on values that fit a machine word counts as one step."],
                           ["Space","Auxiliary space excludes the input and final output. Each active call counts."],["Language limit",limit]])],
                explorer="problems",cases=cases,**cases[0],
                review=["Why can a recursion tree be wide but use little stack space?", "Only the active path and its waiting calls are on the stack. Completed branches have already returned."])


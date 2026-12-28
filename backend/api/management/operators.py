"""Readings and consolidation rules for the fundamentals operators chapter."""
from .variables import program

GROUPS = (
    ("arithmetic-and-division", "masks-and-shifts", "Operators and Their Types"),
    ("grouping-and-updates", "comparisons-and-short-circuits", "Expressions and Operator Precedence"),
)
DESCRIPTION = "Choose an operator, combine values and work out which part of an expression runs first."


def show(lang, expr):
    return {
        "Python": f"print({expr})",
        "Java": f"System.out.println({expr});",
        "C": f'printf("%d\\n", {expr});',
        "C++": f'std::cout << ({expr}) << "\\n";',
    }[lang]


def categories(lang):
    py = lang == "Python"
    truth = {"Python": "True", "Java": "true"}.get(lang, "1")
    blocks = [dict(heading="Read a calculation",
                   flow=[["Left operand", "8"], ["Operator", "+"], ["Right operand", "3"]],
                   text="In 8 + 3, the plus sign tells the computer to add. The result is 11. Some operators need just one value, like the minus sign in −8.")]

    def add(name, text, rows, expr, output, setup=""):
        blocks.append(dict(heading=name, text=text, table=[["Symbol", "Meaning", "Example"], *rows],
                           snippet=setup + show(lang, expr), output=output))

    arithmetic = [["+", "Add", "8 + 3"], ["-", "Subtract", "8 - 3"], ["*", "Multiply", "8 * 3"],
                  ["/", "Divide", "8 / 3"], ["%", "Remainder", "8 % 3"]]
    if py:
        arithmetic.extend([["//", "Round the quotient down", "8 // 3"], ["**", "Raise to a power", "2 ** 3"]])
    add("Arithmetic", "Use arithmetic to calculate quantities. " +
        ("The / operator gives a floating-point result. Floor division rounds down, so -7 // 3 gives -3." if py else
         "With integers, 8 / 3 gives 2 because division drops the fractional part toward zero. Use 8.0 / 3 for a fractional result.") +
        " If you share eight apples among three people, two remain.",
        arithmetic, "8 % 3", "2")
    add("Comparison", "Compare two values to answer a yes-or-no question. " +
        {"Python": "The result is True or False.", "Java": "The result is true or false.",
         "C": "A comparison produces 1 for true and 0 for false.",
         "C++": "The result is a bool. By default, the output stream prints true as 1 and false as 0."}[lang],
        [[symbol, meaning, f"8 {symbol} 3"] for symbol, meaning in
         [("==", "Equal"), ("!=", "Different"), ("<", "Less than"), (">", "Greater than"),
          ("<=", "At most"), (">=", "At least")]], "8 > 3", truth)
    both, either, reverse = ("and", "or", "not") if py else ("&&", "||", "!")
    add("Logical operators", "Combine tests or reverse a result. A score of 75 qualifies when it is at least 60 and below 100." +
        (" With other values, and and or return the operand that determines the result." if py else ""),
        [[both, "Both tests pass", f"75 >= 60 {both} 75 < 100"],
         [either, "At least one passes", f"5 < 0 {either} 5 > 10"], [reverse, "Reverse the test", f"{reverse} (3 > 8)"]],
        f"75 >= 60 {both} 75 < 100", truth)
    start = "x = 8\n" if py else "int x = 8;\n"
    add("Assignment", "Store a value or update it. For a number, x += 3 adds 3 to the current value and stores the result back in x.",
        [["=", "Store", "x = 8"]] + [[op+"=", meaning, f"x {op}= 3"] for op, meaning, _ in arithmetic],
        "x", "11", start + ("x += 3\n" if py else "x += 3;\n"))
    if not py:
        add("Increment and decrement", "Change a counter by one. Prefix changes it before giving the new value. Postfix gives the old value, then changes the counter. Used alone, either form updates the counter.",
            [["++", "Add one", "x++"], ["--", "Subtract one", "--x"]], "count", "9", "int count = 8;\ncount++;\n")
    conditional = "8 if 8 > 3 else 3" if py else "8 > 3 ? 8 : 3"
    add("Conditional (ternary) expression", "Choose between two values using a test. Only the chosen branch runs.",
        [["if … else" if py else "? :", "Choose the larger value", conditional]], conditional, "8")
    if py:
        add("Membership", "Test whether a value occurs in a collection.",
            [["in", "Present", "3 in [2, 3]"], ["not in", "Absent", "5 not in [2, 3]"]], "3 in [2, 3]", "True")
        add("Identity", "Two names can point to the same object. Use == to compare values and is to check whether the object itself is shared.",
            [["is", "Same object", "a is b"], ["is not", "Different objects", "a is not b"]],
            "a is b", "True", "a = [3]\nb = a\n")
    if lang == "Java":
        add("Reference identity", "With objects, == tests whether two references point to the same object. For the contents of two strings, use equals instead.",
            [["==", "Same object", "a == b"], ["!=", "Different objects", "a != b"]],
            "a == b", "true", 'String a = "Tea";\nString b = a;\n')
    bits = [["&", "Both bits are 1", "5 & 3"], ["|", "Either bit is 1", "5 | 3"],
            ["^", "Bits differ", "5 ^ 3"], ["~", "Flip each bit", "~5"],
            ["<<", "Shift left", "5 << 1"], [">>", "Shift right", "5 >> 1"]]
    if lang == "Java":
        bits.append([">>>", "Shift right, filling with zeros", "5 >>> 1"])
    add("Bitwise operators", "A bit is a single 0 or 1. In binary, 5 is 101 and 3 is 011. Only the rightmost bit is 1 in both, so their bitwise AND is 001. XOR (^) marks the positions that differ.",
        bits, "5 & 3", "1")
    return dict(lead="An operator is a symbol or word that tells the computer what to do. An operand is a value the operator works on.",
                blocks=blocks, title="Split a bill evenly",
                intro="Three friends share 17 whole tokens. Find each share and the number left over.",
                code=program(lang, show(lang, "17 // 3" if py else "17 / 3") + "\n" + show(lang, "17 % 3")),
                output="5\n2", explanation="Each friend gets 5 tokens. Multiplying 5 by 3 accounts for 15, leaving 2. The remainder operator gives that second result.",
                review=["How can you tell if a number is even?", "Check whether dividing it by 2 leaves no remainder. The test is n % 2 == 0."])


def expressions(lang):
    py = lang == "Python"
    truth = {"Python": "True", "C": "1"}.get(lang, "true")
    both = "and" if py else "&&"
    logical = f"8 > 3 {both} 2 < 5"
    levels = ([["**", "Right to left"], ["+x, -x, ~x", "Right to left"], ["*, /, //, %", "Left to right"]]
              if py else [["x++, x--", "Left to right"], ["++x, --x, +x, -x, !, ~", "Right to left"],
                          ["*, /, %", "Left to right"]])
    levels.extend([["+, -", "Left to right"], ["<<, >>" + (", >>>" if lang == "Java" else ""), "Left to right"]])
    bits = [[s, "Left to right"] for s in ("&", "^", "|")]
    if py:
        levels.extend(bits + [["<, <=, >, >=, ==, !=, in, not in, is, is not", "Chain comparisons"],
                              ["not", "Right to left"], ["and", "Left to right"], ["or", "Left to right"],
                              ["if … else", "Right to left"]])
    else:
        levels.extend([["<, <=, >, >=", "Left to right"], ["==, !=", "Left to right"]] + bits +
                      [["&&", "Left to right"], ["||", "Left to right"]])
        levels.extend([["?:, =, +=, -=", "Right to left"]] if lang == "C++" else
                      [["?:", "Right to left"], ["=, +=, -=", "Right to left"]])
    return dict(
        lead="An expression is a piece of code that produces a value. For example, 2 + 3 produces 5. You can use that value in a calculation or in a decision.",
        blocks=[
            dict(heading="Three ways to build an expression", table=[["Kind", "Example", "Result"],
                 ["Arithmetic", "8 - 3", "5"], ["Relational", "8 > 3", truth],
                 ["Logical", logical, truth]]),
            dict(heading="Which calculation comes first?",
                 text="Precedence tells you which operators bind more tightly. Imagine paying a delivery fee of 2 plus 3 each for four items. Multiplication groups the item cost together before you add the fee.",
                 flow=[["Start", "2 + 3 × 4"], ["Multiply", "2 + 12"], ["Add", "14"]]),
            dict(heading="Use parentheses to change the grouping", text="If every item costs an extra 2, add that amount to 3 before multiplying. Parentheses make that intention clear.",
                 flow=[["Start", "(2 + 3) × 4"], ["Add", "5 × 4"], ["Multiply", "20"]]),
            dict(heading="What if two operators have equal precedence?",
                 text="Associativity tells you how to group them. Subtraction groups from the left. So 10 - 4 - 2 means (10 - 4) - 2, which gives 4. Writing 10 - (4 - 2) gives 8. " +
                 ("Powers group from the right. 2 ** 3 ** 2 means 2 ** (3 ** 2), which gives 512." if py else
                  "Assignment groups from the right. In a = b = 5, both variables receive 5.") +
                 " Grouping alone does not tell you when every function call will run."),
            dict(heading=f"Common {lang} operators, highest priority first",
                 text="Operators on one row share a priority. Look up the higher row first. " +
                 ("Here -x means changing a sign. In -2 ** 2 the power comes first, giving -4. Use (-2) ** 2 for 4. A negative exponent such as 2 ** -1 also works." if py else
                  "Here -x means changing a sign. The lower minus sign subtracts one number from another."),
                 table=[["Operators", "Grouping"], *levels]),
            dict(heading="Avoid two common mistakes",
                 text="Use == to compare numbers. A single = assigns a value. " +
                 ("Python lets you write 0 < x < 10. This checks both limits." if py else
                  "To check two limits, write 0 < x && x < 10. A chain like 0 < x < 10 fails to express that test.")),
            dict(heading="When a test can stop early", text=f"In d != 0 {both} 12 / d > 2, a zero value of d makes the first test fail. The second test is skipped, so the program avoids dividing by zero. This is called short-circuit evaluation.")],
        title="Compare the two totals", intro="Predict both answers before running the code.",
        code=program(lang, show(lang, "2 + 3 * 4") + "\n" + show(lang, "(2 + 3) * 4")),
        output="14\n20", explanation="Only the parentheses changed. The first calculation adds the fee once. The second adds it four times.",
        review=["Do parentheses always change the answer?", "No. In 2 + (3 * 4) they show the grouping that precedence already gives. They can still make the expression easier to read."])


def combine(rows):
    source = {row["slug"]: row for row in rows}
    merged = []
    for (keep, retire, title), make in zip(GROUPS, (categories, expressions), strict=True):
        row, extra = source[keep], source[retire]
        row["title"] = title
        for field in ("questions", "problems"):
            row[field].extend(extra[field])
        row["content"]["examples"].extend(extra["content"]["examples"])
        pages = {lang: make(lang) for lang in ("Python", "C", "C++", "Java")}
        row["content"].update(readings=pages, theory=pages["Python"]["lead"])
        merged.append(row)
    rows[:] = merged

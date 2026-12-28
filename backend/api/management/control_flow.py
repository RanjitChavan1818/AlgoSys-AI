"""Readings for the decision, loop and function chapters."""
from .variables import program


def display(lang, expr, text=False):
    if lang == "C":
        return f'printf("%{"s" if text else "d"}\\n", {expr});'
    if lang == "C++":
        return f'std::cout << ({expr}) << "\\n";'
    if lang == "Java":
        return f"System.out.println({expr});"
    return f"print({expr})"


def decisions(lang):
    py = lang == "Python"
    ladder = "elif" if py else "else if"
    choice = '"Pass" if score >= 7 else "Retry"' if py else 'score >= 7 ? "Pass" : "Retry"'
    grade = ('score = 8\nif score >= 9:\n    print("A")\nelif score >= 7:\n    print("B")\nelse:\n    print("C")' if py else
             'int score = 8;\nif (score >= 9) {\n    ' + display(lang, '"A"', True) +
             '\n} else if (score >= 7) {\n    ' + display(lang, '"B"', True) +
             '\n} else {\n    ' + display(lang, '"C"', True) + '\n}')
    nested = ('score = 8\nif score >= 7:\n    if score >= 9:\n        print("Distinction")\n    else:\n        print("Pass")\nelse:\n    print("Retry")'
              if py else 'int score = 8;\nif (score >= 7) {\n    if (score >= 9) {\n        ' +
              display(lang, '"Distinction"', True) + '\n    } else {\n        ' +
              display(lang, '"Pass"', True) + '\n    }\n} else {\n    ' + display(lang, '"Retry"', True) + '\n}')
    blocks = [
        dict(heading="Ask a yes-or-no question",
             text="An if statement runs a block of code when its condition is true. Add else to give the program a second path when the condition is false. " +
             ("In Python, put a colon after the test and indent the lines it controls." if py else
              "Put the test in parentheses and group each block with braces."),
             decision=["score >= 7?", "Pass", "Retry"]),
        dict(heading="Check a second condition inside the first",
             text="A nested if is a decision inside another decision. Only a passing score needs a check for distinction.",
             snippet=program(lang, nested), output="Pass"),
        dict(heading="Choose between two values",
             text="A conditional expression is a short way to choose one value. The test below selects Pass when the score is at least 7.",
             table=[["Form", "Example"], ["Conditional expression" if py else "Ternary operator", choice]]),
    ]
    if not py:
        switch = ('int option = 2;\nswitch (option) {\n    case 1:\n        ' + display(lang, '"Start"', True) +
                  '\n        break;\n    case 2:\n        ' + display(lang, '"Help"', True) +
                  '\n        break;\n    default:\n        ' + display(lang, '"Unknown"', True) + '\n}')
        blocks.append(dict(heading="Match a menu option with switch",
                           text="Use switch for exact choices. A case labels one choice. Here break leaves the switch, and default handles an unknown option. Use if for ranges of scores.",
                           snippet=program(lang, switch), output="Help"))
    blocks.append(dict(heading="Test the boundaries",
                       text="Use == to check equality and >= to include the limit. Test 6, 7 and 8 to catch a missed passing score. Separate if statements can all run when several tests are true."))
    return dict(lead="A conditional statement lets a program choose what to do. A quiz can display a different message depending on the score.",
                blocks=blocks, title="Give exactly one grade",
                intro=f"An if, {ladder}, else ladder checks conditions in order. The first match wins. Start with the highest score.",
                code=program(lang, grade), output="B",
                explanation="8 is below 9, so the first test fails. It meets the second limit of 7. The program prints B and skips the final branch.",
                review=["What if the test for 7 came first?", "A score of 10 would receive B because it also passes the lower limit. The test for A would never run."])


def loops(lang):
    py = lang == "Python"
    rows = [["Loop", "When to use it"], ["for", "Visit each value in a sequence or count a known number of times."],
            ["while", "Test before each pass. The body may run zero times."]]
    if not py:
        rows.append(["do-while", "Run once before the first test. Useful when a menu must appear at least once."])
    countdown = ("n = 3\nwhile n > 0:\n    print(n)\n    n -= 1" if py else
                 "int n = 3;\nwhile (n > 0) {\n    " + display(lang, "n") + "\n    n--;\n}")
    blocks = [
        dict(heading="Choose a loop", table=rows),
        dict(heading="Count down with while",
             text="Initialization sets the starting value. The condition decides whether another pass runs. The update moves the counter toward the stopping point.",
             flow=[["Start", "n = 3"], ["Test", "n > 0"], ["Print and update", "n -= 1" if py else "n--"]],
             snippet=program(lang, countdown), output="3\n2\n1"),
        dict(heading="How a loop stops", text="After printing 1 the counter reaches 0. The next test fails. Forgetting the update leaves n at 3 forever, creating an infinite loop."),
    ]
    if not py:
        blocks.append(dict(heading="Check after the first pass",
                           text="Here n starts at zero. A while loop with the same test would skip the body. The do-while loop prints zero once. Remember the final semicolon.",
                           snippet=program(lang, "int n = 0;\ndo {\n    " + display(lang, "n") + "\n    n--;\n} while (n > 0);"), output="0"))
    code = ("total = 0\nfor i in range(1, 4):\n    total += i\nprint(total)" if py else
            "int total = 0;\nfor (int i = 1; i <= 3; i++) {\n    total += i;\n}\n" + display(lang, "total"))
    return dict(lead="A loop repeats a block of code. Each trip through that block is an iteration. A loop can add a hundred numbers without a hundred separate instructions.",
                blocks=blocks, title="Add the numbers from 1 to 3",
                intro=("A for loop takes one value at a time. range(1, 4) starts at 1 and stops before 4. An optional third number changes the step, so range(1, 6, 2) gives 1, 3 and 5." if py else
                       "Read the three parts of the for header from left to right. Start i at 1, keep going while i is at most 3 and increase i after each pass."),
                code=program(lang, code), output="6",
                explanation="Set total to zero once before the loop. Each pass adds the next number. The running total changes from 1 to 3 to 6. Print after the loop to show only the final answer.",
                review=["Why might a loop miss the last value?", "The stopping point is excluded from range. To include 3 when counting up by one, stop at 4." if py else "A test of i < 3 stops before 3. Use i <= 3 to include it."])


def nested(lang):
    py = lang == "Python"
    rows = [["Statement", "What happens next"], ["continue", "Skip the rest of this pass and start the next one."],
            ["break", "Leave the nearest loop immediately."]]
    if py:
        rows.append(["pass", "Do nothing. Use it as a temporary body, as in if ready: pass. Execution continues normally."])
    skip = ("for i in range(1, 6):\n    if i == 2:\n        continue\n    if i == 4:\n        break\n    print(i)" if py else
            "for (int i = 1; i <= 5; i++) {\n    if (i == 2) continue;\n    if (i == 4) break;\n    " + display(lang, "i") + "\n}")
    star, newline = {
        "C": ('printf("*");', 'printf("\\n");'),
        "C++": ('std::cout << "*";', 'std::cout << "\\n";'),
        "Java": ('System.out.print("*");', 'System.out.println();'),
        "Python": ("", ""),
    }[lang]
    pattern = ('for row in range(2):\n    line = ""\n    for col in range(3):\n        line += "*"\n    print(line)' if py else
               "for (int row = 0; row < 2; row++) {\n    for (int col = 0; col < 3; col++) {\n        " + star + "\n    }\n    " + newline + "\n}")
    return dict(lead="A nested loop is a loop inside another loop. Think of drawing a grid. The outer loop chooses a row. The inner loop visits the columns in that row.",
                blocks=[
                    dict(heading="Follow two rows", flow=[["Row 1", "3 stars"], ["Row 2", "3 more stars"], ["Total", "2 × 3 = 6"]]),
                    dict(heading="Skip a value or stop early", table=rows,
                         text="This loop skips 2 and stops at 4. Only 1 and 3 reach the print instruction.",
                         snippet=program(lang, skip), output="1\n3"),
                    dict(heading="How much work does nesting add?",
                         text="Time complexity describes how work grows with input size. For r rows and c columns, the inner body runs r × c times. With n rows and 3 columns that is 3n visits, or O(n). With n rows and n columns it is n² visits, or O(n²). Count the actual iterations, especially if a loop stops early.")],
                title="Print a rectangle of stars", intro="Make two rows with three stars each. Move to a new line only after finishing a row.",
                code=program(lang, pattern), output="***\n***",
                explanation=("Start a fresh line inside the outer loop. If you start it before that loop, the second row keeps the first row’s stars." if py else
                             "The inner counter starts again at zero for every row. A newline inside the inner loop would put each star on its own line."),
                review=["Does break leave both loops?", "It leaves only the nearest loop. The outer loop can still begin another row."])


def functions(lang):
    py = lang == "Python"
    library, declaration = {
        "Python": ("Python includes built-ins such as abs(-4), which gives 4.",
                   "Use def, a name and parentheses. A colon starts the indented body. Run the definition before calling the function."),
        "C": ("The standard library supplies functions such as abs(-4) from <stdlib.h>.",
              "A declaration such as int square(int n); tells the compiler the name, input type and result type. A definition adds the body. Defining it before main also declares it."),
        "C++": ("The standard library supplies functions such as std::abs(-4) from <cstdlib>.",
                "A declaration such as int square(int n); describes the function. Its definition supplies the body. A definition before main also serves as a declaration."),
        "Java": ("Java provides library methods such as Math.abs(-4), which gives 4.",
                 "A function in a Java class is called a method. Here static lets main call square directly. The first int says it returns an integer. Braces enclose the body."),
    }[lang]
    prefix = "static " if lang == "Java" else ""
    outer = prefix + "int square(int n) {\n    return n * n;\n}\n\n"
    body = display(lang, "square(3)") + "\n" + display(lang, "square(5)")
    return dict(lead="A function is a named block of code that performs a task. Give a calculation a name once, then use it wherever you need it.",
                blocks=[
                    dict(heading="Use an existing function or write your own",
                         text=library + " A user-defined function is one you write yourself. Let’s make square calculate the area of a square tile."),
                    dict(heading="Define the calculation", text=declaration,
                         table=[["Part", "What it means"], ["square", "The name describes the task."],
                                ["n", "The side length supplied by the caller."], ["return n * n", "Send the area back to the caller."]]),
                    dict(heading="Follow one call",
                         text="A call asks the function to run. Parentheses hold the input. After the function returns, the caller can use the result.",
                         flow=[["Call", "square(3)"], ["Calculate", "3 × 3"], ["Return", "9"]])],
                title="Measure two tiles", intro="Call the same function with two different side lengths.",
                code=program(lang, ("def square(n):\n    return n * n\n\n" if py else "") + body, outer=outer),
                output="9\n25", explanation="The first call uses 3 and the second uses 5. The calculation lives in one place, so you can test or change it once for every caller.",
                review=["Does defining a function run its body?", "The body runs when the function is called. Each call gets its own input values."])


def arguments(lang):
    py = lang == "Python"
    default = lang in ("Python", "C++")
    prefix = "static " if lang == "Java" else ""
    no_args = "void heading(" + ("void" if lang == "C" else "") + ")"
    params = "int cost(int count, int price" + (" = 4" if default else "") + ")"
    outer = (prefix + no_args + ' {\n    ' + display(lang, '"Total"', True) + '\n}\n\n' +
             prefix + params + ' {\n    return count * price;\n}\n\n')
    code = ('def heading():\n    print("Total")\n\ndef cost(count, price=4):\n    return count * price\n\n'
            'heading()\nprint(cost(3))\nprint(cost(price=5, count=3))' if py else
            'heading();\n' + display(lang, "cost(3)" if default else "cost(3, 4)") + '\n' + display(lang, "cost(3, 5)"))
    return dict(lead="A parameter is a name in a function definition. An argument is a value you supply when you call it. The return statement sends a result back to the caller and ends the function.",
                blocks=[
                    dict(heading="Match the values to their names",
                         text="Imagine buying three tickets at 4 each. In cost(3, 4), the first argument goes to count and the second goes to price.",
                         table=[["Parameter", "Argument", "Purpose"], ["count", "3", "Number of tickets"], ["price", "4", "Price per ticket"]],
                         flow=[["Call", "cost(3, 4)"], ["Inside cost", "3 × 4"], ["Returned value", "12"]]),
                    dict(heading="Display a message or return a result",
                         text="The call heading() takes no arguments. It prints a label. The call cost(3, 4) gives you a number you can store, print or add to another amount. " +
                         ("A Python function that reaches the end without a return statement gives back None." if py else
                          "The word void before heading means the caller receives no value. The int before cost promises an integer result.")),
                    dict(heading="Choose the arguments",
                         text={"Python": "A default value fills in a missing argument. With price=4 in the definition, cost(3) gives 12. Keyword arguments use names, so cost(price=5, count=3) works even in this order.",
                               "C++": "A trailing parameter can have a default. With int price = 4, cost(3) uses 4. Pass cost(3, 5) to supply a different price. Arguments here follow their position.",
                               "Java": "Supply both arguments in the declared order. Java matches these values by position. A call to cost(3) would be missing the price.",
                               "C": "Pass both arguments in the order declared. A call to cost(3) would be missing the price. Give it both values, as in cost(3, 4)."}[lang])],
                title="Print a label and two totals", intro="Read the two calls from top to bottom. Only the price changes.",
                code=program(lang, code, outer=outer), output="Total\n12\n15",
                explanation="The label appears once. The first order costs 3 × 4 and the next costs 3 × 5. If cost only printed its answer, the caller could not use it in another calculation.",
                review=["Where should the calculation go relative to return?", "Calculate the result before return or inside its expression. Code after an unconditional return cannot run."])


# Keep the first slug and database ID in each group. The remaining slugs are old links.
GROUPS = {
    "conditions": [
        ("Conditional Statements and Decision Making", decisions,
         ("one-decision-or-several", "ladders-and-boundaries", "nested-decisions-and-guards", "matching-and-conditional-values")),
    ],
    "loops": [
        ("Types of Loops", loops, ("for-loops-and-ranges", "while-loops-and-termination", "accumulators-and-invariants")),
        ("Nested Loops and Loop Control", nested, ("break-continue-and-traversal", "nested-loops-and-cost")),
    ],
    "functions": [
        ("Function Fundamentals", functions, ("definitions-and-calls", "composition-and-call-frames")),
        ("Parameters, Arguments and Return Values", arguments, ("arguments-and-defaults", "references-scope-and-lifetime")),
    ],
}
DESCRIPTIONS = {
    "conditions": "Choose a path based on a test and handle several possible outcomes.",
    "loops": "Repeat a task, draw a pattern and decide when to skip a step or stop.",
    "functions": "Name a reusable task, pass in values and use the result.",
}


def beginner_question(question):
    """Keep original choices and scoring when simplifying older function questions."""
    title = question["title"]
    if title == "Which action is a side effect?":
        return dict(question, reason="A side effect changes something outside the function. Writing to a file changes its contents.")
    if "square = lambda x: x * x" in title:
        return dict(question, title=title.replace("square = lambda x: x * x", "def square(x):\n    return x * x"))
    return question


def combine(slug, rows):
    sources = {row["slug"]: row for row in rows}
    merged = []
    for title, make, keys in GROUPS[slug]:
        first = sources.pop(keys[0])
        first["title"] = title
        for key in keys[1:]:
            extra = sources.pop(key)
            for field in ("questions", "problems"):
                first[field].extend(extra[field])
            first["content"]["examples"].extend(extra["content"]["examples"])
        pages = {lang: dict(make(lang), inlineExamples=True) for lang in ("Python", "C", "C++", "Java")}
        if slug == "functions":
            first["questions"] = list(map(beginner_question, first["questions"]))
        if slug == "loops":
            first["content"]["links"] = []
        first["content"].update(readings=pages, theory=pages["Python"]["lead"], aliases=keys[1:])
        merged.append(first)
    if sources:
        raise ValueError(f"Unmapped lessons in {slug}")
    rows[:] = merged


"""One beginner reading, retaining the original practice and quiz records."""
from .variables import program

CHAPTER = "input-output"
SLUGS = ("streams-and-tokens", "parsing-collections", "decimals-and-escapes", "test-cases-and-validation")
DESCRIPTION = "Read text and numbers, calculate a result and display it in the requested format."


def reading(lang):
    if lang == "Python":
        syntax = ["input()", "int(input())", "float(input())", "print(item)", 'print(f"{total:.2f}")']
        multiple = "input() reads one line as text. Use split() to separate two numbers on that line, then convert each part with int()."
        mistake = 'Adding the strings "3" and "4" gives "34". Convert both to integers before adding to get 7.'
        add = 'a, b = input().split()\nprint(int(a) + int(b))'
        receipt = 'item = input()\ncount = int(input())\nprice = float(input())\ntotal = count * price\nprint(f"{item} {total:.2f}")'
    elif lang == "C":
        syntax = ['scanf("%31s", item)', 'scanf("%d", &count)', 'scanf("%lf", &price)',
                  'printf("%s\\n", item)', 'printf("%.2f\\n", total)']
        multiple = "scanf reads the values in order. Use %d for an int and %lf for a double. The return value tells you how many values were read successfully."
        mistake = "Use & before each number variable so scanf can store the result. For a word in char item[32], use item directly and limit the input to 31 characters."
        add = 'int a, b;\nif (scanf("%d %d", &a, &b) != 2) return 1;\nprintf("%d\\n", a + b);'
        receipt = 'char item[32];\nint count;\ndouble price;\nif (scanf("%31s %d %lf", item, &count, &price) != 3) return 1;\ndouble total = count * price;\nprintf("%s %.2f\\n", item, total);'
    elif lang == "C++":
        syntax = ["std::cin >> item", "std::cin >> count", "std::cin >> price",
                  "std::cout << item", "std::cout << std::fixed << std::setprecision(2) << total"]
        multiple = "Use >> to read each value into a variable. Its type tells C++ what to read. Use << to send values to the display."
        mistake = "Reading a string with >> stops at the first space. For a full line such as Green Tea, use std::getline(std::cin, item) at the start of the input."
        add = 'int a, b;\nstd::cin >> a >> b;\nstd::cout << a + b << "\\n";'
        receipt = 'std::string item;\nint count;\ndouble price;\nstd::cin >> item >> count >> price;\ndouble total = count * price;\nstd::cout << item << " " << std::fixed\n          << std::setprecision(2) << total << "\\n";'
    else:
        syntax = ["in.next()", "in.nextInt()", "in.nextDouble()", "System.out.println(item)",
                  'System.out.printf(Locale.US, "%.2f%n", total)']
        multiple = "A Scanner reads values from System.in. Each call reads the next value. Use nextInt() for a whole number and nextDouble() for a decimal."
        mistake = "next() stops at a space. If the first input is a full name, use nextLine() to read the whole line. Use nextDouble() for 2.5 because nextInt() expects a whole number."
        add = 'Scanner in = new Scanner(System.in);\nint a = in.nextInt();\nint b = in.nextInt();\nSystem.out.println(a + b);'
        receipt = 'Scanner in = new Scanner(System.in).useLocale(Locale.US);\nString item = in.next();\nint count = in.nextInt();\ndouble price = in.nextDouble();\ndouble total = count * price;\nSystem.out.printf(Locale.US, "%s %.2f%n", item, total);'

    def source(body, headers=""):
        imports = "import java.util.*;\n\n" if lang == "Java" else ""
        return imports + program(lang, body, headers if lang == "C++" else "")

    return dict(
        lead="Input is the information a program receives. Output is the answer it gives back. For example, a calculator takes two numbers, adds them and displays their sum.",
        blocks=[
            dict(heading="How a program adds two numbers",
                 flow=[["Input", "3 and 4"], ["Processing", "3 + 4"], ["Output", "7"]]),
            dict(heading=f"Reading and displaying values in {lang}", text=multiple,
                 table=[["Task", "Syntax"], *[list(row) for row in zip(
                     ["Read text", "Read an integer", "Read a decimal", "Display text", "Show two decimal places"],
                     syntax, strict=True)]]),
            dict(heading="Read two numbers on one line", snippet=source(add), stdin="3 4", output="7",
                 text="The space separates the two numbers. Print just their sum."),
            dict(heading="Avoid common mistakes", text=mistake),
            dict(heading="Print only what the problem asks for",
                 text="In a coding problem, skip prompts such as “Enter a number”. If the expected answer is 7, print just 7. Match the requested spaces, line breaks and decimal places."),
        ],
        title="Print a receipt",
        intro="Read a one-word item name, a whole number of items and a price per item. Each value is on its own line.",
        code=source(receipt, "string iomanip"), stdin="Tea\n3\n2.5", output="Tea 7.50",
        explanation="Three teas at 2.5 each cost 7.5. Formatting shows two digits after the decimal point, so the result reads 7.50. The space separates the name from the total.",
        review=["Does displaying 7.5 as 7.50 change the stored number?",
                "No. The formatting controls how the number appears on screen. Later calculations still use the original value."])


def combine(rows):
    if tuple(row["slug"] for row in rows) != SLUGS:
        raise ValueError("Review the input and output syllabus before merging")
    first = rows[0]
    first["title"] = "Input and Output Basics"
    for extra in rows[1:]:
        for field in ("questions", "problems"):
            first[field].extend(extra[field])
        first["content"]["examples"].extend(extra["content"]["examples"])
    pages = {lang: reading(lang) for lang in ("Python", "C", "C++", "Java")}
    first["content"].update(readings=pages, theory=pages["Python"]["lead"])
    del rows[1:]

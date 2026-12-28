"""Language-aware readings keyed by the original permanent lesson slugs."""
from textwrap import indent

CHAPTER = "variables-data-types"
DESCRIPTION = "Name values, choose the right type, convert input and understand which changes are shared."
TITLES = {
    "names-declarations-and-literals": "Variables and Constants",
    "numbers-text-and-truth": "Data Types",
    "conversion-precision-and-overflow": "Type Conversion and Type Casting",
    "storage-mutation-and-swaps": "Variable Scope and Mutability",
}


def program(lang, body, headers="", outer=""):
    if lang == "Python":
        return body
    if lang == "Java":
        return ("class Main {\n" + indent(outer, "    ") +
                "    public static void main(String[] args) {\n" + indent(body, "        ") + "\n    }\n}")
    includes = ["stdio.h" if lang == "C" else "iostream", *headers.split()]
    return ("\n".join(f"#include <{h}>" for h in includes) + "\n\n" + outer +
            ("int main(void)" if lang == "C" else "int main()") +
            " {\n" + indent(body, "    ") + "\n    return 0;\n}")


def variables(lang):
    py = lang == "Python"
    modifier = "final" if lang == "Java" else "const"
    declaration = "seats = 2" if py else "int seats = 2;"
    constant = "PRICE = 5" if py else f"{modifier} int PRICE = 5;"
    update = "seats = seats + 1" + ("" if py else ";")
    display = {"Python": "print(seats * PRICE)", "C": 'printf("%d\\n", seats * PRICE);',
               "C++": 'std::cout << seats * PRICE << "\\n";', "Java": "System.out.println(seats * PRICE);"}
    return dict(
        lead="A variable is a name you use to store and retrieve a value. In a ticket booking program, seats can keep track of how many tickets someone wants. If another friend joins, you can update that one value.",
        blocks=[
            dict(heading="Give a value a name",
                 text="A declaration introduces a name. Initialization gives it its first value. An assignment stores a value under that name, either for the first time or as an update.",
                 flow=[["Start", "seats = 2"], ["Add a friend", "2 + 1"], ["Now", "seats = 3"]]),
            dict(heading=f"Writing a variable in {lang}",
                 text=("Python creates a name when you first assign a value. You can use it on the next line. Reading a name before it exists raises an error." if py else
                       "The word int declares a whole number. You can declare a local variable with int seats; and assign a value later. Give it a value before reading it."),
                 table=[["Action", "Syntax"], ["Initialize", declaration], ["Update", update], ["Keep a fixed price", constant]]),
            dict(heading="Choose a clear name",
                 text="An identifier is the name you choose. Start with a letter, then use letters, digits or underscores. Names are case-sensitive, so seats and Seats are different. Avoid spaces and reserved words.",
                 table=[["Identifier", "Can you use it?"], ["seat_count", "Yes. It describes what you count."],
                        ["row2", "Yes. A digit can follow a letter."], ["2seats", "No. It begins with a digit."],
                        ["seat count", "No. A space separates the words."], ["for", "No. The language uses this word for loops."]]),
            dict(heading="When should a value stay fixed?",
                 text="The seat count can change during a booking. The price per ticket should stay the same. A constant gives a fixed value a meaningful name. " +
                 ("Python programmers write constants in capitals by convention. Python still allows you to reassign PRICE." if py else
                  f"The compiler rejects a later assignment to PRICE because it was declared with {modifier}."))],
        title="Calculate the ticket total", intro="Two friends book seats at 5 each. A third friend joins before they pay.",
        code=program(lang, "\n".join([constant, declaration, update, display[lang]])), output="15",
        explanation="Read the right side of the assignment first. The old value of seats is 2, so adding 1 gives 3. The program then multiplies 3 by the fixed price of 5.",
        review=["Why give 5 a name if it never changes?", "PRICE explains what 5 means. If the ticket price changes for the next event, you can edit one definition instead of hunting for every use of 5."])


def types(lang):
    py = lang == "Python"
    text, char, flag, collection, check = {
        "Python": ('str · "Tea"', "str · 'T' is a string of length one", "bool · True or False",
                   "A list such as [2, 4] keeps values in order. A dictionary connects keys to values, such as a drink name to its price.",
                   "Use type(price) to inspect a value or isinstance(price, float) to test its type. None represents a missing value, which is different from zero."),
        "C": ('char[] · "Tea" ends with a zero byte', "char · 'T' stored in a char variable", "bool · true or false with <stdbool.h> in C17",
              "An array such as int counts[] = {2, 4}; holds elements of one type. Its first element is counts[0].",
              "Read the declaration or inspect the expression in your editor. In C11 and later, _Generic can select an expression based on a type at compile time."),
        "C++": ('std::string · "Tea" with <string>', "char · 'T'", "bool · true or false",
                "A std::vector<int> holds an ordered sequence of integers and can grow. A std::map associates keys with values.",
                "Read the declaration or hover over a variable in your editor. decltype(price) names its declared type at compile time."),
        "Java": ('String · "Tea"', "char · 'T' is one UTF-16 code unit", "boolean · true or false",
                 "An int[] array holds a fixed number of integers. An ArrayList<Integer> can grow as you add items.",
                 "Read the declaration for primitive values such as int. On a non-null object, getClass().getSimpleName() reports its runtime class."),
    }[lang]
    code = {
        "Python": 'label = "Tea"\nprice = 2.5\navailable = True\nprint(label, price, available)\nprint(type(price).__name__)',
        "C": 'char label[] = "Tea";\ndouble price = 2.5;\nbool available = true;\nprintf("%s %.1f %d\\n", label, price, available);',
        "C++": 'std::string label = "Tea";\ndouble price = 2.5;\nbool available = true;\nstd::cout << label << " " << price << " " << std::boolalpha << available << "\\n";',
        "Java": 'String label = "Tea";\ndouble price = 2.5;\nboolean available = true;\nSystem.out.println(label + " " + price + " " + available);',
    }
    return dict(
        lead="A data type describes what a value represents and which operations make sense for it. A shop can add two prices, check whether tea is available and display a name. Each job needs a different kind of value.",
        blocks=[
            dict(heading=f"Common types in {lang}", table=[["Kind of value", "Type and example"], ["Whole number", "int · 12 items"],
                ["Decimal number", "float · 2.5" if py else "double · 2.5 or float · 2.5f"], ["Character", char], ["String", text], ["Boolean", flag]]),
            dict(heading="Why a number might be text", text='A postal code such as "007" needs both leading zeros. An integer would store only 7. Use text when the exact characters matter and a number when you want arithmetic.'),
            dict(heading="Static and dynamic typing",
                 text="Static typing checks which values a variable can hold before execution. Dynamic typing checks operations on values as the program runs. " +
                 ("Python is dynamically typed. A name can refer to an integer now and a string later. Each value still has a type." if py else
                  f"{lang} is statically typed. A variable declared as int cannot later hold a whole string.")),
            dict(heading="How to check a type", text=check),
            dict(heading="Group related values", text="A collection holds several values together. " + collection)],
        title="Describe a menu item", intro="Choose text for the label, a decimal number for the price and a yes-or-no value for availability.",
        code=program(lang, code[lang], {"C": "stdbool.h", "C++": "string"}.get(lang, "")),
        output={"Python": "Tea 2.5 True\nfloat", "C": "Tea 2.5 1"}.get(lang, "Tea 2.5 true"),
        explanation={"Python": "The second line shows the type name of price. True is a Boolean value. Putting quotes around it would create text.",
                     "C": "The format markers print a string, a number with one decimal place and an integer. The Boolean true becomes 1 when printed with %d.",
                     "C++": "std::boolalpha tells the output stream to display true or false in words. Without it the stream normally prints 1 or 0.",
                     "Java": "The first value is a String, so + joins the values as text. Java displays the Boolean as true."}[lang],
        review=["Should the number of cups be a decimal?", "Use an integer when counting whole cups. A measurement such as litres can include a fraction and may need a floating-point type."])


def conversions(lang):
    parse, widen, cast, stringify, invalid, limit = {
        "Python": ('int("12")', 'float("12.5")', "int(4.8)", "str(12)",
                   'int("12kg") and int("4.8") raise ValueError. Ask for a whole number again or catch ValueError. Use float for decimal text.',
                   "Python integers grow as needed within available memory. A float still has limited precision."),
        "Java": ('Integer.parseInt("12")', 'Double.parseDouble("12.5")', "(int) 4.8", "String.valueOf(12)",
                 'Integer.parseInt("12kg") throws NumberFormatException. Catch it and request valid digits.',
                 "Adding 1 to the largest int wraps to the smallest int. Use a wider long before the addition or use Math.addExact to detect overflow."),
        "C++": ('std::stoi("12")', 'std::stod("12.5")', "static_cast<int>(4.8)", "std::to_string(12)",
                'std::stoi("tea") throws std::invalid_argument. It can accept the 12 in "12kg". Check the returned position against the length and handle out-of-range values.',
                "Signed integer overflow has undefined behavior. Check the range before arithmetic or use a sufficiently wide type for the calculation."),
        "C": ('strtol("12", NULL, 10)', 'strtod("12.5", NULL)', "(int) 4.8", 'snprintf(buf, sizeof buf, "%d", 12)',
              'strtol can read just the 12 in "12kg". For user input, pass an end pointer, check that digits were read and that no unwanted characters remain. Reset errno first and check for ERANGE afterward.',
              "Signed integer overflow has undefined behavior. Check that a result fits before storing it in a smaller integer type."),
    }[lang]
    code = {
        "Python": 'length = int("12")\npieces = length / 2.5\nprint(pieces)\nprint(int(pieces))',
        "Java": 'int length = Integer.parseInt("12");\ndouble pieces = length / 2.5;\nSystem.out.println(pieces);\nSystem.out.println((int) pieces);',
        "C": 'long length = strtol("12", NULL, 10);\ndouble pieces = length / 2.5;\nprintf("%.1f\\n%d\\n", pieces, (int) pieces);',
        "C++": 'int length = std::stoi("12");\ndouble pieces = length / 2.5;\nstd::cout << pieces << "\\n" << static_cast<int>(pieces) << "\\n";',
    }
    return dict(
        lead="Type conversion changes a value from one type to another. A form might give you the text \"12\". To calculate how many pieces of ribbon you can cut, first turn those digits into a number.",
        blocks=[
            dict(heading="When conversion happens automatically",
                 text="An implicit conversion happens without a separate instruction. When you divide the integer 12 by 2.5, the calculation uses floating-point numbers. The original integer stays unchanged."),
            dict(heading="When you choose the conversion",
                 text="An explicit conversion is one you request. Parsing reads characters as a number. Casting asks for a particular type of value. " +
                 ("Python uses functions such as int and float for these conversions." if lang == "Python" else "A numeric cast alone cannot read digits from text."),
                 table=[["Goal", f"Expression in {lang}"], ["Text to integer", parse], ["Text to decimal", widen],
                        ["Drop the fraction", cast], ["Integer to text", stringify]]),
            dict(heading="Check the input", text=invalid + (" The formatting example assumes a writable array such as char buf[32]; and uses <stdio.h>. The parsing functions come from <stdlib.h>." if lang=="C" else "")),
            dict(heading="Precision and range", text="Precision is how closely a number can be represented. Many decimal fractions, including 0.1, are stored approximately. For exact whole cents, use integers. Overflow happens when a result exceeds the range of its type. " + limit),
            dict(heading="From text to complete pieces", flow=[["Parse", '"12" → 12'], ["Divide", "12 ÷ 2.5 = 4.8"], ["Keep whole pieces", "4"]])],
        title="Cut a ribbon into equal lengths", intro="Each piece needs 2.5 metres. How many complete pieces fit into 12 metres?",
        code=program(lang, code[lang], {"C":"stdlib.h", "C++":"string"}.get(lang,"")), output="4.8\n4",
        explanation="The first line shows the quotient. Converting this in-range value to an integer drops the fraction toward zero. Rounding to 5 would promise more ribbon than you have.",
        review=["What happens to −3.9 when converted to an integer?", "It becomes −3. Dropping the fraction moves toward zero. Rounding down would give −4."])


def scope(lang):
    visibility, mutable, copy, swap, outer, body, output = {
        "Python": (
            "A name defined at the top of a module is global to that module. A function can read it. An assignment inside the function normally creates a local name. Prefer passing a value and returning the result to changing a global.",
            "Lists can change in place. Strings and integers are immutable. Adding a character creates a new string, even if you reuse the same name.",
            "With a list, alias = scores gives the same list two names. scores.copy() creates a separate outer list.",
            "a, b = b, a reads both old values before assigning either new one.", "",
            "bonus = 2\n\ndef award(scores):\n    updated = scores.copy()\n    updated[0] += bonus\n    return updated\n\nscores = [5, 8]\nresult = award(scores)\nprint(scores[0], result[0])", "5 7"),
        "Java": (
            "Java has no free-standing global variables. A static field belongs to a class. A local variable declared inside a method or block is visible only within its scope.",
            "An array can change in place. A String is immutable. A final array variable must keep the same reference, but its elements can still change.",
            "int[] alias = scores; shares the array. scores.clone() makes a new array.",
            "Save the first value with int temp = a; then use a = b; and b = temp;.",
            "static final int BONUS = 2;\n", "int[] scores = {5, 8};\nint[] updated = scores.clone();\nupdated[0] += BONUS;\nSystem.out.println(scores[0] + \" \" + updated[0]);", "5 7"),
        "C++": (
            "A variable declared outside functions at global scope can be visible to several functions. A variable declared in a block is local to that block. A local name can hide an outer name.",
            "A vector lets you edit its elements. A const vector prevents edits through that variable.",
            "auto updated = scores; copies a vector of integers. auto& alias = scores; gives the same vector another name.",
            "Use std::swap(a, b) from <utility> to exchange two values.",
            "const int BONUS = 2;\n", 'std::vector<int> scores = {5, 8};\nauto updated = scores;\nupdated[0] += BONUS;\nstd::cout << scores[0] << " " << updated[0] << "\\n";', "5 7"),
        "C": (
            "A name declared outside functions has file scope and is often called global. A variable declared inside a block is local to that block. A local declaration can hide a global name.",
            "An ordinary integer array lets you edit its elements. A const int array protects them from assignment. Never try to modify a string literal.",
            "int *alias = scores; stores the address of the first element. Writing through alias changes scores. To keep a separate array, copy the elements.",
            "Use int temp = a; then a = b; and b = temp;.",
            "const int BONUS = 2;\n", 'int scores[] = {5, 8};\nint updated[] = {scores[0], scores[1]};\nupdated[0] += BONUS;\nprintf("%d %d\\n", scores[0], updated[0]);', "5 7")
    }[lang]
    return dict(
        lead="Scope tells you where a name can be used. Mutability tells you whether the value itself can change. These questions matter when one part of a program edits data that another part still needs.",
        blocks=[
            dict(heading="Local and global names", text=visibility),
            dict(heading="Changing a value or replacing it", text="Editing an existing object is called mutation. Assigning a new value to a name is a separate operation. " + mutable),
            dict(heading="Does assignment make a copy?", text=copy,
                 flow=[["Original", "5, 8"], ["Copy", "5, 8"], ["Edit the copy", "7, 8"]]),
            dict(heading="Swap without losing a value", text="Suppose a holds 5 and b holds 8. If you assign b to a and then a to b, both end up as 8. " + swap)],
        title="Keep the original scores", intro="Award two bonus points to the first score. Keep the original for comparison.",
        code=program(lang,body,"vector" if lang=="C++" else "",outer),output=output,
        explanation="The bonus is defined outside " + ("award" if lang=="Python" else "main") +
        ". The local name updated holds the copy. Index 0 selects its first score. The original stays at 5 while the copy rises to 7.",
        review=["Does a local name guarantee a private copy?", "No. A local name can still refer to shared data. Check what the assignment copies before editing the data."])


def enrich(row):
    slug = row["slug"]
    row["title"] = TITLES[slug]
    make = dict(zip(TITLES, (variables, types, conversions, scope), strict=True))[slug]
    pages = {lang: make(lang) for lang in ("Python", "C", "C++", "Java")}
    row["content"].update(readings=pages, theory=pages["Python"]["lead"])


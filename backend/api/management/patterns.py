"""One-based pattern rules shared by the four code renderers."""
from .variables import program

SHAPES = {
    "square": ("Square", "Every row has n stars. Both loops run n times. No padding is needed."),
    "right": ("Right Triangle", "Start at the left edge. Row r has r stars, so the inner loop grows by one each time."),
    "inverted": ("Inverted Triangle", "The first row has n stars. Subtract one per row to get n − r + 1 stars and no leading spaces."),
    "pyramid": ("Pyramid", "Start row r with n − r spaces and print 2r − 1 stars. Removing a space and adding two stars keeps the centre fixed."),
    "inverse": ("Inverted Pyramid", "Reverse the height. Row r starts with r − 1 spaces, followed by 2(n − r) + 1 stars."),
    "diamond": ("Diamond", "Combine two pyramids. Use height h = r up to row n, then h = 2n − r. Print n − h spaces and 2h − 1 stars. There are 2n − 1 rows because the centre appears once."),
    "border": ("Hollow Square", "Visit all n columns. Fill the top and bottom completely. On other rows print only the two edges and keep the interior spaces."),
    "tent": ("Hollow Pyramid", "Use n − r leading spaces. Of the next 2r − 1 columns, fill just the first and last, except on the base where every column is filled. The tip has one star."),
    "butterfly": ("Butterfly", "Mirror the height from 1 up to n and back to 1. Each row has h stars, 2(n − h) spaces and h more stars. The width stays 2n."),
}
SYMBOLS = {
    "numbers": ("Number Triangle", "On row r, let column c go from 1 through r. Print c and use one separating space between numbers."),
    "repeat": ("Repeated Number Triangle", "Print the row number r in all r columns. The column changes but the printed value stays fixed. Separate entries with one space."),
    "floyd": ("Floyd's Triangle", "Keep one counter outside both loops. Print r consecutive values separated by spaces. Row r begins at 1 + r(r − 1)/2 because the previous rows used that many values minus one."),
    "binary": ("Binary Triangle", "Print r adjacent bits. Start with 1 at (1, 1). Every move right or down changes parity. Print 1 when r + c is even."),
    "letters": ("Alphabet Triangle", "Print r letters without gaps. Use c − 1 as the alphabet index, so each row restarts at A."),
    "same": ("Repeated Alphabet Triangle", "Look up the letter at index r − 1 and print it r times without gaps. The third row is CCC."),
    "mirror": ("Palindromic Number Pyramid", "Indent by n − r spaces. Use 2r − 1 columns. Count from 1 to r and back to 1 without printing the peak twice. Keep n at most 9 so digits occupy one column."),
    "pascal": ("Pascal's Triangle", "Print r values separated by one space, with no left padding. The edges are 1. Each interior entry sums the two above. In one row, multiply entry c by (r − c) and divide by c to obtain the next entry."),
    "continuous": ("Continuous Alphabet Triangle", "Print r letters side by side. Move the alphabet index forward after every letter and never restart it. Six rows use 21 letters. Seven would need 28, so stop at six."),
}


def code(key, lang):
    py = lang == "Python"
    java = lang == "Java"
    numeric = key in ("numbers", "repeat", "floyd", "binary", "mirror", "pascal")
    lines = []
    def emit(depth, line):
        lines.append("    " * depth + line)

    def assign(depth, name, value):
        emit(depth, ("" if py else "int ") + name + " = " + value + ("" if py else ";"))

    def loop(depth, var, limit):
        emit(depth, f"for {var} in range(1, {limit} + 1):" if py else
             f"for (int {var} = 1; {var} <= {limit}; {var}++) {{")

    def out(depth, expr, num=False):
        if py:
            emit(depth, "line += " + (f"str({expr})" if num else expr))
        elif java:
            emit(depth, f"System.out.print({expr});")
        elif lang == "C":
            emit(depth, f'printf("%d", {expr});' if num else f"putchar({expr});")
        else:
            emit(depth, f"std::cout << ({expr});")

    def choose(test, yes, no):
        return f"({yes} if {test} else {no})" if py else f"({test} ? {yes} : {no})"

    assign(0, "n", "4")
    if key in ("letters", "same", "continuous"):
        emit(0, ("alphabet = " if py else "String alphabet = " if java else "const char alphabet[] = ") +
             '"ABCDEFGHIJKLMNOPQRSTUVWXYZ"' + ("" if py else ";"))
    if key in ("continuous", "floyd"):
        assign(0, "value", "0" if key == "continuous" else "1")
    mirrored = key in ("diamond", "butterfly")
    loop(0, "r", "2 * n - 1" if mirrored else "n")
    if py:
        emit(1, 'line = ""')
    if mirrored:
        assign(1, "h", choose("r <= n", "r", "2 * n - r"))
    if key == "pascal":
        assign(1, "value", "1")
    pad = {"diamond":"n - h", "pyramid":"n - r", "inverse":"r - 1", "tent":"n - r", "mirror":"n - r"}.get(key)
    if pad:
        loop(1, "s", pad)
        out(2, "' '")
        if not py:
            emit(1, "}")
    width = {"square":"n", "inverted":"n - r + 1", "pyramid":"2 * r - 1", "inverse":"2 * (n - r) + 1",
             "diamond":"2 * h - 1", "border":"n", "tent":"2 * r - 1", "butterfly":"2 * n", "mirror":"2 * r - 1"}.get(key, "r")
    loop(1, "c", width)
    if key in ("numbers", "repeat", "floyd", "pascal"):
        emit(2, "if c > 1:" if py else "if (c > 1) {")
        out(3, "' '")
        if not py:
            emit(2, "}")
    tests = {"border":"r == 1 or r == n or c == 1 or c == n", "tent":"r == n or c == 1 or c == 2 * r - 1",
             "butterfly":"c <= h or c > 2 * n - h"}
    if key in tests:
        test = tests[key] if py else tests[key].replace(" or ", " || ")
        cell = choose(test, "'*'", "' '")
    elif key in ("letters", "same", "continuous"):
        index = {"letters":"c - 1","same":"r - 1","continuous":"value"}[key]
        cell = f"alphabet.charAt({index})" if java else f"alphabet[{index}]"
    else:
        cell = {"numbers":"c","repeat":"r","floyd":"value","pascal":"value","binary":"(r + c + 1) % 2",
                "mirror":choose("c <= r", "c", "2 * r - c")}.get(key, "'*'")
    out(2, cell, numeric)
    if key in ("floyd", "continuous"):
        emit(2, "value += 1" if py else "value++;")
    if key == "pascal":
        emit(2, "value = value * (r - c) // c" if py else "value = value * (r - c) / c;")
    if not py:
        emit(1, "}")
    emit(1, {"Python":"print(line)", "C":"putchar('\\n');", "C++":"std::cout << '\\n';", "Java":"System.out.println();"}[lang])
    if not py:
        emit(0, "}")
    return program(lang, "\n".join(lines))


def reading(lang, shapes, outputs):
    rules = SHAPES if shapes else SYMBOLS
    cases = [dict(key=k, title=name, intro=logic, code=code(k, lang), output=outputs[k],
                  explanation="The program uses n = 4. Try n = 1 first, then compare the first, middle and last rows with your prediction.")
             for k, (name, logic) in rules.items()]
    return dict(
        lead=("A shape is a set of rows. The outer loop chooses the row. The inner loop decides what goes in each column, including blank spaces." if shapes else
              "Keep the triangle of cells and change the rule for its values. A value can depend on the row, the column or how many cells you have already filled."),
        blocks=[dict(heading="Derive one row before writing the loop",
                     text=("Number rows and columns from 1. First count the spaces on the left. Next find the width of the shape on that row. Finally decide which columns should stay empty. Use spaces instead of tabs so the shape lines up." if shapes else
                           "Start with row 3. Does it read 1 2 3, 3 3 3 or 4 5 6? The first uses the column, the second uses the row and the third needs a counter that survives between rows.")),
                dict(heading="Where the line ends",
                     text={"Python":"Each row starts with an empty string. Append each cell and print the whole line once. The end of range is excluded.",
                           "Java":"System.out.print keeps cells on one line. Use println once after the inner loop.",
                           "C":"putchar writes one character. Use printf for integers and print a newline after the last column.",
                           "C++":"Write each cell with std::cout and add a newline only when the row is complete."}[lang])],
        cases=cases, explorer="patterns", **cases[0],
        review=(["How can you test a hollow shape?", "Check the tip, edges and base separately. At size one the first and last positions coincide. Print that cell only once."] if shapes else
                ["What decides whether a counter resets?", "A row-based value starts again on each row. A continuous sequence needs its counter initialized before the outer loop."]))

"""Reading blocks and equivalent implementations for the introductory chapter."""

READINGS = {
    "programs-and-languages": dict(
        lead="Programming means writing instructions that tell a computer what to do. When you tap 4 + 3 on a calculator and press equals, a program follows those instructions to display 7.",
        blocks=[
            dict(heading="How a calculator gets its answer",
                 flow=[["Input", "4 and 3"], ["Process", "Add the numbers"], ["Output", "7"]],
                 text="The numbers are data. The instruction tells the computer what to do with them. Keep the numbers and change the instruction to multiply. What will the display show?"),
            dict(heading="What is a programming language?",
                 text="A program is a set of instructions. A programming language gives you words, symbols and rules for writing them. Those rules are called syntax. Two languages can express the same idea with different syntax.",
                 table=[["Form", "How it expresses an instruction"],
                        ["High-level language", "You can write 4 + 3 in Python, Java, C or C++."],
                        ["Assembly", "A short name such as ADD stands for a processor instruction."],
                        ["Machine code", "The processor executes instructions encoded as bits, the zeros and ones inside a computer."]]),
        ],
        title="Display a greeting",
        intro="A program can also display text. Switch languages to see how each one asks the computer to show the same message.",
        explanation="The quotation marks tell the language where the text starts and ends. Only the words inside them appear on screen. Change Hello World to your name and predict the new output.",
        review=["What changes when you replace addition with multiplication?", "The input stays the same. The new instruction gives 4 × 3 = 12."]),
    "translation-and-execution": dict(
        lead="Source code is the text you write. Translation turns it into instructions another program or the processor can understand. Execution is when those instructions actually run.",
        blocks=[
            dict(heading="Two jobs behind the Run button",
                 text="A compiler translates code into another form. An interpreter reads instructions and carries them out. A language can use both tools.",
                 table=[["Language", "A common route from code to output"],
                        ["C and C++", "A compiler translates the program into machine code. A linker joins it with the other code it needs to run."],
                        ["Java", "A compiler creates bytecode, instructions for the Java virtual machine. The virtual machine can translate frequently used parts into machine code as it runs."]]),
            dict(heading="What happens in Python?",
                 text="CPython, the standard Python implementation, first checks the syntax of your file. It then creates bytecode and interprets those instructions.",
                 flow=[["Write", "Python source"], ["Compile", "Bytecode"], ["Execute", "Display the result"]]),
        ],
        title="Print a name and age",
        intro="Follow the value of name from the first assignment to the line that displays it.",
        explanation="The program stores Mira under the name “name”. The output line uses that value, a space and the number 18. Change the stored name once and the output changes too.",
        review=["What if you leave out the closing quote in Python?", "Python cannot tell where the text ends. It reports a syntax error before it executes the file, even if an earlier line was valid."]),
    "algorithms-and-flowcharts": dict(
        lead="An algorithm is a set of clear steps that finishes with a result. A flowchart draws the steps and uses arrows to show which one comes next.",
        blocks=[
            dict(heading="How much floor do you need to cover?",
                 text="Imagine buying tiles for a rectangular room. Measure both sides in metres. The floor contains one row of square metres for each metre of height.",
                 flow=[["Measure", "4 m by 3 m"], ["Multiply", "4 × 3"], ["Area", "12 m²"]]),
            dict(heading="Add a decision",
                 text="A rectangle in a flowchart represents work. A diamond asks a question. Before calculating the area, check that both measurements are positive.",
                 decision=["Both sides greater than zero?", "Multiply the sides and display the area.", "Ask for new measurements."]),
        ],
        title="Calculate the area",
        intro="Take the Yes path with two valid measurements. The example assumes you have already checked them.",
        explanation="The names width and height hold the measurements. The * symbol multiplies them. The program stores the product in area and prints the number of square metres.",
        review=["Which path should a room with a width of zero follow?", "Follow No and measure again. Multiplying straight away would give zero and hide the invalid measurement."]),
    "sequence-selection-and-iteration": dict(
        lead="Control flow is the order in which a program runs its instructions. It lets a program follow a sequence, make a choice and repeat a step.",
        blocks=[
            dict(heading="Count only the money coming in",
                 text="Your account shows three changes. You received 3, spent 1 and received 5. To find how much you received, skip the payment.",
                 table=[["Pattern", "What the program does"],
                        ["Sequence", "Start the total at zero, process the changes, then print the total."],
                        ["Iteration", "Use a loop to visit each change once."],
                        ["Selection", "Use an if statement to add a change only when it is greater than zero."]]),
            dict(heading="Follow the running total",
                 flow=[["Add 3", "0 + 3 = 3"], ["Skip −1", "Still 3"], ["Add 5", "3 + 5 = 8"]]),
        ],
        title="Sum the positive changes",
        intro="Look for the two lines outside the loop. One sets up the total and the other displays the answer.",
        explanation="Each pass gives x the next value. When x is positive, total += x adds it to the current total. The print instruction runs once after the loop ends.",
        review=["Why set total to zero before the loop?", "Setting it to zero on every pass would erase the previous deposits. Only the last deposit of 5 would remain."]),
}


def reading(slug, output):
    page = READINGS[slug]
    setup, c, cpp, java = {
        "programs-and-languages": ("", 'puts("Hello World");', 'std::cout << "Hello World";', 'System.out.println("Hello World");'),
        "translation-and-execution": (
            'const char *name = "Mira";', 'printf("%s %d\\n", name, 18);',
            'std::cout << name << " " << 18;', 'System.out.println(name + " " + 18);'),
        "algorithms-and-flowcharts": (
            "int width = 4;\nint height = 3;\nint area = width * height;",
            'printf("%d\\n", area);', "std::cout << area;", "System.out.println(area);"),
        "sequence-selection-and-iteration": (
            "int changes[] = {3, -1, 5};\nint total = 0;\nfor (int i = 0; i < 3; i++) {\n    int x = changes[i];\n    if (x > 0) {\n        total += x;\n    }\n}",
            'printf("%d\\n", total);', "std::cout << total;", "System.out.println(total);"),
    }[slug]

    def body(last, indent="    ", prefix=setup):
        return "\n".join(indent + line for line in (prefix + "\n" + last).strip().splitlines())

    java_setup = setup.replace("const char *", "String ").replace("int changes[]", "int[] changes")
    return dict(reading=page, theory="\n".join([page["lead"]] + [b["text"] for b in page["blocks"] if "text" in b]),
                translations={
                    "C": "#include <stdio.h>\n\nint main(void) {\n" + body(c) + "\n    return 0;\n}",
                    "C++": "#include <iostream>\n\nint main() {\n" + body(cpp[:-1] + ' << "\\n";') + "\n}",
                    "Java": "class Main {\n    public static void main(String[] args) {\n" + body(java, "        ", java_setup) + "\n    }\n}",
                    "output": output,
                })

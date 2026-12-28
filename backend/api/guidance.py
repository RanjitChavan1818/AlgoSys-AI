"""Review notes for the practice bank, keyed by stable patterns in the authored solutions."""

HINTS = [
    ("gcd", "Replace the larger input by the remainder until the second argument reaches zero."),
    ("math.isqrt", "Include the integer square root. A composite has at least one divisor at or below it."),
    ("math.factorial", "Multiply the factors from one through n. Start a product at one."),
    ("str(n)[::-1]", "Reverse the character sequence first. Only convert back to an integer if leading zeros should disappear."),
    ("bit_length", "Locate the highest set bit. The number of binary digits of positive n equals floor(log₂ n) + 1."),
    ("1<<", "One shifted left by k is the power of two whose only set bit has index k."),
    ("n%10", "Read the units digit with remainder by ten. Floor division by ten discards that digit."),
    ("dp[", "Write down the cost for amount zero first. Each possible last coin leaves a smaller solved amount."),
    ("seen", "Remember earlier positions by value. Look for the missing complement before recording this position."),
    ("[::-1]", "A negative unit stride visits the last item first. Check whether the middle item must be shared."),
    ("abs(n-1-r)", "Measure distance from the central row. The same distance above and below must yield the same width."),
    ("range(n,0,-1)", "Count down with a negative step and an excluded stop of zero."),
    ("**", "Separate the base and exponent. In Python ** raises to a power and ^ combines bits."),
    ("//", "Use integer floor division to count complete groups. Work out what should happen to any remainder."),
    ("%", "Group values by remainder. A remainder of zero means one number divides the other exactly."),
    ("def f(", "Write the smallest case first. Each recursive branch must bring its argument closer to that case."),
    ("set(", "Use a set when repeated values should count only once. Decide whether you must restore an ordering."),
    ("max(", "Keep the best real candidate seen so far. Compare the current candidate with it before moving on."),
    ("min(", "Track the smallest valid candidate. A tie needs special handling only if positions matter."),
    ("range(1,n+1)", "Python excludes the stop argument. Use n+1 when the sequence must include n."),
    ("range(n)", "Start at zero and trace the final iteration at n−1 before writing the loop."),
    ("str(n)", "Treat the decimal representation as a sequence of characters. Convert individual digits for arithmetic."),
    ("print(f", "Keep values numeric until the last step. Use a format specifier inside an f-string for the required layout."),
]


def hint(code, chapter):
    for token,note in HINTS:
        if token in code:
            return note
    return [
        "Name the intermediate quantity first and display only the requested value.",
        "Separate the input type from the output type. Decide whether fractional information must be retained.",
        "Write the operands in binary, starting with bit zero on the right. Mark exactly the bits that change.",
        "Sketch the exact output with spaces and line breaks before choosing print arguments.",
        "Write one example on each side of the boundary and one exactly at it. Check comparisons in order.",
        "Record the state before the first iteration and after each update on a small input.",
        "Decide what the caller needs back. Return that value from the helper, then print it in the caller.",
        "Try the smallest legal value by hand and check the mathematical definition before using a shortcut.",
        "Number the rows from zero and derive separate formulas for leading spaces and visible symbols.",
        "Write a direct answer for the smallest input. Pass a strictly smaller argument to the recursive call.",
        "Choose one operation to count and add the number of times it occurs on each pass.",
        "Count live cells at the busiest instant, keeping input and extra allocations separate.",
        "Use a small example to identify what can be reused instead of starting the calculation again.",
        "Find the smallest failing input. Compare expected and actual values at the first line where they differ.",
    ][chapter-1]


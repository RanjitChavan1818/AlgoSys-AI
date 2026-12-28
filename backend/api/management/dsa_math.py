"""Reviewed math readings and examples. Each example is a standalone program."""
from .variables import program


CHAPTER = "mathematics"
DESCRIPTION = "Use divisors, modular powers, bits and counting formulas to avoid unnecessary work."
LANGUAGES = ("Python", "C", "C++", "Java")


def demo(lang, python, body, *, wide=False, headers=""):
    """Expand a shared integer example into a complete program for the selected language."""
    if lang == "Python":
        return python
    kind = "long" if lang == "Java" else "long long"
    lines = []
    for line in body.splitlines():
        if line.lstrip().startswith("OUT "):
            value = line.strip()[4:]
            write = {"Java": f"System.out.println({value});",
                     "C++": f'std::cout << ({value}) << "\\n";',
                     "C": f'printf("%lld\\n", (long long)({value}));' if wide else f'printf("%d\\n", {value});'}
            line = line[:len(line)-len(line.lstrip())] + write[lang]
        lines.append(line.replace("WIDE", kind))
    return program(lang, "\n".join(lines), headers if lang != "Java" else "")


def number(lang):
    divisors = demo(lang, """n = 36
d = 1
while d <= n // d:
    if n % d == 0:
        print(d)
        if d != n // d:
            print(n // d)
    d += 1""", """int n = 36;
for (int d = 1; d <= n / d; d++) {
    if (n % d == 0) {
        OUT d
        if (d != n / d) {
            OUT n / d
        }
    }
}""")
    prime = demo(lang, """n = 97
prime = int(n >= 2)
d = 2
while d <= n // d:
    if n % d == 0:
        prime = 0
        break
    d += 1
print(prime)""", """int n = 97;
int prime = n >= 2 ? 1 : 0;
for (int d = 2; d <= n / d; d++) {
    if (n % d == 0) {
        prime = 0;
        break;
    }
}
OUT prime""")
    factors = demo(lang, """n = 84
d = 2
while d <= n // d:
    while n % d == 0:
        print(d)
        n //= d
    d += 1
if n > 1:
    print(n)""", """int n = 84;
for (int d = 2; d <= n / d; d++) {
    while (n % d == 0) {
        OUT d
        n /= d;
    }
}
if (n > 1) {
    OUT n
}""")
    sieve = demo(lang, """n = 20
crossed = [False] * (n + 1)
p = 2
while p * p <= n:
    if not crossed[p]:
        for j in range(p * p, n + 1, p):
            crossed[j] = True
    p += 1
for i in range(2, n + 1):
    if not crossed[i]:
        print(i)""", "int n = 20;\n" + ("boolean[] crossed = new boolean[n + 1];" if lang == "Java" else "int crossed[21] = {0};") +
    """
for (int p = 2; p <= n / p; p++) {
    if (crossed[p] == 0) {
        for (int j = p * p; j <= n; j += p)
            crossed[j] = 1;
    }
}
for (int i = 2; i <= n; i++) {
    if (crossed[i] == 0) {
        OUT i
    }
}""".replace(" == 0", " == false" if lang == "Java" else " == 0").replace("= 1;", "= true;" if lang == "Java" else "= 1;"))
    digits = demo(lang, """n = 12321
x, count, rev = n, 0, 0
while x > 0:
    rev = rev * 10 + x % 10
    count += 1
    x //= 10
print(max(1, count))
print(int(n == rev))""", """int n = 12321, x = n, count = 0;
WIDE rev = 0;
while (x > 0) {
    rev = rev * 10 + x % 10;
    count++;
    x /= 10;
}
OUT count == 0 ? 1 : count
OUT n == rev ? 1 : 0""")
    gcd = demo(lang, """a, b = 48, 18
x, y = a, b
while y:
    x, y = y, x % y
print(x)
print(0 if x == 0 else a // x * b)""", """int a = 48, b = 18, x = a, y = b;
while (y != 0) {
    int remainder = x % y;
    x = y;
    y = remainder;
}
OUT x
OUT x == 0 ? 0 : a / x * b""")
    return dict(
        lead="Number theory studies whole numbers and divisibility. In an interview, start by asking whether you need one answer or many. Testing one number and finding every prime up to a limit call for different algorithms.",
        blocks=[
            dict(heading="Find factors in pairs", formula=r"d\mid n\quad\Longrightarrow\quad n=d\cdot(n/d),\qquad d\le\sqrt n\ \text{for the smaller factor}",
                 text="A positive divisor divides n with no remainder. For 36, the pairs are (1,36), (2,18), (3,12), (4,9) and (6,6). If both factors exceeded the square root, their product would exceed n. Stop at the square root and emit 6 just once. This prints pairs, not sorted order. Use positive n. Zero has infinitely many nonzero divisors.",
                 snippet=divisors, output="1\n36\n2\n18\n3\n12\n4\n9\n6"),
            dict(heading="Is 97 prime?", text="A prime is an integer above 1 with exactly two positive divisors. Try 2 through 9. None divides 97, so the result is 1 for prime. For 49 the test must include 7. Compare the candidate to the integer quotient n divided by d to avoid overflow from squaring d.",
                 snippet=prime, output="1"),
            dict(heading="Break a number into primes", text="Repeatedly divide out each factor before moving on. A composite candidate cannot survive after its smaller prime factors are gone. Once the candidate exceeds the square root of the remaining number, any remainder above 1 is prime. The number 1 has no prime factors.",
                 flow=[["Divide by 2 twice", "84 → 42 → 21"], ["Divide by 3", "21 → 7"], ["Remaining prime", "7"]],
                 snippet=factors, output="2\n2\n3\n7"),
            dict(heading="One sieve for many prime queries", text="To answer thousands of primality queries up to N, mark multiples of each surviving prime. Start at p² because smaller multiples have a smaller prime factor. For 20, cross out 4, 6, 8 and the other even composites, then 9 and 15. Exclude 0 and 1. After building the sieve each lookup costs O(1).",
                 lab="sieve", snippet=sieve, output="2\n3\n5\n7\n11\n13\n17\n19"),
            dict(heading="Count digits and test a palindrome", text="A palindrome reads the same in both directions. For a nonnegative integer, take the last digit with % 10 and remove it by integer division by 10. Append each digit to a reversed number. For 120 the reverse is 21, so it fails. Zero has one digit and passes. Treat negative inputs as non-palindromes. Use a wider type for the reverse or compare the two halves if it might overflow.",
                 snippet=digits, output="5\n1"),
            dict(heading="GCD for tiling, LCM for schedules",
                 text="The greatest common divisor is the largest square tile side that covers a rectangle exactly. The least common multiple is the first shared positive time for two repeating events. A divisor shared by a and b also divides a − qb, and the converse holds. Euclid keeps the same common divisors while the remainder shrinks.",
                 formula=r"\gcd(a,b)=\gcd(b,a\bmod b),\qquad \mathrm{lcm}(a,b)=\frac{a}{\gcd(a,b)}\,b", lab="euclid"),
            dict(heading="What does each method cost?", text="Assume each integer operation fits one machine word. Space excludes printed results. Storing the divisors instead costs one slot per result.",
                 table=[["Method", "Time", "Extra space"], ["Divisors, prime test, factorization", "O(√n) worst case", "O(1)"],
                        ["Sieve through N", "O(N log log N)", "O(N)"], ["Count or reverse D digits", "O(D)", "O(1)"],
                        ["Euclid, positive inputs", "O(1 + log min(a,b))", "O(1)"]])],
        title="Tile a 48 by 18 floor", intro="Find the largest tile side, then the first common multiple of the two dimensions.",
        code=gcd, output="6\n144", explanation="The remainders are 12, 6 and 0. The last nonzero divisor is 6. Divide 48 by 6 before multiplying by 18 to reduce overflow risk. The result still needs to fit. This code accepts nonnegative values and uses 0 for both results when both inputs are zero.",
        review=["Why can the sieve stop after the square root?", "Every composite at most N has a prime divisor at most √N. Its multiples have already been marked."])


def modular(lang):
    py = lang == "Python"
    normalize = demo(lang, """m = 7
a, b = 3, 5
print((a + b) % m)
print((a - b) % m)
print((a * b) % m)""", """int m = 7, a = 3, b = 5;
OUT (a + b) % m
int r = (a - b) % m;
OUT r < 0 ? r + m : r
OUT (a * b) % m""")
    power = demo(lang, """base, exponent, m = 3, 13, 17
answer = 1 % m
base %= m
while exponent:
    if exponent % 2:
        answer = answer * base % m
    exponent //= 2
    if exponent:
        base = base * base % m
print(answer)""", """WIDE base = 3, exponent = 13, m = 17;
WIDE answer = 1 % m;
base %= m;
if (base < 0) base += m;
while (exponent > 0) {
    if (exponent % 2 == 1)
        answer = answer * base % m;
    exponent /= 2;
    if (exponent > 0)
        base = base * base % m;
}
OUT answer""", wide=True)
    return dict(
        lead="Modulo keeps the remainder after division. Use it to wrap an array index, track the last digit of a power or count paths when the exact answer is too large to print. Here m is always positive.",
        blocks=[
            dict(heading="Reduce as you go", formula=r"(a\circ b)\bmod m=((a\bmod m)\circ(b\bmod m))\bmod m,\quad \circ\in\{+,-,\times\}",
                 text="Removing a multiple of m changes a sum, difference or product by a multiple of m. With m = 7, 3 + 5 leaves 1, 3 − 5 represents 5, and 3 × 5 leaves 1. " +
                 ("Python gives -2 % 7 = 5 for a positive modulus." if py else f"{lang} gives -2 % 7 = -2. Add m only when the remainder is negative to get 5."),
                 snippet=normalize, output="1\n5\n1"),
            dict(heading="Why 1,000,000,007?", formula=r"M=10^9+7,\qquad (M-1)^2=1\,000\,000\,012\,000\,000\,036",
                 text="Many contests specify this large prime so answers have a fixed size. Every nonzero residue has a multiplicative inverse, which helps with division in counting problems. Ordinary integer division after reducing can give a wrong answer. Always use the modulus in the problem statement."),
            dict(heading="Avoid overflow before the remainder",
                 text="The multiplication happens before %. Two residues below this prime can overflow a signed 32-bit integer. Their product fits a signed 64-bit integer. " +
                 {"Python":"Python integers grow, but time and memory grow with their digit count. Use pow(base, exponent, m) for real submissions.",
                  "C":"Use long long operands before multiplying. Signed overflow is undefined in C.",
                  "C++":"Use long long operands before multiplying. Signed overflow is undefined in C++.",
                  "Java":"Use long operands before multiplying. An int product can wrap before it reaches a long variable."}[lang] +
                 " For a much larger modulus use a type that fits the full product or a safe modular multiplication routine."),
            dict(heading="Build a power by squaring", formula=r"a^{2k}=(a^k)^2,\qquad a^{2k+1}=a(a^k)^2",
                 text="A loop starting at 1 can multiply by 3 thirteen times. Instead, write 13 as 8 + 4 + 1. Repeated squaring builds powers of 3 for exponents 1, 2, 4 and 8. Multiply only the selected powers. The same steps compute an ordinary power if you omit the reductions and the values fit.",
                 table=[["Method", "Multiplications for 3¹³", "For positive e"], ["Repeated multiplication from 1", "13", "O(e)"], ["Binary, skipping the last square", "3 squares + 3 products", "O(1 + log e)"]]),
            dict(heading="Follow 3¹³ modulo 17", text="When e is odd, move one copy of the base into the answer. Halve e using integer division and square the base for the next round. The answer times the remaining power always represents the same residue.",
                 lab="power")],
        title="Compute a power without building it first", intro="Use a nonnegative exponent and a positive modulus. The initial 1 % m also handles exponent zero and modulus one.",
        code=power, output="12", explanation="The four exponents are 13, 6, 3 and 1. The running answer becomes 3, 3, 5 and 12. Iteration uses O(1) extra words when reduced products fit. Arbitrary-size integers make the cost of multiplication depend on bit length.",
        review=["Why does reducing only at the end fail for large inputs?", "The exact power may exceed the available range long before the last step. Reducing after each operation bounds the stored residues. The intermediate product still needs room."])


def bits(lang):
    java = lang == "Java"
    word = "int" if java else "unsigned int"
    mask = "1 << k" if lang in ("Python", "Java") else "1u << k"
    operations = demo(lang, """x, k = 10, 2
mask = 1 << k
print(x & 1)
print((x >> k) & 1)
print(x | mask)
print(x & ~mask)
print(x ^ mask)
print(int(x > 0 and (x & (x - 1)) == 0))""",
                      f"{word} x = 10, k = 2, mask = {mask};\n" +
                      """OUT x & 1
OUT (x >> k) & 1
OUT x | mask
OUT x & ~mask
OUT x ^ mask
OUT x > 0 && (x & (x - 1)) == 0 ? 1 : 0""", wide=True)
    count = demo(lang, """x, count = 44, 0
while x:
    x &= x - 1
    count += 1
print(count)""", word + """ x = 44;
int count = 0;
while (x != 0) {
    x &= x - 1;
    count++;
}
OUT count""")
    unique = demo(lang, """answer = 0
for value in [4, 1, 4, 7, 1]:
    answer ^= value
print(answer)""", ("int[] values" if java else "int values[]") + """ = {4, 1, 4, 7, 1};
int answer = 0;
for (int i = 0; i < 5; i++)
    answer ^= values[i];
OUT answer""")
    return dict(
        lead="A bit is a 0 or 1. Read bit positions from right to left, starting at zero. A single integer can store several yes-or-no flags, such as which items belong to a subset.",
        blocks=[
            dict(heading="Read and combine bits", formula=r"1010_2=1\cdot 2^3+1\cdot 2^1=10",
                 text="AND keeps shared ones. OR keeps a one from either side. XOR marks positions that differ. NOT flips every bit within the chosen width. Octal groups three bits per digit and hexadecimal groups four, so 0001 1111 is hex 1F or decimal 31.",
                 lab="bits"),
            dict(heading="Shifts and signed values", text="For nonnegative values, shifting left by k multiplies by 2ᵏ if the result fits. Right shift drops k low bits, like floor division by 2ᵏ. " +
                 {"Python":"Python integers have no fixed width. Right shift extends the sign and ~x equals −x−1. Use (~x) & 255 for an eight-bit result. Negative shift counts raise an error.",
                  "Java":"An int is 32 bits in two’s complement. >> copies the sign bit and >>> fills with zeros. Java masks int shift counts to five bits. Check that k is between 0 and 31. Use 1L for long masks.",
                  "C":"Use unsigned int for masks. Right shift fills with zeros and left shift discards bits beyond the width. Avoid signed overflow and right shifts of negative signed values. A negative count or a count at least the promoted width is undefined.",
                  "C++":"Use unsigned int for masks. Right shift fills with zeros and left shift discards high bits. C++20 signed right shift rounds toward negative infinity. A shift count outside zero through the promoted width minus one is undefined."}[lang]),
            dict(heading="Change one flag without disturbing the others",
                 text=f"Use mask = {mask}. For x = 10 (1010) and k = 2 the mask is 0100. Each row below starts again from 10.",
                 table=[["Task", "Expression", "Result"], ["Parity", "x & 1", "0 (even)"], ["Check bit k", "(x >> k) & 1", "0"],
                        ["Set", "x | mask", "1110 = 14"], ["Clear", "x & ~mask", "1010 = 10"], ["Toggle", "x ^ mask", "1110 = 14"],
                        ["Power of two", "x > 0 and (x & (x - 1)) == 0" if lang=="Python" else "x > 0 && (x & (x - 1)) == 0", "0 (false)"]],
                 snippet=operations, output="0\n0\n14\n10\n14\n0"),
            dict(heading="Count set bits with Brian Kernighan’s algorithm",
                 text="Subtracting one turns the lowest set bit off and fills the lower positions with ones. AND with the original clears exactly that one bit. A positive power of two has just one set bit, so one step produces zero. Check positivity because zero would also pass the bit test.",
                 lab="popcount"),
            dict(heading="How many iterations?", text="For 44 the values are 44 → 40 → 32 → 0. The loop takes one pass per set bit, O(s) time for s ones and O(1) extra words. Here x is nonnegative. In Python a negative integer has an unbounded sign extension, so mask to a fixed width first. These costs assume constant-time word operations.",
                 snippet=count, output="3")],
        title="Interview problem · Find the unpaired number", intro="Exactly one integer appears once. Every other integer occurs exactly twice. Find the single value without sorting or storing a frequency table.",
        code=unique, output="7", explanation="The running XOR is 0 → 4 → 5 → 1 → 6 → 7. Equal values cancel because x XOR x is zero, and XOR can be regrouped in any order. This takes O(n) time and O(1) extra words for fixed-width integers. Two unpaired numbers would give their XOR instead.",
        review=["What does a second toggle do?", "It restores the original bit. XOR with the same mask twice cancels the two changes."])


def formulas(lang):
    count = demo(lang, """n, r = 6, 2
ways = 1
for i in range(1, r + 1):
    ways = ways * (n - i + 1) // i
print(ways)""", """int n = 6, r = 2;
WIDE ways = 1;
for (int i = 1; i <= r; i++)
    ways = ways * (n - i + 1) / i;
OUT ways""", wide=True)
    ratio = "n // b + int(n % b != 0)" if lang=="Python" else "n / b + (n % b != 0 ? 1 : 0)"
    pairs = demo(lang, """n, b = 10, 4
print(n * (n - 1) // 2)
print(n // b + int(n % b != 0))
print(1 << n)""", f"""int n = 10, b = 4;
OUT n * (n - 1) / 2
OUT {ratio}
OUT 1 << n""")
    return dict(
        lead="Before writing a loop, ask what you are counting. A formula can replace repeated addition, predict a loop’s running time or show that a proposed search is too large.",
        blocks=[
            dict(heading="Sum the first n natural numbers", formula=r"\sum_{i=1}^{n}i=\frac{n(n+1)}{2},\qquad 1+2+3+4+5=15",
                 text="Pair the first and last terms. Each pair sums to n + 1. A loop that runs i times on pass i performs 15 operations over five passes. The formula evaluates the count in O(1) word operations."),
            dict(heading="Sum of squares", formula=r"\sum_{i=1}^{n}i^2=\frac{n(n+1)(2n+1)}{6},\qquad 1^2+2^2+3^2=14",
                 text="In a 3 × 3 grid there are 9 single cells, 4 squares of side two and 1 square of side three. The same formula counts all axis-aligned squares in an n × n grid."),
            dict(heading="Arithmetic progression · fixed difference", formula=r"a_n=a+(n-1)d,\qquad S_n=\frac{n(a+a_n)}{2}",
                 text="Start at a and add d each time. For 3, 7, 11, 15 the fourth term is 3 + 3 × 4 = 15 and the sum is 4 × 18 ÷ 2 = 36. Use this to sum evenly spaced indices without visiting them."),
            dict(heading="Geometric progression · fixed ratio", formula=r"a_n=ar^{n-1},\qquad S_n=a\frac{r^n-1}{r-1}\quad(r\ne1)",
                 text="Multiply by r each step. A full binary tree with four levels has 1, 2, 4 and 8 nodes per level. Its last level has 8 nodes and its total is 15. When r = 1 all terms are a, so the sum is na. Fibonacci numbers instead add the previous two terms, so their ratio is not fixed."),
            dict(heading="Factorials and ordered choices", formula=r"n!=1\cdot2\cdots n,\quad 0!=1,\qquad P(n,r)=\frac{n!}{(n-r)!}",
                 text="Four distinct jobs have 4! = 24 possible schedules. Filling just the first two slots gives 4 × 3 = 12 orders. Use permutations for rankings or ordered search states. The number of schedules grows too fast to enumerate for large n."),
            dict(heading="Combinations · ignore order", formula=r"\binom nr=\frac{n!}{r!(n-r)!},\qquad \binom62=\frac{6\cdot5}{2}=15",
                 text="Choose r distinct items from n with 0 ≤ r ≤ n. Each team occurs in r! orders, so divide that repetition out. For six candidates there are 15 two-person teams. Build the result one factor at a time. The intermediate counts are 6 and 15. Use the smaller of r and n − r for O(min(r,n−r)) steps. Products must still fit before division.",
                 snippet=count, output="15"),
            dict(heading="Logarithms count repeated reductions", formula=r"\log_2 n=k\iff 2^k=n,\qquad \log_2 32=5",
                 text="Halving 32 candidates leaves 16, 8, 4, 2 and then 1. This explains O(log n) search. The exact number of comparisons depends on the algorithm. A positive integer needs floor(log₂ n) + 1 binary digits. For 16 that is 5. Avoid floating-point rounding near powers of two by counting shifts."),
            dict(heading="Floor and ceiling", formula=r"\lfloor 10/4\rfloor=2,\quad\lceil 10/4\rceil=3,\quad\lfloor-1.2\rfloor=-2,\quad\lceil-1.2\rceil=-1",
                 text=f"Floor rounds down and ceiling rounds up. Ten jobs fit into two full batches of four with two left over, so schedule three batches. For n ≥ 0 and b > 0 use {ratio}. This avoids forming n + b − 1."),
            dict(heading="Count distinct index pairs", formula=r"\#\{(i,j):0\le i<j<n\}=\binom n2=\frac{n(n-1)}{2}",
                 text="For four indices, the first has three later partners, the next two, then one. That gives 6 pairs, even if some array values are equal. Counting both orders gives 12. This is why a loop over all pairs has quadratic cost."),
            dict(heading="Count subsets", formula=r"\sum_{r=0}^{n}\binom nr=2^n,\qquad 2^3=8",
                 text="Every position is either included or excluded. Three positions give eight masks from 000 to 111, including the empty subset. A search over all subsets of 30 positions visits more than a billion masks. Listing every element can cost O(n · 2ⁿ).")],
        title="Estimate work before choosing a search", intro="For ten items, count unordered pairs, batches of four and subsets. These short formulas replace three counting loops.",
        code=pairs, output="45\n3\n1024", explanation="There are 45 pairs, 3 batches and 1,024 subsets. The example uses small inputs. " +
        {"Python":"Python integers grow, so shifting by n needs space for n + 1 bits.",
         "C":"Use an unsigned type wide enough for shifts and check that n is less than its width. Signed products must fit before division.",
         "C++":"Use a sufficiently wide unsigned type for large masks and check the shift count. Widen operands before multiplying.",
         "Java":"For larger masks use 1L and check the range first. A positive signed long can hold 2ⁿ only through n = 62."}[lang],
        review=["Why are there four subsets of two equal values?", "If positions are distinct, choose neither, the first, the second or both. Counting unique value combinations is a different problem."])


LESSONS = [
    ("number-theory", "Number Theory", number, ("factors-primes-and-sieves", "digit-tests-and-factorization")),
    ("modular-arithmetic-and-exponentiation", "Modular Arithmetic and Exponentiation", modular, ("gcd-lcm-and-modular-arithmetic",)),
    ("bit-manipulation", "Bit Manipulation", bits, ("bases-logarithms-and-powers",)),
    ("mathematical-formulas-and-combinatorics", "Mathematical Formulas and Combinatorics", formulas, ("sequences-and-counting",)),
]

# Route each original assessment item exactly once in source order.
# N = number theory, M = modular arithmetic, B = bits, F = formulas.
ROUTES = {
    "factors-primes-and-sieves": ("NNN", "NNNNNNN"),
    "gcd-lcm-and-modular-arithmetic": ("NNMFNN", "NNNNMNN"),
    "sequences-and-counting": ("FFFFFFB", "FFFFFFF"),
    "bases-logarithms-and-powers": ("BBBFFBM", "BMBBBBB"),
    "digit-tests-and-factorization": ("NNN", "NNNNNNM"),
}


def extra_tasks():
    def task(key, title, code, expected, inputs):
        cases = [dict(input=str(n), output=str(expected(n))) for n in inputs]
        return dict(id=key, title=title, solution="n = int(input())\n"+code, limit=max(inputs),
                    sample=cases[0], tests=cases[1:])
    return [
        task("decimal-palindrome", "Print YES if n reads the same backwards, otherwise NO",
             's = str(n)\nprint("YES" if s == s[::-1] else "NO")',
             lambda n: "YES" if str(n)==str(n)[::-1] else "NO", [1221, 1, 10, 1001, 123, 555, 10000]),
        task("binary-strings-mod", "Print the number of binary strings of length n modulo 1000000007",
             "print(pow(2, n, 1000000007))", lambda n: pow(2,n,1000000007), [5, 1, 30, 31, 63, 1000, 10000]),
        dict(id="xor-singleton", title="Find the unpaired number",
             statement="Read one line of space-separated integers. One appears once and all others appear twice. Print the unpaired number.",
             bounds="1 to 101 integers between 0 and 1000000.", hint="Fold the values into a running XOR starting at zero.",
             solution="x = 0\nfor v in input().split():\n    x ^= int(v)\nprint(x)",
             sample=dict(input="4 1 4 7 1",output="7"),
             tests=[dict(input=a,output=b) for a,b in [("0","0"),("2 3 3","2"),("1 8 1","8"),
                    ("0 3 8 8 3","0"),("1 2 3 2 1","3"),("5 5 1000000","1000000")]]),
        task("count-grid-squares", "Count axis-aligned squares of all sizes in an n by n grid",
             "print(n*(n+1)*(2*n+1)//6)", lambda n:sum(i*i for i in range(1,n+1)), [3,1,2,5,10,33,100]),
    ]


def combine(rows, question):
    from collections import defaultdict
    questions, tasks = defaultdict(list), defaultdict(list)
    original = {row["slug"]: row for row in rows}
    for slug, row in original.items():
        destinations, quiz = ROUTES[slug]
        for code, item in zip(destinations, row["problems"], strict=True):
            tasks[code].append(item)
        for code, item in zip(quiz, row["questions"], strict=True):
            questions[code].append(item)

    for code, prompt, choices, why in [
        ("M", "What is the nonnegative residue of −2 modulo 7?", ["5","−2","2"], "Add 7 to −2 to reach the interval from 0 through 6."),
        ("M", "Why can (a * b) % m overflow?", ["The product is evaluated first","Modulo doubles the value","It never can"], "Choose a type wide enough for the unreduced product."),
        ("M", "Which powers are needed for exponent 13?", ["8, 4, 1","8, 2, 1","4, 2, 1"], "The one bits of 1101 select 8, 4 and 1."),
        ("M", "What is 3 to the power 13 modulo 17?", ["12","13","1"], "Multiply the residues 16, 13 and 3, reducing modulo 17."),
        ("B", "How many passes does Kernighan’s loop need for 44?", ["3","6","44"], "The set bits in 101100 are cleared one at a time."),
        ("B", "Which operation cancels equal pairs?", ["XOR","OR","AND"], "Each equal pair has XOR zero."),
        ("F", "How many subsets do five distinct positions have?", ["32","25","10"], "Each position has two independent choices."),
        ("F", "How many unordered teams of three can six people form?", ["20","120","18"], "Divide 6 × 5 × 4 by the 6 orders of each team."),
    ]:
        questions[code].append(question("Concept", prompt, choices, why))
    merged = []
    for code, (slug, title, make, aliases), task in zip("NMBF", LESSONS, extra_tasks(), strict=True):
        tasks[code].append(task)
        pages = {lang: dict(make(lang), inlineExamples=True) for lang in LANGUAGES}
        source = original[aliases[0]]
        content = dict(source["content"], readings=pages, aliases=list(aliases),
                       theory=pages["Python"]["lead"], links=[])
        merged.append(dict(source, slug=slug, title=title, content=content, problems=tasks[code], questions=questions[code]))
    rows[:] = merged

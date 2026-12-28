export type MathLabKind = "euclid" | "sieve" | "power" | "bits" | "popcount";
export const bitOps = ["AND", "OR", "XOR", "NOT", "Left shift", "Right shift"] as const;
export type BitOp = (typeof bitOps)[number];
export type Frame = {
  note: string;
  values: [string, number][];
  bits?: [string, number][];
  crossed?: number[];
  active?: number;
  prime?: number;
  result?: string;
};

export function euclid(a: number, b: number): Frame[] {
  const steps: Frame[] = [];
  while (b !== 0) {
    const r = a % b;
    steps.push({
      values: [
        ["a", a],
        ["b", b],
        ["Remainder", r],
      ],
      note:
        a +
        " = " +
        Math.floor(a / b) +
        " × " +
        b +
        " + " +
        r +
        ". Replace (a, b) with (" +
        b +
        ", " +
        r +
        ").",
    });
    [a, b] = [b, r];
  }
  steps.push({
    values: [
      ["a", a],
      ["b", b],
    ],
    note: "The second value is zero. Stop here.",
    result: "GCD = " + a,
  });
  return steps;
}

export function sieve(limit: number): Frame[] {
  const crossed = new Set<number>();
  const steps: Frame[] = [
    { values: [], crossed: [], note: "Start at 2. Each number is a possible prime." },
  ];
  for (let p = 2; p * p <= limit; p++) {
    if (crossed.has(p)) continue;
    for (let j = p * p; j <= limit; j += p) {
      const seen = crossed.has(j);
      crossed.add(j);
      steps.push({
        values: [],
        prime: p,
        active: j,
        crossed: [...crossed],
        note:
          p +
          " × " +
          j / p +
          " = " +
          j +
          (seen ? ". Already marked by a smaller prime." : ". Cross out this multiple."),
      });
    }
  }
  steps.push({
    values: [],
    crossed: [...crossed],
    note: "The next prime squared exceeds the limit. The remaining numbers are prime.",
    result: limit - 1 - crossed.size + " primes",
  });
  return steps;
}

// The reader bounds the modulus to 999. Each product is an exact JS integer.
export function binaryPower(base: number, e: number, m: number): Frame[] {
  const steps: Frame[] = [];
  let answer = 1 % m;
  base = ((base % m) + m) % m;
  while (e > 0) {
    const odd = e % 2 === 1;
    const next = odd ? (answer * base) % m : answer;
    const smaller = Math.floor(e / 2);
    const square = (base * base) % m;
    const note =
      (odd
        ? "Odd exponent. " + answer + " × " + base + " mod " + m + " = " + next + "."
        : "Even exponent. Keep the answer.") +
      (smaller
        ? " Square the base to get " +
          square +
          " modulo " +
          m +
          " and halve the exponent to " +
          smaller +
          "."
        : " No more powers remain.");
    steps.push({
      values: [
        ["Base", base],
        ["Exponent", e],
        ["Answer before", answer],
        ["Answer after", next],
      ],
      note,
    });
    answer = next;
    e = smaller;
    base = square;
  }
  steps.push({
    values: [
      ["Exponent", 0],
      ["Answer", answer],
    ],
    note: "No factors remain.",
    result: "Residue = " + answer,
  });
  return steps;
}

export function popcount(x: number): Frame[] {
  const steps: Frame[] = [];
  while (x > 0) {
    const next = x & (x - 1);
    steps.push({
      values: [["Bits cleared", steps.length + 1]],
      bits: [
        ["x", x],
        ["x − 1", x - 1],
        ["AND", next],
      ],
      note: "Clear the lowest set bit. Continue with " + next + ".",
    });
    x = next;
  }
  steps.push({
    values: [],
    bits: [["x", 0]],
    note: "All bits are zero.",
    result: "Set bits = " + steps.length,
  });
  return steps;
}

export function bitSteps(x: number, y: number, op: BitOp): Frame[] {
  const unary = op === "NOT";
  const shift = op === "Left shift" || op === "Right shift";
  const value =
    { AND: x & y, OR: x | y, XOR: x ^ y, NOT: ~x, "Left shift": x << y, "Right shift": x >>> y }[
      op
    ] & 255;
  const rows: [string, number][] = [["x", x]];
  if (!unary && !shift) rows.push(["y", y]);
  return Array.from({ length: 8 }, (_, k) => {
    const from = op === "Left shift" ? k - y : k + y;
    const bit = (value >> k) & 1;
    const note = shift
      ? from < 0 || from > 7
        ? "Fill position " + k + " with zero."
        : "Copy bit " + from + " of x into position " + k + "."
      : "Bit " +
        k +
        " · " +
        (unary ? "NOT " + ((x >> k) & 1) : ((x >> k) & 1) + " " + op + " " + ((y >> k) & 1)) +
        " = " +
        bit;
    return {
      values: [],
      bits: [...rows, ["Result", value & ((1 << (k + 1)) - 1)]],
      active: k,
      note,
      ...(k === 7 ? { result: "Eight-bit result = " + value } : {}),
    };
  });
}

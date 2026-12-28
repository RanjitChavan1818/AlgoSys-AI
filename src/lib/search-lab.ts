export const modes = {
  linear: "Linear search",
  binary: "Binary search",
  descending: "Descending binary search",
  sqrt: "Integer square root",
  first: "First occurrence",
  last: "Last occurrence",
  lower: "Lower bound",
  upper: "Upper bound",
  rotated: "Rotated search",
  answer: "Minimum speed · Koko",
  compare: "Compare both searches",
};
export type SearchMode = keyof typeof modes;
export type Snapshot = {
  lo: number;
  hi: number;
  mid: number;
  count: number;
  visited: number[];
  message: string;
  line: number;
  result?: number;
};
export type SearchRun = { mode: SearchMode; code: string[]; frames: Snapshot[] };
export function searchRuns(mode: SearchMode, a: number[], x: number): SearchRun[] {
  if (
    a.length > 20 ||
    a.some((v) => !Number.isInteger(v) || v < -2147483648 || v > 2147483647) ||
    !Number.isInteger(x) ||
    x < -2147483648 ||
    x > 2147483647
  )
    throw Error("Use up to 20 signed 32-bit integers and a signed 32-bit target.");
  if (mode === "sqrt") {
    if (x < 0) throw Error("Enter a nonnegative integer.");
  } else if (mode === "descending") {
    if (a.some((v, i) => i > 0 && v > a[i - 1]!))
      throw Error("Use a sorted array in descending order.");
  } else if (mode === "answer") {
    if (!a.length || a.some((v) => v <= 0) || x < a.length)
      throw Error("Use positive piles and at least one hour per pile.");
  } else if (mode === "rotated") {
    if (new Set(a).size !== a.length || a.filter((v, i) => v > a[(i + 1) % a.length]!).length > 1)
      throw Error("Enter a rotation of a strictly increasing array with distinct keys.");
  } else if (mode !== "linear" && a.some((v, i) => i > 0 && v < a[i - 1]!))
    throw Error("Use a sorted array in nondecreasing order. The original indices are preserved.");
  if (mode === "compare") return [...searchRuns("linear", a, x), ...searchRuns("binary", a, x)];
  const visited: number[] = [],
    frames: Snapshot[] = [];
  let lo = 0,
    hi = a.length - 1,
    mid = -1,
    count = 0;
  function push(line: number, message: string, result?: number) {
    frames.push({
      lo,
      hi,
      mid,
      count,
      visited: [...visited],
      line,
      message,
      ...(result === undefined ? {} : { result }),
    });
  }
  if (mode === "sqrt") {
    const code = [
      "lo, hi = 0, x",
      "while lo < hi:",
      "    m = hi - (hi-lo)//2",
      "    if m <= x//m: lo = m",
      "    else: hi = m-1",
      "return lo",
    ];
    hi = x;
    push(0, "Zero always fits. Find the largest integer whose square fits.");
    while (lo < hi) {
      mid = hi - Math.floor((hi - lo) / 2);
      const quotient = Math.floor(x / mid);
      count++;
      push(2, "Compare " + mid + " with floor(" + x + " / " + mid + ") = " + quotient);
      if (mid <= quotient) {
        lo = mid;
        push(3, "Fits. Keep this guess and try larger values.");
      } else {
        hi = mid - 1;
        push(4, "Too large. Discard this guess and every larger value.");
      }
    }
    mid = lo;
    push(5, "Integer square root = " + lo, lo);
    return [{ mode, code, frames }];
  }
  if (mode === "linear" || mode === "binary" || mode === "descending") {
    const linear = mode === "linear";
    const code = linear
      ? ["for i in range(n):", "    if a[i] == x:", "        return i", "return -1"]
      : [
          "lo, hi = 0, n-1",
          "while lo <= hi:",
          "    m = lo + (hi-lo)//2",
          "    if a[m] == x: return m",
          "    if a[m] " + (mode === "descending" ? ">" : "<") + " x: lo = m+1",
          "    else: hi = m-1",
          "return -1",
        ];
    push(0, "Start with " + a.length + " candidates for " + x);
    while (lo <= hi) {
      mid = linear ? lo : lo + Math.floor((hi - lo) / 2);
      const value = a[mid]!;
      visited.push(mid);
      count++;
      if (value === x) {
        push(linear ? 2 : 3, value + " equals " + x + ". Found at index " + mid, mid);
        return [{ mode, code, frames }];
      }
      const right = linear || (mode === "descending" ? value > x : value < x);
      push(
        linear ? 1 : right ? 4 : 5,
        value +
          (value < x ? " < " : " > ") +
          x +
          (linear
            ? ". Move to the next item."
            : right
              ? ". Discard through mid."
              : ". Discard mid and everything after it."),
      );
      if (right) lo = mid + 1;
      else hi = mid - 1;
    }
    mid = -1;
    push(linear ? 3 : 6, "Target absent. Return -1.", -1);
    return [{ mode, code, frames }];
  }
  if (mode === "answer") {
    const code = [
      "lo, hi = 1, max(piles)",
      "while lo < hi:",
      "    speed = lo + (hi-lo)//2",
      "    hours = sum((p+speed-1)//speed for p in piles)",
      "    if hours <= limit: hi = speed",
      "    else: lo = speed+1",
      "return lo",
    ];
    lo = 1;
    hi = Math.max(...a);
    push(0, "One pile per hour is feasible at speed " + hi);
    while (lo < hi) {
      mid = lo + Math.floor((hi - lo) / 2);
      push(2, "Try speed " + mid);
      const times = a.map((v) => Math.ceil(v / mid)),
        hours = times.reduce((a, b) => a + b, 0);
      count++;
      push(3, times.join(" + ") + " = " + hours + " hours, limit " + x);
      if (hours <= x) {
        hi = mid;
        push(4, "Feasible · retain this speed as the upper bound");
      } else {
        lo = mid + 1;
        push(5, "Too slow · discard this speed and all slower ones");
      }
    }
    mid = lo;
    push(6, "Minimum feasible speed · " + lo, lo);
    return [{ mode, code, frames }];
  }
  if (mode === "rotated") {
    const code = [
      "lo, hi = 0, n-1",
      "while lo <= hi:",
      "    m = lo + (hi-lo)//2",
      "    if a[m] == x: return m",
      "    if a[lo] <= a[m]: left = a[lo] <= x < a[m]",
      "    else: left = not (a[m] < x <= a[hi])",
      "    if left: hi = m-1",
      "    else: lo = m+1",
      "return -1",
    ];
    push(0, "Start with both ordered runs");
    while (lo <= hi) {
      mid = lo + Math.floor((hi - lo) / 2);
      count++;
      visited.push(mid);
      push(3, "Compare " + a[mid] + " with " + x, a[mid] === x ? mid : undefined);
      if (a[mid] === x) return [{ mode, code, frames }];
      const ordered = a[lo]! <= a[mid]!;
      const left = ordered ? a[lo]! <= x && x < a[mid]! : !(a[mid]! < x && x <= a[hi]!);
      push(
        ordered ? 4 : 5,
        (ordered ? "Left" : "Right") + " half is ordered · keep the " + (left ? "left" : "right"),
      );
      if (left) hi = mid - 1;
      else lo = mid + 1;
      mid = -1;
      push(left ? 6 : 7, "Exclude the checked midpoint");
    }
    push(8, "Target absent", -1);
    return [{ mode, code, frames }];
  }
  const upper = mode === "last" || mode === "upper";
  const exact = mode === "last" || mode === "first";
  const code = [
    "lo, hi = 0, n",
    "while lo < hi:",
    "    m = lo + (hi-lo)//2",
    "    if a[m] " + (upper ? "<=" : "<") + " x: lo = m+1",
    "    else: hi = m",
    ...(exact
      ? ["i = " + (upper ? "lo-1" : "lo"), "return i if 0 <= i < n and a[i] == x else -1"]
      : ["return lo"]),
  ];
  hi = a.length;
  push(0, "The high endpoint is excluded. Position n is valid for insertion.");
  while (lo < hi) {
    mid = lo + Math.floor((hi - lo) / 2);
    push(2, "Inspect index " + mid);
    const right = upper ? a[mid]! <= x : a[mid]! < x;
    count++;
    visited.push(mid);
    push(3, a[mid] + (upper ? " ≤ " : " < ") + x + " · " + right);
    if (right) lo = mid + 1;
    else hi = mid;
    mid = -1;
    push(right ? 3 : 4, right ? "Advance past the probe" : "Keep the probe as a possible boundary");
  }
  if (exact) {
    mid = upper ? lo - 1 : lo;
    push(5, "Check candidate " + mid + " before returning");
    if (mid >= 0 && mid < a.length) {
      visited.push(mid);
      count++;
    }
    const answer = a[mid] === x ? mid : -1;
    push(6, answer < 0 ? "Target absent" : "Found at index " + answer, answer);
  } else push(5, "Insertion boundary · " + lo, lo);
  return [{ mode, code, frames }];
}

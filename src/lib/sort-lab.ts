import { bubbleSteps, selectionSteps, randomArray } from "./algorithms";
export const profiles = {
  bubble: ["Bubble", "n", "n²", "n²", "1", true, true],
  selection: ["Selection", "n²", "n²", "n²", "1", false, true],
  insertion: ["Insertion", "n", "n²", "n²", "1", true, true],
  merge: ["Merge", "n log n", "n log n", "n log n", "n + log n stack", true, false],
  quick: ["Quick", "n log n", "n log n", "n²", "log n avg, n worst stack", false, true],
  heap: ["Heap", "n*", "n log n", "n log n", "1", false, true],
} as const;
export type SortId = keyof typeof profiles;
export const ids = Object.keys(profiles) as SortId[];
export type Pivot = "first" | "last" | "random" | "median";
export const lines: Record<SortId, string[]> = {
  bubble: [
    "for end from n−1 down to 1, clear swapped",
    "  compare each adjacent pair up to end",
    "  if left > right, swap and set swapped",
    "  lock end, stop if no swap",
    "return array",
  ],
  selection: [
    "for start from 0 to n−2, min = start",
    "  compare next item with current minimum",
    "  if smaller, update min",
    "  if min ≠ start, swap them",
    "  lock start",
    "return array",
  ],
  insertion: [
    "for i from 1 to n−1",
    "  key = a[i], j = i",
    "  while j > 0 and a[j−1] > key",
    "    a[j] = a[j−1], decrement j",
    "  a[j] = key",
    "return array",
  ],
  merge: [
    "sort(lo, hi) using half-open bounds",
    "  if length ≤ 1, return",
    "  split at mid, sort both halves",
    "  i = lo, j = mid, temp = []",
    "  compare heads, prefer left on ties",
    "  append winner or leftover, advance pointer",
    "  copy temp back at lo",
    "return array",
  ],
  quick: [
    "sort(lo, hi) using inclusive bounds",
    "  if lo ≥ hi, return",
    "  select pivot and move it to hi",
    "  boundary = lo",
    "  for j below hi compare a[j] ≤ pivot",
    "    if true, exchange with boundary and advance it",
    "  put pivot at boundary",
    "  sort both sides excluding pivot",
    "return array",
  ],
  heap: [
    "sift internal nodes from floor(n/2)−1 to 0",
    "  compare left child with current largest",
    "  compare right child with current largest",
    "  if parent wins, stop",
    "  swap with larger child and continue there",
    "exchange root with last live slot",
    "shrink heap and sift the root",
    "return array",
  ],
};
export type SortFrame = {
  a: number[];
  active: number[];
  sorted: number[];
  message: string;
  line: number;
  comparisons: number;
  swaps: number;
  writes: number;
  shifts: number;
  pass: number;
  labels: Record<number, string>;
  stack: string[];
  tree: { depth: number; name: string }[];
  temp: number[];
  heap: number;
  range: [number, number];
};
const span = (l: number, r: number) => Array.from({ length: Math.max(0, r - l) }, (_, i) => l + i);
export function parseSort(text: string) {
  const a = text.trim()
    ? text
        .trim()
        .split(/[\s,]+/)
        .map(Number)
    : [];
  if (a.length > 20 || a.some((x) => !Number.isInteger(x) || Math.abs(x) > 999))
    throw Error("Use at most 20 integers from −999 to 999.");
  return a;
}
export function sample(n: number, kind: string) {
  const a = randomArray(n, 90);
  if (kind === "Random") return a;
  if (kind === "Duplicates") return a.map((v, i) => (i && i % 2 ? a[i - 1]! % 4 : v % 4));
  a.sort((x, y) => x - y);
  if (kind === "Reverse") a.reverse();
  if (kind === "Nearly sorted" && n > 1) {
    const i = Math.floor((n - 1) / 2);
    [a[i], a[i + 1]] = [a[i + 1]!, a[i]!];
  }
  return a;
}
export function sortTrace(
  id: SortId,
  input: number[],
  strategy: Pivot = "last",
  rng: () => number = Math.random,
) {
  let a = [...input],
    comparisons = 0,
    swaps = 0,
    writes = 0,
    shifts = 0,
    pass = 0,
    heap = a.length;
  const n = a.length,
    frames: SortFrame[] = [],
    stack: string[] = [],
    tree: SortFrame["tree"] = [];
  let sorted: number[] = [],
    temp: number[] = [],
    range: [number, number] = [0, n];
  function record(
    line: number,
    message: string,
    active: number[] = [],
    labels: Record<number, string> = {},
  ) {
    frames.push({
      a: [...a],
      active,
      sorted: [...sorted],
      message,
      line,
      comparisons,
      swaps,
      writes,
      shifts,
      pass,
      labels,
      stack: [...stack],
      tree: [...tree],
      temp: [...temp],
      heap,
      range: [...range],
    });
  }
  function swap(i: number, j: number) {
    if (i === j) return;
    [a[i], a[j]] = [a[j]!, a[i]!];
    swaps++;
    writes += 2;
  }
  if (id === "bubble" || id === "selection") {
    const bubble = id === "bubble";
    const seq = (bubble ? bubbleSteps : selectionSteps)(a);
    let min = 0;
    for (const [idx, s] of seq.entries()) {
      a = s.array;
      sorted = s.sorted;
      if (!idx) {
        record(0, s.message);
        continue;
      }
      if (n < 2) continue;
      const settled = frames.at(-1)?.sorted.length ?? 0;
      pass = Math.min(n - 1, settled + 1);
      if (s.comparing.length) {
        comparisons++;
        const [l, r] = s.comparing as [number, number];
        if (!bubble) min = l;
        record(1, s.message, s.comparing, bubble ? {} : { [min]: "min" });
        if (!bubble && a[r]! < a[l]!) {
          min = r;
          record(2, "New minimum at index " + min, [min], { [min]: "min" });
        }
      } else if (s.swapped.length) {
        swaps++;
        writes += 2;
        record(bubble ? 2 : 3, s.message, s.swapped, bubble ? {} : { [s.swapped[0]!]: "min" });
      } else {
        if (!bubble) pass = Math.min(n - 1, sorted.length);
        record(bubble ? 3 : 4, s.message);
      }
    }
  } else {
    record(0, "Start with " + n + " elements");
    if (id === "insertion") {
      for (let i = 1; i < n; i++) {
        pass = i;
        const key = a[i]!;
        let j = i;
        sorted = span(0, i);
        record(1, "Hold key " + key, [i], { [i]: "key" });
        while (j > 0) {
          comparisons++;
          record(2, "Compare " + a[j - 1] + " with key " + key, [j - 1, j], { [j]: "slot" });
          if (a[j - 1]! <= key) break;
          a[j] = a[j - 1]!;
          writes++;
          shifts++;
          j--;
          sorted = span(0, j);
          record(3, "Shift right and hold " + key + " for slot " + j, [j, j + 1], { [j]: "slot" });
        }
        a[j] = key;
        writes++;
        sorted = span(0, i + 1);
        record(4, "Insert " + key + " at index " + j, [j], { [j]: "key" });
      }
    }
    function enter(l: number, r: number) {
      const name = "[" + l + ", " + r + (id === "merge" ? ")" : "]");
      tree.push({ depth: stack.length, name });
      stack.push(name);
      range = [l, id === "merge" ? r : r + 1];
      record(0, "Visit " + name);
    }
    function merge(l: number, r: number) {
      enter(l, r);
      if (r - l <= 1) {
        record(1, "This run needs no work");
        stack.pop();
        return;
      }
      const m = Math.floor((l + r) / 2);
      record(2, "Split at " + m, [], { [m]: "mid" });
      merge(l, m);
      merge(m, r);
      range = [l, r];
      sorted = sorted.filter((k) => k < l || k >= r);
      temp = [];
      let i = l,
        j = m;
      const pointers = () => {
        const p: Record<number, string> = {};
        if (i < m) p[i] = "L";
        if (j < r) p[j] = "R";
        return p;
      };
      record(3, "Merge two ordered runs", [], pointers());
      while (i < m || j < r) {
        if (i < m && j < r) {
          comparisons++;
          record(4, "Compare " + a[i] + " and " + a[j], [i, j], pointers());
        }
        const k = j === r || (i < m && a[i]! <= a[j]!) ? i++ : j++;
        temp.push(a[k]!);
        writes++;
        record(5, "Append " + a[k] + " to temporary storage", [k], pointers());
      }
      for (let k = l; k < r; k++) {
        a[k] = temp[k - l]!;
        writes++;
        sorted.push(k);
        record(6, "Write " + a[k] + " to slot " + k, [k]);
      }
      temp = [];
      stack.pop();
    }
    function quick(l: number, r: number) {
      if (l > r) return;
      enter(l, r);
      if (l === r) {
        sorted.push(l);
        record(1, "One item is in its final place", [l]);
        stack.pop();
        return;
      }
      let pick =
        strategy === "first" ? l : strategy === "random" ? l + Math.floor(rng() * (r - l + 1)) : r;
      if (strategy === "median" && r - l >= 2) {
        const trio = [l, Math.floor((l + r) / 2), r];
        for (const [u, v] of [
          [0, 1],
          [1, 2],
          [0, 1],
        ] as const) {
          const x = trio[u]!,
            y = trio[v]!;
          comparisons++;
          record(2, "Compare pivot candidates " + a[x] + " and " + a[y], [x, y]);
          if (a[x]! > a[y]!) [trio[u], trio[v]] = [y, x];
        }
        pick = trio[1]!;
      }
      const pivot = a[pick]!;
      record(2, "Choose pivot " + pivot, [pick], { [pick]: "pivot" });
      swap(pick, r);
      let b = l;
      record(3, "Pivot at the right edge. Boundary starts at " + b, [r], {
        [r]: "pivot",
        [b]: "b",
      });
      for (let j = l; j < r; j++) {
        comparisons++;
        record(4, "Is " + a[j] + " ≤ " + pivot + "?", [j], {
          [r]: "pivot",
          [b]: "b",
          [j]: b === j ? "b,j" : "j",
        });
        if (a[j]! <= pivot) {
          swap(b, j);
          b++;
          record(5, "Extend the left partition through " + (b - 1), [b - 1, j], {
            [b]: "b",
            [r]: b === r ? "b,p" : "pivot",
          });
        }
      }
      swap(b, r);
      sorted.push(b);
      record(6, "Pivot " + pivot + " is final at " + b, [b], { [b]: "pivot" });
      record(7, "Recurse on either side of " + b);
      quick(l, b - 1);
      quick(b + 1, r);
      stack.pop();
    }
    function sift(root: number) {
      while (2 * root + 1 < heap) {
        let largest = root;
        for (const c of [2 * root + 1, 2 * root + 2]) {
          if (c >= heap) continue;
          comparisons++;
          record(
            c === 2 * root + 1 ? 1 : 2,
            "Compare " + a[c] + " with " + a[largest],
            [largest, c],
            { [root]: "root", [c]: "child" },
          );
          if (a[c]! > a[largest]!) largest = c;
        }
        if (largest === root) {
          record(3, "Parent dominates its children", [root]);
          break;
        }
        swap(largest, root);
        record(4, "Move the larger child up", [largest, root]);
        root = largest;
      }
    }
    if (id === "merge") merge(0, n);
    if (id === "quick") quick(0, n - 1);
    if (id === "heap") {
      for (let i = Math.floor(n / 2) - 1; i >= 0; i--) {
        record(0, "Build heap from parent " + i, [i]);
        sift(i);
      }
      while (heap > 1) {
        swap(0, heap - 1);
        record(5, "Extract maximum " + a[heap - 1], [0, heap - 1]);
        heap--;
        sorted.push(heap);
        record(6, "Restore a heap of size " + heap, [0]);
        sift(0);
      }
      heap = 0;
    }
  }
  sorted = span(0, n);
  range = [0, n];
  pass = Math.max(0, pass);
  record(lines[id].length - 1, n ? "Sorted in ascending order" : "Empty input · no work");
  return frames;
}

export const models = {
  "1": (_n: number) => 1,
  "log₂ n": Math.log2,
  "√n": Math.sqrt,
  n: (n: number) => n,
  "n log₂ n": (n: number) => n * Math.log2(n),
  "n²": (n: number) => n * n,
  "n³": (n: number) => n ** 3,
  "2ⁿ": (n: number) => 2 ** n,
  "n!": (n: number) => {
    let product = 1;
    for (let i = 2; i <= n; i++) product *= i;
    return product;
  },
};
export type Model = keyof typeof models;
export const loopLabels = {
  single: "Single loop",
  separate: "Consecutive loops",
  square: "Nested loops",
  triangle: "Dependent loops",
  double: "Doubling",
  halve: "Halving",
  product: "Different sizes",
  root: "Square-root loop",
  levels: "Scan per level",
  cube: "Three loops",
  subsets: "Subset masks",
  constant: "Constant work",
};
export type Loop = keyof typeof loopLabels;
export type LoopStep = {
  outer: number;
  inner: number;
  operations: number;
  indices: string;
  note: string;
};
function bounded(n: number) {
  return Number.isInteger(n) && n >= 1 && n <= 8;
}
export function operations(kind: Loop, n: number, m: number): LoopStep[] {
  if (!bounded(n) || !bounded(m)) return [];
  let outer = 0,
    inner = 0,
    operations = 0;
  const frames: LoopStep[] = [];
  function record(indices: string, note: string) {
    frames.push({ outer, inner, operations, indices, note });
  }
  function visit(indices: string) {
    operations++;
    record(indices, "Increment visits by one.");
  }
  record("Ready", "The visit counter starts at zero.");
  switch (kind) {
    case "constant":
      visit("No loop");
      break;
    case "single":
    case "separate":
      for (let i = 0; i < n; i++) {
        outer++;
        visit("First · i = " + i);
      }
      if (kind === "separate")
        for (let i = 0; i < m; i++) {
          outer++;
          visit("Second · i = " + i);
        }
      break;
    case "square":
    case "triangle":
    case "product":
    case "cube":
      for (let i = 0; i < n; i++) {
        outer++;
        const limit = kind === "triangle" ? i : kind === "product" ? m : n;
        record(
          "i = " + i,
          limit ? "Start a row with " + limit + " columns." : "The inner loop has no iterations.",
        );
        for (let j = 0; j < limit; j++) {
          inner++;
          const indices = "i = " + i + " · j = " + j;
          if (kind === "cube") {
            record(indices, "Begin the third loop.");
            for (let k = 0; k < n; k++) {
              inner++;
              visit(indices + " · k = " + k);
            }
          } else visit(indices);
        }
      }
      break;
    case "levels":
    case "halve":
      for (let i = n; i > 1; i = Math.floor(i / 2)) {
        outer++;
        if (kind === "halve") visit("i = " + i + " → " + Math.floor(i / 2));
        else {
          record("i = " + i, "Scan all n records before halving.");
          for (let j = 0; j < n; j++) {
            inner++;
            visit("i = " + i + " · j = " + j);
          }
        }
      }
      break;
    case "double":
      for (let i = 1; i < n; i *= 2) {
        outer++;
        visit("i = " + i + " → " + i * 2);
      }
      break;
    case "root":
      for (let i = 1; i <= Math.floor(n / i); i++) {
        outer++;
        visit("i = " + i);
      }
      break;
    case "subsets":
      for (let i = 0; i < 1 << n; i++) {
        outer++;
        visit("i = " + i + " · " + i.toString(2).padStart(n, "0"));
      }
      break;
  }
  record("Finished", "No loop iterations remain.");
  return frames;
}

export const memoryLabels = {
  fixed: "Iterative halving",
  stack: "Recursive halving",
  array: "Additional array",
  matrix: "Matrix",
  temp: "Temporary rows",
  both: "Two buffers",
};
export type Memory = keyof typeof memoryLabels;
export type Allocation = { name: string; units: number };
export function memory(kind: Memory, n: number, m: number) {
  if (!bounded(n) || !bounded(m)) return [];
  const live: Allocation[] = [];
  let peak = 0;
  const frames: { live: Allocation[]; current: number; peak: number; note: string }[] = [];
  function save(note: string) {
    const current = live.reduce((sum, x) => sum + x.units, 0);
    peak = Math.max(current, peak);
    frames.push({ live: [...live], current, peak, note });
  }
  function allocate(name: string, units: number) {
    live.push({ name, units });
    save("Allocate " + name + ".");
  }
  function release() {
    const block = live.pop()!;
    save("Release " + block.name + ".");
  }
  function recurse(x: number) {
    allocate("levels(" + x + ")", 1);
    if (x > 1) recurse(Math.floor(x / 2));
    else save("Base case. The deepest chain is live.");
    release();
  }
  save("Before the calculation.");
  if (kind === "stack") recurse(n);
  else if (kind === "fixed") {
    allocate("working value", 1);
    allocate("counter", 1);
    for (let x = n; x > 1; x = Math.floor(x / 2))
      save("Update " + x + " to " + Math.floor(x / 2) + ". Reuse both slots.");
  } else if (kind === "both") {
    allocate("left", n);
    allocate("right", m);
  } else if (kind === "matrix") {
    allocate("grid", n * n);
    save(n + " rows × " + n + " columns stay live together.");
  } else if (kind === "array") allocate("squares", n);
  else
    for (let i = 0; i < n; i++) {
      allocate("row " + i, n);
      release();
    }
  while (live.length) release();
  return frames;
}

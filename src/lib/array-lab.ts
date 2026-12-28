import { buildSteps } from "./algorithms";

export const labs = {
  memory: "Memory layout",
  zeros: "Move zeros",
  ranges: "Generate subarrays",
  suffix: "Suffix sums",
  difference: "Recover from differences",
  variable: "Shortest qualifying window",
  frequency: "Frequency map",
  transpose: "Transpose matrix",
  spiral: "Spiral traversal",
  vote: "Majority vote",
  product: "Maximum product",
  traverse: "Traversal",
  insert: "Insert",
  delete: "Delete",
  update: "Update",
  reverse: "Reverse",
  rotate: "Rotate left",
  linear: "Linear search",
  binary: "Binary search",
  prefix: "Prefix sums",
  pair: "Two pointers",
  window: "Fixed window",
  kadane: "Kadane",
  matrix: "Matrix traversal",
  turn: "Rotate matrix",
  flag: "Dutch National Flag",
  bubble: "Bubble sort",
  selection: "Selection sort",
  insertion: "Insertion sort",
};
export type Mode = keyof typeof labs;
export type Frame = {
  cells: (number | null)[];
  active: number[];
  operation: string;
  vars: Record<string, string | number>;
  aux?: number[];
  rotated?: (number | null)[];
  columns?: number;
};
export type Settings = {
  references?: boolean;
  mode: Mode;
  text: string;
  value: number;
  index: number;
  width: number;
};
export function initial(mode: Mode): Settings {
  const text =
    mode === "pair" ? "1 3 4 6 7" : mode === "variable" ? "2 3 1 2 4 3" : mode === "difference" ? "2 3 0 -2 -3" : mode === "zeros"
      ? "0 3 0 2 1"
      : mode === "vote"
        ? "2 1 2 3 2 2"
        : mode === "product"
          ? "-2 3 -4"
          : mode === "frequency"
            ? "4 2 4 1 2 4"
            : mode === "ranges"
              ? "2 -1 4"
              : mode === "flag"
                ? "2 0 1 2 1 0"
                : mode === "matrix" || mode === "turn"
                  ? "1 2 3 4 5 6 7 8 9"
                  : mode === "binary"
                    ? "1 3 4 6 7 9"
                    : mode === "kadane"
                      ? "-2 1 -3 4 -1 2 1 -5 4"
                      : "5 2 9 1 7 3";
  return { mode, text, value: mode === "pair" ? 10 : 7, index: 2, width: 3 };
}
export function arrayFrames({ references, mode, text, value, index, width }: Settings): Frame[] {
  const a = text
    .trim()
    .split(/[\s,]+/)
    .filter(Boolean)
    .map(Number);
  const n = a.length,
    steps: Frame[] = [];
  if (!n || n > 16 || a.some((x) => !Number.isInteger(x) || Math.abs(x) > 999))
    throw Error("Enter 1–16 integers between −999 and 999.");
  if (
    ["linear", "binary", "pair", "insert", "update"].includes(mode) &&
    (!Number.isInteger(value) || Math.abs(value) > 1998)
  )
    throw Error("Enter an integer value between −1998 and 1998.");
  if ((mode === "binary" || mode === "pair") && a.some((x, i) => i > 0 && x < a[i - 1]!))
    throw Error("Use nondecreasing input so discarded values can be ruled out safely.");
  if (["linear", "binary", "selection", "insertion", "bubble"].includes(mode)) {
    const id = mode as "linear" | "binary" | "selection" | "insertion" | "bubble";
    return buildSteps(id, a, value).map((s) => {
      const vars: Frame["vars"] = {};
      if (s.range) {
        vars["lo"] = s.range[0];
        vars["hi"] = s.range[1];
      }
      if (id === "linear" || id === "binary") vars["target"] = value;
      if (s.found !== undefined) vars["result"] = s.found;
      if (s.comparing.length) vars["indices"] = s.comparing.join(", ");
      return {
        cells: s.array.slice(),
        active: s.found !== undefined ? [s.found] : s.swapped.length ? s.swapped : s.comparing,
        operation: s.message,
        vars,
      };
    });
  }
  const push = (operation: string, active: number[], vars: Frame["vars"], aux?: number[]) =>
    steps.push({ cells: [...a], active, operation, vars, ...(aux ? { aux: [...aux] } : {}) });
  if (
    ["insert", "delete", "update"].includes(mode) &&
    (!Number.isInteger(index) || index < 0 || index > n - (mode === "insert" ? 0 : 1))
  )
    throw Error("Choose a valid zero-based position.");
  switch (mode) {
    case "memory":
    case "traverse": {
      let sum = 0;
      for (let i = 0; i < n; i++) {
        sum += a[i]!;
        if (mode === "memory")
          if (references)
            push("Follow the reference in slot " + i + " to its integer object.", [i], {
              index: i,
              value: a[i]!,
            });
          else
            push("Packed 4-byte integer · address = 1000 + 4 × " + i, [i], {
              index: i,
              address: 1000 + 4 * i,
              value: a[i]!,
            });
        else push("Add the current element to the running total.", [i], { i, sum });
      }
      break;
    }
    case "insert": {
      push("Reserve one extra slot at the end.", [], { index, value });
      steps[0]!.cells.push(null);
      for (let i = n; i > index; i--) {
        a[i] = a[i - 1]!;
        push("Copy right before overwriting the source.", [i - 1, i], { from: i - 1, to: i });
      }
      a[index] = value;
      push("Fill the gap with the new value.", [index], { index, value, length: a.length });
      break;
    }
    case "delete": {
      push("Remove the selected value and close its gap.", [index], { index, removed: a[index]! });
      for (let i = index; i < n - 1; i++) {
        a[i] = a[i + 1]!;
        push("Shift the next entry one place left.", [i, i + 1], { from: i + 1, to: i });
      }
      a.pop();
      push("Release the duplicated last slot.", [], { length: a.length });
      break;
    }
    case "update": {
      push("Find the slot by its index.", [index], { index, old: a[index]! });
      a[index] = value;
      push("Replace the value. Length is unchanged.", [index], { index, value });
      break;
    }
    case "rotate":
    case "reverse": {
      if (
        mode === "rotate" &&
        (!Number.isInteger(width) || width < 0 || !Number.isSafeInteger(width))
      )
        throw Error("Use a nonnegative safe integer.");
      const k = width % n;
      push(
        mode === "rotate" ? "Reduce the rotation count modulo length." : "Start at opposite ends.",
        [],
        mode === "rotate" ? { k } : { length: n },
      );
      function reverse(i: number, j: number, stage: string) {
        while (i < j) {
          [a[i], a[j]] = [a[j]!, a[i]!];
          push(stage, [i, j], { left: i, right: j });
          i++;
          j--;
        }
      }
      if (mode === "rotate" && k) {
        reverse(0, k - 1, "Reverse the prefix.");
        reverse(k, n - 1, "Reverse the suffix.");
      }
      if (mode === "reverse" || k) reverse(0, n - 1, "Exchange the outermost remaining pair.");
      push("Reordering complete.", [], { length: n });
      break;
    }
    case "prefix": {
      const p = [0];
      push("The empty prefix contributes zero.", [], { length: 0 }, p);
      for (let i = 0; i < n; i++) {
        p.push(p[i]! + a[i]!);
        push("Extend the previous prefix by one item.", [i], { i, sum: p[i + 1]! }, p);
      }
      break;
    }
    case "pair": {
      let l = 0,
        r = n - 1;
      while (l < r) {
        const sum = a[l]! + a[r]!;
        push(
          sum === value
            ? "This pair matches."
            : sum < value
              ? "Too small. Discard the left value."
              : "Too large. Discard the right value.",
          [l, r],
          { l, r, sum, target: value },
        );
        if (sum === value) return steps;
        if (sum < value) l++;
        else r--;
      }
      push("No distinct pair matches.", [], { target: value });
      break;
    }
    case "window": {
      if (!Number.isInteger(width) || width < 1 || width > n)
        throw Error("Window width must be between 1 and the length.");
      let sum = 0,
        best = -Infinity;
      for (let r = 0; r < n; r++) {
        const l = Math.max(0, r - width + 1);
        sum += a[r]!;
        if (r >= width) sum -= a[r - width]!;
        if (r + 1 >= width) best = Math.max(best, sum);
        push(
          r < width
            ? "Build the first window."
            : "Remove " + a[r - width] + " and add " + a[r] + ".",
          a.map((_, i) => i).slice(l, r + 1),
          { l, r, sum, best: isFinite(best) ? best : "—" },
        );
      }
      break;
    }
    case "kadane": {
      let cur = 0,
        best = -Infinity,
        start = 0,
        left = 0,
        right = 0;
      for (let i = 0; i < n; i++) {
        const restart = i === 0 || cur < 0;
        if (restart) {
          start = i;
          cur = 0;
        }
        cur += a[i]!;
        if (cur > best) {
          best = cur;
          left = start;
          right = i;
        }
        push(
          restart ? "Start a new nonempty segment." : "Extend the current segment.",
          a.map((_, j) => j).slice(start, i + 1),
          { i, current: cur, best, winner: left + "…" + right },
        );
      }
      break;
    }
    case "zeros": {
      let write = 0;
      for (let read = 0; read < n; read++) {
        const x = a[read]!;
        if (x !== 0) {
          a[write++] = x;
        }
        push(
          x === 0 ? "Skip a zero." : "Copy the next retained value into the prefix.",
          [read, ...(x ? [write - 1] : [])],
          { read, write },
        );
      }
      while (write < n) {
        a[write] = 0;
        push("Fill the unused suffix with zeros.", [write], { write });
        write++;
      }
      break;
    }
    case "ranges": {
      for (let l = 0; l < n; l++) {
        let sum = 0;
        for (let r = l; r < n; r++) {
          sum += a[r]!;
          push(
            "Extend the range from this start by one.",
            Array.from({ length: r - l + 1 }, (_, i) => l + i),
            { l, r, sum, count: steps.length + 1 },
          );
        }
      }
      break;
    }
    case "frequency": {
      const freq = new Map<number, number>();
      a.forEach((x, i) => {
        freq.set(x, (freq.get(x) ?? 0) + 1);
        push("Increment the count for " + x, [i], {
          i,
          ...Object.fromEntries([...freq].map(([k, v]) => ["count(" + k + ")", v])),
        });
      });
      break;
    }
    case "suffix": {
      const sums = Array(n + 1).fill(0);
      for (let i = n - 1; i >= 0; i--) {
        sums[i] = a[i]! + sums[i + 1];
        push(
          "Add to the total on the right. Earlier slots await computation.",
          [i],
          { i, total: sums[i] },
          sums,
        );
      }
      break;
    }
    case "difference": {
      let value = 0;
      a.forEach((x, i) => {
        value += x;
        a[i] = value;
        push("Accumulate the next change into the restored prefix.", [i], { i, change: x, value });
      });
      break;
    }
    case "variable": {
      if (!Number.isSafeInteger(value) || value <= 0 || a.some((x) => x < 0))
        throw Error("Use a positive integer target and nonnegative entries.");
      let l = 0,
        sum = 0,
        best = n + 1;
      for (let r = 0; r < n; r++) {
        sum += a[r]!;
        const indices = () => Array.from({ length: r - l + 1 }, (_, i) => l + i);
        push("Expand to include the next value.", indices(), { l, r, sum, target: value });
        while (sum >= value) {
          best = Math.min(best, r - l + 1);
          push("Target reached. Record the length before removing the left entry.", indices(), {
            l,
            r,
            sum,
            best,
          });
          sum -= a[l++]!;
          push("Check the shorter window again.", indices(), { l, r, sum, best });
        }
      }
      push(best > n ? "No qualifying window." : "Shortest valid length.", [], {
        best: best > n ? 0 : best,
      });
      break;
    }
    case "vote": {
      let candidate = 0,
        balance = 0,
        count = 0;
      a.forEach((x, i) => {
        if (!balance) candidate = x;
        balance += x === candidate ? 1 : -1;
        push(x === candidate ? "Add a vote." : "Cancel an opposite vote.", [i], {
          i,
          candidate,
          balance,
        });
      });
      a.forEach((x, i) => {
        if (x === candidate) count++;
        push("Verify the candidate against the original input.", [i], { i, candidate, count });
      });
      push("A majority needs more than half the votes.", [], {
        result: count > n / 2 ? candidate : "None",
        count,
      });
      break;
    }
    case "product": {
      let hi = 1,
        lo = 1,
        best = -Infinity;
      a.forEach((x, i) => {
        const items = [x, x * hi, x * lo];
        if (!items.every(Number.isSafeInteger))
          throw Error("Use smaller values for exact integer products.");
        hi = Math.max(...items);
        lo = Math.min(...items);
        best = Math.max(hi, best);
        push("Compare a restart with both previous products.", [i], { i, hi, lo, best });
      });
      break;
    }
    case "spiral": {
      if (!Number.isInteger(width) || width < 1 || n % width !== 0)
        throw Error("Columns must divide the length.");
      let t = 0,
        b = n / width - 1,
        l = 0,
        r = width - 1;
      const order: number[] = [];
      function visit(row: number, col: number, side: string) {
        const i = row * width + col;
        order.push(a[i]!);
        push("Read the " + side + " edge.", [i], { row, col, t, b, l, r }, order);
        steps.at(-1)!.columns = width;
      }
      while (t <= b && l <= r) {
        for (let j = l; j <= r; j++) visit(t, j, "top");
        t++;
        for (let i = t; i <= b; i++) visit(i, r, "right");
        r--;
        if (t <= b) {
          for (let j = r; j >= l; j--) visit(b, j, "bottom");
          b--;
        }
        if (l <= r) {
          for (let i = b; i >= t; i--) visit(i, l, "left");
          l++;
        }
      }
      break;
    }
    case "transpose":
    case "matrix":
    case "turn": {
      if (!Number.isInteger(width) || width < 1 || n % width !== 0)
        throw Error("The column count must divide the number of entries.");
      const rows = n / width;
      const output: (number | null)[] = Array(n).fill(null);
      for (let i = 0; i < n; i++) {
        const r = Math.floor(i / width),
          c = i % width;
        if (mode === "matrix")
          push("Read across this row before moving down.", [i], {
            row: r,
            column: c,
            value: a[i]!,
          });
        else {
          const dest = c * rows + (mode === "transpose" ? r : rows - 1 - r);
          output[dest] = a[i]!;
          push(
            mode === "transpose"
              ? "Exchange the row and column indices."
              : "Move (" + r + ", " + c + ") to (" + c + ", " + (rows - 1 - r) + ") clockwise.",
            [i],
            { row: r, column: c, destination: dest },
          );
          steps.at(-1)!.rotated = output.slice();
        }
        steps.at(-1)!.columns = width;
      }
      break;
    }
    case "flag": {
      if (a.some((x) => ![0, 1, 2].includes(x)))
        throw Error("The partition requires only zeros, ones and twos.");
      let low = 0,
        mid = 0,
        high = n - 1;
      while (mid <= high) {
        const x = a[mid]!;
        push(
          x === 0
            ? "Swap with low and advance both cursors."
            : x === 1
              ? "One is classified. Advance mid."
              : "Swap with high and recheck the incoming item.",
          x === 0 ? [low, mid] : x === 1 ? [mid] : [mid, high],
          { low, mid, high },
        );
        if (x === 2) {
          [a[mid], a[high]] = [a[high]!, a[mid]!];
          high--;
        } else {
          if (x === 0) {
            [a[mid], a[low]] = [a[low]!, a[mid]!];
            low++;
          }
          mid++;
        }
      }
      push("The unclassified region is empty.", [], { low, mid, high });
      break;
    }
  }
  return steps;
}

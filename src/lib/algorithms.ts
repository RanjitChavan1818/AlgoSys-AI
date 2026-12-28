/** Pure step generators for the visualizer. No React, no DOM. */
export type AlgorithmId = "bubble" | "selection" | "insertion" | "linear" | "binary";
export interface Step {
  array: number[];
  comparing: number[];
  swapped: number[];
  sorted: number[];
  found?: number;
  range?: [number, number];
  message: string;
}
export interface AlgorithmInfo { id: AlgorithmId; name: string; kind: "sort" | "search"; time: { best: string; avg: string; worst: string }; space: string; summary: string }

export const algorithmInfo: Record<AlgorithmId, AlgorithmInfo> = {
  bubble: { id: "bubble", name: "Bubble Sort", kind: "sort", time: { best: "O(n)", avg: "O(n²)", worst: "O(n²)" }, space: "O(1)", summary: "Repeatedly swap neighbours that are out of order; the largest value bubbles to the end each pass." },
  selection: { id: "selection", name: "Selection Sort", kind: "sort", time: { best: "O(n²)", avg: "O(n²)", worst: "O(n²)" }, space: "O(1)", summary: "Find the smallest remaining value and place it at the front of the unsorted part." },
  insertion: { id: "insertion", name: "Insertion Sort", kind: "sort", time: { best: "O(n)", avg: "O(n²)", worst: "O(n²)" }, space: "O(1)", summary: "Take each value and slide it left into its place among the already sorted values." },
  linear: { id: "linear", name: "Linear Search", kind: "search", time: { best: "O(1)", avg: "O(n)", worst: "O(n)" }, space: "O(1)", summary: "Check each value from left to right until the target is found." },
  binary: { id: "binary", name: "Binary Search", kind: "search", time: { best: "O(1)", avg: "O(log n)", worst: "O(log n)" }, space: "O(1)", summary: "On sorted data, compare with the middle and discard the half that can't contain the target." },
};

const range = (a: number, b: number) => Array.from({ length: Math.max(0, b - a) }, (_, i) => a + i);

export function bubbleSteps(input: number[]): Step[] {
  const a = [...input]; const n = a.length; const steps: Step[] = []; const sorted: number[] = [];
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], message: "Start: we will compare neighbours and swap them if the left one is bigger." });
  for (let i = 0; i < n - 1; i++) {
    let any = false;
    for (let j = 0; j < n - 1 - i; j++) {
      steps.push({ array: [...a], comparing: [j, j + 1], swapped: [], sorted: [...sorted], message: `Compare ${a[j]} and ${a[j + 1]}.` });
      const left = a[j], right = a[j + 1];
      if (left !== undefined && right !== undefined && left > right) {
        [a[j], a[j + 1]] = [right, left]; any = true;
        steps.push({ array: [...a], comparing: [], swapped: [j, j + 1], sorted: [...sorted], message: `${a[j + 1]} is bigger, so swap them.` });
      }
    }
    sorted.unshift(n - 1 - i);
    if (!any) { sorted.splice(0, sorted.length, ...range(0, n)); steps.push({ array: [...a], comparing: [], swapped: [], sorted: [...sorted], message: "No swaps in this pass — the array is already sorted." }); return steps; }
    steps.push({ array: [...a], comparing: [], swapped: [], sorted: [...sorted], message: `Pass ${i + 1} done: ${a[n - 1 - i]} is in its final place.` });
  }
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: range(0, n), message: "Done! Every value is in order." });
  return steps;
}

export function selectionSteps(input: number[]): Step[] {
  const a = [...input]; const n = a.length; const steps: Step[] = []; const sorted: number[] = [];
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], message: "Start: each round we find the smallest unsorted value." });
  for (let i = 0; i < n - 1; i++) {
    let min = i;
    for (let j = i + 1; j < n; j++) {
      steps.push({ array: [...a], comparing: [min, j], swapped: [], sorted: [...sorted], message: `Is ${a[j]} smaller than the current minimum ${a[min]}?` });
      const value = a[j], smallest = a[min];
      if (value !== undefined && smallest !== undefined && value < smallest) min = j;
    }
    const first = a[i], minimum = a[min];
    if (min !== i && first !== undefined && minimum !== undefined) {
      [a[i], a[min]] = [minimum, first];
      steps.push({ array: [...a], comparing: [], swapped: [i, min], sorted: [...sorted], message: `Swap the minimum ${a[i]} into position ${i}.` });
    }
    sorted.push(i);
    steps.push({ array: [...a], comparing: [], swapped: [], sorted: [...sorted], message: `${a[i]} is locked in at position ${i}.` });
  }
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: range(0, n), message: "Done! Every value is in order." });
  return steps;
}

export function insertionSteps(input: number[]): Step[] {
  const a = [...input]; const n = a.length; const steps: Step[] = [];
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: n ? [0] : [], message: "Start: the first value alone counts as sorted." });
  for (let i = 1; i < n; i++) {
    let j = i;
    steps.push({ array: [...a], comparing: [j], swapped: [], sorted: range(0, i), message: `Pick ${a[i]} and slide it left into place.` });
    while (j > 0) {
      steps.push({ array: [...a], comparing: [j - 1, j], swapped: [], sorted: range(0, i), message: `Compare ${a[j - 1]} and ${a[j]}.` });
      const left = a[j - 1], right = a[j];
      if (left === undefined || right === undefined || left <= right) break;
      [a[j - 1], a[j]] = [right, left];
      steps.push({ array: [...a], comparing: [], swapped: [j - 1, j], sorted: range(0, i), message: `${a[j]} is bigger, so shift it right.` });
      j--;
    }
    steps.push({ array: [...a], comparing: [], swapped: [], sorted: range(0, i + 1), message: `The first ${i + 1} values are now sorted.` });
  }
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: range(0, n), message: "Done! Every value is in order." });
  return steps;
}

export function linearSteps(a: number[], target: number): Step[] {
  const steps: Step[] = [{ array: [...a], comparing: [], swapped: [], sorted: [], message: `Look for ${target} by checking each value in turn.` }];
  for (let i = 0; i < a.length; i++) {
    steps.push({ array: [...a], comparing: [i], swapped: [], sorted: [], message: `Is ${a[i]} equal to ${target}?` });
    if (a[i] === target) { steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], found: i, message: `Found ${target} at index ${i} after ${i + 1} checks.` }); return steps; }
  }
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], found: -1, message: `${target} is not in the array.` });
  return steps;
}

export function binarySteps(input: number[], target: number): Step[] {
  const a = [...input].sort((x, y) => x - y); const steps: Step[] = [];
  let lo = 0, hi = a.length - 1;
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], range: [lo, hi], message: `Binary search needs sorted data, so the array is sorted first. Look for ${target}.` });
  while (lo <= hi) {
    const mid = Math.floor((lo + hi) / 2);
    steps.push({ array: [...a], comparing: [mid], swapped: [], sorted: [], range: [lo, hi], message: `Middle of [${lo}..${hi}] is index ${mid} with value ${a[mid]}.` });
    if (a[mid] === target) { steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], range: [mid, mid], found: mid, message: `Found ${target} at index ${mid}.` }); return steps; }
    if ((a[mid] ?? 0) < target) { lo = mid + 1; steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], range: [lo, hi], message: `${a[mid]} < ${target}, so discard the left half.` }); }
    else { hi = mid - 1; steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], range: [lo, hi], message: `${a[mid]} > ${target}, so discard the right half.` }); }
  }
  steps.push({ array: [...a], comparing: [], swapped: [], sorted: [], found: -1, message: `${target} is not in the array.` });
  return steps;
}

export function buildSteps(id: AlgorithmId, array: number[], target: number): Step[] {
  switch (id) {
    case "bubble": return bubbleSteps(array);
    case "selection": return selectionSteps(array);
    case "insertion": return insertionSteps(array);
    case "linear": return linearSteps(array, target);
    case "binary": return binarySteps(array, target);
  }
}

export function randomArray(n = 10, max = 99): number[] {
  return Array.from({ length: n }, () => 5 + Math.floor(Math.random() * (max - 5)));
}

/** Parses "5, 3 8" into numbers; returns null when invalid. */
export function parseArray(text: string): number[] | null {
  const parts = text.split(/[\s,]+/).filter(Boolean);
  if (parts.length < 2 || parts.length > 20) return null;
  const nums = parts.map(Number);
  return nums.every((x) => Number.isInteger(x) && x >= 0 && x <= 999) ? nums : null;
}

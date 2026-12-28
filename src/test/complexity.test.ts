import { expect, it } from "vitest";
import { models, operations, memory, type Loop, type Memory } from "@/lib/complexity";

it("evaluates growth functions with base-two logarithms", () => {
  expect(Object.values(models).map((f) => f(4))).toEqual([1, 2, 2, 4, 8, 16, 64, 16, 24]);
  for (const f of Object.values(models)) {
    for (let i = 2; i <= 40; i++) {
      expect(Number.isFinite(f(i))).toBe(true);
      expect(f(i)).toBeGreaterThanOrEqual(f(i - 1));
    }
  }
});
it("counts body visits independently of loop bookkeeping", () => {
  for (let n = 1; n <= 8; n++)
    for (let m = 1; m <= 8; m++) {
      const expected: Record<Loop, number> = {
        single: n,
        separate: n + m,
        square: n * n,
        triangle: (n * (n - 1)) / 2,
        double: Math.ceil(Math.log2(n)),
        halve: Math.floor(Math.log2(n)),
        product: n * m,
        levels: n * Math.floor(Math.log2(n)),
        cube: n ** 3,
        subsets: 2 ** n,
        constant: 1,
        root: Math.floor(Math.sqrt(n)),
      };
      for (const key of Object.keys(expected) as Loop[]) {
        const frames = operations(key, n, m);
        expect(frames.at(-1)?.operations).toBe(expected[key]);
        expect(
          frames.every((f, i) => !i || [0, 1].includes(f.operations - frames[i - 1]!.operations)),
        ).toBe(true);
      }
      const triangle = operations("triangle", n, m).at(-1)!;
      expect([triangle.outer, triangle.inner]).toEqual([n, (n * (n - 1)) / 2]);
      const cube = operations("cube", n, m).at(-1)!;
      expect([cube.outer, cube.inner]).toEqual([n, n * n + n ** 3]);
    }
});
it("tracks peak simultaneous storage and unwinds stack frames", () => {
  for (let n = 1; n <= 8; n++) {
    const expected: Record<Memory, number> = {
      fixed: 2,
      array: n,
      both: n + 3,
      matrix: n * n,
      temp: n,
      stack: 1 + Math.floor(Math.log2(n)),
    };
    for (const key of Object.keys(expected) as Memory[]) {
      const steps = memory(key, n, 3);
      expect(steps.at(-1)?.current).toBe(0);
      expect(steps.at(-1)?.peak).toBe(expected[key]);
      expect(
        steps.every((f, i) => f.peak === Math.max(...steps.slice(0, i + 1).map((x) => x.current))),
      ).toBe(true);
    }
  }
  expect(memory("stack", 8, 3).map((x) => x.current)).toEqual([0, 1, 2, 3, 4, 4, 3, 2, 1, 0]);
  expect(memory("temp", 3, 3).map((x) => x.current)).toEqual([0, 3, 0, 3, 0, 3, 0]);
});
it("rejects oversized or fractional simulations", () => {
  for (const n of [-1, 0, 3.5, 9, Infinity]) {
    expect(operations("subsets", n, 2)).toEqual([]);
    expect(memory("matrix", n, 2)).toEqual([]);
  }
});

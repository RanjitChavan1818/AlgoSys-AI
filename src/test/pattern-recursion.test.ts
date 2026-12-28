import { expect, it } from "vitest";
import { patternRows, traceCalls } from "@/lib/pattern-recursion";

it("derives all shapes and preserves interior spaces", () => {
  const expected = {
    square: "***\n***\n***",
    right: "*\n**\n***",
    inverted: "***\n**\n*",
    pyramid: "  *\n ***\n*****",
    inverse: "*****\n ***\n  *",
    diamond: "  *\n ***\n*****\n ***\n  *",
    border: "***\n* *\n***",
    tent: "  *\n * *\n*****",
    butterfly: "*    *\n**  **\n******\n**  **\n*    *",
    numbers: "1\n1 2\n1 2 3",
    repeat: "1\n2 2\n3 3 3",
    floyd: "1\n2 3\n4 5 6",
    binary: "1\n01\n101",
    letters: "A\nAB\nABC",
    same: "A\nBB\nCCC",
    mirror: "  1\n 121\n12321",
    pascal: "1\n1 1\n1 2 1",
    continuous: "A\nBC\nDEF",
  };
  for (const [key, output] of Object.entries(expected)) {
    expect(
      patternRows(key, 3)
        .map((r) => r.text)
        .join("\n"),
    ).toBe(output);
    expect(patternRows(key, 1)).toHaveLength(1);
    expect(patternRows(key, 10)).toEqual([]);
  }
  expect(patternRows("continuous", 7)).toEqual([]);
  expect(patternRows("pascal", 9).at(-1)?.text).toBe("1 8 28 56 70 56 28 8 1");
});
it("records nested calls and matching returns, including repeated Fibonacci branches", () => {
  for (const mode of ["factorial", "sum", "fib"] as const) {
    const events = traceCalls(mode, 5);
    const active: number[] = [];
    for (const e of events) {
      const top = e.stack.at(-1)!;
      if (e.status === "Call") active.push(top.id);
      expect(e.stack.map((f) => f.id)).toEqual(active);
      if (e.status === "Return") expect(active.pop()).toBe(top.id);
    }
    expect(active).toEqual([]);
    expect(events.at(-1)?.value).toBe({ factorial: 120, sum: 15, fib: 5 }[mode]);
    if (mode === "fib")
      expect(
        events.filter((e) => e.status === "Call" && e.stack.at(-1)?.label === "fib(3)"),
      ).toHaveLength(2);
  }
  expect(traceCalls("factorial", 0).at(-1)?.value).toBe(1);
  expect(traceCalls("sum", 0).at(-1)?.value).toBe(0);
  expect(traceCalls("fib", 7)).toEqual([]);
  expect(traceCalls("factorial", -1)).toEqual([]);
});
it("shrinks the search interval and rejects invalid data", () => {
  const a = [-3, 0, 4, 7, 12];
  for (let t = -5; t <= 14; t++)
    expect(traceCalls("search", t, a).at(-1)?.value).toBe(a.indexOf(t));
  expect(traceCalls("search", 4, []).at(-1)?.value).toBe(-1);
  expect(traceCalls("search", 4, [5, 2])).toEqual([]);
  expect(traceCalls("search", 0, Array(17).fill(1))).toEqual([]);
  expect(traceCalls("search", 0, [NaN])).toEqual([]);
});

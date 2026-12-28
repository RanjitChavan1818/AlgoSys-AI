import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { arrayFrames, initial, labs, type Mode, type Settings } from "@/lib/array-lab";
import { ArrayLab } from "@/components/course/ArrayLab";

const last = (mode: Mode, input: Partial<Settings> = {}) =>
  arrayFrames({ ...initial(mode), ...input }).at(-1)!;
describe("Array simulations", () => {
  it.each(Object.keys(labs) as Mode[])("%s records valid snapshots", (mode) => {
    const config = initial(mode),
      seq = arrayFrames(config);
    expect(seq.length).toBeGreaterThan(0);
    for (const s of seq) {
      expect(s.operation).toBeTruthy();
      expect(s.active.every((i) => i >= 0 && i < s.cells.length)).toBe(true);
    }
    expect(seq).toEqual(arrayFrames(config));
  });
  it("handles insert boundaries, deletion and replacement", () => {
    expect(last("insert", { text: "5", index: 0 }).cells).toEqual([7, 5]);
    expect(last("insert", { text: "5", index: 1 }).cells).toEqual([5, 7]);
    expect(last("delete", { text: "3", index: 0 }).cells).toEqual([]);
    expect(last("update", { text: "1 2 3" }).cells).toEqual([1, 2, 7]);
    expect(() => last("insert", { index: 10 })).toThrow();
  });
  it("checks addresses, sums, rotation and empty ranges", () => {
    expect(last("memory", { text: "3 1 1" }).vars["address"]).toBe(1008);
    expect(last("traverse", { text: "3 -2 4" }).vars["sum"]).toBe(5);
    expect(last("prefix", { text: "3 -2 4" }).aux).toEqual([0, 3, 1, 5]);
    expect(last("rotate", { text: "1 2 3", width: 5 }).cells).toEqual([3, 1, 2]);
    expect(last("reverse", { text: "2 7 0" }).cells).toEqual([0, 7, 2]);
    expect(() => last("window", { width: 0 })).toThrow();
  });
  it("uses valid search invariants", () => {
    expect(() => last("binary", { text: "3 2 1" })).toThrow();
    expect(last("binary").vars["result"]).toBe(4);
    expect(last("linear", { value: -9 }).vars["result"]).toBe(-1);
    expect(last("pair").vars["sum"]).toBe(10);
    expect(last("pair", { text: "5" }).operation).toMatch(/No distinct/);
  });
  it("preserves negative optima and matrix orientation", () => {
    expect(last("window", { text: "-8 -2 -5", width: 2 }).vars["best"]).toBe(-7);
    expect(last("kadane", { text: "-8 -2 -5" }).vars["best"]).toBe(-2);
    expect(last("turn", { text: "1 2 3 4 5 6" }).rotated).toEqual([4, 1, 5, 2, 6, 3]);
    expect(last("flag", { text: "2 2 1 0 0" }).cells).toEqual([0, 0, 1, 2, 2]);
    expect(() => last("flag", { text: "2 3" })).toThrow();
  });
  it("supports manual stepping and reset after a custom input", () => {
    render(<ArrayLab defaultMode="traverse" />);
    fireEvent.change(screen.getByLabelText("Values"), { target: { value: "8 9" } });
    fireEvent.click(screen.getByLabelText("Next step"));
    expect(screen.getByText("17")).toBeInTheDocument();
    fireEvent.click(screen.getByText("Reset"));
    expect(screen.queryByText("17")).toBeNull();
  });
});

it("checks rectangular traversals and narrow boundaries", () => {
  const grid = { text: "1 2 3 4 5 6", width: 3 };
  expect(last("transpose", grid).rotated).toEqual([1, 4, 2, 5, 3, 6]);
  expect(last("spiral", grid).aux).toEqual([1, 2, 3, 6, 5, 4]);
  expect(last("spiral", { ...grid, width: 1 }).aux).toEqual([1, 2, 3, 4, 5, 6]);
  expect(() => last("spiral", { ...grid, width: 4 })).toThrow();
});
it("checks edge cases in new array labs", () => {
  expect(last("vote", { text: "1 2 1 2" }).vars["result"]).toBe("None");
  expect(last("vote", { text: "1 2 1" }).vars["result"]).toBe(1);
  expect(last("zeros", { text: "0 4 0 -1" }).cells).toEqual([4, -1, 0, 0]);
  expect(last("suffix", { text: "1 2 3" }).aux).toEqual([6, 5, 3, 0]);
  expect(last("product").vars["best"]).toBe(24);
  expect(last("ranges").vars["count"]).toBe(6);
  expect(last("frequency").vars["count(4)"]).toBe(3);
  expect(last("variable", { text: "2 3 1 2 4 3" }).vars["best"]).toBe(2);
  expect(() => last("variable", { text: "4 -1" })).toThrow();
  expect(() => last("window", { text: "" })).toThrow();
  expect(last("rotate", { text: "1 2 3", width: 1000000 }).cells).toEqual([2, 3, 1]);
});

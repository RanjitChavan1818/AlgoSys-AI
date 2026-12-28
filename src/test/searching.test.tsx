import { describe, it, expect } from "vitest";
import { screen, render, fireEvent } from "@testing-library/react";
import { modes, searchRuns, type SearchMode } from "@/lib/search-lab";
import { SearchLab, SearchComparison } from "@/components/course/SearchLab";

const end = (mode: SearchMode, a: number[], x: number) => searchRuns(mode, a, x)[0]!.frames.at(-1)!;
describe("Searching", () => {
  it.each(Object.keys(modes) as SearchMode[])("%s has valid line highlights", (mode) => {
    const runs = searchRuns(mode, mode === "descending" ? [9, 7, 3, 1] : [1, 3, 7, 9], 7);
    for (const r of runs) for (const f of r.frames) expect(r.code[f.line]).toBeTruthy();
  });
  it("counts real probes rather than animation frames", () => {
    const a = [1, 2, 3, 4, 5, 6, 7];
    expect(searchRuns("compare", a, 7).map((r) => r.frames.at(-1)!.count)).toEqual([7, 3]);
    expect(end("linear", a, 0).count).toBe(7);
    expect(end("binary", a, 4).count).toBe(1);
    expect(end("binary", [], 9).count).toBe(0);
  });
  it("checks ordering and rotation assumptions", () => {
    expect(() => searchRuns("binary", [9, 4, 8], 4)).toThrow(/sorted/);
    expect(() => searchRuns("compare", [3, 1], 3)).toThrow();
    expect(() => searchRuns("rotated", [2, 1, 3], 1)).toThrow();
    expect(() => searchRuns("rotated", [1, 1], 1)).toThrow();
    expect(end("linear", [9, 4, 8], 4).result).toBe(1);
  });
  it("checks half-open bounds and duplicate runs against linear oracles", () => {
    for (const a of [[], [1], [2, 2, 2], [-1, 1, 1, 2, 2, 4]])
      for (let x = -2; x < 6; x++) {
        expect(end("first", a, x).result).toBe(a.indexOf(x));
        expect(end("last", a, x).result).toBe(a.lastIndexOf(x));
        expect(end("lower", a, x).result).toBe(a.filter((v) => v < x).length);
        expect(end("upper", a, x).result).toBe(a.filter((v) => v <= x).length);
      }
  });
  it("searches every pivot and excludes missing keys", () => {
    const base = [-3, -2, 0, 4, 7, 9, 12];
    for (let i = 0; i < base.length; i++) {
      const a = base.slice(i).concat(base.slice(0, i));
      for (const x of [...base, -5, 1, 14]) expect(end("rotated", a, x).result).toBe(a.indexOf(x));
    }
  });
  it("returns the first feasible speed", () => {
    expect(end("answer", [3, 6, 7, 11], 8).result).toBe(4);
    expect(end("answer", [1], 1).result).toBe(1);
    expect(() => searchRuns("answer", [1, 2], 1)).toThrow();
  });
  it("lets learners control playback and rejects invalid edits", () => {
    render(<SearchLab initial="binary" />);
    fireEvent.click(screen.getByText("Next"));
    fireEvent.click(screen.getByText("Play"));
    fireEvent.click(screen.getByText("Pause"));
    fireEvent.click(screen.getByText("Reset"));
    fireEvent.click(screen.getByText("Random array"));
    expect(screen.queryByRole("alert")).toBeNull();
    fireEvent.change(screen.getByLabelText(/Array ·/), { target: { value: "4 3" } });
    expect(screen.getByRole("alert").textContent).toContain("sorted");
  });
});

describe("Searching lesson examples", () => {
  it("replays the worked traces and boundary inputs", () => {
    expect(end("linear", [15, 8, 23, 4, 19], 4)).toMatchObject({
      count: 4,
      result: 3,
      visited: [0, 1, 2, 3],
    });
    expect(end("binary", [2, 5, 8, 12, 16, 23, 38, 56], 23)).toMatchObject({
      count: 2,
      result: 5,
      visited: [3, 5],
    });
    expect(end("descending", [56, 38, 23, 16, 12, 8, 5, 2], 23).result).toBe(2);
    expect(() => end("descending", [1, 2], 1)).toThrow();
    for (const n of [0, 1, 2, 3, 4, 19, 1000000, 2147483647])
      expect(end("sqrt", [], n).result).toBe(Math.floor(Math.sqrt(n)));
    expect(() => end("sqrt", [], -1)).toThrow();
    expect(end("answer", [2147483647, 2147483647], 2).result).toBe(2147483647);
    for (const mode of ["linear", "binary"] as const) {
      for (const a of [[], [-1], [-2147483648, -1, 0, 2147483647]])
        for (const x of [...a, -3, 1]) expect(end(mode, a, x).result).toBe(a.indexOf(x));
    }
  });
  it("compares identical inputs and models worst-case growth", () => {
    const view = render(<SearchComparison />);
    fireEvent.change(view.getByLabelText("Input preset"), {
      target: { value: "Duplicate elements" },
    });
    const slider = view.getByLabelText("Execution step") as HTMLInputElement;
    fireEvent.change(slider, { target: { value: slider.max } });
    expect(view.getAllByText(/Found at index/)).toHaveLength(2);
    fireEvent.change(view.getByLabelText(/Worst-case probes/), { target: { value: "1024" } });
    expect(view.getByText("Binary / 11")).toBeTruthy();
  });
});

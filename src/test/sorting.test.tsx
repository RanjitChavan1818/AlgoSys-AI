import { describe, it, expect } from "vitest";
import { render, fireEvent, screen, cleanup } from "@testing-library/react";
import { SortComparison, SortLab } from "@/components/course/SortLab";
import { ids, sortTrace, lines, parseSort, sample } from "@/lib/sort-lab";

describe("Sorting", () => {
  it.each(ids)("%s agrees with numeric reference sort", (id) => {
    const inputs = [
      [],
      [1],
      [0, 0, 0],
      [-8, 0, -1, 4, -8],
      [1, 2, 3, 4],
      [5, 4, 3, 2, 1],
      ...Array.from({ length: 40 }, (_, seed) =>
        Array.from({ length: seed % 21 }, (_, i) => ((i * seed * 13 + i * i) % 19) - 9),
      ),
    ];
    for (const a of inputs) {
      const copy = [...a];
      const frames = sortTrace(id, a);
      expect(frames.at(-1)!.a).toEqual([...a].sort((x, y) => x - y));
      expect(a).toEqual(copy);
      expect(
        frames.every(
          (f) =>
            lines[id][f.line] &&
            f.active.every((i) => i >= 0 && i < a.length) &&
            f.writes >= 2 * f.swaps,
        ),
      ).toBe(true);
      expect(frames.at(-1)!.sorted).toHaveLength(a.length);
    }
  });
  it.each(["last", "first", "median", "random"] as const)("supports %s pivot", (pivot) => {
    for (const a of [[2, 2, 1, 0], [-2, 6, 1, 1, 5], [], [1], [9, 8, 7, 6, 5, 4, 3, 2, 1]]) {
      expect(sortTrace("quick", a, pivot, () => 0.7).at(-1)!.a).toEqual(
        [...a].sort((x, y) => x - y),
      );
    }
  });
  it("counts operations separately", () => {
    expect(sortTrace("bubble", [3, 2, 1]).at(-1)).toMatchObject({
      comparisons: 3,
      swaps: 3,
      writes: 6,
    });
    expect(sortTrace("bubble", [1, 2, 3]).at(-1)!.comparisons).toBe(2);
    expect(sortTrace("selection", [3, 2, 1]).at(-1)).toMatchObject({
      comparisons: 3,
      swaps: 1,
      writes: 2,
    });
    expect(sortTrace("insertion", [3, 2, 1]).at(-1)).toMatchObject({
      comparisons: 3,
      shifts: 3,
      writes: 5,
      swaps: 0,
    });
    expect(sortTrace("merge", [2, 1]).at(-1)).toMatchObject({ comparisons: 1, writes: 4 });
    expect(sortTrace("heap", [1, 2]).at(-1)).toMatchObject({ comparisons: 1, writes: 4 });
    expect(sortTrace("quick", [1, 2]).at(-1)).toMatchObject({ comparisons: 1, writes: 0 });
  });
  it("handles custom inputs", () => {
    expect(parseSort("")).toEqual([]);
    expect(parseSort("-1, 0, 2")).toEqual([-1, 0, 2]);
    expect(() => parseSort("5 nope")).toThrow();
    expect(sample(8, "Duplicates")[0] !== undefined).toBe(true);
  });
  it("supports playback and input reset", () => {
    render(<SortLab algorithm="merge" />);
    fireEvent.click(screen.getByText("Next"));
    fireEvent.click(screen.getByText("Play"));
    fireEvent.click(screen.getByText("Pause"));
    fireEvent.click(screen.getByText("Reset"));
    fireEvent.change(screen.getByLabelText(/Array ·/), { target: { value: "" } });
    fireEvent.click(screen.getByText("Generate array"));
    expect(screen.getByText(/Step 1 \//)).toBeTruthy();
    cleanup();
  });
  it("compares selected algorithms", () => {
    render(<SortComparison />);
    expect(screen.getAllByRole("row")).toHaveLength(7);
    fireEvent.click(screen.getByLabelText("Heap"));
    expect(screen.getAllByRole("row")).toHaveLength(6);
    cleanup();
  });
});

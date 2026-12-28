import { describe, it, expect } from "vitest";
import { fireEvent, render, screen, cleanup } from "@testing-library/react";
import {
  defaults,
  instructions,
  layouts,
  listTrace,
  operations,
  type Layout,
  type Op,
  type Settings,
  type ListFrame,
  type Ref,
} from "@/lib/list-lab";
import { ListLab } from "@/components/course/ListLab";
const last = (op: Op, patch: Partial<Settings> = {}) =>
  listTrace({ ...defaults(op), ...patch }).at(-1)!;
function traverse(f: ListFrame, circular = false) {
  let p: Ref = f.pointers["head"] ?? null,
    prev: Ref = circular ? (f.pointers["tail"] ?? null) : null;
  const ids: number[] = [];
  while (p !== null && !ids.includes(p)) {
    const cell = f.nodes[p]!;
    expect(cell.live).toBe(true);
    if (f.double) expect(cell.prev).toBe(prev);
    ids.push(p);
    prev = p;
    p = cell.next;
  }
  expect(p).toBe(circular ? f.pointers["head"] : null);
  expect(ids.at(-1) ?? null).toBe(f.pointers["tail"]);
  expect(ids.length).toBe(f.nodes.filter((n) => n.live).length);
  return ids.map((i) => f.nodes[i]!.value);
}
describe("Linked nodes", () => {
  it.each(Object.keys(operations) as Op[])("%s records real references", (op) => {
    const seq = listTrace(defaults(op));
    expect(seq.length).toBeGreaterThan(1);
    for (const f of seq) {
      expect(instructions[op][f.line]).toBeTruthy();
      expect(f.nodes.every((c) => [c.next, c.prev].every((x) => x === null || f.nodes[x]))).toBe(
        true,
      );
    }
  });
  it.each(Object.keys(layouts) as Layout[])(
    "%s maintains endpoints and reciprocal edges",
    (layout) => {
      const ring = layout === "ring" || layout === "both";
      for (const a of [[], [1], [2, 1], [3, 3, -1, 0]]) {
        const text = a.join(" ");
        for (let pos = 0; pos <= a.length; pos++) {
          expect(traverse(last("insert", { text, pos, layout, value: 9 }), ring)).toEqual([
            ...a.slice(0, pos),
            9,
            ...a.slice(pos),
          ]);
          if (pos < a.length)
            expect(traverse(last("remove", { text, pos, layout }), ring)).toEqual([
              ...a.slice(0, pos),
              ...a.slice(pos + 1),
            ]);
        }
        for (const op of ["reverse", "recursive"] as const)
          expect(traverse(last(op, { text, layout }), ring)).toEqual([...a].reverse());
      }
    },
  );
  it("checks cycle identity and repairs every entry", () => {
    for (let pos = -1; pos < 4; pos++) {
      const f = last("cycle", { pos, text: "3 3 3 3" });
      expect(traverse(f)).toEqual([3, 3, 3, 3]);
      if (pos >= 0) expect(f.pointers["entry"]).toBe(pos);
    }
    expect(last("cycle", { pos: 0, text: "1" }).message).toContain("length 1");
    expect(last("intersect", { pos: -1, text: "1", other: "1" }).message).toBe("No intersection");
    expect(last("intersect", { pos: 0, other: "" }).message).toContain("N0");
  });
  it("handles empty lists, invalid indices and complete groups", () => {
    expect(() => last("remove", { text: "", pos: 0 })).toThrow();
    expect(() => last("insert", { pos: -1 })).toThrow();
    expect(() => last("nth", { k: 0 })).toThrow();
    expect(() => last("merge", { other: "3 1" })).toThrow();
    expect(traverse(last("groups", { text: "1 2 3 4 5", k: 2 }))).toEqual([2, 1, 4, 3, 5]);
    expect(last("middle", { text: "1 2" }).pointers["slow"]).toBe(1);
    expect(last("nth", { text: "1 2", k: 2 }).pointers["follow"]).toBe(0);
    expect(last("palindrome", { text: "" }).message).toBe("Palindrome");
    expect(last("palindrome", { text: "1 2" }).message).toBe("Not a palindrome");
  });
  it("splices sorted runs and simulates circular elimination", () => {
    expect(traverse(last("sort", { text: "3 -1 2 2 -5" }))).toEqual([-5, -1, 2, 2, 3]);
    expect(traverse(last("merge", { text: "-2 1", other: "-2 3" }))).toEqual([-2, -2, 1, 3]);
    expect(last("josephus", { text: "1 2 3 4 5", k: 2 }).output).toEqual([2, 4, 1, 5, 3]);
    expect(last("round", { text: "3 5", k: 5 }).output).toEqual([3, 5, 3, 5, 3]);
  });
  it("supports scrubbing and editing", () => {
    render(<ListLab initial="insert:double" />);
    fireEvent.click(screen.getByText("Play"));
    fireEvent.click(screen.getByText("Pause"));
    fireEvent.click(screen.getByText("Next"));
    fireEvent.click(screen.getByText("Reset"));
    fireEvent.change(screen.getByLabelText(/Position/), { target: { value: "-1" } });
    expect(screen.getByRole("alert")).toBeTruthy();
    cleanup();
  });
});

import { describe, it, expect } from "vitest";
import { render, fireEvent, screen, cleanup } from "@testing-library/react";
import { StructureLab } from "@/components/course/StructureLab";
import { stackChoices, stackTrace } from "@/lib/structure-lab";
import { lessonContext } from "@/lib/tutor-policy";
describe("Stack and tutoring", () => {
  it.each(Object.keys(stackChoices))("%s has an executable example", (mode) => {
    const [, text, k] = stackChoices[mode]!;
    expect(stackTrace(mode, text, k ?? 0).length).toBeGreaterThan(1);
  });
  it("isolates small talk", () => {
    expect(lessonContext("hello", "Stack")).toBe(false);
    expect(lessonContext("What is a queue?", "Stack")).toBe(false);
    expect(lessonContext("Explain this concept", "Stack")).toBe(true);
    expect(lessonContext("How does push work?", "Stack push")).toBe(true);
  });
  it("handles failures and operator order", () => {
    const end = (m: string, t: string) => stackTrace(m, t, 1).at(-1)!;
    expect(end("Bounded stack", "P 4 5 P").counts["rejected"]).toBe(2);
    expect(end("Brackets", "([)]").output).toBe("Invalid");
    expect(end("Infix to postfix", "A^B^C").output).toBe("A B C ^ ^");
    expect(end("Infix to prefix", "A+B*C").output).toBe("+ A * B C");
    expect(end("Histogram", "2 1 5 6 2 3").output).toBe("10");
    expect(end("Stock span", "4 4 1 5").output).toBe("1 2 1 4");
    expect(end("Next greater", "1 1 3").output).toBe("3 3 NONE");
  });
  it("controls playback", () => {
    render(<StructureLab initial="Stack" />);
    fireEvent.click(screen.getByText("Play"));
    fireEvent.click(screen.getByText("Pause"));
    fireEvent.click(screen.getByText("Next"));
    fireEvent.click(screen.getByText("Reset"));
    cleanup();
  });
});

import { queueChoices, queueTrace } from "@/lib/queue-lab";
it.each(Object.keys(queueChoices))("queue example %s", (m) => {
  const [, s, k] = queueChoices[m]!;
  expect(queueTrace(m, s, k ?? 0).length).toBeGreaterThan(1);
});
it("checks service order and wraparound", () => {
  const end = (m: string, s: string, k = 2) => queueTrace(m, s, k).at(-1)!;
  expect(end("Circular queue", "3 1 P 4").rows[0]?.items).toEqual([4, 1]);
  expect(end("Linear queue", "3 1 P 4").counts["rejected"]).toBe(1);
  expect(end("Min heap", "4 2 1 P P P").output).toBe("1 2 4");
  expect(end("Josephus", "1 2 3 4").output).toBe("2 4 3 1");
  expect(end("BFS", "0-1 0-2 1-2").output).toBe("0 1 2");
  expect(end("Window maximum", "4 1 3 2").output).toBe("4 3 3");
});

import { treeChoices, treeTrace } from "@/lib/tree-lab";
it.each(Object.keys(treeChoices))("tree example %s", (m) => {
  const [, s, k] = treeChoices[m]!;
  const frames = treeTrace(m, s, k ?? 0);
  expect(frames.length).toBeGreaterThan(1);
  for (const f of frames)
    for (const v of f.nodes)
      if (v.parent !== undefined) expect(f.nodes.some((n) => n.id === v.parent)).toBe(true);
});
it("validates trees and restores Morris threads", () => {
  const end = (m: string, s: string, k = 0) => treeTrace(m, s, k).at(-1)!;
  for (const s of ["3 2 1", "3 1 2", "1 2 3", "1 3 2"])
    expect(end("AVL insert", s).nodes.find((n) => n.parent === undefined)?.label).toBe("2");
  for (const order of ["Inorder", "Preorder"])
    for (const s of ["2 1 3", "5 1 8 null 3 6", "1 2 null 3"]) {
      const f = end("Morris " + order.toLowerCase(), s);
      expect(f.output).toBe(end(order, s).output);
      expect(f.links).toEqual([]);
    }
  expect(end("Diameter", "2 1 3 null 4").output).toBe("3");
  expect(end("Max path sum", "-4 -5 -2").output).toBe("-2");
  expect(end("Validate BST", "10 6 13 null 11").output).toBe("Invalid");
  expect(end("Zigzag", "1 2 3 4 5").output).toBe("1 3 2 4 5");
  expect(end("LCA", "4 1 6 2 3 / 2 3").output).toBe("1");
  for (const key of [3, 2, 5])
    expect(end("BST delete", "5 2 3 7 6", key).nodes.map((n) => n.label)).toEqual(
      ["2", "3", "5", "6", "7"].filter((v) => +v !== key),
    );
});

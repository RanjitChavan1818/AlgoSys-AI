import { it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { action, resume, destination } from "@/components/course/CoursePage";
import { Lab, Trace } from "@/components/course/Trace";
import type { Chapter, Lesson } from "@/types/course";
it("keeps resume and completion distinct", () => {
  const lessons = [{ slug: "for" }, { slug: "while" }] as Lesson[];
  const chapter = { slug: "loops", progress: 0, lessons } as Chapter;
  expect(action(chapter)).toBe("Start Learning");
  Object.assign(lessons[1]!, { visited: true, current: true });
  expect(action(chapter)).toBe("Continue Learning");
  expect(resume(chapter).slug).toBe("while");
  expect(destination("loops", "while").search).toEqual({ lesson: "while" });
  expect(action({ ...chapter, progress: 100 })).toBe("Review Topic");
});
it("changes the input to the accumulator lab", () => {
  render(<Lab id={6} />);
  fireEvent.change(screen.getAllByRole("slider")[0]!, { target: { value: "3" } });
  expect(screen.getByText("i = 3 · sum = 6")).toBeInTheDocument();
  expect(screen.queryByText("i = 4 · sum = 10")).toBeNull();
});
it("steps a trace forward and resets it", () => {
  render(
    <Trace
      example={{
        lines: ["Print seven."],
        code: "print(7)",
        stdin: "",
        output: "7",
        steps: [
          { frame: "main", line: 1, event: "line", values: {}, output: "" },
          { frame: "main", line: 1, event: "return", values: {}, output: "7" },
        ],
      }}
    />,
  );
  fireEvent.click(screen.getByText("Next"));
  expect(screen.getByText(/Returning from frame/)).toBeInTheDocument();
  fireEvent.click(screen.getByText("Reset"));
  expect(screen.getByText(/Before line 1/)).toBeInTheDocument();
});
it("renders every chapter lab at both input boundaries", () => {
  const { rerender } = render(<Lab id={1} />);
  for (let id = 1; id <= 14; id++) {
    rerender(<Lab key={id} id={id} />);
    const slider = screen.getAllByRole("slider")[0]!;
    for (const n of [1, 10]) {
      fireEvent.change(slider, { target: { value: String(n) } });
      expect(screen.getByText("n = " + n)).toBeInTheDocument();
    }
  }
});
it("steps through composite elimination", () => {
  render(<Lab id={8} />);
  fireEvent.click(screen.getByRole("button", { name: "Mark multiples" }));
  expect(screen.getByText("4")).toHaveClass("line-through");
  expect(screen.getByText("5")).not.toHaveClass("line-through");
});

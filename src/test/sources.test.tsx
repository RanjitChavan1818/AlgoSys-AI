import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it } from "vitest";
import { Sources } from "@/components/ai/Sources";

it("renders three primary resources and expands additional validated links", () => {
  const items = ["binary-search", "two-sum", "max-subarray", "valid-anagram"].map((id, i) => ({
    kind: "practice" as const,
    label: "S" + (i + 1),
    title: id,
    route: "/practice/" + id,
  }));
  const view = render(<Sources items={items} />);
  expect(view.container.querySelectorAll("nav > a")).toHaveLength(3);
  fireEvent.click(screen.getByText(/More sources/));
  expect(screen.getByText("valid-anagram").closest("a")?.getAttribute("href")).toBe(
    "/practice/valid-anagram",
  );
});
it("keeps empty or unsafe resources out of the transcript", () => {
  const view = render(<Sources items={[]} />);
  expect(view.container.childElementCount).toBe(0);
  view.rerender(
    <Sources items={[{ label: "S1", title: "bad", kind: "lesson", route: "//outside.test" }]} />,
  );
  expect(view.container.childElementCount).toBe(0);
});

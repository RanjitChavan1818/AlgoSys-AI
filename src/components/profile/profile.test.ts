import { expect, it } from "vitest";
import { calendarDays } from "./Statistics";
import { validProfileLink, normalize } from "./EditProfile";
it("uses calendar dates across leap days", () => {
  expect(calendarDays("2024-02-28", "2024-03-01")).toEqual([
    "2024-02-28",
    "2024-02-29",
    "2024-03-01",
  ]);
  expect(calendarDays("2025-10-01", "2026-09-30")).toHaveLength(365);
});
it("normalizes skill labels", () =>
  expect(normalize("  Machine   LEARNING ")).toBe("machine learning"));
it("rejects lookalike links and unsafe schemes", () => {
  expect(validProfileLink("github", "https://github.com.evil.com")).toBe(false);
  expect(validProfileLink("portfolio", "javascript:alert(1)")).toBe(false);
  expect(validProfileLink("linkedin", "https://www.linkedin.com/in/student")).toBe(true);
});

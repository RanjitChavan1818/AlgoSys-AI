import { describe, expect, it } from "vitest";
import {
  judgeCases,
  normalizeOutput,
  validateExecutionResult,
  type ExecutedCase,
} from "@/lib/judge";
const sumCases = (actual: string[]): ExecutedCase[] =>
  ["8", "0", "2000000000"].map((expected, i) => ({
    expected,
    actual: actual[i] ?? "",
    status: "Executed",
  }));
describe("Required execution output validation (provider-result unit tests, not live compilation)", () => {
  it("accepts only when every required output including boundaries matches", () =>
    expect(judgeCases(sumCases(["8", "0", "2000000000"]))).toBe("Accepted"));
  it("rejects subtraction instead of addition", () =>
    expect(judgeCases(sumCases(["2", "0", "0"]))).toBe("Wrong Answer"));
  it("rejects hardcoded zero", () =>
    expect(judgeCases(sumCases(["0", "0", "0"]))).toBe("Wrong Answer"));
  it("rejects failure on a hidden boundary despite passing samples", () =>
    expect(judgeCases(sumCases(["8", "0", "0"]))).toBe("Wrong Answer"));
  it.each([
    "Compilation Error",
    "Runtime Error",
    "Time Limit Exceeded",
    "Memory Limit Exceeded",
  ] as const)("preserves %s from execution provider", (status) =>
    expect(judgeCases([{ expected: "8", actual: "", status }])).toBe(status),
  );
  it("never accepts an empty suite", () =>
    expect(() => judgeCases([])).toThrow("No required test cases"));
  it("normalizes CRLF and trailing newlines but preserves meaningful spaces", () => {
    expect(normalizeOutput("a\r\nb\n")).toBe("a\nb");
    expect(judgeCases([{ expected: "1 2", actual: "12", status: "Executed" }])).toBe(
      "Wrong Answer",
    );
  });
  const row = {
    passed: true,
    input: "3",
    expected: "3",
    actual: "3",
    stdout: "",
    stderr: "",
    message: "",
    exitCode: 0,
  };
  const verified = {
    tests: [row],
    status: "Accepted",
    passed: 2,
    total: 2,
    executed: 2,
    hiddenFailure: false,
    xpEarned: 15,
  };
  it("requires a complete submission", () => {
    expect(validateExecutionResult(verified).status).toBe("Accepted");
    for (const patch of [
      { passed: 1 },
      { executed: 1 },
      { tests: [] },
      { hiddenFailure: true },
      { status: "Wrong Answer" },
      { tests: [{ ...row, hidden: true }] },
      { tests: [{ ...row, passed: false }] },
    ])
      expect(() => validateExecutionResult({ ...verified, ...patch })).toThrow();
    expect(() => validateExecutionResult(verified, "run")).toThrow();
  });
  it("keeps sample verdicts separate from submission credit", () => {
    const samples = {
      ...verified,
      status: "All sample test cases passed.",
      total: 1,
      executed: 1,
      passed: 1,
      xpEarned: 0,
    };
    expect(validateExecutionResult(samples, "run").passed).toBe(1);
    expect(() => validateExecutionResult(samples, "submit")).toThrow();
    expect(() => validateExecutionResult({ ...samples, xpEarned: 15 }, "run")).toThrow();
  });
  it("rejects rewards on failed runs and accepts only the public portion of a hidden failure", () => {
    const failed = { ...verified, status: "Wrong Answer", passed: 1, hiddenFailure: true };
    expect(() => validateExecutionResult(failed)).toThrow();
    expect(validateExecutionResult({ ...failed, xpEarned: 0 }).tests).toEqual([row]);
    expect(() =>
      validateExecutionResult({ ...failed, xpEarned: 0, tests: [{ ...row, hidden: true }] }),
    ).toThrow();
  });
});

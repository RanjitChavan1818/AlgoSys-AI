import { z } from "zod";
export const submissionStatuses = [
  "Accepted",
  "Wrong Answer",
  "Compilation Error",
  "Runtime Error",
  "Time Limit Exceeded",
  "Memory Limit Exceeded",
  "Output Limit Exceeded",
  "All sample test cases passed.",
  "Custom test passed.",
] as const;
// Policy: normalize CRLF and trim trailing whitespace only; preserve internal spaces, lines, case and numeric values.
export const normalizeOutput = (output: string) => output.replace(/\r\n/g, "\n").trimEnd();
export interface ExecutedCase {
  expected: string;
  actual: string;
  status:
    | "Executed"
    | "Compilation Error"
    | "Runtime Error"
    | "Time Limit Exceeded"
    | "Memory Limit Exceeded";
}
export function judgeCases(cases: ExecutedCase[]) {
  if (!cases.length) throw new Error("No required test cases were executed.");
  const failure = cases.find((t) => t.status !== "Executed");
  if (failure) return failure.status;
  return cases.every((t) => normalizeOutput(t.actual) === normalizeOutput(t.expected))
    ? "Accepted"
    : "Wrong Answer";
}
const metrics = {
  timeMs: z.number().nonnegative().optional(),
  memoryKb: z.number().nonnegative().optional(),
};
const schema = z.object({
  status: z.enum(submissionStatuses),
  xpEarned: z.number().int().nonnegative(),
  ...metrics,
  passed: z.number().int().nonnegative(),
  total: z.number().int().positive(),
  executed: z.number().int().positive(),
  hiddenFailure: z.boolean(),
  tests: z
    .array(
      z
        .object({
          passed: z.boolean(),
          input: z.string(),
          actual: z.string(),
          expected: z.string(),
          message: z.string(),
          stdout: z.string(),
          stderr: z.string(),
          exitCode: z.number().int().nullable(),
          line: z.number().int().positive().optional(),
          column: z.number().int().positive().optional(),
          ...metrics,
        })
        .strict(),
    )
    .nonempty(),
});
export type VerifiedResult = z.infer<typeof schema>;
export function validateExecutionResult(
  value: unknown,
  mode: "run" | "submit" | "custom" = "submit",
) {
  const r = schema.parse(value);
  const success = r.status === "Accepted" || r.status.endsWith("passed.");
  const expected =
    mode === "submit"
      ? "Accepted"
      : mode === "run"
        ? "All sample test cases passed."
        : "Custom test passed.";
  const visible = r.tests.filter((t) => t.passed).length;
  if (
    r.passed > r.executed ||
    r.executed > r.total ||
    r.tests.length > r.executed ||
    r.passed < visible ||
    r.passed - visible > r.executed - r.tests.length ||
    r.tests.some((t) => t.passed && t.exitCode !== 0) ||
    (mode === "submit"
      ? r.total <= r.tests.length
      : r.hiddenFailure || r.executed !== r.tests.length) ||
    (success &&
      (r.status !== expected ||
        r.passed !== r.total ||
        r.hiddenFailure ||
        visible !== r.tests.length)) ||
    (!success && r.passed === r.executed) ||
    (r.xpEarned > 0 && r.status !== "Accepted")
  )
    throw Error("Inconsistent execution result.");
  return r;
}

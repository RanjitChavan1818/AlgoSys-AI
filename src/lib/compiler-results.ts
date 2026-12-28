import { normalizeOutput } from "./judge";
export function outputsMatch(problemId: string, actual: string, expected: string) {
  const clean = normalizeOutput(actual);
  if (expected.startsWith("[")) {
    try {
      const a: unknown = JSON.parse(clean);
      const e: unknown = JSON.parse(expected);
      if (
        !Array.isArray(a) ||
        !Array.isArray(e) ||
        a.some((n) => typeof n !== "number" || !Number.isFinite(n))
      )
        return false;
      if (problemId === "two-sum")
        return (
          a.length === 2 &&
          [...a]
            .sort((x: number, y: number) => x - y)
            .every((n, i) => n === [...e].sort((x: number, y: number) => x - y)[i])
        );
      return a.length === e.length && a.every((n, i) => n === e[i]);
    } catch {
      return false;
    }
  }
  return clean === normalizeOutput(expected);
}
export function providerStatus(id: number, message: string | null) {
  if (id === 3 || id === 4) return "Executed" as const;
  if (id === 5) return "Time Limit Exceeded" as const;
  if (id === 6) return "Compilation Error" as const;
  if ([7, 8, 9, 10, 11, 12].includes(id))
    return /memory/i.test(message ?? "")
      ? ("Memory Limit Exceeded" as const)
      : ("Runtime Error" as const);
  throw new Error(
    "The execution service did not return a completed result. No verdict was recorded.",
  );
}

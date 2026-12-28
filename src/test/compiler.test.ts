import { describe, expect, it } from "vitest";
import { outputsMatch, providerStatus } from "@/lib/compiler-results";
import { languageIds, executionLimits } from "@/lib/compiler-contract";
describe("Compiler provider contract", () => {
  it("passes the selected language to the sandbox", () =>
    expect(languageIds).toEqual({ python: 71, javascript: 63, java: 62, cpp: 54 }));
  it("requests network isolation and resource limits", () =>
    expect(executionLimits).toMatchObject({
      enable_network: false,
      cpu_time_limit: 2,
      memory_limit: 128000,
    }));
  it("maps compile, runtime and time-limit verdicts", () => {
    expect(providerStatus(6, null)).toBe("Compilation Error");
    expect(providerStatus(11, null)).toBe("Runtime Error");
    expect(providerStatus(5, null)).toBe("Time Limit Exceeded");
  });
  it("refuses an incomplete provider verdict", () =>
    expect(() => providerStatus(2, null)).toThrow("No verdict"));
  it("accepts Two Sum indices in either order but rejects wrong ones", () => {
    expect(outputsMatch("two-sum", "[1,0]\n", "[0,1]")).toBe(true);
    expect(outputsMatch("two-sum", "[0,2]", "[0,1]")).toBe(false);
  });
  it("compares ordered arrays exactly", () =>
    expect(outputsMatch("sort-colors", "[2,1,0]", "[0,1,2]")).toBe(false));
});

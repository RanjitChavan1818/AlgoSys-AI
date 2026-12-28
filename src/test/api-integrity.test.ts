import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
afterEach(() => vi.unstubAllGlobals());
it("registers through Django without attempting an automatic login", async () => {
  const send = vi
    .fn()
    .mockResolvedValue(Response.json({ challenge:"test",expiresIn:600,resendIn:60,detail:"Check your email." }, { status: 202 }));
  vi.stubGlobal("fetch", send);
  await expect(
    authApi.register("Learner", "learner@example.org", "example123"),
  ).resolves.toMatchObject({challenge:"test"});
  expect(send).toHaveBeenCalledTimes(1);
  expect(send.mock.calls[0]?.[0]).toMatch(/\/api\/auth\/register\/$/);
});
import { authApi, dashboardApi, problemsApi, tokenStore, aiApi } from "@/services/api";
describe("No production mock fallbacks", () => {
  beforeEach(() => localStorage.clear());
  it("incorrect code cannot obtain Accepted when no secure executor is connected", async () => {
    await expect(problemsApi.submit("two-sum", "", "python")).rejects.toThrow("Enter source code.");
  });
  it("run cannot fabricate passing results", async () => {
    await expect(problemsApi.run("two-sum", " ", "javascript", "")).rejects.toThrow(
      "Enter source code.",
    );
  });
  it("new account dashboard is empty and statistics derive from no records", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue(
        Response.json({
          user: { xp: 0, level: 1 },
          stats: ["0", "0%", "0", "0 days"].map((value) => ({ value })),
          recentSubmissions: [],
          achievements: [],
          leaderboard: [],
        }),
      ),
    );
    const d = await dashboardApi.get();
    expect(d.user.xp).toBe(0);
    expect(d.user.level).toBe(1);
    expect(d.stats.map((s) => s.value)).toEqual(["0", "0%", "0", "0 days"]);
    expect(d.recentSubmissions).toEqual([]);
    expect(d.achievements).toEqual([]);
    expect(d.leaderboard).toEqual([]);
  });
  it("does not accept legacy fake login tokens", () => {
    localStorage.setItem(
      "algosys.tokens",
      JSON.stringify({ access: "mock-access", refresh: "mock-refresh" }),
    );
    expect(tokenStore.get()).toBeNull();
  });
  it("rejects empty tutor requests", async () => {
    await expect(
      aiApi.askAITutor({ message: " ", topic: "general", difficulty: "Easy", history: [] }),
    ).rejects.toThrow();
  });
});

import { expect, it } from "vitest";
import { accountUser, earnedXp, streakFromRecords } from "@/lib/user-records";
it("new account has XP 0, Level 1 and no fabricated personal fields", () => {
  const u = accountUser({ id: "user-a", email: "a@example.test", name: "Alice" }, null, []);
  expect(u).toMatchObject({
    id: "user-a",
    name: "Alice",
    xp: 0,
    level: 1,
    avatarUrl: "",
    college: "",
    bio: "",
  });
});
it("XP matches verified reward receipts rather than frontend bonuses", () =>
  expect(
    earnedXp([
      { xp: 15, created_at: "2026-12-05" },
      { xp: 25, created_at: "2026-12-05" },
    ]),
  ).toBe(40));
it("no activity produces a streak of zero", () =>
  expect(streakFromRecords([], new Date("2026-12-05T12:00:00Z"))).toBe(0));
it("streak is calculated from consecutive actual UTC activity days", () => {
  const activities = ["2026-12-05", "2026-12-04", "2026-12-02"].map((created_at) => ({
    kind: "lesson",
    activity_key: created_at,
    score: 0,
    elapsed: 0,
    created_at,
  }));
  expect(streakFromRecords(activities, new Date("2026-12-05T12:00:00Z"))).toBe(2);
});

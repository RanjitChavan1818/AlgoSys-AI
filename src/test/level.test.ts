import { describe, expect, it } from "vitest";
import { levelProgress } from "@/lib/level";
describe("levelProgress", () => {
  it("computes percent and remaining XP", () => {
    expect(levelProgress({ xp: 8420, xpCurrentLevelStart: 7800, xpForNextLevel: 9000 })).toEqual({ pct: 52, remaining: 580 });
  });
});

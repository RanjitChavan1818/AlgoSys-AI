import type { User } from "@/types";
export function levelProgress(u: Pick<User, "xp" | "xpCurrentLevelStart" | "xpForNextLevel">) {
  const span = u.xpForNextLevel - u.xpCurrentLevelStart;
  const pct =
    span <= 0 ? 0 : Math.min(100, Math.max(0, ((u.xp - u.xpCurrentLevelStart) / span) * 100));
  return { pct: Math.round(pct), remaining: Math.max(0, u.xpForNextLevel - u.xp) };
}

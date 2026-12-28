import { Flame, Medal, Swords, Trophy, Zap } from "lucide-react";
import type { Achievement } from "@/types";
const icons = { trophy: Trophy, flame: Flame, swords: Swords, zap: Zap, medal: Medal } as const;
const tiers = {
  gold: "from-gold to-gold/40 text-background",
  silver: "from-muted-foreground to-muted text-background",
  bronze: "from-destructive/80 to-gold/50 text-background",
} as const;
export function AchievementBadge({ a, size = "md" }: { a: Achievement; size?: "md" | "lg" }) {
  const Icon = icons[a.icon as keyof typeof icons] ?? Medal;
  const dim = size === "lg" ? "size-16" : "size-12";
  return (
    <div className="badge-3d flex flex-col items-center text-center">
      <div className={`relative grid ${dim} place-items-center rounded-2xl bg-gradient-to-br ${tiers[a.tier]} shadow-[0_8px_0_-2px_oklch(0_0_0/45%),inset_0_2px_0_oklch(1_0_0/40%)]`}>
        <Icon className={size === "lg" ? "size-7" : "size-5"} strokeWidth={2.4} />
      </div>
      <div className="mt-2 text-xs font-semibold">{a.name}</div>
      <div className="text-[11px] text-muted-foreground">{a.description}</div>
    </div>
  );
}

import { toast } from "sonner";
/** UI-only reward feedback. Real XP is calculated by the backend later. */
export function celebrateXp(xp: number, reason: string) {
  if (xp <= 0) return;
  toast.success(`+${xp} XP`, { description: reason, className: "!bg-surface !text-foreground !border-primary/40" });
}
export function celebrateAchievement(name: string) {
  toast(`🏆 Achievement unlocked`, { description: name, className: "!bg-surface !text-foreground !border-gold/40" });
}

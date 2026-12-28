import { motion } from "framer-motion";
export function XpBar({ pct, className = "h-3" }: { pct: number; className?: string }) {
  return (
    <div className={`relative overflow-hidden rounded-full bg-muted shadow-[inset_0_2px_4px_oklch(0_0_0/40%)] ${className}`}>
      <motion.div className="h-full rounded-full bg-gradient-xp shadow-glow" initial={{ width: 0 }} animate={{ width: `${pct}%` }} transition={{ duration: 1.2, ease: "easeOut" }} />
    </div>
  );
}

import { useEffect, useState, type ReactNode } from "react";
import { Flame, Trophy, Zap } from "lucide-react";
import { Logo } from "./Logo";
import { LearningIsland } from "@/components/game/LearningIsland";

export function AuthLayout({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  const [ready, setReady] = useState(false);
  useEffect(() => setReady(true), []);
  return (
    <div className="grid min-h-screen lg:grid-cols-2">
      <aside className="relative hidden flex-col justify-between overflow-hidden border-r p-10 lg:flex">
        <Logo />
        <div>
          <LearningIsland />
          <h2 className="mt-6 text-3xl font-semibold leading-tight tracking-tight">Learn DSA. Complete Quests.<br /><span className="text-gradient">Earn XP. Level Up.</span></h2>
          <div className="mt-6 flex gap-3 text-sm text-muted-foreground">
            <span className="glass flex items-center gap-1.5 rounded-full px-3 py-1"><Zap className="size-3.5 text-cyan" />XP for every solve</span>
            <span className="glass flex items-center gap-1.5 rounded-full px-3 py-1"><Flame className="size-3.5 text-gold" />Streaks</span>
            <span className="glass flex items-center gap-1.5 rounded-full px-3 py-1"><Trophy className="size-3.5 text-primary" />Leaderboards</span>
          </div>
        </div>
        <p className="text-xs text-muted-foreground">© 2026 Algosys AI</p>
      </aside>
      <main className="flex items-center justify-center p-6">
        <div className="w-full max-w-sm">
          <div className="mb-8 lg:hidden"><Logo /></div>
          <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
          <p className="mt-1 text-sm text-muted-foreground">{subtitle}</p>
          <fieldset disabled={!ready} aria-busy={!ready} className="mt-8 min-w-0">{children}</fieldset>
        </div>
      </main>
    </div>
  );
}

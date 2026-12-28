import { Adaptive } from "./Adaptive";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Flame, Trophy, Zap } from "lucide-react";
import type { ProgressData } from "@/services/api";
import { PageTitle } from "./Common";
import { XpBar } from "@/components/game/XpBar";
import { AchievementBadge } from "@/components/game/AchievementBadge";
import { ActivityChart, RecentSubmissions } from "@/components/dashboard/Widgets";
import { levelProgress } from "@/lib/level";
const tooltip = {
  background: "var(--popover)",
  border: "1px solid var(--border)",
  borderRadius: 8,
  color: "var(--foreground)",
};
export function ProgressPage({ data: d }: { data: ProgressData }) {
  const { pct, remaining } = levelProgress(d.user);
  return (
    <>
      <PageTitle
        title="My Progress"
        subtitle="Every small win adds up. Here is your journey so far."
        action={
          <span className="flex items-center gap-2 text-gold">
            <Flame className="size-4" />
            {d.streak} day streak
          </span>
        }
      />
      <div className="mb-6 grid grid-cols-2 gap-4 lg:grid-cols-4">
        {[
          ["Total solved", d.solved.total],
          ["Easy", d.solved.easy],
          ["Medium", d.solved.medium],
          ["Hard", d.solved.hard],
        ].map(([k, v]) => (
          <article className="panel p-5" key={k}>
            <h2 className="text-xs text-muted-foreground">{k}</h2>
            <p className="mt-2 text-2xl font-semibold">{v}</p>
          </article>
        ))}
      </div>
      <section className="mb-6 flex flex-wrap items-center gap-5 border-y py-6">
        <div className="grid size-16 place-items-center rounded-xl bg-gradient-primary text-2xl font-bold text-primary-foreground shadow-glow">
          {d.user.level}
        </div>
        <div className="min-w-48 flex-1">
          <h2 className="font-medium">{d.user.title}</h2>
          <div className="my-2 flex justify-between text-xs text-muted-foreground">
            <span className="flex items-center gap-1 text-cyan">
              <Zap className="size-3" />
              {d.user.xp.toLocaleString()} XP
            </span>
            <span>
              {d.user.xpForNextLevel>0 ? remaining+" XP to Level "+(d.user.level+1):d.user.xpCurrentLevelStart>0?"Maximum level":null}
            </span>
          </div>
          {d.user.xpForNextLevel>0 && <XpBar pct={pct} className="h-3" />}
        </div>
      </section>
      <Adaptive view="progress" />
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="min-w-0">
          <h2 className="mb-4 text-sm font-semibold">Module completion</h2>
          <div className="space-y-4">
            {d.topicCompletion.map((t) => (
              <div key={t.name}>
                <div className="mb-2 flex justify-between text-xs">
                  <span>{t.name}</span>
                  <span className="font-mono text-cyan">{t.progress}%</span>
                </div>
                <XpBar pct={t.progress} className="h-1.5" />
              </div>
            ))}
          </div>
        </section>
        <div className="min-w-0 space-y-6">
          <ActivityChart data={d.weeklyActivity} />
          <section className="min-w-0">
            <h2 className="mb-4 text-sm font-semibold">Quiz performance</h2>
            <ul className="mb-3 space-y-2">
              {d.quizScores
                .filter((q) => q.name.startsWith("AI · "))
                .map((q, i) => (
                  <li key={i} className="flex justify-between gap-3 text-xs">
                    <span>{q.name}</span>
                    <span className="text-cyan">{q.score}%</span>
                  </li>
                ))}
            </ul>
            {d.quizScores.length >= 2 ? (
              <div className="h-56 min-w-0">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={d.quizScores} margin={{ left: -20, right: 8 }}>
                    <CartesianGrid vertical={false} stroke="var(--border)" />
                    <XAxis
                      dataKey="name"
                      tick={{ fill: "var(--muted-foreground)", fontSize: 10 }}
                      tickLine={false}
                      axisLine={false}
                    />
                    <YAxis
                      scale="linear"
                      ticks={[0, 25, 50, 75, 100]}
                      domain={[0, 100]}
                      tick={{ fill: "var(--muted-foreground)", fontSize: 10 }}
                      axisLine={false}
                      tickLine={false}
                    />
                    <Tooltip contentStyle={tooltip} />
                    <Bar
                      dataKey="score"
                      fill="var(--primary)"
                      radius={[4, 4, 0, 0]}
                      maxBarSize={35}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <p className="text-sm text-muted-foreground">
                Complete two checks to see score history.
              </p>
            )}
          </section>
        </div>
      </div>
      <div className="mt-8 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="min-w-0">
          <h2 className="mb-4 text-sm font-semibold">XP history</h2>
          {d.xpHistory.length >= 2 ? (
            <div className="h-60 min-w-0">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={d.xpHistory} margin={{ left: -16, right: 8 }}>
                  <CartesianGrid vertical={false} stroke="var(--border)" />
                  <XAxis
                    dataKey="week"
                    tick={{ fill: "var(--muted-foreground)", fontSize: 11 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    scale="linear"
                    ticks={[0, 2500, 5000, 7500, 10000]}
                    domain={[0, Math.max(10000, d.user.xp)]}
                    tick={{ fill: "var(--muted-foreground)", fontSize: 11 }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <Tooltip contentStyle={tooltip} />
                  <Area
                    dataKey="xp"
                    type="monotone"
                    stroke="var(--cyan)"
                    fill="var(--cyan)"
                    fillOpacity={0.1}
                    strokeWidth={2}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p className="text-sm text-muted-foreground">No XP history available.</p>
          )}
        </section>
        <RecentSubmissions items={d.recentSubmissions} />
      </div>
      <section className="mt-8 border-t pt-6">
        <h2 className="mb-5 flex items-center gap-2 text-sm font-semibold">
          <Trophy className="size-4 text-gold" />
          Achievement history
        </h2>
        <div className="grid grid-cols-2 gap-6 md:grid-cols-4">
          {d.achievements.map((a) => (
            <div key={a.id}>
              <AchievementBadge a={a} />
              <p className="mt-2 text-center text-[10px] text-muted-foreground">{a.earnedAt}</p>
            </div>
          ))}
        </div>
      </section>
      <section className="mt-8 border-t pt-5">
        <h2 className="mb-4 text-sm font-semibold">Daily quest progress</h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {d.quests.map((q) => (
            <div key={q.id}>
              <p className="mb-2 text-xs">
                {q.title}{" "}
                <span className="text-cyan">
                  {q.progress}/{q.target}
                </span>
              </p>
              <XpBar pct={Math.min(100, (q.progress / q.target) * 100)} className="h-2" />
            </div>
          ))}
        </div>
      </section>
    </>
  );
}

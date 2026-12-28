import { Link } from "@tanstack/react-router";
import { motion } from "framer-motion";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import {
  ArrowRight,
  CheckCircle2,
  Clock,
  Crown,
  Flame,
  Gift,
  Play,
  Sparkles,
  Target,
  XCircle,
  Zap,
} from "lucide-react";
import type { DashboardData } from "@/services/api";
import { levelProgress } from "@/lib/level";
import { XpBar } from "@/components/game/XpBar";
import { LearningIsland } from "@/components/game/LearningIsland";
import { AchievementBadge } from "@/components/game/AchievementBadge";
import { EmptyState, Panel } from "./Panel";
import { usePhoto } from "@/components/profile/media";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";

type D = DashboardData;

export function WelcomeHero({ user, streak }: { user: D["user"]; streak: number }) {
  const { pct, remaining } = levelProgress(user);
  return (
    <section className="panel relative grid overflow-hidden md:grid-cols-[1.2fr_1fr]">
      <div className="relative z-10 p-5 md:p-7">
        <div className="inline-flex items-center gap-1.5 rounded-full bg-primary/15 px-2.5 py-1 text-xs font-medium text-primary">
          <Sparkles className="size-3" /> {streak} day streak
        </div>
        <h1 className="mt-3 text-2xl font-semibold tracking-tight md:text-3xl">
          Welcome back, {user.name.split(" ")[0]}
        </h1>
        <p className="mt-1 text-sm text-muted-foreground">
          Your learning journey, one step at a time.
        </p>
        <div className="mt-6 flex items-end gap-4">
          <div className="relative grid size-16 place-items-center rounded-2xl bg-gradient-primary shadow-glow">
            <span className="text-2xl font-bold text-primary-foreground">{user.level}</span>
            <span className="absolute -bottom-2 rounded-full bg-background px-2 text-[10px] font-semibold uppercase tracking-wider text-cyan">
              Level
            </span>
          </div>
          <div className="flex-1">
            <div className="flex justify-between text-xs">
              <span className="font-medium">{user.title}</span>
              <span className="font-mono text-muted-foreground">
                {user.xp.toLocaleString()}{user.xpForNextLevel>0?" / "+user.xpForNextLevel.toLocaleString():""} XP
              </span>
            </div>
            {user.xpForNextLevel>0 && <XpBar pct={pct} className="mt-2 h-3" />}
            <div className="mt-1.5 text-xs text-muted-foreground">
              {user.xpForNextLevel>0 ? remaining+" XP to Level "+(user.level+1):user.xpCurrentLevelStart>0?"Maximum level":null}
            </div>
          </div>
        </div>
      </div>
      <LearningIsland interactive />
    </section>
  );
}

export function StatsRow({ stats }: { stats: D["stats"] }) {
  return (
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
      {stats.map((s, i) => (
        <motion.div
          key={s.label}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.06 }}
          className="panel lift p-4"
        >
          <div className="text-xs text-muted-foreground">{s.label}</div>
          <div className="mt-1 text-2xl font-semibold tracking-tight">{s.value}</div>
          <div className="mt-1 text-xs text-success">{s.delta}</div>
        </motion.div>
      ))}
    </div>
  );
}

export function StreakCard({
  week,
  goal,
  streak,
}: {
  week: D["streakWeek"];
  goal: D["dailyGoal"];
  streak: number;
}) {
  const pct =
    goal.minutesTarget > 0 ? Math.round((goal.minutesDone / goal.minutesTarget) * 100) : 0;
  return (
    <Panel
      title="Daily streak"
      action={
        <span className="flex items-center gap-1 text-sm font-semibold text-gold">
          <Flame className="size-4" />
          {streak}
        </span>
      }
    >
      <div className="flex justify-between gap-1">
        {week.map((d, i) => (
          <div key={i} className="flex flex-col items-center gap-1.5">
            <div
              className={`grid size-9 place-items-center rounded-lg ${d.active ? "bg-gradient-primary shadow-glow" : "bg-muted"}`}
            >
              {d.active ? (
                <Flame className="size-4 text-primary-foreground" />
              ) : (
                <span className="size-1.5 rounded-full bg-muted-foreground/50" />
              )}
            </div>
            <span className="text-[11px] text-muted-foreground">{d.label}</span>
          </div>
        ))}
      </div>
      <div className="mt-5">
        <div className="flex justify-between text-xs">
          <span className="flex items-center gap-1">
            <Target className="size-3.5 text-cyan" /> Daily goal
          </span>
          <span className="font-mono text-muted-foreground">
            {goal.minutesTarget ? `${goal.minutesDone}/${goal.minutesTarget} min` : "Not set"}
          </span>
        </div>
        <XpBar pct={pct} className="mt-2 h-2" />
      </div>
    </Panel>
  );
}

export function QuestsCard({ quests }: { quests: D["quests"] }) {
  const done = quests.filter((q) => q.progress >= q.target).length;
  return (
    <Panel
      title="Daily quests"
      action={
        <span className="text-xs text-muted-foreground">
          {done}/{quests.length} done
        </span>
      }
    >
      {!quests.length && <EmptyState text="No daily quests assigned." />}
      <ul className="space-y-3">
        {quests.map((q) => {
          const complete = q.progress >= q.target;
          return (
            <li
              key={q.id}
              className={`rounded-lg border p-3 ${complete ? "border-success/40 bg-success/5" : "bg-muted/30"}`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="flex items-center gap-2 text-sm">
                  {complete ? (
                    <CheckCircle2 className="size-4 text-success" />
                  ) : (
                    <span className="size-4 rounded-full border-2 border-muted-foreground/50" />
                  )}
                  {q.title}
                </span>
                <span className="flex shrink-0 items-center gap-1 rounded-md bg-primary/15 px-2 py-0.5 text-xs font-medium text-primary">
                  <Gift className="size-3" />+{q.rewardXp}
                </span>
              </div>
              <div className="mt-2 flex items-center gap-2">
                <XpBar pct={(q.progress / q.target) * 100} className="h-1.5 flex-1" />
                <span className="font-mono text-[11px] text-muted-foreground">
                  {q.progress}/{q.target}
                </span>
              </div>
            </li>
          );
        })}
      </ul>
    </Panel>
  );
}

export function ActivityChart({ data }: { data: D["weeklyActivity"] }) {
  return (
    <Panel
      title="Weekly activity"
      action={<span className="text-xs text-muted-foreground">Problems solved</span>}
    >
      <div className="h-56">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ left: -20, right: 4, top: 4 }}>
            <defs>
              <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="var(--cyan)" />
                <stop offset="100%" stopColor="var(--primary)" />
              </linearGradient>
            </defs>
            <CartesianGrid vertical={false} stroke="var(--border)" />
            <XAxis
              dataKey="day"
              tickLine={false}
              axisLine={false}
              tick={{ fill: "var(--muted-foreground)", fontSize: 12 }}
            />
            <YAxis
              scale="linear"
              ticks={[0, 2, 4, 6, 8, 10]}
              domain={[0, 10]}
              tickLine={false}
              axisLine={false}
              tick={{ fill: "var(--muted-foreground)", fontSize: 12 }}
            />
            <Tooltip
              cursor={{ fill: "var(--muted)" }}
              contentStyle={{
                background: "var(--popover)",
                border: "1px solid var(--border)",
                borderRadius: 8,
                color: "var(--foreground)",
              }}
            />
            <Bar dataKey="problems" fill="url(#barGrad)" radius={[6, 6, 0, 0]} maxBarSize={36} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Panel>
  );
}

const diffColor = { Easy: "text-success", Medium: "text-gold", Hard: "text-destructive" } as const;

export function ContinueLearning({ topics }: { topics: D["continueLearning"] }) {
  return (
    <Panel title="Continue learning">
      {topics.length === 0 ? (
        <EmptyState text="Nothing in progress yet — start a topic." />
      ) : (
        <div className="space-y-3">
          {topics.map((t) => (
            <Link
              key={t.id}
              to="/learn"
              className="lift group flex items-center gap-3 rounded-lg border bg-muted/30 p-3"
            >
              <div className="grid size-10 place-items-center rounded-lg bg-electric/20 text-electric">
                <Play className="size-4" />
              </div>
              <div className="min-w-0 flex-1">
                <div className="truncate text-sm font-medium">{t.name}</div>
                <div className="mt-1.5 flex items-center gap-2">
                  <XpBar pct={t.progress} className="h-1.5 flex-1" />
                  <span className="font-mono text-[11px] text-muted-foreground">{t.progress}%</span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </Panel>
  );
}

export function RecommendedTopics({ topics }: { topics: D["recommendedTopics"] }) {
  return (
    <Panel
      title="Recommended for you"
      action={
        <Link to="/learn" className="flex items-center gap-1 text-xs text-primary hover:underline">
          All topics <ArrowRight className="size-3" />
        </Link>
      }
    >
      <div className="grid gap-3 sm:grid-cols-3">
        {topics.map((t) => (
          <Link key={t.id} to="/learn" className="lift rounded-lg border bg-muted/30 p-3">
            <div
              className={`text-[11px] font-semibold uppercase tracking-wider ${diffColor[t.difficulty]}`}
            >
              {t.difficulty}
            </div>
            <div className="mt-1 text-sm font-medium">{t.name}</div>
            <div className="mt-2 text-xs text-muted-foreground">{t.lessons} lessons</div>
          </Link>
        ))}
      </div>
    </Panel>
  );
}

const statusStyle = {
  Accepted: { icon: CheckCircle2, cls: "text-success" },
  "Wrong Answer": { icon: XCircle, cls: "text-destructive" },
  "Time Limit Exceeded": { icon: Clock, cls: "text-gold" },
  "Memory Limit Exceeded": { icon: XCircle, cls: "text-gold" },
  "Output Limit Exceeded": { icon: XCircle, cls: "text-gold" },
  "Compilation Error": { icon: XCircle, cls: "text-destructive" },
  "Runtime Error": { icon: XCircle, cls: "text-destructive" },
  "Time Limit": { icon: Clock, cls: "text-gold" },
} as const;

export function RecentSubmissions({ items }: { items: D["recentSubmissions"] }) {
  return (
    <Panel title="Recent submissions">
      {items.length === 0 ? (
        <EmptyState text="No submissions yet." />
      ) : (
        <ul className="divide-y divide-border">
          {items.map((s) => {
            const st = statusStyle[s.status];
            return (
              <li key={s.id} className="flex items-center gap-3 py-2.5 text-sm">
                <st.icon className={`size-4 shrink-0 ${st.cls}`} />
                <div className="min-w-0 flex-1">
                  <div className="truncate">{s.problem}</div>
                  <div className="text-xs text-muted-foreground">
                    {s.language} · {s.time}
                  </div>
                </div>
                <span className={`text-xs ${st.cls}`}>{s.status}</span>
                {s.xp > 0 && <span className="font-mono text-xs text-cyan">+{s.xp}</span>}
              </li>
            );
          })}
        </ul>
      )}
    </Panel>
  );
}

export function RecentAchievements({ items }: { items: D["achievements"] }) {
  return (
    <Panel title="Recent achievements">
      {!items.length && <EmptyState text="No achievements earned yet." />}
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        {items.map((a) => (
          <AchievementBadge key={a.id} a={a} />
        ))}
      </div>
    </Panel>
  );
}

export function LeaderboardPreview({ entries, user }: { entries: D["leaderboard"]; user: D["user"] }) {
  const photo = usePhoto("avatar", user.avatar);
  return (
    <Panel title="Weekly leaderboard" action={<Crown className="size-4 text-gold" />}>
      {!entries.length && <EmptyState text="No leaderboard entries yet." />}
      <ol className="space-y-1.5">
        {entries.map((e) => (
          <li
            key={e.rank}
            className={`flex items-center gap-3 rounded-lg px-2.5 py-2 text-sm ${e.isMe ? "bg-primary/15 ring-1 ring-primary/40" : ""}`}
          >
            <span
              className={`w-5 font-mono text-xs ${e.rank <= 3 ? "text-gold" : "text-muted-foreground"}`}
            >
              #{e.rank}
            </span>
            <Avatar className="size-7">
              {e.isMe && <AvatarImage src={photo || user.avatarUrl || undefined} />}
              <AvatarFallback className="bg-muted text-[10px]">
                {e.name
                  .split(" ")
                  .map((p) => p[0])
                  .join("")}
              </AvatarFallback>
            </Avatar>
            <span className="flex-1 truncate">{e.isMe ? "You" : e.name}</span>
            <span className="flex items-center gap-1 font-mono text-xs text-muted-foreground">
              <Zap className="size-3 text-cyan" />
              {e.xp.toLocaleString()}
            </span>
          </li>
        ))}
      </ol>
    </Panel>
  );
}

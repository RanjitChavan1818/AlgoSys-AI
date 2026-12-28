import { useState } from "react";
import {
  Lock,
  Flame,
  Trophy,
  Medal,
  CodeXml,
  Layers,
  Target,
  Footprints,
  Compass,
  Check,
} from "lucide-react";
import type { Stats, Activity, Summary } from "@/types/profile";
import { levelProgress } from "@/lib/level";
const palette = ["bg-muted", "bg-violet-950", "bg-violet-700", "bg-violet-500", "bg-cyan-400"];
export function calendarDays(start: string, end: string) {
  const out = [];
  for (let t = Date.parse(start); t <= Date.parse(end); t += 86400000)
    out.push(new Date(t).toISOString().slice(0, 10));
  return out;
}
export function Heatmap({
  data: d,
  year,
  change,
}: {
  data: Activity;
  year: string;
  change: (v: string) => void;
}) {
  const [detail, show] = useState("");
  const today = +d.today.slice(0, 4),
    dates = calendarDays(d.start, d.end),
    offset = new Date(d.start).getUTCDay();
  return (
    <section className="panel p-5 min-w-0">
      <div className="flex justify-between gap-3 items-center flex-wrap">
        <div>
          <h2>Learning activity</h2>
          <p className="text-muted-foreground text-xs mt-1">
            {Object.keys(d.days).length} active days in this period · {d.activeDays} all time
          </p>
        </div>
        <select
          aria-label="Activity period"
          value={year}
          className="bg-card rounded-lg border p-2 text-sm"
          onChange={(e) => change(e.target.value)}
        >
          <option value="">Last 365 days</option>
          {Array.from({ length: today - Math.min(today, d.firstYear) + 1 }, (_, i) => (
            <option key={i}>{today - i}</option>
          ))}
        </select>
      </div>
      <div className="overflow-x-auto py-4">
        <div
          className="grid min-w-[795px] gap-[3px] text-[10px] text-muted-foreground"
          style={{
            gridTemplateColumns:
              "28px repeat(" + Math.ceil((dates.length + offset) / 7) + ",minmax(0,1fr))",
            gridTemplateRows: "17px repeat(7,1fr)",
          }}
        >
          {["Mon", "Wed", "Fri"].map((v, i) => (
            <span key={v} style={{ gridColumn: 1, gridRow: 3 + i * 2 }}>
              {v}
            </span>
          ))}
          {dates.map((date, i) => {
            const col = Math.floor((i + offset) / 7) + 2;
            const counts = Object.entries(d.days[date] ?? {}),
              total = counts.reduce((n, [, c]) => n + c, 0);
            const label = [
              date,
              total + " activities",
              ...counts.map(([k, n]) => k + " " + n),
            ].join(" · ");
            return (
              <div
                key={date}
                className="relative"
                style={{ gridColumn: col, gridRow: 2 + ((i + offset) % 7) }}
              >
                {date.endsWith("-01") && i < dates.length - 8 && (
                  <span
                    className="absolute"
                    style={{ top: "calc(-20px - " + ((i + offset) % 7) + " * (100% + 3px))" }}
                  >
                    {new Date(date).toLocaleString("en", { month: "short", timeZone: "UTC" })}
                  </span>
                )}
                <button
                  type="button"
                  title={label}
                  aria-label={label}
                  onMouseEnter={() => show(label)}
                  onFocus={() => show(label)}
                  onClick={() => show(label)}
                  className={
                    "block w-full aspect-square rounded-[3px] hover:ring-1 hover:ring-cyan " +
                    palette[Math.min(4, total)]
                  }
                />
              </div>
            );
          })}
        </div>
      </div>
      <div className="flex flex-wrap justify-between text-xs text-muted-foreground gap-2">
        <span aria-live="polite">{detail || "Select a day to see activity"}</span>
        <span className="flex gap-1 items-center">
          Less{" "}
          {palette.map((p) => (
            <span className={"size-3 rounded-sm " + p} key={p} />
          ))}{" "}
          More
        </span>
      </div>
    </section>
  );
}
export function Coding({ s }: { s: Stats }) {
  const { pct, remaining } = levelProgress(s);
  const one = (360 * (s.solved.easy || 0)) / (s.solved.total || 1),
    two = one + (360 * (s.solved.medium || 0)) / (s.solved.total || 1);
  return (
    <>
      <section className="panel p-5 grow">
        <h2>Coding statistics</h2>
        <div className="flex items-center flex-wrap gap-6 py-5">
          <div
            className="rounded-full size-28 p-2 bg-muted"
            style={{
              background: s.solved.total
                ? "conic-gradient(#34d399 " + one + "deg,#fbbf24 0 " + two + "deg,#fb7185 0)"
                : undefined,
            }}
          >
            <div className="bg-card rounded-full h-full flex flex-col justify-center items-center">
              <strong className="text-2xl">{s.solved.total}</strong>
              <span className="text-xs text-muted-foreground">Solved</span>
            </div>
          </div>
          <div className="flex-1 min-w-28 space-y-3 text-sm">
            {["easy", "medium", "hard"].map((k, i) => (
              <div key={k} className="flex justify-between capitalize">
                <span className={["text-emerald-400", "text-amber-400", "text-rose-400"][i]}>
                  {k}
                </span>
                <b>
                  {s.solved[k]}{" "}
                  <span className="text-muted-foreground font-normal">
                    {s.available[k] ? "/ " + s.available[k] : ""}
                  </span>
                </b>
              </div>
            ))}
          </div>
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 border-t pt-4 text-xs text-muted-foreground">
          {[
            ["Modules complete", s.completedModules + " / " + s.modules],
            ["Topics complete", s.completedTopics + " / " + s.topics],
            [
              "Quiz & assessment average",
              s.accuracy === null ? "Not attempted yet" : s.accuracy + "%",
            ],
          ].map(([label, n]) => (
            <div key={label}>
              {label}
              <strong className="block text-foreground mt-1 text-base">{n}</strong>
            </div>
          ))}
        </div>
      </section>
      <section className="panel p-5">
        <div className="flex flex-wrap justify-between gap-2">
          <h2>
            Level {s.level} · {s.title}
          </h2>
          <b className="text-cyan">{s.xp} XP</b>
        </div>
        {s.xpForNextLevel > s.xpCurrentLevelStart ? (
          <>
            <progress className="accent-primary w-full h-2" value={pct} max={100} />
            <small>
              {remaining} XP to level {s.level + 1}
            </small>
          </>
        ) : (
          <small className="text-muted-foreground">
            {s.xpCurrentLevelStart > 0 ? "Maximum level" : "Next level threshold unavailable"}
          </small>
        )}
        <div className="flex gap-2 mt-3 items-center text-sm flex-wrap">
          <Flame className="text-orange-400 size-5" />
          {s.streak} day streak{" "}
          <span className="text-muted-foreground">· Longest {s.longest} days</span>
        </div>
      </section>
    </>
  );
}
export function Badges({ items }: { items: NonNullable<Summary["badges"]> }) {
  return (
    <section className="panel p-5">
      <h2>
        Achievements{" "}
        <span className="float-right text-cyan">
          {items.filter((i) => i.earned).length} / {items.length}
        </span>
      </h2>
      <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-3 mt-4">
        {items.map((b, i) => {
          const Icon =
            [Footprints, Flame, CodeXml, Medal, Target, Layers, Compass, Trophy][i] ?? Medal;
          return (
            <div
              key={b.name}
              title={b.description}
              className={
                "rounded-xl border p-3 text-sm " +
                (b.earned
                  ? "bg-primary/10 shadow-sm shadow-primary/30"
                  : "grayscale text-muted-foreground")
              }
            >
              <div className="flex items-center gap-2 font-semibold">
                <Icon className="size-7 text-cyan" />
                {b.name}
                {b.earned ? (
                  <Check aria-label="Earned" className="text-emerald-400 ml-auto size-4" />
                ) : (
                  <Lock aria-label="Locked" className="ml-auto size-4" />
                )}
              </div>
              <p className="text-xs mt-2">{b.description}</p>
              <small>
                {b.earned
                  ? ["Earned", b.date].filter(Boolean).join(" · ")
                  : b.total
                    ? b.value + " / " + b.total
                    : "Awaiting curriculum"}
              </small>
            </div>
          );
        })}
      </div>
    </section>
  );
}

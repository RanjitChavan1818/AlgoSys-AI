import { useQuery } from "@tanstack/react-query";
import { LineChart, Line, ResponsiveContainer, Tooltip, YAxis, XAxis } from "recharts";
import { adaptiveApi } from "@/services/api";
import type { Resource } from "@/types/adaptive";
import { Link } from "@tanstack/react-router";
function Read({ item, label }: { item: Resource; label?: string }) {
  return (
    <a className="text-cyan hover:underline" href={item.route}>
      {label || item.title} ↗
    </a>
  );
}
const panel = "panel space-y-3 p-4 text-sm leading-6 min-w-0";
export function Adaptive({ view }: { view: "dashboard" | "progress" | "roadmap" }) {
  const {
    data: d,
    isError,
    refetch,
  } = useQuery({
    queryKey: ["adaptive"],
    queryFn: adaptiveApi,
    staleTime: 0,
    refetchOnMount: "always",
    gcTime: 0,
  });
  if (isError)
    return <button onClick={() => void refetch()}>Retry learning recommendations</button>;
  if (!d) return <p role="status">Checking learning records…</p>;
  const { insight: i, daily } = d;
  const insight = (
    <section className={panel}>
      <h2 className="font-semibold">AI Learning Insight</h2>
      <p>{i.observation}</p>
      <p className="text-muted-foreground">{i.action}</p>
      {i.change !== null && (
        <p>
          Last three lesson quizzes vs previous three · {i.change > 0 ? "+" : ""}
          {i.change} percentage points
        </p>
      )}
      {!!i.repeated.length && <p>Repeated unsuccessful attempts · {i.repeated.join(", ")}</p>}
      {!d.topics.some((t) => t.score !== null) && (
        <Link to="/ai-quiz" className="text-cyan">
          Try a diagnostic quiz ↗
        </Link>
      )}
    </section>
  );
  const due = d.revisions[0];
  if (view === "dashboard")
    return (
      <div className="grid gap-4 lg:grid-cols-[1.5fr_1fr_.9fr]">
        <section className={panel}>
          <div className="flex flex-wrap justify-between">
            <h2 className="font-semibold">Today's Learning Plan</h2>
            <span className="text-xs text-muted-foreground">
              {daily.saved ? "Saved plan" : "Suggested"} · {daily.minutes} min
            </span>
          </div>
          {daily.goal && <p className="text-xs text-muted-foreground">{daily.goal}</p>}
          {daily.items.map((t, j) => (
            <div key={j} className="flex items-baseline justify-between gap-3">
              <div>
                <span className="mr-2 text-xs text-muted-foreground">
                  {t.done ? "✓ " : null}
                  {t.kind}
                </span>
                <Read item={t} />
              </div>
              <span className="shrink-0 text-xs">{t.minutes} min</span>
            </div>
          ))}
          {!daily.items.length && <p>No matching assignments today.</p>}
        </section>
        {insight}
        <section className={panel}>
          <h2 className="font-semibold">Revision Reminder</h2>
          <p className="text-2xl font-semibold">{d.due} due</p>
          {d.due && due ? (
            <>
              <p>{due.title}</p>
              <Read item={due} label="Start Revision" />
              <p className="text-xs text-muted-foreground">
                Retake the lesson quiz to record recall.
              </p>
            </>
          ) : (
            <p>
              {due ? "Next review · " + due.next : "Complete a lesson quiz to schedule a review."}
            </p>
          )}
        </section>
      </div>
    );
  if (view === "roadmap")
    return (
      <div className="grid gap-4 md:grid-cols-3">
        <section className={panel}>
          <h2 className="font-semibold">Currently learning</h2>
          {d.current ? <Read item={d.current} /> : <p>No lesson visits yet.</p>}
          <p>Completed modules · {i.completed.join(", ") || "None yet"}</p>
        </section>
        <section className={panel}>
          <h2 className="font-semibold">Recommended next</h2>
          {d.next ? (
            <>
              <Read item={d.next} />
              <p>{d.reason}</p>
            </>
          ) : (
            <p>No remaining lessons.</p>
          )}
          {d.preparation && (
            <p>
              Suggested preparation · <Read item={d.preparation} />
            </p>
          )}
          {d.due > 0 && due && (
            <p>
              Revision due · <Read item={due} />
            </p>
          )}
          <p>Focus areas · {i.focus.join(", ") || "No assessed gaps"}</p>
        </section>
        <section className={panel}>
          <h2 className="font-semibold">Upcoming milestones</h2>
          {d.milestones.map((m) => (
            <p key={m.route}>
              <Read item={m} />
            </p>
          ))}
          <p className="text-muted-foreground">Follow the suggested order or choose any module.</p>
        </section>
      </div>
    );
  return (
    <div className="mb-6 grid gap-5 lg:grid-cols-2">
      <section className={panel}>
        <h2 className="font-semibold">Topic mastery</h2>
        <p className="text-xs text-muted-foreground">
          At least two distinct graded checks per module. Expand for evidence and recommended
          difficulty.
        </p>
        {d.topics.map((t) => (
          <details className="border-b pb-2" key={t.id}>
            <summary className="cursor-pointer">
              <span>{t.title}</span>
              <span className="ml-2 text-xs text-cyan">
                {t.category} {t.score !== null ? t.score + "%" : ""}
              </span>
              {t.score !== null && (
                <div className="mt-1 h-1.5 rounded bg-muted">
                  <div className="h-full rounded bg-primary" style={{ width: t.score + "%" }} />
                </div>
              )}
            </summary>
            <p>
              {t.checks} distinct checks · {t.confidence} evidence
            </p>
            {t.evidence.map((e) => (
              <p key={e.name} className="text-xs capitalize">
                {e.name} · {e.value}% {t.score !== null ? "(" + e.weight + "% weight)" : ""}
              </p>
            ))}
            <p>
              {t.difficulty} · {t.reason}
            </p>
          </details>
        ))}
      </section>
      <div className="min-w-0 space-y-4">
        {insight}
        <section className={panel}>
          <h2 className="font-semibold">Coding by difficulty</h2>
          {d.levels.length ? (
            d.levels.map((l) => (
              <p key={l.level}>
                {l.level} · {l.solved}/{l.attempted} distinct tasks solved
              </p>
            ))
          ) : (
            <p>No verified coding attempts.</p>
          )}
          <h2 className="font-semibold">Recent lesson quiz accuracy</h2>
          {d.trend.length >= 2 ? (
            <div className="h-40">
              <ResponsiveContainer>
                <LineChart data={d.trend.map((score, j) => ({ score, attempt: j + 1 }))}>
                  <XAxis dataKey="attempt" />
                  <YAxis width={38} domain={[0, 100]} />
                  <Tooltip />
                  <Line dataKey="score" stroke="var(--cyan)" unit="%" />
                </LineChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <p>Complete two lesson quizzes to see a trend.</p>
          )}
        </section>
        <section className={panel}>
          <h2 className="font-semibold">Revision schedule</h2>
          {!d.revisions.length && <p>No reviews scheduled yet.</p>}
          {["overdue", "today", "upcoming", "completed"].map((group) => {
            const rows = d.revisions.filter((r) =>
              group === "completed" ? r.count > 0 : r.status === group,
            );
            return rows.length ? (
              <details key={group} open={group === "overdue" || group === "today"}>
                <summary className="cursor-pointer capitalize">
                  {group} · {rows.length}
                </summary>
                {rows.map((r) => (
                  <div key={r.route} className="py-1">
                    <Read item={r} />
                    <p className="text-xs">
                      {group === "completed"
                        ? r.last + " · " + r.count + " reviews · " + r.performance + "%"
                        : "Due " + r.next + " · " + r.interval + " day interval"}
                      {r.performance !== null && r.performance < 50
                        ? " · Revisit the concept and practise first"
                        : ""}
                    </p>
                  </div>
                ))}
              </details>
            ) : null;
          })}
        </section>
      </div>
    </div>
  );
}

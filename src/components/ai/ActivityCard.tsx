import { useState } from "react";
import { useQueryClient } from "@tanstack/react-query";
import type { Card, Plan } from "@/types/activities";
import { chatApi } from "@/services/api";
import { MessageResponse } from "@/components/ai-elements/message";
import { CopyButton } from "./Common";
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog";

const btn =
  "rounded-lg border px-3 py-1.5 text-xs font-medium hover:bg-primary/10 disabled:opacity-50";
const main = btn + " bg-primary text-primary-foreground hover:bg-primary/80";
type Resource = { title: string; route: string };
function ResourceLink({ item, label }: { item: Resource; label?: string }) {
  if (!/^\/(?:learn\/[\w-]+\/[\w-]+\?lesson=[\w-]+|practice\/[\w-]+|visualizer)$/.test(item.route))
    return null;
  return (
    <a className="block text-primary underline-offset-4 hover:underline" href={item.route}>
      {label || item.title} ↗
    </a>
  );
}
function Links({ items }: { items: Resource[] }) {
  return items.map((item, i) => <ResourceLink key={i} item={item} />);
}
function Snippet({ syntax, code }: { syntax: string; code: string }) {
  const fence = "`".repeat(
    Math.max(3, ...Array.from(code.matchAll(/`+/g), (m) => m[0].length + 1)),
  );
  return (
    <div className="min-w-0 overflow-auto">
      <div className="flex items-center justify-between">
        {syntax}
        <CopyButton text={code} label="Copy code" />
      </div>
      <MessageResponse controls={false}>
        {fence + syntax + "\n" + code + "\n" + fence}
      </MessageResponse>
    </div>
  );
}
type Change = (action: string, fields?: object) => void;
function Days({ plan, change }: { plan: Plan; change?: Change }) {
  return (
    <div className="space-y-2">
      <h4 className="font-semibold">
        {plan.topic} · {plan.days.length} days
      </h4>
      <p className="text-xs text-muted-foreground">
        {plan.goal} · {plan.minutes} min/day · {plan.days.filter((d) => d.checked).length} days
        checked
      </p>
      {plan.remaining > 0 && <p>{plan.remaining} lessons will need extra time.</p>}
      {plan.days.map((day, i) => (
        <details key={i} className="border-b py-1">
          <summary className="cursor-pointer">
            {day.checked ? "✓ " : ""}Day {i + 1} · {day.topic}
          </summary>
          <div className="pl-3 py-2 text-sm">
            <Links items={day.lessons} />
            {day.practice && (
              <ResourceLink item={day.practice} label={"Practice · " + day.practice.title} />
            )}
            <p>Revision · {day.revision}</p>
            {change && (
              <label>
                <input
                  type="checkbox"
                  checked={day.checked}
                  onChange={(e) => change("update", { day: i, checked: e.target.checked })}
                />{" "}
                Check day in plan only
              </label>
            )}
          </div>
        </details>
      ))}
      {change && (
        <form
          className="flex flex-wrap items-center gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            change("update", { minutes: Number(new FormData(e.currentTarget).get("minutes")) });
          }}
        >
          <input
            aria-label="Daily minutes"
            name="minutes"
            className="w-20 rounded border bg-background px-2"
            type="number"
            min={10}
            max={300}
            defaultValue={plan.minutes}
          />
          <button className={btn}>Update minutes</button>
          <button
            type="button"
            className={btn}
            onClick={() => {
              if (window.confirm("Delete this saved plan?")) change("delete");
            }}
          >
            Delete plan
          </button>
        </form>
      )}
    </div>
  );
}
export function SavedPlans({ refresh }: { refresh: () => void }) {
  const [open, setOpen] = useState(false),
    [plans, setPlans] = useState<Plan[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  async function load(plan?: Plan, action?: string, fields?: object) {
    setError("");
    setBusy(true);
    try {
      if (plan) {
        await chatApi.plan(plan.id, { version: plan.version, action, ...fields });
        refresh();
      }
      setPlans(await chatApi.plans());
    } catch {
      setError("Unable to update plans. Reopen to refresh.");
    } finally {
      setBusy(false);
    }
  }
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <button
        className="self-end px-4 text-xs text-primary"
        onClick={() => {
          setOpen(true);
          void load();
        }}
      >
        Saved plans
      </button>
      <DialogContent className="max-h-[85dvh] overflow-y-auto">
        <DialogTitle>Saved study plans</DialogTitle>
        {error && <p role="alert">{error}</p>}
        {busy ? "Updating…" : !plans.length && !error ? "No saved plans yet." : null}
        <fieldset disabled={busy} className="min-w-0 space-y-6">
          {plans.map((p) => (
            <Days key={p.id} plan={p} change={(action, fields) => void load(p, action, fields)} />
          ))}
        </fieldset>
      </DialogContent>
    </Dialog>
  );
}
export function ActivityCard({
  card: c,
  update,
  ask,
}: {
  card: Card;
  update: (c: Card) => void;
  ask: (text: string) => void;
}) {
  const [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [reply, setReply] = useState("");
  const client = useQueryClient();
  async function act(action: string, fields?: object) {
    if (busy) return;
    setBusy(true);
    setError("");
    try {
      const next = await chatApi.activity(c.id, { action, version: c.version, ...fields });
      update(next);
      setReply("");
      if (action === "submit") void client.invalidateQueries({ queryKey: ["progress"] });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not update this activity. Please retry.");
    } finally {
      setBusy(false);
    }
  }
  function body() {
    switch (c.kind) {
      case "recommend_problems":
        return c.items.map((item) => (
          <div
            key={item.title}
            className="flex flex-wrap items-center justify-between gap-2 border-b py-2 last:border-0"
          >
            <div>
              <strong>{item.title}</strong>
              <p className="text-xs text-muted-foreground">
                {item.difficulty} · {item.topic} · {item.solved ? "Solved" : "Unsolved"}
              </p>
            </div>
            <ResourceLink item={item} label="Solve Problem" />
          </div>
        ));
      case "get_daily_learning_plan":
      case "get_due_revisions":
      case "recommend_next_topic":
        return <Links items={c.links}/>;
      case "find_visualizer":
        return <ResourceLink item={c} label="Open Visualizer" />;
      case "generate_quiz": {
        const q = c.questions[c.index]!;
        const draft = (index: number, answers = c.answers) => act("draft", { index, answers });
        return (
          <>
            <strong>
              {c.topic} · {c.difficulty}
            </strong>
            {c.result ? (
              <>
                <p className="text-lg font-semibold">
                  {c.result.correct}/{c.result.total} correct · {c.result.score}%
                </p>
                {c.questions.map((question) => (
                  <details key={question.id}>
                    <summary className="cursor-pointer">{question.question}</summary>
                    <p>Your choice · {question.options[c.answers[question.id]!]}</p>
                    <p>Correct · {question.options[question.answer!]}</p>
                    <p>{question.explanation}</p>
                  </details>
                ))}
                <button className={btn} onClick={() => act("retake")}>
                  Retake
                </button>
              </>
            ) : (
              <>
                <p>
                  {c.index + 1}/{c.questions.length} · {q.question}
                </p>
                {q.options.map((option, i) => (
                  <button
                    className={
                      btn +
                      " block w-full text-left aria-pressed:border-primary aria-pressed:bg-primary/15"
                    }
                    key={i}
                    aria-pressed={c.answers[q.id] === i}
                    onClick={() => draft(c.index, { ...c.answers, [q.id]: i })}
                  >
                    {option}
                  </button>
                ))}
                <div className="flex flex-wrap gap-2">
                  <button className={btn} disabled={!c.index} onClick={() => draft(c.index - 1)}>
                    Previous
                  </button>
                  {c.index < c.questions.length - 1 ? (
                    <button className={main} onClick={() => draft(c.index + 1)}>
                      Next
                    </button>
                  ) : (
                    <button
                      className={main}
                      disabled={Object.keys(c.answers).length !== c.questions.length}
                      onClick={() => act("submit", { answers: c.answers, index: c.index })}
                    >
                      Submit quiz
                    </button>
                  )}
                </div>
              </>
            )}
          </>
        );
      }
      case "create_study_plan":
        return (
          <>
            <Days plan={c} />
            <button className={main} disabled={c.saved} onClick={() => act("save")}>
              {c.saved ? "Saved · manage in Saved plans" : "Save Study Plan"}
            </button>
          </>
        );
      case "analyze_weak_topics":
        return c.topics.length ? (
          c.topics.map((t) => (
            <div key={t.topic}>
              <strong>
                {t.topic} · {t.accuracy}% across {t.checks} checks
              </strong>
              <p>
                {t.completed} lessons completed · {t.solved}/{t.attempted} problems solved
              </p>
              <Links items={t.links} />
              <button className={btn} onClick={() => ask("Give me a quiz on " + t.topic)}>
                Start revision quiz
              </button>
            </div>
          ))
        ) : (
          <button className={btn} onClick={() => ask("Give me a diagnostic quiz on DSA")}>
            Take diagnostic quiz
          </button>
        );
      case "review_code":
        return (
          <>
            {c.sections.map((s, i) => (
              <p key={i}>
                <strong>{s.title}</strong>
                <br />
                {s.body}
              </p>
            ))}
            <p>{c.explanation}</p>
            <Snippet code={c.improvedCode} syntax={c.syntax} />
          </>
        );
      case "explain_error":
        return (
          <>
            <strong>{c.meaning}</strong>
            <p>{c.cause}</p>
            <p>{c.section}</p>
            <p>{c.fix}</p>
            <Snippet syntax={c.syntax} code={c.correctedCode} />
            {c.tips.map((t, i) => (
              <p key={i}>{t}</p>
            ))}
          </>
        );
      case "mock_interview":
        return (
          <>
            <strong>
              {c.topic} · {c.difficulty} interview
            </strong>
            {c.history.map((row, i) => (
              <details key={i} open={i === c.history.length - 1}>
                <summary className="cursor-pointer">
                  {i + 1}. {row.question}
                </summary>
                <p>{row.answer || "Skipped"}</p>
                <p>
                  {row.feedback} {row.answer && " · Estimated " + row.score + "/10"}
                </p>
              </details>
            ))}
            {c.report ? (
              <>
                <p>
                  Attempted {c.report.attempted}/{c.count} · AI estimate{" "}
                  {c.report.score === null ? "unavailable" : c.report.score + "/10"}
                </p>
                <p>Strengths · {c.report.strengths.join(", ") || "Insufficient evidence"}</p>
                <p>Review · {c.report.revise.join(", ") || "No gaps identified"}</p>
                <Links items={[...c.report.lessons, ...c.report.problems]} />
              </>
            ) : (
              <>
                {c.state === "paused" ? (
                  <button className={main} onClick={() => act("resume")}>
                    Resume
                  </button>
                ) : (
                  <>
                    <p>
                      {c.history.length + 1}/{c.count} · {c.question}
                    </p>
                    <textarea
                      className="block w-full rounded-lg border bg-background px-3"
                      aria-label="Interview answer"
                      maxLength={2000}
                      value={reply}
                      onChange={(e) => setReply(e.target.value)}
                    />
                    <button
                      className={main}
                      disabled={!reply.trim()}
                      onClick={() => act("answer", { answer: reply })}
                    >
                      Submit answer
                    </button>{" "}
                    <button className={btn} onClick={() => act("skip")}>
                      Skip
                    </button>{" "}
                    <button className={btn} onClick={() => act("pause")}>
                      Pause
                    </button>
                  </>
                )}{" "}
                <button className={btn} onClick={() => act("end")}>
                  End interview
                </button>
              </>
            )}
          </>
        );
    }
  }
  return (
    <fieldset
      disabled={busy}
      className="min-w-0 space-y-3 rounded-xl border border-primary/25 bg-primary/5 p-3 text-sm leading-6 [overflow-wrap:anywhere] sm:p-4"
    >
      {body()}
      {busy && <p role="status">Updating…</p>}
      {error && (
        <p role="alert" className="text-destructive">
          {error}
        </p>
      )}
    </fieldset>
  );
}

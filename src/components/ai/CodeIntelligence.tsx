import { lazy, Suspense, useEffect, useRef, useState } from "react";
import { ClientOnly, useNavigate } from "@tanstack/react-router";
import { History, Maximize2, Minimize2, Undo2, Trash2, ScanSearch } from "lucide-react";
import { PageTitle } from "@/components/learning/Common";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog";
import { CopyButton } from "./Common";
import { mentorApi } from "@/services/api";
import type { Inputs, Analysis, Mode, HistoryItem } from "@/types/mentor";
import { MessageResponse } from "@/components/ai-elements/message";
const Editor = lazy(() => import("./MentorEditor"));
const Diff = lazy(() => import("./MentorEditor").then((m) => ({ default: m.DiffEditor })));
const modes = {
  smart: ["Smart Analysis", "Analyze Code"],
  review: ["Code Review", "Review Code"],
  debug: ["Debug Code", "Explain Error"],
} as const;
const inputStyle = "mt-2 w-full rounded-lg border bg-background p-3 text-sm";
export function CodeIntelligence({ initialMode = "smart" }: { initialMode?: Mode }) {
  const nav = useNavigate();
  const [form, set] = useState<Inputs>({
    mode: initialMode,
    code: "",
    programming_language: "python",
    error_message: "",
    problem_statement: "",
  });
  const [analysis, show] = useState<Analysis>(),
    [save, remember] = useState(false),
    [error, fail] = useState(""),
    [busy, wait] = useState(false);
  const [undo, backup] = useState<string>(),
    [full, expand] = useState(false),
    [diff, compare] = useState(false),
    [target, jump] = useState<{ line: number }>();
  const [history, open] = useState(false),
    [items, list] = useState<HistoryItem[]>([]),
    [sharing, share] = useState(false);
  const active = useRef<AbortController | null>(null),
    shareId = useRef(""),
    panel = useRef<HTMLElement>(null);
  const { mode, code, programming_language: language } = form;
  const r = analysis?.result;
  const changed =
    !!analysis &&
    (code !== analysis.inputs.code ||
      language !== analysis.inputs.programming_language ||
      form.error_message !== analysis.inputs.error_message ||
      form.problem_statement !== analysis.inputs.problem_statement);
  function edit(p: Partial<Inputs>) {
    set((v) => ({ ...v, ...p }));
    fail("");
  }
  function stop() {
    active.current?.abort();
    active.current = null;
    wait(false);
  }
  useEffect(() => () => active.current?.abort(), []);
  useEffect(() => {
    function escape(e: KeyboardEvent) {
      if (e.key === "Escape") expand(false);
    }
    window.addEventListener("keydown", escape);
    return () => window.removeEventListener("keydown", escape);
  }, []);
  async function analyze() {
    const controller = new AbortController();
    active.current = controller;
    wait(true);
    fail("");
    expand(false);
    try {
      const data = await mentorApi.analyze(form, save, crypto.randomUUID(), controller.signal);
      if (!controller.signal.aborted) {
        show(data);
        shareId.current = crypto.randomUUID();
        if (innerWidth < 1024) panel.current?.scrollIntoView({ behavior: "smooth" });
      }
    } catch {
      if (!controller.signal.aborted)
        fail("Could not analyze this input. Remove credentials, check its length and retry.");
    } finally {
      if (active.current === controller) stop();
    }
  }
  async function load(before?: number) {
    try {
      const rows = await mentorApi.history(before);
      list((old) => (before ? [...old, ...rows] : rows));
      open(true);
    } catch {
      fail("Could not load your history.");
    }
  }
  async function restore(id: number) {
    if (code && !confirm("Replace the current workspace with this analysis?")) return;
    try {
      const item = await mentorApi.open(id);
      stop();
      set(item.inputs);
      backup(undefined);
      show(item);
      open(false);
      shareId.current = crypto.randomUUID();
      fail("");
    } catch {
      fail("This analysis is unavailable.");
    }
  }
  async function remove(id?: number) {
    if (!confirm(id ? "Delete this analysis?" : "Clear your entire Code Mentor history?")) return;
    try {
      await mentorApi.remove(id);
      list((rows) => rows.filter((row) => id && row.id !== id));
      if (!id || analysis?.id === id) show(undefined);
    } catch {
      fail("Unable to delete history.");
    }
  }
  async function ask() {
    if (!analysis || !r) return;
    share(true);
    try {
      const notes = [
        r.summary,
        ...r.issues.map((i) => i.title + " · " + i.correction),
        r.corrected_code,
      ]
        .join("\n\n")
        .slice(0, 9900);
      const chat = await mentorApi.share(analysis.inputs, notes, shareId.current);
      await nav({ to: "/ai-assistant/$threadId", params: { threadId: chat.id } });
    } catch {
      fail("Could not open the assistant.");
    } finally {
      share(false);
    }
  }
  function apply(value: string) {
    backup(code);
    edit({ code: value });
    jump(undefined);
  }
  const fence = "~".repeat(
    Math.max(3, ...Array.from((r?.corrected_code ?? "").matchAll(/~+/g), (m) => m[0].length + 1)),
  );
  return (
    <>
      <PageTitle
        title="AI Code Mentor"
        subtitle="Review, debug and optimize your code with AI."
        action={
          <Button variant="outline" onClick={() => void load()}>
            <History />
            History
          </Button>
        }
      />
      <div className="mb-4 inline-flex max-w-full rounded-xl border bg-card p-1">
        {(Object.keys(modes) as Mode[]).map((k) => (
          <button
            key={k}
            aria-pressed={k === mode}
            className="rounded-lg px-3 py-2 text-xs font-medium text-muted-foreground aria-pressed:bg-primary/20 aria-pressed:text-foreground sm:text-sm"
            onClick={() => {
              stop();
              edit({ mode: k });
            }}
          >
            {modes[k][0]}
          </button>
        ))}
      </div>
      <div className="grid min-w-0 gap-4 lg:grid-cols-[minmax(0,1.12fr)_minmax(0,1fr)]">
        <section
          className={
            full
              ? "fixed inset-0 z-50 overflow-auto bg-background p-4"
              : "panel min-w-0 self-start overflow-hidden"
          }
        >
          <div className="flex flex-wrap items-center gap-1 p-3">
            <select
              aria-label="Programming language"
              className="mr-auto rounded-md border bg-background px-2 py-1.5 text-sm"
              value={language}
              onChange={(e) =>
                edit({ programming_language: e.target.value as Inputs["programming_language"] })
              }
            >
              {Object.entries({
                python: "Python",
                javascript: "JavaScript",
                java: "Java",
                cpp: "C++",
                c: "C",
              }).map(([k, v]) => (
                <option key={k} value={k}>
                  {v}
                </option>
              ))}
            </select>
            <CopyButton text={code} label="Copy editor code" />
            <Button
              size="icon"
              variant="ghost"
              aria-label="Undo change"
              disabled={undo === undefined}
              onClick={() => {
                edit({ code: undo ?? "" });
                backup(undefined);
              }}
            >
              <Undo2 />
            </Button>
            <Button size="icon" variant="ghost" aria-label="Clear code" onClick={() => apply("")}>
              <Trash2 />
            </Button>
            <Button
              size="icon"
              variant="ghost"
              aria-label={full ? "Collapse editor" : "Expand editor"}
              onClick={() => expand(!full)}
            >
              {full ? <Minimize2 /> : <Maximize2 />}
            </Button>
          </div>
          <ClientOnly>
            <Suspense fallback="Loading editor…">
              <Editor
                language={language}
                value={code}
                target={target}
                height={full ? "75dvh" : "clamp(280px,44vh,500px)"}
                onChange={(code) => edit({ code })}
              />
            </Suspense>
          </ClientOnly>
          <div className="space-y-3 p-4 text-sm">
            <details open={!!form.problem_statement}>
              <summary className="cursor-pointer">Problem statement · optional</summary>
              <textarea
                className={inputStyle}
                aria-label="Problem statement"
                maxLength={3000}
                value={form.problem_statement}
                onChange={(e) => edit({ problem_statement: e.target.value })}
              />
            </details>
            <details key={mode} open={mode === "debug" || !!form.error_message}>
              <summary className="cursor-pointer">Error message · optional</summary>
              <textarea
                className={inputStyle + " font-mono"}
                aria-label="Error message"
                placeholder="Paste a traceback or diagnostic"
                maxLength={4000}
                value={form.error_message}
                onChange={(e) => edit({ error_message: e.target.value })}
              />
            </details>
            <label className="flex items-center gap-2 text-xs">
              <input type="checkbox" checked={save} onChange={(e) => remember(e.target.checked)} />
              Save code and analysis to my history
            </label>
            <p className="text-xs text-muted-foreground">
              Remove credentials before sending code to Gemini.
            </p>
            {busy ? (
              <Button className="w-full" variant="outline" onClick={stop}>
                Cancel analysis
              </Button>
            ) : (
              <Button
                className="w-full"
                disabled={!code.trim() && (mode === "review" || !form.error_message.trim())}
                onClick={() => void analyze()}
              >
                <ScanSearch />
                {error ? "Retry analysis" : modes[mode][1]}
              </Button>
            )}
            {error && (
              <p role="alert" className="text-destructive">
                {error}
              </p>
            )}
          </div>
        </section>
        <section
          ref={panel}
          className="panel min-w-0 space-y-5 self-start p-5 text-sm leading-6 [overflow-wrap:anywhere]"
        >
          <div className="flex flex-wrap justify-between gap-2">
            <h2 className="font-semibold">Analysis</h2>
            <span className="text-xs text-cyan">Static review · code not executed</span>
          </div>
          {busy ? (
            <p role="status">Analyzing your {language} input…</p>
          ) : !r || !analysis ? (
            <div className="grid min-h-48 place-content-center gap-2 text-center text-muted-foreground">
              <ScanSearch className="mx-auto size-8 text-primary" />
              <p>Results will appear here.</p>
              <p className="text-xs">Add the expected behavior for a more precise review.</p>
            </div>
          ) : (
            <>
              <div>
                <p className="text-xs text-cyan">
                  {modes[r.analysis_type][0]} · {analysis.inputs.programming_language}
                </p>
                <p>{r.summary}</p>
                {changed && (
                  <p className="text-gold">
                    Input changed since analysis. Analyze again for updated line references.
                  </p>
                )}
              </div>
              {r.issues.map((i, j) => (
                <div key={j} className="border-t pt-3">
                  <span
                    className={
                      i.severity === "high"
                        ? "text-destructive"
                        : i.severity === "medium"
                          ? "text-gold"
                          : "text-cyan"
                    }
                  >
                    {i.severity} · {i.certainty}
                  </span>{" "}
                  {i.line && (
                    <button
                      disabled={changed}
                      className="ml-2 text-primary underline"
                      onClick={() => jump({ line: i.line! })}
                    >
                      Line {i.line}
                    </button>
                  )}
                  <h3 className="font-semibold">{i.title}</h3>
                  <p>{i.explanation}</p>
                  <p className="text-muted-foreground">{i.correction}</p>
                </div>
              ))}
              {r.complexity && (
                <div>
                  <h3 className="font-semibold">Complexity</h3>
                  <p className="font-mono text-xs text-cyan">
                    Time {r.complexity.time} · Auxiliary space {r.complexity.space}
                  </p>
                  {r.complexity.reason}
                </div>
              )}
              {!!r.edge_cases.length && (
                <div>
                  <h3 className="font-semibold">Edge cases · AI predictions</h3>
                  {r.edge_cases.map((x, i) => (
                    <details key={i}>
                      <summary className="cursor-pointer font-mono">{x.input}</summary>
                      <p>Expected · {x.expected}</p>
                      <p>Predicted · {x.predicted}</p>
                      <p>{x.explanation}</p>
                    </details>
                  ))}
                </div>
              )}
              {[r.suggestions, r.limitations].map(
                (rows, k) =>
                  rows.length > 0 && (
                    <div key={k}>
                      <h3 className="font-semibold">{k ? "Limitations" : "Suggestions"}</h3>
                      {rows.map((s, i) => (
                        <p key={i}>• {s}</p>
                      ))}
                    </div>
                  ),
              )}
              {r.corrected_code && (
                <div>
                  <div className="flex items-center justify-between">
                    <h3 className="font-semibold">Corrected code</h3>
                    <CopyButton text={r.corrected_code} label="Copy corrected code" />
                  </div>
                  <MessageResponse controls={false}>
                    {fence +
                      analysis.inputs.programming_language +
                      "\n" +
                      r.corrected_code +
                      "\n" +
                      fence}
                  </MessageResponse>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <Button size="sm" disabled={changed} onClick={() => apply(r.corrected_code)}>
                      Apply to Editor
                    </Button>
                    <Button variant="outline" size="sm" onClick={() => compare(true)}>
                      Compare Changes
                    </Button>
                  </div>
                </div>
              )}
              <Button variant="outline" disabled={sharing} onClick={() => void ask()}>
                Ask AI Assistant
              </Button>
              <p className="text-xs text-muted-foreground">
                Opens a saved chat with the analyzed input and feedback.
              </p>
            </>
          )}
        </section>
      </div>
      <Dialog open={diff} onOpenChange={compare}>
        <DialogContent className="sm:max-w-[92vw]">
          <DialogTitle>Original and suggested code</DialogTitle>
          {analysis && (
            <Suspense fallback="Loading comparison…">
              <Diff language={analysis.inputs.programming_language} original={analysis.inputs.code} modified={analysis.result.corrected_code} />
            </Suspense>
          )}
        </DialogContent>
      </Dialog>
      <Dialog open={history} onOpenChange={open}>
        <DialogContent className="max-h-[80dvh] overflow-auto">
          <DialogTitle>Analysis history</DialogTitle>
          {!items.length ? (
            <p>No saved analyses yet.</p>
          ) : (
            items.map((i) => (
              <div key={i.id} className="flex min-w-0 items-center gap-2 border-t pt-2">
                <button
                  className="min-w-0 grow text-left text-sm"
                  onClick={() => void restore(i.id)}
                >
                  <span className="text-xs text-cyan">
                    {i.inputs__mode} · {i.inputs__programming_language} ·{" "}
                    {new Date(i.created).toLocaleString()}
                  </span>
                  <span className="line-clamp-2">{i.result__summary}</span>
                </button>
                <Button
                  variant="ghost"
                  aria-label="Delete analysis"
                  onClick={() => void remove(i.id)}
                >
                  <Trash2 />
                </Button>
              </div>
            ))
          )}
          {!!items.length && (
            <Button variant="outline" onClick={() => void remove()}>
              Clear history
            </Button>
          )}
          {items.length > 0 && items.length % 25 === 0 && (
            <button onClick={() => void load(items.at(-1)?.id)}>Load earlier</button>
          )}
        </DialogContent>
      </Dialog>
    </>
  );
}

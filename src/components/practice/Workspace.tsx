import { Block, History, Results } from "./Results";
import { lazy, Suspense, useState, useMemo, useRef } from "react";
import { ClientOnly, Link } from "@tanstack/react-router";
import { useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, Loader2, Play, RotateCcw, Send } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { DifficultyBadge, PageTitle } from "@/components/learning/Common";
import { problemsApi } from "@/services/api";
import { celebrateXp } from "@/lib/rewards";
import type { Language, Problem, RunResult, SubmissionRecord } from "@/types/learning";
const CodeEditor = lazy(() => import("./CodeEditor"));
const languages: Record<Language, string> = {
  python: "Python",
  java: "Java",
  cpp: "C++",
  javascript: "JavaScript",
};
export function Workspace({
  problem: p,
  history: initial,
}: {
  problem: Problem;
  history: SubmissionRecord[];
}) {
  const qc = useQueryClient();
  const [language, setLanguage] = useState<Language>("python");
  const [drafts, setDrafts] = useState(p.starter);
  const [custom, setCustom] = useState<string[]>([]);
  const [tab, show] = useState("cases");
  const [sample, choose] = useState(0);
  const [result, setResult] = useState<RunResult>();
  const [busy, setBusy] = useState<"run" | "submit" | "custom" | null>(null);
  const [error, setError] = useState("");
  const [stale, mark] = useState(false);
  const revision = useRef(0),
    active = useRef(false);
  const retry = useRef<{
    code: string;
    language: Language;
    id: ReturnType<typeof crypto.randomUUID>;
  } | null>(null);
  const failedLine = result?.tests.find((t) => !t.passed)?.line;
  const target = useMemo(() => (failedLine ? { line: failedLine } : undefined), [failedLine]);
  function changed() {
    revision.current++;
    if (result || busy) mark(true);
    setResult(undefined);
    setError("");
  }
  function edit(code: string) {
    if (code === drafts[language]) return;
    changed();
    setDrafts((d) => ({ ...d, [language]: code }));
  }
  function restore(s: SubmissionRecord) {
    if (busy || !confirm("Replace your " + s.language + " draft with this submission?")) return;
    changed();
    setLanguage(s.language);
    setDrafts((d) => ({ ...d, [s.language]: s.code }));
    show("cases");
  }
  async function execute(mode: "run" | "submit" | "custom", stdin?: string) {
    if (active.current) return;
    const code = drafts[language],
      version = revision.current;
    active.current = true;
    setBusy(mode);
    setError("");
    setResult(undefined);
    mark(false);
    show("result");
    try {
      let response: RunResult;
      if (mode === "submit") {
        if (retry.current?.code !== code || retry.current.language !== language)
          retry.current = { code, language, id: crypto.randomUUID() };
        response = await problemsApi.submit(p.id, code, language, retry.current.id);
        retry.current = null;
        celebrateXp(response.xpEarned, "First verified solution");
        void qc.invalidateQueries();
      } else response = await problemsApi.run(p.id, code, language, stdin);
      if (revision.current === version) setResult(response);
    } catch (e) {
      if (revision.current === version)
        setError(
          e instanceof Error && e.name !== "ZodError" && !(e instanceof TypeError)
            ? e.message
            : "Execution service unavailable. Please try again.",
        );
    } finally {
      active.current = false;
      setBusy(null);
    }
  }
  return (
    <>
      <Button variant="ghost" asChild className="mb-3">
        <Link to="/practice">
          <ArrowLeft />
          Problems
        </Link>
      </Button>
      <PageTitle
        title={p.title}
        subtitle={p.topics.join(" · ")}
        action={<DifficultyBadge value={p.difficulty} />}
      />
      <div className="grid min-w-0 gap-6 xl:grid-cols-2">
        <section className="min-w-0">
          <div className="space-y-5 pt-3">
            <p className="text-sm leading-7 text-muted-foreground">{p.description}</p>
            {p.examples.map((ex, i) => (
              <section key={i}>
                <h2 className="mb-2 text-sm font-semibold">Example {i + 1}</h2>
                <div className="rounded-lg border bg-surface p-4 font-mono text-xs leading-6">
                  <p>
                    <span className="text-muted-foreground">Input: </span>
                    <span className="whitespace-pre-wrap">{ex.input || "(empty)"}</span>
                  </p>
                  <p>
                    <span className="text-muted-foreground">Output: </span>
                    <span className="text-cyan">{ex.output}</span>
                  </p>
                  {ex.explanation && (
                    <p className="mt-2 font-sans text-muted-foreground">{ex.explanation}</p>
                  )}
                </div>
              </section>
            ))}
            <section>
              <h2 className="mb-2 text-sm font-semibold">Constraints</h2>
              <ul className="space-y-2 font-mono text-xs text-muted-foreground">
                {p.constraints.map((c) => (
                  <li key={c}>• {c}</li>
                ))}
              </ul>
            </section>
            <section className="border-t pt-4">
              <h2 className="text-sm font-semibold">Expected complexity</h2>
              <p className="mt-2 font-mono text-xs text-cyan">
                Time: {p.expected.time} · Space: {p.expected.space}
              </p>
              <h2 className="mt-4 text-sm font-semibold">Input / output</h2>
              <p className="mt-2 text-xs text-muted-foreground">
                Input: {p.inputFormat}
                <br />
                Output: {p.outputFormat}
              </p>
            </section>
            <p className="text-sm text-cyan">
              {language === "python"
                ? "Python sandbox (Monty subset). Return a value from solve(lines). Each line is a string."
                : language === "javascript"
                  ? "Return a value from solve(input). The input is one raw string."
                  : "Read standard input and print only the required result. Requires an isolated compiler."}
            </p>
          </div>
        </section>
        <section className="min-w-0">
          <div className="overflow-hidden rounded-lg border">
            <div className="flex items-center justify-between bg-surface px-3 py-2">
              <Select
                value={language}
                onValueChange={(v) => {
                  if (v in languages && v !== language) {
                    changed();
                    setLanguage(v as Language);
                  }
                }}
              >
                <SelectTrigger aria-label="Code language" className="w-36">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {Object.entries(languages).map(([v, label]) => (
                    <SelectItem key={v} value={v}>
                      {label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <Button
                variant="ghost"
                size="icon"
                aria-label="Reset code"
                title="Reset code"
                disabled={!!busy}
                onClick={() => edit(p.starter[language])}
              >
                <RotateCcw />
              </Button>
            </div>
            <div className="h-[420px] min-h-60 max-h-[80vh] resize-y overflow-hidden">
              <ClientOnly fallback={<div className="h-[420px] bg-surface" />}>
                <Suspense fallback={<div className="h-[420px] bg-surface" />}>
                  <CodeEditor
                    language={language}
                    value={drafts[language]}
                    onChange={edit}
                    target={target}
                    height="100%"
                  />
                </Suspense>
              </ClientOnly>
            </div>
          </div>
          <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
            <span className="text-xs text-gold">Isolated execution</span>
            <div className="flex gap-2">
              <Button
                variant="outline"
                onClick={() => execute("run")}
                disabled={!!busy || !drafts[language].trim()}
              >
                {busy === "run" ? <Loader2 className="animate-spin" /> : <Play />}Run Code
              </Button>
              <Button
                onClick={() => execute("submit")}
                disabled={!!busy || !drafts[language].trim()}
              >
                {busy === "submit" ? <Loader2 className="animate-spin" /> : <Send />}Submit
              </Button>
            </div>
          </div>
          <Tabs
            value={tab}
            onValueChange={show}
            className="panel mt-4 min-w-0 min-h-48 max-h-[78vh] resize-y overflow-auto p-3"
          >
            <TabsList className="w-full flex-wrap h-auto">
              <TabsTrigger value="cases">Test Cases</TabsTrigger>
              <TabsTrigger value="result">Test Result</TabsTrigger>
              <TabsTrigger value="history">Submission History</TabsTrigger>
            </TabsList>
            <TabsContent value="cases" className="space-y-3 pt-2">
              <div className="flex gap-2 flex-wrap">
                {p.examples.map((_, i) => (
                  <Button
                    key={i}
                    size="sm"
                    variant={sample === i ? "secondary" : "ghost"}
                    onClick={() => choose(i)}
                  >
                    Case {i + 1}
                  </Button>
                ))}
              </div>
              <Block title="Input" value={p.examples[sample]?.input ?? ""} />
              <Block title="Expected output" value={p.examples[sample]?.output ?? ""} />
              {custom.map((val, i) => (
                <div key={i} className="space-y-2">
                  <label className="text-xs">
                    Edit Input {i + 1}
                    <Textarea
                      className="font-mono"
                      value={val}
                      onChange={(e) => {
                        changed();
                        setCustom(custom.map((v, j) => (i === j ? e.target.value : v)));
                      }}
                    />
                  </label>
                  <Button
                    size="sm"
                    disabled={!!busy || !drafts[language].trim()}
                    onClick={() => execute("custom", val)}
                  >
                    Run Custom Input
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    onClick={() => {
                      changed();
                      setCustom(custom.filter((_, j) => j !== i));
                    }}
                  >
                    Remove Test Case
                  </Button>
                </div>
              ))}
              <div className="flex gap-2 flex-wrap">
                <Button
                  variant="outline"
                  onClick={() => setCustom([...custom, p.examples[sample]?.input ?? ""])}
                >
                  Add Test Case
                </Button>
                <Button
                  variant="ghost"
                  onClick={() => {
                    choose(0);
                    changed();
                    setCustom([]);
                  }}
                >
                  Reset Sample Cases
                </Button>
              </div>
            </TabsContent>
            <TabsContent value="result" className="pt-2 min-w-0">
              {stale ? (
                <p role="status">Previous results belong to an older version. Run again.</p>
              ) : busy ? (
                <p role="status">Waiting for the judge...</p>
              ) : error ? (
                <p role="alert" className="text-amber-400">
                  {error}
                </p>
              ) : result ? (
                <Results result={result} p={p} language={language} code={drafts[language]} />
              ) : (
                <p>Run code to see test results.</p>
              )}
            </TabsContent>
            <TabsContent value="history">
              <History rows={initial} restore={restore} />
            </TabsContent>
          </Tabs>
        </section>
      </div>
    </>
  );
}

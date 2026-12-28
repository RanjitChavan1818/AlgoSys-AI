import { useState } from "react";
import { Check, Copy, X } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { mentorApi } from "@/services/api";
import type { Analysis, Inputs } from "@/types/mentor";
import type { Problem, Language, RunResult, SubmissionRecord } from "@/types/learning";

export function Block({
  title,
  value,
  compare,
}: {
  title: string;
  value: string;
  compare?: string;
}) {
  let first = 0,
    end = value.length;
  if (compare !== undefined) {
    while (first < value.length && value[first] === compare[first]) first++;
    while (
      end > first &&
      value[end - 1] === compare[compare.length - (value.length - end) - 1] &&
      compare.length - (value.length - end) > first
    )
      end--;
  }
  return (
    <div className="min-w-0">
      <div className="flex items-center justify-between uppercase text-xs tracking-wide text-muted-foreground">
        {title}
        <Button
          size="icon"
          variant="ghost"
          aria-label={"Copy " + title}
          onClick={async () => {
            try {
              await navigator.clipboard.writeText(value);
              toast.success("Copied");
            } catch {
              toast.error("Copy unavailable");
            }
          }}
        >
          <Copy />
        </Button>
      </div>
      <pre className="rounded-lg border bg-background/70 p-3 overflow-auto max-h-48 text-xs leading-5">
        {value === "" ? (
          <i className="text-muted-foreground">{title === "Input" ? "Empty input" : "No output"}</i>
        ) : compare === undefined ? (
          value
        ) : (
          <>
            {value.slice(0, first)}
            <mark className="bg-rose-400/25 text-rose-200">{value.slice(first, end)}</mark>
            {value.slice(end)}
          </>
        )}
      </pre>
    </div>
  );
}
function Mentor({ input }: { input: Inputs }) {
  const [lang, setLang] = useState<NonNullable<Inputs["explanation_language"]>>("English");
  const [analysis, set] = useState<Analysis>(),
    [busy, wait] = useState(false),
    [step, reveal] = useState(0);
  async function explain() {
    wait(true);
    try {
      set(
        await mentorApi.analyze(
          { ...input, explanation_language: lang },
          false,
          crypto.randomUUID(),
          AbortSignal.timeout(90000),
        ),
      );
      reveal(0);
    } catch {
      toast.error("AI explanation unavailable. Your verdict has not changed.");
    } finally {
      wait(false);
    }
  }
  return (
    <div className="border-t pt-4 text-sm space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <Button disabled={busy} variant="outline" onClick={explain}>
          {busy ? "Asking Code Mentor…" : "Explain with AI"}
        </Button>
        <select
          aria-label="Explanation language"
          className="bg-card border p-2 rounded-lg"
          value={lang}
          disabled={busy}
          onChange={(e) => {
            setLang(e.target.value as typeof lang);
            set(undefined);
          }}
        >
          {["English", "Marathi", "Romanized Marathi"].map((v) => (
            <option key={v}>{v}</option>
          ))}
        </select>
      </div>
      {analysis && (
        <>
          <p className="text-cyan">Code Mentor · Suggested explanation</p>
          <p>{analysis.result.summary}</p>
          {analysis.result.issues.map((issue, i) => (
            <section key={i} className="space-y-1">
              <b>
                {issue.line && "Line " + issue.line + " · "}
                {issue.title}
              </b>
              <p>{issue.explanation}</p>
              {step >= 1 && <p className="text-cyan">{issue.correction}</p>}
            </section>
          ))}
          {step >= 1 && analysis.result.suggestions.map((s) => <p key={s}>{s}</p>)}
          {step === 0 ? (
            <Button onClick={() => reveal(1)}>Show hints</Button>
          ) : (
            analysis.result.corrected_code &&
            (step === 1 ? (
              <Button onClick={() => reveal(2)}>Reveal suggested solution</Button>
            ) : (
              <Block title="Suggested solution" value={analysis.result.corrected_code} />
            ))
          )}
        </>
      )}
    </div>
  );
}
export function Results({
  result: r,
  p,
  language,
  code,
}: {
  result: RunResult;
  p: Problem;
  language: Language;
  code: string;
}) {
  const failure = r.tests.find((t) => !t.passed);
  const [index, select] = useState(
    Math.max(
      0,
      r.tests.findIndex((t) => !t.passed),
    ),
  );
  const test = r.tests[index]!;
  const success = r.passed === r.total;
  const details = [
    r.status,
    failure?.message,
    failure?.stderr,
    failure?.line && "Line " + failure.line,
    failure && "Input " + failure.input.slice(0, 900),
    failure && "Actual " + failure.actual.slice(0, 800),
    failure && "Expected " + failure.expected.slice(0, 800),
    r.hiddenFailure && "Private test failure. No private data available.",
  ]
    .filter(Boolean)
    .join("\n")
    .slice(0, 3900);
  return (
    <div className="space-y-4 min-w-0">
      <div role="status">
        <h3
          className={
            "font-semibold text-lg " +
            (success
              ? "text-success"
              : r.status === "Wrong Answer"
                ? "text-rose-400"
                : "text-amber-400")
          }
        >
          {r.status}
        </h3>
        <p className="text-sm text-muted-foreground">
          {r.passed} / {r.total} passed · {r.executed - r.passed} failed · {r.total - r.executed}{" "}
          unexecuted
          {r.timeMs != null && " · " + r.timeMs.toFixed(1) + " ms"}
          {r.memoryKb != null && " · " + r.memoryKb + " KB"}
          {r.xpEarned > 0 && " · +" + r.xpEarned + " XP"}
        </p>
      </div>
      {r.hiddenFailure && r.status === "Time Limit Exceeded" && (
        <p className="text-amber-300 text-sm">
          Your program exceeded the allowed execution time. Check for a non-terminating loop or
          inefficient work.
        </p>
      )}
      {r.hiddenFailure && (
        <p className="text-amber-300 text-sm">
          Your solution failed a hidden test case. Its input and output are private.
        </p>
      )}
      <div className="flex flex-wrap gap-2">
        {r.tests.map((t, i) => (
          <Button
            size="sm"
            key={i}
            aria-pressed={index === i}
            variant={index === i ? "secondary" : "ghost"}
            onClick={() => select(i)}
          >
            {t.passed ? <Check className="text-success" /> : <X className="text-rose-400" />}Case{" "}
            {i + 1}
          </Button>
        ))}
      </div>
      {test.message && (
        <p className="text-sm text-amber-300 whitespace-pre-wrap break-words">{test.message}</p>
      )}
      {test.line && (
        <Block
          title={"Line " + test.line + (test.column ? ", column " + test.column : "")}
          value={code.split("\n")[test.line - 1] ?? ""}
        />
      )}
      <Block title="Input" value={test.input} />
      <div className="grid sm:grid-cols-2 gap-3">
        <Block
          title="Your output"
          value={test.actual}
          {...(!test.passed ? { compare: test.expected } : {})}
        />
        <Block title="Expected output" value={test.expected} />
      </div>
      {test.stdout && <Block title="Console output" value={test.stdout} />}
      {test.stderr && test.stderr !== test.message && (
        <Block title="Diagnostics" value={test.stderr} />
      )}
      {!success && (
        <Mentor
          input={{
            mode: "debug",
            programming_language: language,
            code,
            problem_statement:
              p.title + "\n" + p.description + "\n" + p.inputFormat + "\n" + p.outputFormat,
            error_message: details,
          }}
        />
      )}
    </div>
  );
}
export function History({
  rows,
  restore,
}: {
  rows: SubmissionRecord[];
  restore: (v: SubmissionRecord) => void;
}) {
  if (!rows.length) return <p className="text-muted-foreground text-sm">No submissions yet.</p>;
  return (
    <div className="divide-y">
      {rows.map((s) => (
        <details key={s.id} className="py-3 text-sm">
          <summary className="cursor-pointer">
            <span className={s.status === "Accepted" ? "text-success" : "text-amber-400"}>
              {s.status}
            </span>{" "}
            · {s.language} {s.total != null && " · " + s.passed + "/" + s.total}
            <p className="text-xs text-muted-foreground mt-1">
              {new Date(s.when).toLocaleString()}
              {s.timeMs != null && " · " + s.timeMs.toFixed(1) + " ms"}
              {s.memoryKb != null && " · " + s.memoryKb + " KB"}
            </p>
          </summary>
          {s.code && (
            <>
              <Block title="Submitted code" value={s.code} />
              <Button className="mt-2" onClick={() => restore(s)}>
                Restore Code to Editor
              </Button>
            </>
          )}
        </details>
      ))}
    </div>
  );
}

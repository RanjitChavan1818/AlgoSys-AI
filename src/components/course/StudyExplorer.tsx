import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { patternRows, traceCalls, limits, type Mode } from "@/lib/pattern-recursion";

const field = "rounded-md border bg-background px-2 py-1.5 text-sm text-foreground";
export function usePlayback(count: number) {
  const [index, set] = useState(0);
  const [playing, play] = useState(false);
  const [speed, pace] = useState(1);
  const step = Math.min(index, Math.max(0, count - 1));
  const end = step >= count - 1;
  function jump(to: number) {
    play(false);
    set(to);
  }
  useEffect(() => {
    if (!playing || end) return;
    const timer = setTimeout(() => set(step + 1), 1250 / speed);
    return () => clearTimeout(timer);
  }, [playing, end, step, speed]);
  const controls = (
    <div className="flex flex-wrap items-center gap-2">
      <Button size="sm" variant="outline" disabled={step === 0} onClick={() => jump(step - 1)}>
        Previous
      </Button>
      <Button
        size="sm"
        disabled={count < 2}
        onClick={() => {
          if (end) {
            set(0);
            play(true);
          } else play(!playing);
        }}
      >
        {end ? "Replay" : playing ? "Pause" : "Play"}
      </Button>
      <Button size="sm" variant="outline" disabled={end} onClick={() => jump(step + 1)}>
        Next
      </Button>
      <Button size="sm" variant="ghost" onClick={() => jump(0)}>
        Reset
      </Button>
      <select
        aria-label="Playback speed"
        className={field}
        value={speed}
        onChange={(e) => pace(Number(e.target.value))}
      >
        {[0.5, 1, 2, 4].map((s) => (
          <option key={s} value={s}>
            {s}×
          </option>
        ))}
      </select>
      <span className="ml-auto text-xs text-muted-foreground">
        {step + 1} / {count}
      </span>
    </div>
  );
  return { step, controls, jump, reset: () => jump(0) };
}

function PatternLab({ pattern }: { pattern: string }) {
  const [n, change] = useState(4);
  const rows = patternRows(pattern, n);
  const { step, controls, reset } = usePlayback(rows.length);
  const row = rows[step]!;
  return (
    <section className="space-y-3 rounded-xl border p-4 text-sm" aria-label="Pattern visualizer">
      <label className="flex flex-wrap items-center gap-3 font-medium">
        {pattern === "diamond" || pattern === "butterfly" ? "Upper rows" : "Rows"} · {n}
        <input
          aria-label="Rows"
          type="range"
          className="min-w-0 flex-1 accent-primary"
          min={1}
          max={pattern === "continuous" ? 6 : 9}
          value={n}
          onChange={(e) => {
            reset();
            change(+e.target.value);
          }}
        />
      </label>
      <div className="overflow-x-auto rounded-lg bg-muted/40 py-3">
        <div className="mx-auto w-max min-w-32 font-mono text-base leading-6">
          {rows.map((r, i) => (
            <div
              key={i}
              className={
                "whitespace-pre px-3 " +
                (i === step
                  ? "bg-primary/20 text-cyan"
                  : i > step
                    ? "text-muted-foreground/50"
                    : "")
              }
              aria-current={i === step ? "step" : undefined}
            >
              {r.text}
            </div>
          ))}
        </div>
      </div>
      <p aria-live="polite">
        Outer row r = {step + 1} · Leading spaces = {row.padding} · Inner loop c ={" "}
        {row.columns === 1 ? "1" : "1…" + row.columns}
      </p>
      {controls}
    </section>
  );
}

const names: Record<Mode, string> = {
  factorial: "Factorial",
  fib: "Fibonacci",
  sum: "Sum of N numbers",
  search: "Recursive binary search",
};
const defaults = { factorial: 4, fib: 5, sum: 4, search: 9 };
function RecursionLab({ initial }: { initial: Mode }) {
  const [mode, choose] = useState(initial);
  const [raw, change] = useState(String(defaults[initial]));
  const [list, edit] = useState("2, 4, 7, 9, 12");
  const search = mode === "search";
  const array = list.trim() ? list.split(",").map((x) => (x.trim() ? Number(x) : NaN)) : [];
  const events = traceCalls(mode, raw.trim() ? Number(raw) : NaN, array);
  const { step, controls, reset } = usePlayback(events.length);
  const current = events[step];
  const stack = current?.stack ?? [];
  const active = stack.at(-1);
  const history = events.slice(0, step + 1);
  const calls = history.filter((e) => e.status === "Call").map((e) => e.stack.at(-1)!);
  const returned = new Map(
    history.filter((e) => e.status === "Return").map((e) => [e.stack.at(-1)!.id, e.value]),
  );
  function tree(id: number): React.ReactNode {
    const call = calls.find((c) => c.id === id)!;
    const children = calls.filter((c) => c.parent === id);
    return (
      <li key={id} className="shrink-0 px-1 text-center">
        <div
          className={
            "mx-auto w-fit whitespace-nowrap rounded px-1.5 py-1 " +
            (id === active?.id
              ? "bg-primary text-primary-foreground"
              : returned.has(id)
                ? "bg-cyan/10 text-cyan"
                : "bg-muted")
          }
        >
          {call.label}
          {returned.has(id) ? " = " + returned.get(id) : ""}
        </div>
        {children.length > 0 && (
          <>
            <div className="mx-auto h-2 w-px bg-muted-foreground" />
            <ul className="flex justify-center border-t pt-2">
              {children.map((child) => tree(child.id))}
            </ul>
          </>
        )}
      </li>
    );
  }
  return (
    <section aria-label="Recursion visualizer" className="space-y-3 rounded-xl border p-4 text-sm">
      <div className="flex flex-wrap items-end gap-3">
        <label className="grid min-w-0 gap-1">
          Trace
          <select
            className={field + " w-full"}
            value={mode}
            onChange={(e) => {
              const m = e.target.value as Mode;
              reset();
              choose(m);
              change(String(defaults[m]));
            }}
          >
            {Object.entries(names).map(([value, name]) => (
              <option key={value} value={value}>
                {name}
              </option>
            ))}
          </select>
        </label>
        <label className="grid gap-1">
          {search ? "Target" : "n (0–" + limits[mode] + ")"}
          <input
            className={field + " w-24"}
            type="number"
            min={search ? undefined : 0}
            max={search ? undefined : limits[mode]}
            value={raw}
            onChange={(e) => {
              reset();
              change(e.target.value);
            }}
          />
        </label>
        {search && (
          <label className="grid min-w-0 flex-1 gap-1 basis-48">
            Sorted integers
            <input
              className={field + " w-full"}
              maxLength={160}
              value={list}
              onChange={(e) => {
                reset();
                edit(e.target.value);
              }}
            />
          </label>
        )}
      </div>
      {!current ? (
        <p role="alert">
          {search
            ? "Enter an integer target and up to 16 sorted integers separated by commas."
            : "Enter a whole number from 0 to " + limits[mode] + "."}
        </p>
      ) : (
        <>
          {search && (
            <div className="flex flex-wrap gap-1">
              {array.map((x, i) => (
                <span
                  key={i}
                  className={
                    "rounded p-1.5 font-mono " +
                    (i === current.mid ? "bg-primary text-primary-foreground" : "bg-muted")
                  }
                >
                  {x}
                </span>
              ))}
            </div>
          )}
          <div className="flex flex-wrap items-baseline justify-between gap-2 text-xs font-semibold">
            <span>Call stack · newest first</span>
            <span className={current.status === "Base case" ? "text-amber-500" : "text-cyan"}>
              {current.status}
              {current.value !== undefined ? " → " + current.value : ""}
            </span>
          </div>
          <ol key={step} className="max-h-56 space-y-1 overflow-y-auto font-mono text-xs">
            {[...stack].reverse().map((frame, i) => (
              <li
                key={frame.id}
                className={
                  "flex flex-wrap justify-between gap-2 rounded p-2 " +
                  (i
                    ? "bg-muted/50"
                    : current.status === "Base case"
                      ? "bg-amber-500/15"
                      : "bg-primary/15")
                }
              >
                <strong>{frame.label}</strong>
                <span>
                  {frame.waiting}
                  {!i && current.value !== undefined ? " → " + current.value : ""}
                </span>
              </li>
            ))}
          </ol>
          <p aria-live="polite">{current.note}</p>
          {mode === "fib" && (
            <div>
              <div className="mb-2 text-xs font-semibold">
                Call tree · {calls.length} calls so far
              </div>
              <div className="overflow-x-auto pb-2">
                <ul className="mx-auto w-max font-mono text-xs">{tree(0)}</ul>
              </div>
            </div>
          )}
          {controls}
        </>
      )}
    </section>
  );
}
export default function StudyExplorer({ kind, example }: { kind: string; example: string }) {
  if (kind === "patterns") return <PatternLab pattern={example} />;
  if (!Object.hasOwn(names, example)) return null;
  return <RecursionLab initial={example as Mode} />;
}

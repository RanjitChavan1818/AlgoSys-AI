import { useState, useEffect, useMemo } from "react";
import { Button } from "@/components/ui/button";
import { randomArray } from "@/lib/algorithms";
import { modes, searchRuns, type SearchMode, type SearchRun } from "@/lib/search-lab";

const examples = (id: SearchMode) =>
  id === "sqrt"
    ? (["", "19"] as const)
    : id === "descending"
      ? (["56 38 23 16 12 8 5 2", "23"] as const)
      : id === "binary" || id === "compare"
        ? (["2 5 8 12 16 23 38 56", "23"] as const)
        : id === "answer"
          ? (["3 6 7 11", "8"] as const)
          : id === "rotated"
            ? (["6 8 10 12 1 3 5", "3"] as const)
            : id === "linear"
              ? (["15 8 23 4 19", "4"] as const)
              : (["1 2 4 4 4 6 8", "4"] as const);

function Track({ run, values, index }: { run: SearchRun; values: number[]; index: number }) {
  const { mode, frames, code } = run;
  const f = frames[Math.min(index, frames.length - 1)]!;
  const open = ["first", "last", "lower", "upper"].includes(mode);
  const answer = mode === "answer" || mode === "sqrt",
    linear = mode === "linear";
  const size = Math.max(0, f.hi - f.lo + (open ? 0 : 1));
  return (
    <div className="min-w-0 space-y-3 rounded-xl border bg-background/60 p-3">
      <div className="flex flex-wrap justify-between gap-2">
        <strong>{modes[mode]}</strong>
        <span className="font-mono text-cyan">
          {f.count} {answer ? "feasibility checks" : "probes"}
        </span>
      </div>
      <div className="flex flex-wrap gap-1.5">
        {values.map((v, i) => {
          const active = answer || (i >= f.lo && i < (open ? f.hi : f.hi + 1));
          const hit = !answer && f.result === i && mode !== "upper" && mode !== "lower";
          const color = hit
            ? "border-success bg-success/20 text-success"
            : !answer && f.mid === i
              ? "border-cyan bg-cyan/15 text-cyan"
              : linear && f.visited.includes(i)
                ? "border-primary bg-primary/15"
                : active
                  ? "bg-muted"
                  : "opacity-40";
          return (
            <div
              key={i}
              className={
                "grid min-w-10 place-items-center rounded-md border px-1 font-mono " + color
              }
            >
              <small>{i}</small>
              <b>{v}</b>
              <small className="h-4 text-[10px]">
                {answer
                  ? ""
                  : linear
                    ? i === f.mid
                      ? "i"
                      : f.visited.includes(i)
                        ? "✓"
                        : ""
                    : [i === f.lo ? "L" : "", i === f.mid ? "M" : "", i === f.hi ? "H" : ""].join(
                        "",
                      )}
              </small>
            </div>
          );
        })}
      </div>
      <div className="text-xs text-muted-foreground">
        {!linear && (
          <>
            Low {f.lo} · {mode === "answer" ? "Speed" : "Mid"} {f.mid < 0 ? "–" : f.mid} · High{" "}
            {f.hi}
            {open ? " (excluded)" : ""} ·{" "}
          </>
        )}
        {size} candidates
        {!answer && f.mid >= 0 && f.mid < values.length && (
          <p>
            Index {f.mid} / value {values[f.mid]}
          </p>
        )}
        {(linear || mode === "binary" || mode === "descending") && (
          <p>Worst time {linear ? "O(n)" : "O(log n)"} / extra space O(1)</p>
        )}
      </div>
      <p className="min-h-10 text-sm" aria-live="polite">
        {f.message}
        {f.result !== undefined && mode === "rotated" && f.result >= 0
          ? " · Found at index " + f.result
          : ""}
      </p>
      <pre className="overflow-auto rounded-lg bg-muted/40 py-2 text-xs">
        {code.map((line, i) => (
          <span
            key={i}
            className={
              "block min-w-max px-2 py-1 " + (i === f.line ? "bg-primary/25 text-cyan" : "")
            }
          >
            <span className="mr-3 text-muted-foreground">{i + 1}</span>
            {line}
          </span>
        ))}
      </pre>
    </div>
  );
}
export function SearchLab({ initial }: { initial: string }) {
  const [preset, setPreset] = useState("Custom input");
  const [mode, setMode] = useState<SearchMode>(initial as SearchMode);
  const [text, setText] = useState<string>(examples(mode)[0]),
    [key, setKey] = useState<string>(examples(mode)[1]);
  const [index, setIndex] = useState(0),
    [playing, play] = useState(false),
    [speed, setSpeed] = useState(1);
  function go(i: number) {
    play(false);
    setIndex(i);
  }
  const state = useMemo(() => {
    const a = text
      .trim()
      .split(/[\s,]+/)
      .filter(Boolean)
      .map(Number);
    try {
      return { a, runs: searchRuns(mode, a, key.trim() ? Number(key) : NaN) };
    } catch (e) {
      return { error: (e as Error).message };
    }
  }, [text, key, mode]);
  const total = state.runs ? Math.max(...state.runs.map((r) => r.frames.length)) : 0;
  const last = index + 1 >= total;
  useEffect(() => {
    if (!playing || last) return;
    const timer = setTimeout(() => setIndex((i) => i + 1), 900 / speed);
    return () => clearTimeout(timer);
  }, [playing, index, last, speed]);
  function random() {
    go(0);
    setPreset("Custom input");
    if (mode === "sqrt") {
      setKey(String(Math.floor(Math.random() * 1000)));
      return;
    }
    let a = randomArray(9, 40);
    if (mode !== "linear") a.sort((a, b) => a - b);
    if (mode === "descending") a.reverse();
    if (mode === "rotated") {
      a = Array.from(new Set(a));
      a = a.slice(3).concat(a.slice(0, 3));
    }
    setText(a.join(" "));
    setKey(String(mode === "answer" ? 14 : a[Math.floor(Math.random() * a.length)]));
  }
  const field =
    "mt-1 block w-full min-w-0 rounded-lg border bg-background px-3 py-2 text-sm text-foreground";
  return (
    <section className="min-w-0 space-y-3">
      <div className="grid items-end gap-3 text-xs text-muted-foreground sm:grid-cols-2">
        {initial === "compare" ? (
          <label>
            Input preset
            <select
              className={field}
              value={preset}
              onChange={(e) => {
                const name = e.target.value;
                go(0);
                setPreset(name);
                if (name === "Custom input") return;
                const duplicates = name === "Duplicate elements";
                setText(duplicates ? "1 2 4 4 4 6 8" : "2 5 8 12 16 23 38");
                setKey(
                  duplicates
                    ? "4"
                    : name === "Target at beginning"
                      ? "2"
                      : name === "Target at middle"
                        ? "12"
                        : name === "Target at end"
                          ? "38"
                          : "17",
                );
              }}
            >
              {[
                "Target at beginning",
                "Target at middle",
                "Target at end",
                "Target absent",
                "Duplicate elements",
                "Custom input",
              ].map((label) => (
                <option key={label}>{label}</option>
              ))}
            </select>
          </label>
        ) : (
          <label>
            Demonstration
            <select
              className={field}
              value={mode}
              onChange={(e) => {
                go(0);
                setPreset("Custom input");
                const m = e.target.value as SearchMode;
                setMode(m);
                setText(examples(m)[0]);
                setKey(examples(m)[1]);
              }}
            >
              {Object.entries(modes).map(([v, name]) => (
                <option key={v} value={v}>
                  {name}
                </option>
              ))}
            </select>
          </label>
        )}
        <Button onClick={random} variant="outline">
          {mode === "sqrt" ? "Random input" : "Random array"}
        </Button>
        {mode !== "sqrt" && (
          <label>
            {mode === "answer" ? "Pile sizes" : "Array · commas or spaces"}
            <input
              value={text}
              className={field}
              onChange={(e) => {
                go(0);
                setPreset("Custom input");
                setText(e.target.value);
              }}
            />
          </label>
        )}
        <label>
          {mode === "sqrt" ? "Nonnegative integer" : mode === "answer" ? "Hour limit" : "Target"}
          <input
            type="number"
            className={field}
            value={key}
            onChange={(e) => {
              go(0);
              setPreset("Custom input");
              setKey(e.target.value);
            }}
          />
        </label>
      </div>
      {state.runs ? (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <Button size="sm" disabled={!index} variant="outline" onClick={() => go(index - 1)}>
              Previous
            </Button>
            <Button
              size="sm"
              onClick={() => {
                if (last) setIndex(0);
                play(last || !playing);
              }}
            >
              {last ? "Replay" : playing ? "Pause" : "Play"}
            </Button>
            <Button size="sm" disabled={last} variant="outline" onClick={() => go(index + 1)}>
              Next
            </Button>
            <Button size="sm" variant="ghost" onClick={() => go(0)}>
              Reset
            </Button>
            <label>
              Speed{" "}
              <select
                className="rounded border bg-background"
                value={speed}
                onChange={(e) => setSpeed(Number(e.target.value))}
              >
                {[0.5, 1, 2, 4].map((v) => (
                  <option key={v} value={v}>
                    {v}×
                  </option>
                ))}
              </select>
            </label>
            <small>
              Step {index + 1} / {total}
            </small>
          </div>
          <input
            className="w-full accent-primary"
            type="range"
            aria-label="Execution step"
            value={index}
            max={total - 1}
            onChange={(e) => go(Number(e.target.value))}
          />
          <div className={"grid gap-3 " + (mode === "compare" ? "lg:grid-cols-2" : "")}>
            {state.runs.map((run) => (
              <Track key={run.mode} run={run} values={state.a} index={index} />
            ))}
          </div>
          <p className="text-xs text-muted-foreground">
            {mode === "sqrt"
              ? "Each check tests one possible root."
              : mode === "answer"
                ? "Each feasibility check scans all piles."
                : "One probe compares one array position with the target. Input validation is excluded."}{" "}
            {mode === "compare"
              ? "Both use the same sorted input. Binary search can find a different copy of a repeated key."
              : ""}
          </p>
        </>
      ) : (
        <p role="alert" className="text-amber-400">
          {state.error}
        </p>
      )}
    </section>
  );
}

export function SearchComparison() {
  const [n, resize] = useState(64);
  return (
    <details className="rounded-xl border p-3">
      <summary className="cursor-pointer font-semibold">Linear Search vs Binary Search</summary>
      <div className="my-4 space-y-4">
        <SearchLab initial="compare" />
        <label className="block text-sm">
          Worst-case probes for {n} elements
          <input
            className="block w-full accent-primary"
            type="range"
            min="1"
            max="4096"
            value={n}
            onChange={(e) => resize(Number(e.target.value))}
          />
        </label>
        {[n, Math.floor(Math.log2(n)) + 1].map((value, i) => (
          <div key={i} className="text-sm">
            {i ? "Binary" : "Linear"} / {value}
            <div
              className={"mt-1 h-2 rounded " + (i ? "bg-cyan" : "bg-primary")}
              style={{ width: (100 * value) / n + "%", minWidth: 2 }}
            />
          </div>
        ))}
        <p className="text-sm">
          Playback speed only changes the animation. Sorting first can cost O(n log n), and keeping
          a sorted array ordered can require shifting many items on insertion. A single scan often
          costs less for one lookup.
        </p>
      </div>
      <div className="mt-3 overflow-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr>
              <th>Feature</th>
              <th>Linear</th>
              <th>Binary</th>
            </tr>
          </thead>
          <tbody>
            {[
              ["Strategy", "Visit the next element", "Discard half by order"],
              ["Input", "Any order, including streams", "Sorted with fast indexing"],
              ["Best", "O(1)", "O(1)"],
              ["Average and worst", "O(n)", "O(log n)"],
              ["Iterative / recursive space", "O(1) / O(n)", "O(1) / O(log n)"],
              ["Worst probes, n > 0", "n", "⌊log₂ n⌋ + 1"],
              [
                "Trade-off",
                "Simple loop, slow repeated misses",
                "Fast queries, careful interval updates",
              ],
              ["Choose for", "One lookup in raw data", "Repeated queries on a sorted index"],
            ].map((row) => (
              <tr key={row[0]} className="border-t">
                {row.map((v, i) => (
                  <td key={i} className="p-2">
                    {v}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>For averages assume uniformly distributed successful positions.</p>
    </details>
  );
}

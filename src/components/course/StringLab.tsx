import { useEffect, useMemo, useState } from "react";
import { Button } from "@/components/ui/button";
import { labs, stringSteps } from "@/lib/string-lab";

export function StringLab({ mode }: { mode: string }) {
  return <Player key={mode} mode={mode} />;
}
function Player({ mode }: { mode: string }) {
  const [title, initial, target] = labs[mode]!;
  const [text, setText] = useState(initial),
    [pattern, setPattern] = useState(target ?? "");
  const [start, setStart] = useState(1),
    [end, setEnd] = useState(4);
  const [playing, setPlaying] = useState(false),
    [speed, setSpeed] = useState(1),
    [index, setIndex] = useState(0);
  const steps = useMemo(
    () => stringSteps(mode, text, pattern, start, end),
    [mode, text, pattern, start, end],
  );
  const frame = steps[index]!,
    last = index === steps.length - 1;
  function go(i: number) {
    setPlaying(false);
    setIndex(i);
  }
  useEffect(() => {
    if (!playing || last) return;
    const timer = setTimeout(() => setIndex((i) => i + 1), 950 / speed);
    return () => clearTimeout(timer);
  }, [playing, speed, index, last]);
  function cells(items: string[], hot: number[]) {
    return (
      <div className="flex flex-wrap gap-1">
        {items.map((c, i) => (
          <div
            key={i}
            className={
              "grid min-w-8 place-items-center rounded-md border p-1 font-mono " +
              (hot.includes(i) ? "border-cyan bg-cyan/15 text-cyan" : "bg-muted/40")
            }
          >
            <small className="text-[10px] opacity-75">{i}</small>
            <strong>{c === " " ? "␣" : c}</strong>
          </div>
        ))}
      </div>
    );
  }
  const input = "mt-1 block w-full min-w-0 rounded-md border bg-background p-2 font-mono text-sm";
  return (
    <section className="min-w-0 space-y-4 rounded-xl border bg-background/40 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="font-semibold">{title}</h3>
        <span className="text-xs text-muted-foreground">
          Step {index + 1} of {steps.length}
        </span>
      </div>
      <div className="grid gap-3 text-sm sm:grid-cols-2">
        <label>
          {mode === "trie" || mode === "prefix" ? "Words separated by spaces" : mode === "lps" ? "Pattern" : "Text"}
          <input
            className={input}
            maxLength={32}
            value={text}
            onChange={(e) => {
              go(0);
              setText(e.target.value);
            }}
          />
        </label>
        {target !== undefined && (
          <label>
            {mode === "edit"
              ? "Replacement (first character)"
              : mode === "trie"
                ? "Prefix"
                : mode === "concat" || mode === "dp"
                  ? "Second string"
                  : "Pattern"}
            <input
              className={input}
              maxLength={24}
              value={pattern}
              onChange={(e) => {
                go(0);
                setPattern(e.target.value);
              }}
            />
          </label>
        )}
        {mode === "slice" && (
          <div className="flex gap-2">
            <label>
              Start
              <input
                type="number"
                min={0}
                max={32}
                className={input}
                value={start}
                onChange={(e) => {
                  go(0);
                  setStart(Math.max(0, Math.floor(+e.target.value)));
                }}
              />
            </label>
            <label>
              End (excluded)
              <input
                type="number"
                min={0}
                max={32}
                className={input}
                value={end}
                onChange={(e) => {
                  go(0);
                  setEnd(Math.max(0, Math.floor(+e.target.value)));
                }}
              />
            </label>
          </div>
        )}
      </div>
      {cells(frame.cells, frame.hot)}
      {target !== undefined && cells(Array.from(pattern), [frame.patternIndex ?? -1])}
      {frame.table && (
        <div className="overflow-auto">
          <table className="font-mono text-xs">
            <thead>
              <tr>
                <th></th>
                <th>∅</th>
                {Array.from(pattern, (c, i) => (
                  <th key={i}>{c}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {frame.table.map((row, i) => (
                <tr key={i}>
                  <th className="px-2">{i ? Array.from(text)[i - 1] : "∅"}</th>
                  {row.map((v, j) => (
                    <td
                      key={j}
                      className={
                        "border px-2 py-1 " +
                        (frame.hot[0] === i - 1 && frame.patternIndex === j - 1
                          ? "bg-primary text-white"
                          : "")
                      }
                    >
                      {v}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <div aria-live="polite" className="break-words rounded-lg bg-muted/40 p-3 text-sm">
        <p>{frame.operation}</p>
        <p className="mt-1 font-mono text-cyan">{frame.detail}</p>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <Button size="sm" variant="outline" disabled={!index} onClick={() => go(index - 1)}>
          Previous
        </Button>
        <Button
          size="sm"
          disabled={steps.length === 1}
          onClick={() => {
            if (last) setIndex(0);
            setPlaying(last || !playing);
          }}
        >
          {playing && !last ? "Pause" : last ? "Replay" : "Play"}
        </Button>
        <Button size="sm" variant="outline" disabled={last} onClick={() => go(index + 1)}>
          Next
        </Button>
        <Button size="sm" variant="ghost" onClick={() => go(0)}>
          Reset
        </Button>
        <label className="text-xs">
          Speed{" "}
          <select
            className="rounded border bg-background p-1"
            value={speed}
            onChange={(e) => setSpeed(+e.target.value)}
          >
            {[0.5, 1, 2, 4].map((v) => (
              <option key={v} value={v}>
                {v}×
              </option>
            ))}
          </select>
        </label>
      </div>
    </section>
  );
}

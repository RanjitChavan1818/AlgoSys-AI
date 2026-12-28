import { useEffect, useMemo, useState } from "react";
import { Button } from "@/components/ui/button";
import { Play, Pause, RotateCcw, ChevronLeft, ChevronRight } from "lucide-react";
import { arrayFrames, initial, labs, type Mode } from "@/lib/array-lab";

function Cells({
  values,
  active = [],
  cols,
  addresses = false,
}: {
  values: (number | null)[];
  active?: number[];
  cols?: number | undefined;
  addresses?: boolean;
}) {
  return (
    <div className="overflow-auto py-2">
      <div
        className={cols ? "mx-auto grid w-fit gap-1" : "flex flex-wrap gap-1.5"}
        style={
          cols ? { gridTemplateColumns: "repeat(" + cols + ",minmax(2.75rem,1fr))" } : undefined
        }
      >
        {values.map((x, i) => (
          <div key={i} className="space-y-1 text-center font-mono">
            <div className="text-[10px] text-muted-foreground">
              {cols ? Math.floor(i / cols) + "," + (i % cols) : i}
            </div>
            <div
              className={
                "grid h-11 min-w-11 place-items-center rounded-lg border px-1 text-sm font-semibold transition-colors " +
                (active.includes(i)
                  ? "border-cyan bg-cyan/15 text-cyan shadow-[0_0_12px_var(--color-cyan)]/10"
                  : "border-border bg-surface")
              }
            >
              {x ?? "·"}
            </div>
            {addresses && <div className="text-[10px] text-muted-foreground">{1000 + 4 * i}</div>}
          </div>
        ))}
        {!values.length && <p className="text-muted-foreground">Empty array</p>}
      </div>
    </div>
  );
}
const related: Record<string, string[]> = {
  memory: ["update", "traverse"],
  update: ["memory", "insert"],
  insert: ["delete", "update", "traverse"],
  rotate: ["reverse", "zeros"],
  ranges: ["prefix"],
  kadane: ["ranges"],
  prefix: ["suffix"],
  difference: ["prefix", "frequency"],
  pair: ["reverse", "zeros"],
  window: ["variable"],
  variable: ["window", "frequency"],
  frequency: ["prefix"],
  matrix: ["transpose"],
  spiral: ["transpose", "turn", "matrix"],
  flag: ["vote"],
  product: ["kadane"],
};
const field =
  "min-w-0 w-full rounded-lg border bg-surface px-3 py-2 font-mono text-sm text-foreground";
export function ArrayLab({ defaultMode, language }: { defaultMode: string; language?: string }) {
  const [settings, set] = useState(() => initial(defaultMode as Mode));
  const { mode, text, value, index, width } = settings;
  const [position, seek] = useState(0),
    [playing, play] = useState(false),
    [speed, rate] = useState(1);
  const result = useMemo(() => {
    try {
      return { steps: arrayFrames({ ...settings, references: language === "Python" }) };
    } catch (e) {
      return { error: (e as Error).message };
    }
  }, [settings, language]);
  const frames = result.steps ?? [],
    last = frames.length - 1,
    step = frames[position];
  function move(to: number) {
    play(false);
    seek(to);
  }
  function update(patch: Partial<typeof settings>) {
    move(0);
    set({ ...settings, ...patch });
  }
  useEffect(() => {
    if (!playing) return;
    if (position >= last) {
      play(false);
      return;
    }
    const timer = setTimeout(() => seek(position + 1), 1100 / speed);
    return () => clearTimeout(timer);
  }, [position, playing, last, speed]);
  return (
    <section className="space-y-4 rounded-xl border bg-gradient-to-br from-primary/10 via-background to-cyan/5 p-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h3 className="font-semibold">Array lab</h3>
        <select
          className={field + " max-w-60"}
          aria-label="Algorithm"
          value={mode}
          onChange={(e) => update(initial(e.target.value as Mode))}
        >
          {Object.entries(labs)
            .filter(([id]) => !language || id === defaultMode || related[defaultMode]?.includes(id))
            .map(([k, label]) => (
              <option key={k} value={k}>
                {label}
              </option>
            ))}
        </select>
      </div>
      <div className="flex flex-wrap gap-3 text-xs text-muted-foreground">
        <label className="min-w-36 flex-1 space-y-1">
          Values
          <input
            className={field}
            value={text}
            onChange={(e) => update({ text: e.target.value })}
          />
        </label>
        {(["index", "value", "width"] as const).map((key) => {
          const label =
            key === "index"
              ? ["insert", "update", "delete"].includes(mode)
                ? "Index"
                : ""
              : key === "width"
                ? mode === "rotate"
                  ? "Shift"
                  : mode === "window"
                    ? "Width"
                    : ["turn", "matrix", "transpose", "spiral"].includes(mode)
                      ? "Columns"
                      : ""
                : ["variable", "pair", "linear", "binary"].includes(mode)
                  ? "Target"
                  : mode === "insert" || mode === "update"
                    ? "New value"
                    : "";
          return label ? (
            <label key={key} className="w-24 space-y-1">
              {label}
              <input
                className={field}
                type="number"
                value={Number.isNaN(settings[key]) ? "" : settings[key]}
                onChange={(e) => update({ [key]: e.target.valueAsNumber })}
              />
            </label>
          ) : null;
        })}
      </div>
      {result.error && (
        <p className="text-destructive" role="alert">
          {result.error}
        </p>
      )}
      {step && (
        <>
          {mode === "memory" && (
            <p className="text-xs text-muted-foreground">
              {language === "Python"
                ? "CPython list · each indexed slot holds a reference to the displayed object"
                : "Illustrative packed layout · 4-byte integer · example byte address below"}
            </p>
          )}
          <Cells
            values={step.cells}
            active={step.active}
            cols={step.columns}
            addresses={mode === "memory" && language !== "Python"}
          />
          {step.aux && (
            <>
              <p className="text-xs text-muted-foreground">
                {mode === "suffix"
                  ? "Suffix table"
                  : mode === "spiral"
                    ? "Spiral order"
                    : "Prefix table"}
              </p>
              <Cells
                values={step.aux}
                active={mode === "suffix" ? step.active : [step.aux.length - 1]}
              />
            </>
          )}
          {step.rotated && (
            <>
              <p className="text-xs text-muted-foreground">
                {mode === "transpose" ? "Transposed result" : "Clockwise result"}
              </p>
              <Cells
                values={step.rotated}
                active={[Number(step.vars["destination"])]}
                cols={step.cells.length / width}
              />
            </>
          )}
          <div aria-live="polite" className="min-h-20 space-y-2">
            <p>{step.operation}</p>
            <div className="flex flex-wrap gap-2">
              {Object.entries(step.vars).map(([k, v]) => (
                <span key={k} className="rounded-md bg-muted px-2 py-1 font-mono text-xs">
                  {k} <strong className="text-cyan">{v}</strong>
                </span>
              ))}
            </div>
          </div>
          <div className="flex items-center gap-3">
            <input
              className="min-w-0 flex-1 accent-primary"
              aria-label="Simulation step"
              type="range"
              min={0}
              max={last}
              value={position}
              onChange={(e) => move(+e.target.value)}
            />
            <span className="text-xs tabular-nums">
              {position + 1} / {frames.length}
            </span>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button
              size="sm"
              disabled={!last}
              onClick={() => {
                if (position === last) seek(0);
                play(!playing);
              }}
            >
              {playing ? <Pause /> : <Play />}
              {playing ? "Pause" : "Play"}
            </Button>
            <Button
              size="sm"
              variant="outline"
              aria-label="Previous step"
              disabled={!position}
              onClick={() => move(position - 1)}
            >
              <ChevronLeft />
            </Button>
            <Button
              size="sm"
              variant="outline"
              aria-label="Next step"
              disabled={position === last}
              onClick={() => move(position + 1)}
            >
              <ChevronRight />
            </Button>
            <Button size="sm" variant="ghost" onClick={() => move(0)}>
              <RotateCcw />
              Reset
            </Button>
            <select
              aria-label="Simulation speed"
              className="ml-auto rounded border bg-surface px-2 py-1"
              value={speed}
              onChange={(e) => rate(+e.target.value)}
            >
              {[0.5, 1, 2, 4].map((s) => (
                <option key={s} value={s}>
                  {s}×
                </option>
              ))}
            </select>
          </div>
        </>
      )}
    </section>
  );
}

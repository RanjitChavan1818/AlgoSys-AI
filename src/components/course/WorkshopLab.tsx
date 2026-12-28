import { useState } from "react";
import { workshopSteps } from "@/lib/workshop";
import { usePlayback } from "./StudyExplorer";

export default function WorkshopLab({ kind }: { kind: string }) {
  const pair = kind === "pair",
    loop = kind === "loop",
    prefix = kind === "prefix";
  const [input, edit] = useState(pair ? "1, 3, 4, 8" : "4, -2, 5, 3");
  const [value, set] = useState(pair ? 11 : loop ? 4 : prefix ? 1 : 2);
  const [end, right] = useState(3);
  const a = input.split(",").map(Number);
  const valid =
    a.length <= 12 &&
    input.split(",").every((s) => /^-?\d{1,2}$/.test(s.trim())) &&
    (!pair || a.every((x, i) => !i || x >= a[i - 1]!));
  const bound = prefix ? Math.min(end, a.length) : a.length;
  const v = pair || loop ? value : Math.min(value, prefix ? bound - 1 : bound);
  const rows = valid ? workshopSteps(kind, a, v, bound) : [];
  const { step, controls, reset } = usePlayback(rows.length);
  const row = rows[step];
  function slider(label: string, min: number, max: number, n: number, update: (n: number) => void) {
    return (
      <label className="flex items-center gap-3">
        {label} · {n}
        <input
          className="min-w-0 flex-1 accent-primary"
          type="range"
          min={min}
          max={max}
          value={n}
          onChange={(e) => {
            reset();
            update(+e.target.value);
          }}
        />
      </label>
    );
  }
  return (
    <section aria-label="Algorithm simulation" className="space-y-3 rounded-xl border p-4 text-sm">
      <h3 className="font-semibold">Interactive dry run · educational simulation</h3>
      {!loop && (
        <label className="grid gap-1">
          {pair ? "Sorted values" : "Values"}
          <input
            className="w-full rounded border bg-background p-2"
            value={input}
            onChange={(e) => {
              reset();
              edit(e.target.value);
            }}
          />
        </label>
      )}
      {!row ? (
        <p>
          Enter up to 12 comma-separated integers from −99 to 99{pair ? ", in ascending order" : ""}
          .
        </p>
      ) : (
        <>
          {pair ? (
            slider("Target", -198, 198, v, set)
          ) : loop ? (
            slider("Last term", 1, 12, v, set)
          ) : prefix ? (
            <>
              {slider("Start index", 0, bound - 1, v, set)}
              {slider("End (excluded)", 1, a.length, bound, right)}
            </>
          ) : (
            slider("Window size", 1, a.length, v, set)
          )}
          <div className="flex flex-wrap gap-1">
            {row.values.map((x, i) => (
              <div
                key={i}
                className={
                  "grid min-w-10 rounded-md border p-2 text-center font-mono " +
                  (row.active.includes(i) ? "border-primary bg-primary/15 text-cyan" : "")
                }
              >
                <small className="text-muted-foreground">{loop ? "i" : "[" + i + "]"}</small>
                {x}
              </div>
            ))}
          </div>
          <p aria-live="polite">{row.message}</p>
          {controls}
        </>
      )}
    </section>
  );
}

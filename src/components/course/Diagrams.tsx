import { useState } from "react";
import { Button } from "@/components/ui/button";

function Grid({ n, pattern }: { n: number; pattern: boolean }) {
  const [step, set] = useState(0);
  const w = pattern ? 2 * n - 1 : n;
  const row = Math.floor(step / w),
    col = step % w;
  return (
    <div className="space-y-3 rounded-xl border bg-background/50 p-4">
      <div className="flex flex-wrap items-center gap-3">
        <strong>{pattern ? "Building a pyramid" : "Nested loop traversal"}</strong>
        <code className="text-xs text-cyan">
          row = {row} · col = {col}
        </code>
      </div>
      <div className="overflow-x-auto">
        <div
          className="mx-auto grid w-fit gap-1"
          style={{ gridTemplateColumns: "repeat(" + w + ", 1.25rem)" }}
        >
          {Array.from({ length: w * n }, (_, i) => {
            const r = Math.floor(i / w),
              c = i % w;
            const on = !pattern || Math.abs(c - n + 1) <= r;
            return (
              <span
                key={i}
                className={
                  "grid size-5 place-items-center rounded text-[10px] " +
                  (i === step
                    ? "bg-primary text-primary-foreground"
                    : i > step
                      ? "bg-muted/60"
                      : on
                        ? "bg-cyan/20 text-cyan"
                        : "text-muted-foreground")
                }
              >
                {i > step ? "" : pattern ? (on ? "★" : "·") : i + 1}
              </span>
            );
          })}
        </div>
      </div>
      <input
        type="range"
        aria-label="Cell"
        className="w-full accent-primary"
        min={0}
        max={w * n - 1}
        value={step}
        onChange={(e) => set(+e.target.value)}
      />
      <p className="text-xs text-muted-foreground">
        {pattern
          ? "Print a star when |column − center| ≤ row. A dot marks a space."
          : "Each row resets the inner counter. The highlighted cell is visit " +
            (step + 1) +
            " of " +
            w * n +
            "."}
      </p>
    </div>
  );
}
function Growth({ n }: { n: number }) {
  const [include, change] = useState(false);
  const series = [
    { name: "Linear", f: (x: number) => x, color: "var(--cyan)" },
    { name: "Quadratic", f: (x: number) => x * x, color: "var(--primary)" },
    {
      name: "Binary search",
      f: (x: number) => Math.floor(Math.log2(x)) + 1,
      color: "var(--success)",
    },
  ];
  if (include) series.push({ name: "Subsets", f: (x) => 2 ** x, color: "var(--gold)" });
  const cap = include ? 1024 : 100;
  const points = Array.from({ length: 10 }, (_, i) => i + 1);
  const x = (i: number) => 25 + 34 * (i - 1),
    y = (value: number) => 145 - (130 * value) / cap;
  return (
    <div className="space-y-3">
      <label className="flex items-center gap-2 text-xs">
        <input type="checkbox" checked={include} onChange={(e) => change(e.target.checked)} />
        Include exponential growth
      </label>
      <svg
        viewBox="0 0 350 166"
        className="w-full max-w-xl"
        role="img"
        aria-label="Operation counts by input size"
      >
        {[0, cap / 2, cap].map((i) => (
          <g key={i}>
            <path d={"M25 " + y(i) + "H335"} stroke="currentColor" opacity=".18" />
            <text x="0" y={y(i) + 3} fill="currentColor" fontSize="9">
              {i}
            </text>
          </g>
        ))}
        {points.map((i) => (
          <text key={i} fill="currentColor" fontSize="9" textAnchor="middle" x={x(i)} y={160}>
            {i}
          </text>
        ))}
        <path d={"M" + x(n) + " 12V145"} stroke="currentColor" strokeDasharray="3 4" />
        {series.map((s) => (
          <g key={s.name}>
            <polyline
              fill="none"
              stroke={s.color}
              strokeWidth="2.5"
              points={points.map((i) => x(i) + "," + y(s.f(i))).join(" ")}
            />
            <circle r="4" fill={s.color} cx={x(n)} cy={y(s.f(n))} />
          </g>
        ))}
      </svg>
      <div className="flex flex-wrap gap-4 font-mono text-xs">
        {series.map((s) => (
          <span key={s.name} style={{ color: s.color }}>
            {s.name} {s.f(n)}
          </span>
        ))}
      </div>
    </div>
  );
}
function Sieve({ n }: { n: number }) {
  const [p, mark] = useState(0);
  const max = 5 * n;
  const primes = [2, 3, 5, 7].filter((x) => x * x <= max);
  return (
    <div className="space-y-3">
      <p>
        Sieve up to {max} ·{" "}
        {p === primes.length
          ? "Surviving values are prime"
          : "Next, cross out multiples of " + primes[p] + " from " + primes[p]! ** 2}
      </p>
      <div className="grid grid-cols-7 gap-1 sm:grid-cols-10">
        {Array.from({ length: max - 1 }, (_, i) => i + 2).map((v) => (
          <span
            key={v}
            className={
              "rounded p-1 text-center font-mono " +
              (primes.slice(0, p).some((q) => v >= q * q && v % q === 0)
                ? "bg-muted text-muted-foreground line-through"
                : "bg-cyan/10 text-cyan")
            }
          >
            {v}
          </span>
        ))}
      </div>
      <Button variant="outline" onClick={() => mark(p === primes.length ? 0 : p + 1)}>
        {p === primes.length ? "Reset sieve" : "Mark multiples"}
      </Button>
    </div>
  );
}
function Window({ n }: { n: number }) {
  const [index, move] = useState(0);
  const values = [3, -1, 6, 2, -7, 5, 8, -4, 2, 3];
  const sum = values.slice(index, index + n).reduce((a, b) => a + b, 0);
  return (
    <div className="space-y-3">
      <p>
        Sliding window · width {n} · sum {sum}
      </p>
      <div className="grid grid-cols-10 gap-1">
        {values.map((v, i) => (
          <span
            key={i}
            className={
              "rounded py-2 text-center font-mono " +
              (i >= index && i < index + n ? "bg-cyan/20 text-cyan" : "bg-muted")
            }
          >
            {v}
          </span>
        ))}
      </div>
      <Button variant="outline" onClick={() => move(index + n === values.length ? 0 : index + 1)}>
        {index + n === values.length
          ? "Reset window"
          : "Remove " + values[index] + " and add " + values[index + n]}
      </Button>
    </div>
  );
}
export function Diagram({ id, n }: { id: number; n: number }) {
  if (id === 6 || id === 9) return <Grid n={n} pattern={id === 9} />;
  if (id === 8) return <Sieve n={n} />;
  if (id === 11) return <Growth n={n} />;
  if (id === 13) return <Window n={n} />;
  return null;
}

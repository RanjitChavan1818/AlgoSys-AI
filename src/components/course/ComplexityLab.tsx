import { useState } from "react";
import { Button } from "@/components/ui/button";
import { usePlayback } from "./StudyExplorer";
import {
  models,
  loopLabels,
  operations,
  memory,
  memoryLabels,
  type Model,
  type Loop,
  type Memory,
} from "@/lib/complexity";

const colors = [
  "#c084fc",
  "#22d3ee",
  "#fb923c",
  "#34d399",
  "#60a5fa",
  "#e879f9",
  "#facc15",
  "#fb7185",
  "#94a3b8",
];
const keys = Object.keys(models) as Model[];
const fmt = (v: number) =>
  v >= 100000 ? v.toExponential(2) : v.toLocaleString("en-US", { maximumFractionDigits: 2 });
const panel = "space-y-4 rounded-xl border bg-surface/50 p-3 text-sm sm:p-5";
function Growth() {
  const [n, set] = useState(12);
  const [log, scale] = useState(false);
  const [selected, select] = useState<Model[]>(["n", "n log₂ n", "n²"]);
  const samples = Array.from({ length: n - 1 }, (_, i) => i + 2);
  const max = Math.max(2, ...selected.map((k) => models[k](n)));
  const x = (i: number) => 64 + ((i - 2) * 412) / (n - 2);
  const y = (v: number) => 202 - 178 * (log ? Math.log10(v) / Math.log10(max) : v / max);
  return (
    <section className={panel} aria-label="Complexity growth">
      <h3 className="font-semibold">Compare growth at n = {n}</h3>
      <p>
        Mathematical models with unit coefficients. Values are estimates of relative work, not
        measured times.
      </p>
      <div className="flex flex-wrap items-center gap-3">
        <input
          className="min-w-0 flex-1 accent-primary"
          aria-label="Growth input size"
          type="range"
          min={4}
          max={40}
          value={n}
          onChange={(e) => set(+e.target.value)}
        />
        <select
          aria-label="Vertical scale"
          className="rounded border bg-background p-1.5"
          value={log ? "log" : "linear"}
          onChange={(e) => scale(e.target.value === "log")}
        >
          <option value="linear">Linear scale</option>
          <option value="log">Log scale</option>
        </select>
      </div>
      <svg
        viewBox="0 0 500 237"
        role="img"
        aria-label={
          "Growth values versus input size on a " +
          (log ? "logarithmic" : "linear") +
          " vertical scale"
        }
        className="w-full"
      >
        <text x="64" y="13" fill="currentColor" fontSize="12">
          Relative work
        </text>
        {[0, 0.25, 0.5, 0.75, 1].map((f) => {
          const v = log ? Math.pow(max, f) : max * f;
          return (
            <g key={f}>
              <path d={"M64 " + y(v) + "H476"} stroke="currentColor" opacity=".18" />
              <text x={57} y={y(v) + 4} textAnchor="end" fill="currentColor" fontSize={11}>
                {fmt(v)}
              </text>
            </g>
          );
        })}
        {[2, ...samples.filter((i) => i > 2 && i < n - 1 && i % Math.ceil(n / 6) === 0), n].map(
          (i) => (
            <text key={i} x={x(i)} y={217} textAnchor="middle" fontSize="11" fill="currentColor">
              {i}
            </text>
          ),
        )}
        <text x="270" y="234" textAnchor="middle" fill="currentColor" fontSize="12">
          Input size n
        </text>
        {selected.map((k) => (
          <polyline
            key={k}
            stroke={colors[keys.indexOf(k)]}
            strokeWidth={2.5}
            fill="none"
            points={samples.map((i) => x(i) + "," + y(models[k](i))).join(" ")}
          />
        ))}
      </svg>
      <div className="grid gap-1 sm:grid-cols-2 lg:grid-cols-3">
        {keys.map((k, i) => {
          const on = selected.includes(k);
          return (
            <label key={k} className="flex items-center gap-2 rounded px-1 py-1 hover:bg-muted">
              <input
                type="checkbox"
                checked={on}
                disabled={on && selected.length === 1}
                onChange={() => select(on ? selected.filter((a) => a !== k) : [...selected, k])}
              />
              <span className="h-1 w-3" style={{ backgroundColor: colors[i] }} />
              {k}
              <span className="ml-auto font-mono text-xs">{on ? fmt(models[k](n)) : ""}</span>
            </label>
          );
        })}
      </div>
      <p className="text-xs text-muted-foreground">
        The chart starts at 2 so every logarithmic value is positive. Switch to log scale when a
        fast-growing curve hides the others.
      </p>
    </section>
  );
}

function Timeline({ storage, example }: { storage: boolean; example: string }) {
  const [n, resize] = useState(example === "stack" || example === "fixed" ? 8 : 4);
  const [m, right] = useState(3);
  const steps = storage ? memory(example as Memory, n, m) : operations(example as Loop, n, m);
  const { step, controls, reset, jump } = usePlayback(steps.length);
  const frame = steps[step]!;
  const second = ["product", "separate", "both"].includes(example);
  return (
    <section className={panel} aria-label={storage ? "Memory usage" : "Operation count"}>
      <h3 className="font-semibold">
        {storage ? memoryLabels[example as Memory] : loopLabels[example as Loop]}
      </h3>
      <div className="grid gap-3 sm:grid-cols-2">
        <label className="flex items-center gap-3">
          n = {n}
          <input
            className="min-w-0 flex-1 accent-primary"
            aria-label="Size n"
            type="range"
            min={1}
            max={8}
            value={n}
            onChange={(e) => {
              reset();
              resize(+e.target.value);
            }}
          />
        </label>
        {second && (
          <label className="flex items-center gap-3">
            m = {m}
            <input
              className="min-w-0 flex-1 accent-primary"
              aria-label="Size m"
              type="range"
              min={1}
              max={8}
              value={m}
              onChange={(e) => {
                reset();
                right(+e.target.value);
              }}
            />
          </label>
        )}
      </div>
      {"operations" in frame ? (
        <>
          <div className="grid grid-cols-3 gap-2 text-xs">
            {[
              ["Outer passes", frame.outer],
              ["Inner passes", frame.inner],
              ["Visits", frame.operations],
            ].map(([k, v]) => (
              <div key={k}>
                {k}
                <strong className="block text-lg text-cyan">{v}</strong>
              </div>
            ))}
          </div>
          <code className="block rounded bg-primary/10 p-2 text-cyan">{frame.indices}</code>
          <p className="text-xs text-muted-foreground">
            One visit counts one execution of visits += 1. Inner passes include all nested levels.
            Loop tests and updates are separate from visits.
          </p>
        </>
      ) : (
        <>
          <div className="flex flex-wrap gap-4 text-sm">
            <strong className="text-cyan">Current · {frame.current}</strong>
            <strong>Peak so far · {frame.peak}</strong>
          </div>
          <div className="min-h-14 space-y-2">
            {[...frame.live].reverse().map((block) => (
              <div key={block.name} className="flex flex-wrap items-center gap-3 font-mono text-xs">
                <span>{block.name}</span>
                <div
                  className="grid gap-1"
                  style={{
                    gridTemplateColumns:
                      "repeat(" + (example === "matrix" ? n : block.units) + ", 1fr)",
                  }}
                >
                  {Array.from({ length: block.units }, (_, i) => (
                    <span key={i} className="size-3 rounded-sm bg-cyan/70" />
                  ))}
                </div>
              </div>
            ))}
            {!frame.live.length && (
              <span className="text-muted-foreground">No active allocations</span>
            )}
          </div>
          <p className="text-xs text-muted-foreground">
            {example === "stack"
              ? "One unit per active frame. The newest call is on top."
              : example === "fixed"
                ? "One unit per working variable."
                : "One unit per live buffer element. Fixed bookkeeping is omitted."}{" "}
            Input and output excluded. These are logical units, not bytes.
          </p>
          {["fixed", "stack"].includes(example) && (
            <p>
              For n = {n}, iteration reuses two variables. Recursion reaches{" "}
              {memory("stack", n, m).at(-1)?.peak} active frames. A frame can hold several words.
            </p>
          )}
        </>
      )}
      <p aria-live="polite">{frame.note}</p>
      <div className="flex items-center gap-3">
        <input
          className="min-w-0 flex-1 accent-primary"
          type="range"
          aria-label="Execution step"
          min={0}
          max={steps.length - 1}
          value={step}
          onChange={(e) => jump(+e.target.value)}
        />
        <Button size="sm" variant="ghost" onClick={() => jump(steps.length - 1)}>
          Finish
        </Button>
      </div>
      {controls}
      <p className="text-xs text-muted-foreground">
        The controls change this simulation. The program below uses its own sample values.
      </p>
    </section>
  );
}

const reference = [
  ["Linear search", "1", "n", "n", "1", "Uniform successful positions"],
  [
    "Binary search",
    "1",
    "log n",
    "log n",
    "1",
    "Sorted array, iterative, uniform successful positions",
  ],
  ["Bubble sort", "n", "n²", "n²", "1", "Early stop on a swap-free pass"],
  ["Selection sort", "n²", "n²", "n²", "1", "Scan the remaining range each pass"],
  ["Insertion sort", "n", "n²", "n²", "1", "Shift elements in the original array"],
  [
    "Merge sort",
    "n log n",
    "n log n",
    "n log n",
    "n",
    "Standard array merge with a reusable buffer, no early exit",
  ],
  [
    "Quick sort",
    "n log n",
    "n log n",
    "n²",
    "log n expected, n worst",
    "Two-way partition, uniform random pivot, ordinary recursion",
  ],
  [
    "Heap sort",
    "n log n",
    "n log n",
    "n log n",
    "1",
    "Distinct keys, in-place binary heap, iterative sift-down",
  ],
  ["BFS", "V + E", "V + E", "V + E", "V", "All components, visited flags and queue"],
  ["DFS", "V + E", "V + E", "V + E", "V", "All components, visited flags and recursion"],
];
function Reference() {
  return (
    <details className="space-y-3 border-y py-4 text-sm">
      <summary className="cursor-pointer font-semibold">
        Algorithm reference · time and auxiliary space
      </summary>
      <p>
        Entries give tight Θ growth for the listed implementations. Auxiliary space excludes input
        and required output. Sorts use distinct keys and averages assume random permutations. Quick
        sort averages over random pivots.
      </p>
      <div className="overflow-x-auto" tabIndex={0} role="region" aria-label="Algorithm reference">
        <table className="w-full min-w-[630px] text-left text-xs leading-5">
          <thead>
            <tr>
              {["Algorithm", "Best", "Average", "Worst", "Auxiliary", "Assumptions"].map((h) => (
                <th key={h} className="p-2">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {reference.map(([name, ...values]) => (
              <tr key={name} className="border-t align-top">
                <th scope="row" className="p-2">
                  {name}
                </th>
                {values.map((v, i) => (
                  <td key={i} className="p-2">
                    {v}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p>
        BFS and DFS visit all V vertices and inspect E edges using adjacency lists, with no early
        exit. Their time bound holds for every ordering. A full adjacency matrix scan takes Θ(V²).
      </p>
    </details>
  );
}
export default function ComplexityLab({ kind, example }: { kind: string; example: string }) {
  return (
    <>
      {kind === "growth" && <Growth />}
      {(kind === "operations" || kind === "memory") && (
        <Timeline key={example} storage={kind === "memory"} example={example} />
      )}
      {(kind === "growth" || kind === "tradeoff") && <Reference />}
    </>
  );
}

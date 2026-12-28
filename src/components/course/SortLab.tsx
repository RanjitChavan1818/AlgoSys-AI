import { useEffect, useMemo, useState } from "react";
import { Button } from "@/components/ui/button";
import {
  ids,
  lines,
  profiles,
  parseSort,
  sample,
  sortTrace,
  type SortFrame,
  type SortId,
  type Pivot,
} from "@/lib/sort-lab";

const field = "rounded-md border bg-background px-2 py-2 text-sm";
function Inputs({ text, change }: { text: string; change: (s: string) => void }) {
  const [kind, setKind] = useState("Random");
  const count = text.trim() ? text.trim().split(/[\s,]+/).length : 0;
  const generate = (n: number, k = kind) => change(sample(n, k).join(" "));
  return (
    <div className="space-y-3">
      <label className="block text-xs text-muted-foreground">
        Array · up to 20 integers, clear for empty input
        <input
          className={field + " mt-1 block w-full font-mono text-foreground"}
          value={text}
          onChange={(e) => change(e.target.value)}
        />
      </label>
      <div className="flex flex-wrap items-center gap-3">
        <label className="flex items-center gap-2 text-xs">
          Size {count}
          <input
            type="range"
            min="0"
            max="20"
            value={Math.min(count, 20)}
            onChange={(e) => generate(+e.target.value)}
            className="w-24 accent-primary"
          />
        </label>
        <select
          className={field}
          aria-label="Input pattern"
          value={kind}
          onChange={(e) => {
            setKind(e.target.value);
            generate(Math.min(count || 8, 20), e.target.value);
          }}
        >
          {["Random", "Sorted", "Reverse", "Nearly sorted", "Duplicates"].map((k) => (
            <option key={k}>{k}</option>
          ))}
        </select>
        <Button size="sm" variant="outline" onClick={() => generate(Math.min(count || 8, 20))}>
          Generate array
        </Button>
      </div>
    </div>
  );
}
function parse(text: string) {
  try {
    return { values: parseSort(text) };
  } catch (e) {
    return { error: (e as Error).message };
  }
}
const metrics = (f: SortFrame) => [f.comparisons, f.swaps, f.writes];
export function SortComparison() {
  const [text, change] = useState("6 3 8 1 3 9 2 5");
  const [selected, set] = useState<SortId[]>(ids);
  const data = useMemo(() => parse(text), [text]);
  const rows = useMemo(
    () => selected.map((id) => ({ id, frame: sortTrace(id, data.values ?? []).at(-1)! })),
    [selected, data],
  );
  return (
    <section className="panel mt-6 min-w-0 space-y-4 p-4 md:p-6">
      <h2 className="text-xl font-semibold">Sorting comparison lab</h2>
      <p className="text-sm text-muted-foreground">
        Each selected algorithm runs on a fresh copy whenever you edit the input. Quick Sort uses
        the last pivot.
      </p>
      <Inputs text={text} change={change} />
      <div className="flex flex-wrap gap-3">
        {ids.map((id) => (
          <label key={id} className="flex items-center gap-1 text-sm">
            <input
              type="checkbox"
              className="accent-primary"
              checked={selected.includes(id)}
              onChange={() =>
                set(selected.includes(id) ? selected.filter((k) => k !== id) : [...selected, id])
              }
            />
            {profiles[id][0]}
          </label>
        ))}
      </div>
      {data.error ? (
        <p role="alert">{data.error}</p>
      ) : !rows.length ? (
        <p>Select an algorithm to run.</p>
      ) : (
        <>
          <div className="overflow-x-auto">
            <table className="w-full whitespace-nowrap text-left text-sm">
              <thead>
                <tr>
                  {[
                    "Algorithm",
                    "Comparisons",
                    "Swaps",
                    "Writes",
                    "Best / average / worst · O( )",
                    "Space · O( )",
                    "Stable",
                    "In place",
                  ].map((s) => (
                    <th key={s} className="p-2 text-xs text-muted-foreground">
                      {s}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {rows.map(({ id, frame }) => {
                  const [name, b, a, w, space, stable, place] = profiles[id];
                  return (
                    <tr key={id} className="border-t">
                      <th className="p-2">{name}</th>
                      {metrics(frame).map((v, i) => (
                        <td key={i} className="p-2 font-mono text-cyan">
                          {v}
                        </td>
                      ))}
                      <td className="p-2">{[b, a, w].join(" / ")}</td>
                      <td className="p-2">{space}</td>
                      <td className="p-2">{stable ? "Yes" : "No"}</td>
                      <td className="p-2">{place ? "Yes" : "No"}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          <p className="break-words font-mono text-sm">Output · [{rows[0]!.frame.a.join(", ")}]</p>
        </>
      )}
      <p className="text-xs leading-5 text-muted-foreground">
        Counts include key comparisons and writes to working arrays, including merge buffers. An
        exchange of distinct positions costs two writes. In-place describes array storage, with
        stack costs shown separately. *Equal keys allow linear heap work with early stopping. For
        distinct keys the best case is O(n log n). Playback speed has no effect on the counts.
      </p>
    </section>
  );
}
function Heap({ frame: f }: { frame: SortFrame }) {
  function point(i: number) {
    const d = Math.floor(Math.log2(i + 1));
    return { x: (640 * (i + 1.5 - 2 ** d)) / 2 ** d, y: 22 + d * 52 };
  }
  return (
    <div className="overflow-x-auto">
      <p>Live heap · {f.heap} nodes</p>
      {f.heap > 0 && (
        <svg
          viewBox={"0 0 640 " + (48 + Math.floor(Math.log2(f.heap)) * 52)}
          className="mx-auto w-full max-w-2xl"
          style={{ minWidth: f.heap > 15 ? 610 : 320 }}
          aria-label="Binary heap"
        >
          {f.a.slice(0, f.heap).map((v, i) => {
            const p = point(i),
              parent = point(Math.floor((i - 1) / 2));
            return (
              <g key={i}>
                {i > 0 && (
                  <line
                    x1={parent.x}
                    y1={parent.y + 16}
                    x2={p.x}
                    y2={p.y - 16}
                    stroke="currentColor"
                    opacity=".45"
                  />
                )}
                <circle
                  cx={p.x}
                  cy={p.y}
                  r="17"
                  className={f.active.includes(i) ? "fill-primary" : "fill-muted stroke-primary"}
                />
                <text x={p.x} y={p.y + 4} textAnchor="middle" fill="currentColor" fontSize="12">
                  {v}
                </text>
              </g>
            );
          })}
        </svg>
      )}
    </div>
  );
}
function Chart({ f }: { f: SortFrame }) {
  const max = Math.max(1, ...f.a.map(Math.abs));
  return (
    <div className="overflow-x-auto">
      <div className="flex gap-1" style={{ minWidth: f.a.length * 44 }}>
        {f.a.map((v, i) => {
          const active = f.active.includes(i),
            done = f.sorted.includes(i);
          return (
            <div
              key={i}
              className={
                "flex min-w-10 flex-1 flex-col items-center font-mono text-xs " +
                (!done && (i < f.range[0] || i >= f.range[1]) ? "opacity-40" : "")
              }
            >
              <span className="h-5 text-cyan">{f.labels[i]}</span>
              <b>{v}</b>
              <div className="relative my-1 h-36 w-full max-w-14">
                <div className="absolute top-1/2 w-full border-t" />
                <div
                  className={
                    "absolute inset-x-0 rounded-sm transition-all duration-200 motion-reduce:transition-none " +
                    (active ? "bg-cyan" : done ? "bg-success" : "bg-primary/75")
                  }
                  style={{
                    height: Math.max(2, (70 * Math.abs(v)) / max),
                    ...(v < 0 ? { top: "50%" } : { bottom: "50%" }),
                  }}
                />
              </div>
              <span className="text-muted-foreground">{i}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
export function SortLab({ algorithm: id }: { algorithm: SortId }) {
  const [text, setText] = useState("5 2 8 -1 3 2"),
    [pivot, setPivot] = useState<Pivot>("last"),
    [speed, setSpeed] = useState(1),
    [index, setIndex] = useState(0),
    [playing, play] = useState(false);
  const data = useMemo(() => parse(text), [text]);
  const frames = useMemo(() => sortTrace(id, data.values ?? [], pivot), [id, data, pivot]);
  const f = frames[index]!,
    last = index === frames.length - 1;
  function go(i: number) {
    play(false);
    setIndex(i);
  }
  useEffect(() => {
    if (!playing || last) return;
    const t = setTimeout(() => setIndex((i) => i + 1), 850 / speed);
    return () => clearTimeout(t);
  }, [index, playing, last, speed]);
  return (
    <section className="min-w-0 space-y-4">
      <h3 className="text-lg font-semibold">{profiles[id][0]} Sort lab</h3>
      <Inputs
        text={text}
        change={(v) => {
          go(0);
          setText(v);
        }}
      />
      {id === "quick" && (
        <label>
          Pivot{" "}
          <select
            className={field}
            value={pivot}
            onChange={(e) => {
              go(0);
              setPivot(e.target.value as Pivot);
            }}
          >
            <option value="first">First</option>
            <option value="last">Last</option>
            <option value="random">Random</option>
            <option value="median">Median of three</option>
          </select>
        </label>
      )}
      {data.error ? (
        <p role="alert">{data.error}</p>
      ) : (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <Button size="sm" variant="outline" disabled={!index} onClick={() => go(index - 1)}>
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
            <Button size="sm" variant="outline" disabled={last} onClick={() => go(index + 1)}>
              Next
            </Button>
            <Button size="sm" variant="ghost" onClick={() => go(0)}>
              Reset
            </Button>
            <label>
              Speed{" "}
              <select className={field} value={speed} onChange={(e) => setSpeed(+e.target.value)}>
                {[0.5, 1, 2, 4].map((v) => (
                  <option key={v} value={v}>
                    {v}×
                  </option>
                ))}
              </select>
            </label>
            <small>
              Step {index + 1} / {frames.length}
            </small>
          </div>
          <input
            aria-label="Sort step"
            type="range"
            className="w-full accent-primary"
            value={index}
            min={0}
            max={frames.length - 1}
            onChange={(e) => go(+e.target.value)}
          />
          <div className="flex flex-wrap gap-3 rounded-lg bg-muted/40 p-3 font-mono text-xs">
            {["Comparisons", "Swaps", "Writes"].map((label, i) => (
              <span key={label}>
                {label} <b className="text-cyan">{metrics(f)[i]}</b>
              </span>
            ))}
            {f.pass > 0 && <span>Pass {f.pass}</span>}
            {id === "insertion" && <span>Shifts {f.shifts}</span>}
          </div>
          <Chart f={f} />
          <p className="text-xs text-muted-foreground">
            Indices below bars · <span className="text-cyan">active</span> ·{" "}
            <span className="text-success">ordered portion</span>
          </p>
          <p className="rounded-lg border-l-2 border-primary bg-primary/10 p-3" aria-live="polite">
            {f.message}
          </p>
          {id === "heap" && <Heap frame={f} />}
          {(id === "merge" || id === "quick") && (
            <div className="space-y-2 break-words font-mono text-xs">
              {id === "merge" && <p>Temporary run · [{f.temp.join(", ")}]</p>}
              <p>Call stack · {f.stack.join(" → ") || "empty"}</p>
              <div className="max-h-44 overflow-auto rounded-md border p-2">
                <strong>Recursion tree</strong>
                {f.tree.map((node, i) => (
                  <div
                    key={i}
                    style={{ paddingLeft: node.depth * 16 }}
                    className={f.stack.includes(node.name) ? "text-cyan" : "text-muted-foreground"}
                  >
                    └ {node.name}
                  </div>
                ))}
              </div>
            </div>
          )}
          <pre className="overflow-x-auto rounded-lg bg-muted/40 py-2 text-xs">
            {lines[id].map((line, i) => (
              <span
                key={i}
                className={
                  "block min-w-max px-2 py-1 " + (i === f.line ? "bg-primary/25 text-cyan" : "")
                }
              >
                {i + 1} {line}
              </span>
            ))}
          </pre>
        </>
      )}
    </section>
  );
}

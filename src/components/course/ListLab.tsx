import { useEffect, useMemo, useState, useId } from "react";
import { Button } from "@/components/ui/button";
import {
  defaults,
  operations,
  layouts,
  instructions,
  listTrace,
  type Op,
  type Layout,
  type ListFrame,
  type Settings,
} from "@/lib/list-lab";

export function ListComparison() {
  return (
    <section className="panel mt-6 space-y-4 p-5">
      <h2 className="text-xl font-semibold">Choose a representation</h2>
      <p className="text-sm">
        Once the required neighbors are known, splicing or unlinking a node costs O(1). Locating an
        index or the predecessor of a singly linked node can take O(n). A tail pointer makes append
        constant time.
      </p>
      <div className="overflow-x-auto">
        <table className="w-full whitespace-nowrap text-left text-sm">
          <thead>
            <tr>
              {[
                "Structure",
                "Storage per item",
                "Traversal",
                "Index",
                "Unsorted search",
                "Insert / delete",
                "Best fit",
              ].map((x) => (
                <th className="p-2 text-muted-foreground" key={x}>
                  {x}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {[
              [
                "Array",
                "Contiguous slot",
                "Both directions",
                "O(1)",
                "O(n)",
                "O(n) middle shifts",
                "Locality, frequent indexing",
              ],
              [
                "Singly linked",
                "Data + next",
                "Forward to null",
                "O(n)",
                "O(n)",
                "O(1) with predecessor",
                "Low link cost, stacks",
              ],
              [
                "Doubly linked",
                "Data + two links",
                "Both to null",
                "O(n)",
                "O(n)",
                "O(1) at known node",
                "Undo, deque, LRU",
              ],
              [
                "Circular singly",
                "Data + next",
                "Forward until start",
                "O(n)",
                "O(n)",
                "O(1) with predecessor",
                "Round robin",
              ],
              [
                "Circular doubly",
                "Data + two links",
                "Both until start",
                "O(n)",
                "O(n)",
                "O(1) at known node",
                "Looping playlists",
              ],
            ].map((row) => (
              <tr className="border-t" key={row[0]}>
                {row.map((v) => (
                  <td key={v} className="p-2">
                    {v}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-muted-foreground">
        Lists avoid shifting a block, but each node adds link and allocation overhead. Circular
        structures also need an explicit stopping rule.
      </p>
    </section>
  );
}

const address = (id: number) => "@" + (100 + ((id * 13) % 31) * 16);
function Diagram({ frame: f }: { frame: ListFrame }) {
  const token = useId().replace(/:/g, "");
  const x = (id: number) => 80 + id * 146;
  const paths = f.nodes.flatMap((n) =>
    n.live
      ? (["next", "prev"] as const).flatMap((key) => {
          const to = n[key];
          if (to === null) return [];
          const forward = key === "next",
            y = forward ? 106 : 184,
            sign = forward ? -1 : 1;
          const a = x(n.id),
            b = x(to),
            h = sign * (32 + Math.min(84, Math.abs(to - n.id) * 12));
          const d =
            a === b
              ? "M " + (a - 25) + " " + y + " c -36 " + sign * 65 + " 86 " + sign * 65 + " 50 0"
              : "M " +
                (a + 12) +
                " " +
                y +
                " C " +
                (a + 12) +
                " " +
                (y + h) +
                " " +
                (b - 12) +
                " " +
                (y + h) +
                " " +
                (b - 12) +
                " " +
                y;
          return [
            <path
              key={n.id + key + to}
              d={d}
              pathLength="1"
              fill="none"
              strokeWidth="2"
              stroke={forward ? "#22d3ee" : "#a78bfa"}
              markerEnd={"url(#" + token + key + ")"}
            >
              <animate attributeName="stroke-dasharray" from="0 1" to="1 0" dur="0.3s" />
            </path>,
          ];
        })
      : [],
  );
  return (
    <div className="overflow-x-auto rounded-lg border bg-background/70">
      {f.nodes.length ? (
        <svg
          width={Math.max(160, 146 * f.nodes.length + 18)}
          height="290"
          role="img"
          aria-label="Linked nodes with next and previous connections"
        >
          <defs>
            {["next", "prev"].map((key, i) => (
              <marker
                key={key}
                id={token + key}
                markerWidth="6"
                markerHeight="6"
                refX="5"
                refY="3"
                orient="auto"
              >
                <path d="M0 0 L6 3 L0 6 Z" fill={i ? "#a78bfa" : "#22d3ee"} />
              </marker>
            ))}
          </defs>
          {paths}
          {f.nodes.map((n) => {
            const labels = Object.entries(f.pointers)
              .filter(([, v]) => v === n.id)
              .map(([k]) => k);
            const ref = (id: number | null) => (id === null ? "∅" : "N" + id);
            return (
              <g
                key={n.id}
                transform={"translate(" + x(n.id) + " 145)"}
                opacity={n.live ? 1 : 0.35}
              >
                <rect
                  x="-65"
                  y="-39"
                  width="130"
                  height="78"
                  rx="9"
                  className={
                    labels.length ? "fill-primary/20 stroke-cyan" : "fill-muted stroke-primary"
                  }
                />
                <g textAnchor="middle" fill="currentColor" fontSize="11" fontFamily="monospace">
                  <text y="-21">
                    N{n.id} · {address(n.id)}
                  </text>
                  <text y="6" fontSize="21" fontWeight="bold">
                    {n.live ? n.value : "removed"}
                  </text>
                  <text y="27">
                    {f.double ? "←" + ref(n.prev) + "   " : ""}next→{ref(n.next)}
                  </text>
                  <text y="56" className="fill-cyan">
                    {labels.filter((l) => l === "head" || l === "tail").join(" · ")}
                  </text>
                  <text y="75" className="fill-cyan">
                    {labels.filter((l) => l !== "head" && l !== "tail").join(" ")}
                  </text>
                </g>
              </g>
            );
          })}
        </svg>
      ) : (
        <p className="p-6 text-sm">Empty · head = tail = null</p>
      )}
    </div>
  );
}
const field = "mt-1 w-full min-w-0 rounded-md border bg-background p-2 text-sm text-foreground";
export function ListLab({ initial }: { initial: string }) {
  const [op, layout] = initial.split(":");
  const [s, set] = useState<Settings>(() => defaults(op as Op, layout as Layout));
  const [index, seek] = useState(0),
    [playing, play] = useState(false),
    [speed, setSpeed] = useState(1);
  const result = useMemo(() => {
    try {
      return { frames: listTrace(s) };
    } catch (e) {
      return { error: (e as Error).message };
    }
  }, [s]);
  const frames = result.frames ?? [],
    last = index >= frames.length - 1,
    f = frames[index];
  function go(i: number) {
    seek(i);
    play(false);
  }
  function change(p: Partial<Settings>) {
    go(0);
    set({ ...s, ...p });
  }
  useEffect(() => {
    if (last || !playing) return;
    const t = setTimeout(() => seek((i) => i + 1), 1000 / speed);
    return () => clearTimeout(t);
  }, [index, last, playing, speed]);
  const optional = ["cycle", "intersect"].includes(s.op);
  return (
    <section className="min-w-0 space-y-4">
      <h3 className="text-lg font-semibold">Pointer lab</h3>
      <div className="grid gap-3 text-xs text-muted-foreground sm:grid-cols-2">
        <label>
          Operation
          <select
            className={field}
            value={s.op}
            onChange={(e) => change(defaults(e.target.value as Op, s.layout))}
          >
            {Object.entries(operations).map(([id, title]) => (
              <option key={id} value={id}>
                {title}
              </option>
            ))}
          </select>
        </label>
        <label>
          Structure
          <select
            className={field}
            value={s.layout}
            disabled={[
              "cycle",
              "middle",
              "nth",
              "groups",
              "merge",
              "sort",
              "josephus",
              "round",
              "intersect",
              "palindrome",
            ].includes(s.op)}
            onChange={(e) => change({ layout: e.target.value as Layout })}
          >
            {Object.entries(layouts)
              .filter(([id]) => s.op !== "back" || id === "double" || id === "both")
              .map(([id, title]) => (
                <option key={id} value={id}>
                  {title}
                </option>
              ))}
          </select>
        </label>
        <label>
          Node values · clear for empty
          <input
            className={field}
            value={s.text}
            onChange={(e) => change({ text: e.target.value })}
          />
        </label>
        {["merge", "intersect"].includes(s.op) && (
          <label>
            {s.op === "merge" ? "Second sorted chain" : "Private prefix of B"}
            <input
              className={field}
              value={s.other}
              onChange={(e) => change({ other: e.target.value })}
            />
          </label>
        )}
        {(optional || ["update", "insert", "remove"].includes(s.op)) && (
          <label>
            {optional ? "Link to index in A · −1 for none" : "Position · zero based"}
            <input
              type="number"
              className={field}
              value={Number.isNaN(s.pos) ? "" : s.pos}
              onChange={(e) => change({ pos: e.target.valueAsNumber })}
            />
          </label>
        )}
        {["search", "update", "insert"].includes(s.op) && (
          <label>
            Value
            <input
              type="number"
              className={field}
              value={Number.isNaN(s.value) ? "" : s.value}
              onChange={(e) => change({ value: e.target.valueAsNumber })}
            />
          </label>
        )}
        {["groups", "round", "josephus", "nth"].includes(s.op) && (
          <label>
            {s.op === "nth" ? "N from end" : s.op === "round" ? "Turns" : "K"}
            <input
              className={field}
              type="number"
              value={Number.isNaN(s.k) ? "" : s.k}
              onChange={(e) => change({ k: e.target.valueAsNumber })}
            />
          </label>
        )}
      </div>
      {f ? (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <Button size="sm" variant="outline" disabled={!index} onClick={() => go(index - 1)}>
              Previous
            </Button>
            <Button
              size="sm"
              disabled={frames.length < 2}
              onClick={() => {
                if (last) seek(0);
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
            <small>
              Step {index + 1} / {frames.length}
            </small>
          </div>
          <input
            aria-label="Pointer step"
            className="w-full accent-primary"
            type="range"
            min={0}
            max={frames.length - 1}
            value={index}
            onChange={(e) => go(+e.target.value)}
          />
          {s.op === "memory" && (
            <div className="flex overflow-x-auto">
              {f.nodes.map((n) => (
                <div key={n.id} className="border bg-muted p-3 text-center font-mono">
                  {n.value}
                  <small className="block">@{100 + 4 * n.id}</small>
                </div>
              ))}
            </div>
          )}
          <p className="text-xs text-muted-foreground">
            Conceptual addresses · fixed node identities · <span className="text-cyan">next</span>
            {f.double && <span className="text-violet-400"> · previous</span>}
          </p>
          <Diagram frame={f} />
          <div className="flex flex-wrap gap-2">
            {Object.entries(f.pointers).map(([key, v]) => (
              <span key={key} className="rounded bg-muted px-2 py-1 font-mono text-xs">
                {key} → {v === null ? "∅" : "N" + v}
              </span>
            ))}
          </div>
          <p aria-live="polite" className="rounded-lg bg-primary/10 p-3">
            {f.message}
          </p>
          {f.output.length > 0 && (
            <p className="break-words font-mono">Output · {f.output.join(" → ")}</p>
          )}
          <pre className="overflow-auto rounded-md bg-muted/40 py-2 text-xs">
            {instructions[s.op].map((line, i) => (
              <span
                className={
                  "block min-w-max px-2 py-1 " + (f.line === i ? "bg-primary/20 text-cyan" : "")
                }
                key={i}
              >
                {i + 1} {line}
              </span>
            ))}
          </pre>
        </>
      ) : (
        <p role="alert" className="text-amber-400">
          {result.error}
        </p>
      )}
    </section>
  );
}

import { useEffect, useState } from "react";
import katex from "katex";
import "katex/dist/katex.min.css";
import { Button } from "@/components/ui/button";
import {
  binaryPower,
  bitOps,
  bitSteps,
  euclid,
  popcount,
  sieve,
  type BitOp,
  type MathLabKind,
} from "@/lib/math-steps";

type Field = [string, number, number, number];
const inputs: Record<MathLabKind, Field[]> = {
  euclid: [
    ["First number", 1, 999, 48],
    ["Second number", 0, 999, 18],
  ],
  sieve: [["Limit", 2, 80, 20]],
  power: [
    ["Base", -999, 999, 3],
    ["Exponent", 0, 999, 13],
    ["Modulus", 1, 999, 17],
  ],
  bits: [
    ["x", 0, 255, 10],
    ["y", 0, 255, 6],
  ],
  popcount: [["Number", 0, 255, 44]],
};
const titles = {
  euclid: "Euclidean algorithm",
  sieve: "Sieve of Eratosthenes",
  power: "Binary exponentiation",
  bits: "Eight-bit operations",
  popcount: "Clear one bit at a time",
};

export default function MathBlock({
  formula,
  lab,
}: {
  formula?: string | undefined;
  lab?: MathLabKind | undefined;
}) {
  return (
    <>
      {formula && (
        <div
          className="overflow-x-auto rounded-lg bg-primary/5 px-4 py-1 text-base"
          dangerouslySetInnerHTML={{
            __html: katex.renderToString(formula, {
              displayMode: true,
              trust: false,
              throwOnError: false,
            }),
          }}
        />
      )}
      {lab && <MathLab key={lab} kind={lab} />}
    </>
  );
}

function MathLab({ kind }: { kind: MathLabKind }) {
  const [op, select] = useState<BitOp>("XOR");
  const [values, set] = useState(() => inputs[kind].map((field) => String(field[3])));
  const [step, move] = useState(0);
  const [playing, play] = useState(false);
  const [speed, pace] = useState(1);
  const shift = op === "Left shift" || op === "Right shift";
  const fields: Field[] =
    kind !== "bits"
      ? inputs[kind]
      : op === "NOT"
        ? inputs.bits.slice(0, 1)
        : shift
          ? [inputs.bits[0]!, ["Places", 0, 7, 1]]
          : inputs.bits;
  const valid = fields.every(
    ([, min, max], i) =>
      values[i] !== "" && Number.isInteger(+values[i]!) && +values[i]! >= min && +values[i]! <= max,
  );
  const [a = 0, b = 0, c = 0] = values.map(Number);
  const frames = !valid
    ? []
    : kind === "euclid"
      ? euclid(a, b)
      : kind === "power"
        ? binaryPower(a, b, c)
        : kind === "popcount"
          ? popcount(a)
          : kind === "sieve"
            ? sieve(a)
            : bitSteps(a, b, op);
  const frame = frames[step];
  const end = step >= frames.length - 1;
  function jump(to: number) {
    play(false);
    move(to);
  }
  useEffect(() => {
    if (!playing || end) return;
    const timer = setTimeout(() => move(step + 1), 1250 / speed);
    return () => clearTimeout(timer);
  }, [playing, end, step, speed]);
  return (
    <section
      aria-label={titles[kind]}
      className="space-y-4 rounded-xl border bg-surface/60 p-3 text-sm sm:p-5"
    >
      <h3 className="font-semibold">{titles[kind]}</h3>
      <div className="flex flex-wrap gap-3">
        {kind === "bits" && (
          <label>
            Operation
            <select
              className="mt-1 block rounded-md border bg-background p-2"
              value={op}
              onChange={(e) => {
                const value = e.target.value as BitOp;
                select(value);
                set([values[0]!, value.includes("shift") ? "1" : "6"]);
                jump(0);
              }}
            >
              {bitOps.map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </label>
        )}
        {fields.map(([label, min, max], i) => (
          <label key={label} className="text-xs text-muted-foreground">
            {label}
            <input
              type="number"
              min={min}
              max={max}
              value={values[i]}
              className="mt-1 block w-24 rounded-md border bg-background p-2 text-sm text-foreground"
              onChange={(e) => {
                const next = values.slice();
                next[i] = e.target.value;
                set(next);
                jump(0);
              }}
            />
          </label>
        ))}
      </div>
      {kind === "bits" && (
        <p className="text-xs text-muted-foreground">
          Unsigned eight-bit view. Bit 0 is on the right. Dots are positions still to evaluate.
          Shifts discard bits outside the byte.
        </p>
      )}
      {!frame ? (
        <p role="alert">
          Enter whole numbers within these ranges.{" "}
          {fields.map(([label, min, max]) => label + " (" + min + " to " + max + ")").join(", ")}
        </p>
      ) : (
        <>
          {frame.values.length > 0 && (
            <dl className="flex flex-wrap gap-x-6 gap-y-2">
              {frame.values.map(([name, value]) => (
                <div key={name}>
                  <dt className="text-xs text-muted-foreground">{name}</dt>
                  <dd className="font-mono text-lg font-semibold text-cyan">{value}</dd>
                </div>
              ))}
            </dl>
          )}
          {frame.crossed && (
            <div className="grid grid-cols-6 gap-1 sm:grid-cols-10">
              {Array.from({ length: a - 1 }, (_, i) => i + 2).map((n) => (
                <span
                  key={n}
                  className={
                    "rounded py-1 text-center font-mono " +
                    (frame.active === n
                      ? "bg-primary text-primary-foreground line-through"
                      : frame.prime === n
                        ? "bg-cyan/25 text-cyan"
                        : frame.crossed?.includes(n)
                          ? "text-muted-foreground line-through"
                          : "bg-muted")
                  }
                >
                  {n}
                </span>
              ))}
            </div>
          )}
          {frame.bits?.map(([name, x]) => (
            <div key={name} className="flex items-center gap-2 font-mono">
              <span className="w-12 shrink-0 text-xs">{name}</span>
              <div className="grid flex-1 grid-cols-8 gap-0.5">
                {Array.from({ length: 8 }, (_, i) => 7 - i).map((k) => {
                  const pending = name === "Result" && k > step;
                  const bit = (x >> k) & 1;
                  return (
                    <span
                      key={k}
                      className={
                        "rounded py-1 text-center " +
                        (k === frame.active
                          ? "bg-primary text-primary-foreground"
                          : bit
                            ? "bg-cyan/15 text-cyan"
                            : "bg-muted text-muted-foreground")
                      }
                    >
                      {pending ? "·" : bit}
                    </span>
                  );
                })}
              </div>
              <span className="w-7 text-right text-xs">{name === "Result" && !end ? "" : x}</span>
            </div>
          ))}
          <div aria-live="polite">
            <p>{frame.note}</p>
            {frame.result && <strong className="text-cyan">{frame.result}</strong>}
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button size="sm" variant="outline" disabled={!step} onClick={() => jump(step - 1)}>
              Previous
            </Button>
            <Button
              size="sm"
              disabled={frames.length === 1}
              onClick={() => {
                if (end) {
                  move(0);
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
              className="rounded border bg-background p-1"
              value={speed}
              onChange={(e) => pace(+e.target.value)}
            >
              {[0.5, 1, 2, 4].map((x) => (
                <option key={x} value={x}>
                  {x}×
                </option>
              ))}
            </select>
            <span className="ml-auto text-xs text-muted-foreground">
              {step + 1} / {frames.length}
            </span>
          </div>
        </>
      )}
    </section>
  );
}

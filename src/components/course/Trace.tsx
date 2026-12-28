import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import type { Example } from "@/types/course";
import { Copy, Play, Pause, RotateCcw } from "lucide-react";
import { toast } from "sonner";
import { Diagram } from "./Diagrams";

export function Source({ code, line }: { code: string; line?: number | undefined }) {
  return (
    <div className="relative overflow-hidden rounded-xl border bg-background/70">
      <button
        className="absolute right-3 top-3 rounded bg-muted p-1.5"
        aria-label="Copy code"
        onClick={async () => {
          try {
            await navigator.clipboard.writeText(code);
            toast.success("Code copied");
          } catch {
            toast.error("Clipboard unavailable");
          }
        }}
      >
        <Copy size={15} />
      </button>
      <pre className="overflow-auto py-4 text-xs leading-6">
        <code>
          {code.split("\n").map((row, i) => (
            <span
              key={i}
              className={"block min-w-max pr-12 " + (line === i + 1 ? "bg-cyan/15 text-cyan" : "")}
            >
              <span className="inline-block w-10 select-none text-center text-muted-foreground">
                {i + 1}
              </span>
              {row
                .split(
                  /("[^"]*"|\b(?:if|elif|else|case|match|return|True|False|for|while|in|def|int|class|public|static|void|break|continue|print|range|None|import|and|or|not|lambda|\d+)\b)/g,
                )
                .map((part, j) => (
                  <span
                    key={j}
                    className={
                      j % 2
                        ? part.startsWith('"')
                          ? "text-success"
                          : /^\d/.test(part)
                            ? "text-gold"
                            : "text-cyan"
                        : ""
                    }
                  >
                    {part}
                  </span>
                ))}
            </span>
          ))}
        </code>
      </pre>
    </div>
  );
}
export function Trace({ example }: { example: Example }) {
  const [pos, set] = useState(0),
    [playing, play] = useState(false),
    [speed, rate] = useState(1);
  const end = example.steps.length - 1;
  useEffect(() => {
    if (!playing) return;
    if (pos === end) {
      play(false);
      return;
    }
    const t = setTimeout(() => set(pos + 1), 950 / speed);
    return () => clearTimeout(t);
  }, [playing, speed, pos, end]);
  const step = example.steps[pos]!;
  return (
    <section className="space-y-3">
      <div className="flex flex-wrap items-center gap-2">
        <Button
          size="sm"
          onClick={() => {
            if (pos === end) set(0);
            play(!playing);
          }}
        >
          {playing ? <Pause /> : <Play />}
          {playing ? "Pause" : "Play"}
        </Button>
        <Button
          size="sm"
          variant="outline"
          disabled={!pos}
          onClick={() => {
            play(false);
            set(pos - 1);
          }}
        >
          Previous
        </Button>
        <Button
          size="sm"
          variant="outline"
          disabled={pos === end}
          onClick={() => {
            play(false);
            set(pos + 1);
          }}
        >
          Next
        </Button>
        <Button
          size="sm"
          variant="ghost"
          onClick={() => {
            play(false);
            set(0);
          }}
        >
          <RotateCcw />
          Reset
        </Button>
        <select
          aria-label="Playback speed"
          className="rounded border bg-surface p-2"
          value={speed}
          onChange={(e) => rate(+e.target.value)}
        >
          {[0.5, 1, 2, 4].map((n) => (
            <option key={n} value={n}>
              {n}×
            </option>
          ))}
        </select>
      </div>
      <input
        aria-label="Trace step"
        className="w-full accent-primary"
        type="range"
        min="0"
        max={end}
        value={pos}
        onChange={(e) => {
          play(false);
          set(+e.target.value);
        }}
      />
      <p className="text-xs text-muted-foreground">
        Step {pos + 1} / {end + 1} · {step.frame} ·{" "}
        {step.event === "return" ? "Returning from frame" : "Before line " + step.line}
      </p>
      <Source code={example.code} line={step.line} />
      {step.event === "line" && (
        <p className="text-sm text-muted-foreground">{example.lines[step.line - 1]}</p>
      )}
      <div className="flex flex-wrap gap-2">
        {Object.entries(step.values).map(([name, v]) => (
          <div className="rounded-lg border bg-muted/50 px-3 py-2 font-mono text-xs" key={name}>
            {name} <span className="text-cyan">{v}</span>
          </div>
        ))}
      </div>
      <pre className="overflow-auto rounded-lg border p-3 text-sm">
        Output{"\n"}
        {step.output || "—"}
      </pre>
    </section>
  );
}

export function Lab({ id }: { id: number }) {
  const [n, change] = useState(5);
  const list = Array.from({ length: n }, (_, i) => i + 1);
  let rows: string[] = [];
  let heading = "";
  switch (id) {
    case 1:
      heading = "Rectangle algorithm";
      rows = ["Read width " + n, "Read height 3", "Multiply " + n + " × 3", "Display " + n * 3];
      break;
    case 2:
      heading = "Swap two bindings";
      rows = ["a = " + n + ", b = 9", "temp = " + n, "a = 9", "b = " + n];
      break;
    case 3:
      heading = "Toggle bit 1";
      rows = [
        n.toString(2).padStart(4, "0"),
        "XOR 0010",
        (n ^ 2).toString(2).padStart(4, "0"),
        "Decimal " + (n ^ 2),
      ];
      break;
    case 4:
      heading = "Tokenize a line";
      rows = [
        list.join(" "),
        JSON.stringify(list.map(String)),
        JSON.stringify(list),
        "Sum " + (n * (n + 1)) / 2,
      ];
      break;
    case 5:
      heading = "Which grade branch runs?";
      rows = [
        "Score " + n,
        n >= 9 ? "≥ 9 · A" : "< 9",
        ...(n < 9 ? [n >= 7 ? "≥ 7 · B" : "< 7 · C"] : []),
      ];
      break;
    case 6:
      heading = "Accumulator after each pass";
      rows = list.map((i) => "i = " + i + " · sum = " + (i * (i + 1)) / 2);
      break;
    case 7:
      heading = "Nested function calls";
      rows = [
        "distance(" + n + ", 3)",
        "abs(" + (n - 3) + ")",
        "square(" + Math.abs(n - 3) + ")",
        "return " + (n - 3) ** 2,
      ];
      break;
    case 8:
      heading = "Euclid’s remainder chain";
      {
        let a = 24,
          b = n;
        while (b) {
          rows.push(a + " % " + b + " = " + (a % b));
          [a, b] = [b, a % b];
        }
        rows.push("GCD " + a);
      }
      break;
    case 9:
      heading = "Centered star grid · dots represent spaces";
      rows = list.map((i) => "·".repeat(n - i) + "★".repeat(2 * i - 1) + "·".repeat(n - i));
      break;
    case 10:
      heading = "Factorial stack · descend and return";
      {
        let x = 1;
        rows = [...list].reverse().map((i) => "fact(" + i + ")");
        rows.push("fact(0) → 1");
        for (const i of list) {
          x *= i;
          rows.push(i + " × fact(" + (i - 1) + ") → " + x);
        }
      }
      break;
    case 11:
      heading = "Operation counts";
      rows = [
        "Constant 1",
        "Binary search " + (Math.floor(Math.log2(n)) + 1),
        "Scan " + n,
        "Nested " + n * n,
        "Subsets " + 2 ** n,
      ];
      break;
    case 12:
      heading = "Extra storage in element slots";
      rows = ["Copy " + n, "Two rows " + 2 * n, "Matrix " + n * n, "In-place swap 1"];
      break;
    case 13:
      heading = "Prefix sums of the first n integers";
      rows = list.map(
        (i) => "P[" + i + "] = " + (i * (i - 1)) / 2 + " + " + i + " = " + (i * (i + 1)) / 2,
      );
      break;
    default:
      heading = "Off-by-one regression test";
      rows = [
        "Valid indices 0 … " + (n - 1),
        "Probe " + n,
        "i <= length → unsafe",
        "i < length → guarded",
      ];
  }
  return (
    <section className="space-y-3 border-t pt-5">
      <h3 className="font-semibold">{heading}</h3>
      <label className="flex items-center gap-3">
        n = {n}
        <input
          className="w-40 accent-primary"
          type="range"
          min="1"
          max="10"
          value={n}
          onChange={(e) => change(+e.target.value)}
        />
      </label>
      <div className={id === 9 ? "overflow-auto text-center" : "flex flex-wrap gap-2"}>
        {rows.map((r, i) => (
          <div
            key={i}
            className="rounded-md bg-cyan/5 px-2 py-1 font-mono text-xs leading-6 text-cyan"
          >
            {r}
            {(id === 11 || id === 12) && (
              <div
                className="h-1 rounded bg-cyan"
                style={{ width: Math.max(1, Math.log2(1 + Number(r.split(" ").at(-1))) * 12) }}
              />
            )}
          </div>
        ))}
      </div>
      <Diagram id={id} n={n} key={n} />
    </section>
  );
}

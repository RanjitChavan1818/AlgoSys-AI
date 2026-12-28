export type Vertex = {
  id: number;
  label: string;
  x: number;
  y: number;
  parent?: number | undefined;
  active?: boolean;
  visited?: boolean;
  edge?: string | undefined;
};
export type Row = { label: string; items: (string | number)[]; marks: Record<number, string> };
export type Frame = {
  action: string;
  line: string;
  rows: Row[];
  nodes: Vertex[];
  output: string;
  counts: Record<string, number>;
  arcs?: {a:number;b:number;w:number;directed:boolean;state:string}[];
  links?: [number, number][];
};
export type Spec = [string, string, number?];
export type Lab = {
  choices: Record<string, Spec>;
  trace: (mode: string, text: string, k: number) => Frame[];
};
export const words = (text: string) => (text.trim() ? text.trim().split(/[\s,]+/) : []);
export function integer(s: string) {
  if (!/^-?\d+$/.test(s) || Math.abs(+s) > 999) throw Error("Use integers from −999 to 999.");
  return +s;
}
export function numbers(text: string) {
  const a = words(text).map(integer);
  if (a.length > 20) throw Error("Use at most 20 numbers.");
  return a;
}
export function row(
  label: string,
  items: (string | number)[],
  marks: Record<number, string> = {},
): Row {
  return { label, items: [...items], marks };
}
export function recorder() {
  const frames: Frame[] = [];
  const counts: Record<string, number> = {};
  function push(
    line: string,
    action: string,
    rows: Row[],
    output: string | number = "",
    counter = "steps",
    nodes: Vertex[] = [],
    links?: [number, number][],
  ) {
    counts[counter] = (counts[counter] ?? 0) + 1;
    frames.push({
      line,
      action,
      rows,
      output: String(output),
      counts: { ...counts },
      nodes,
      ...(links ? { links } : {}),
    });
  }
  return { push, frames };
}
export const stackChoices: Record<string, Spec> = {
  Stack: ["Stack", "4 7 ? P 3 P P P"],
  "Bounded stack": ["Bounded stack", "4 7 5 2 ? P P P P", 3],
  "Linked stack": ["Linked stack", "4 7 2 P ?"],
  "Call frames": ["Call frames", "4"],
  Brackets: ["Brackets", "{[()]}"],
  "Infix to postfix": ["Infix to postfix", "A+B*(C-D)"],
  "Infix to prefix": ["Infix to prefix", "(A+B)*C"],
  Postfix: ["Postfix", "8 3 2 * -"],
  Prefix: ["Prefix", "- 8 * 3 2"],
  "Next greater": ["Next greater", "4 2 2 5 1"],
  "Next smaller": ["Next smaller", "5 3 4 1"],
  "Stock span": ["Stock span", "100 80 60 70 60 75 85"],
  "Min stack": ["Min stack", "5 2 2 8 P P P ?"],
  Histogram: ["Histogram", "2 1 5 6 2 3"],
};
export function stackTrace(mode: string, text: string, k: number) {
  const { frames, push } = recorder();
  if (text.length > 120) throw Error("Use at most 120 characters.");
  const s: (string | number)[] = [],
    output: (string | number)[] = [];
  const stack = () =>
    row(
      mode === "Linked stack" ? "Linked nodes · next points left" : "Stack · bottom to top",
      s,
      s.length ? { [s.length - 1]: "top" } : {},
    );
  const event = (line: string, msg: string, counter = "steps") =>
    push(line, msg, [stack()], output.join(" "), counter);
  if (["Stack", "Bounded stack", "Min stack", "Linked stack"].includes(mode)) {
    const bounded = mode === "Bounded stack",
      mins: number[] = [];
    if (bounded && (!Number.isInteger(k) || k < 0 || k > 20)) throw Error("Capacity must be 0–20.");
    const snap = (line: string, msg: string, counter = "steps") => {
      const items = bounded ? [...s, ...Array(k - s.length).fill("·")] : s;
      const label =
        mode === "Linked stack"
          ? "Tail to head · each link points left"
          : "Slots · top = " + (s.length - 1);
      const view = row(
        label,
        items,
        s.length ? { [s.length - 1]: mode === "Linked stack" ? "head" : "top" } : {},
      );
      if (mode === "Linked stack")
        view.items = view.items.map((v, i) => (i ? "← " + v : "∅ ← " + v));
      push(
        line,
        msg,
        [view, ...(mode === "Min stack" ? [row("Prefix minima", mins)] : [])],
        output.join(" "),
        counter,
      );
    };
    snap("top = −1", "Start empty");
    for (const t of words(text)) {
      if (t === "P" || t === "?") {
        if (!s.length) {
          snap("if empty: reject", "Underflow · no element to read", "rejected");
          continue;
        }
        const value = s.at(-1)!;
        output.push(value);
        if (t === "P") {
          s.pop();
          mins.pop();
          snap("remove top", "Pop " + value, "pops");
        } else snap("read top", "Peek " + value + " without removal", "reads");
      } else {
        const v = integer(t);
        if (bounded && s.length === k) {
          snap("if full: reject", "Overflow · reject " + v, "rejected");
          continue;
        }
        s.push(v);
        mins.push(Math.min(v, mins.at(-1) ?? v));
        snap(
          "push(value)",
          "Push " + v + (mode === "Min stack" ? " · minimum " + mins.at(-1) : ""),
          "pushes",
        );
      }
    }
  } else if (mode === "Call frames") {
    const n = integer(text.trim());
    if (n < 0 || n > 12) throw Error("Use a factorial argument from 0 to 12.");
    function fact(i: number): number {
      s.push("f(" + i + ")");
      event("call f(n)", "Save frame for " + i, "calls");
      const value: number = i < 2 ? 1 : i * fact(i - 1);
      s.pop();
      output.splice(0, 1, value);
      event("return n × f(n−1) or base 1", "Return " + value, "returns");
      return value;
    }
    fact(n);
  } else if (mode === "Brackets") {
    for (const c of text.replace(/\s/g, "")) {
      if ("([{".includes(c)) {
        s.push(c);
        event("push opener", "Open " + c, "pushes");
      } else if (")]}".includes(c)) {
        if (!s.length || "([{".indexOf(String(s.at(-1))) !== ")]}".indexOf(c)) {
          output.push("Invalid");
          event("reject mismatched closer", "Mismatch at " + c);
          return frames;
        }
        s.pop();
        event("pop matching opener", "Close " + c, "pops");
      } else throw Error("Use only brackets () [] {}.");
    }
    output.push(s.length ? "Invalid" : "Balanced");
    event("return stack.empty", "Check for unclosed pairs");
  } else if (mode.startsWith("Infix")) {
    const prefix = mode.endsWith("prefix"),
      parts: string[] = [];
    const rank = (op: string) => ("+-".includes(op) ? 1 : "*/".includes(op) ? 2 : 3);
    const log = (line: string, msg: string) =>
      push(line, msg, [stack(), row("Partial expressions", parts)], parts.join(" · "));
    function reduce() {
      const op = String(s.pop()),
        b = parts.pop(),
        a = parts.pop();
      if (!a || !b || op === "(") throw Error("Check operands and parentheses.");
      parts.push(prefix ? op + " " + a + " " + b : a + " " + b + " " + op);
      log("combine left, operator, right", "Reduce " + op);
    }
    let need = true;
    for (const c of text.replace(/\s/g, "")) {
      if (need && /[a-z0-9]/i.test(c)) {
        parts.push(c);
        need = false;
        log("save operand", "Read " + c);
      } else if (need && c === "(") {
        s.push(c);
        log("push (", "Start group");
      } else if (!need && c === ")") {
        while (s.length && s.at(-1) !== "(") reduce();
        if (s.pop() !== "(") throw Error("Missing opening parenthesis.");
        log("pop (", "End group");
      } else if (!need && "+-*/^".includes(c)) {
        while (
          s.length &&
          s.at(-1) !== "(" &&
          (rank(String(s.at(-1))) > rank(c) || (rank(String(s.at(-1))) === rank(c) && c !== "^"))
        )
          reduce();
        s.push(c);
        need = true;
        log("push operator", "Save " + c);
      } else throw Error("Use single letters or digits with binary + − * / ^ and parentheses.");
    }
    if (need) throw Error("Expected an operand.");
    while (s.length) reduce();
  } else if (mode === "Postfix" || mode === "Prefix") {
    const tokens = words(text),
      prefix = mode === "Prefix";
    if (prefix) tokens.reverse();
    for (const t of tokens) {
      if (["+", "-", "*", "/"].includes(t)) {
        if (s.length < 2) throw Error("A binary operator needs two operands.");
        const first = Number(s.pop()),
          second = Number(s.pop()),
          a = prefix ? first : second,
          b = prefix ? second : first;
        if (t === "/" && b === 0) throw Error("Cannot divide by zero.");
        const v = t === "+" ? a + b : t === "-" ? a - b : t === "*" ? a * b : a / b;
        if (!Number.isFinite(v) || Math.abs(v) > Number.MAX_SAFE_INTEGER)
          throw Error("Result exceeds numeric range.");
        s.push(v);
        event(
          "pop two, apply operator, push result",
          a + " " + t + " " + b + " = " + v,
          "reductions",
        );
      } else {
        s.push(integer(t));
        event("push operand", "Read " + t, "pushes");
      }
    }
    if (s.length !== 1) throw Error("The expression must leave one result.");
    output.push(s[0]!);
    event("return top", "Expression complete");
  } else {
    const a = numbers(text),
      hist = mode === "Histogram",
      span = mode === "Stock span",
      small = mode === "Next smaller";
    if (hist && a.some((x) => x < 0)) throw Error("Heights must be nonnegative.");
    const indices: number[] = [],
      answers = Array<string | number>(a.length).fill("·");
    let area = 0;
    function log(i: number, line: string, msg: string, counter: string) {
      push(
        line,
        msg,
        [
          row("Input", a, { [i]: "i" }),
          row("Candidate indices", indices),
          ...(hist ? [] : [row("Answers", answers)]),
        ],
        hist ? area : answers.join(" "),
        counter,
      );
    }
    for (let i = 0; i < a.length + (hist ? 1 : 0); i++) {
      const v = a[i] ?? -1;
      while (indices.length) {
        const prev = a[indices.at(-1)!]!;
        if (!(hist || small ? prev > v : span ? prev <= v : prev < v)) break;
        const j = indices.pop()!;
        if (hist) {
          const width = i - (indices.at(-1) ?? -1) - 1;
          area = Math.max(area, prev * width);
          log(
            i,
            "area = max(area, height × width)",
            prev + " × " + width + " · best " + area,
            "pops",
          );
        } else {
          if (!span) answers[j] = v;
          log(i, "pop resolved index", "Discard index " + j + " at " + v, "pops");
        }
      }
      if (i < a.length) {
        if (span) answers[i] = i - (indices.at(-1) ?? -1);
        indices.push(i);
        log(i, "push i", "Keep candidate " + i, "pushes");
      }
    }
    if (!hist && !span) for (const i of indices) answers[i] = "NONE";
    log(a.length, "return answer", "Scan complete", "steps");
  }
  return frames;
}

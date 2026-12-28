import { integer, words, numbers, row, recorder, type Spec, type Vertex } from "./structure-lab";
const ops = "7 4 P 3 9 2 ? P";
export const queueChoices: Record<string, Spec> = {
  Queue: ["Queue", "P " + ops],
  "Linear queue": ["Linear queue", ops, 4],
  "Linked queue": ["Linked queue", ops],
  "Circular queue": ["Circular queue", ops, 4],
  Deque: ["Deque", "4 F3 6 R P ?"],
  "Min heap": ["Min heap", "6 2 5 1 P P"],
  "Max heap": ["Max heap", "6 2 5 1 P P"],
  "Queue using stacks": ["Queue using stacks", ops],
  "Stack using queues": ["Stack using queues", ops],
  "Window maximum": ["Window maximum", "4 2 2 5 1 3", 3],
  "Window minimum": ["Window minimum", "4 2 2 5 1 3", 3],
  BFS: ["BFS", "0-1 0-2 1-3 2-3 3-4"],
  "Round robin": ["Round robin", "5 2 3", 2],
  Josephus: ["Josephus", "1 2 3 4 5", 3],
};
export function queueTrace(m: string, text: string, k: number) {
  const { push, frames } = recorder(),
    q: number[] = [],
    b: number[] = [],
    out: (string | number)[] = [];
  const tokens = words(text);
  if (!tokens.length || tokens.length > 20) throw Error("Use 1 to 20 entries.");
  if (queueChoices[m]?.[2] !== undefined && (!Number.isInteger(k) || k < 1 || k > 12))
    throw Error("Use a parameter from 1 to 12.");
  const ends = (a: number[]): Record<number, string> =>
    a.length === 1 ? { 0: "F/R" } : a.length ? { 0: "front", [a.length - 1]: "rear" } : {};
  const circle = (i: number, n: number) => ({
    x: 155 + 115 * Math.sin((i * 2 * Math.PI) / n),
    y: 155 - 115 * Math.cos((i * 2 * Math.PI) / n),
  });
  if (m === "BFS") {
    const edges = tokens.map((t) => {
      if (!/^\d-\d$/.test(t)) throw Error("Use edges like 0-1 1-2.");
      return t.split("-").map(Number) as [number, number];
    });
    const ids = [...new Set([0, ...edges.flat()])],
      seen = new Set([0]);
    q.push(0);
    const snap = (v: number, line: string) =>
      push(
        line,
        "Explore undirected edges from " + v,
        [row("Frontier", q, ends(q))],
        out.join(" "),
        "operations",
        ids.map((id, i) => ({
          id,
          label: String(id),
          ...circle(i, ids.length),
          active: id === v,
          visited: seen.has(id),
        })),
        edges,
      );
    snap(0, "mark(0), enqueue(0)");
    while (q.length) {
      const u = q.shift()!;
      out.push(u);
      snap(u, "u = dequeue()");
      for (const [a, c] of edges) {
        const v = a === u ? c : c === u ? a : -1;
        if (v >= 0 && !seen.has(v)) {
          seen.add(v);
          q.push(v);
          snap(u, "mark(v), enqueue(v)");
        }
      }
    }
  } else if (m.startsWith("Window")) {
    const a = numbers(text);
    if (k > a.length) throw Error("Window exceeds input.");
    a.forEach((v, i) => {
      const snap = (line: string) =>
        push(
          line,
          "Consider index " + i,
          [row("Values", a, { [i]: "now" }), row("Candidate indices", q, ends(q))],
          out.join(" "),
        );
      while (q.length && q[0]! <= i - k) {
        q.shift();
        snap("expire front");
      }
      while (q.length && (m.endsWith("maximum") ? a[q.at(-1)!]! <= v : a[q.at(-1)!]! >= v)) {
        q.pop();
        snap("discard dominated rear");
      }
      q.push(i);
      snap("append(i)");
      if (i >= k - 1) {
        out.push(a[q[0]!]!);
        snap("emit a[front]");
      }
    });
  } else if (m === "Round robin" || m === "Josephus") {
    const a = numbers(text),
      rr = m === "Round robin";
    if (rr && a.some((x) => x < 1 || x > 20)) throw Error("Use burst lengths 1 to 20.");
    q.push(...(rr ? a.map((_, i) => i) : a));
    const snap = (line: string, s: string) =>
      push(
        line,
        s,
        [row(rr ? "Job IDs" : "Circle", q, ends(q)), ...(rr ? [row("Remaining", a)] : [])],
        out.join(" "),
        "turns",
      );
    snap("enqueue all", "Start with the complete line.");
    while (q.length) {
      if (rr) {
        const i = q.shift()!;
        a[i] = Math.max(0, a[i]! - k);
        if (a[i]) q.push(i);
        else out.push(i);
        snap(
          "run front for min(remaining, quantum)",
          "Job " + i + (a[i] ? " returns to rear" : " finishes"),
        );
      } else {
        for (let i = 1; i < k; i++) {
          q.push(q.shift()!);
          snap("enqueue(dequeue())", "Count " + i);
        }
        out.push(q.shift()!);
        snap("remove kth", "Eliminate " + out.at(-1));
      }
    }
  } else if (m.endsWith("heap")) {
    const order: number[] = [];
    const better = (i: number, j: number) =>
      q[i] === q[j] ? order[i]! < order[j]! : m === "Min heap" ? q[i]! < q[j]! : q[i]! > q[j]!;
    function snap(i: number, line: string) {
      push(
        line,
        m + " · earlier entries win ties",
        [row("Heap", q, { [i]: "current" }), row("Arrival", order)],
        out.join(" "),
        "operations",
        q.map((v, id) => {
          const d = Math.floor(Math.log2(id + 1)),
            n = 2 ** d;
          return {
            id,
            label: String(v),
            x:
              (id + 1.5 - n) *
              Math.max(60, (Math.max(4, 2 ** Math.floor(Math.log2(q.length))) * 60) / n),
            y: 36 + d * 65,
            parent: id ? Math.floor((id - 1) / 2) : undefined,
            active: i === id,
          };
        }),
      );
    }
    function swap(i: number, j: number) {
      for (const a of [q, order]) [a[i], a[j]] = [a[j]!, a[i]!];
      snap(j, "swap(parent, child)");
    }
    tokens.forEach((t, pos) => {
      if (t === "?" || t === "P") {
        out.push(q[0] ?? "NONE");
        snap(0, "read root");
        if (t === "?" || !q.length) return;
        for (const a of [q, order]) {
          const last = a.pop()!;
          if (a.length) a[0] = last;
        }
        snap(0, "replace root with last");
        let i = 0;
        while (2 * i + 1 < q.length) {
          let j = 2 * i + 1;
          if (j + 1 < q.length && better(j + 1, j)) j++;
          if (!better(j, i)) break;
          swap(i, j);
          i = j;
        }
      } else {
        q.push(integer(t));
        order.push(pos);
        let i = q.length - 1;
        snap(i, "append key");
        while (i) {
          const p = Math.floor((i - 1) / 2);
          if (!better(i, p)) break;
          swap(i, p);
          i = p;
        }
      }
    });
  } else {
    const ring = m === "Circular queue",
      linear = m === "Linear queue",
      two = m === "Queue using stacks",
      stack = m === "Stack using queues";
    let f = 0;
    function snap(line: string, s: string, count = "operations") {
      let nodes: Vertex[] = [];
      const a: (string | number)[] = Array(k > 0 && k <= 12 && Number.isInteger(k) ? k : 0).fill(
        "·",
      );
      const marks: Record<number, string> = {};
      if (ring || linear) {
        q.forEach((v, i) => {
          a[(f + i) % k] = v;
        });
        if (q.length) {
          marks[f] = q.length === 1 ? "F/R" : "front";
          if (q.length > 1) marks[(f + q.length - 1) % k] = "rear";
        }
        if (ring)
          nodes = a.map((v, id) => ({
            id,
            label: String(v),
            ...circle(id, k),
            edge: marks[id] ?? String(id),
            active: !!marks[id],
          }));
      }
      if (m === "Linked queue")
        nodes = q.map((v, id) => ({
          id,
          label: String(v),
          x: 40 + id * 68,
          y: 42,
          parent: id ? id - 1 : undefined,
          edge: ends(q)[id],
        }));
      push(
        line,
        s,
        two
          ? [row("Input stack", q), row("Output stack", b)]
          : ring || linear
            ? [row("Slots · front index " + f, a, marks)]
            : [row("Queue", q, ends(q))],
        out.join(" "),
        count,
        nodes,
        ring && k > 1 ? a.map((_, i) => [i, (i + 1) % k]) : [],
      );
    }
    snap("initialize()", "Start empty.");
    for (const t of tokens) {
      if (t === "P" || t === "?" || (m === "Deque" && t === "R")) {
        if (two && !b.length)
          while (q.length) {
            b.push(q.pop()!);
            snap("out.push(in.pop())", "Reverse arrivals.");
          }
        const a = two ? b : q;
        if (!a.length) {
          snap("if empty: reject", "Underflow", "rejected");
          continue;
        }
        if (t === "?") {
          out.push(two ? b.at(-1)! : q[0]!);
          snap("peek()", "Keep the item.");
        } else {
          out.push(two || t === "R" ? a.pop()! : a.shift()!);
          if (linear || ring) f = ring ? (f + 1) % k : f + 1;
          snap(t === "R" ? "popBack()" : "dequeue()", "Removed " + out.at(-1));
        }
      } else {
        const front = m === "Deque" && t.startsWith("F"),
          v = integer(front ? t.slice(1) : t);
        if ((linear && f + q.length >= k) || (ring && q.length === k)) {
          snap("if full: reject", "Overflow", "rejected");
          continue;
        }
        if (front) q.unshift(v);
        else q.push(v);
        snap(front ? "prepend(x)" : "append(x)", "Added " + v);
        if (stack)
          for (let i = 1; i < q.length; i++) {
            q.push(q.shift()!);
            snap("enqueue(dequeue())", "Rotate older entries.");
          }
      }
    }
  }
  return frames;
}

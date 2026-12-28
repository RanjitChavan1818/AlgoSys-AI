import { integer, numbers, words, recorder, row, type Vertex, type Spec } from "./structure-lab";
import { queueChoices, queueTrace } from "./queue-lab";
const sample = "8 3 10 1 6 null 14 null null 4 7 13",
  keys = "8 3 10 1 6 14 4 7 13";
export const treeChoices: Record<string, Spec> = {
  Subtree: ["Subtree", sample, 3],
  "Tree types": ["Tree types", "1 2 3 4 5 6"],
  "Build tree": ["Build tree", sample],
  Insert: ["Insert", sample, 9],
  Delete: ["Delete", sample, 3],
  Search: ["Search", sample, 7],
  Height: ["Height", sample],
  "Count leaves": ["Count leaves", sample],
  Invert: ["Invert", sample],
  Preorder: ["Preorder", sample],
  Inorder: ["Inorder", sample],
  Postorder: ["Postorder", sample],
  "Level order": ["Level order", sample],
  Zigzag: ["Zigzag", sample],
  Vertical: ["Vertical", sample],
  "Morris inorder": ["Morris inorder", sample],
  "Morris preorder": ["Morris preorder", sample],
  "BST insert": ["BST insert", keys],
  "BST search": ["BST search", keys, 7],
  "BST delete": ["BST delete", keys, 3],
  Successor: ["Successor", keys, 7],
  Predecessor: ["Predecessor", keys, 8],
  "Validate BST": ["Validate BST", "10 5 12 null 11"],
  "Compare BSTs": ["Compare BSTs", "1 2 3 4 5 6 7"],
  Diameter: ["Diameter", sample],
  "Max path sum": ["Max path sum", "-10 9 20 null null 15 7"],
  LCA: ["LCA", sample + " / 4 7"],
  "AVL insert": ["AVL insert", "30 10 20 40 50 45"],
  "Min heap": queueChoices["Min heap"]!,
  "Max heap": queueChoices["Max heap"]!,
  Trie: ["Trie", "cat car dog care / ca"],
};
export function treeTrace(m: string, text: string, k: number) {
  if (m.endsWith("heap")) return queueTrace(m, text, k);
  const { frames, push } = recorder();
  if (text.length > 180) throw Error("Use a shorter input.");
  if (m === "Trie") {
    const [list, prefix, ...extra] = text.trim().split(/\s*\/\s*/),
      items = words(list ?? "");
    if (
      !items.length ||
      !prefix ||
      extra.length ||
      items.join("").length > 40 ||
      ![...items, prefix].every((x) => /^[a-z]{1,9}$/.test(x))
    )
      throw Error("Use short lowercase words / prefix, up to 40 letters total in words.");
    const paths = [""],
      term = new Set<string>();
    function draw(p: string, line: string, output = "") {
      const nodes = paths.map((v, id) => ({
        id,
        parent: id ? paths.indexOf(v.slice(0, -1)) : undefined,
        x: 40 + id * 52,
        y: 40 + v.length * 62,
        label: (v.at(-1) ?? "∅") + (term.has(v) ? "*" : ""),
        active: v === p,
        visited: p.startsWith(v),
      }));
      push(line, "Prefix " + p + " · * marks a complete word", [], output, "operations", nodes);
    }
    for (const w of items) {
      let p = "";
      for (const c of w) {
        p += c;
        if (!paths.includes(p)) {
          paths.push(p);
          draw(p, "create child");
        } else draw(p, "follow child");
      }
      term.add(p);
      draw(p, "mark terminal");
    }
    let p = "";
    for (const c of prefix) {
      if (!paths.includes(p + c)) {
        draw(p, "missing child", "Absent");
        return frames;
      }
      p += c;
      draw(p, "match next letter");
    }
    draw(p, "collect descendants", [...term].filter((v) => v.startsWith(p)).join(" "));
    return frames;
  }
  type N = { v: number; id: number; l: N | null; r: N | null };
  type T = N | null;
  let root: T = null,
    id = 0;
  const make = (v: number): N => ({ v, id: id++, l: null, r: null });
  const visited = new Set<N>(),
    out: (number | string)[] = [],
    work: number[] = [],
    threads = new Map<N, N>();
  const height = (n: T): number => (n ? 1 + Math.max(height(n.l), height(n.r)) : -1);
  function snap(n: T, line: string, action: string, counter = "steps", label = "Call stack") {
    const nodes: Vertex[] = [];
    function layout(x: T, d = 0, parent?: number, side = "") {
      if (!x) return;
      layout(x.l, d + 1, x.id, "L");
      nodes.push({
        id: x.id,
        parent,
        label: String(x.v),
        x: 42 + nodes.length * 62,
        y: 45 + 77 * d,
        active: x === n,
        visited: visited.has(x),
        edge: side + " d" + d + " h" + height(x),
      });
      layout(x.r, d + 1, x.id, "R");
    }
    layout(root);
    push(
      line,
      action,
      [row(label, work)],
      out.join(" "),
      counter,
      nodes,
      Array.from(threads, ([a, b]) => [a.id, b.id]),
    );
  }
  function finish(s: string | number, n: T = null) {
    out.splice(0, out.length, s);
    snap(n, "return result", "Result · " + s);
  }
  if (treeChoices[m]?.[2] !== undefined) integer(String(k));
  const ordered =
    m.startsWith("BST") || ["Successor", "Predecessor", "AVL insert", "Compare BSTs"].includes(m);
  if (ordered) {
    const a = numbers(text);
    if (!a.length) throw Error("Enter insertion keys.");
    function replace(x: N, y: T, parent: T) {
      if (!parent) root = y;
      else if (parent.l === x) parent.l = y;
      else parent.r = y;
    }
    function rotate(x: N, dir: "l" | "r", p: T) {
      const other = dir === "l" ? "r" : "l",
        y = x[other]!;
      x[other] = y[dir];
      y[dir] = x;
      replace(x, y, p);
      snap(
        y,
        dir === "l" ? "rotateLeft(x)" : "rotateRight(x)",
        "Promote " + y.v + " above " + x.v,
        "rotations",
      );
    }
    function insert(v: number) {
      const path: N[] = [];
      let n = root;
      while (n) {
        path.push(n);
        snap(n, "compare key", "Insert " + v + " against " + n.v, "comparisons");
        if (v === n.v) {
          snap(n, "ignore equal", "Duplicate ignored");
          return;
        }
        n = v < n.v ? n.l : n.r;
      }
      const x = make(v),
        p = path.at(-1);
      if (!p) root = x;
      else if (v < p.v) p.l = x;
      else p.r = x;
      snap(x, "attach leaf", "Inserted " + v, "insertions");
      if (m === "AVL insert")
        while (path.length) {
          const u = path.pop()!,
            bf = height(u.l) - height(u.r);
          snap(u, "balance = h(left) - h(right)", "Balance factor " + bf);
          if (Math.abs(bf) > 1) {
            const side = bf > 0 ? "l" : "r",
              opp = bf > 0 ? "r" : "l",
              child = u[side]!;
            if (height(child[opp]) > height(child[side])) rotate(child, side, u);
            rotate(u, opp, path.at(-1) ?? null);
          }
        }
    }
    a.forEach(insert);
    if (m === "Compare BSTs") {
      const h = height(root),
        sorted = [...new Set(a)].sort((x, y) => x - y);
      finish("Input height " + h);
      root = null;
      function mid(b: number[]) {
        if (!b.length) return;
        const i = Math.floor(b.length / 2);
        insert(b[i]!);
        mid(b.slice(0, i));
        mid(b.slice(i + 1));
      }
      mid(sorted);
      finish("Input height " + h + " · midpoint height " + height(root));
      return frames;
    }
    if (m.endsWith("insert")) return frames;
    function find(n: T) {
      let p: T = null,
        candidate: T = null;
      const succ = m === "Successor";
      while (n) {
        visited.add(n);
        snap(n, "compare target", "Seeking " + k, "comparisons");
        if (succ || m === "Predecessor") {
          const good = succ ? n.v > k : n.v < k;
          if (good) candidate = n;
          n = good === succ ? n.l : n.r;
          continue;
        }
        if (n.v === k) break;
        p = n;
        n = k < n.v ? n.l : n.r;
      }
      if (succ || m === "Predecessor") {
        finish(candidate?.v ?? "NONE", candidate);
        return;
      }
      if (!n) {
        finish("Absent");
        return;
      }
      if (m === "BST search") {
        finish("Found", n);
        return;
      }
      if (n.l && n.r) {
        let parent = n,
          s = n.r;
        while (s.l) {
          snap(s, "successor = minimum(right)", "Continue left");
          parent = s;
          s = s.l;
        }
        snap(s, "copy successor", "Replace " + k + " with " + s.v);
        n.v = s.v;
        replace(s, s.r, parent);
      } else replace(n, n.l ?? n.r, p);
      finish("Deleted " + k);
    }
    find(root);
    return frames;
  }
  const [raw, targets, ...extra] = text.split("/");
  if (extra.length || (m !== "LCA" && targets !== undefined)) throw Error("Unexpected separator.");
  const tokens = words(raw ?? "");
  if (!tokens.length || tokens.length > 41)
    throw Error("Enter a compact tree with up to 20 nodes or EMPTY.");
  if (tokens[0] === "EMPTY" && tokens.length === 1) {
    if (m === "Insert") {
      root = make(k);
      finish("Inserted " + k, root);
      return frames;
    }
    finish(
      m === "Height"
        ? -1
        : m === "Count leaves" || m === "Diameter"
          ? 0
          : m === "Validate BST"
            ? "Valid"
            : "EMPTY",
      root,
    );
    return frames;
  }
  root = make(integer(tokens[0]!));
  const all: N[] = [root],
    parents = new Map<N, N>();
  let cursor = 1;
  snap(root, "root = read()", "Root at depth zero. Labels show side, depth and height.");
  for (let i = 0; i < all.length; i++) {
    const n = all[i]!;
    for (const side of ["l", "r"] as const) {
      const t = tokens[cursor++];
      if (!t || t === "null") continue;
      const x = make(integer(t));
      n[side] = x;
      all.push(x);
      parents.set(x, n);
      if (all.length > 20) throw Error("At most 20 nodes.");
      if (m === "Build tree")
        snap(x, "attach next child", "Attach " + x.v + " to " + n.v, "insertions");
    }
  }
  if (cursor < tokens.length) throw Error("Extra tokens without a parent.");
  snap(root, "begin(root)", "Read children from left to right.");
  if (m === "Build tree") return frames;
  if (m === "Tree types") {
    let full = true,
      gap = false,
      complete = true,
      balanced = true;
    for (const n of all) {
      visited.add(n);
      if (!!n.l !== !!n.r) full = false;
      for (const x of [n.l, n.r])
        if (!x) gap = true;
        else if (gap) complete = false;
      if (Math.abs(height(n.l) - height(n.r)) > 1) balanced = false;
      snap(n, "inspect children", "Degree " + (Number(!!n.l) + Number(!!n.r)));
    }
    finish(
      "Full " +
        full +
        " · Complete " +
        complete +
        " · Perfect " +
        (all.length === 2 ** (height(root) + 1) - 1) +
        " · Balanced " +
        balanced,
    );
  } else if (["Insert", "Delete", "Search", "Subtree"].includes(m)) {
    let found = false;
    for (const n of all) {
      visited.add(n);
      snap(n, "scan BFS", "Inspect " + n.v, "checks");
      if (m === "Insert") {
        if (n.l && n.r) continue;
        const x = make(k);
        if (!n.l) n.l = x;
        else n.r = x;
        finish("Inserted " + k, x);
      } else if (n.v !== k) continue;
      else if (m === "Search") finish("Found", n);
      else if (m === "Delete") {
        const last = all.at(-1)!,
          p = parents.get(last);
        snap(last, "target.value = last.value", "Use deepest rightmost " + last.v);
        n.v = last.v;
        if (!p) root = null;
        else if (p.l === last) p.l = null;
        else p.r = null;
        finish("Deleted " + k);
      } else {
        visited.clear();
        function mark(x: T) {
          if (x) {
            visited.add(x);
            out.push(x.v);
            snap(x, "visit descendant", "Inside subtree");
            mark(x.l);
            mark(x.r);
          }
        }
        mark(n);
      }
      found = true;
      break;
    }
    if (!found) finish("Absent");
  } else if (["Level order", "Zigzag", "Vertical"].includes(m)) {
    const q: [N, number][] = [[root, 0]],
      cols = new Map<number, number[]>();
    let d = 0;
    while (q.length) {
      const g: number[] = [];
      for (let i = q.length; i > 0; i--) {
        const [x, c] = q.shift()!;
        visited.add(x);
        if (x.l) q.push([x.l, c - 1]);
        if (x.r) q.push([x.r, c + 1]);
        work.splice(0, work.length, ...q.map(([v]) => v.v));
        if (m === "Zigzag" && d % 2) g.unshift(x.v);
        else g.push(x.v);
        cols.set(c, [...(cols.get(c) ?? []), x.v]);
        snap(
          x,
          "dequeue, enqueue children",
          "Level " + d + " · column " + c + " · group " + g.join(" "),
          "visits",
          "Queue",
        );
      }
      out.push(...g);
      snap(null, "emit group", "Finish level " + d++, "levels", "Queue");
    }
    if (m === "Vertical")
      finish(
        [...cols.keys()]
          .sort((a, b) => a - b)
          .map((c) => cols.get(c)!.join(" "))
          .join(" / "),
      );
  } else if (m.startsWith("Morris")) {
    const next = (n: N): T => n.r ?? threads.get(n) ?? null;
    let x: T = root;
    while (x) {
      if (!x.l) {
        visited.add(x);
        out.push(x.v);
        snap(x, "emit, follow right", "No left branch");
        x = next(x);
        continue;
      }
      let p: N = x.l;
      while (p.r) {
        p = p.r;
        snap(p, "predecessor = predecessor.right", "Find thread endpoint");
      }
      if (!threads.has(p)) {
        threads.set(p, x);
        if (m.endsWith("preorder")) {
          out.push(x.v);
          visited.add(x);
        }
        snap(x, "thread predecessor to current", "Dashed line returns from " + p.v);
        x = x.l;
      } else {
        threads.delete(p);
        if (m.endsWith("inorder")) {
          out.push(x.v);
          visited.add(x);
        }
        snap(x, "remove thread", "Restore predecessor link");
        x = next(x);
      }
    }
  } else if (m === "LCA") {
    const pair = numbers(targets ?? "");
    if (pair.length !== 2 || pair.some((v) => all.filter((n) => n.v === v).length !== 1))
      throw Error("Specify two uniquely occurring keys after /.");
    function chain(x: N) {
      let n: T = x;
      const path: N[] = [];
      while (n) {
        path.unshift(n);
        n = parents.get(n) ?? null;
      }
      return path;
    }
    const [a, b] = pair.map((v) => chain(all.find((x) => x.v === v)!));
    let common = root;
    for (const [i, n] of a!.entries()) {
      if (b![i] !== n) break;
      common = n;
      visited.add(n);
      snap(n, "advance while paths agree", "Common ancestor " + n.v);
    }
    finish(common.v, common);
  } else {
    let best = -Infinity,
      leaves = 0,
      valid = true;
    function visit(x: T, lo = -Infinity, hi = Infinity): number {
      if (!x) return m === "Max path sum" ? 0 : -1;
      work.push(x.v);
      snap(x, "enter node", "Descend to " + x.v, "calls");
      const emit = () => {
        visited.add(x);
        out.push(x.v);
        snap(x, "emit node", "Visit " + x.v, "visits");
      };
      if (m === "Validate BST") {
        valid = valid && lo < x.v && x.v < hi;
        snap(x, "check lo < key < hi", lo + " < " + x.v + " < " + hi);
      }
      if (m === "Preorder") emit();
      const l = visit(x.l, lo, x.v);
      if (m === "Inorder") emit();
      const r = visit(x.r, x.v, hi);
      if (m === "Postorder") emit();
      visited.add(x);
      if (!x.l && !x.r) leaves++;
      let result = 1 + Math.max(l, r);
      if (m === "Max path sum") {
        best = Math.max(best, x.v + l + r);
        result = Math.max(0, x.v + Math.max(l, r));
      }
      if (m === "Diameter") best = Math.max(best, l + r + 2);
      if (m === "Invert") [x.l, x.r] = [x.r, x.l];
      work.pop();
      snap(
        x,
        m === "Invert"
          ? "swap children"
          : m === "Diameter"
            ? "best = max(best, L+R+2)"
            : m === "Max path sum"
              ? "best = max(best, key+L+R)"
              : "return from node",
        Number.isFinite(best)
          ? "Best so far " + best + " · return " + result
          : m === "Count leaves"
            ? "Leaves " + leaves
            : "Return from " + x.v + " · height " + result,
      );
      return result;
    }
    const h = visit(root);
    if (Number.isFinite(best)) finish(best);
    if (m === "Height") finish(h);
    if (m === "Count leaves") finish(leaves);
    if (m === "Validate BST") finish(valid ? "Valid" : "Invalid");
  }
  return frames;
}

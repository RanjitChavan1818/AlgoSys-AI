export const labs: Record<string, [string, string, string?]> = {
  index: ["Character codes", "Café😊"],
  prefix: ["Longest common prefix", "flower flow flight"],
  walk: ["Traversal", "AlgoSys"],
  slice: ["Half-open slice", "planet"],
  reverse: ["Reversal", "stressed"],
  concat: ["Concatenation", "Algo", "Sys"],
  edit: ["Buffer vs immutable value", "cat", "b"],
  pal: ["Palindrome", "radar"],
  anagram: ["Anagram balance", "listen", "silent"],
  freq: ["Frequency map", "banana"],
  subs: ["All substrings", "code"],
  fixed: ["Fixed window", "cbaebabacd", "abc"],
  variable: ["Minimum cover", "ADOBECODEBANC", "ABC"],
  unique: ["Longest distinct window", "abba"],
  naive: ["Direct matching", "ababa", "aba"],
  lps: ["LPS construction", "ababaca"],
  kmp: ["KMP shifts", "ababaca", "abaca"],
  hash: ["Rolling hash", "banana", "ana"],
  z: ["Z construction", "aabcaabxaaaz"],
  center: ["Center expansion", "cbbd"],
  trie: ["Prefix search", "cat car cart dog", "ca"],
  dp: ["LCS table", "abcde", "ace"],
};
type Frame = {
  cells: string[];
  hot: number[];
  operation: string;
  detail: string;
  patternIndex: number | undefined;
  table: number[][] | undefined;
};
export function stringSteps(mode: string, text: string, pattern = "", start = 1, end = 4) {
  const a = Array.from(text),
    p = Array.from(pattern),
    n = a.length,
    m = p.length;
  const frames: Frame[] = [];
  const push = (
    operation: string,
    hot: number[] = [],
    detail = "",
    patternIndex?: number,
    table?: number[][],
  ) => {
    frames.push({
      cells: [...a],
      hot,
      operation,
      detail,
      patternIndex,
      table: table?.map((row) => [...row]),
    });
  };
  const span = (l: number, r: number) =>
    Array.from({ length: Math.max(0, r - l) }, (_, i) => l + i);
  const cut = (l: number, r: number) => a.slice(l, r).join("");
  const d = new Map<string, number>();
  const get = (c: string) => d.get(c) ?? 0;
  function bump(c: string, v: number) {
    d.set(c, get(c) + v);
  }
  const counts = () => Array.from(d, ([c, v]) => JSON.stringify(c) + " × " + v).join(" · ");
  const hits: number[] = [];
  if (!n && mode !== "dp" && mode !== "concat" && mode !== "anagram" && mode !== "trie") {
    push(
      "Empty text",
      [],
      ["kmp", "naive", "hash"].includes(mode) && !m ? "Matches at 0" : "No characters to scan",
    );
    return frames;
  }
  if (!m && ["fixed", "variable", "edit", "naive", "kmp", "hash"].includes(mode)) {
    push(
      "Empty pattern",
      [],
      ["naive", "kmp", "hash"].includes(mode)
        ? "Matches at " + span(0, n + 1).join(", ")
        : "Enter at least one character",
    );
    return frames;
  }
  switch (mode) {
    case "prefix": {
      const words: number[][] = [];
      a.forEach((ch, i) => {
        if (/\s/.test(ch)) return;
        if (!i || /\s/.test(a[i - 1]!)) words.push([]);
        words.at(-1)!.push(i);
      });
      let prefix = "";
      if (!words.length) {
        push("Enter at least one word");
        break;
      }
      for (let i = 0; ; i++) {
        const column = words.flatMap((word) => word.slice(i, i + 1));
        if (column.length < words.length) {
          push("A word ended", [], "Common prefix · " + (prefix || "empty"));
          break;
        }
        const ch = a[column[0]!]!;
        if (column.some((pos) => a[pos] !== ch)) {
          push("Mismatch at column " + i, column, "Common prefix · " + (prefix || "empty"));
          break;
        }
        prefix += ch;
        push("Column " + i + " matches", column, "Prefix · " + prefix);
      }
      break;
    }
    case "index":
    case "walk":
    case "freq":
      a.forEach((c, i) => {
        bump(c, 1);
        push(
          "Read position " + i,
          [i],
          mode === "index"
            ? "Python negative index " +
                (i - n) +
                " · U+" +
                c.codePointAt(0)!.toString(16).toUpperCase().padStart(4, "0") +
                " · decimal " +
                c.codePointAt(0)
            : mode === "freq"
              ? counts()
              : "Visited " + cut(0, i + 1),
        );
      });
      break;
    case "slice": {
      const l = Math.min(n, Math.max(0, start)),
        r = Math.min(n, Math.max(0, end));
      push("Start at " + l + " and stop before " + r, span(l, r), "Empty result");
      for (let i = l; i < r; i++) push("Copy index " + i, [i], cut(l, i + 1));
      break;
    }
    case "reverse":
      push("Start with the original buffer");
      for (let l = 0, r = n - 1; l < r; l++, r--) {
        [a[l], a[r]] = [a[r]!, a[l]!];
        push("Swap positions " + l + " and " + r, [l, r], a.join(""));
      }
      break;
    case "concat":
      push("Start with the left operand");
      p.forEach((c, i) => {
        a.push(c);
        push("Append " + c, [n + i], a.join(""), i);
      });
      break;
    case "edit":
      push("Two names share the original value", [0], "Alias → " + text);
      a[0] = p[0]!;
      push("Write into a shared buffer", [0], "Buffer and alias → " + a.join(""), 0);
      push(
        "Instead build a new string",
        [0],
        "New → " + a.join("") + " · original alias → " + text,
        0,
      );
      break;
    case "pal": {
      let ok = true;
      for (let l = 0, r = n - 1; l <= r; l++, r--) {
        ok = a[l] === a[r];
        push("Compare " + l + " with " + r, [l, r], ok ? "Equal" : "Mismatch");
        if (!ok) break;
      }
      push("Result", [], ok ? "Palindrome" : "Not a palindrome");
      break;
    }
    case "anagram":
      a.forEach((c, i) => {
        bump(c, 1);
        push("Add " + c, [i], counts());
      });
      p.forEach((c, i) => {
        bump(c, -1);
        push("Subtract " + c, [], counts(), i);
      });
      push(
        "Inspect all balances",
        [],
        Array.from(d.values()).every((x) => x === 0) ? "Anagrams" : "Different frequencies",
      );
      break;
    case "subs": {
      let total = 0;
      for (let i = 0; i < n; i++)
        for (let j = i + 1; j <= n; j++)
          push("Interval [" + i + ", " + j + ")", span(i, j), cut(i, j) + " · count " + ++total);
      break;
    }
    case "fixed":
    case "variable": {
      p.forEach((c) => bump(c, 1));
      let left = 0,
        missing = m,
        best = "";
      const take = () => {
        const c = a[left++]!;
        bump(c, 1);
        if (get(c) > 0) missing++;
      };
      a.forEach((c, r) => {
        if (get(c) > 0) missing--;
        bump(c, -1);
        if (mode === "fixed" && r - left + 1 > m) take();
        if (mode === "fixed" && !missing) hits.push(left);
        push(
          "Include position " + r,
          span(left, r + 1),
          "Remaining balance · " + counts() + " · missing " + missing,
        );
        while (mode === "variable" && !missing) {
          if (!best || Array.from(best).length > r - left + 1) best = cut(left, r + 1);
          push("Cover found, release index " + left, span(left, r + 1), "Best · " + best);
          take();
          push(
            "Left advances to " + left,
            span(left, r + 1),
            "Missing " + missing + " · " + counts(),
          );
        }
      });
      if (mode === "variable") push("Shortest cover", [], best || "No cover");
      break;
    }
    case "unique": {
      let l = 0,
        best = 0;
      a.forEach((c, r) => {
        const next = get(c);
        l = Math.max(l, next);
        d.set(c, r + 1);
        best = Math.max(best, r - l + 1);
        push(
          "Last " + c + " at " + (next ? next - 1 : "no earlier index") + " · left " + l,
          span(l, r + 1),
          "Best length " + best,
        );
      });
      break;
    }
    case "naive":
      for (let i = 0; i <= n - m; i++) {
        let j = 0;
        while (j < m) {
          const ok = a[i + j] === p[j];
          push(
            "Align at " + i + " · " + (ok ? "match" : "shift one"),
            [i + j],
            "Compare pattern index " + j,
            j,
          );
          if (!ok) break;
          j++;
        }
        if (j === m) hits.push(i);
      }
      break;
    case "lps":
    case "kmp": {
      const w = mode === "lps" ? a : p,
        b = Array<number>(w.length).fill(0);
      let j = 0;
      if (mode === "lps") push("First proper border is empty", [0], "LPS · 0");
      for (let i = 1; i < w.length; i++) {
        while (j && w[i] !== w[j]) {
          const prev = j;
          j = b[j - 1]!;
          if (mode === "lps")
            push("Retry border " + j, [i, prev], "LPS · " + b.slice(0, i).join(" "));
        }
        const k = j;
        if (w[i] === w[j]) j++;
        b[i] = j;
        if (mode === "lps")
          push(
            "Border length through " + i + " is " + j,
            [i, k],
            "LPS · " + b.slice(0, i + 1).join(" "),
          );
      }
      if (mode === "lps") break;
      j = 0;
      const info = "LPS · " + b.join(" ");
      a.forEach((c, i) => {
        while (j && c !== p[j]) {
          j = b[j - 1]!;
          push(
            "Fallback without consuming index " + i,
            [i],
            info + " · shift start to " + (i - j),
            j,
          );
        }
        const old = j;
        if (c === p[j]) j++;
        push("Compare at " + i, [i], info + " · matched " + j, old);
        if (j === m) {
          hits.push(i - m + 1);
          j = b[m - 1]!;
          push("Keep border " + j, span(i - m + 1, i + 1), "Match at " + (i - m + 1), j);
        }
      });
      break;
    }
    case "hash": {
      const mod = (x: number) => ((x % 101) + 101) % 101;
      let h = 0,
        t = 0,
        power = 1;
      p.forEach((c, i) => {
        t = mod(t * 31 + c.codePointAt(0)!);
        if (i) power = mod(power * 31);
      });
      a.forEach((c, i) => {
        if (i >= m) h = mod(h - a[i - m]!.codePointAt(0)! * power);
        h = mod(h * 31 + c.codePointAt(0)!);
        const l = i - m + 1;
        if (l < 0) return;
        const match = t === h && cut(l, i + 1) === pattern;
        if (match) hits.push(l);
        push(
          l ? "Remove outgoing digit, multiply by 31 and append" : "Hash first window modulo 101",
          span(l, i + 1),
          "Hash " +
            h +
            " · target " +
            t +
            (h === t ? (match ? " · verified" : " · collision") : " · skip"),
        );
      });
      break;
    }
    case "z": {
      let l = 0,
        r = 0;
      const z = Array<number>(n).fill(0);
      push("Use zero for Z[0]", [0], "Z · 0");
      for (let i = 1; i < n; i++) {
        let k = i < r ? Math.min(r - i, z[i - l]!) : 0;
        while (i + k < n && a[k] === a[i + k]) {
          push("Extend prefix by one", [k, i + k], "Length " + (k + 1));
          k++;
        }
        z[i] = k;
        if (i + k > r) {
          l = i;
          r = i + k;
        }
        push("Box [" + l + ", " + r + ")", [i], "Z · " + z.slice(0, i + 1).join(" "));
      }
      break;
    }
    case "center": {
      let best = "",
        length = 0,
        total = 0;
      for (let i = 0; i < n; i++)
        for (const j of [i, i + 1]) {
          for (let l = i, r = j; l >= 0 && r < n; l--, r++) {
            if (a[l] !== a[r]) {
              push("Stop at unequal endpoints", [l, r], "Best · " + best);
              break;
            }
            if (r - l + 1 > length) {
              length = r - l + 1;
              best = cut(l, r + 1);
            }
            push(
              "Expand around " + (i + j) / 2,
              span(l, r + 1),
              "Best · " + best + " · spans " + ++total,
            );
          }
        }
      push("Longest palindrome", [], best);
      break;
    }
    case "trie": {
      type Node = { edges: Map<string, Node>; words: string[] };
      const root: Node = { edges: new Map(), words: [] };
      text
        .split(/\s+/)
        .filter(Boolean)
        .forEach((word) => {
          let node = root;
          node.words.push(word);
          for (const c of word) {
            if (!node.edges.has(c)) node.edges.set(c, { edges: new Map(), words: [] });
            node = node.edges.get(c)!;
            node.words.push(word);
          }
        });
      let node: Node | undefined = root;
      push("Start at the root", [], root.words.join(" · "));
      for (let i = 0; i < m; i++) {
        node = node.edges.get(p[i]!);
        const prefix = p.slice(0, i + 1).join("");
        push(
          "Follow " + prefix,
          a.flatMap((_, j) =>
            (j === 0 || /\s/.test(a[j - 1]!)) && cut(j, j + i + 1) === prefix ? [j + i] : [],
          ),
          node ? node.words.join(" · ") : "Missing edge",
          i,
        );
        if (!node) break;
      }
      break;
    }
    case "dp": {
      const table = Array.from({ length: n + 1 }, () => Array<number>(m + 1).fill(0));
      push("Initialize empty prefixes", [], "LCS length 0", undefined, table);
      for (let i = 1; i <= n; i++)
        for (let j = 1; j <= m; j++) {
          const equal = a[i - 1] === p[j - 1];
          const v = equal
            ? 1 + table[i - 1]![j - 1]!
            : Math.max(table[i - 1]![j]!, table[i]![j - 1]!);
          table[i]![j] = v;
          push(
            equal ? "Match · diagonal plus one" : "Mismatch · larger of top and left",
            [i - 1],
            "D[" + i + ", " + j + "] = " + v,
            j - 1,
            table,
          );
        }
      break;
    }
  }
  if (["naive", "fixed", "kmp", "hash"].includes(mode))
    push("Matching starts", [], hits.length ? hits.join(", ") : "No matches");
  return frames;
}

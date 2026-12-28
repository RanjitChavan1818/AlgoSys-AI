export const operations = {
  create: "Build nodes",
  memory: "Array vs nodes",
  walk: "Forward traversal",
  back: "Backward traversal",
  insert: "Insert at index",
  remove: "Delete at index",
  search: "Find first value",
  update: "Update at index",
  reverse: "Reverse links",
  recursive: "Recursive reversal",
  josephus: "Josephus",
  round: "Round robin",
  middle: "Middle node",
  nth: "Nth from end",
  cycle: "Floyd · detect, locate and repair",
  groups: "Reverse complete groups",
  merge: "Merge sorted chains",
  intersect: "Shared tail intersection",
  palindrome: "Palindrome",
  sort: "Merge sort",
};
export type Op = keyof typeof operations;
export const layouts = {
  single: "Singly",
  double: "Doubly",
  ring: "Circular singly",
  both: "Circular doubly",
};
export type Layout = keyof typeof layouts;
export type Settings = {
  op: Op;
  layout: Layout;
  text: string;
  other: string;
  pos: number;
  value: number;
  k: number;
};
export function defaults(op: Op, layout: Layout = "single"): Settings {
  if (op === "back" && layout !== "both") layout = "double";
  if (op === "round" || op === "josephus") layout = "ring";
  if (["middle", "nth", "cycle", "groups", "merge", "intersect", "palindrome", "sort"].includes(op))
    layout = "single";
  return {
    op,
    layout,
    text: op === "merge" ? "1 4 7" : op === "palindrome" ? "1 3 5 3 1" : "4 2 7 2 9",
    other: "2 3 6",
    pos: 1,
    k: 2,
    value: 7,
  };
}
export const instructions: Record<Op, string[]> = {
  create: [
    "head = tail = null",
    "allocate node",
    "link after tail or set head",
    "move tail and close endpoints",
  ],
  memory: ["read contiguous array slots", "follow stored references"],
  walk: ["p = head", "visit p, advance through next", "stop at null or after one lap"],
  back: ["p = tail", "visit p, advance through prev", "stop at null or after one lap"],
  insert: [
    "locate neighbors",
    "allocate node",
    "wire new node to neighbors",
    "link neighbors back to node",
    "repair head, tail and ring",
  ],
  remove: [
    "locate victim and neighbors",
    "bypass victim forward",
    "repair backward link and endpoints",
    "detach victim",
  ],
  update: ["locate node", "write data only"],
  search: ["p = head", "compare and advance", "return first index or −1"],
  reverse: [
    "previous = null, current = head",
    "save following = current.next",
    "reverse current links",
    "advance previous and current",
    "exchange endpoints and close",
  ],
  recursive: [
    "turn(node, remaining)",
    "save successor, recurse on suffix",
    "return from the deeper call",
    "attach node behind successor",
    "repair endpoints",
  ],
  josephus: [
    "count from head",
    "advance k−1 links",
    "bypass counted node",
    "resume at its successor",
  ],
  round: ["current = head", "grant one turn", "advance circularly"],
  middle: ["slow = fast = head", "advance slow once and fast twice", "return slow"],
  nth: [
    "lead = follow = head",
    "advance lead n times",
    "move both until lead is null",
    "return follow",
  ],
  cycle: [
    "connect tail to entry if requested",
    "slow = slow.next, fast = fast.next.next",
    "walk one cycle to count length",
    "reset one pointer, advance both by one",
    "find the cycle predecessor",
    "cut only its closing edge",
  ],
  groups: [
    "check k nodes remain",
    "save next, reverse one link",
    "join group to prefix and suffix",
    "leave any short suffix intact",
  ],
  merge: [
    "compare the two heads",
    "detach smaller head",
    "append to output tail",
    "return merged chain",
  ],
  intersect: [
    "join B to A at chosen index",
    "advance both, switch heads at null",
    "stop on identical references",
  ],
  palindrome: [
    "start at the head",
    "push first half onto stack",
    "skip odd middle",
    "compare second half with popped values",
    "return result",
  ],
  sort: [
    "split at slow pointer",
    "sort disjoint halves",
    "compare run heads",
    "relink smaller node",
    "return sorted run",
  ],
};
export type Ref = number | null;
type Cell = { id: number; value: number; next: Ref; prev: Ref; live: boolean };
type Pointers = Record<string, Ref>;
export type ListFrame = {
  nodes: Cell[];
  pointers: Pointers;
  line: number;
  message: string;
  output: number[];
  double: boolean;
};
export function parseValues(s: string) {
  const values = s.trim()
    ? s
        .trim()
        .split(/[\s,]+/)
        .map(Number)
    : [];
  if (values.length > 12 || values.some((v) => !Number.isInteger(v) || Math.abs(v) > 999))
    throw Error("Enter up to 12 integers from −999 to 999 per list.");
  return values;
}
export function listTrace({ op, layout, text, other, pos, value, k }: Settings) {
  const a = parseValues(text),
    n = a.length;
  const double = layout === "double" || layout === "both",
    ring = layout === "ring" || layout === "both";
  const nodes: Cell[] = [],
    frames: ListFrame[] = [],
    output: number[] = [];
  let head: Ref = null,
    tail: Ref = null;
  const at = (i: number) => nodes[i]!;
  const next = (p: Ref): Ref => (p === null ? null : at(p).next);
  const alloc = (v: number) => {
    const id = nodes.length;
    nodes.push({ id, value: v, next: null, prev: null, live: true });
    return id;
  };
  function push(line: number, message: string, extras: Pointers = {}) {
    frames.push({
      line,
      message,
      pointers: { head, tail, ...extras },
      nodes: nodes.map((v) => ({ ...v })),
      output: [...output],
      double,
    });
  }
  function close() {
    if (tail !== null) at(tail).next = ring ? head : null;
    if (double && head !== null) at(head).prev = ring ? tail : null;
  }
  function append(v: number, animate = false) {
    const id = alloc(v);
    if (animate) push(1, "Allocate N" + id + " with value " + v, { new: id });
    if (tail !== null) at(tail).next = id;
    else head = id;
    if (double) at(id).prev = tail;
    if (animate) push(2, "Connect the previous tail to the new node", { new: id });
    tail = id;
    close();
    if (animate) push(3, "Update tail and restore endpoint links");
  }
  if (["update", "remove", "insert", "cycle", "intersect"].includes(op)) {
    const optional = op === "cycle" || op === "intersect";
    if (!Number.isInteger(pos) || pos < (optional ? -1 : 0) || pos >= (op === "insert" ? n + 1 : n))
      throw Error(
        optional
          ? "Use −1 for no link or an existing node index."
          : op === "insert"
            ? "Use a position from 0 through " + n + "."
            : "Choose an existing node index.",
      );
  }
  if (
    ["insert", "search", "update"].includes(op) &&
    (!Number.isInteger(value) || Math.abs(value) > 999)
  )
    throw Error("Use an integer value from −999 to 999.");
  if (
    ["nth", "groups", "round", "josephus"].includes(op) &&
    (!Number.isInteger(k) || k < 1 || k > 30 || (op === "nth" && k > n))
  )
    throw Error(
      op === "nth" ? "Choose n between 1 and the list length." : "Choose a step from 1 through 30.",
    );
  if (op === "create") push(0, "Start with two null endpoints");
  a.forEach((v) => append(v, op === "create"));
  if (op === "create") return frames;
  push(0, n ? "Initial links · node identity stays fixed" : "Empty list · both endpoints are null");
  function locate(i: number) {
    let p: Ref = head,
      prev: Ref = null;
    for (let j = 0; j < i && p !== null; j++) {
      push(0, "Follow next from position " + j, { previous: prev, current: p, next: next(p) });
      prev = p;
      p = next(p);
    }
    return { left: prev, right: i === n ? null : p };
  }
  function unlink(v: number, l: Ref, r: Ref, game = false) {
    if (l !== null) at(l).next = r;
    else head = r;
    if (!game)
      push(1, "Bypass N" + v + " on the forward path", { previous: l, current: v, next: r });
    if (r === null) tail = l;
    else if (double) at(r).prev = l;
    close();
    if (!game)
      push(2, "Restore endpoint and predecessor links", { previous: l, current: v, next: r });
    at(v).live = false;
    at(v).prev = null;
    at(v).next = null;
    push(game ? 2 : 3, "Remove N" + v, { current: r ?? head });
  }
  switch (op) {
    case "walk":
    case "back":
    case "memory":
    case "search": {
      let p: Ref = op === "back" ? tail : head;
      for (let i = 0; i < n && p !== null; i++) {
        const c: Cell = at(p);
        const q: Ref = op === "back" ? c.prev : c.next;
        if (op !== "search") output.push(c.value);
        push(1, "Visit N" + p + " · value " + c.value, {
          current: p,
          next: c.next,
          previous: c.prev,
        });
        if (op === "search" && c.value === value) {
          push(2, "First match at position " + i, { current: p });
          return frames;
        }
        p = q;
      }
      push(
        op === "memory" ? 1 : 2,
        op === "search" ? "No match · return −1" : "Visited " + n + " nodes",
      );
      break;
    }
    case "insert": {
      const { left, right } = locate(pos),
        id = alloc(value);
      push(1, "New node starts detached", { new: id, previous: left, next: right });
      at(id).next = right;
      if (double) at(id).prev = left;
      push(2, "Preserve both sides before changing the old path", {
        new: id,
        previous: left,
        next: right,
      });
      if (left !== null) at(left).next = id;
      else head = id;
      if (right === null) tail = id;
      else if (double) at(right).prev = id;
      push(3, "Splice N" + id + " at position " + pos, { current: id });
      close();
      push(4, "Insertion complete", { current: id });
      break;
    }
    case "remove":
    case "update": {
      const { left, right } = locate(pos),
        id = right!;
      push(0, "Found index " + pos, { previous: left, current: id, next: next(id) });
      if (op === "remove") unlink(id, left, pos === n - 1 ? null : next(id));
      else {
        at(id).value = value;
        push(1, "Set data to " + value + " and keep all links", { current: id });
      }
      break;
    }
    case "reverse":
    case "recursive": {
      const start = head;
      if (op === "reverse") {
        let p: Ref = head,
          prev: Ref = null;
        for (let i = 0; i < n && p !== null; i++) {
          const q: Ref = next(p);
          push(1, "Save the successor", { previous: prev, current: p, next: q });
          at(p).next = prev;
          if (double) at(p).prev = q;
          push(2, "Redirect the link toward the reversed prefix", {
            previous: prev,
            current: p,
            next: q,
          });
          prev = p;
          p = q;
          push(3, "Advance one node", { previous: prev, current: i + 1 < n ? p : null });
        }
        head = prev;
      } else {
        function turn(p: Ref, left: number): Ref {
          if (!left || p === null) return null;
          const q = next(p);
          push(1, "Call depth " + (n - left + 1) + " · save next", { current: p, next: q });
          const first = turn(q, left - 1);
          push(2, "Unwind at N" + p, { current: p, next: q });
          if (first !== null) at(q!).next = p;
          at(p).next = null;
          if (double) at(p).prev = first === null ? null : q;
          push(3, "Reconnect the suffix to N" + p, { current: p });
          return first ?? p;
        }
        head = turn(head, n);
      }
      tail = start;
      close();
      push(4, "Head and tail exchanged");
      break;
    }
    case "round": {
      let p: Ref = head;
      for (let i = 0; i < k && p !== null; i++) {
        output.push(at(p).value);
        push(1, "Turn " + (i + 1), { current: p });
        p = next(p);
        push(2, "Move to next participant", { current: p });
      }
      break;
    }
    case "josephus": {
      let p: Ref = head,
        prev: Ref = tail;
      for (let size = n; size > 0 && p !== null; size--) {
        for (let t = 1; t < k; t++) {
          push(1, "Count " + t + " of " + k, { current: p, previous: prev });
          prev = p;
          p = next(p);
        }
        const victim: number = p!,
          q: Ref = size === 1 ? null : next(victim);
        output.push(at(victim).value);
        unlink(victim, victim === head ? null : prev, victim === tail ? null : q, true);
        p = q;
        if (p === head) prev = tail;
        push(3, size === 1 ? "All participants removed" : "Restart at successor", { current: p });
      }
      break;
    }
    case "middle":
    case "cycle": {
      if (op === "cycle" && tail !== null && pos >= 0) {
        at(tail).next = pos;
        push(0, "Close a cycle at N" + pos, { entry: pos });
      }
      let slow: Ref = head,
        fast: Ref = head,
        meet: Ref = null;
      while (fast !== null && next(fast) !== null) {
        slow = next(slow);
        fast = next(next(fast));
        push(1, "Slow moves one, fast moves two", { slow, fast });
        if (slow === fast) {
          meet = slow;
          break;
        }
      }
      if (op === "middle") {
        push(2, slow === null ? "No middle" : "Middle · " + at(slow).value, { slow });
        break;
      }
      if (meet === null) {
        push(1, "Fast reached null · no cycle");
        break;
      }
      let q = next(meet),
        length = 1;
      while (q !== meet) {
        push(2, "Count cycle links · " + length, { current: q, meet });
        length++;
        q = next(q);
      }
      slow = head;
      fast = meet;
      push(3, "Cycle length " + length + " · reset slow", { slow, fast });
      while (slow !== fast) {
        slow = next(slow);
        fast = next(fast);
        push(3, "Advance at equal speed", { slow, fast });
      }
      q = slow;
      while (next(q) !== slow) {
        push(4, "Find the last edge returning to entry", { entry: slow, current: q });
        q = next(q);
      }
      at(q!).next = null;
      tail = q;
      push(5, "Entry N" + slow + " · length " + length + " · ring opened", { entry: slow });
      break;
    }
    case "nth": {
      let lead: Ref = head,
        follow: Ref = head;
      for (let i = 0; i < k; i++) {
        lead = next(lead);
        push(1, "Open gap " + (i + 1), { lead, follow });
      }
      while (lead !== null) {
        lead = next(lead);
        follow = next(follow);
        push(2, "Maintain gap " + k, { lead, follow });
      }
      push(3, "Value from end · " + at(follow!).value, { follow });
      break;
    }
    case "groups": {
      let before: Ref = null,
        p: Ref = head;
      for (let remaining = n; remaining >= k; remaining -= k) {
        const last: Ref = p;
        let stop: Ref = p;
        for (let i = 0; i < k; i++) stop = next(stop);
        push(0, "A complete group of " + k + " remains", { current: p, stop });
        let prev: Ref = stop;
        while (p !== stop) {
          const q: Ref = next(p);
          at(p!).next = prev;
          push(1, "Reverse within the group", { previous: prev, current: p, next: q });
          prev = p;
          p = q;
        }
        if (before === null) head = prev;
        else at(before).next = prev;
        before = last;
        if (stop === null) tail = last;
        push(2, "Connect group to its neighbors", { current: prev });
      }
      push(3, "Preserve remaining nodes");
      break;
    }
    case "palindrome": {
      const half: number[] = [];
      let p: Ref = head;
      for (let i = 0; i < Math.floor(n / 2); i++) {
        half.push(at(p!).value);
        push(1, "Stack · " + half.join(" "), { current: p });
        p = next(p);
      }
      if (n % 2) {
        push(2, "Skip center", { current: p });
        p = next(p);
      }
      let ok = true;
      while (p !== null) {
        const v = half.pop();
        push(3, "Compare " + v + " with " + at(p).value, { current: p });
        if (v !== at(p).value) {
          ok = false;
          break;
        }
        p = next(p);
      }
      push(4, ok ? "Palindrome" : "Not a palindrome");
      break;
    }
    case "intersect":
    case "merge":
    case "sort": {
      let b: Ref = null,
        end: Ref = null;
      if (op !== "sort") {
        const otherValues = parseValues(other);
        if (
          op === "merge" &&
          [a, otherValues].some((row) => row.some((v, i) => i > 0 && row[i - 1]! > v))
        )
          throw Error("Both chains must be sorted ascending.");
        for (const v of otherValues) {
          const id = alloc(v);
          if (end === null) b = id;
          else at(end).next = id;
          end = id;
        }
      }
      if (op === "intersect") {
        const joint = pos < 0 ? null : pos;
        if (end === null) b = joint;
        else at(end).next = joint;
        let p: Ref = head,
          q: Ref = b;
        push(0, "B joins A only at the requested identity", { B: b, p, q });
        while (p !== q) {
          p = p === null ? b : next(p);
          q = q === null ? head : next(q);
          push(1, "Advance both or switch to the opposite head", { B: b, p, q });
        }
        push(2, p === null ? "No intersection" : "Intersection at N" + p, { B: b, p, q });
        break;
      }
      function merge(l: Ref, r: Ref): Ref {
        let first: Ref = null,
          last: Ref = null;
        while (l !== null || r !== null) {
          push(op === "sort" ? 2 : 0, "Choose the smaller live head", {
            left: l,
            right: r,
            out: first,
          });
          const takeLeft = r === null || (l !== null && at(l).value <= at(r).value);
          const id: number = (takeLeft ? l : r)!;
          if (takeLeft) l = next(l);
          else r = next(r);
          at(id).next = null;
          if (op === "merge")
            push(1, "Detach N" + id, { left: l, right: r, current: id, out: first });
          if (last === null) first = id;
          else at(last).next = id;
          last = id;
          push(op === "sort" ? 3 : 2, "Append N" + id, {
            left: l,
            right: r,
            out: first,
            current: last,
          });
        }
        return first;
      }
      function sort(p: Ref): Ref {
        if (p === null || next(p) === null) return p;
        let slow: Ref = p,
          fast = next(p);
        while (fast !== null && next(fast) !== null) {
          slow = next(slow);
          fast = next(next(fast));
          push(0, "Find the cut", { slow, fast });
        }
        const right = next(slow);
        at(slow!).next = null;
        push(1, "Cut into disjoint runs", { left: p, right });
        return merge(sort(p), sort(right));
      }
      head = op === "sort" ? sort(head) : merge(head, b);
      tail = head;
      while (next(tail) !== null) tail = next(tail);
      push(op === "sort" ? 4 : 3, "Return the ordered chain");
      break;
    }
  }
  return frames;
}

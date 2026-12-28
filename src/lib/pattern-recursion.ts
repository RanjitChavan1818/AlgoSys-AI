export type Row = { text: string; columns: number; padding: number };
export function patternRows(key: string, n: number): Row[] {
  if (!Number.isInteger(n) || n < 1 || n > (key === "continuous" ? 6 : 9)) return [];
  const mirror = key === "diamond" || key === "butterfly";
  const rows: Row[] = [];
  let value = 1;
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  for (let r = 1; r <= (mirror ? 2 * n - 1 : n); r++) {
    const h = Math.min(r, 2 * n - r);
    const padding =
      key === "inverse"
        ? r - 1
        : key === "diamond"
          ? n - h
          : ["pyramid", "tent", "mirror"].includes(key)
            ? n - r
            : 0;
    const columns =
      key === "butterfly"
        ? 2 * n
        : key === "border" || key === "square"
          ? n
          : key === "inverted"
            ? n - r + 1
            : key === "inverse"
              ? 2 * (n - r) + 1
              : key === "diamond"
                ? 2 * h - 1
                : ["pyramid", "mirror", "tent"].includes(key)
                  ? 2 * r - 1
                  : r;
    const cells: string[] = [];
    let choose = 1;
    for (let c = 1; c <= columns; c++) {
      switch (key) {
        case "square":
        case "right":
        case "inverted":
        case "pyramid":
        case "inverse":
        case "diamond":
          cells.push("*");
          break;
        case "border":
          cells.push(r === 1 || r === n || c === 1 || c === n ? "*" : " ");
          break;
        case "tent":
          cells.push(r === n || c === 1 || c === columns ? "*" : " ");
          break;
        case "butterfly":
          cells.push(c <= h || c > 2 * n - h ? "*" : " ");
          break;
        case "numbers":
          cells.push(String(c));
          break;
        case "repeat":
          cells.push(String(r));
          break;
        case "floyd":
          cells.push(String(value++));
          break;
        case "binary":
          cells.push(String((r + c + 1) % 2));
          break;
        case "letters":
          cells.push(alphabet[c - 1]!);
          break;
        case "same":
          cells.push(alphabet[r - 1]!);
          break;
        case "continuous":
          cells.push(alphabet[value++ - 1]!);
          break;
        case "mirror":
          cells.push(String(Math.min(c, 2 * r - c)));
          break;
        case "pascal":
          cells.push(String(choose));
          choose = (choose * (r - c)) / c;
          break;
        default:
          throw new Error("Unknown pattern");
      }
    }
    const separator = ["numbers", "repeat", "pascal", "floyd"].includes(key) ? " " : "";
    rows.push({ text: " ".repeat(padding) + cells.join(separator), columns, padding });
  }
  return rows;
}

export type Mode = "factorial" | "fib" | "sum" | "search";
export const limits = { factorial: 10, fib: 6, sum: 20, search: 16 };
type Frame = { id: number; label: string; waiting: string; parent: number | null };
type Event = {
  status: "Call" | "Base case" | "Return";
  value?: number;
  stack: Frame[];
  note: string;
  mid?: number;
};
export function traceCalls(mode: Mode, n: number, array: number[] = []): Event[] {
  if (!Number.isSafeInteger(n)) return [];
  if (mode === "search") {
    if (
      array.length > limits.search ||
      array.some((x, i) => !Number.isSafeInteger(x) || (i > 0 && x < array[i - 1]!))
    )
      return [];
  } else if (n < 0 || n > limits[mode]) return [];
  const stack: Frame[] = [];
  const events: Event[] = [];
  let id = 0;
  function visit(x: number, hi = 0): number {
    const search = mode === "search";
    const mid = search && x <= hi ? Math.floor((x + hi) / 2) : undefined;
    const label = search
      ? "find(" + x + ", " + hi + ")"
      : { factorial: "fact", sum: "total", fib: "fib", search: "find" }[mode] + "(" + x + ")";
    const frame: Frame = { id: id++, label, waiting: "", parent: stack.at(-1)?.id ?? null };
    stack.push(frame);
    const record = (status: Event["status"], note: string, value?: number) => {
      events.push({
        status,
        note,
        stack: stack.map((f) => ({ ...f })),
        ...(mid === undefined ? {} : { mid }),
        ...(value === undefined ? {} : { value }),
      });
    };
    record(
      "Call",
      search && mid !== undefined
        ? "Compare target " + n + " with a[" + mid + "] = " + array[mid] + "."
        : "Push " + label + " onto the stack.",
    );
    let value: number;
    if (search) {
      if (mid === undefined || array[mid] === n) {
        value = mid ?? -1;
        record(
          "Base case",
          mid === undefined ? "Empty interval. Return −1." : "Match found at index " + mid + ".",
          value,
        );
      } else {
        const left = n < array[mid]!;
        frame.waiting = left ? "Search left" : "Search right";
        value = left ? visit(x, mid - 1) : visit(mid + 1, hi);
      }
    } else if (x === 0 || (mode === "fib" && x === 1)) {
      value = mode === "factorial" ? 1 : x;
      record("Base case", label + " is known directly. No smaller call is needed.", value);
    } else if (mode === "fib") {
      frame.waiting = "Waiting for the first term";
      const left = visit(x - 1);
      frame.waiting = left + " + ?";
      const right = visit(x - 2);
      value = left + right;
      frame.waiting = left + " + " + right;
    } else {
      const symbol = mode === "sum" ? " + " : " × ";
      frame.waiting = x + symbol + "?";
      const child = visit(x - 1);
      value = mode === "sum" ? x + child : x * child;
      frame.waiting = x + symbol + child;
    }
    record(
      "Return",
      label +
        " returns " +
        value +
        (stack.length === 1
          ? ". Remove this final frame to finish."
          : ". Pop this frame and resume " + stack.at(-2)!.label + "."),
      value,
    );
    stack.pop();
    return value;
  }
  if (mode === "search") visit(0, array.length - 1);
  else visit(n);
  return events;
}

export function workshopSteps(key: string, a: number[], value: number, end: number) {
  const rows: { active: number[]; message: string; values: number[] }[] = [];
  function push(active: number[], message: string, values = a) {
    rows.push({ active, message, values: [...values] });
  }
  if (key === "pair") {
    let brute = 0,
      fast = 0,
      found = false;
    outer: for (let i = 0; i < a.length; i++)
      for (let j = i + 1; j < a.length; j++) {
        brute++;
        if (a[i]! + a[j]! === value) break outer;
      }
    let l = 0,
      r = a.length - 1;
    while (l < r) {
      const s = a[l]! + a[r]!;
      fast++;
      push(
        [l, r],
        a[l]! +
          " + " +
          a[r]! +
          " = " +
          s +
          " · " +
          (s === value
            ? "Match"
            : s < value
              ? "Too small → move left index right"
              : "Too large → move right index left"),
      );
      if (s === value) {
        found = true;
        break;
      }
      if (s < value) l++;
      else r--;
    }
    push(
      found ? [l, r] : [],
      (found ? "Match" : "No pair") +
        " · Pair checks: brute force " +
        brute +
        " / two pointers " +
        fast,
    );
  } else if (key === "window") {
    let sum = 0,
      best = -Infinity;
    a.forEach((x, i) => {
      const start = Math.max(0, i - value + 1);
      sum += x - (i >= value ? a[i - value]! : 0);
      if (i + 1 >= value) best = Math.max(sum, best);
      push(
        Array.from({ length: i - start + 1 }, (_, j) => start + j),
        (i >= value ? "Remove " + a[i - value]! + " · " : "") +
          "Add " +
          x +
          " · sum " +
          sum +
          (best === -Infinity ? " · filling" : " · best " + best),
      );
    });
  } else if (key === "prefix") {
    const p = [0];
    a.forEach((x, i) => {
      p.push(p[i]! + x);
      push([i], "Prefixes: " + p.join(" → "));
    });
    push(
      a.map((_, i) => i).slice(value, end),
      "[" + value + ", " + end + ") → " + p[end]! + " − " + p[value]! + " = " + (p[end]! - p[value]!),
    );
  } else if (key === "loop") {
    const indices = Array.from({ length: value }, (_, i) => i + 1);
    let sum = 0;
    for (const i of indices) {
      const before = sum;
      sum += i;
      push(
        [i - 1],
        "i = " +
          i +
          " · correct sum " +
          before +
          " + " +
          i +
          " = " +
          sum +
          " · faulty sum " +
          (i === value ? before + " (stopped before " + i + ")" : sum),
        indices,
      );
    }
  }
  return rows;
}

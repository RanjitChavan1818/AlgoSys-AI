import { expect, it } from "vitest";
import { euclid, sieve, binaryPower, bitSteps, popcount } from "@/lib/math-steps";

it("ends Euclid at the largest shared divisor, including b = 0", () => {
  for (let a = 1; a <= 35; a++)
    for (let b = 0; b <= 30; b++) {
      let d = a;
      while (a % d || b % d) d--;
      expect(euclid(a, b).at(-1)?.result).toBe("GCD = " + d);
    }
});
it("crosses out precisely the composites up to each limit", () => {
  for (let n = 2; n <= 80; n++) {
    const crossed = sieve(n).at(-1)?.crossed;
    for (let i = 2; i <= n; i++) {
      let prime = true;
      for (let d = 2; d < i; d++) if (i % d === 0) prime = false;
      expect(crossed?.includes(i)).toBe(!prime);
    }
  }
});
it("computes powers including zero and negative bases", () => {
  for (const a of [-999, -1, 0, 3, 999])
    for (const e of [0, 1, 13, 99, 999])
      for (const m of [1, 2, 17, 999]) {
        let r = 1 % m;
        for (let i = 0; i < e; i++) r = (((r * a) % m) + m) % m;
        expect(binaryPower(a, e, m).at(-1)?.result).toBe("Residue = " + r);
      }
});
it("removes exactly one set bit each step for every byte", () => {
  for (let i = 0; i < 256; i++) {
    const steps = popcount(i);
    expect(steps.length - 1).toBe(i.toString(2).replaceAll("0", "").length);
    for (const s of steps.slice(0, -1)) {
      const x = s.bits![0]![1];
      const next = s.bits![2]![1];
      expect((x - next).toString(2)).toMatch(/^10*$/);
    }
  }
});
it("shows each low bit and truncates shifts to eight bits", () => {
  for (const [op, out] of [
    ["AND", 2],
    ["OR", 14],
    ["XOR", 12],
    ["NOT", 245],
    ["Left shift", 128],
    ["Right shift", 0],
  ] as const) {
    const frames = bitSteps(10, 6, op);
    expect(frames).toHaveLength(8);
    frames.forEach((f, i) => expect(f.bits!.at(-1)![1]).toBe(out % 2 ** (i + 1)));
  }
});

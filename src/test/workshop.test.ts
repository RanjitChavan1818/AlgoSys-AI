import { expect, it } from "vitest";
import { workshopSteps } from "@/lib/workshop";

it("agrees with exhaustive distinct pairs, including duplicates", () => {
  for (const a of [[3], [-2, 0, 3], [3, 3], [1, 2, 3, 7]]) {
    for (let t = -5; t <= 15; t++) {
      const found = a.some((x, i) => a.slice(i + 1).includes(t - x));
      expect(workshopSteps("pair", a, t, 0).at(-1)?.message.startsWith("Match")).toBe(found);
    }
  }
});
it("tracks negative windows, half-open sums and the missed final term", () => {
  expect(workshopSteps("window", [-4, -1, -3], 2, 0).at(-1)?.message).toContain("best -4");
  expect(workshopSteps("prefix", [4, -2, 5, 3], 1, 3).at(-1)?.message).toContain("= 3");
  expect(workshopSteps("loop", [], 4, 0).at(-1)?.message).toContain("= 10 · faulty sum 6");
});

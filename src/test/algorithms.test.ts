import { describe, expect, it } from "vitest";
import { binarySteps, bubbleSteps, insertionSteps, linearSteps, parseArray, selectionSteps } from "@/lib/algorithms";
const input = [5, 1, 4, 2, 8, 3];
const sorted = [1, 2, 3, 4, 5, 8];
describe("visualizer step generators", () => {
  it("bubble sort ends sorted", () => expect(bubbleSteps(input).at(-1)?.array).toEqual(sorted));
  it("selection sort ends sorted", () => expect(selectionSteps(input).at(-1)?.array).toEqual(sorted));
  it("insertion sort ends sorted", () => expect(insertionSteps(input).at(-1)?.array).toEqual(sorted));
  it("linear search finds the index", () => expect(linearSteps(input, 4).at(-1)?.found).toBe(2));
  it("linear search reports missing", () => expect(linearSteps(input, 7).at(-1)?.found).toBe(-1));
  it("binary search finds index in sorted array", () => expect(binarySteps(input, 8).at(-1)?.found).toBe(5));
  it("does not mutate the input", () => { const a = [3, 2, 1]; bubbleSteps(a); expect(a).toEqual([3, 2, 1]); });
  it("parses manual input and rejects bad values", () => {
    expect(parseArray("4, 2 9")).toEqual([4, 2, 9]);
    expect(parseArray("4, x")).toBeNull();
  });
});

import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { labs, stringSteps } from "@/lib/string-lab";
import { StringLab } from "@/components/course/StringLab";

const last = (mode: string, text: string, p = "") => stringSteps(mode, text, p).at(-1)!;
describe("String algorithms", () => {
  it.each(Object.keys(labs))("%s produces bounded frames even on empty input", (mode) => {
    const [, s, p] = labs[mode]!;
    for (const seq of [
      stringSteps(mode, s, p),
      stringSteps(mode, "", ""),
      stringSteps(mode, "a", "aaa"),
    ]) {
      expect(seq.length).toBeGreaterThan(0);
      for (const f of seq) expect(f.hot.every((i) => i >= 0 && i < f.cells.length)).toBe(true);
    }
  });
  it("agrees on overlapping matches and rejects hash collisions", () => {
    for (const mode of ["naive", "hash", "kmp"]) {
      expect(last(mode, "abababa", "aba").detail).toBe("0, 2, 4");
      expect(last(mode, "aaaa", "aa").detail).toBe("0, 1, 2");
      expect(last(mode, "a", "Æ").detail).toBe("No matches");
    }
    expect(stringSteps("hash", "a", "Æ")[0]!.detail).toContain("collision");
  });
  it("constructs prefix and suffix tables", () => {
    expect(last("prefix", "flower flow flight").detail).toBe("Common prefix · fl");
    expect(last("prefix", "  a  abc ").detail).toBe("Common prefix · a");
    expect(last("prefix", "one two").detail).toBe("Common prefix · empty");
    expect(last("z", "ababa").detail).toContain("0 0 3 0 1");
    expect(last("lps", "ababaca").detail).toContain("0 0 1 2 3 0 1");
    expect(last("dp", "abcde", "ace").table?.at(-1)?.at(-1)).toBe(3);
    expect(last("trie", "can car dog", "ca").detail).toBe("can · car");
  });
  it("handles multiplicities, repeated indices and even centers", () => {
    expect(last("fixed", "cbaebabacd", "abc").detail).toBe("0, 6");
    expect(last("variable", "ABAAC", "AAC").detail).toBe("AAC");
    expect(last("unique", "abba").detail).toContain("Best length 2");
    expect(last("center", "cbbd").detail).toBe("bb");
    expect(last("reverse", "a😊").cells).toEqual(["😊", "a"]);
  });
  it("resets playback after editing", () => {
    render(<StringLab mode="pal" />);
    fireEvent.click(screen.getByText("Next"));
    expect(screen.getByText(/Step 2 of/)).toBeTruthy();
    fireEvent.change(screen.getByLabelText("Text"), { target: { value: "ab" } });
    expect(screen.getByText("Mismatch")).toBeTruthy();
    fireEvent.click(screen.getByText("Play"));
    fireEvent.click(screen.getByText("Pause"));
    fireEvent.click(screen.getByText("Reset"));
    expect(screen.getByText(/Step 1 of/)).toBeTruthy();
  });
});

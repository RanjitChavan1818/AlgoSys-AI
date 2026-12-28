import type { Language } from "@/types/learning";
export const languageIds: Record<Language, number> = {
  python: 71,
  javascript: 63,
  java: 62,
  cpp: 54,
};
export const executionLimits = {
  cpu_time_limit: 2,
  wall_time_limit: 5,
  memory_limit: 128000,
  stack_limit: 64000,
  max_file_size: 64,
  max_processes_and_or_threads: 32,
  enable_network: false,
};
export const formats: Record<string, { input: string; output: string; samples: string[] }> = {
  "two-sum": {
    input: "Line 1: space-separated integers nums. Line 2: target.",
    output: "JSON array of two indices, in either order.",
    samples: ["2 7 11 15\n9", "3 2 4\n6"],
  },
  "max-subarray": {
    input: "One line of space-separated integers nums.",
    output: "The maximum subarray sum as an integer.",
    samples: ["-2 1 -3 4 -1 2 1 -5 4"],
  },
  "valid-anagram": {
    input: "Line 1: string s. Line 2: string t.",
    output: "true or false (lowercase).",
    samples: ["anagram\nnagaram", "rat\ncar"],
  },
  "longest-substring": {
    input: "One line containing string s; it may be empty.",
    output: "An integer length.",
    samples: ["abcabcbb"],
  },
  "binary-search": {
    input: "Line 1: sorted space-separated integers nums. Line 2: target.",
    output: "An integer index, or -1.",
    samples: ["-1 0 3 5 9 12\n9"],
  },
  "sort-colors": {
    input: "One line of space-separated integers containing only 0, 1, 2.",
    output: "A JSON array of sorted integers.",
    samples: ["2 0 2 1 1 0"],
  },
  "reverse-list": {
    input: "One line of space-separated list values; empty means no nodes.",
    output: "A JSON array of reversed values.",
    samples: ["1 2 3 4 5"],
  },
  "valid-parentheses": {
    input: "One line containing the bracket string.",
    output: "true or false (lowercase).",
    samples: ["()[]{}", "(]"],
  },
  "merge-k-lists": {
    input:
      "One sorted linked list per line, with space-separated values; an empty line is an empty list.",
    output: "A JSON array containing merged sorted values.",
    samples: ["1 4 5\n1 3 4\n2 6"],
  },
  "climbing-stairs": {
    input: "One integer n on a single line.",
    output: "The number of ways as an integer.",
    samples: ["3"],
  },
};
export function programStarter(language: Language): string {
  switch (language) {
    case "python":
      return "import sys\n\ndef solve(lines):\n    # Parse the documented input, implement the algorithm, and return output.\n    raise NotImplementedError('Implement solve')\n\nif __name__ == '__main__':\n    lines = sys.stdin.read().splitlines()\n    print(solve(lines))\n";
    case "javascript":
      return "const fs = require('fs');\nconst input = fs.readFileSync(0, 'utf8');\nfunction solve(input) {\n  // Parse the documented input and return the required output.\n  throw new Error('Implement solve');\n}\nconsole.log(solve(input));\n";
    case "java":
      return 'import java.util.*;\npublic class Main {\n  public static void main(String[] args) {\n    Scanner in = new Scanner(System.in);\n    // Read the documented input and print the required output.\n    throw new UnsupportedOperationException("Implement solution");\n  }\n}\n';
    case "cpp":
      return '#include <iostream>\n#include <vector>\n#include <string>\n#include <stdexcept>\nusing namespace std;\nint main() {\n  // Read the documented input from cin and print the required output.\n  throw runtime_error("Implement solution");\n}\n';
  }
}

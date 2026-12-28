import { topics } from "./topics";
import { problems } from "./problems";
import type {
  CodeRequest,
  ErrorResult,
  GeneratedQuiz,
  LearningRoadmap,
  ReviewResult,
  TutorRequest,
} from "@/types/ai";
import type { Difficulty } from "@/types/learning";
export function mockTutor(input: TutorRequest): string {
  const message = input.message.toLowerCase();
  const id = message.includes("binary")
    ? "searching"
    : message.includes("linked")
      ? "linked-lists"
      : message.includes("stack") || message.includes("queue")
        ? "stack"
        : message.includes("array")
          ? "arrays"
          : input.topic;
  const topic = topics.find((t) => t.id === id) ?? topics[1];
  if (!topic) throw new Error("Topic unavailable");
  if (message.includes("five") || message.includes("practice"))
    return `## Five Array challenges\n\n1. **Two Sum** — use a hash map to find a complement.\n2. **Maximum Subarray** — track the best running sum.\n3. **Move Zeroes** — keep a write pointer.\n4. **Rotate Array** — use three reversals.\n5. **Product Except Self** — combine prefix and suffix products.\n\nStart with Two Sum. What would a brute-force solution cost?`;
  if (message.includes("stack") && message.includes("queue"))
    return "## Stack vs Queue\n\n| Structure | Order | Example |\n|---|---|---|\n| Stack | Last in, first out | Undo history |\n| Queue | First in, first out | Print jobs |\n\nBoth support insertion and removal in **O(1)** with a suitable implementation. A stack uses push/pop; a queue uses enqueue/dequeue.\n\n**Try it:** insert A, B, C. A stack removes C first; a queue removes A first.";
  if (message.includes("complexity"))
    return "## Time and space complexity\n\n**Time** measures how work grows with input size. **Space** measures extra memory.\n\n```python\ndef total(nums):\n    result = 0\n    for value in nums:\n        result += value\n    return result\n```\n\nThis visits n values: **O(n) time**, and stores one running total: **O(1) auxiliary space**. Nested full loops are often O(n²), while halving a range is O(log n).\n\n**Check your understanding:** how much extra space would copying the input use?";
  return `## ${topic.name} · ${input.difficulty}\n\n${topic.sections[0]?.body ?? topic.description}\n\n### Walk through an example\n\n${topic.example}\n\n\`\`\`python\n${topic.sections.find((s) => s.code)?.code ?? "# Work through the example one step at a time."}\n\`\`\`\n\n**Time:** ${topic.timeComplexity} · **Space:** ${topic.spaceComplexity}\n\n${input.difficulty === "Hard" ? "Challenge: justify the invariant and find a boundary case." : input.difficulty === "Medium" ? "Try tracing this with an empty input and a single element." : "Try explaining the idea in your own words before looking at the code."}\n\n${input.history.length ? "Let’s connect this to your earlier question. " : ""}What part would you like to explore next?`;
}
const twoSumReference = {
  python:
    "def two_sum(nums, target):\n    seen = {}\n    for i, value in enumerate(nums):\n        complement = target - value\n        if complement in seen:\n            return [seen[complement], i]\n        seen[value] = i\n    return []",
  javascript:
    "function twoSum(nums, target) {\n  const seen = new Map();\n  for (let i = 0; i < nums.length; i++) {\n    const complement = target - nums[i];\n    if (seen.has(complement)) return [seen.get(complement), i];\n    seen.set(nums[i], i);\n  }\n  return [];\n}",
  java: "public int[] twoSum(int[] nums, int target) {\n    java.util.Map<Integer, Integer> seen = new java.util.HashMap<>();\n    for (int i = 0; i < nums.length; i++) {\n        int complement = target - nums[i];\n        if (seen.containsKey(complement)) return new int[]{seen.get(complement), i};\n        seen.put(nums[i], i);\n    }\n    return new int[0];\n}",
  cpp: "vector<int> twoSum(vector<int>& nums, int target) {\n    unordered_map<int, int> seen;\n    for (int i = 0; i < nums.size(); ++i) {\n        int complement = target - nums[i];\n        if (seen.count(complement)) return {seen[complement], i};\n        seen[nums[i]] = i;\n    }\n    return {};\n}",
};
export function mockReview(input: CodeRequest): ReviewResult {
  const problem = problems.find((p) => p.id === input.problemId);
  const topic = topics.find((t) => t.id === input.topic);
  return {
    sample: true,
    sections: [
      {
        title: "Code correctness",
        body: `Sample checklist for ${problem?.title ?? topic?.name ?? "this algorithm"}: verify the output contract against the provided examples. This mock does not execute or validate your pasted code.`,
      },
      {
        title: "Logical errors",
        body: "Check whether loop bounds include the last element, whether state resets correctly, and whether a result is returned on every path.",
      },
      {
        title: "Bugs",
        body: "Test empty input, a single element, duplicates, and no matching result. Avoid accessing an index before checking its bounds.",
      },
      {
        title: "Time complexity",
        body: `Target for this exercise: ${problem?.expected.time ?? topic?.timeComplexity ?? "O(n)"}. Actual complexity depends on the submitted implementation and awaits backend analysis.`,
      },
      {
        title: "Space complexity",
        body: `Target: ${problem?.expected.space ?? topic?.spaceComplexity ?? "O(1)"}. Count auxiliary structures separately from the input.`,
      },
      {
        title: "Optimization suggestions",
        body: "Choose a structure that avoids repeated scans; preserve the invariant, name boundary variables clearly, and add edge-case tests before optimizing.",
      },
    ],
    improvedCode:
      input.problemId === "two-sum"
        ? twoSumReference[input.language]
        : input.language === "python"
          ? (topic?.sections.find((s) => s.code)?.code ?? input.code)
          : (problem?.starter[input.language] ?? input.code),
    explanation:
      input.problemId === "two-sum"
        ? "This sample reference uses a hash map to remember earlier values. Look up the complement before inserting the current value so the same element is never reused. Expected O(n) time and O(n) auxiliary space; duplicates are handled by their indices. It is a reference example, not a repair or validation of your pasted code."
        : `This is a ${input.language} reference scaffold for ${problem?.title ?? "the selected topic"}, not an automatically repaired solution. Fill in the algorithm, then verify correctness through tests. A real review will return line-specific feedback and an improved implementation from Django.`,
  };
}
export function mockError(code: string, error: string, language: string): ErrorResult {
  const bounds = /index|bounds|undefined/i.test(error);
  const name = /nameerror|not defined|cannot find symbol/i.test(error);
  return {
    sample: true,
    meaning: bounds
      ? "A value was accessed outside the valid range, or a missing value was used."
      : name
        ? "An identifier is not defined in the current scope."
        : "The compiler or runtime cannot interpret the statement as written.",
    cause: bounds
      ? "An inclusive loop bound or empty collection may cause this error."
      : name
        ? "A spelling mismatch, missing declaration, or scope boundary may be responsible."
        : "Check punctuation, indentation, type compatibility, and the first reported line.",
    section:
      code
        .split("\n")
        .find((l) =>
          bounds ? /\[|<=/.test(l) : name ? /return|print|console/.test(l) : l.trim().length > 0,
        ) ?? code,
    fix: bounds
      ? "Use a strict upper bound and guard empty input before indexing."
      : name
        ? "Declare the identifier before use and keep spelling consistent."
        : "Fix the first reported syntax or type issue, then compile again.",
    correctedCode: bounds
      ? language === "python"
        ? "def visit(values):\n    for value in values:\n        print(value)"
        : language === "javascript"
          ? "function visit(values) {\n  for (const value of values) console.log(value);\n}"
          : language === "java"
            ? "static void visit(int[] values) {\n    for (int value : values) System.out.println(value);\n}"
            : "void visit(const vector<int>& values) {\n    for (int value : values) cout << value;\n}"
      : language === "python"
        ? "value = 0\nprint(value)"
        : language === "javascript"
          ? "const value = 0;\nconsole.log(value);"
          : language === "java"
            ? "int value = 0;\nSystem.out.println(value);"
            : "int value = 0;\ncout << value;",
    tips: [
      "Read the first error before later errors.",
      "Add empty and single-element test cases.",
      "Keep names and types consistent.",
    ],
  };
}
export function mockGeneratedQuiz(
  topicId: string,
  difficulty: Difficulty,
  count: number,
): GeneratedQuiz {
  if (!Number.isInteger(count) || count < 3 || count > 10)
    throw new Error("Choose between 3 and 10 questions.");
  const topic = topics.find((t) => t.id === topicId);
  if (!topic) throw new Error("Topic not found");
  const concepts = [
    [
      `Which description best matches ${topic.name}?`,
      [
        topic.description,
        "Always enumerates all permutations",
        "Requires constant-size input",
        "Only works with negative values",
      ],
      0,
      topic.sections[0]?.body ?? topic.description,
    ],
    [
      `Which complexity is associated with ${topic.name}?`,
      [
        topic.timeComplexity,
        "O(n!) for every operation",
        "Always O(1) for every operation",
        "No complexity can be discussed",
      ],
      0,
      `The lesson gives ${topic.timeComplexity}. Be specific about the operation and assumptions.`,
    ],
    [
      `Which example illustrates ${topic.name}?`,
      [
        "Every input must contain a cycle",
        topic.example,
        "All inputs require exponential memory",
        "Input order never matters",
      ],
      1,
      topic.example,
    ],
    [
      `What auxiliary-space target does this ${topic.name} lesson discuss?`,
      ["Always O(n!)", "Always zero bytes", topic.spaceComplexity, "Unbounded for all inputs"],
      2,
      `The stated space complexity is ${topic.spaceComplexity}.`,
    ],
    [
      `Which technique is related to ${topic.name}?`,
      [
        "Randomly discarding input",
        "Ignoring constraints",
        "Skipping validation",
        topic.related[0] ?? "Algorithm invariants",
      ],
      3,
      `${topic.related.join(", ")} are useful related concepts.`,
    ],
    [
      "Which test is most likely to reveal a boundary bug?",
      [
        "Only a typical large input",
        "Empty and single-element inputs",
        "Only sorted positive values",
        "Only repeated successful cases",
      ],
      1,
      "Boundary cases expose indexing and termination mistakes.",
    ],
    [
      "What must remain true throughout an algorithm?",
      [
        "The input grows every step",
        "A loop invariant",
        "Every branch executes",
        "Memory is unlimited",
      ],
      1,
      "An invariant explains why each step preserves correctness.",
    ],
    [
      "What does O(n) describe?",
      [
        "Exactly n seconds",
        "Growth proportional to input size",
        "Constant extra memory",
        "A specific CPU clock rate",
      ],
      1,
      "Big-O describes asymptotic growth, not wall-clock time.",
    ],
    [
      "When can an optimization be trusted?",
      [
        "When code is shorter",
        "When a button says optimized",
        "After correctness and edge-case tests",
        "Only when it uses recursion",
      ],
      2,
      "Preserve correctness before comparing performance.",
    ],
    [
      "What should a complexity proof include?",
      [
        "Only function names",
        "Only variable names",
        "Only sample output",
        "Operation counts and input-size assumptions",
      ],
      3,
      "Explain dominant work, auxiliary memory, and assumptions.",
    ],
  ] as const;
  const offset = difficulty === "Hard" ? 4 : difficulty === "Medium" ? 2 : 0;
  return {
    id: crypto.randomUUID(),
    topic: topic.name,
    difficulty,
    potentialXp: count * 10,
    questions: Array.from({ length: count }, (_, i) => {
      const entry = concepts[(i + offset) % concepts.length];
      if (!entry) throw new Error("Question unavailable");
      return {
        id: `q${i}`,
        topic: topic.name,
        question: entry[0],
        options: [...entry[1]],
        answer: entry[2],
        explanation: entry[3],
      };
    }),
  };
}
export function mockRoadmap(): LearningRoadmap {
  return {
    level: "Intermediate · Level 14",
    strong: ["Arrays", "Programming Fundamentals"],
    weak: ["Sorting", "Linked Lists", "Trees"],
    weeks: [
      {
        title: "Week 1 · Search with confidence",
        topicId: "searching",
        goal: "Complete Searching and solve Binary Search.",
        problemIds: ["binary-search"],
        progress: 45,
      },
      {
        title: "Week 2 · Build reliable foundations",
        topicId: "sorting",
        goal: "Trace sorting algorithms and solve Sort Colors.",
        problemIds: ["sort-colors"],
        progress: 25,
      },
      {
        title: "Week 3 · Think in pointers",
        topicId: "linked-lists",
        goal: "Complete Linked Lists and reverse a list.",
        problemIds: ["reverse-list"],
        progress: 0,
      },
      {
        title: "Week 4 · Make patterns stick",
        topicId: "stack",
        goal: "Use a stack to validate parentheses.",
        problemIds: ["valid-parentheses"],
        progress: 0,
      },
    ],
  };
}

import { describe, expect, it } from "vitest";
import { tutorRequestSchema, tutorMessages } from "@/lib/tutor-policy";
import { mockGeneratedQuiz, mockReview } from "@/mock/ai";
import { gradeQuiz } from "@/lib/quiz";
describe("Tutor request intent and context", () => {
  it("keeps a greeting as the user's message, without adding a topic question", () => {
    const input = tutorRequestSchema.parse({
      message: "Hi",
      topic: "general",
      difficulty: "Easy",
      history: [],
    });
    expect(tutorMessages(input)).toEqual([{ role: "user", content: "Hi" }]);
  });
  it("preserves general conversation without injecting Binary Search", () => {
    const input = tutorRequestSchema.parse({
      message: "What can you help me with?",
      topic: "general",
      difficulty: "Easy",
      history: [],
    });
    expect(tutorMessages(input)).toEqual([{ role: "user", content: "What can you help me with?" }]);
  });
  it("keeps DSA questions unchanged", () => {
    const input = tutorRequestSchema.parse({
      message: "What is a Stack?",
      topic: "general",
      difficulty: "Easy",
      history: [],
    });
    expect(tutorMessages(input)[0]?.content).toBe("What is a Stack?");
  });
  it("retains binary tree context for a follow-up without duplicating the latest question", () => {
    const history = [
      { role: "user" as const, content: "What is a Binary Tree?" },
      { role: "assistant" as const, content: "A binary tree has at most two children per node." },
      { role: "user" as const, content: "Give me a real-world example." },
    ];
    expect(
      tutorMessages({
        message: "Give me a real-world example.",
        topic: "general",
        difficulty: "Easy",
        history,
      }),
    ).toEqual(history);
  });
  it("rejects empty messages before inference", () => {
    expect(() =>
      tutorRequestSchema.parse({
        message: "  ",
        topic: "general",
        difficulty: "Easy",
        history: [],
      }),
    ).toThrow();
  });
});
describe("Isolated development fixtures", () => {
  it("keeps fixture quizzes gradeable without production use", () => {
    const q = mockGeneratedQuiz("strings", "Hard", 10);
    expect(
      gradeQuiz(q.questions, Object.fromEntries(q.questions.map((q) => [q.id, q.answer]))).score,
    ).toBe(100);
  });
  it("fixture review never executes source", () => {
    expect(
      mockReview({
        code: 'throw new Error("never execute")',
        language: "javascript",
        topic: "arrays",
        problemId: "two-sum",
      }).sample,
    ).toBe(true);
  });
});

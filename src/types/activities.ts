import type { ReviewResult, ErrorResult } from "./ai";
type Link = { title: string; route: string };
export type Task = Link & { difficulty: string; topic: string; solved: boolean };
type Version = { id: number; version: number };
export type Plan = Version & {
  kind: "create_study_plan";
  topic: string;
  minutes: number;
  goal: string;
  remaining: number;
  saved?: boolean;
  days: {
    topic: string;
    lessons: Link[];
    practice: Link | null;
    checked: boolean;
    revision: string;
  }[];
};
type Test = { topic: string; difficulty: string; count: number };
type Quiz = Test & {
  kind: "generate_quiz";
  questions: {
    id: string;
    question: string;
    options: string[];
    answer?: number;
    explanation?: string;
  }[];
  index: number;
  answers: Record<string, number>;
  result: null | { correct: number; total: number; score: number };
};
type Interview = Test & {
  kind: "mock_interview";
  state: "active" | "paused" | "finished";
  history: { question: string; answer: string; score: number; feedback: string }[];
  question?: string;
  report?: {
    attempted: number;
    score: number | null;
    strengths: string[];
    revise: string[];
    lessons: Link[];
    problems: Task[];
  };
};
export type Card = Version &
  (
    | {kind:"get_daily_learning_plan"|"get_due_revisions"|"recommend_next_topic";links:Link[]}
    | Quiz
    | Interview
    | Plan
    | { kind: "recommend_problems"; items: Task[] }
    | { kind: "find_visualizer"; route: string; title: string }
    | {
        kind: "analyze_weak_topics";
        topics: {
          topic: string;
          accuracy: number;
          checks: number;
          completed: number;
          solved: number;
          attempted: number;
          links: Link[];
        }[];
      }
    | ({ kind: "review_code"; syntax: string } & Omit<ReviewResult, "sample">)
    | ({ kind: "explain_error"; syntax: string } & Omit<ErrorResult, "sample">)
  );

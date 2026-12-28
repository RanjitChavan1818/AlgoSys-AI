import type { Difficulty, Language, QuizQuestion } from "./learning";
export interface TutorRequest {
  message: string;
  topic: string;
  difficulty: Difficulty;
  history: { role: "user" | "assistant"; content: string }[];
}
export interface CodeRequest {
  code: string;
  language: Language;
  topic: string;
  problemId: string;
}
export interface ReviewResult {
  sections: { title: string; body: string }[];
  improvedCode: string;
  explanation: string;
  sample: boolean;
}
export interface ErrorResult {
  meaning: string;
  cause: string;
  section: string;
  fix: string;
  correctedCode: string;
  tips: string[];
  sample: boolean;
}
export interface GeneratedQuiz {
  id: string;
  topic: string;
  difficulty: Difficulty;
  questions: QuizQuestion[];
  potentialXp: number;
}
export interface AiQuizResult {
  questions?: QuizQuestion[];
  correct: number;
  total: number;
  score: number;
  xp: number;
  pendingXp: number;
}
export interface LearningRoadmap {
  level: string;
  strong: string[];
  weak: string[];
  weeks: { title: string; topicId: string; goal: string; problemIds: string[]; progress: number }[];
}

export type Difficulty = "Easy" | "Medium" | "Hard";
export interface TopicSection {
  heading: string;
  body: string;
  code?: string;
}
export interface DsaTopic {
  id: string;
  name: string;
  description: string;
  difficulty: Difficulty;
  questions: number;
  progress: number;
  xpReward: number;
  started?: boolean;
  lessonCount?: number;
  taskCount?: number;
  locked: boolean;
  stage: number;
  timeComplexity: string;
  spaceComplexity: string;
  related: string[];
  sections: TopicSection[];
  example: string;
  practiceIds: string[];
}
export interface ProblemExample {
  input: string;
  output: string;
  explanation?: string;
}
export type ProblemStatus = "solved" | "attempted" | "todo";
export interface Problem {
  id: string;
  title: string;
  difficulty: Difficulty;
  topics: string[];
  acceptance: number | null;
  xp: number;
  status: ProblemStatus;
  description: string;
  examples: ProblemExample[];
  constraints: string[];
  inputFormat: string;
  outputFormat: string;
  expected: { time: string; space: string };
  starter: Record<Language, string>;
}
export type Language = "python" | "java" | "cpp" | "javascript";
export type RunResult = import("@/lib/judge").VerifiedResult;
export type TestResult = RunResult["tests"][number];
export type SubmissionRecord = Partial<
  Pick<RunResult, "timeMs" | "memoryKb" | "passed" | "total">
> & {
  id: string;
  code: string;
  language: Language;
  when: string;
  status: RunResult["status"] | "Legacy · unverified";
};
export interface QuizQuestion {
  id: string;
  topic: string;
  question: string;
  options: string[];
  answer: number;
  explanation: string;
}
export interface Assessment {
  id: string;
  title: string;
  topic: string;
  minutes: number;
  xp: number;
  questions: QuizQuestion[];
}

import type { Language } from "./learning";
export type Mode = "smart" | "review" | "debug";
export type Inputs = {
  mode: Mode;
  explanation_language?: "English" | "Marathi" | "Romanized Marathi";
  programming_language: Language | "c";
  code: string;
  error_message: string;
  problem_statement: string;
};
export type Analysis = {
  id: number | null;
  inputs: Inputs;
  result: {
    summary: string;
    execution_verified: false;
    analysis_type: Mode;
    issues: {
      title: string;
      line: number | null;
      severity: "high" | "medium" | "low";
      certainty: string;
      explanation: string;
      correction: string;
    }[];
    complexity: null | { time: string; space: string; reason: string };
    edge_cases: { input: string; expected: string; predicted: string; explanation: string }[];
    suggestions: string[];
    corrected_code: string;
    limitations: string[];
  };
};
export type HistoryItem = {
  id: number;
  created: string;
  inputs__mode: string;
  inputs__programming_language: string;
  result__summary: string;
};

export type Resource = { title: string; route: string };
type Topic = {
  id: string;
  title: string;
  difficulty: string;
  reason: string;
  score: number | null;
  completion: number;
  category: string;
  confidence: string;
  checks: number;
  evidence: { name: string; value: number; weight: number }[];
};
export type Report = {
  topics: Topic[];
  due: number;
  revisions: (Resource & {
    last: string;
    next: string;
    count: number;
    status: string;
    interval: number;
    performance: number | null;
  })[];
  daily: {
    items: (Resource & { kind: string; done: boolean; minutes: number })[];
    goal: string | null;
    minutes: number;
    saved: boolean;
  };
  insight: {
    observation: string;
    action: string;
    change: number | null;
    repeated: string[];
    completed: string[];
    focus: string[];
  };
  current: Resource | null;
  next: Resource | null;
  reason: string;
  preparation: Resource | null;
  milestones: Resource[];
  levels: { level: string; attempted: number; solved: number }[];
  trend: number[];
};

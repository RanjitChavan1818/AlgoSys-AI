/** Ephemeral frontend demo progress. No storage, backend awards or code execution. */
export interface RewardReceipt { xp: number; milestone: string | null; quest: string | null }
const awarded = new Set<string>();
let bonus = 0;
const activity = { problem: 2, lesson: 1, assessment: 0 };
const questRules = { problem: { target: 3, xp: 60 }, lesson: { target: 1, xp: 40 }, assessment: { target: 1, xp: 80 } };
export function awardOnce(key: string, xp: number, kind: keyof typeof activity): RewardReceipt {
  if (awarded.has(key)) return { xp: 0, milestone: null, quest: null };
  awarded.add(key); bonus += xp; activity[kind]++;
  const rule = questRules[kind]; const quest = activity[kind] === rule.target ? `${kind} daily quest` : null;
  if (quest) bonus += rule.xp;
  const milestone = key.startsWith("topic:") && ["searching", "queue", "dp"].includes(key.slice(6)) ? "Learning milestone reached" : null;
  if (milestone) bonus += 50;
  return { xp: xp + (quest ? rule.xp : 0) + (milestone ? 50 : 0), milestone, quest };
}
export function demoBonus() { return bonus; }
export function isAwarded(key: string) { return awarded.has(key); }
export function demoActivity() { return { ...activity }; }

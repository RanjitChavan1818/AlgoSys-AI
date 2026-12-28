import type {
  User,
  Stat,
  Quest,
  StreakDay,
  DayActivity,
  Topic,
  Submission,
  Achievement,
  LeaderboardEntry,
} from "@/types";
export interface ActivityRecord {
  kind: string;
  activity_key: string;
  score: number;
  elapsed: number;
  created_at: string;
}
export interface RewardRecord {
  xp: number;
  created_at: string;
}
export interface DashboardData {
  user: User;
  stats: Stat[];
  quests: Quest[];
  streakWeek: StreakDay[];
  streak: number;
  dailyGoal: { minutesDone: number; minutesTarget: number };
  weeklyActivity: DayActivity[];
  continueLearning: Topic[];
  recommendedTopics: Topic[];
  recentSubmissions: Submission[];
  achievements: Achievement[];
  leaderboard: LeaderboardEntry[];
}
export interface ProgressData {
  user: User;
  solved: { total: number; easy: number; medium: number; hard: number };
  topicCompletion: { name: string; progress: number }[];
  weeklyActivity: DayActivity[];
  quizScores: { name: string; score: number }[];
  xpHistory: { week: string; xp: number }[];
  recentSubmissions: Submission[];
  achievements: Achievement[];
  streak: number;
  quests: Quest[];
}
export function earnedXp(rewards: RewardRecord[]) {
  return rewards.reduce((sum, r) => sum + r.xp, 0);
}
export function streakFromRecords(records: ActivityRecord[], now: Date) {
  const days = new Set(records.map((r) => r.created_at.slice(0, 10)));
  const cursor = new Date(now);
  cursor.setUTCHours(0, 0, 0, 0);
  if (!days.has(cursor.toISOString().slice(0, 10))) cursor.setUTCDate(cursor.getUTCDate() - 1);
  let streak = 0;
  while (days.has(cursor.toISOString().slice(0, 10))) {
    streak++;
    cursor.setUTCDate(cursor.getUTCDate() - 1);
  }
  return streak;
}
export function accountUser(
  identity: { id: string; email: string; name: string },
  profile: { name: string; college: string; year: string; bio: string; avatar_url: string } | null,
  rewards: RewardRecord[],
): User {
  const xp = earnedXp(rewards);
  // No reward/level formula has been approved beyond the genuine Level 1 default.
  return {
    id: identity.id,
    email: identity.email,
    name: profile?.name || identity.name || "Not provided",
    college: profile?.college || "",
    year: profile?.year || "",
    bio: profile?.bio || "",
    avatarUrl: profile?.avatar_url || "",
    xp,
    level: 1,
    xpCurrentLevelStart: 0,
    xpForNextLevel: 0,
    title: "Learner",
  };
}

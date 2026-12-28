import type { Achievement, DayActivity, LeaderboardEntry, Quest, Stat, StreakDay, Submission, Topic, User } from "@/types";

export const mockUser: User = {
  id: "u_1024", name: "Example Learner", email: "learner@example.invalid",
  avatarUrl: "",
  college: "", year: "",
  bio: "",
  level: 14, xp: 8420, xpCurrentLevelStart: 7800, xpForNextLevel: 9000, title: "Recursion Ranger",
};
export const stats: Stat[] = [
  { label: "Questions solved", value: "312", delta: "+18 this week" },
  { label: "Overall accuracy", value: "78.4%", delta: "+2.1%" },
  { label: "Topics completed", value: "11/24", delta: "+1 this week" },
  { label: "Learning streak", value: "23 days", delta: "Best: 31" },
];
export const quests: Quest[] = [
  { id: "q1", title: "Solve three coding problems", progress: 2, target: 3, rewardXp: 60 },
  { id: "q2", title: "Complete one DSA lesson", progress: 1, target: 1, rewardXp: 40 },
  { id: "q3", title: "Take one assessment", progress: 0, target: 1, rewardXp: 80 },
];
export const streakWeek: StreakDay[] = [
  { label: "M", active: true }, { label: "T", active: true }, { label: "W", active: true },
  { label: "T", active: true }, { label: "F", active: false }, { label: "S", active: false }, { label: "S", active: false },
];
export const dailyGoal = { minutesDone: 35, minutesTarget: 60 };
export const weeklyActivity: DayActivity[] = [
  { day: "Mon", problems: 5, minutes: 62 }, { day: "Tue", problems: 3, minutes: 40 },
  { day: "Wed", problems: 7, minutes: 85 }, { day: "Thu", problems: 4, minutes: 55 },
  { day: "Fri", problems: 6, minutes: 70 }, { day: "Sat", problems: 9, minutes: 110 },
  { day: "Sun", problems: 2, minutes: 35 },
];
export const continueLearning: Topic[] = [
  { id: "t1", name: "Binary Trees — Traversals", difficulty: "Medium", lessons: 12, progress: 67 },
  { id: "t2", name: "Sliding Window Patterns", difficulty: "Medium", lessons: 8, progress: 38 },
];
export const recommendedTopics: Topic[] = [
  { id: "t3", name: "Dynamic Programming I", difficulty: "Hard", lessons: 14, progress: 0 },
  { id: "t4", name: "Heaps & Priority Queues", difficulty: "Medium", lessons: 9, progress: 0 },
  { id: "t5", name: "Two Pointers", difficulty: "Easy", lessons: 6, progress: 0 },
];
export const recentSubmissions: Submission[] = [
  { id: "s1", problem: "Lowest Common Ancestor", language: "C++", status: "Accepted", time: "12m ago", xp: 25 },
  { id: "s2", problem: "Longest Substring Without Repeat", language: "Python", status: "Accepted", time: "1h ago", xp: 20 },
  { id: "s3", problem: "Merge K Sorted Lists", language: "Java", status: "Time Limit", time: "3h ago", xp: 0 },
  { id: "s4", problem: "Valid Parentheses", language: "Python", status: "Wrong Answer", time: "Yesterday", xp: 0 },
];
export const achievements: Achievement[] = [
  { id: "a1", name: "Tree Whisperer", description: "Solved 25 tree problems", tier: "gold", icon: "trophy", earnedAt: "2 days ago" },
  { id: "a2", name: "On Fire", description: "20-day learning streak", tier: "silver", icon: "flame", earnedAt: "3 days ago" },
  { id: "a3", name: "First Blood", description: "First accepted Hard problem", tier: "bronze", icon: "swords", earnedAt: "1 week ago" },
  { id: "a4", name: "Speed Coder", description: "Solved in under 5 minutes", tier: "silver", icon: "zap", earnedAt: "2 weeks ago" },
];
export const leaderboard: LeaderboardEntry[] = [
  { rank: 1, name: "Aanya Iyer", xp: 12840 }, { rank: 2, name: "Kabir Mehta", xp: 11210 },
  { rank: 3, name: "Sara Khan", xp: 9975 }, { rank: 4, name: "Example Learner", xp: 8420, isMe: true },
  { rank: 5, name: "Dev Patil", xp: 8105 },
];
export const notifications = [
  { id: "n1", text: "New quest unlocked: Graph Explorer", time: "5m" },
  { id: "n2", text: "You climbed to #4 on the weekly leaderboard", time: "1h" },
  { id: "n3", text: "Achievement earned: Tree Whisperer", time: "2d" },
];

export interface User {
  id: string;
  name: string;
  email: string;
  avatarUrl: string; avatar?:string;
  college: string;
  year: string;
  bio: string;
  level: number;
  xp: number;
  xpForNextLevel: number;
  xpCurrentLevelStart: number;
  title: string;
}
export interface Stat { label: string; value: string; delta: string }
export interface Quest { id: string; title: string; progress: number; target: number; rewardXp: number }
export interface Topic { id: string; name: string; difficulty: "Easy" | "Medium" | "Hard"; lessons: number; progress: number }
export interface Submission { id: string; problem: string; language: string; status: "Accepted" | "Wrong Answer" | "Time Limit" | "Time Limit Exceeded" | "Memory Limit Exceeded" | "Output Limit Exceeded" | "Compilation Error" | "Runtime Error"; time: string; xp: number }
export interface Achievement { id: string; name: string; description: string; tier: "gold" | "silver" | "bronze"; icon: string; earnedAt: string }
export interface LeaderboardEntry { rank: number; name: string; xp: number; isMe?: boolean }
export interface DayActivity { day: string; problems: number; minutes: number }
export interface StreakDay { label: string; active: boolean }
export interface AuthTokens { access: string; refresh: string }

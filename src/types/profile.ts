export type Kind = "avatar" | "cover";
export type Frame = { x: number; y: number; width: number; height: number; zoom: number };
export type Details = {
  name: string;
  headline: string;
  college: string;
  degree: string;
  branch: string;
  year: string;
  graduation: number | null;
  location: string;
  bio: string;
  skills: string[];
  languages: string[];
  socials: Record<string, string>;
  phone: string;
  birthday: string | null;
  roll: string;
  sections: string[];
  published: boolean;
};
export type Identity = {
  username: string;
  joined: string;
  name: string;
  headline: string;
  avatar?: string;
  cover?: string;
};
export type Owner = Identity &
  Details & { email: string; framing: Partial<Record<Kind, Frame>>; avatarUrl: string };
type Days = { streak: number; longest: number; activeDays: number };
export type Activity = Days & {
  days: Record<string, Record<string, number>>;
  today: string;
  start: string;
  end: string;
  firstYear: number;
};
export type Stats = Days & {
  solved: Record<string, number> & { easy: number; medium: number; hard: number; total: number };
  available: Record<string, number>;
  completedModules: number;
  modules: number;
  completedTopics: number;
  topics: number;
  accuracy: number | null;
  xp: number;
  level: number;
  title: string;
  xpForNextLevel: number;
  xpCurrentLevelStart: number;
};
export type Summary = {
  stats?: Stats;
  activity?: Activity;
  badges?: {
    name: string;
    description: string;
    earned: boolean;
    value: number;
    total: number;
    date: string | null;
  }[];
};
export type Portfolio = Identity &
  Partial<
    Pick<
      Details,
      | "college"
      | "degree"
      | "branch"
      | "year"
      | "graduation"
      | "location"
      | "bio"
      | "skills"
      | "languages"
      | "socials"
    >
  > &
  Summary;

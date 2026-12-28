import {Adaptive} from "@/components/learning/Adaptive"
import { createFileRoute } from "@tanstack/react-router";
import { queryOptions, useSuspenseQuery } from "@tanstack/react-query";
import { dashboardApi } from "@/services/api";
import { Skeleton } from "@/components/ui/skeleton";
import {
  ActivityChart,
  ContinueLearning,
  LeaderboardPreview,
  QuestsCard,
  RecentAchievements,
  RecentSubmissions,
  RecommendedTopics,
  StatsRow,
  StreakCard,
  WelcomeHero,
} from "@/components/dashboard/Widgets";

const dashboardQuery = queryOptions({ queryKey: ["dashboard"], queryFn: dashboardApi.get });

export const Route = createFileRoute("/_shell/")({
  head: () => ({
    meta: [
      { title: "Dashboard — Algosys AI" },
      {
        name: "description",
        content: "Your DSA command center: XP, level, streaks, daily quests and progress.",
      },
      {
        property: "og:title",
        content: "Algosys AI — Learn DSA. Complete Quests. Earn XP. Level Up.",
      },
      {
        property: "og:description",
        content: "A gamified, AI-powered platform for mastering data structures and algorithms.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  loader: ({ context }) => context.queryClient.ensureQueryData(dashboardQuery),
  pendingComponent: DashboardSkeleton,
  component: Dashboard,
});

function Dashboard() {
  const { data } = useSuspenseQuery(dashboardQuery);
  return (
    <div className="space-y-4">
      <WelcomeHero user={data.user} streak={data.streak} />
      <StatsRow stats={data.stats} />
      <Adaptive view="dashboard"/>
      <div className="grid gap-4 lg:grid-cols-3">
        <QuestsCard quests={data.quests} />
        <StreakCard week={data.streakWeek} goal={data.dailyGoal} streak={data.streak} />
        <LeaderboardPreview user={data.user} entries={data.leaderboard} />
      </div>
      <div className="grid gap-4 lg:grid-cols-[1.6fr_1fr]">
        <ActivityChart data={data.weeklyActivity} />
        <ContinueLearning topics={data.continueLearning} />
      </div>
      <RecommendedTopics topics={data.recommendedTopics} />
      <div className="grid gap-4 lg:grid-cols-2">
        <RecentSubmissions items={data.recentSubmissions} />
        <RecentAchievements items={data.achievements} />
      </div>
    </div>
  );
}

function DashboardSkeleton() {
  return (
    <div className="space-y-4">
      <Skeleton className="h-64 rounded-2xl" />
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        {[0, 1, 2, 3].map((i) => (
          <Skeleton key={i} className="h-24 rounded-xl" />
        ))}
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        {[0, 1, 2].map((i) => (
          <Skeleton key={i} className="h-64 rounded-xl" />
        ))}
      </div>
    </div>
  );
}

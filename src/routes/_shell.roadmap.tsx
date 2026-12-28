import { createFileRoute } from "@tanstack/react-router";
import { Roadmap, roadmapQueries } from "@/components/ai/Roadmap";
import { pageHead } from "@/lib/page-head";
export const Route = createFileRoute("/_shell/roadmap")({
  head: () =>
    pageHead("Learning Roadmap", "Personalized weekly goals and recommended DSA practice."),
  loader: async ({ context }) => {
    await Promise.all([
      context.queryClient.ensureQueryData(roadmapQueries.roadmap),
      context.queryClient.ensureQueryData(roadmapQueries.topics),
      context.queryClient.ensureQueryData(roadmapQueries.problems),
    ]);
  },
  component: Roadmap,
});

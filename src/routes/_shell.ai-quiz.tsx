import { createFileRoute } from "@tanstack/react-router";
import { GeneratedQuiz, quizTopicsQuery } from "@/components/ai/GeneratedQuiz";
import { pageHead } from "@/lib/page-head";
export const Route = createFileRoute("/_shell/ai-quiz")({
  head: () =>
    pageHead(
      "AI Quiz Generator",
      "Generate topic-focused DSA quizzes and review explained results.",
    ),
  loader: async ({ context }) => {
    await context.queryClient.ensureQueryData(quizTopicsQuery);
  },
  component: GeneratedQuiz,
});

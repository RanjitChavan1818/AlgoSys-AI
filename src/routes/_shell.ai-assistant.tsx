import { createFileRoute } from "@tanstack/react-router";
import { Tutor } from "@/components/ai/Tutor";
import { pageHead } from "@/lib/page-head";
export const Route = createFileRoute("/_shell/ai-assistant")({
  head: () =>
    pageHead(
      "AI DSA Tutor",
      "Explore DSA concepts with a friendly tutor and saved conversations.",
    ),
  component: Tutor,
});

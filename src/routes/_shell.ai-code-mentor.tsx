import { createFileRoute } from "@tanstack/react-router";
import { CodeIntelligence } from "@/components/ai/CodeIntelligence";
import { pageHead } from "@/lib/page-head";
import type { Mode } from "@/types/mentor";
export const Route = createFileRoute("/_shell/ai-code-mentor")({
  validateSearch: (s: Record<string, unknown>): { mode?: Mode } =>
    s["mode"] === "review" || s["mode"] === "debug" ? { mode: s["mode"] } : {},
  head: () => pageHead("AI Code Mentor", "Review, debug and optimize your code with AI."),
  component: Page,
});
function Page() {
  const { mode } = Route.useSearch();
  return <CodeIntelligence initialMode={mode ?? "smart"} />;
}

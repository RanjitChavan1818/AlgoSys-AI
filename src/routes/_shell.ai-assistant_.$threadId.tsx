import { createFileRoute } from "@tanstack/react-router";
import { Tutor } from "@/components/ai/Tutor";
import { pageHead } from "@/lib/page-head";
export const Route = createFileRoute("/_shell/ai-assistant_/$threadId")({
  head: () =>
    pageHead(
      "Tutor Conversation",
      "Learn DSA through explained examples in your current tutor conversation.",
    ),
  component: Thread,
});
function Thread() {
  const { threadId } = Route.useParams();
  return <Tutor threadId={threadId} />;
}

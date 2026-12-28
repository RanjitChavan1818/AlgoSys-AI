import { createFileRoute, redirect } from "@tanstack/react-router";
export const Route = createFileRoute("/_shell/code-review")({
  beforeLoad: () => {
    throw redirect({ to: "/ai-code-mentor", search: { mode: "review" }, replace: true });
  },
});

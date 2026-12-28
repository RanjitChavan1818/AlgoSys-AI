import { createFileRoute, redirect } from "@tanstack/react-router";
export const Route = createFileRoute("/_shell/error-explainer")({
  beforeLoad: () => {
    throw redirect({ to: "/ai-code-mentor", search: { mode: "debug" }, replace: true });
  },
});

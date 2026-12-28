import { createFileRoute } from "@tanstack/react-router";
import { ResetPage } from "@/components/auth/Recovery";
export const Route = createFileRoute("/reset-password")({
  head: () => ({
    meta: [{ title: "Create a new password | Algosys AI" }, { name: "robots", content: "noindex" }],
  }),
  component: () => <ResetPage />,
});

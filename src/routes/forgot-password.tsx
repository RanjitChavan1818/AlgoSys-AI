import { createFileRoute } from "@tanstack/react-router";
import { ForgotPage } from "@/components/auth/Recovery";
export const Route = createFileRoute("/forgot-password")({
  head: () => ({
    meta: [{ title: "Forgot your password? | Algosys AI" }, { name: "robots", content: "noindex" }],
  }),
  component: () => <ForgotPage />,
});

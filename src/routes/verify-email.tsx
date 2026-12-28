import { createFileRoute } from "@tanstack/react-router";
import { VerifyPage } from "@/components/auth/Recovery";
export const Route = createFileRoute("/verify-email")({
  head: () => ({
    meta: [{ title: "Verify your email | Algosys AI" }, { name: "robots", content: "noindex" }],
  }),
  component: () => <VerifyPage flow="verification" />,
});

import { createFileRoute } from "@tanstack/react-router";
import { SuccessPage } from "@/components/auth/Recovery";
export const Route = createFileRoute("/email-verified")({
  head: () => ({
    meta: [
      { title: "Email verified successfully! | Algosys AI" },
      { name: "robots", content: "noindex" },
    ],
  }),
  component: () => <SuccessPage flow="verification" />,
});

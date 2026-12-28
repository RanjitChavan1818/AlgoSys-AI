import { createFileRoute } from "@tanstack/react-router";
import { SuccessPage } from "@/components/auth/Recovery";
export const Route = createFileRoute("/password-reset-success")({
  head: () => ({
    meta: [
      { title: "Password reset successfully! | Algosys AI" },
      { name: "robots", content: "noindex" },
    ],
  }),
  component: () => <SuccessPage flow="reset" />,
});

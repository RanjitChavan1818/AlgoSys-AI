import { createFileRoute } from "@tanstack/react-router";
import { VerifyPage } from "@/components/auth/Recovery";
export const Route = createFileRoute("/verify-reset-otp")({
  head: () => ({
    meta: [{ title: "Verify your identity | Algosys AI" }, { name: "robots", content: "noindex" }],
  }),
  component: () => <VerifyPage flow="reset" />,
});

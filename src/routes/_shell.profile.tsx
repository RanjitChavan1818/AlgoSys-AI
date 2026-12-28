import { createFileRoute } from "@tanstack/react-router";
import { DeveloperProfile } from "@/components/profile/DeveloperProfile";
export const Route = createFileRoute("/_shell/profile")({
  head: () => ({ meta: [{ title: "Profile — AlgoSys AI" }] }),
  component: () => <DeveloperProfile />,
});

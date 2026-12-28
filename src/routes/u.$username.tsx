import { createFileRoute } from "@tanstack/react-router";
import { DeveloperProfile } from "@/components/profile/DeveloperProfile";
export const Route = createFileRoute("/u/$username")({ ssr: false, component: PublicPage });
function PublicPage() {
  const { username } = Route.useParams();
  return (
    <main className="mx-auto max-w-6xl p-3 md:p-7">
      <div className="mb-5 font-bold tracking-tight">
        AlgoSys <span className="text-cyan">AI</span>
      </div>
      <DeveloperProfile key={username} handle={username} />
    </main>
  );
}

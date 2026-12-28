import type { LucideIcon } from "lucide-react";
import { Lock } from "lucide-react";
export function ComingSoon({ title, description, icon: Icon }: { title: string; description: string; icon: LucideIcon }) {
  return (
    <div className="panel mx-auto mt-6 flex max-w-xl flex-col items-center p-10 text-center">
      <div className="floaty grid size-16 place-items-center rounded-2xl bg-gradient-primary shadow-glow"><Icon className="size-7 text-primary-foreground" /></div>
      <h1 className="mt-6 text-xl font-semibold">{title}</h1>
      <p className="mt-2 text-sm text-muted-foreground">{description}</p>
      <div className="mt-6 inline-flex items-center gap-2 rounded-full bg-muted px-3 py-1 text-xs text-muted-foreground"><Lock className="size-3" /> Unlocks in a future phase</div>
    </div>
  );
}

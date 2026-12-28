import type { ReactNode } from "react";
import type { Difficulty } from "@/types/learning";
import { Skeleton } from "@/components/ui/skeleton";
export function PageTitle({ title, subtitle, action }: { title: string; subtitle: string; action?: ReactNode }) {
  return <div className="mb-6 flex flex-wrap items-center justify-between gap-3"><div><h1 className="text-2xl font-semibold">{title}</h1><p className="mt-1 text-sm text-muted-foreground">{subtitle}</p></div>{action}</div>;
}
export function DifficultyBadge({ value }: { value: Difficulty }) {
  const styles = { Easy: "bg-success/10 text-success", Medium: "bg-gold/10 text-gold", Hard: "bg-destructive/10 text-destructive" };
  return <span className={`rounded px-2 py-1 text-[11px] font-semibold ${styles[value]}`}>{value}</span>;
}
export function LoadingPage() { return <div className="space-y-4"><Skeleton className="h-12 w-64"/><Skeleton className="h-64 w-full"/><Skeleton className="h-48 w-full"/></div>; }

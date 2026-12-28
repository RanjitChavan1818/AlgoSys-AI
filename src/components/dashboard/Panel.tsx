import type { ReactNode } from "react";
export function Panel({ title, action, children, className = "" }: { title?: string; action?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={`panel p-4 md:p-5 ${className}`}>
      {title && <div className="mb-4 flex items-center justify-between"><h2 className="text-sm font-semibold tracking-tight">{title}</h2>{action}</div>}
      {children}
    </section>
  );
}
export function EmptyState({ text }: { text: string }) {
  return <div className="rounded-lg border border-dashed p-6 text-center text-sm text-muted-foreground">{text}</div>;
}

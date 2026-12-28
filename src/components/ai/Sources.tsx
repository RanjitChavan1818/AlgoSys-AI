import { BookOpen, Braces, Map, PlayCircle } from "lucide-react";
import type { ChatSource } from "@/services/api";

const types = {
  lesson: [BookOpen, "Read Lesson"],
  problem: [Braces, "Practice Problem"],
  practice: [Braces, "Practice Problem"],
  visualizer: [PlayCircle, "Open Visualizer"],
  roadmap: [Map, "Learning Roadmap"],
} as const;

export function Sources({ items }: { items?: ChatSource[] | undefined }) {
  const links = (items ?? []).filter(
    (item) =>
      /^S[1-5]$/.test(item.label) &&
      Object.hasOwn(types, item.kind) &&
      /^\/(?:learn\/[\w-]+\/[\w-]+\?lesson=[\w-]+|practice\/[\w-]+|visualizer|roadmap)$/.test(
        item.route,
      ),
  );
  if (!links.length) return null;
  function resource(item: ChatSource) {
    const [Icon, label] = types[item.kind];
    return (
      <a
        href={item.route}
        key={item.label}
        className="flex min-w-0 items-center gap-2 rounded-lg px-2 py-1.5 text-xs hover:bg-primary/10 focus-visible:ring-2 focus-visible:ring-primary"
      >
        <Icon size={15} className="shrink-0 text-primary" />
        <span className="shrink-0 text-muted-foreground">[{item.label}]</span>
        <span className="min-w-0 truncate" title={item.title}>
          {item.title}
        </span>
        <span className="ml-auto shrink-0 font-medium text-primary">{label}</span>
      </a>
    );
  }
  return (
    <nav aria-label="Sources" className="mt-3 border-l-2 border-primary/40 pl-2">
      <h4 className="px-2 text-xs font-semibold text-muted-foreground">Sources</h4>
      {links.slice(0, 3).map(resource)}
      {links.length > 3 && (
        <details>
          <summary className="cursor-pointer px-2 text-xs text-primary">
            More sources ({links.length - 3})
          </summary>
          {links.slice(3).map(resource)}
        </details>
      )}
    </nav>
  );
}

import { useImperativeHandle, type Ref, Fragment, useState, type ReactNode } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Bookmark, Check } from "lucide-react";
import { courseApi } from "@/services/api";
import type { Task, Lesson } from "@/types/course";
import { Source } from "./Trace";

type Panel = "Solve" | "Hint" | "Solution";
const control = "rounded-lg border bg-background px-3 py-2 text-sm";
function Solution({ path, id }: { path: string; id: string }) {
  const query = useQuery({
    queryKey: ["string-solution", path, id],
    queryFn: () => courseApi.stringSolution(path, id),
  });
  if (query.isError)
    return <button onClick={() => query.refetch()}>Could not load solution. Retry</button>;
  if (!query.data) return <p>Loading solution…</p>;
  return (
    <div className="space-y-3">
      <p>{query.data.explanation}</p>
      <Source code={query.data.code} />
    </div>
  );
}
export function StringSheet({
  path,
  practiceLink,
  tasks,
  lesson,
  refresh,
  editor,
}: {
  path: string;
  practiceLink?: Ref<(name:string)=>void>;
  tasks: Task[];
  lesson: Lesson;
  refresh: () => void;
  editor: (task: Task) => ReactNode;
}) {
  const [search, find] = useState(""),
    [level, filter] = useState("All"),
    [status, show] = useState("All");
  const [page, move] = useState(0);
  const [panel, open] = useState<{ id: string; view: Panel } | null>(null);
  useImperativeHandle(practiceLink, () => (name: string) => {
    filter("All");
    show("All");
    find(name);
    move(0);
    open(null);
    document.getElementById("string-practice")?.scrollIntoView({block:"start"});
  }, []);
  const saved = lesson.revision ?? [];
  const solved = lesson.solved;
  const mark = useMutation({
    mutationFn: (id: string) => courseApi.stringBookmark(path, id, !saved.includes(id)),
    onSuccess: refresh,
  });
  const list = tasks.filter(
    (t) =>
      t.title.toLowerCase().includes(search.trim().toLowerCase()) &&
      (level === "All" || level === t.difficulty) &&
      (status === "All" ||
        (status === "Bookmarked"
          ? saved.includes(t.id)
          : solved.includes(t.id) === (status === "Solved"))),
  );
  const size = 8,
    last = Math.max(0, Math.ceil(list.length / size) - 1),
    current = Math.min(page, last);
  function reset() {
    move(0);
    open(null);
  }
  return (
    <section id="string-practice" className="space-y-4 border-t pt-5 text-sm">
      <div className="flex items-center justify-between gap-3">
        <h2>Practice sheet</h2>
        <span className="text-cyan">
          {tasks.filter((t) => solved.includes(t.id)).length} / {tasks.length} solved
        </span>
      </div>
      <div className="flex flex-wrap gap-2">
        <input
          type="search"
          className={control + " min-w-0 flex-1"}
          placeholder="Search problems"
          aria-label="Search problems"
          value={search}
          onChange={(e) => {
            reset();
            find(e.target.value);
          }}
        />
        <select
          className={control}
          aria-label="Difficulty"
          value={level}
          onChange={(e) => {
            reset();
            filter(e.target.value);
          }}
        >
          <option value="All">All levels</option>
          {["Easy", "Medium", "Hard"].map((x) => (
            <option key={x}>{x}</option>
          ))}
        </select>
        <select
          className={control}
          aria-label="Completion status"
          value={status}
          onChange={(e) => {
            reset();
            show(e.target.value);
          }}
        >
          <option value="All">All problems</option>
          {["Solved", "Unsolved", "Bookmarked"].map((x) => (
            <option key={x}>{x}</option>
          ))}
        </select>
      </div>
      {mark.isError && <p role="alert">Bookmark could not be saved. Try again.</p>}
      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr>
              {["Status", "Problem", "Difficulty", "Solve", "Hint", "Solution", "Bookmark"].map(
                (name) => (
                  <th key={name} className="px-2 py-3 font-medium text-muted-foreground">
                    {name}
                  </th>
                ),
              )}
            </tr>
          </thead>
          <tbody>
            {list.slice(current * size, (current + 1) * size).map((t) => {
              const done = solved.includes(t.id),
                selected = panel?.id === t.id ? panel.view : null;
              return (
                <Fragment key={t.id}>
                  <tr className="border-t">
                    <td className="px-2">
                      {done ? (
                        <span className="flex items-center text-success">
                          <Check size={14} />
                          Solved
                        </span>
                      ) : (
                        "Open"
                      )}
                    </td>
                    <th scope="row" className="min-w-32 p-2 text-sm font-medium">
                      {t.title}
                    </th>
                    <td
                      className={
                        "px-2 " +
                        (t.difficulty === "Easy"
                          ? "text-success"
                          : t.difficulty === "Hard"
                            ? "text-rose-400"
                            : "text-amber-400")
                      }
                    >
                      {t.difficulty}
                    </td>
                    {(["Solve", "Hint", "Solution"] as const).map((view) => (
                      <td key={view}>
                        <button
                          className="p-2 font-medium text-cyan hover:underline"
                          aria-expanded={selected === view}
                          aria-label={view + " · " + t.title}
                          onClick={() => open(selected === view ? null : { id: t.id, view })}
                        >
                          {view}
                        </button>
                      </td>
                    ))}
                    <td>
                      <button
                        disabled={mark.isPending}
                        className="p-3 text-cyan"
                        aria-label={"Bookmark · " + t.title}
                        aria-pressed={saved.includes(t.id)}
                        onClick={() => mark.mutate(t.id)}
                      >
                        <Bookmark size={16} fill={saved.includes(t.id) ? "currentColor" : "none"} />
                      </button>
                    </td>
                  </tr>
                </Fragment>
              );
            })}
          </tbody>
        </table>
      </div>
      {!list.length && <p>No matching problems. Change the search or filters.</p>}
      {last > 0 && (
        <div className="flex items-center justify-between">
          <button
            disabled={!current}
            className="disabled:opacity-40"
            onClick={() => {
              open(null);
              move(current - 1);
            }}
          >
            Previous problems
          </button>
          <span>
            {current + 1} / {last + 1}
          </span>
          <button
            disabled={current === last}
            className="disabled:opacity-40"
            onClick={() => {
              open(null);
              move(current + 1);
            }}
          >
            Next problems
          </button>
        </div>
      )}
      {panel &&
        tasks
          .filter((t) => t.id === panel.id)
          .map((t) => (
            <div className="space-y-3 border-t pt-4" key={t.id}>
              <div className="flex justify-between">
                <h3 className="font-semibold">
                  {panel.view} · {t.title}
                </h3>
                <button onClick={() => open(null)}>Close</button>
              </div>
              {panel.view === "Hint" ? (
                <p>{t.hint}</p>
              ) : panel.view === "Solution" ? (
                <Solution path={path} id={t.id} />
              ) : (
                <>
                  <p>{t.statement}</p>
                  <p className="text-muted-foreground">{t.bounds}</p>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      Sample input<pre className="overflow-auto">{t.sample.input}</pre>
                    </div>
                    <div>
                      Expected output<pre className="overflow-auto">{t.sample.output}</pre>
                    </div>
                  </div>
                  {editor(t)}
                </>
              )}
            </div>
          ))}
    </section>
  );
}

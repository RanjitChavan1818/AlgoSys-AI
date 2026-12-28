import { SearchComparison } from "./SearchLab";
import { ArrayGuide } from "./ArrayGuide";
import { ListComparison } from "./ListLab";
import { SortComparison } from "./SortLab";
import { useEffect, useState } from "react";
import { Link } from "@tanstack/react-router";
import { useQuery, useQueryClient, useMutation } from "@tanstack/react-query";
import {
  Table2,
  ScanLine,
  ListPlus,
  Sigma,
  Search,
  ArrowDownUp,
  RotateCw,
  ListTree,
  MoveHorizontal,
  PanelsTopLeft,
  TrendingUp,
  Hash,
  Grid2X2,
  Workflow,
  ChartNoAxesCombined,
  Terminal,
  Boxes,
  Equal,
  ArrowLeftRight,
  Split,
  Repeat,
  Braces,
  Calculator,
  Grid3X3,
  Layers,
  Timer,
  MemoryStick,
  Lightbulb,
  Bug,
  ArrowRight,
  Bookmark,
  Check,
  ChevronRight,
  Clock,
  GraduationCap,
  ArrowLeft,
  BookOpen,
  Target,
} from "lucide-react";
import { courseApi, userApi } from "@/services/api";
import type { Chapter, Course, Lesson } from "@/types/course";
import { Button } from "@/components/ui/button";
import { XpBar } from "@/components/game/XpBar";
import { DifficultyBadge, LoadingPage } from "@/components/learning/Common";
import { LessonTabs, FinalAssessment } from "./LessonTabs";
import { toast } from "sonner";

const arrayIcons = [
  Table2,
  ScanLine,
  ListPlus,
  Sigma,
  Search,
  ArrowDownUp,
  RotateCw,
  ListTree,
  Calculator,
  MoveHorizontal,
  PanelsTopLeft,
  TrendingUp,
  Hash,
  Grid2X2,
  Workflow,
  ChartNoAxesCombined,
];
const icons = [
  Terminal,
  Boxes,
  Equal,
  ArrowLeftRight,
  Split,
  Repeat,
  Braces,
  Calculator,
  Grid3X3,
  Layers,
  Timer,
  MemoryStick,
  Lightbulb,
  Bug,
];
const names = {
  arrays: "Arrays",
  strings: "Strings",
  searching: "Searching",
  stack: "Stack",
  queue: "Queue",
  trees: "Trees",
  graphs: "Graphs",
  hashing: "Hashing",
  dp: "Dynamic Programming",
  sorting: "Sorting",
  "linked-lists": "Linked Lists",
  fundamentals: "Programming Fundamentals",
} as const;
type CourseId = keyof typeof names;
function routeFor(id: CourseId) {
  return {
    arrays: arrayDestination,
    strings: stringDestination,
    searching: searchingDestination,
    stack: stackDestination,
    queue: queueDestination,
    trees: treesDestination,
    graphs: graphsDestination,
    hashing: hashingDestination,
    dp: dpDestination,
    sorting: sortingDestination,
    "linked-lists": linkedDestination,
    fundamentals: fundamentalDestination,
  }[id];
}
const gridFor = (course: CourseId) =>
  ({
    to: "/learn/$topicId",
    params: { topicId: course === "fundamentals" ? "programming-fundamentals" : course },
  }) as const;

function arrayDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/arrays/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function stringDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/strings/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function searchingDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/searching/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function linkedDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/linked-lists/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function stackDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/stack/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function queueDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/queue/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function treesDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/trees/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function graphsDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/graphs/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function hashingDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/hashing/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function dpDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/dp/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
function sortingDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/sorting/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
export { fundamentalDestination as destination };
function fundamentalDestination(chapter: string, lesson?: string) {
  return {
    to: "/learn/programming-fundamentals/$chapter",
    params: { chapter },
    search: lesson ? { lesson } : {},
  } as const;
}
export function resume(c: Chapter) {
  return (
    c.lessons.find((l) => l.current && (!l.completed || !l.aliases?.[0]?.includes("/"))) ??
    c.lessons.find((l) => l.visited && !l.completed) ??
    c.lessons.find((l) => !l.completed) ??
    c.lessons[0]!
  );
}
export function action(c: Chapter) {
  return c.progress === 100
    ? "Review Topic"
    : c.progress || c.lessons.some((l) => l.visited || l.previousParts)
      ? "Continue Learning"
      : "Start Learning";
}
function TopicCard({ c, course }: { c: Chapter; course: CourseId }) {
  const destination = routeFor(course);
  const modular = course !== "fundamentals";
  const Icon = (course === "strings" ? [Terminal,Braces,Workflow] : course === "arrays" ? [Boxes,ListPlus,Sigma,Calculator,MoveHorizontal,PanelsTopLeft,Hash,Grid2X2,Workflow] : modular ? arrayIcons : icons)[c.position - 1] ?? BookOpen;
  const count = c.lessons.reduce((n, l) => n + l.questions + l.tasks, 0);
  return (
    <Link
      {...destination(c.slug, resume(c).slug)}
      className="panel lift group flex min-w-0 flex-col p-5 hover:border-primary/60 focus-visible:ring-2"
    >
      <div className="flex items-center gap-3">
        <span className="grid size-11 place-items-center rounded-xl bg-primary/15 text-primary">
          <Icon size={22} />
        </span>
        <span className="mr-auto font-mono text-xs text-muted-foreground">
          TOPIC {String(c.position).padStart(2, "0")}
        </span>
        {c.level === "Easy to Medium" ||
        c.level === "Medium to Advanced" ||
        c.level === "Advanced" ||
        c.level === "Easy to Advanced" ? (
          <span className="text-xs font-semibold text-amber-400">{c.level}</span>
        ) : (
          <DifficultyBadge value={c.level} />
        )}
      </div>
      <h2 className="mt-5 text-lg font-semibold tracking-tight">{c.title}</h2>
      <p className="mt-1 mb-5 flex-1 text-sm leading-6 text-muted-foreground">{c.description}</p>
      <div className="mb-4 grid grid-cols-2 gap-y-2 text-xs text-muted-foreground">
        <span>{course === "strings" ? "Topic page" : <>{c.lessons.length} {course === "searching" || course === "arrays" || !modular && ["input-output","conditions","loops","functions","mathematics","patterns","recursion","time-complexity","space-complexity","problem-solving","debugging"].includes(c.slug)
          ? c.lessons.length === 1 ? "lesson" : "lessons" : "subtopics"}</>}</span>
        <span>{course === "searching" || course === "arrays" || course === "strings" ? c.lessons.reduce((n,l)=>n+l.questions,0)+" quiz questions" : count+" questions"}</span>
        {course !== "searching" && course !== "strings" && course !== "arrays" && (modular || !["variables-data-types", "operators", "input-output","conditions","loops","functions","mathematics","patterns","recursion","time-complexity","space-complexity","problem-solving","debugging"].includes(c.slug)) && <span className="flex items-center gap-1">
          <Clock size={13} />
          {c.minutes} min
        </span>}
        <span>
          {modular
            ? c.lessons.reduce((n, l) => n + l.tasks, 0) + " coding tasks"
            : c.xp
              ? c.xp + " XP"
              : "No XP reward"}
        </span>
      </div>
      <XpBar pct={c.progress} className="h-1.5" />
      <div className="mt-2 flex justify-between text-xs">
        <span className="text-cyan">{c.progress}% complete</span>
        <span className="text-muted-foreground">
          {c.progress === 100
            ? "Completed"
            : action(c) === "Start Learning"
              ? "Not started"
              : "In progress"}
        </span>
      </div>
      <div className="mt-4 flex items-center justify-center gap-2 rounded-lg border bg-background/40 p-2.5 text-sm font-medium group-hover:bg-primary/15">
        {action(c)}
        <ArrowRight size={15} />
      </div>
    </Link>
  );
}
function breadcrumbs(course: CourseId, title?: string, current?: string) {
  const gridLink = gridFor(course);
  return (
    <nav className="mb-5 flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
      <Link to="/learn" className="hover:text-cyan">
        Learn DSA
      </Link>
      <ChevronRight size={13} />
      <Link {...gridLink} className="hover:text-cyan">
        {names[course]}
      </Link>
      {title && (
        <>
          <ChevronRight size={13} />
          <span className="text-foreground">{title}</span>
          {current && <><ChevronRight size={13} /><span aria-current="page">{current}</span></>}
        </>
      )}
    </nav>
  );
}
type Props = {
  course?: CourseId;
  chapter?: string | undefined;
  lesson?: string | undefined;
};
export function CoursePage(props: Props) {
  const identity = useQuery({
    queryKey: ["course-identity"],
    queryFn: userApi.me,
    gcTime: 0,
    staleTime: 0,
    refetchOnWindowFocus: false,
    refetchOnMount: "always",
  });
  if (identity.isError) return <Link to="/login">Sign in again to load your course.</Link>;
  return identity.data && !identity.isFetching ? (
    <Module {...props} uid={identity.data.id} />
  ) : (
    <LoadingPage />
  );
}
function Module({ chapter, lesson, uid, course = "fundamentals" }: Props & { uid: string }) {
  const gridLink = gridFor(course),
    destination = routeFor(course);
  const modular = course !== "fundamentals";
  const crumb = (title?: string) => breadcrumbs(course, title);
  const prefix = modular ? course + "/" : "";
  const qc = useQueryClient();
  const [expanded, expand] = useState(false);
  const key = ["course", uid, prefix];
  const { data, error } = useQuery({ queryKey: key, queryFn: () => courseApi.outline(prefix) });
  function refresh() {
    void qc.invalidateQueries({ queryKey: key });
    for (const name of ["topics", "dashboard", "progress"])
      void qc.invalidateQueries({ queryKey: [name] });
  }
  if (error) return <p>Unable to load the course. Check your connection and refresh.</p>;
  if (!data) return <LoadingPage />;
  const all = data.chapters.flatMap((c) => c.lessons.map((l) => ({ c, l })));
  const done = all.filter(({ l }) => l.completed).length;
  const unlocked = all.length > 0 && done === all.length;
  const current = all.find(({ l }) => l.current);
  const last = (course === "searching" || course === "arrays" || course === "strings") && current?.l.completed && !unlocked
    ? all.slice(all.indexOf(current)+1).find(({l})=>!l.completed) ?? all.find(({l})=>!l.completed)
    : current;
  const pct = Math.floor((done * 100) / Math.max(1, all.length));
  if (!chapter)
    return (
      <>
        {crumb()}
        <section className="panel mb-6 bg-gradient-to-br from-primary/15 via-transparent to-cyan/5 p-5 md:p-7">
          <div className="mb-3 flex items-center gap-2 text-xs font-medium uppercase tracking-widest text-cyan">
            <GraduationCap size={18} />
            {course === "searching" || course === "sorting" || course==="dp"
              ? "Algorithms"
              : modular
                ? "Data structures"
                : "Foundation course"}
          </div>
          <div className="flex flex-wrap justify-between gap-3">
            <h1 className="text-2xl font-bold tracking-tight md:text-3xl">{names[course]}</h1>
            {last && (
              <Button asChild>
                <Link {...destination(last.c.slug, last.l.slug)}>
                  Resume lesson
                  <ArrowRight />
                </Link>
              </Button>
            )}
          </div>
          <p className="my-4 text-sm text-muted-foreground">
            {data.chapters.length} topics · {done} of {all.length} lessons completed · {pct}%
          </p>
          <XpBar pct={pct} className="h-2" />
          {modular && (
            <div className="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-xs text-muted-foreground">
              <span>
                <strong className="text-foreground">
                  {all.reduce((n, { l }) => n + l.solved.length, 0)} /{" "}
                  {all.reduce((n, { l }) => n + l.tasks, 0)}
                </strong>{" "}
                coding tasks solved
              </span>
              <span>
                <strong className="text-foreground">
                  {all.reduce((n, { l }) => n + (l.best ?? 0), 0)} /{" "}
                  {all.reduce((n, { l }) => n + l.questions, 0)}
                </strong>{" "}
                quiz answers correct · best attempts
              </span>
            </div>
          )}
        </section>
        {course === "arrays" && <ArrayGuide />}
        <div
          className={
            "grid gap-4 md:grid-cols-2 " + (course === "searching" ? "" : course === "arrays" ? "lg:grid-cols-3" : "xl:grid-cols-3")
          }
        >
          {data.chapters.map((c) => (
            <TopicCard course={course} key={c.slug} c={c} />
          ))}
        </div>
        {course === "searching" && <SearchComparison />}
        {course === "sorting" && <SortComparison />}
        {course === "linked-lists" && <ListComparison />}
        {!modular && (
          <section className="panel my-5 flex flex-wrap items-center justify-between gap-4 p-5">
            <div>
              <h2 className="font-semibold">Final assessment</h2>
              <p className="text-sm text-muted-foreground">
                {unlocked
                  ? "45 questions and 5 coding challenges"
                  : "Complete all lessons to unlock the final assessment."}
              </p>
            </div>
            {unlocked && (
              <Button asChild>
                <Link {...destination("final")}>Take assessment</Link>
              </Button>
            )}
          </section>
        )}
      </>
    );
  if (!modular && chapter === "final" && unlocked)
    return (
      <>
        {crumb("Final assessment")}
        <FinalAssessment runner={data.runner} uid={uid} />
      </>
    );
  const legacy = (course === "searching" || course === "arrays" || course === "strings") && chapter ? all.find(({l}) =>
    l.aliases?.some(a => lesson ? a === chapter + "/" + lesson : a.startsWith(chapter + "/"))) : undefined;
  const c = (lesson && legacy?.c) || data.chapters.find((x) => x.slug === chapter) || legacy?.c;
  const operators = !modular && chapter === "operators";
  const io = !modular && chapter === "input-output";
  const selected = lesson && legacy ? legacy.l.slug : io && lesson && ["parsing-collections", "decimals-and-escapes", "test-cases-and-validation"].includes(lesson)
    ? "streams-and-tokens"
    : operators && lesson === "masks-and-shifts" ? "arithmetic-and-division"
    : operators && lesson === "comparisons-and-short-circuits" ? "grouping-and-updates" : lesson;
  const l = c && (selected ? c.lessons.find((x) => x.slug === selected || x.aliases?.includes(selected)) : resume(c));
  if (!l || !c)
    return (
      <>
        {crumb()}
        <Link {...gridLink}>Lesson unavailable. Return to topics.</Link>
      </>
    );
  const idx = all.findIndex((x) => x.l === l);
  const prev = all[idx - 1],
    next = all[idx + 1];
  const localized = course === "strings" || course === "searching" || course === "arrays" || io || operators || (!modular && (c.slug === "variables-data-types" || !!l.aliases?.length));
  const reading = localized || (course === "fundamentals" && c.slug === "introduction");
  return (
    <>
      {breadcrumbs(course, c.title, localized && course!=="strings" ? l.title : undefined)}
      <div className="grid items-start gap-5 xl:grid-cols-[255px_minmax(0,1fr)]">
        <Button
          variant="outline"
          className="xl:hidden"
          aria-expanded={expanded}
          onClick={() => expand(!expanded)}
        >
          <BookOpen />
          {expanded ? "Hide outline" : "Course outline"} · {done}/{all.length}
        </Button>
        <aside
          className={
            "panel max-h-[65vh] overflow-y-auto xl:sticky xl:top-20 xl:block xl:max-h-[80vh] " +
            (expanded ? "block" : "hidden")
          }
        >
          <div className="sticky top-0 z-10 border-b bg-surface p-4 text-sm font-semibold">
            {names[course]}
            <div className="text-xs font-normal text-muted-foreground">{done}/{all.length} lessons complete</div>
            <XpBar pct={pct} className="mt-3 h-1.5" />
          </div>
          {data.chapters.map((ch) => (
            <details className="border-b last:border-none" key={ch.slug} open={ch === c}>
              <summary className="cursor-pointer px-4 py-3 text-sm font-medium">
                {ch.position}. {ch.title}
              </summary>
              {ch.lessons.map((x) => (
                <Link
                  key={x.slug}
                  aria-current={x === l ? "page" : undefined}
                  ref={x === l ? (node) => {
                    const outline = node?.closest("aside");
                    if (!node || !outline) return;
                    const y = node.getBoundingClientRect().top - outline.getBoundingClientRect().top;
                    if (y < 90 || y + node.offsetHeight > outline.clientHeight)
                      outline.scrollTop += y - outline.clientHeight / 2;
                  } : undefined}
                  onClick={() => expand(false)}
                  {...destination(ch.slug, x.slug)}
                  className={
                    "flex items-center gap-2 px-4 py-2.5 text-xs leading-5 hover:bg-muted " +
                    (x === l ? "bg-primary/15 text-cyan" : "text-muted-foreground")
                  }
                >
                  {x.completed ? (
                    <Check className="size-4 shrink-0 text-success" />
                  ) : (
                    <span className="size-2 shrink-0 rounded-full border" />
                  )}
                  {course==="strings" ? "Open topic" : x.title}
                  {!!x.previousParts && <small>{x.previousParts}/{x.aliases?.length} parts</small>}
                  {x.bookmarked && <Bookmark size={12} />}
                </Link>
              ))}
            </details>
          ))}
        </aside>
        <main className={"min-w-0 space-y-4 " + (reading ? "mx-auto w-full max-w-3xl" : "")}>
          {!reading && <>
          <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
            {c.level === "Easy to Medium" ||
            c.level === "Medium to Advanced" ||
            c.level === "Advanced" ||
            c.level === "Easy to Advanced" ? (
              <span className="text-xs font-semibold text-amber-400">{c.level}</span>
            ) : (
              <DifficultyBadge value={c.level} />
            )}
            <span>{c.progress}% complete</span>
            <span
              className="flex items-center gap-1"
              title="Best correct answers and verified coding passes divided by all questions and tasks"
            >
              <Target size={14} />
              {c.mastery}% mastery
            </span>
            <span>{l.minutes} min</span>
          </div>
          <h1 className="text-2xl font-bold">{c.title}</h1>
          </>}
          <Study
            prefix={prefix}
            key={prefix + c.slug + l.slug + (course==="strings" || course==="searching" ? lesson ?? "" : "")}
            chapter={c}
            lesson={(course==="strings" || course==="searching") && legacy && lesson ? {...l,initialSection:l.sections?.[chapter+"/"+lesson] ?? ""} : l}
            refresh={refresh}
            runner={data.runner}
            before={prev?.l.title}
          />
          <div className="flex flex-wrap justify-between gap-3">
            {prev ? (
              <Button asChild variant="outline">
                <Link {...destination(prev.c.slug, prev.l.slug)}>
                  <ArrowLeft />
                  {prev.c === c ? "Previous lesson" : "Previous topic"}
                </Link>
              </Button>
            ) : (
              <span />
            )}
            {next ? (
              <Button asChild>
                <Link {...destination(next.c.slug, next.l.slug)}>
                  {next.c === c ? "Next lesson" : "Next topic"}
                  <ArrowRight />
                </Link>
              </Button>
            ) : (
              <Button asChild>
                <Link {...gridLink}>Course overview</Link>
              </Button>
            )}
          </div>
          {!reading && <div className="flex justify-between gap-3 text-xs text-cyan">
            {[c.position - 2, c.position].map((i) => {
              const x = data.chapters[i];
              return x ? (
                <Link key={i} {...destination(x.slug, resume(x).slug)}>
                  {i < c.position - 1 ? "← " : ""}
                  {x.title}
                  {i > c.position - 1 ? " →" : ""}
                </Link>
              ) : (
                <span key={i} />
              );
            })}
          </div>}
        </main>
      </div>
    </>
  );
}
function Study({
  prefix,
  chapter,
  lesson,
  refresh,
  runner,
  before,
}: {
  prefix: string;
  chapter: Chapter;
  lesson: Lesson;
  refresh: () => void;
  runner: boolean;
  before: string | undefined;
}) {
  const path = prefix + chapter.slug + "/" + lesson.slug + "/";
  const { data, error } = useQuery({
    queryKey: ["lesson", path],
    queryFn: () => courseApi.detail(path),
  });
  const save = useMutation({
    mutationFn: (action: "complete" | "bookmark" | "visit") =>
      courseApi.update(path, action, !lesson.bookmarked),
    onSuccess: () => refresh(),
    onError: () => toast.error("Could not save lesson progress."),
  });
  const visit = save.mutate;
  useEffect(() => {
    visit("visit");
  }, [visit, path]);
  if (error) return <p>Could not load this lesson.</p>;
  if (!data) return <LoadingPage />;
  return (
    <>
      <div className="flex flex-wrap items-center justify-between gap-2">
        {prefix === "searching/" || prefix === "strings/" || prefix === "arrays/" || !prefix && (lesson.aliases?.length || ["introduction", "variables-data-types", "operators", "input-output"].includes(chapter.slug)) ?
          <h1 className="text-2xl font-bold tracking-tight md:text-3xl">{lesson.title}</h1> :
          <h2 className="text-lg font-medium text-cyan">{lesson.title}</h2>}
        <Button
          variant="outline"
          size="sm"
          disabled={save.isPending}
          onClick={() => save.mutate("bookmark")}
        >
          <Bookmark fill={lesson.bookmarked ? "currentColor" : "none"} />
          {lesson.bookmarked ? "Saved" : "Bookmark"}
        </Button>
      </div>
      <LessonTabs {...{ path, chapter, lesson, data, runner, refresh, before }} />
      <Button
        variant="secondary"
        disabled={lesson.completed || save.isPending}
        onClick={() => save.mutate("complete")}
      >
        <Check />
        {lesson.completed ? "Lesson completed" : "Mark lesson complete"}
      </Button>
    </>
  );
}

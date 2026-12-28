import { useRef } from "react";
import { StructureLab } from "./StructureLab";
import { lessonContext } from "@/lib/tutor-policy";
import { ListLab } from "./ListLab";
import { SortLab } from "./SortLab";
import { lazy, Suspense, useState, useEffect } from "react";
import { ClientOnly, Link } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BookOpen, Play, MessageCircle, Check } from "lucide-react";
import { Button } from "@/components/ui/button";
import type { Chapter, Lesson, Detail, Question, Task, Result } from "@/types/course";
import { courseApi, aiApi, problemsApi } from "@/services/api";
import { SearchLab, SearchComparison } from "./SearchLab";
import { StringSheet } from "./StringSheet";
import { StringLab } from "./StringLab";
import { ArrayLab } from "./ArrayLab";
import { Trace, Source, Lab } from "./Trace";
import { destination } from "./CoursePage";
import { LessonReader } from "./LessonReader";

const Editor = lazy(() => import("@/components/practice/CodeEditor"));
type Props = {
  path: string;
  chapter: Chapter;
  lesson: Lesson;
  data: Detail;
  runner: boolean;
  refresh: () => void;
  before: string | undefined;
};
const field = "w-full rounded-lg border bg-background px-3 py-2 text-sm";
const error = "text-sm text-destructive";
function Tutor({
  chapter,
  lesson,
  data,
  code,context,
}: {
  context:string;
  chapter: Chapter;
  lesson: Lesson;
  data: Detail;
  code: string;
}) {
  const [query, set] = useState("");
  const relevant = lessonContext(
    query,
    lesson.title + " " + chapter.title + " " + (data.dsa?.mode ?? "")+" "+(data.lab??"")+" "+(context.startsWith("{")?context.split(",")[0]:""),
    data.theory,
  );
  const ask = useMutation({
    mutationFn: () =>
      aiApi.askAITutor({
        topic: relevant ? lesson.title : "general",
        difficulty:
          chapter.level === "Easy to Medium"
            ? "Medium"
            : chapter.level === "Medium to Advanced" ||
                chapter.level === "Advanced" ||
                chapter.level === "Easy to Advanced"
              ? "Hard"
              : chapter.level,
        history: [],
        message: relevant
          ? (
              query +
              "\nLesson: " +
              data.theory + (data.readings ? "" : "\nComplexity: "+data.cost)+"\nCurrent activity: "+context +
              (/code|mistake|line/i.test(query) ? "\nCode: " + code : "")
            ).slice(0, 12000)
          : query,
      }),
  });
  return (
    <details className="text-sm">
      <summary className="inline-flex cursor-pointer items-center gap-2 rounded-lg border px-3 py-2 font-medium hover:bg-muted"><MessageCircle size={16}/>Ask AI Tutor</summary>
      <div className="my-3 flex flex-wrap gap-2">
        {[
          "Explain this concept",
          "Explain code line by line",
          "Give another example",
          "Clear my doubt",
          "Give me a hint",
          "Generate practice questions",
          "Explain my mistake",
          "Interview preparation",
        ].map((x) => (
          <button
            key={x}
            className="rounded-full border px-3 py-1 text-xs hover:border-primary"
            onClick={() => set(x)}
          >
            {x}
          </button>
        ))}
      </div>
      <textarea
        className={field}
        aria-label="Ask a question"
        value={query}
        onChange={(e) => set(e.target.value)}
      />
      <Button
        className="mt-2"
        disabled={!query.trim() || ask.isPending}
        onClick={() => ask.mutate()}
      >
        <MessageCircle />
        {ask.isPending ? "Asking…" : "Ask tutor"}
      </Button>
      {ask.data && <p className="mt-3 whitespace-pre-wrap break-words">{ask.data}</p>}
      {ask.isError && (
        <p className={error}>Tutor unavailable. Check the server’s AI gateway configuration.</p>
      )}
    </details>
  );
}
function Assessment({
  questions,
  path,
  refresh,
}: {
  questions: Question[];
  path: string;
  refresh: () => void;
}) {
  const [answers, pick] = useState<Record<number, number>>({});
  const [batch, go] = useState(0);
  const size = (path.startsWith("strings/") || path.startsWith("searching/")) ? 5 : questions.length;
  const grade = useMutation({
    mutationFn: () =>
      courseApi.grade(
        path,
        questions.map((_, i) => answers[i]!),
      ),
    onSuccess: () => refresh(),
  });
  const result = grade.data;
  return (
    <div className="space-y-5">
      {result && (
        <div className="rounded-lg border bg-cyan/5 p-4">
          <h3 className="font-semibold text-cyan">
            {result.correct} / {result.total} correct · {result.score}%
          </h3>
          {result.analysis?.map((a) => (
            <div key={a.chapter} className="mt-2 flex flex-wrap gap-2 text-xs">
              {a.chapter.replaceAll("-", " ")} · {a.correct}/{a.total}{" "}
              {a.revise.length === 0
                ? "✓ Strength"
                : [...new Set(a.revise)].map((slug) => (
                    <Link
                      className="text-cyan underline"
                      key={slug}
                      {...destination(a.chapter, slug)}
                    >
                      Review {slug.replaceAll("-", " ")}
                    </Link>
                  ))}
            </div>
          ))}
        </div>
      )}
      {questions.length>size && <div className="flex flex-wrap gap-2">
        {Array.from({length:Math.ceil(questions.length/size)},(_,i)=>
          <Button key={i} size="sm" variant={batch===i?"secondary":"outline"} onClick={()=>go(i)}>
            {i*size+1}–{Math.min((i+1)*size,questions.length)}
          </Button>)}
      </div>}
      {questions.map((q, i) => {
        if(i<batch*size || i>=(batch+1)*size)return null;
        const feedback = result?.feedback[i];
        return (
          <fieldset key={i} disabled={!!result || grade.isPending} className="min-w-0 space-y-2">
            <legend className="mb-2 w-full whitespace-pre-wrap break-words text-sm font-medium">
              <span className="mb-2 block text-xs text-cyan">
                {i + 1} · {q.kind}
              </span>
              {q.title}
            </legend>
            {q.options.map((x, j) => (
              <label
                key={j}
                className={
                  "flex cursor-pointer items-start gap-3 rounded-lg border p-3 text-sm " +
                  (feedback?.answer === j
                    ? "border-success bg-success/10"
                    : answers[i] === j
                      ? feedback
                        ? "border-destructive"
                        : "border-primary"
                      : "hover:bg-muted")
                }
              >
                <input
                  className="mt-1 accent-primary"
                  type="radio"
                  name={path + i}
                  checked={answers[i] === j}
                  onChange={() => pick({ ...answers, [i]: j })}
                />
                <span className="whitespace-pre-wrap break-all font-mono">
                  {x || "(blank line)"}
                </span>
              </label>
            ))}
            {feedback && (
              <p className="whitespace-pre-wrap break-words text-sm leading-6 text-muted-foreground">
                {answers[i] === feedback.answer ? "Correct. " : "Review the highlighted answer. "}
                {feedback.reason}
              </p>
            )}
          </fieldset>
        );
      })}
      {grade.isError && <p className={error}>Could not record this attempt. Please retry.</p>}
      {result ? (
        <Button
          onClick={() => {
            go(0);
            pick({});
            grade.reset();
          }}
        >
          Retry assessment
        </Button>
      ) : (
        <Button
          disabled={grade.isPending || Object.keys(answers).length !== questions.length}
          onClick={() => grade.mutate()}
        >
          Submit answers · {Object.keys(answers).length}/{questions.length}
        </Button>
      )}
    </div>
  );
}
function EditorPanel({
  path,
  runner,
  initial,
  language,
  stdin = "",
  task,
  refresh,
}: {
  path: string;
  runner: boolean;
  initial: string;
  language: string;
  stdin?: string;
  task?: Task;
  refresh: () => void;
}) {
  const [code, edit] = useState(initial),
    [input, set] = useState(stdin);
  const run = useMutation({
    mutationFn: () =>
      courseApi.run(path, {
        action: task ? "submit" : "run",
        language,
        code,
        stdin: input,
        ...(task ? { task: task.id } : {}),
      }),
    onSuccess: (r) => {
      if (r.accepted) refresh();
    },
  });
  const fallback = (
    <textarea
      className={field + " min-h-56 font-mono"}
      spellCheck={false}
      aria-label="Code"
      value={code}
      onChange={(e) => { edit(e.target.value); run.reset(); }}
    />
  );
  return (
    <section className="space-y-3">
      <h4 className="font-medium">Try it yourself · {language}</h4>
      <ClientOnly fallback={fallback}>
        <Suspense fallback={fallback}>
          <Editor
            language={
              language === "C++"
                ? "cpp"
                : language === "C"
                  ? "c"
                  : language === "Java"
                    ? "java"
                    : "python"
            }
            value={code}
            onChange={(v) => {
              edit(v);
              run.reset();
            }}
          />
        </Suspense>
      </ClientOnly>
      {!task && (
        <textarea
          className={field}
          aria-label="Standard input"
          placeholder="Standard input"
          value={input}
          onChange={(e) => set(e.target.value)}
        />
      )}
      <div className="flex gap-2">
        <Button
          disabled={(language !== "Python" && !runner) || !code.trim() || run.isPending}
          onClick={() => run.mutate()}
        >
          <Play />
          {task ? "Submit solution" : "Run code"}
        </Button>
        <Button
          variant="ghost"
          onClick={() => {
            edit(initial);
            run.reset();
          }}
        >
          Reset code
        </Button>
      </div>
      {language !== "Python" && !runner && (
        <p className="text-xs text-muted-foreground">
          Live execution for {language} requires a connected isolated judge. Switch to Python to run locally.
        </p>
      )}
      {run.isError && (
        <p className={error}>No verified result. Check your connection or the judge.</p>
      )}
      {run.data?.visible ? (
        <section aria-live="polite" className="space-y-2 text-sm">
          <strong>Judge results · {run.data.passed} passed · {run.data.total! - run.data.passed!} failed</strong>
          {run.data.visible.map((row, i) => (
            <div key={i} className="border-l-2 border-primary pl-3">
              <p>Sample {i+1} · {row.passed ? "Passed" : "Failed"}</p>
              <pre className="overflow-auto">{`Input: ${row.input}\nExpected: ${row.expected}\n${row.exitCode ? "Execution error" : "Actual"}: ${row.actual || "(empty)"}`}</pre>
            </div>
          ))}
          <p>Totals include hidden tests. Only public samples are shown.</p>
        </section>
      ) : run.data && (
        <pre className="overflow-auto rounded border p-3">
          {task
            ? (run.data.accepted ? "Accepted" : "Not accepted") +
              " · " +
              run.data.passed +
              "/" +
              run.data.total +
              " tests passed\nSample output\n" +
              run.data.sampleOutput
            : "Exit " + run.data.exitCode + "\n" + run.data.output}
        </pre>
      )}
      {run.data?.solution && (
        <details>
          <summary>Reference solution</summary>
          <Source code={run.data.solution} />
        </details>
      )}
    </section>
  );
}
function Related({ id }: { id: string }) {
  const { data } = useQuery({
    queryKey: ["course-related", id],
    queryFn: () => problemsApi.get(id),
  });
  return (
    <Link
      className="block text-cyan hover:underline"
      to="/practice/$problemId"
      params={{ problemId: id }}
    >
      {data?.title ?? id} · Practice &amp; submission history →
    </Link>
  );
}
function Practice({
  tasks,
  runner,
  path,
  solved,
  refresh,
  level,onTask,
}: {
  onTask?:(s:string)=>void;
  tasks: Task[];
  runner: boolean;
  path: string;
  solved: string[];
  refresh: () => void;
  level: string;
}) {
  const [idx, select] = useState(0);
  const [showAll, expand] = useState(false);
  const arrays = path.startsWith("arrays/");
  const task = tasks[idx]!;
  useEffect(()=>{onTask?.(task.title+" "+task.statement+" "+task.bounds+" Hint: "+task.hint)},[task,onTask]);
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2">
        {(arrays && !showAll ? tasks.slice(0,3) : tasks).map((t, i) => (
          <Button
            key={t.id}
            size="sm"
            className={arrays ? "h-auto max-w-full whitespace-normal" : undefined}
            variant={idx === i ? "default" : "outline"}
            onClick={() => select(i)}
          >
            {solved.includes(t.id) && <Check />}{arrays ? t.title : "Task "+(i+1)}
          </Button>
        ))}
      </div>
      {arrays && !showAll && tasks.length>3 && <Button variant="ghost" onClick={()=>expand(true)}>Show all {tasks.length} problems</Button>}
      <h3 className="font-semibold">{task.title}</h3>
      <p className="text-sm text-muted-foreground">
        {task.difficulty ?? level} ·{" "}
        {task.statement
          ? task.statement + " " + task.bounds
          : "Input is one integer n, 1 ≤ n ≤ " + task.limit + "."}{" "}
        Print the requested result without prompts.
      </p>
      {[task.sample, ...(task.extraSample ? [task.extraSample] : [])].map((sample, index) => (
        <div key={index} className="grid grid-cols-2 gap-3">
          {[sample.input, sample.output].map((v, i) => (
            <div className="min-w-0 rounded-lg border p-3" key={i}>
              <p className="text-xs text-muted-foreground">
                Sample {task.extraSample ? index + 1 : ""} {i ? "output" : "input"}
              </p>
              <pre className="mt-2 overflow-auto">{v || "(blank line)"}</pre>
            </div>
          ))}
        </div>
      ))}
      <details>
        <summary className="cursor-pointer text-sm text-cyan">Hint</summary>
        <p className="text-sm">{task.hint}</p>
      </details>
      <EditorPanel
        key={task.id}
        {...{ path, task, runner, refresh }}
        language="Python"
        initial={task.id === "fix-sumrangen-to-total-1-through-n-inclusive" ? "n = int(input())\nprint(sum(range(n)))" :
          task.id === "fix-n-18-to-accept-age-18-too-print-true-or-false" ? "n = int(input())\nprint(n > 18)" :
          task.statement ? "" : "n = int(input())\n"}
      />
    </div>
  );
}
export function FinalAssessment({ runner, uid }: { runner: boolean; uid: string }) {
  const qc = useQueryClient();
  const key = ["final", uid];
  const { data, error } = useQuery({ queryKey: key, queryFn: courseApi.final });
  if (error) return <p>Assessment unavailable.</p>;
  if (!data) return <p>Loading assessment…</p>;
  const solved = data.problems.filter((p) => p.passed).map((p) => p.id);
  const refresh = () => {
    void qc.invalidateQueries({ queryKey: key });
    void qc.invalidateQueries({ queryKey: ["course", uid] });
  };
  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <h1 className="text-2xl font-semibold">Final assessment</h1>
      <p>
        Latest written score ·{" "}
        {data.last ? data.last.correct + "/" + data.last.total : "No attempt"} · Coding ·{" "}
        {solved.length}/{data.problems.length} verified
      </p>
      <details className="panel p-5">
        <summary className="mb-4 cursor-pointer">Coding challenges</summary>
        <Practice
          path="final/"
          runner={runner}
          tasks={data.problems}
          solved={solved}
          level="Mixed"
          refresh={refresh}
        />
      </details>
      <div className="panel p-5">
        <Assessment path="final/" questions={data.questions} refresh={refresh} />
      </div>
    </div>
  );
}
export function LessonTabs({ path, chapter, lesson, data, runner, refresh, before }: Props) {
  const [step,setStep]=useState(""),[practice,setPractice]=useState("");
  const [practiceOpened, setPracticeOpened] = useState(false);
  const [tab, choose] = useState("Learn"),
    [idx, select] = useState(0);
  const [language, change] = useState<"Python" | "Java" | "C" | "C++">("Python");
  const example = data.examples[idx]!;
  const [portableIndex, setPortableIndex] = useState(0);
  const guide = data.dsa ?? data.linked ?? data.sorting ?? data.search;
  const companion = guide?.portable[portableIndex];
  const practiceLink=useRef<(name:string)=>void>(null);
  const hasSheet=(path.startsWith("strings/") || path.startsWith("searching/"));
  const [caseIndex, chooseCase] = useState(()=>Math.max(0,data.readings?.Python.cases?.findIndex(c=>c.key===lesson.initialSection)??0));
  useEffect(()=>{
    if(hasSheet && lesson.initialSection==="practice")
      document.getElementById("string-practice")?.scrollIntoView({block:"start"});
  },[hasSheet,lesson.initialSection]);
  const reading = data.readings?.[language];
  const selectedCase = reading?.cases?.[caseIndex];
  const variant = reading && selectedCase ? { ...reading, ...selectedCase } : reading;
  const code = variant?.code ?? (
    language === "Python"
      ? example.code
      : (companion?.code[language] ?? data.translations[language]));
  const output = variant?.output ?? (
    language === "Python" ? example.output : (companion?.output ?? data.translations.output));
  const question = data.questions[0]!;
  const page = variant ?? data.reading;
  if (page) {
    const languages = ["Python", "C", "C++", "Java"] as const;
    const tutorData = variant ? { ...data, theory: [
      variant.lead, ...variant.blocks.map(block => [block.heading, block.text, block.formula, block.table?.flat().join(" ")].join(" ")),
      variant.title, variant.intro, selectedCase?.details?.flat().join(" "), variant.explanation,
    ].join("\n") } : data;
    return (
      <LessonReader
        caseIndex={caseIndex}
        chooseCase={chooseCase}
        jumpToProblem={name=>practiceLink.current?.(name)}
        page={page}
        localized={!!variant}
        {...{ language, change, code, output }}
        languages={languages.filter(name => data.readings ? data.readings[name]?.code : name === "Python" || data.translations[name])}
        tutor={<Tutor key={variant ? language + caseIndex : "Learn"} context={variant ? language : "Learn"} data={tutorData} {...{ chapter, lesson, code }} />}
        editor={(hasSheet || language === "Python" || runner) &&
          <EditorPanel key={language + caseIndex} initial={code} stdin={page.stdin ?? ""} {...{ path, runner, language, refresh }} />}
        trace={!variant && <Trace example={example} />}
      >
        {path.startsWith("arrays/") && data.lab && <>
          <ArrayLab key={lesson.slug} defaultMode={data.lab} language={language} />
          <nav className="flex flex-wrap gap-4 text-sm text-cyan">
            {chapter.slug==="two-pointers" && <>
              <Link to="/learn/arrays/$chapter" params={{chapter:"operations"}} search={{lesson:"array-manipulation"}}>Reverse and move zeros →</Link>
              <Link to="/learn/arrays/$chapter" params={{chapter:"advanced"}} search={{lesson:"advanced-array-problem-solving"}}>Trapped rain water →</Link>
            </>}
            <Link to="/practice">Browse all practice problems →</Link>
            {chapter.slug === "hashing" && <Link to="/learn/$topicId" params={{topicId:"hashing"}}>Hash functions and collisions →</Link>}
            {chapter.slug === "matrices" && <Link to="/learn/$topicId" params={{topicId:"searching"}}>Searching →</Link>}
            {chapter.slug === "advanced" && <Link to="/learn/$topicId" params={{topicId:"sorting"}}>Sorting →</Link>}
            {chapter.slug === "subarrays" && <Link to="/learn/$topicId" params={{topicId:"dp"}}>Dynamic Programming →</Link>}
          </nav>
        </>}
        {variant && lesson.slug === "storage-mutation-and-swaps" && <Lab id={chapter.position} />}
        {variant && ["one-decision-or-several", "for-loops-and-ranges", "definitions-and-calls"].includes(lesson.slug) && (
          <details>
            <summary className="cursor-pointer font-medium">
              {chapter.slug === "conditions" ? "Explore grade boundaries" :
               chapter.slug === "loops" ? "Explore a running total" : "Follow a function call"}
            </summary>
            <Lab id={chapter.position} />
          </details>
        )}
        {variant && lesson.slug === "arithmetic-and-division" && (
          <details>
            <summary className="cursor-pointer font-medium">Explore bitwise XOR</summary>
            <Lab id={chapter.position} />
          </details>
        )}
        {page.searchPage && data.interviews?.length ? <details className="space-y-3">
          <summary className="cursor-pointer font-medium">More interview questions ({data.interviews.length})</summary>
          {data.interviews.map(([prompt,answer])=><details key={prompt}>
            <summary className="cursor-pointer text-cyan">{prompt}</summary>
            <p>{answer}</p>
          </details>)}
        </details> : null}
        {hasSheet ? <StringSheet practiceLink={practiceLink} tasks={data.problems} {...{path,lesson,refresh}}
          editor={task=><EditorPanel key={task.id} initial="" language="Python" {...{path,runner,task,refresh}}/>}
        /> : data.problems.length > 0 && (
          <details onToggle={event => {
            if (event.currentTarget.open) setPracticeOpened(true);
          }}>
            <summary className="cursor-pointer font-medium">Related problems · {data.problems.length}</summary>
            {practiceOpened && <Practice onTask={setPractice} tasks={data.problems} {...{ path, runner, refresh }}
              solved={lesson.solved} level={chapter.level} />}
          </details>
        )}
        {data.related.map(id => <Related key={id} id={id} />)}
        <details>
          <summary className="cursor-pointer font-medium">Check your understanding · {data.questions.length} questions</summary>
          <Assessment questions={data.questions} {...{ path, refresh }} />
        </details>
      </LessonReader>
    );
  }
  const examples = (
    <div className="flex flex-wrap gap-2">
      {data.examples.map((ex, i) => (
        <Button
          key={i}
          size="sm"
          variant={i === idx ? "secondary" : "ghost"}
          onClick={() => select(i)}
        >
          {data.lab && ex.label
            ? ex.label
            : (["Core example", "Worked task", "Further practice"][i] ?? ex.label)}
        </Button>
      ))}
    </div>
  );
  return (
    <div className="space-y-4 text-sm leading-6">
      <div className="flex flex-wrap gap-1 rounded-xl border bg-surface p-1.5">
        {["Learn", "Visualize", "Practice", "Quiz", "Interview"].map((t) => (
          <Button
            key={t}
            size="sm"
            variant={tab === t ? "default" : "ghost"}
            onClick={() => choose(t)}
          >
            {t}
          </Button>
        ))}
      </div>
      <div className="panel min-w-0 space-y-5 p-4 md:p-6">
        {tab === "Learn" && (
          <>
            <p className="text-xs text-muted-foreground">
              Prerequisite · {before ?? "No prior programming experience"}
            </p>
            <div className="rounded-lg border-l-2 border-primary bg-primary/5 p-4">
              <h3 className="mb-2 flex items-center gap-2 font-semibold">
                <BookOpen size={16} />
                Learning objectives
              </h3>
              {chapter.description} By the end, you should be able to answer “{question.title}”
            </div>
            {data.dsa ? (
              <div className="space-y-3 text-base leading-8">
                {data.theory.split("\n").map((paragraph, i) => (
                  <p key={i}>{paragraph}</p>
                ))}
              </div>
            ) : (
              <p className="text-base leading-8">{data.theory}</p>
            )}
            {data.lab === "queue" && chapter.slug === "algorithms" && (
              <div className="flex flex-wrap gap-4 text-cyan">
                <Link to="/learn/trees/$chapter" params={{ chapter: "traversal" }}>
                  Tree traversal
                </Link>
                <Link to="/learn/$topicId" params={{ topicId: "graphs" }}>
                  Explore Graphs
                </Link>
              </div>
            )}
            {data.lab === "trees" && chapter.slug === "advanced" && (
              <Link className="text-cyan" to="/learn/sorting/$chapter" params={{ chapter: "heap" }}>
                Heap Sort
              </Link>
            )}
            {guide && (
              <>
                <h3 className="font-semibold">Algorithm and pseudocode</h3>
                <Source code={guide.algorithm} />
                <p>{data.cost}</p>
                {data.dsa && (
                  <>
                    <h3 className="font-semibold">Structure diagram</h3>
                    <Source code={data.dsa.diagram} />
                  </>
                )}
                {data.linked && (
                  <>
                    <h3 className="font-semibold">Node layout · conceptual addresses</h3>
                    <Source code={data.linked.diagram} />
                    {data.linked.methods.map(([name, desc]) => (
                      <details key={name}>
                        <summary className="cursor-pointer text-cyan">{name}</summary>
                        <p>{desc}</p>
                      </details>
                    ))}
                  </>
                )}
                {data.search && <SearchComparison />}
              </>
            )}
            {data.lab === "str-dp" && (
              <Link className="text-cyan" to="/learn/$topicId" params={{ topicId: "dp" }}>
                Explore Dynamic Programming →
              </Link>
            )}
            {data.lab && chapter.slug === "sorting" && (
              <div className="flex flex-wrap gap-4 text-cyan">
                <Link to="/learn/$topicId" params={{ topicId: "sorting" }}>
                  Sorting module →
                </Link>
                <Link to="/visualizer">Sorting visualizer →</Link>
              </div>
            )}
            <div className="rounded-lg bg-muted/40 p-4">
              <h3 className="mb-1 font-semibold">In practice</h3>
              {data.application}
            </div>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h3 className="text-base font-semibold">Syntax and examples</h3>
              <select
                className="rounded-lg border bg-surface px-3 py-2"
                aria-label="Programming language"
                value={language}
                onChange={(e) => change(e.target.value as typeof language)}
              >
                {["Python", "Java", "C++", "C"].map((x) => (
                  <option key={x}>{x}</option>
                ))}
              </select>
            </div>
            {language === "Python" ? (
              examples
            ) : guide ? (
              <div className="flex flex-wrap gap-2">
                {guide.portable.map((d, i) => (
                  <Button
                    key={d.title}
                    size="sm"
                    variant={i === portableIndex ? "secondary" : "ghost"}
                    onClick={() => setPortableIndex(i)}
                  >
                    {d.title}
                  </Button>
                ))}
              </div>
            ) : (
              <p className="text-xs text-muted-foreground">
                Companion example for this chapter · {language}
              </p>
            )}
            {language === "Python" && example.label && (
              <p>
                {example.label}
                {example.stdin && (
                  <>
                    {" "}
                    · Input <code className="whitespace-pre-wrap">{example.stdin}</code>
                  </>
                )}
              </p>
            )}
            <Source code={code} />
            {language !== "Python" && companion && (
              <>
                <details>
                  <summary className="cursor-pointer font-semibold">Line by line</summary>
                  <ol>
                    {companion.notes.map((note, i) => (
                      <li key={i}>
                        {i + 1} · {note}
                      </li>
                    ))}
                  </ol>
                </details>
                <p>
                  <strong>Dry run</strong> · {companion.run}
                </p>
              </>
            )}
            <div>
              <h4 className="text-xs text-muted-foreground">Expected output</h4>
              <pre className="overflow-auto p-2 text-cyan">{output || "(blank line)"}</pre>
            </div>
            {language === "Python" && (
              <>
                <p>
                  {guide
                    ? example.explanation
                    : idx === 0
                      ? data.note
                      : (example.explanation ?? (data.problems[idx - 1] ?? data.problems[0])?.hint)}
                </p>
                <details>
                  <summary className="cursor-pointer font-semibold">Line by line</summary>
                  <ol className="mt-3 space-y-2">
                    {example.lines.map((note, i) => (
                      <li className="flex gap-3" key={i}>
                        <span className="font-mono text-cyan">{i + 1}</span>
                        <span className="min-w-0 break-words">{note}</span>
                      </li>
                    ))}
                  </ol>
                </details>
                {!guide && idx === 0 && (
                  <p>
                    <strong>Cost of the core example · </strong>
                    {data.cost}
                  </p>
                )}
                <Button variant="outline" onClick={() => choose("Visualize")}>
                  Trace execution
                  <Play />
                </Button>
              </>
            )}
            <details>
              <summary className="cursor-pointer font-medium text-cyan">Open code editor</summary>
              <EditorPanel
                key={language + idx + "-" + portableIndex}
                path={path}
                runner={runner}
                initial={code}
                stdin={language === "Python" ? example.stdin : ""}
                language={language}
                refresh={refresh}
              />
            </details>
            {guide ? (
              guide.mistakes.map(([bad, fix, why]) => (
                <details key={bad}>
                  <summary className="cursor-pointer font-semibold">Common mistake · {why}</summary>
                  <p>Incorrect</p>
                  <Source code={bad!} />
                  <p>Correction</p>
                  <Source code={fix!} />
                </details>
              ))
            ) : (
              <>
                {" "}
                <h3 className="font-semibold">Common mistake · {chapter.title}</h3>
                <Source code={data.bad} />
                <p>{data.why}</p>
                <Source code={data.fix} />
              </>
            )}
            <div className="border-t pt-4">
              <strong>Revision note</strong>
              <p>{data.note}</p>
            </div>
          </>
        )}
        {tab === "Visualize" && (
          <>
            {data.dsa ? (
              <StructureLab onStep={setStep} key={data.dsa.mode} initial={data.dsa.mode} />
            ) : data.linked ? (
              <ListLab key={data.linked.mode} initial={data.linked.mode} />
            ) : data.sorting ? (
              <SortLab algorithm={data.sorting.id} />
            ) : data.lab?.startsWith("search-") ? (
              <SearchLab key={data.lab} initial={data.lab.slice(7)} />
            ) : data.lab?.startsWith("str-") ? (
              <StringLab mode={data.lab.slice(4)} />
            ) : (
              data.lab && <ArrayLab defaultMode={data.lab} />
            )}
            {examples}
            <p>Recorded Python dry run {example.stdin && "· input " + example.stdin}</p>
            <Trace key={idx} example={example} />
            {!data.lab && <Lab id={chapter.position} />}
          </>
        )}
        {tab === "Practice" && (
          <>
            <Practice
              onTask={setPractice} tasks={data.problems}
              {...{ path, runner, refresh }}
              solved={lesson.solved}
              level={chapter.level}
            />
            {data.related.map((id) => (
              <Related key={id} id={id} />
            ))}
          </>
        )}
        {tab === "Quiz" && (
          <>
            <p>
              Best result ·{" "}
              {lesson.best === null ? "No attempts" : lesson.best + "/" + lesson.questions}
            </p>
            <Assessment questions={data.questions} {...{ path, refresh }} />
          </>
        )}
        {tab === "Interview" &&
          guide &&
          guide.interviews.map(([q, a]) => (
            <details key={q}>
              <summary className="cursor-pointer font-semibold">{q}</summary>
              <p className="py-3">{a}</p>
            </details>
          ))}
        {tab === "Interview" && !guide && (
          <>
            <details>
              <summary className="cursor-pointer font-medium">{question.title}</summary>
              <p className="py-3">{data.theory}</p>
            </details>
            <details>
              <summary className="cursor-pointer font-medium">
                How would you explain this code in a review?
              </summary>
              <Source code={data.examples[0]!.code} />
              <p>{data.note}</p>
            </details>
            <details>
              <summary className="cursor-pointer font-medium">
                What would you change in this snippet?
              </summary>
              <Source code={data.bad} />
              <p>{data.why}</p>
              <Source code={data.fix} />
            </details>
          </>
        )}
      </div>
      <Tutor context={tab==="Visualize"?step:tab==="Practice"?practice:tab} {...{ chapter, lesson, data, code }} />
    </div>
  );
}

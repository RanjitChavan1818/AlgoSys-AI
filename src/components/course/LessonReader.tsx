import { SearchLab } from "./SearchLab";
import { lazy, Suspense, useState, type ReactNode } from "react";
import { ArrowRight, Diamond } from "lucide-react";
import type { Detail } from "@/types/course";
import { StringLab } from "./StringLab";
import { Source } from "./Trace";

const WorkshopLab = lazy(() => import("./WorkshopLab"));
const MathBlock = lazy(() => import("./MathBlock"));
const StudyExplorer = lazy(() => import("./StudyExplorer"));
const ComplexityLab = lazy(() => import("./ComplexityLab"));

type Language = "Python" | "C" | "C++" | "Java";
type Props = {
  jumpToProblem?: (name:string)=>void;
  caseIndex: number;
  chooseCase: (index: number) => void;
  localized: boolean;
  page: NonNullable<Detail["reading"]>;
  language: Language;
  languages: Language[];
  change: (name: Language) => void;
  code: string;
  output: string;
  tutor: ReactNode;
  trace: ReactNode;
  editor: ReactNode;
  children: ReactNode;
};

function Sample({ input, output }: { input: string; output: string }) {
  return (
    <dl className="grid grid-cols-2 gap-4 text-sm">
      {[
        ["Sample input", input],
        ["Expected output", output],
      ].map(([label, value]) => (
        <div key={label} className="min-w-0 border-l-2 border-cyan pl-3">
          <dt className="text-xs font-medium text-muted-foreground">{label}</dt>
          <dd>
            <pre className="overflow-auto pt-1">{value}</pre>
          </dd>
        </div>
      ))}
    </dl>
  );
}

export function LessonReader({
  jumpToProblem,
  caseIndex,
  chooseCase,
  page,
  localized,
  language,
  languages,
  change,
  code,
  output,
  tutor,
  trace,
  editor,
  children,
}: Props) {
  const [tool, open] = useState<"edit" | "trace" | null>(null);
  const selected = page.cases?.[caseIndex];
  const selector = languages.length > 1 && (
    <select
      aria-label="Example language"
      className="rounded-lg border bg-background px-3 py-2 text-sm"
      value={language}
      onChange={(e) => {
        open(null);
        change(e.target.value as Language);
      }}
    >
      {languages.map((name) => (
        <option key={name}>{name}</option>
      ))}
    </select>
  );
  return (
    <article className="space-y-8 leading-7 [&_h2]:text-xl [&_h2]:font-semibold [&_p]:text-foreground/85">
      <div className="space-y-4">
        <p className="text-lg leading-8">{page.lead}</p>
        {(page.searchPage || page.stringPage) && <button className="text-sm font-medium text-cyan" onClick={()=>document.getElementById("string-practice")?.scrollIntoView({block:"start"})}>Jump to practice sheet ↓</button>}
        {localized ? (
          <label className="flex items-center gap-3 text-sm font-medium">Language {selector}</label>
        ) : (
          tutor
        )}
      </div>
      {page.blocks.some((block) => block.snippet && !block.stdin && !page.inlineExamples) && (
        <p className="text-sm text-muted-foreground">
          Open a category to see its symbols and example.
          {language !== "Python" &&
            " The short examples go inside main. The full program below shows the surrounding code."}
        </p>
      )}
      {page.blocks.map(
        ({
          heading,
          fold,
          practice,
          pseudocode,
          text,
          table,
          flow,
          decision,
          snippet,
          stdin,
          formula,
          lab,
          output: result,
        }) => {
          const body = (
            <>
              {text && <p>{text}</p>}
              {pseudocode && <details>
                <summary className="cursor-pointer text-sm font-semibold text-cyan">Pseudocode</summary>
                <pre className="mt-2 overflow-auto rounded-lg bg-muted/50 p-3 text-sm">{pseudocode}</pre>
              </details>}
              {practice && <nav className="flex flex-wrap gap-3 text-sm text-cyan">{practice.map(name=>
                <button key={name} onClick={()=>jumpToProblem?.(name)} className="underline underline-offset-4">{name}</button>)}</nav>}
              {(formula || lab) && (
                <Suspense fallback={<p>Loading math…</p>}>
                  <MathBlock formula={formula} lab={lab} />
                </Suspense>
              )}
              {flow && (
                <ol className="flex flex-col rounded-xl bg-primary/5 px-4 py-5 sm:flex-row">
                  {flow.map(([label, value], i) => (
                    <li
                      key={label}
                      className="relative flex flex-1 flex-col items-center text-center"
                    >
                      {i > 0 && (
                        <ArrowRight
                          aria-hidden
                          className="my-2 size-4 rotate-90 text-primary sm:absolute sm:left-0 sm:top-1/2 sm:m-0 sm:-translate-x-1/2 sm:-translate-y-1/2 sm:rotate-0"
                        />
                      )}
                      <span className="text-xs font-semibold uppercase tracking-wider text-cyan">
                        {label}
                      </span>
                      <strong className="px-3 pt-1 font-medium">{value}</strong>
                    </li>
                  ))}
                </ol>
              )}
              {table && (
                <div className="overflow-x-auto"><table className={(page.searchPage?"min-w-[24rem] ":"")+"w-full text-left text-sm leading-6 [overflow-wrap:anywhere]"}>
                  <thead>
                    <tr>
                      {table[0]?.map((cell) => (
                        <th className="p-2" key={cell}>
                          {cell}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {table.slice(1).map(([label, ...cells]) => (
                      <tr key={label} className="border-t align-top">
                        <th scope="row" className="w-1/4 p-2 font-medium">
                          {label}
                        </th>
                        {cells.map((value,i)=><td key={i} className={i===1?"p-2 font-mono":"p-2"}>{value}</td>)}
                      </tr>
                    ))}
                  </tbody>
                </table></div>
              )}
              {decision && (
                <div className="text-center text-sm">
                  <strong className="inline-flex items-center gap-2">
                    <Diamond className="size-5 text-primary" />
                    {decision[0]}
                  </strong>
                  <div className="mx-auto mt-3 h-4 w-1/2 border-x border-t border-primary" />
                  <div className="grid grid-cols-2 gap-2">
                    {decision.slice(1).map((action, i) => (
                      <div key={action} className="rounded border p-3">
                        <strong className="block text-cyan">{i ? "No" : "Yes"}</strong>
                        {action}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </>
          );
          if (fold) return (
            <details key={heading} className="border-b pb-3 open:space-y-3">
              <summary className="cursor-pointer font-semibold marker:text-cyan">{heading}</summary>
              {body}
            </details>
          );
          if (!snippet || stdin !== undefined || page.inlineExamples)
            return (
              <section key={heading} className="space-y-3">
                <h2>{heading}</h2>
                {body}
                {snippet && stdin === undefined && result !== undefined && (
                  <>
                    {page.blocks.some((b) => b.lab || b.formula) ? (
                      <details className="space-y-3">
                        <summary className="cursor-pointer text-sm font-medium text-cyan">
                          {language} example and output
                        </summary>
                        <WorkedExample code={snippet} output={result} />
                      </details>
                    ) : (
                      <WorkedExample code={snippet} output={result} />
                    )}
                  </>
                )}
                {snippet && stdin !== undefined && result !== undefined && (
                  <>
                    <Source code={snippet} />
                    <Sample input={stdin} output={result} />
                  </>
                )}
              </section>
            );
          return (
            <details
              key={heading}
              className="border-b pb-3 open:space-y-3 [&:has(+details)]:mb-3"
              open={heading === "Arithmetic"}
            >
              <summary className="cursor-pointer text-base font-semibold marker:text-cyan">
                {heading}
              </summary>
              {body}
              <Source code={snippet} />
              <div className="flex flex-wrap items-center gap-3 text-sm text-muted-foreground">
                Expected output <code className="text-foreground">{result}</code>
              </div>
            </details>
          );
        },
      )}
      <section className="space-y-4 border-t pt-6">
        {page.cases && page.cases.length > 1 && (
          <label className="grid gap-2 text-sm font-medium">
            {page.searchPage ? "Implementation" : page.stringPage ? "Topic section" : page.workshop ? "Worked example" : page.analysis
              ? "Analysis example"
              : page.explorer === "patterns"
                ? "Pattern"
                : "Recursive problem"}
            <select
              className="w-full min-w-0 rounded-lg border bg-background px-3 py-2 sm:w-fit"
              aria-label={page.searchPage ? "Implementation" : undefined}
              value={caseIndex}
              onChange={(e) => {
                open(null);
                chooseCase(Number(e.target.value));
              }}
            >
              {page.cases.map((item, i) => (
                <option key={item.key} value={i}>
                  {i + 1}. {item.title}
                </option>
              ))}
            </select>
          </label>
        )}
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2>{page.title}</h2>
          {!localized && selector}
        </div>
        <p>{page.intro}</p>
        {selected?.argument && (
          <p className="text-sm">
            Example input <code className="text-cyan">{selected.argument}</code>
          </p>
        )}
        {selected?.broken && <>
          <h3 className="font-semibold">Find the bug · incorrect {language} snippet</h3>
          <Source code={selected.broken} />
          <p>Predicted behavior · {selected.symptom}</p>
        </>}
        {page.workshop && selected && ["pair","prefix","window","loop"].includes(selected.key) && (
          <Suspense fallback={<p>Loading simulation…</p>}>
            <WorkshopLab key={selected.key} kind={selected.key} />
          </Suspense>
        )}
        {selected?.searchMode && (
          <details key={selected.key} className="space-y-3">
            <summary className="cursor-pointer font-semibold text-cyan">Visualize Algorithm</summary>
            <SearchLab initial={selected.searchMode}/>
          </details>
        )}
        {selected?.stringLab && (
          <details key={selected.key} className="space-y-3">
            <summary className="cursor-pointer font-medium text-cyan">Explore step by step</summary>
            <p className="text-xs text-muted-foreground">The lab works with Unicode code points. The runnable algorithm examples use ASCII.</p>
            <StringLab mode={selected.stringLab}/>
          </details>
        )}
        {selected?.details && (
          <dl className="divide-y text-sm leading-6">
            {selected.details.map(([name, value]) => (
              <div key={name} className="grid gap-1 py-2 sm:grid-cols-[9rem_1fr]">
                <dt className="font-semibold">{name}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
        )}
        {page.explorer && selected && (
          <Suspense fallback={<p>Loading visualizer…</p>}>
            {page.analysis ? (
              <ComplexityLab kind={page.analysis} example={selected.key} />
            ) : (
              <StudyExplorer key={selected.key} kind={page.explorer} example={selected.key} />
            )}
          </Suspense>
        )}
        {selected && <h3 className="text-base font-semibold">{selected.broken && "Corrected "}{language} implementation</h3>}
        <Source code={code} />
        {page.stdin !== undefined ? (
          <Sample input={page.stdin} output={output} />
        ) : (
          <div className="border-l-2 border-cyan pl-4">
            <div className="text-xs font-medium text-muted-foreground">
              Expected output{page.explorer === "patterns" && " · n = 4"}
            </div>
            <pre className="overflow-auto text-sm">{output}</pre>
          </div>
        )}
        {page.stringPage && selected?.stringLab && ["pal","unique","anagram","freq","naive","lps","kmp"].includes(selected.stringLab) ?
          <details key={selected.key+"-trace"} className="space-y-2">
            <summary className="cursor-pointer font-medium">Dry run and complexity</summary>
            <p>{page.explanation}</p>
          </details> : <p>{page.explanation}</p>}
        <div className="flex flex-wrap gap-4 text-sm font-semibold text-cyan">
          {editor && (
            <button
              aria-expanded={tool === "edit"}
              onClick={() => open(tool === "edit" ? null : "edit")}
            >
              {page.searchPage || page.stringPage ? "Try It Yourself" : "Try it yourself"}
            </button>
          )}
          {trace && language === "Python" && (
            <button
              aria-expanded={tool === "trace"}
              onClick={() => open(tool === "trace" ? null : "trace")}
            >
              Step through Python
            </button>
          )}
        </div>
        {tool === "edit" && editor}
        {tool === "trace" && trace}
        {page.recursive && selected?.key!=="descending" && <details className="space-y-3">
          <summary className="cursor-pointer font-medium">{page.recursive.title}</summary>
          <p>{page.recursive.intro}</p>
          <WorkedExample code={page.recursive.code} output={page.recursive.output}/>
          <p>{page.recursive.explanation}</p>
        </details>}
      </section>
      <div className="space-y-4 border-t pt-5 text-sm">
        <details>
          <summary className="cursor-pointer font-medium">
            {localized && <span className="text-cyan">Interview question · </span>}
            {page.review[0]}
          </summary>
          <p className="pt-2">{page.review[1]}</p>
        </details>
        {localized && tutor}
        {children}
      </div>
    </article>
  );
}

function WorkedExample({ code, output }: { code: string; output: string }) {
  return (
    <>
      <Source code={code} />
      <div className="border-l-2 border-cyan pl-4">
        <div className="text-xs font-medium text-muted-foreground">Expected output</div>
        <pre className="overflow-auto text-sm">{output}</pre>
      </div>
    </>
  );
}

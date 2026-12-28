import { useState } from "react";
import { useSuspenseQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "@tanstack/react-router";
import { Check, ChevronLeft, ChevronRight, ClipboardCheck, Trophy } from "lucide-react";
import { aiApi, learnApi } from "@/services/api";
import { Button } from "@/components/ui/button";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Label } from "@/components/ui/label";
import { PageTitle } from "@/components/learning/Common";
import type { Difficulty } from "@/types/learning";
import type { AiQuizResult, GeneratedQuiz as QuizData } from "@/types/ai";
import { Choice, Busy, Failure } from "./Common";
export const quizTopicsQuery = { queryKey: ["topics"], queryFn: learnApi.topics };
export function GeneratedQuiz() {
  const { data: topics } = useSuspenseQuery(quizTopicsQuery);
  const client = useQueryClient();
  const [topic, setTopic] = useState("searching");
  const [difficulty, setDifficulty] = useState<Difficulty>("Easy");
  const [count, setCount] = useState("5");
  const [quiz, setQuiz] = useState<QuizData | null>(null);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [index, setIndex] = useState(0);
  const [result, setResult] = useState<AiQuizResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function generate() {
    setBusy(true);
    setError("");
    try {
      const q = await aiApi.generateQuiz({ topic, difficulty, count: Number(count) });
      setQuiz(q);
      setAnswers({});
      setIndex(0);
      setResult(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Quiz generation unavailable.");
    } finally {
      setBusy(false);
    }
  }
  async function submit() {
    if (!quiz) return;
    setBusy(true);
    setError("");
    try {
      setResult(await aiApi.completeQuiz(quiz, answers));
      await client.invalidateQueries({ queryKey: ["progress"] });
    } catch (e) {
      setError(e instanceof Error ? e.message : "Could not submit quiz.");
    } finally {
      setBusy(false);
    }
  }
  const q = quiz?.questions[index];
  return (
    <>
      <PageTitle
        title="AI Quiz Generator"
        subtitle="A focused checkpoint for your next learning goal."
      />
      {error && (
        <Failure message={error} retry={() => void (result || !quiz ? generate() : submit())} />
      )}
      {!quiz ? (
        <>
          <div className="grid gap-4 border-y py-6 sm:grid-cols-3">
            <Choice
              label="Quiz topic"
              value={topic}
              onChange={setTopic}
              options={topics.map((t) => ({ value: t.id, label: t.name }))}
            />
            <Choice
              label="Difficulty"
              value={difficulty}
              onChange={(v) => {
                if (v === "Easy" || v === "Medium" || v === "Hard") setDifficulty(v);
              }}
              options={["Easy", "Medium", "Hard"].map((v) => ({ value: v, label: v }))}
            />
            <Choice
              label="Number of questions"
              value={count}
              onChange={setCount}
              options={Array.from({ length: 8 }, (_, i) => ({
                value: String(i + 3),
                label: String(i + 3),
              }))}
            />
          </div>
          <div className="my-5 flex justify-end">
            <Button disabled={busy} onClick={() => void generate()}>
              <ClipboardCheck />
              Generate quiz
            </Button>
          </div>
          {busy ? (
            <Busy label="Preparing your questions…" />
          ) : (
            <div className="flex min-h-64 flex-col items-center justify-center">
              <ClipboardCheck className="size-12 text-cyan" />
              <h2 className="mt-4 font-semibold">Your next checkpoint</h2>
              <p className="mt-2 text-sm text-muted-foreground">
                {count} questions · {difficulty} · {topics.find((t) => t.id === topic)?.name}
              </p>
            </div>
          )}
        </>
      ) : result ? (
        <div className="mx-auto max-w-3xl">
          <div className="border-y py-8 text-center">
            <Trophy className="mx-auto size-12 text-gold" />
            <h2 className="mt-4 text-3xl font-bold">{result.score}%</h2>
            <p className="mt-2 text-muted-foreground">
              {result.correct} of {result.total} correct · {quiz.topic}
            </p>
            <p className="mt-3 text-sm text-gold">{result.xp} XP awarded</p>
            <p className="mt-1 text-xs text-muted-foreground">
              Scores are saved. XP rewards are not configured.
            </p>
            <div className="mt-5 flex justify-center gap-3">
              <Button
                variant="outline"
                onClick={() => {
                  setQuiz(null);
                  setResult(null);
                }}
              >
                Create another quiz
              </Button>
              <Button asChild>
                <Link to="/progress">View progress</Link>
              </Button>
            </div>
          </div>
          <div className="mt-6 space-y-5">
            {(result.questions ?? quiz.questions).map((question, i) => (
              <article key={question.id} className="border-b pb-5">
                <h3 className="text-sm font-semibold">
                  {i + 1}. {question.question}
                </h3>
                <p
                  className={`mt-2 text-sm ${answers[question.id] === question.answer ? "text-success" : "text-destructive"}`}
                >
                  Your answer: {question.options[answers[question.id] ?? -1] ?? "Unanswered"}
                </p>
                <p className="mt-1 text-sm text-success">
                  Correct answer: {question.options[question.answer]}
                </p>
                <p className="mt-2 text-sm leading-6 text-muted-foreground">
                  {question.explanation}
                </p>
              </article>
            ))}
          </div>
        </div>
      ) : q ? (
        <div className="mx-auto max-w-3xl">
          <div className="mb-5 flex flex-wrap justify-between gap-3 text-sm">
            <span>
              {quiz.topic} · {quiz.difficulty}
            </span>
            <span className="text-muted-foreground">
              {Object.keys(answers).length}/{quiz.questions.length} answered
            </span>
          </div>
          <nav aria-label="Question navigation" className="mb-6 flex flex-wrap gap-2">
            {quiz.questions.map((question, i) => (
              <Button
                key={question.id}
                size="icon"
                variant={i === index ? "default" : "outline"}
                className={answers[question.id] !== undefined ? "border-success" : ""}
                aria-label={`Question ${i + 1}`}
                onClick={() => setIndex(i)}
              >
                {i + 1}
              </Button>
            ))}
          </nav>
          <section className="rounded-lg border bg-card p-5 md:p-8">
            <p className="mb-4 text-xs text-cyan">
              QUESTION {index + 1} OF {quiz.questions.length}
            </p>
            <h2 className="mb-6 text-lg font-semibold leading-7">{q.question}</h2>
            <RadioGroup
              aria-label="Answer"
              value={answers[q.id] === undefined ? "" : String(answers[q.id])}
              onValueChange={(v) => setAnswers((a) => ({ ...a, [q.id]: Number(v) }))}
              className="gap-3"
            >
              {q.options.map((option, i) => (
                <Label
                  key={i}
                  htmlFor={`${q.id}-${i}`}
                  className="flex cursor-pointer items-center gap-3 rounded-md border p-4 text-sm leading-6 has-[[data-state=checked]]:border-primary has-[[data-state=checked]]:bg-primary/10"
                >
                  <RadioGroupItem id={`${q.id}-${i}`} value={String(i)} />
                  {option}
                </Label>
              ))}
            </RadioGroup>
          </section>
          <div className="mt-5 flex flex-wrap justify-between gap-3">
            <Button variant="outline" disabled={index === 0} onClick={() => setIndex((i) => i - 1)}>
              <ChevronLeft />
              Previous
            </Button>
            {index < quiz.questions.length - 1 ? (
              <Button onClick={() => setIndex((i) => i + 1)}>
                Next
                <ChevronRight />
              </Button>
            ) : (
              <Button
                disabled={busy || Object.keys(answers).length !== quiz.questions.length}
                onClick={() => void submit()}
              >
                <Check />
                Submit quiz
              </Button>
            )}
          </div>
          {busy && <Busy label="Scoring your answers…" />}
        </div>
      ) : null}
    </>
  );
}

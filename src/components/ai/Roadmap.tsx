import {Adaptive} from "@/components/learning/Adaptive"
import { useSuspenseQuery } from "@tanstack/react-query";
import { Link } from "@tanstack/react-router";
import { ArrowRight, CheckCircle2, BookOpen } from "lucide-react";
import { aiApi, learnApi, problemsApi } from "@/services/api";
import { PageTitle } from "@/components/learning/Common";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
export const roadmapQueries = {
  roadmap: { queryKey: ["ai-roadmap"], queryFn: aiApi.generateLearningRoadmap },
  topics: { queryKey: ["topics"], queryFn: learnApi.topics },
  problems: { queryKey: ["problems"], queryFn: problemsApi.list },
};
export function Roadmap() {
  const { data: roadmap } = useSuspenseQuery(roadmapQueries.roadmap);
  const { data: topics } = useSuspenseQuery(roadmapQueries.topics);
  const { data: problems } = useSuspenseQuery(roadmapQueries.problems);
  const progress = Math.round(
    roadmap.weeks.reduce(
      (sum, w) => sum + (topics.find((t) => t.id === w.topicId)?.progress ?? w.progress),
      0,
    ) / Math.max(1, roadmap.weeks.length),
  );
  return (
    <>
      <PageTitle
        title="Your Learning Roadmap"
        subtitle="Small, deliberate steps toward stronger problem solving."
      />
      <Adaptive view="roadmap"/>
      <div className="my-6 flex flex-wrap items-center justify-between gap-3">
        <h2 className="text-lg font-semibold">Curriculum sequence</h2>
        <div className="flex items-center gap-3 text-sm text-muted-foreground">
          <Progress value={progress} className="w-28" />
          {progress}% complete
        </div>
      </div>
      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {roadmap.weeks.map((week, i) => {
          const topic = topics.find((t) => t.id === week.topicId);
          const done = topic?.progress === 100;
          return (
            <article key={week.topicId} className="min-w-0 rounded-lg border bg-card p-5">
              <div className="mb-4 flex items-center justify-between">
                <span className="flex size-10 items-center justify-center rounded-md bg-primary/15 text-primary">
                  {done ? <CheckCircle2 className="size-5" /> : String(i + 1).padStart(2, "0")}
                </span>
                <span className="text-xs text-muted-foreground">
                  {topic?.progress ?? week.progress}% complete
                </span>
              </div>
              <h3 className="font-semibold">{week.title}</h3>
              <p className="mt-2 text-sm leading-6 text-muted-foreground">{week.goal}</p>
              <Progress value={topic?.progress ?? week.progress} className="my-4 h-1.5" />
              <div className="flex flex-wrap gap-3">
                <Button variant="outline" size="sm" asChild>
                  <Link to="/learn/$topicId" params={{ topicId: week.topicId==="fundamentals"?"programming-fundamentals":week.topicId }}>
                    <BookOpen />
                    {done
                      ? "Revisit lesson"
                      : topic?.locked
                        ? "View prerequisites"
                        : "Continue lesson"}
                  </Link>
                </Button>
                {week.problemIds.filter(id=>problems.some(p=>p.id===id)).map((id) => (
                  <Button key={id} className="h-auto max-w-full whitespace-normal py-2 text-left" variant="ghost" size="sm" asChild>
                    <Link to="/practice/$problemId" params={{ problemId: id }}>
                      {problems.find((p) => p.id === id)?.title ?? id}
                      <ArrowRight />
                    </Link>
                  </Button>
                ))}
              </div>
            </article>
          );
        })}
      </div>
      <div className="mt-6 border-t pt-5">
        <h2 className="text-sm font-semibold">Learning milestones</h2>
        <p className="mt-2 text-sm leading-6 text-muted-foreground">
          Completed lessons and quiz scores are saved to your account. XP rewards are not
          configured.
        </p>
        <Button variant="link" className="mt-2 px-0" asChild>
          <Link to="/ai-quiz">
            Take an AI checkpoint
            <ArrowRight />
          </Link>
        </Button>
      </div>
    </>
  );
}

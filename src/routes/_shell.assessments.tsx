import { createFileRoute, Link } from "@tanstack/react-router";
import { queryOptions, useSuspenseQuery } from "@tanstack/react-query";
import { ArrowRight, Clock, ClipboardCheck, Zap } from "lucide-react";
import { assessmentApi } from "@/services/api";
import { pageHead } from "@/lib/page-head";
import { PageTitle, LoadingPage } from "@/components/learning/Common";
import { Button } from "@/components/ui/button";
const query=queryOptions({queryKey:["assessments"],queryFn:assessmentApi.list});
export const Route=createFileRoute("/_shell/assessments")({head:()=>pageHead("Assessments","Test your DSA understanding with timed quizzes and explained answers."),loader:({context})=>context.queryClient.ensureQueryData(query),pendingComponent:LoadingPage,component:Page});
function Page(){const {data}=useSuspenseQuery(query);return <><PageTitle title="Assessments" subtitle="Check your understanding. Discover your next focus."/><div className="grid gap-4 sm:grid-cols-2">{data.map(a=><article key={a.id} className="panel lift p-6"><div className="mb-4 flex items-center justify-between"><span className="grid size-12 place-items-center rounded-lg bg-primary/15 text-primary"><ClipboardCheck/></span><span className="text-xs text-cyan">{a.topic}</span></div><h2 className="font-semibold">{a.title}</h2><div className="my-4 flex flex-wrap gap-4 text-xs text-muted-foreground"><span>{a.questions.length} questions</span><span className="flex gap-1"><Clock className="size-3"/>{a.minutes} minutes</span><span className="flex gap-1 text-cyan"><Zap className="size-3"/>+{a.xp} XP</span></div><Button asChild className="w-full"><Link to="/assessments/$assessmentId" params={{assessmentId:a.id}}>Start assessment<ArrowRight/></Link></Button></article>)}</div></>;}

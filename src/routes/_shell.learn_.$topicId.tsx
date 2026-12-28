import {CoursePage} from "@/components/course/CoursePage";
import { createFileRoute, Link, notFound } from "@tanstack/react-router";
import { queryOptions, useQueryClient, useSuspenseQuery } from "@tanstack/react-query";
import { useState } from "react";
import { ArrowLeft, Check, Loader2, Lock, Zap } from "lucide-react";
import { learnApi, problemsApi } from "@/services/api";
import { pageHead } from "@/lib/page-head";
import { Button } from "@/components/ui/button";
import { DifficultyBadge, LoadingPage, PageTitle } from "@/components/learning/Common";
import { XpBar } from "@/components/game/XpBar";
import { celebrateXp, celebrateAchievement } from "@/lib/rewards";
import type { DsaTopic } from "@/types/learning";
const topicQuery=(id:string)=>queryOptions({queryKey:["topic",id],queryFn:()=>learnApi.topic(id)});
const problemsQuery=queryOptions({queryKey:["problems"],queryFn:problemsApi.list});
export const Route=createFileRoute("/_shell/learn_/$topicId")({
 head:({params})=>pageHead(`Learn ${params.topicId.replaceAll("-"," ")}`,"Concepts, examples, complexity and practice questions for this DSA topic."),
 loader:async({context,params})=>{if(["fundamentals","programming-fundamentals","arrays","strings","searching","sorting","stack","queue","trees","graphs","hashing","dp","linked-lists"].includes(params.topicId))return null;await context.queryClient.ensureQueryData(problemsQuery);const all=await learnApi.topics();if(!all.some(t=>t.id===params.topicId))throw notFound();return context.queryClient.ensureQueryData(topicQuery(params.topicId));},pendingComponent:LoadingPage,component:Page,
});
function Page(){const {topicId}=Route.useParams();return ["fundamentals","programming-fundamentals","arrays","strings","searching","sorting","stack","queue","trees","graphs","hashing","dp","linked-lists"].includes(topicId)?<CoursePage course={topicId==="strings"||topicId==="arrays"||topicId==="searching"||topicId==="sorting"||topicId==="stack"||topicId==="queue"||topicId==="trees"||topicId==="graphs"||topicId==="hashing"||topicId==="dp"||topicId==="linked-lists"?topicId:"fundamentals"}/>:<OriginalTopic topicId={topicId}/>;} function OriginalTopic({topicId}:{topicId:string}){const {data:t}=useSuspenseQuery(topicQuery(topicId));const {data:problems}=useSuspenseQuery(problemsQuery);const qc=useQueryClient();const [busy,setBusy]=useState(false);
 async function complete(){setBusy(true);try{const result=await learnApi.complete(topicId);celebrateXp(result.xp,"Lesson complete · streak updated");if(result.milestone)celebrateAchievement(result.milestone);await qc.invalidateQueries();}finally{setBusy(false);}}
 return <div className="space-y-5"><Button variant="ghost" asChild><Link to="/learn"><ArrowLeft/>Learn DSA</Link></Button>
 <PageTitle title={t.name} subtitle={t.description} action={<DifficultyBadge value={t.difficulty}/>}/>
 <div className="flex items-center gap-3"><XpBar pct={t.progress} className="h-2 flex-1"/><span className="font-mono text-xs text-cyan">{t.progress}% mastery</span></div>
 {t.locked?<div className="flex items-center gap-3 border-y py-12 text-muted-foreground"><Lock/>This stage unlocks after completing the previous topic.</div>:<div className="grid gap-6 lg:grid-cols-[1fr_280px]"><div className="space-y-6">{t.sections.map(s=><section key={s.heading}><h2 className="mb-2 text-base font-semibold">{s.heading}</h2><p className="text-sm leading-7 text-muted-foreground">{s.body}</p>{s.code&&<pre className="mt-3 overflow-auto rounded-lg border bg-surface p-5 font-mono text-xs leading-6 text-cyan"><code>{s.code}</code></pre>}</section>)}<section><h2 className="text-base font-semibold">Example walkthrough</h2><p className="mt-3 border-l-2 border-primary bg-primary/5 p-4 text-sm leading-7">{t.example}</p></section><Button onClick={complete} disabled={busy||t.progress===100}>{busy?<Loader2 className="animate-spin"/>:<Check/>}{t.progress===100?"Topic mastered":"Complete lesson"}<span className="ml-2 text-xs">+{t.xpReward} XP</span></Button></div>
 <aside className="space-y-5"><section className="panel p-4"><h2 className="mb-3 font-semibold">Complexity</h2><p className="text-xs text-muted-foreground">Time</p><p className="mt-1 font-mono text-xs text-cyan">{t.timeComplexity}</p><p className="mt-4 text-xs text-muted-foreground">Space</p><p className="mt-1 font-mono text-xs text-cyan">{t.spaceComplexity}</p></section><section><h2 className="font-semibold">Related algorithms</h2><ul className="mt-3 space-y-2 text-sm text-muted-foreground">{t.related.map(a=><li key={a}>{a}</li>)}</ul></section><section><h2 className="font-semibold">Practice questions</h2><div className="mt-3 space-y-2">{problems.filter(p=>t.practiceIds.includes(p.id)||p.topics.includes(t.name)).map(p=><Button key={p.id} asChild variant="outline" className="h-auto w-full justify-between whitespace-normal py-3 text-left"><Link to="/practice/$problemId" params={{problemId:p.id}}>{p.title}<Zap className="shrink-0 text-cyan"/></Link></Button>)}<Button variant="link" asChild><Link to="/practice">Browse all problems</Link></Button></div></section></aside></div>}</div>;
}


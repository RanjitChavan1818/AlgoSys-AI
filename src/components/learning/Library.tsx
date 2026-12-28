import { useState } from "react";
import { Link } from "@tanstack/react-router";
import { ArrowRight, BookOpen, Check, Lock, Search, Trophy, Zap } from "lucide-react";
import type { DsaTopic } from "@/types/learning";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { XpBar } from "@/components/game/XpBar";
import { DifficultyBadge, PageTitle } from "./Common";
export function Library({ topics }: { topics: DsaTopic[] }) {
  const [search, setSearch] = useState(""); const [view, setView] = useState("library");
  const filtered = topics.filter(t => `${t.name} ${t.description}`.toLowerCase().includes(search.toLowerCase()));
  return <>
    <PageTitle title="Learn DSA" subtitle="One concept at a time. One level closer to mastery." action={<span className="flex items-center gap-2 text-sm text-cyan"><Trophy className="size-4"/>{topics.filter(t=>t.progress===100).length} / {topics.length} completed</span>}/>
    <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
      <Tabs value={view} onValueChange={setView}><TabsList><TabsTrigger value="library"><BookOpen className="mr-2 size-4"/>Library</TabsTrigger><TabsTrigger value="journey"><Trophy className="mr-2 size-4"/>Journey</TabsTrigger></TabsList></Tabs>
      <div className="relative w-full sm:w-72"><Search className="absolute left-3 top-3 size-4 text-muted-foreground"/><Input aria-label="Search topics" placeholder="Search topics…" value={search} onChange={e=>setSearch(e.target.value)} className="pl-9"/></div>
    </div>
    {filtered.length===0 && <p className="py-12 text-center text-muted-foreground">No topics match your search.</p>}
    <div className={view==="library" ? "grid gap-4 sm:grid-cols-2 xl:grid-cols-3" : "mx-auto grid max-w-3xl gap-4"}>
    {filtered.map(t=><article key={t.id} className={`panel lift relative p-5 ${t.locked ? "opacity-65" : ""}`}>
      <div className="flex items-center justify-between"><div className="flex items-center gap-3"><div className={`grid size-10 place-items-center rounded-lg ${t.progress===100?"bg-success/15 text-success":"bg-primary/20 text-primary"}`}>{t.locked?<Lock className="size-4"/>:t.progress===100?<Check className="size-5"/>:<span className="font-mono font-bold">{String(t.stage).padStart(2,"0")}</span>}</div><DifficultyBadge value={t.difficulty}/></div>{[4,8,12].includes(t.stage)&&<Trophy className="size-5 text-gold" aria-label="Milestone"/>}</div>
      <h2 className="mt-4 text-base font-semibold">{t.name}</h2><p className="mt-1 min-h-10 text-xs leading-relaxed text-muted-foreground">{t.description}</p>
      <div className="my-4 flex justify-between text-xs"><span className="text-muted-foreground">{(t.id==="arrays" || t.id==="searching" || t.id==="strings") && t.taskCount!==undefined ? t.lessonCount+" lessons · "+t.taskCount+" tasks · "+(t.questions-t.taskCount)+" quiz questions" : t.questions+" questions"}</span>{t.id!=="arrays" && t.id!=="searching" && t.id!=="strings" && <span className="flex items-center gap-1 text-cyan"><Zap className="size-3"/>+{t.xpReward} XP</span>}</div>
      <XpBar pct={t.progress} className="h-1.5"/><div className="mt-2 text-xs text-muted-foreground">{t.progress}% complete</div>
      {t.locked?<Button variant="secondary" disabled className="mt-4 w-full"><Lock/>Complete the previous stage</Button>:<Button variant={t.progress===100?"secondary":"outline"} asChild className="mt-4 w-full"><Link to="/learn/$topicId" params={{topicId:t.id==="fundamentals"?"programming-fundamentals":t.id}}>{t.progress===100?"Review topic":t.progress || t.started?"Continue learning":"Start learning"}<ArrowRight/></Link></Button>}
    </article>)}
    </div>
  </>;
}


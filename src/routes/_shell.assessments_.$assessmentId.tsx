import { createFileRoute, notFound } from "@tanstack/react-router";
import { queryOptions, useSuspenseQuery } from "@tanstack/react-query";
import type { Assessment } from "@/types/learning";
import { assessmentApi } from "@/services/api";
import { pageHead } from "@/lib/page-head";
import { LoadingPage } from "@/components/learning/Common";
import { Quiz } from "@/components/assessment/Quiz";
const query=(id:string)=>queryOptions({queryKey:["assessment",id],queryFn:()=>assessmentApi.get(id)});
export const Route=createFileRoute("/_shell/assessments_/$assessmentId")({head:({params})=>pageHead(`Assessment ${params.assessmentId.replaceAll("-"," ")}`,"Complete a timed DSA checkpoint."),loader:async({context,params}):Promise<Assessment>=>{const all=await assessmentApi.list();if(!all.some(a=>a.id===params.assessmentId))throw notFound();return context.queryClient.ensureQueryData(query(params.assessmentId));},pendingComponent:LoadingPage,component:Page});
function Page(){const {assessmentId}=Route.useParams();const {data}=useSuspenseQuery(query(assessmentId));return <Quiz key={assessmentId} assessment={data}/>;}

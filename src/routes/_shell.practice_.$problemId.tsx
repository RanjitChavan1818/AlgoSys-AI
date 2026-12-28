import { createFileRoute, notFound } from "@tanstack/react-router";
import { queryOptions, useSuspenseQuery } from "@tanstack/react-query";
import { problemsApi } from "@/services/api";
import { pageHead } from "@/lib/page-head";
import { LoadingPage } from "@/components/learning/Common";
import { Workspace } from "@/components/practice/Workspace";
import type { Problem } from "@/types/learning";
const query=(id:string)=>queryOptions({queryKey:["problem",id],queryFn:()=>problemsApi.get(id)});
const historyQuery=(id:string)=>queryOptions({queryKey:["submissions",id],queryFn:()=>problemsApi.history(id)});
export const Route=createFileRoute("/_shell/practice_/$problemId")({head:({params})=>pageHead(`Practice ${params.problemId.replaceAll("-"," ")}`,"Solve this DSA coding challenge with examples and verified test results."),loader:async({context,params}):Promise<Problem>=>{const all=await context.queryClient.ensureQueryData(queryOptions({queryKey:["problems"],queryFn:problemsApi.list}));if(!all.some(p=>p.id===params.problemId))throw notFound();await context.queryClient.ensureQueryData(historyQuery(params.problemId));return context.queryClient.ensureQueryData(query(params.problemId));},pendingComponent:LoadingPage,component:Page});
function Page(){const {problemId}=Route.useParams();const {data}=useSuspenseQuery(query(problemId));const {data:history}=useSuspenseQuery(historyQuery(problemId));return <Workspace key={problemId} problem={data} history={history}/>;}

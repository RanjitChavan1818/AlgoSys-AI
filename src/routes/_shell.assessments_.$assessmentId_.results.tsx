import { createFileRoute, notFound } from "@tanstack/react-router";
import { queryOptions, useSuspenseQuery } from "@tanstack/react-query";
import { assessmentApi } from "@/services/api";
import { pageHead } from "@/lib/page-head";
import { LoadingPage } from "@/components/learning/Common";
import { Results } from "@/components/assessment/Results";
const query=(id:string)=>queryOptions({queryKey:["quiz-results",id],queryFn:async()=>({assessment:await assessmentApi.get(id),attempt:await assessmentApi.result(id)})});
export const Route=createFileRoute("/_shell/assessments_/$assessmentId_/results")({head:()=>pageHead("Assessment results","Your quiz score, accuracy and correct answer explanations."),loader:async({context,params})=>{const all=await assessmentApi.list();if(!all.some(a=>a.id===params.assessmentId))throw notFound();return context.queryClient.ensureQueryData(query(params.assessmentId));},pendingComponent:LoadingPage,component:Page});
function Page(){const {assessmentId}=Route.useParams();const {data}=useSuspenseQuery(query(assessmentId));return <Results assessment={data.assessment} attempt={data.attempt}/>;}

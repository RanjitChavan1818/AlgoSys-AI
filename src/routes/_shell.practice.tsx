import { createFileRoute } from "@tanstack/react-router";
import { queryOptions, useSuspenseQuery } from "@tanstack/react-query";
import { problemsApi } from "@/services/api";
import { pageHead } from "@/lib/page-head";
import { LoadingPage } from "@/components/learning/Common";
import { ProblemList } from "@/components/practice/ProblemList";
const query=queryOptions({queryKey:["problems"],queryFn:problemsApi.list});
export const Route=createFileRoute("/_shell/practice")({head:()=>pageHead("Coding Practice","Search and filter DSA problems by topic, difficulty and completion."),loader:({context})=>context.queryClient.ensureQueryData(query),pendingComponent:LoadingPage,component:Page});
function Page(){const {data}=useSuspenseQuery(query);return <ProblemList problems={data}/>;}

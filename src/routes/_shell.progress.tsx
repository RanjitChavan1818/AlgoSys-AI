import { createFileRoute } from "@tanstack/react-router";
import { queryOptions, useSuspenseQuery } from "@tanstack/react-query";
import { progressApi } from "@/services/api";
import { pageHead } from "@/lib/page-head";
import { LoadingPage } from "@/components/learning/Common";
import { ProgressPage } from "@/components/learning/ProgressPage";
const query=queryOptions({queryKey:["progress"],queryFn:progressApi.get});
export const Route=createFileRoute("/_shell/progress")({head:()=>pageHead("My Progress","Track your solved problems, quiz scores, XP, topic mastery and achievements."),loader:({context})=>context.queryClient.ensureQueryData(query),pendingComponent:LoadingPage,component:Page});
function Page(){const {data}=useSuspenseQuery(query);return <ProgressPage data={data}/>;}

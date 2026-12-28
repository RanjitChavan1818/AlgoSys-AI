import { createFileRoute } from "@tanstack/react-router";
import { queryOptions, useSuspenseQuery } from "@tanstack/react-query";
import { learnApi } from "@/services/api";
import { Library } from "@/components/learning/Library";
import { LoadingPage } from "@/components/learning/Common";
import { pageHead } from "@/lib/page-head";
const query = queryOptions({ queryKey: ["topics"], queryFn: learnApi.topics });
export const Route = createFileRoute("/_shell/learn")({
 head: () => pageHead("Learn DSA", "Explore twelve DSA topics and your gamified learning journey."),
 loader: ({context})=>context.queryClient.ensureQueryData(query), pendingComponent: LoadingPage, component: Page,
});
function Page(){const {data}=useSuspenseQuery(query);return <Library topics={data}/>;}

import { createFileRoute } from "@tanstack/react-router";
import { CoursePage } from "@/components/course/CoursePage";
import { pageHead } from "@/lib/page-head";

export const Route = createFileRoute("/_shell/learn_/sorting/$chapter")({
  validateSearch: (input: Record<string, unknown>): { lesson?: string } =>
    typeof input["lesson"] === "string" ? { lesson: input["lesson"] } : {},
  head: ({ params }) =>
    pageHead(params.chapter.replaceAll("-", " "), "Sorting lessons and exercises"),
  component: Page,
});
function Page() {
  const { chapter } = Route.useParams();
  const { lesson } = Route.useSearch();
  return <CoursePage course="sorting" chapter={chapter} lesson={lesson} />;
}

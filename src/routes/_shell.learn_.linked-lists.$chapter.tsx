import { createFileRoute } from "@tanstack/react-router";
import { CoursePage } from "@/components/course/CoursePage";
import { pageHead } from "@/lib/page-head";

export const Route = createFileRoute("/_shell/learn_/linked-lists/$chapter")({
  validateSearch: (input: Record<string, unknown>): { lesson?: string } =>
    typeof input["lesson"] === "string" ? { lesson: input["lesson"] } : {},
  head: ({ params }) =>
    pageHead(params.chapter.replaceAll("-", " "), "Linked Lists lessons and exercises"),
  component: Page,
});
function Page() {
  const { chapter } = Route.useParams();
  const { lesson } = Route.useSearch();
  return <CoursePage course="linked-lists" chapter={chapter} lesson={lesson} />;
}

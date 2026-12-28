import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { it, expect, vi, afterEach } from "vitest";
import { ActivityCard } from "@/components/ai/ActivityCard";
import { chatApi } from "@/services/api";
import type { Card } from "@/types/activities";

vi.mock("@/components/ai-elements/message", () => ({
  MessageResponse: ({ children }: { children: string }) => <pre>{children}</pre>,
}));
afterEach(() => vi.restoreAllMocks());
function show(card: Card) {
  const update = vi.fn();
  render(
    <QueryClientProvider client={new QueryClient()}>
      <ActivityCard card={card} update={update} ask={vi.fn()} />
    </QueryClientProvider>,
  );
  return update;
}
it("persists quiz choices without grading locally", async () => {
  const card: Card = {
    kind: "generate_quiz",
    id: 1,
    version: 2,
    index: 0,
    questions: [{ question: "Choose", id: "1", options: ["A", "B", "C", "D"] }],
    topic: "Arrays",
    difficulty: "Easy",
    answers: {},
    count: 1,
    result: null,
  };
  const request = vi.spyOn(chatApi, "activity").mockResolvedValue(card);
  const update = show(card);
  expect(screen.queryByText(/Correct ·/)).toBeNull();
  fireEvent.click(screen.getByText("B"));
  await waitFor(() => expect(update).toHaveBeenCalled());
  expect(request).toHaveBeenCalledWith(1, {
    version: 2,
    index: 0,
    answers: { "1": 1 },
    action: "draft",
  });
});
it("limits task navigation to internal routes", () => {
  show({
    kind: "recommend_problems",
    id: 3,
    version: 1,
    items: ["//external", "/practice/two-sum"].map((route) => ({
      route,
      title: route,
      topic: "Arrays",
      difficulty: "Easy",
      solved: false,
    })),
  });
  expect(screen.getByRole("link").getAttribute("href")).toBe("/practice/two-sum");
});
it("hides paused interview question and offers resume", () => {
  show({
    kind: "mock_interview",
    topic: "Java",
    difficulty: "Medium",
    count: 3,
    id: 2,
    version: 2,
    state: "paused",
    question: "Next question",
    history: [],
  });
  expect(screen.queryByText(/Next question/)).toBeNull();
  expect(screen.getByText("Resume")).toBeTruthy();
});

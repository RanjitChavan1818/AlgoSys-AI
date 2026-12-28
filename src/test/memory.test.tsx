import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import { MemorySettings } from "@/components/ai/MemorySettings";
import { memoryApi } from "@/services/api";

afterEach(() => vi.restoreAllMocks());
it("keeps preferences visible when disabled and requires confirmation to clear", async () => {
  const data = {
    enabled: false,
    options: { programming: ["Java"] },
    items: [{ category: "programming", value: "Java", source: "chat", updated: "" }],
  };
  vi.spyOn(memoryApi, "get")
    .mockResolvedValueOnce(data)
    .mockResolvedValue({ ...data, items: [] });
  const remove = vi.spyOn(memoryApi, "remove").mockResolvedValue({ ...data, items: [] });
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemorySettings uid="test" busy={false} />
    </QueryClientProvider>,
  );
  fireEvent.click(screen.getByLabelText("Memory Settings"));
  await screen.findByText("Java");
  expect((screen.getByLabelText("Edit Programming language") as HTMLButtonElement).disabled).toBe(
    true,
  );
  fireEvent.click(screen.getByText("Clear all memories"));
  expect(remove).not.toHaveBeenCalled();
  fireEvent.click(screen.getByText("Confirm removal"));
  await waitFor(() => expect(remove).toHaveBeenCalledOnce());
  await screen.findByText("No saved preferences yet.");
});

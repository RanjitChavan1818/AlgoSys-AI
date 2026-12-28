import { afterEach, describe, expect, it, vi } from "vitest";
import { ReadableStream } from "node:stream/web";
import { TextDecoderStream } from "node:stream/web";
import { chatApi } from "@/services/api";

afterEach(() => vi.unstubAllGlobals());

function mockStream(text: string) {
  const bytes = new TextEncoder().encode(text);
  vi.stubGlobal("TextDecoderStream", TextDecoderStream);
  const body = new ReadableStream({
    start(controller) {
      for (const b of bytes) controller.enqueue(Uint8Array.of(b));
      controller.close();
    },
  });
  const fetch = vi.fn().mockResolvedValue({ ok: true, body });
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

describe("Tutor transport", () => {
  it("streams multilingual text across arbitrary byte splits without resending history", async () => {
    const fetch = mockStream(
      '{"start":7}\n{"delta":"नमस्कार"}\n{"delta":" Hello"}\n{"done":true}\n',
    );
    const chunks: string[] = [];
    const turn = { message: "Hi", requestId: "one" };
    await chatApi.send("chat", turn, new AbortController().signal, (d) => chunks.push(d));
    expect(chunks).toEqual(["नमस्कार", " Hello"]);
    expect(JSON.parse(fetch.mock.calls[0]![1].body)).toEqual(turn);
  });
  it("rejects a truncated stream", async () => {
    mockStream('{"delta":"part"}\n');
    await expect(
      chatApi.send(
        "chat",
        { requestId: "one", message: "hi" },
        new AbortController().signal,
        vi.fn(),
      ),
    ).rejects.toThrow(/interrupted/);
  });
  it("uses the regenerate endpoint and surfaces safe errors", async () => {
    const fetch = mockStream('{"error":"Quota reached"}\n');
    await expect(
      chatApi.send("chat", { requestId: "two", prompt: 1 }, new AbortController().signal, vi.fn()),
    ).rejects.toThrow(/Quota/);
    expect(fetch.mock.calls[0]![0]).toMatch(/regenerate\/$/);
  });
});

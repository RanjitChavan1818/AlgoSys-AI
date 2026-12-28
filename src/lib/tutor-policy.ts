import { z } from "zod";
export function lessonContext(message: string, topic: string, theory = "") {
  const text = message.trim().toLowerCase();
  if (
    /^(explain (this concept|code line by line)|give (another example|me a hint)|clear my doubt|generate practice questions|explain my mistake|interview preparation)[.!?]*$/.test(
      text,
    )
  )
    return true;
  if (
    /\b(this (step|visualization|visualisation|problem|task|recurrence|state|lesson|algorithm|code|example|topic|operation|concept|solution)|the above|here in this lesson)\b/.test(
      text,
    )
  )
    return true;
  const primary = topic
    .toLowerCase()
    .replace(/\b(stacks|trees|queues|graphs|arrays|strings)\b/g, (w) => w.slice(0, -1));
  if (/\b(explain (the |current )?(step|visualization)|give me a hint|what is the (time|space) complexity|compare these algorithms)\b/.test(text)) return true
  if (/\bdp\b/.test(primary)&&/\b(dp|recurrence|memoization|tabulation|dynamic programming|dp state)\b/.test(text))return true
  const explicit = text.match(/\b(?:stack|queue|tree|graph|array|string)s?\b/g);
  if (explicit?.length) return explicit.some((w) => primary.includes(w.replace(/s$/, "")));
  const words = new Set((primary + " " + theory.toLowerCase()).match(/[a-z]+/g));
  return (text.match(/[a-z]+/g) ?? []).some(
    (w) =>
      words.has(w) &&
      /^(stacks?|queues?|trees?|heap|bst|avl|inorder|preorder|postorder|push|pop|overflow|underflow|enqueue|dequeue|deque|postfix|infix|prefix|bfs|dfs|traversal|rotations?|arrays?|linked|binary|recursion|sorting|pointers?|pivot|nodes?|strings?|palindrome|anagram|hashing|graphs?|dijkstra|prim|kruskal|bellman|floyd|kosaraju|kahn|dsu|scc|mst|hash|collisions?|buckets?|probing|rehashing|lcs|lis|knapsack|fibonacci|bitmask|loops?|functions?|histogram|brackets?|parentheses|monotonic|lifo|fifo|trie)$/.test(
        w,
      ),
  );
}
export const tutorRequestSchema = z.object({
  message: z.string().trim().min(1, "Enter a message.").max(12000),
  topic: z.string().max(100),
  difficulty: z.enum(["Easy", "Medium", "Hard"]),
  history: z
    .array(z.object({ role: z.enum(["user", "assistant"]), content: z.string().max(24000) }))
    .max(200),
});
export function tutorMessages(input: z.infer<typeof tutorRequestSchema>) {
  const messages = [...input.history];
  if (messages.at(-1)?.role !== "user" || messages.at(-1)?.content !== input.message)
    messages.push({ role: "user", content: input.message });
  return messages;
}

import { Link } from "@tanstack/react-router";

const choices = [
  ["Sorted pair sum", "Two pointers at opposite ends"],
  ["Unsorted pair sum", "Hash map of earlier values"],
  ["Fixed contiguous segment", "Fixed sliding window with a cheap update"],
  [
    "Longest valid segment",
    "Variable window if shrinking restores validity and discarded starts stay invalid",
  ],
  ["Repeated sums on static data", "Prefix sums"],
  ["Offline range increments", "Difference array"],
  ["Maximum nonempty contiguous sum", "Kadane’s algorithm"],
  ["Duplicates and counts", "Hashing or bounded counters"],
  ["Exact subarray sum with negatives", "Prefix sum and hash map"],
  ["Sorted search", "Binary search"],
  ["Sort only zeros, ones and twos", "Dutch National Flag"],
  ["Strict majority", "Boyer-Moore, then verify the candidate"],
  ["Overlapping intervals", "Sort by start, then merge"],
  ["First missing positive", "Index placement for values in 1…n"],
];
export function ArrayGuide() {
  return (
    <details className="panel mb-5 p-4 text-sm">
      <summary className="cursor-pointer font-semibold">
        How to Choose the Right Array Technique
      </summary>
      <p className="my-3 text-muted-foreground">
        Use these clues as starting points. Check ordering, signs, memory limits and whether the
        input can change.
      </p>
      <table className="w-full text-left">
        <thead>
          <tr>
            <th>Problem clue</th>
            <th>Try first</th>
          </tr>
        </thead>
        <tbody>
          {choices.map(([a, b]) => (
            <tr className="border-t" key={a}>
              <td className="py-2 pr-3">{a}</td>
              <td>{b}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <nav className="mt-3 flex flex-wrap gap-4 text-cyan">
        {[
          ["searching", "Searching"],
          ["sorting", "Sorting"],
          ["hashing", "Hashing"],
          ["dp", "Dynamic Programming"],
        ].map(([id, name]) => (
          <Link key={id} to="/learn/$topicId" params={{ topicId: id! }}>
            {name} →
          </Link>
        ))}
      </nav>
    </details>
  );
}

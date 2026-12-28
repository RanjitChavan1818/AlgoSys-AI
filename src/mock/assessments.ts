import type { Assessment } from "@/types/learning";
export const assessments: Assessment[] = [
  { id: "core-dsa", title: "Core DSA Checkpoint", topic: "Mixed", minutes: 10, xp: 80, questions: [
    { id: "1", topic: "Searching", question: "What is the worst-case time complexity of binary search on a sorted array of n elements?", options: ["O(n)", "O(log n)", "O(n log n)", "O(1)"], answer: 1, explanation: "Each comparison halves the remaining range, so at most log₂ n steps are needed." },
    { id: "2", topic: "Stack", question: "Which data structure is best suited to check balanced parentheses?", options: ["Queue", "Stack", "Heap", "Hash set"], answer: 1, explanation: "The most recent unmatched opening bracket must close first — last in, first out." },
    { id: "3", topic: "Sorting", question: "Which sort is stable and runs in O(n log n) in the worst case?", options: ["Quick sort", "Heap sort", "Merge sort", "Selection sort"], answer: 2, explanation: "Merge sort always splits evenly and keeps equal items in order." },
    { id: "4", topic: "Hashing", question: "Average time to look up a key in a hash map?", options: ["O(1)", "O(log n)", "O(n)", "O(n²)"], answer: 0, explanation: "A good hash function sends you directly to the right bucket." },
    { id: "5", topic: "Linked Lists", question: "Detecting a cycle with Floyd's algorithm uses how much extra space?", options: ["O(n)", "O(log n)", "O(1)", "O(n²)"], answer: 2, explanation: "Only two pointers (slow and fast) are stored." },
    { id: "6", topic: "Graphs", question: "Which traversal finds the shortest path in an unweighted graph?", options: ["DFS", "BFS", "In-order", "Dijkstra only"], answer: 1, explanation: "BFS explores in rings of increasing distance from the start." },
    { id: "7", topic: "Arrays", question: "Inserting at the start of an array of n elements costs:", options: ["O(1)", "O(log n)", "O(n)", "O(n log n)"], answer: 2, explanation: "Every existing element shifts one position right." },
    { id: "8", topic: "Dynamic Programming", question: "Memoisation primarily removes:", options: ["Recursion", "Overlapping subproblem recomputation", "The need for a base case", "Loops"], answer: 1, explanation: "Each subproblem's answer is cached and reused instead of recomputed." },
  ] },
  { id: "sorting-sprint", title: "Sorting Sprint", topic: "Sorting", minutes: 5, xp: 40, questions: [
    { id: "1", topic: "Sorting", question: "Bubble sort's best case (already sorted, with early exit) is:", options: ["O(n²)", "O(n)", "O(log n)", "O(1)"], answer: 1, explanation: "One pass with no swaps proves the array is sorted." },
    { id: "2", topic: "Sorting", question: "Selection sort makes how many swaps at most?", options: ["n − 1", "n²", "log n", "n log n"], answer: 0, explanation: "One swap per position, except the last." },
    { id: "3", topic: "Sorting", question: "Insertion sort is fastest on:", options: ["Reverse-sorted data", "Random data", "Nearly sorted data", "Data with duplicates"], answer: 2, explanation: "Each item moves only a few places, giving close to O(n)." },
  ] },
];

# Stack, Queue and Trees

The Learn DSA cards open the shared course outline. Each topic below has two lessons with five MCQs per lesson and five interview prompts across the pair. The Visualize tab opens the current lesson's demonstration. The selector also offers other demonstrations in that module.

| Topic path under /learn/ | Coding | Examples of interactive modes |
| --- | ---: | --- |
| stack/fundamentals | 5 | Push, pop, peek, bounded failure states |
| stack/applications | 5 | Linked head, factorial frames, brackets, infix conversion, prefix and postfix evaluation |
| stack/algorithms | 10 | Next greater and smaller, stock span, min stack, histogram |
| queue/fundamentals | 4 | FIFO and nonwrapping linear slots |
| queue/types | 5 | Linked queue, circular slots, deque, min and max heaps |
| queue/algorithms | 11 | Stack and queue conversions, window extrema, graph BFS, round robin, Josephus |
| trees/fundamentals | 6 | Subtree, shape tests, depth and height |
| trees/binary-tree | 9 | Build, insert, delete, search, height, leaf count, invert |
| trees/traversal | 7 | Recursive DFS orders, level, zigzag, vertical, Morris inorder and preorder |
| trees/bst | 7 | Build, search, delete, predecessor and successor, validation, midpoint comparison |
| trees/advanced | 6 | Diameter, maximum path sum, LCA, AVL insertion and rotations, heaps, trie |

## Maintenance

From the backend directory with the project environment activated, run `python manage.py seed_structures stack queue trees`. The command validates the bundled reference programs against independent expected answers before writing. It upserts existing chapter and lesson keys inside a transaction. Keep those slugs and task IDs stable to retain associations. No schema migration is needed.

The lesson sources in `api/structures` use pipe-separated fields. A hash starts a chapter. Tildes separate theory paragraphs or diagram lines. The companion files ending in `_qa.txt` and `_tasks.txt` use the lesson slug as their first field. A question mark after the slug marks an interview prompt. Only maintainers should supply seed files. The offline Python trace generator executes repository examples. Learner submissions go through the server judge.

The 75 problems have 825 checked cases, including 150 visible and 675 hidden. Every submitted program must pass every case. Matching a finite test suite cannot prove correctness on arbitrary inputs. Python practice uses the existing isolated runner. Java, C and C++ each have one worked example per chapter, shared across the chapter's lessons. Their live execution requires the configured course judge. General AI responses require the Lovable gateway. Basic greeting responses work locally.

Compact tree values use breadth-first order with null for absent children and no child tokens for missing parents. Omit trailing nulls. EMPTY represents no root. Insertion-order labs explicitly take keys instead. Tree traces accept up to 20 real input nodes. Levels and depths start at zero. Height counts edges with empty height −1. General mutation uses the first BFS gap and deepest-rightmost replacement. Strict BST insertion ignores duplicates. The graph demonstration uses undirected edges with single-digit vertex IDs and starts at zero.

## Files

- Django integration uses `config/urls.py`, `api/views.py`, `api/course.py`, `api/ai.py`, `api/management/commands/seed_structures.py`, `api/structures/` and `api/test_structures.py`.
- The frontend changes use `src/routes/_shell.learn_.$topicId.tsx` and the stack, queue and trees chapter routes. TanStack regenerates `src/routeTree.gen.ts`.
- Shared UI and types use `src/components/course/{CoursePage,LessonTabs,StructureLab}.tsx`, `src/types/course.ts`, `src/lib/{structure-lab,queue-lab,tree-lab,tutor-policy}.ts`, `src/services/api.ts` and `src/test/structures.test.tsx`.

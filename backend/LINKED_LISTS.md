# Linked Lists

Open /learn/linked-lists after signing in. The five chapter slugs are fundamentals, singly, doubly, circular and algorithms. A lesson query selects a subtopic, such as /learn/linked-lists/algorithms?lesson=cycles.

## Import and progress

Run from the repository root with the project virtual environment.

    .\backend\.venv\Scripts\python.exe backend\manage.py seed_linked_lists

This command runs trusted repository examples during import. It upserts the chapter and lesson slugs inside a transaction. Keep published slugs and problem IDs stable. Import replaces any matching curriculum edits made in admin. It does not create learner records, award XP or modify unrelated chapters. The stored Medium-Advanced label fits the existing 16-character field and the outline API expands it for display.

## Changed files

- backend/api/linked/ contains __init__.py, lessons.txt, questions.txt, interviews.txt, methods.txt, strategies.txt, tasks.txt, extra.txt, structures.py, problems.py, oracles.py, portable.py and test_structures.py.
- backend/api/management/commands/seed_linked_lists.py imports the course. The shared seed_course.py accepts an optional trace formatter for node identities.
- backend/config/urls.py, backend/api/views.py and backend/api/course.py connect authenticated course data, statistics and difficulty labels.
- src/routes/_shell.learn_.$topicId.tsx and src/routes/_shell.learn_.linked-lists.$chapter.tsx handle the listing and chapter routes. TanStack regenerates src/routeTree.gen.ts.
- src/components/course/CoursePage.tsx, LessonTabs.tsx and ListLab.tsx display the five cards, comparison table, worked examples, questions and pointer diagrams.
- src/lib/list-lab.ts records pointer transitions. src/types/course.ts types the extra lesson fields.
- backend/api/test_linked.py, backend/api/linked/test_structures.py and src/test/linked.test.tsx cover the course, structure invariants and interactive lab.

## Practice format

Use one space-separated integer sequence per list, or EMPTY. Position indices are zero-based. Distance from the end counts from one. Invalid ordinary indices produce INVALID in tasks with that contract. The reverse and k-way merge exercises adapt existing catalog examples to these output conventions.

Cycles specify the tail destination or −1. Intersections specify two private prefixes and a shared suffix. Random-pointer inputs use one destination index per node with −1 for null. Multilevel fixtures contain a top-level chain plus one child level. Exact expected stdout and successful exit status are required on all grading cases. Finite output tests cannot establish allocation identity, algorithm choice or asymptotic complexity. Direct structure tests check identity, endpoint links and independence separately.

## Scope

The course has 130 graded items and 30 ungraded interview prompts. Each of 50 coding tasks has a visible sample, with 517 additional hidden cases in total. The 59 Python examples include four complete layout drivers sharing a configurable Chain implementation. Java, C++ and C each have six compiled demonstrations.

The pointer lab accepts up to 12 input values per chain and control values up to 30. Addresses are illustrative. The traces use stable node identifiers and follow live links. Large-chain tests exercise iterative methods on 10,000 nodes in each layout. Recursive methods remain limited by the available call stack.

Python submissions use the bounded runner. Interactive C, C++ and Java execution needs the existing external judge configuration. Tutor responses depend on the AI gateway.

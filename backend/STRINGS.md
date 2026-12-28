# Strings

Open /learn/strings after signing in. The three chapter slugs are fundamentals, algorithms and advanced. The optional lesson query parameter picks a subtopic.

Use the backend virtual environment from the repository root.

    .\backend\.venv\Scripts\python.exe backend\manage.py seed_strings

The command imports trusted repository sources. It runs authored reference programs during seeding and overwrites matching lesson content, including local edits to those lessons. Keep lesson slugs and problem IDs stable to preserve progress. The command uses the existing Chapter, Lesson, LessonProgress and Activity schema. No migration is required.

## Files for this update

- backend/api/strings/__init__.py, lessons.txt, quiz.txt, tasks.txt and portable.py contain the course sources.
- backend/api/management/commands/seed_strings.py imports the curriculum and reuses two Fundamentals exercises and catalog examples.
- backend/config/urls.py and backend/api/views.py connect Strings to existing course endpoints and learner statistics.
- src/routes/_shell.learn_.$topicId.tsx and src/routes/_shell.learn_.strings.$chapter.tsx handle the grid and detail pages. TanStack regenerates src/routeTree.gen.ts.
- src/components/course/CoursePage.tsx, LessonTabs.tsx and StringLab.tsx display the course, navigation, practice and playback.
- src/lib/string-lab.ts runs the visualizations. src/types/course.ts adds the Advanced chapter label.
- backend/api/test_strings.py and src/test/strings.test.tsx exercise the module.

## Verification and limits

The 50 tasks have 50 visible examples and 713 hidden checks. Two tasks use existing independent fixtures. Other tasks have hand-authored sample outputs and additional inputs with expected outputs computed from the reference at import. Finite tests verify output on these inputs. They cannot prove general correctness or enforce algorithm choice.

Python submissions use the existing sandbox. Java, C and C++ submissions require COURSE_JUDGE_URL and the configured judge credentials. Each subtopic has a compiled-language companion demonstration with a fixed example. Python examples have line notes and recorded traces. The tutor uses the existing server-side AI gateway.

Interactive inputs are bounded to 32 UTF-16 units for text and 24 for the second input. Algorithms compare Unicode code points without normalization or grapheme clustering. The trie exercise and lab cover prefix search within Strings. The dynamic programming lesson links to /learn/dp.

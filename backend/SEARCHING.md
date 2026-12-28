# Searching

Sign in and open /learn/searching. The two detail routes end in /linear-search and /binary-search. The lesson query parameter selects a section, for example /learn/searching/binary-search?lesson=capacity.

## Import

From the repository root run

    .\backend\.venv\Scripts\python.exe backend\manage.py seed_searching

This command runs trusted repository examples, checks expected outputs and updates the Searching namespace in a single transaction. A repeat import replaces lesson content including local admin edits. Preserve the chapter, lesson and exercise identifiers when updating content. Existing curriculum models handle completion, mastery and bookmarks. The import does not create learners or award XP.

## Files changed or added

- backend/api/searching/ contains __init__.py, lessons.txt, quiz.txt, interviews.txt, tasks.txt, tasks.py, checks.py and portable.py.
- backend/api/management/commands/seed_searching.py imports content. The shared seed_course.py recorder now takes an optional step limit with the original default.
- backend/api/views.py and backend/config/urls.py connect the catalog and course API.
- src/components/course/CoursePage.tsx and LessonTabs.tsx handle shared navigation, explanations and interview material.
- src/components/course/SearchLab.tsx and src/lib/search-lab.ts implement nine modes with the existing linear and binary step generators.
- src/types/course.ts defines the optional Searching content.
- src/routes/_shell.learn_.$topicId.tsx opens the course. The _shell.learn_.searching.$chapter.tsx route handles details. The corresponding arrays and strings chapter routes pass the shared course identifier. TanStack regenerates src/routeTree.gen.ts.
- backend/api/test_searching.py and src/test/searching.test.tsx exercise the API, grading, progress, inputs, controls and algorithm results.

## Limits and checks

The two cards count 30 and 55 graded items respectively. Twenty interview prompts are separate. Each task has one visible sample. The remaining 244 grading cases are hidden. New fixtures use independent small-input calculations and the reused counting task uses its existing keyed cases. Output checks cannot establish asymptotic runtime or enforce a specific strategy.

The lab accepts up to 20 integers. Counts represent inspected positions, excluding input validation. The Koko lab counts complete feasibility checks. Binary search and linear search can find different occurrences when duplicates exist.

Python submissions run in the existing bounded runner. Interactive execution of other languages depends on COURSE_JUDGE_URL and judge credentials. The AI Tutor uses the existing gateway configuration.

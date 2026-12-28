# Sorting

Sign in at /learn/sorting. The six chapter slugs are bubble-sort, selection-sort, insertion-sort, merge-sort, quick-sort and heap-sort. The lesson query parameter selects principles or techniques. All six pages use the same dynamic route.

## Import

From the project root run

    .\backend\.venv\Scripts\python.exe backend\manage.py seed_sorting

The command imports trusted repository content into the existing Django curriculum tables in one transaction. It validates reference output before publishing. Preserve chapter and lesson slugs and task identifiers when editing. Running the importer replaces matching course content including administrator edits. It does not delete user data or grant XP.

## Changed files

- backend/api/sorting/ contains __init__.py, lessons.txt, quiz.txt, interviews.txt, variants.txt, tasks.txt, tasks.py and portable.py.
- backend/api/management/commands/seed_sorting.py imports the curriculum and reuses five exercises from the existing Arrays bank.
- backend/api/views.py and backend/config/urls.py connect catalog progress and authenticated course endpoints.
- src/routes/_shell.learn_.$topicId.tsx and src/routes/_shell.learn_.sorting.$chapter.tsx handle the overview and topic routes. TanStack regenerates src/routeTree.gen.ts.
- src/components/course/CoursePage.tsx and LessonTabs.tsx integrate navigation, the overview lab, course material and assessment controls.
- src/components/course/SortLab.tsx and src/lib/sort-lab.ts supply the six interactive traces and comparison table. src/types/course.ts defines the additional lesson data.
- src/test/sorting.test.tsx and backend/api/test_sorting.py cover algorithms, controls, reference outputs, permissions, grading and reimport.

## Verification and scope

The 108 graded items comprise 60 concept questions, 18 dry runs and 30 coding tasks. The 30 interview prompts are ungraded. The 373 coding cases include 30 visible samples and 343 hidden checks. Demonstrations comprise 37 Python examples and one Java, C++ and C implementation per algorithm, available from both sections of each chapter.

Frontend tests compare trace outputs with numeric array sorting. The isolated Python runner checks each primary sort against Python sorted on 87 inputs per algorithm. These include empty and singleton sequences, signed values, sorted and reversed inputs, and all 81 four-element arrays over three possible values. Output testing cannot enforce a specific implementation or prove runtime complexity.

## Lab conventions

The visualizer accepts zero to twenty integer keys from −999 to 999. Clear the input to visualize an empty sequence. Active positions are cyan and ordered regions are green. Insertion and merge can have ordered regions that are still subject to later changes. Recursive calls appear in an indented tree.

The comparison lab uses the same input for every selected algorithm. An exchange of distinct positions counts as two array writes. Merge includes temporary-buffer writes. Insertion includes final key placement even when the key stays put. Comparisons count key comparisons. Array initialization, trace copies, rendering and playback delay are excluded. Quick Sort uses the last pivot for reproducible comparisons. Pivot choice is adjustable in its standalone lab.

Python submissions use the existing isolated runner. Student Java, C++ and C execution requires COURSE_JUDGE_URL and judge credentials. The tutor uses the existing AI gateway configuration.

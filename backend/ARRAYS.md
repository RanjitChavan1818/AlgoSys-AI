# Arrays

Start at /learn/arrays. The detail URL is /learn/arrays/<chapter>?lesson=<lesson>. Without a lesson parameter, the chapter opens at the saved or first unfinished lesson. The original Programming Fundamentals URLs continue to work.

## Import and progress

Run from the repository root after the normal Django migration and dependency setup.

    .\backend\.venv\Scripts\python.exe backend\manage.py seed_arrays

This module reuses Chapter, Lesson, LessonProgress and Activity. No new migration is needed. The import updates only the arrays namespace and verifies case outputs before writing. It never deletes users, lessons, attempts, completions or bookmarks. Treat authored course inputs as trusted Python source, not uploaded files. Keep published slugs and task titles stable because they identify curriculum and grading records. The command restores the published version over admin edits to the same lesson.

The authenticated API uses /api/course/arrays/ for its outline and /api/course/arrays/<chapter>/<lesson>/ for content and actions. The parent card derives completion from completed lessons. Each topic's mastery denominator includes its quiz questions and coding tasks. The numerator uses the best verified quiz result per lesson and unique accepted solutions. No XP is granted.

## Coverage

- Sixteen chapters contain three ordered subtopic lessons each. The 98 Python examples include recorded execution frames. The 16 chapter-level companion programs are each available in C, C++ and Java.
- The 75 coding tasks include nine reused from the Programming Fundamentals challenge source. Reuse shares educational content while learner attempts remain scoped to their lesson. 100 concept MCQs, 30 output predictions and 20 cost questions are separate from these tasks.
- There are 698 coding checks, including 75 visible examples. The original per-problem expected results are independently specified. Additional boundary outputs are computed from the reviewed Python references during import. Only the visible case is returned with the task. A submitted solution is tested in separate Monty sessions. Passing a finite test suite does not certify the requested asymptotic complexity or algorithm choice.
- The Array lab has all 16 requested operations plus three existing sorting generators. Use the algorithm selector to switch modes. Integer examples accept 1 to 16 entries. The packed memory model uses four-byte slots at a sample base address, not actual Python object addresses.
- Python examples and submissions use the existing resource-limited Monty subset. Live execution of edited C, C++ or Java examples requires the external judge described in COURSE.md. AI Tutor uses the existing server-side Lovable gateway. Existing standalone practice links retain the independent practice page's behavior.

## Files

Backend changes are in api/course.py, api/views.py, config/urls.py, api/management/commands/seed_arrays.py and api/arrays/ (lessons.txt, worked.txt, review.txt, problems.txt, tasks.py, portable.py and the package initializer). Tests are in api/test_arrays.py.

Frontend changes are in src/services/api.ts, src/types/course.ts, src/components/course/CoursePage.tsx, LessonTabs.tsx, ArrayLab.tsx, src/lib/array-lab.ts, src/routes/_shell.learn_.$topicId.tsx and src/routes/_shell.learn_.arrays.$chapter.tsx. TanStack regenerates src/routeTree.gen.ts. Tests are in src/test/arrays.test.tsx.

## Checks

    .\backend\.venv\Scripts\python.exe backend\manage.py test api.test_arrays
    npm.cmd run test -- --run src/test/arrays.test.tsx
    .\node_modules\.bin\tsc.cmd --noEmit
    npm.cmd run build

Use an isolated test database for the Django test command. Local C-family verification tools are not production runtime dependencies.

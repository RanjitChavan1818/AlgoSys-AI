# Programming Fundamentals

The course opens at /learn/programming-fundamentals. The older /learn/fundamentals URL remains usable. A lesson can be linked directly with a chapter path and a lesson query parameter, for example /learn/programming-fundamentals/loops?lesson=for-loops-and-ranges.

## Setup

Run the following commands at the repository root after creating the backend virtual environment and configuring PostgreSQL as described in README.md.

    .\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
    .\backend\.venv\Scripts\python.exe backend\manage.py migrate
    .\backend\.venv\Scripts\python.exe backend\manage.py seed_course

Restart Django after installing dependencies. Start the frontend as usual. The admin site is available at /admin/ with a Django staff account that has the relevant model permissions. Use createsuperuser if a local administrator is needed. Configure static files for the admin in production.

## Storage and content editing

- api/models.py and api/migrations/0002_chapter_lesson_lessonprogress.py add Chapter, Lesson and LessonProgress. The module slug scopes chapter identifiers. Sections, examples, questions and problems are structured JSON on Lesson. Completion, bookmarks, last visit, best score and solved IDs are per user. Activity stores assessment and submission results.
- api/admin.py, config/settings.py and config/urls.py enable curriculum management, admin sessions and DRF routing. The import replaces authored content matching existing slugs. Backport admin changes to the source files before reimporting. The import never deletes records. Keep published slugs, task titles and IDs stable.
- api/management/commands/seed_course.py reads lessons.txt, notes.txt, practice.txt, challenges.txt, drills.txt and worked.txt in the same folder. The importer executes only reviewed repository examples with local Python to generate trace data and expected outputs. Treat these files as executable source. Do not put student or model-generated submissions in them.
- api/course.py serves authenticated outlines, detail pages, progress actions and the gated final. api/views.py derives the parent topic's status and prevents marking the module complete in one click. Mastery counts best correct quiz answers plus distinct verified practice passes over all questions and problems. Completion counts explicitly completed lessons. No XP rule has been introduced.
- api/course_runner.py uses Monty for the Python subset. Each case has an independent session, with time, memory, recursion and output limits. No student code runs in the browser or under host CPython. api/guidance.py supplies practice hints. Reference outputs derived from the same solution are consistency checks, not independent proofs. Additional challenge fixtures have explicit expected answers.
- Python grading works locally. Optional COURSE_JUDGE_URL and COURSE_JUDGE_TOKEN configure an independently operated, trusted and isolated runner for non-Python examples. The endpoint receives JSON fields code, language and inputs. It must return results in order with integer exitCode and string stdout for each input. Expected answers stay on Django. Supply only a trusted HTTPS endpoint and apply service-level rate and resource limits before deployment.
- The course uses the existing AI API. Set LOVABLE_API_KEY on the backend for tutor requests. The standalone coding practice page retains the original simulation and cannot grant course credit.

## Frontend files

- src/routes/_shell.learn_.$topicId.tsx, src/routes/_shell.learn_.programming-fundamentals.$chapter.tsx and the TanStack-generated src/routeTree.gen.ts support the grid and chapter pages.
- src/components/learning/Library.tsx keeps the existing main card. src/components/practice/CodeEditor.tsx adds the C language option to the existing editor.
- src/components/course/CoursePage.tsx, LessonTabs.tsx, Trace.tsx and Diagrams.tsx provide navigation, study content, assessment controls and interactive labs.
- src/services/api.ts and src/types/course.ts contain the client contract.

## Checks

Use an isolated test database with a role permitted to create the Django test database. Never use a production database as the test database.

    .\backend\.venv\Scripts\python.exe backend\manage.py test backend\api
    npm.cmd run test -- --run
    .\node_modules\.bin\tsc.cmd --noEmit
    npm.cmd run build

Course tests live in api/test_course.py and src/test/course.test.tsx. The Django run checks the course seed twice, authentication, privacy, unlock rules, example outputs and all practice inputs.

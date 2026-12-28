# Code Mentor and adaptive learning

The existing Django environment and local curriculum are sufficient. Apply api.0009_mentor_daily with manage.py migrate. No new runtime service, model, training job or embedding sync is required.

## Static code analysis

POST /api/ai/code-mentor/ takes mode (smart, review or debug), programming_language, code, optional error_message, problem_statement and conversation_context. A diagnostic alone works in debug or smart mode. The client sends a UUID request_id for retries. The authenticated server sends only the submitted fields and explanation language through the existing Gemini provider. It validates the response and always sets execution_verified to false. It never calls a judge or writes grades.

Saving is off by default. With save enabled, the input and result are stored in CodeAnalysis. Authenticated GET and DELETE support individual records or the collection with explicit confirmation for clearing. The explicit handoff creates a separate saved conversation, even if history was disabled. Deleting an analysis does not delete a shared conversation. Never submit secrets. Pattern matching can catch only recognizable credentials. Cancellation aborts the browser request. An in-flight provider call may still finish and a requested save may commit.

## Evidence and scoring

The adaptive endpoint returns deterministic results for the authenticated learner. A topic here is a curriculum module. Each active lesson is identified by its database key. A task is identified by lesson and task ID. Simulated coding events, archived modules, chat estimates, static reviews and manual plan ticks do not count. Mixed assessments and AI quizzes without a reliable module mapping remain in overall quiz statistics only.

Two distinct graded lesson quizzes or attributable assessments are required. Below that threshold the module is Not Assessed, including when every lesson is complete. Confidence is Moderate after the minimum, High at five distinct checks plus coding evidence. This describes evidence coverage rather than a calibrated probability.

Compute the sum of available component scores times their weights divided by the sum of available weights. Each component is on a 0–100 scale.

- Assessment 30. Latest score per named assessment mapped to its module, including the fundamentals final.
- Coding 30. Distinct solved tasks divided by distinct attempted tasks, including recorded accepted tasks.
- Quiz 20. Mean first graded attempt per lesson.
- Revision 10. Latest qualifying spaced retake per lesson, averaged over lessons with such retakes.
- Completion 10. Completed lessons over active lessons when completion evidence exists.

Missing components are omitted. Scores from 85 are Strong, from 70 Good, from 50 Developing and below 50 Needs Revision. The separately labeled recent trend compares the latest three lesson quiz attempts with the preceding three. Topic mix may differ. Repeated failures identify unsolved tasks with multiple genuine attempts, without diagnosing a cause. Insights are cached for an hour per user and evidence hash.

## Difficulty and review

Start with Easy. Replay up to ten recent distinct tasks at each level, ordered by last attempt. A verified solution counts once. Require five tasks at each preceding level and 80% success to advance. After promotion, stay at that level until the rate falls to 60% or lower. A mean below 60 across at least two graded checks recommends review. Explicit difficulty overrides suggestions. Access stays unrestricted.

The first graded lesson quiz starts a review one day later. Replay subsequent graded events in timestamp order using the Django local date. Only the first attempt on or after the due date counts for that interval. At least 80% advances one step through 1, 3, 7, 14, 30 days. A 50–79% score moves back one step. Below 50% resets to one day. Dates, recall, interval and count are derived from existing timestamped activities. Same-day retries and visits cannot advance the schedule twice.

Settings overrides are MASTERY_WEIGHTS, MIN_GRADED_CHECKS, DIFFICULTY_SAMPLE, DIFFICULTY_PROMOTE, DIFFICULTY_DEMOTE and REVISION_DAYS. Use positive weights, ascending positive intervals and fractional difficulty thresholds.

## Daily work and navigation

One DailyAssignment per user and local date stores task references. Completion is recalculated from current verified records. Changing the selected saved plan or daily minutes regenerates the day. The latest saved plan supplies available minutes, goal and unfinished lesson order. Otherwise use the opted-in goal and a suggested 60-minute budget. Prioritize due recall, a lesson, up to three unsolved problems and a short lesson quiz if appropriate. Estimates are planning allowances, not tracked time. Embedded problems and quizzes open their owning lesson.

No hard prerequisite graph is present. The roadmap uses the saved plan, low assessed mastery, most recently visited module and published order for suggestions. Earlier incomplete lessons in the same module may be shown as preparation. Navigation remains open.

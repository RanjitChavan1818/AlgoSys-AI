# Assistant activities

Django owns the learner identity and the interactive state. Install the pinned requirements in the backend virtual environment and apply Django migrations through api.0008. Use the existing Gemini settings and local knowledge index. No separate graph server, queue, checkpointer or index rebuild is required.

## Execution

The existing Send view checks conversation ownership and request IDs. Memory operations, ordinary chat and normal tutoring retain their existing paths. For activity turns, agent/routing.py proposes tools. Gemini can select from a limited set of declared functions with automatic execution disabled. The registry rejects unknown fields, including ownership arguments. The graph checks the pending message before each handler and locks it before atomic publication. A cancelled request cannot publish late results. A provider request already in flight may still consume quota.

The graph does not loop. Limits are five calls and three model rounds per turn. External generation uses the existing Gemini client timeout. Per-tool elapsed checks discard over-budget results. Usage metadata contains tool names, model round counts and exception classes. Do not enable external graph tracing for learner conversations.

## Client contract

The authenticated conversation endpoint returns cards on assistant messages. During streaming, status events are display hints. Reloading the conversation after completion restores the authoritative cards.

POST /api/ai/activities/{id}/ accepts action and version. Use the version of the last response. A stale mutation is rejected. Reload after a conflict.

- Quiz actions are draft, submit and retake. Send the answers mapping and index on draft and submit. The server validates all IDs and requires a complete submission. Correct answers and explanations are disclosed only after grading. An explicit retake creates a new attempt. No XP is awarded.
- Interviews accept answer, skip, pause, resume and end. Use the dedicated answer input on the interview card. Each answer is assessed as an estimate. No interview scores become verified academic results.
- A plan stays a draft until save. GET /api/ai/plans/ lists saved plans. POST /api/ai/plans/{id}/ accepts update with minutes or a zero-based day and checked, or delete. Saved copies survive conversation deletion. Plan checks never change lesson completion.

## Verification

Run the Django api.test_agent and api.test_personalization suites against an isolated test database. Run the frontend activities tests and full TypeScript and build checks. Automated model fixtures verify contracts independently of provider availability. For live checks use synthetic learner data, inspect returned cards and citations, and roll back verification transactions.

# AlgoSys Django API

Run in two PowerShell terminals from the repository root. Django uses PostgreSQL
at localhost on port 5432 with database AlgoSys and role postgres. Override these
defaults with PGHOST, PGPORT, PGDATABASE and PGUSER. Database names are case-sensitive.
Use a dedicated application role for deployment.

For local authentication create %APPDATA%\postgresql\pgpass.conf outside the repo
with a line matching the configured connection. Replace the final placeholder locally.

    localhost:5432:AlgoSys:postgres:YOUR_PASSWORD

Escape backslashes and colons in the password with a backslash. To use Django's
test runner, configure credentials for postgres and test_AlgoSys as well.
Before the first run, apply migrations. This creates tables without copying SQLite data.

    .\backend\.venv\Scripts\python.exe backend\manage.py migrate

Terminal 1 runs Django. Gmail handles delivery. Codes never appear in terminal output.

    .\backend\.venv\Scripts\python.exe backend\manage.py runserver 127.0.0.1:8000

Terminal 2 starts the existing client with VITE_API_BASE_URL set for that process.

    & .\backend\start.ps1

Open http://localhost:8080/register. Enter the six digits from the verification email.
If you closed the tab, log in using your pending credentials to resume verification.
Old activation links redirect to the verification page and cannot activate an account.
Use Forgot password on the login page for an existing active account.
See [Account verification and recovery](AUTH.md) for configuration, routes and tests.

## Configuration

For Gmail, open backend/gmail.ini in your project (copy backend/gmail.ini.example on a fresh checkout).
Under [gmail], fill in email = your sender address and app_password = your
Google App Password. Keep this plaintext file private and outside Git.
Stop both development servers, then run .\backend\start-email.ps1 from the root.
It checks SMTP login before starting Django and Vite. Restart after editing the file.

Set environment variables in the Django process before starting it.
For real delivery configure EMAIL_HOST, EMAIL_PORT (587), EMAIL_USE_TLS (1 for STARTTLS),
EMAIL_HOST_USER, EMAIL_HOST_PASSWORD and DEFAULT_FROM_EMAIL. Without email settings,
registration returns a configuration error. Disable request and response body logging
for authentication routes. Configure LOVABLE_API_KEY on the server for review, error explanations and quizzes and
optionally LOVABLE_MODEL. Never expose secrets through VITE variables.

For deployment set DJANGO_SECRET_KEY, ALLOWED_HOSTS (comma separated), WEB_URL
(client origin), API_URL (public API URL including /api), and the matching
VITE_API_BASE_URL at frontend build time. Use HTTPS. The default dev client command
uses Django locally and /api in production. No Supabase data is imported.

## Fresh checkout

    py -3.12 -m venv backend\.venv
    .\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
    .\backend\.venv\Scripts\python.exe backend\manage.py migrate
    .\backend\.venv\Scripts\python.exe backend\manage.py test backend\api

The catalog is a snapshot. Refresh it with node backend/catalog.cjs after installing
the root Node dependencies. Code runs are simulated. Optional outcome selects a demo
verdict (default Wrong Answer). No code is executed, no problems are marked solved
and no XP is awarded.


## Conversational assistant

Django loads backend/.env without replacing process environment settings. Copy
backend/.env.example only when no local file exists. Set AI_TUTOR_PROVIDER=gemini,
GEMINI_API_KEY and GEMINI_MODEL privately, then restart Django. Never use a VITE
variable for a key. The default candidate is gemini-3.1-flash-lite, a stable,
low-cost text model documented at
https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite .
The server verifies generateContent availability against the authenticated model
catalog before generation, caching positive checks for up to ten minutes. An empty
model setting uses the candidate. Missing access or an unsupported model returns
an error without switching providers. Check account access and quotas in Google AI
Studio. Disable request body and SDK debug logging.

Apply Django migration api 0005_assistant_conversations before using the assistant.
The JWT-authenticated /api/ai/conversations/ API stores per-user chat records in
PostgreSQL until cleared or deleted. Send and regenerate use a client UUID for
idempotency and return newline-delimited JSON over Django WSGI. Disable response
buffering on reverse proxies for streaming. Stop marks the pending response stopped
and closes the browser stream. Upstream work may continue until the next chunk
or timeout. Lesson tutor requests remain independent single turns.

### Memory and personalization

Apply Django migration api 0006_mentor_memory. AI memory starts disabled for every
account. Open Memory Settings in the assistant header to opt in. One canonical
value per preference category is shared across chats. Disable to pause use without
deleting preferences. Clearing a chat removes its summary and messages, while
clearing memories removes preferences independently of the conversation history.
The original chat messages remain visible until explicitly cleared or deleted.
Avoid entering credentials or private data in chats.

Use authenticated GET /api/ai/memory/ to read settings, options and entries,
PATCH with enabled, PUT with category and value, DELETE /api/ai/memory/<category>/
to remove one, or DELETE /api/ai/memory/ to clear all preferences.
Current requests take precedence over saved defaults. The model receives only
selected preferences and, on progress requests, aggregate records from active
courses. Simulated submissions are excluded. Revision candidates require latest
scores averaging below 60 percent on two or more distinct checks in a module.

Optional process settings AI_CONTEXT_TOKENS (16384), AI_INPUT_TOKENS (8192) and
AI_OUTPUT_TOKENS (8192) bound the estimated context and reserve output space.
The effective input budget is the smaller of the input limit and total less output.
The window keeps recent pairs, plus compact per-chat extracts of older questions,
approaches and decisions. Extraction runs locally when older pairs leave the window.
Original messages stay intact. AIMessage.usage.estimated_input_tokens is a local
estimate. prompt_token_count, candidates_token_count and total_token_count are
actual SDK values when available.

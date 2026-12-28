# AlgoSys hosting runbook

Configuration only. Render Free uses `KNOWLEDGE_PROVIDER=keyword-only` and `requirements-base.txt`. The existing PostgreSQL public curriculum and verified citations remain active. No weights or ML packages are needed. Keep automatic deployment off. Before rollout validate the full Gunicorn process tree under a 512 MB Linux limit, including simultaneous streaming and judge activity. The Windows [measurements and optional ONNX setup](backend/KNOWLEDGE.md) support this choice but cannot certify Render capacity.

## Local development

Use Python 3.12 in backend/.venv and Node 24. From the repository root run
`npm ci`, `npm ci --prefix backend/judge` and `python -m pip install -r backend/requirements.txt` with the virtual environment active.
Use backend/.env.example for ignored backend/.env and leave DATABASE_URL unset. Use local PostgreSQL PGHOST, PGPORT, PGUSER and PGDATABASE with pgpass. Keep local Gmail settings in ignored backend/gmail.ini. The ignored .secret and .otp-key files persist development keys. Start the existing database-backed app in separate terminals with
`python backend/manage.py runserver 127.0.0.1:8000` and `npm run dev -- --port 8080`.
Run `python backend/check_production.py` for independent deployment checks, static collection and HTTP probes using synthetic settings and an unreachable database.

## Vercel

Use the repository root, TanStack Start, Node 24, install `npm ci`, build `npm run build`. Leave output and start overrides empty. The Lovable plugin registers Nitro once and emits .vercel/output with a filesystem route followed by the SSR function using src/server.ts. No SPA rewrites.
Set only VITE_API_BASE_URL to the public API_URL including /api exactly once, then rebuild. Never put backend secrets in VITE variables. Check /login, /register, /u/demo, /practice/demo and /favicon.ico directly.
See [Vercel guidance](https://vercel.com/docs/frameworks/full-stack/tanstack-start).

## Render Free

Use render.yaml with backend as root. Importing a blueprint can start a deployment. Auto-deploy is disabled for subsequent pushes. The [native Python runtime](https://render.com/docs/native-runtimes) includes Node. Check the logged version and QuickJS installation.

Build with `pip install -r requirements-base.txt && node --version && npm ci --prefix judge && python manage.py collectstatic --noinput`.

Start with `gunicorn -c gunicorn.conf.py config.wsgi:application`. Render supplies PORT. One threaded WSGI worker shares model memory. Preserve streaming responses without proxy buffering and verify incremental delivery after hosting. Probe GET /api/health/ for liveness only.

Use production.env.example as a checklist for backend environment variables. Set DJANGO_ENV=production in the process environment. DEBUG stays off. Generate independent random DJANGO_SECRET_KEY and OTP_SECRET once with a password manager (at least 64 random characters each). Store securely across releases. Use the Render hostname in ALLOWED_HOSTS and its HTTPS address plus /api in API_URL. WEB_URL is the canonical Vercel HTTPS origin. List exact frontend origins separated by commas in CORS_ALLOWED_ORIGINS and CSRF_TRUSTED_ORIGINS. Include any verified health check host.

Only trust a proxy that overwrites X-Forwarded-Proto and prevents direct access. Confirm HTTPS redirects and forwarded HTTPS before increasing DJANGO_HSTS_SECONDS. The blueprint assumes HTTPS for all descendants of the API hostname. Review DJANGO_HSTS_SUBDOMAINS and DJANGO_HSTS_PRELOAD before using custom domains. The preload header alone does not register a domain.

## Neon and maintenance

Use Neon's pooled PostgreSQL URL with sslmode=require or verify-full for runtime DATABASE_URL. Django closes connections after each request and disables server-side cursors and automatic prepared statements. Never store production URLs in development dotenv files.

For a future approved migration, back up the target and open a separate temporary local shell at the reviewed commit with the production environment injected securely. From backend select the direct unpooled Neon URL as DATABASE_URL for that shell only. Verify the host, database and role against Neon. Review `python manage.py migrate --plan` before running `python manage.py migrate` once. Close the shell and retain pooled runtime settings. No paid shell, automatic migration, seeding or embedding jobs are required.

## Retrieval configuration

Set KNOWLEDGE_PROVIDER explicitly and restart on changes. Keep local-e5 for development. The optional onnx-e5 profile exceeded the memory target and is excluded from this blueprint. Production needs the published public KnowledgeDocument, KnowledgeChunk and completed KnowledgeIndexRun records plus their linked public curriculum. Verify with `python manage.py knowledge_stats` and `python manage.py evaluate_knowledge` before accepting traffic. Schema migration alone leaves a fresh database without that corpus. Plan a separate reviewed public-only import. Never copy student records or run index generation at startup.

## Integrations and limits

Keep AI_TUTOR_PROVIDER=gemini and use the existing server-side GEMINI_API_KEY and GEMINI_MODEL from the provider configuration. Supply LOVABLE_API_KEY from Lovable for gateway features. Optional COURSE_JUDGE_URL and PRACTICE_JUDGE_URL and their corresponding tokens come from the judge operators. QuickJS runs locally in Node.

[Render Free](https://render.com/docs/free) blocks Gmail SMTP ports. Arrange HTTPS email delivery before relying on OTP flows. EMAIL_HOST, EMAIL_PORT, EMAIL_USE_TLS, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD and DEFAULT_FROM_EMAIL are for SMTP-capable environments only. Private profile files remain under private-media outside WhiteNoise. Render storage is ephemeral until private persistent storage is added.

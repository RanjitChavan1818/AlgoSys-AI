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

Use Neon's pooled PostgreSQL URL with sslmode=require or verify-full for runtime DATABASE_URL. Django closes connections after each request and disables server-side cursors and automatic prepared statements. Keep NEON_DIRECT_URL and NEON_POOLED_URL in ignored backend/.env for maintenance only. Leave development DATABASE_URL unset. Set Render DATABASE_URL to the pooled value in its secret settings.

For a future approved migration, back up the target and open a separate temporary local shell at the reviewed commit with the production environment injected securely. From backend select the direct unpooled Neon URL as DATABASE_URL for that shell only. Verify the host, database and role against Neon. Review `python manage.py migrate --plan` before running `python manage.py migrate` once. Close the shell and retain pooled runtime settings. No paid shell, automatic migration, seeding or embedding jobs are required.

### Verified initial transfer and future synchronization

Step 6 completed on PostgreSQL 18. Both SSL connections reported the same database OID and Neon branch ID. The direct Django connection applied 28 migrations atomically, followed by a separate transaction using PostgreSQL COPY over an explicit column allowlist. The read-only local snapshot matched the imported rows byte for byte in UTC, including 63 chapters, 135 lessons, 811 documents, 1,870 chunks and one completed index run. All five sequences were restarted at maximum ID plus one. All 21 private tables remained empty. These counts describe this transfer only.

The pooled connection passed read-only Django checks with an in-memory user for four course modules, practice, assessments and topics. Keyword retrieval returned verified Binary Search, BFS, KMP and Merge Sort sources. No live model calls or hosting deployments were needed.

1. Read both maintenance URLs without logging them. Require SSL, compare branch ID, database OID, exact database and role names (including whitespace), and PostgreSQL version through both paths. Stop on any mismatch. Verify the actual Django connection again before writes. For initial provisioning require an empty target with no application objects.
2. Use the direct connection for existing migrations as described above. Check for no pending migrations, valid constraints and indexes, and empty user tables. Django creates content types and permissions. Do not copy local auth tables.
3. Take a repeatable-read, read-only local snapshot. Select Chapter by the module IDs in backend/api/catalog.json and Lesson by those chapters. Exclude archived module versions. Preserve full private server-side lesson JSON and IDs. Standalone practice and assessments ship with the code. Quiz rows belong to users.
4. Include only active public KnowledgeDocument and KnowledgeChunk rows and the latest successful KnowledgeIndexRun after inspecting its metadata. Preserve search vectors, arrays and hashes. Review the allowlist and scan for private data before transfer. Never run unrestricted dumps, seed commands or index builds on production.
5. Use a single direct transaction for the allowlisted import in dependency order. Compare all columns ordered by primary key, force deferred constraints, check uniqueness and references, and synchronize owned sequences before commit. An identical snapshot needs no writes. For subsequent changes review differences first, preserve IDs and progress references, upsert only approved additions or edits and publish a new completed run last. Stop on key collisions or removals.
6. Check the pooled connection, course and assessment APIs, private test filtering, keyword citations and account counts. Roll back failed transfers. If interrupted, inspect migration records, counts, checksums and sequences before retrying. For committed mistakes restore a verified backup to an isolated target and validate before switching connections. Never flush the live database.

## Retrieval configuration

Set KNOWLEDGE_PROVIDER explicitly and restart on changes. Keep local-e5 for development. The optional onnx-e5 profile exceeded the memory target and is excluded from this blueprint. Production needs the published public KnowledgeDocument, KnowledgeChunk and completed KnowledgeIndexRun records plus their linked public curriculum. Verify with `python manage.py knowledge_stats` and `python manage.py evaluate_knowledge` before accepting traffic. Schema migration alone leaves a fresh database without that corpus. For a new target use the reviewed public-only procedure above. Never copy student records or run index generation at startup.

## Integrations and limits

Keep AI_TUTOR_PROVIDER=gemini and use the existing server-side GEMINI_API_KEY and GEMINI_MODEL from the provider configuration. Supply LOVABLE_API_KEY from Lovable for gateway features. Optional COURSE_JUDGE_URL and PRACTICE_JUDGE_URL and their corresponding tokens come from the judge operators. QuickJS runs locally in Node.

### Transactional email

Development defaults to EMAIL_PROVIDER=smtp and the existing ignored gmail.ini. Render uses EMAIL_PROVIDER=brevo with BREVO_API_KEY (transactional email scope), BREVO_SENDER_EMAIL (verified address) and BREVO_SENDER_NAME. Enter them in the backend service environment. Production reads process variables only. No Gmail fallback or inbound SMTP port is needed. OTP_TTL_MINUTES defaults to 10 and accepts 1–15. The reset grant uses the same lifetime.

The bounded post-commit mail worker calls [Brevo's HTTPS endpoint](https://developers.brevo.com/reference/sendtransacemail) once with a stable submission ID per challenge. HTTP 202 from Django acknowledges a request. A 201 with a message ID from Brevo confirms acceptance only. Duplicate suppression and message IDs are cached in the worker for 30 minutes. The database enforces the cooldown and challenge lifecycle. A 429 temporarily pauses submissions in that worker. A timeout can leave delivery uncertain. Never blindly replay a POST. Check the transactional log or request a new code after cooldown. Interrupted workers can lose queued jobs.

After explicit approval, run `python manage.py test_brevo` from backend once to send only to the configured sender. Check the mailbox, spam folder, actual From address and footer. [Brevo can rewrite unauthenticated domains](https://help.brevo.com/hc/en-us/articles/16045394674066-Troubleshooting-Domain-authentication). Verify DKIM and DMARC and disable provider tracking for security emails in the account settings. The app adds no tracking pixel.

### Private profile images

Development defaults to MEDIA_STORAGE_PROVIDER=local. Render uses MEDIA_STORAGE_PROVIDER=neon. Supply AWS_ENDPOINT_URL_S3 (HTTPS Neon endpoint without a bucket path), AWS_REGION from Neon, AWS_STORAGE_BUCKET_NAME for the existing private algosys-media bucket and its scoped AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY. No AWS account, bucket creation or ACL changes are needed. Keep these values out of Vite and logs. The [Neon S3 interface](https://neon.com/docs/storage/s3-compatibility) uses SigV4 and path addressing.

PostgreSQL stores private object keys. Django authorizes each read and consumes a 60-second signed URL internally, signing again once on a 403. Public profile viewers can access only published cropped versions when the images section is enabled. Never cache these endpoints at the reverse proxy. WhiteNoise serves only static files. Changing providers does not copy existing images. Keep local and production databases paired with their own media stores.

New images use profile-images or cover-images followed by the owning user ID and a random WebP filename. Replacement deletes the prior object after commit only if neither image field references it. A rollback attempts to remove the new object. After an outage, compare both fields against owned keys and recheck unreferenced objects after pending uploads finish before manual cleanup. Never remove shared or default assets.

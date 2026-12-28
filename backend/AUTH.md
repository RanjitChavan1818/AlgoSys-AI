# Algosys AI account verification and recovery

## Running locally

Apply migrations through `api.0004_normalized_email_unique` with the backend virtual environment. Migration 0003 adds the challenge and rate-window tables and a token version. Migration 0004 adds a unique index on lowercased, trimmed email. Review any conflicting legacy addresses before applying it. The existing pending and active flags govern login.

The backend reads the ignored `backend/gmail.ini`. Environment variables `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD` override local credentials. Gmail uses STARTTLS on port 587 by default. For implicit TLS set `EMAIL_USE_SSL=1`, `EMAIL_USE_TLS=0` and `EMAIL_PORT=465`. The sender display name is Algosys AI. Keep file access limited to the backend service account.

For deployment, supply a random independent `OTP_SECRET` of at least 32 characters from the server secret store, shared across workers. The local fallback is the ignored `backend/.otp-key`. Rotating this key invalidates outstanding codes and reset grants. Set `DJANGO_SECRET_KEY`, `WEB_URL` to the HTTPS frontend origin, `ALLOWED_HOSTS` and the production API URL. Terminate TLS securely and ensure Django recognizes HTTPS. Configure the trusted proxy to supply the actual client as REMOTE_ADDR. Never log request bodies, authorization headers or response payloads. Never publish the backend directory as static content.

## Testing in the application

1. Open /register with a mailbox you control. Enter your details. Check the masked address on /verify-email and paste all six digits, including an initial zero if present. After activation use Continue to Login. To resume an incomplete registration, enter the pending credentials on /login.
2. Request a replacement after 60 seconds. Only the latest challenge can activate the account. After five wrong attempts a new code is needed. Codes expire after OTP_TTL_MINUTES (default 10). Legacy links open the verification page without changing account state.
3. Use Forgot password on /login. Enter the email, then the code on /verify-reset-otp. The public request response is the same for unregistered addresses. Only active verified accounts receive reset mail.
4. Enter the new password twice on /reset-password. Confirm that the old password and previous sessions fail and the new password works. Check for the password change notification. A page reload at the password stage intentionally discards the in-memory reset authorization.

## API

Use JSON POST under /api/auth/. Account endpoints are public, carry no ambient login cookies for authorization and return no-store responses.

| Path | Input and behavior |
| --- | --- |
| register/ | name, email and password. Verified duplicates return HTTP 409. Pending accounts require the original password, reuse an active challenge during cooldown and retain their original credentials and profile. |
| token/ | email and password. Pending credentials return a receipt with HTTP 202. Active credentials return JWTs. |
| token/refresh/ | refresh. Requires the current account token version. |
| forgot-password/ | email. Returns a generic HTTP 202 receipt. |
| resend-verification-otp/ and resend-reset-otp/ | email and challenge. Replace the current challenge after cooldown. |
| verify-email-otp/ and verify-reset-otp/ | email, challenge and six-character code. Recovery returns a short-lived authorization. |
| reset-password/ | email, challenge, authorization, password and confirm. Consumes the authorization and revokes JWTs. |
| otp-status/ | email and challenge. Reports a registration delivery failure for the supplied challenge. Recovery failures are reported across the service to protect recipient status. |

Receipts contain a UUID, expiry seconds and resend seconds. Session storage holds only the receipt, address and countdown metadata. The reset authorization stays in memory for up to ten minutes. Django locks the account and challenge rows for consumption. A password change also invalidates Django sessions through the framework password-derived session check.

The shared hourly send budgets are five requests per normalized address and 30 per IP. Verification budgets are 15 per address and 90 per IP. Requests during cooldown count toward those budgets. Recovery requests for ineligible addresses use non-authorizing challenge rows to keep responses and counters consistent. Registration explicitly discloses an existing address and never issues a placeholder challenge.

## Delivery and operations

Production uses EMAIL_PROVIDER=brevo over HTTPS. See DEPLOYMENT.md. Email runs in a bounded background thread pool after transaction commit. A 202 acknowledges a request, not inbox delivery. A worker shutdown can interrupt queued delivery. In that case request a new code after the cooldown. The application records failures without printing recipient details, codes or SMTP credentials. Notification delivery cannot reverse a completed password change.

Plan periodic cleanup of expired challenge records and obsolete rate windows according to your data retention policy. Keep active windows, unexpired grants and any pending registration still needed for resumption. The application uses Django's in-memory outbox only in automated tests. Run concurrency tests on PostgreSQL.

## Implementation files

- Django changes live in api/account_views.py, api/auth.py, api/otp.py, api/otp_mail.py, api/jwt.py, api/models.py, api/migrations/0003_otp_challenges.py, api/templates/api/security.html, config/settings.py and config/urls.py.
- Frontend changes live in src/services/api.ts, src/lib/auth-flow.ts, src/components/auth/Recovery.tsx, src/components/layout/AuthLayout.tsx, the eight authentication routes and the TanStack-generated route tree.
- Tests live in api/test_otp.py, api/tests.py, src/test/auth-otp.test.tsx and src/test/api-integrity.test.ts. Vite access restrictions are in vite.config.ts. Backend exclusions are in backend/.gitignore.

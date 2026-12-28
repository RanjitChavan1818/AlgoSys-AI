# Developer profiles

Install backend/requirements.txt in the project virtual environment and apply Django migrations through api.0010_developer_profile. Existing accounts stay private. The first authenticated profile read assigns a stable public handle if missing. Safe existing usernames are retained. Internal identifiers and long email hashes use a separate generated handle. Sign-in continues to use email. New accounts use a random internal username so changing an email releases the old address for registration.

## Deployment

For local storage set PROFILE_MEDIA_ROOT to a persistent private writable volume shared by Django workers. The default is backend/private-media. Back up this volume with PostgreSQL. Do not mount this directory under static files or expose it at a public media URL. For production use MEDIA_STORAGE_PROVIDER=neon as described in DEPLOYMENT.md. The app reads files through Django storage. Allow multipart requests slightly larger than 8 MiB at the reverse proxy. Ensure the Pillow build supports WebP. Do not cache the profile or media endpoints at the proxy. Serve /u/<handle> through the frontend router and use HTTPS for clipboard access. Keep the email provider and the existing OTP secret configured.

The original is orientation-corrected, resized to at most 2400 pixels per side locally or 512 × 512 for avatars and 1600 × 600 for covers on Neon and re-encoded without metadata. Only authenticated owners can request that version for reframing. Public requests get a cropped derivative after publication and section checks. Removal and replacement clean up unreferenced files after commit. A failed storage operation or transaction may require an administrator to reconcile orphaned files with the two user image fields.

## Metrics

Activity uses the Django local date. Each completed lesson, graded course quiz, graded assessment, graded AI quiz and judged course problem counts once per item and kind each day. Correct and incorrect judged code both count as activity. Final and regular submissions share the lesson and problem key. Simulations, archived course items, page views, chats, login and unsuccessful requests are excluded. A streak can end today or yesterday. Totals and badges reflect current eligible records. Activity year selection changes only the calendar. The displayed average weights every graded quiz and assessment attempt equally.

Solved counts use distinct active lesson and task pairs from verified progress or accepted results. Topics correspond to chapters. A module or chapter requires every current lesson to be complete. Badges are derived on read and issue no rewards. Dates are shown only for reconstructible milestones. After the Practice judge update, verified standalone acceptances also count once per problem per day. First-acceptance XP comes from private Practice receipts. There are still no configured level thresholds.

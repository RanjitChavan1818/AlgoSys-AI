<!-- LOVABLE:BEGIN -->
> [!IMPORTANT]
> This project is connected to [Lovable](https://lovable.dev). Avoid rewriting
> published git history — force pushing, or rebasing/amending/squashing commits
> that are already pushed — as it rewrites history on Lovable's side and the
> user will likely lose their project history.
>
> Commits you push to the connected branch sync back to Lovable and show up in
> the editor, so keep the branch in a working state.

## What Lovable manages

Rules outside this block are the project's own. Change the pieces below in
Lovable, not by hand. With the [Lovable MCP](https://mcp.lovable.dev)
connected, `send_message` asks Lovable to do it; otherwise ask the user to
use the editor.

- **Database.** Do not add or edit `supabase/migrations/` or `drizzle/`.
  Ask Lovable to change the schema.
- **Generated files.** Do not edit a file whose header says it is automatically
  generated.
- **AI gateway.** Keep model calls on Lovable's gateway, and keep
  `LOVABLE_API_KEY` out of browser code.
- **Connectors.** Lovable provides native connectors. `list_connectors` shows
  which are enabled; `add_connector` only returns the dashboard link. When a
  connector is enabled, calls go through the connector gateway and need
  `LOVABLE_API_KEY`. When Lovable does not provide one, users can bring their
  own key and store it in Secrets.
- **Secrets.** Lovable manages them. Do not put secret values in the repo.
<!-- LOVABLE:END -->

- All screens fetch through `src/services/api.ts` (mock data today, `USE_MOCK` flag) so the separate Django REST backend can be swapped in without touching pages.
- App pages live under the `_shell` pathless layout (sidebar + top bar); auth pages (`/login`, `/register`) sit outside it.
- Algorithm step generators and quiz grading are pure TypeScript modules so execution can be tested independently of drawing and controls.
- Coding execution is explicitly simulated through the central service and a demo outcome selector; never evaluate untrusted code in the browser.
- Phase 2 reward receipts, submissions and quiz results are session-only mocks behind the API service; they must be replaced by Django responses, not treated as authoritative awards.
- Browser-only Monaco is lazy-loaded behind ClientOnly, with an editable fallback for unavailable editor assets.

- Phase 3 AI interfaces use `aiApi` from the central service with typed mock contracts; Django endpoints replace mocks via configuration without adding browser API keys.
- Tutor threads use route-derived IDs and an in-memory UIMessage store; this deliberately clears on reload and never persists chat data.
- AI quiz completion records session-only scores once and awards zero XP; backend validation alone can confirm rewards or mastery milestones.
- AI tutor messages and composer use AI Elements; no gateway calls or inference are made in the frontend-only phase.

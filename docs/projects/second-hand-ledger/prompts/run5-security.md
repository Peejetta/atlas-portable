You are finishing local launch-readiness security work for Second Hand Ledger.

WORKING DIRECTORY: /workspace/second-hand-ledger/site
You are on the local Git branch `cloudflare` (no remotes). Follow docs/CONSTRAINTS.md. Do not run `wrangler login`, do not create accounts, do not deploy, do not push, and do not add a git remote. Do not enable payments.

Read the current code first: `src/app/api/analytics/route.ts`, `src/lib/analytics-store.ts`, `src/lib/dashboard-auth.ts`, `src/app/dashboard/*`, `src/lib/validation.ts`, `src/lib/payments.ts`, `src/components/saved-ledger.tsx`.

## Purpose

Confirm D1 analytics + dashboard auth, then close these security gaps (not new product features):

1. **Logout** — there is none. Add a "Sign out" control on the authenticated dashboard that clears the session cookie (same path/flags) and returns the user to the sign-in form. Add a server action next to `login.ts`.

2. **Brute-force / rate limiting** — none exists. Add a minimal Cloudflare-compatible per-IP limiter that:
   - Limits `POST /api/analytics` (e.g. 60 requests / 60 seconds / IP).
   - Limits dashboard login attempts (e.g. 5 failed or 10 total attempts / 15 minutes / IP). After the login cap, do not verify the password further; show a generic "try again later" message (do not reveal whether the password was correct).
   - Identify the client by `CF-Connecting-IP` when present, otherwise `X-Forwarded-For` (first hop) or a safe local fallback such as `127.0.0.1`.
   - Persistence: use the D1 `DB` binding when the Worker context is available (a small `rate_limits` table, new migration `0002_rate_limits.sql`). When D1 is not available (`npm start` / `next dev` file-store mode), fall back to an in-memory map in the process. Do not use a Workers Rate Limiting binding that needs a paid/remote account.
   - Return HTTP 429 with a plain-text or JSON body for the analytics route. Do not leak other users' data.
   - Keep the limiter logic in a testable module (e.g. `src/lib/rate-limit.ts`) with unit tests (windowing, block after N, independent keys).

3. **Data isolation for analytics** — today `/api/analytics` trusts `anonId` in the JSON body, so anyone who knows another UUID could append or delete that person's events (same-origin POST). Fix this:
   - On a first successful request with no identity cookie, bind this browser to that `anonId` with an httpOnly, SameSite=Lax cookie (Secure in production). Path can be `/` or `/api`. Sign the value (HMAC with `DASHBOARD_PASSWORD` if set, otherwise a stable server-only `ANALYTICS_COOKIE_SECRET` env, falling back to a documented dev-only constant only when both are unset in development).
   - Later requests must use the bound `anonId`. If the body `anonId` does not match the cookie, return 403 and make no changes.
   - `remove: true` may only delete events/saved/payments for the bound `anonId`.
   - The endpoint must still return 204 with an empty body (no list of other users, no store dump). There is still no GET that returns analytics. The dashboard remains the only reader, and only after auth (or open in development when no password is set).
   - Update the client (`src/lib/browser-ledger.ts`) only if needed so `fetch` sends `credentials: "same-origin"` (cookies). Do not put the raw password in a client bundle.

4. **Input validation**
   - Keep and, if needed, tighten `/api/analytics`: reject non-JSON, payloads over 1024 bytes, missing/invalid UUID, invalid variant, unknown or non-browser event names (especially `payment_completed`), negative or huge `count`, wrong types. Add automated tests by exporting a handler or `handleAnalyticsRequest(request, deps)` so tests do not need to boot Next.
   - Calculator validation (`src/lib/validation.ts` / `validatedFields`): already rejects negatives, NaN, blank required fields, future purchase dates, and fee percentages >= 100. Also reject unreasonably huge amounts (e.g. values above 99,999,999) and document the cap. Add/extend unit tests. This is client/shared validation; there is no calculator HTTP API — do not invent one.

5. **Deletion** — "Delete all my data" must already clear local items, email, interest, referral codes, the browser ID, and POST `remove: true` for that anon ID. Confirm this still works with the identity cookie (the cookie must be sent, and after a successful delete the identity cookie should be cleared). The store update must work for both the file store and the D1 adapter (same `analyticsStore.update` filter already in the route — keep it). Add a unit/integration test that a file-store (or in-memory fake store) delete only removes that anonId's rows.

6. **Dashboard auth polish**
   - Keep: 404 when password unset in production; login form when password set and no/invalid cookie; timing-safe password compare; HMAC session with expiry; httpOnly, SameSite=Lax, Secure in production, path `/dashboard`, maxAge aligned with expiry.
   - Wrong password: stay on the login form with the existing error, and count toward the rate limit.
   - No password / bad cookie: never render metrics.
   - Add tests for expiry and logout cookie clearing if the helpers are pure.

7. **Payments** — do not change defaults. `NEXT_PUBLIC_PAYMENTS_ENABLED` stays false. Do not add Stripe keys or Payment Links.

8. **Docs the code needs**
   - Update `.env.example` if you add `ANALYTICS_COOKIE_SECRET`.
   - Update the privacy page only as needed to mention the strictly necessary dashboard-session and analytics-binding cookies (plain English, no legal overclaim).
   - You do NOT need to write `docs/deploy-guide.md`, `docs/launch-readiness-qa.md`, offer terms, or take screenshots — the orchestrator will do those after your tests pass.
   - You MAY add a short `docs/run5-notes.md` listing what changed.

9. **Quality bar**
   - `npm test` and `npm run build` must pass.
   - Do not run `opennextjs-cloudflare deploy` or `--remote` wrangler commands. You may run `npm run cf:build` if useful, but it is optional here.
   - Commit locally on `cloudflare` only. Do not add a remote. Do not commit `.dev.vars`, `.wrangler/`, `.open-next/`, or secrets.

If a step fails twice, stop and report. Do not overengineer.

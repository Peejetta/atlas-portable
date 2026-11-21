You are preparing Second Hand Ledger for a future Cloudflare Workers deploy. Work only in /workspace/second-hand-ledger/site, already on the local Git branch `cloudflare` (no remotes).

@opennextjs/cloudflare@1.20.18 and wrangler@4.166.0 are already installed as devDependencies. Do not change those versions unless a build is broken. Do not run `opennextjs-cloudflare migrate` (it may try to create R2 / talk to an account). Do not run `wrangler login`, do not create a Cloudflare account, do not deploy, do not push, and do not add a git remote.

Read docs/CONSTRAINTS.md, the current analytics store (`src/lib/analytics-store.ts`), `/api/analytics`, and `src/app/dashboard/page.tsx` before editing.

## 1. OpenNext + Wrangler config (manual, local-only)

Add, following official OpenNext docs, but WITHOUT R2 or Images bindings (those need an account):

- `wrangler.jsonc` with:
  - name: `second-hand-ledger`
  - main: `.open-next/worker.js`
  - assets.directory: `.open-next/assets`, binding `ASSETS`
  - compatibility_date: `2026-11-21` (or today)
  - compatibility_flags: `nodejs_compat` and `global_fetch_strictly_public` if still recommended
  - optional `WORKER_SELF_REFERENCE` service binding pointing at `second-hand-ledger` if required for preview
  - a D1 binding:
    - binding name: `DB` (not NEXT_TAG_CACHE_D1)
    - database_name: `second-hand-ledger`
    - database_id: a clearly fake local placeholder (e.g. `00000000-0000-0000-0000-000000000001`)
    - migrations_dir: `migrations`
  - Do not add routes, workers.dev custom domains, account_id, or real resource IDs

- `open-next.config.ts` using `defineCloudflareConfig()` with no R2 incremental cache.

- `next.config.ts` (there is currently no Next config file). Keep it minimal. You MAY call `initOpenNextCloudflareForDev()` so `next dev` can see local bindings. Do not break `npm run build` or `npm start`.

- `.gitignore`: add `.open-next/`, `.wrangler/`, `.dev.vars`, `cloudflare-env.d.ts` only if generated and noisy — prefer committing a small `cloudflare-env.d.ts` if you generate typings locally without login. Never commit `.dev.vars` or `.wrangler` state.

- Create `.dev.vars` for local wrangler only (gitignored) with:
  - `NEXTJS_ENV=production` (preview should behave like production)
  - `DASHBOARD_PASSWORD=local-preview-only`
  - comment that this file is local-only and not for production

- package.json scripts:
  - keep `dev`, `build`, `start`, `test`
  - add `preview`: build with OpenNext, apply local D1 migrations, then `opennextjs-cloudflare preview` (or wrangler dev on the built worker). The preview must be local (default wrangler dev is local; do not pass `--remote`).
  - add `cf:build`: `opennextjs-cloudflare build`
  - add `cf-typegen` if it works offline
  - do NOT add a convenient `deploy` npm script. Document the exact future deploy command in docs instead, with a hard “requires PJ’s approval” warning.

- Add `docs/cloudflare.md` with local preview steps and the exact post-approval deploy steps (account, create D1, set database_id, apply migrations remotely, set DASHBOARD_PASSWORD as a secret, deploy). State clearly that none of those remote steps have been run.

- Update README and `.env.example` for the new env vars and preview flow.

- `public/_headers` for `/_next/static/*` long cache if that is still recommended and does not require an account.

## 2. Analytics store adapter

Keep the existing file store (`.ledger-data/analytics.json`) as the default for `npm start` and a VPS.

Add a D1 adapter used only when a `DB` D1 binding is actually available (via `getCloudflareContext({ async: true })` from `@opennextjs/cloudflare`). If the context throws or `env.DB` is missing, use the file store. Do not import or call Cloudflare APIs in a way that breaks `npm start`.

Preserve the exact AnalyticsData semantics, including dedupe in `addEvent` / `updateSavedCount` / `addPayment`. The smallest correct design is a single-row JSON document in D1, updated in a transaction:

```sql
-- migrations/0001_analytics.sql
CREATE TABLE IF NOT EXISTS analytics_store (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  data TEXT NOT NULL
);
INSERT OR IGNORE INTO analytics_store (id, data) VALUES (1, '{"events":[],"saved":[],"payments":[]}');
```

Export the same `analyticsStore` object the rest of the app already uses. Add focused tests for any pure helpers (serialize/parse, fallback selection if testable). Existing unit tests must still pass.

Document how to apply migrations locally, without an account:

```
npx wrangler d1 migrations apply second-hand-ledger --local
```

Do not run any D1 command that creates a remote database.

## 3. Password-gated production dashboard (gap fix, not a new feature)

The original brief allowed an env password or dev-only gate. Today `/dashboard` is dev-only and 404s in production, so a launched experiment cannot be read.

Implement:

- If `NODE_ENV === "development"` and `DASHBOARD_PASSWORD` is unset: keep the current open dashboard (local `npm run dev`).
- If `DASHBOARD_PASSWORD` is unset and not development: keep 404.
- If `DASHBOARD_PASSWORD` is set (including wrangler preview / future production): require a successful login before showing metrics. Use a simple same-origin login form (not HTTP Basic only, so it works on mobile). On success, set an httpOnly, SameSite=Lax cookie (Secure in production) holding a timed or at least unguessable authenticator derived from the password (e.g. HMAC/SHA-256). Use a timing-safe compare. Never log the password. Do not put the password in `NEXT_PUBLIC_*`.
- Wrong password: show an error, do not reveal whether the dashboard exists beyond the login form.
- `robots: { index: false }` stays.
- Unlinked from the public homepage (already the case).
- Add unit tests for the cookie/auth helper.

`DASHBOARD_PASSWORD` is server-only. Add it to `.env.example` as empty with comments.

## 4. Verify locally (required)

1. `npm test` and `npm run build` must pass.
2. `npx wrangler d1 migrations apply second-hand-ledger --local` (or your script) must work WITHOUT login. If wrangler asks to log in, STOP and report; do not log in.
3. `npx opennextjs-cloudflare build` (or `npm run cf:build`) must succeed. If it fails, fix once and retry. If it fails twice, stop and report.
4. Start a LOCAL preview (`npm run preview` or `opennextjs-cloudflare preview` / `wrangler dev` with no `--remote`). Do not leave it running when you finish. If the command tries to log in or deploy, stop.
5. Against that preview, verify:
   - POST /api/analytics (same-origin, from a real page or Playwright) records events in local D1
   - repeating the same event does not inflate conversion counts
   - /dashboard in this production-like preview is not openly visible; after logging in with `DASHBOARD_PASSWORD` from `.dev.vars`, the dashboard shows the recorded (non-DEMO) counts
6. Leave `docs/cloudflare.md` with the commands you actually used and the preview port if you noted one.

Commit locally on `cloudflare` only. Do not add a remote. Do not include `.dev.vars`, `.wrangler/`, `.open-next/`, or secrets in the commit.

If a step fails twice, stop and report. Do not invent a Cloudflare account or use `wrangler login`.

You are continuing the Second Hand Ledger Mission 002 validation website.

WORKING DIRECTORY: /workspace/second-hand-ledger/site
This is a local Git repo only (no remotes). Read docs/CONSTRAINTS.md and follow it strictly. Also read docs/run1-notes.md and the existing source so you extend it rather than rewrite it.

## Your job for this run (run 2 of 3)

Add persistence, analytics (spec first), and the internal dashboard. Do not enable payments or deploy. Pricing CTAs can wait for run 3, but analytics must already define and be able to record the payment-related events.

## 1. Analytics spec FIRST

Before writing tracker code, write `docs/analytics-spec.md` with:
- Event names and exact meanings
- Formulas for dashboard metrics
- Variant tagging (A = ownership, B = resellers)
- Deduping rules
- What is and is not PII

Required events, each tagged with variant A or B:
- landing_viewed
- calculator_started
- calculator_completed
- email_registered
- item_saved_1
- item_saved_3
- returned_7d
- recommendation_action
- pricing_viewed
- paid_offer_accepted
- payment_completed
- referral_shared

Rules:
- Identify users with an anonymous ID (generate and persist one; no fingerprinting).
- Do not collect unnecessary PII. Email is optional and only stored if the user registers. Analytics events should use the anon ID, not the email, as the primary key.
- Dedupe to **one event per anonymous ID per event name per variant** for conversion metrics (so repeat visits do not inflate conversions). Implementation: the tracker may record a timestamped log for debugging, but conversion counts used by the dashboard must be unique-by (anonId, event, variant).
- Make the tracker pluggable: a local/dev store by default (in-memory + localStorage and/or a local JSON/file store on the server for the dashboard). An optional privacy-friendly provider may be wired via env vars only (e.g. NEXT_PUBLIC_ANALYTICS_PROVIDER, a plausible host like Plausible or a custom endpoint). Default = local. Do not sign up for any analytics service.
- Track `recommendation_action` when the user acts on a keep/repair/sell suggestion (e.g. confirms "I'll sell" / "I'll keep" / "I'll repair") on Concept A, and a comparable explicit action on Concept B if applicable (e.g. "I'll list this" / "I'll hold").

Dashboard metric formulas (document them, then implement):
- Unique visitors: distinct anon IDs with landing_viewed (per variant and overall)
- Calculator completion rate: unique calculator_completed / unique landing_viewed (per variant)
- Registration conversion: unique email_registered / unique landing_viewed
- Median items per user: median saved-item count among users who saved >= 1 item
- 7-day retention: unique returned_7d / unique users who first visited at least 7 days ago (if the sample of "eligible" users is empty, show n/a, not 0%)
- Action rate: unique recommendation_action / unique calculator_completed
- Paid conversion: unique payment_completed / unique landing_viewed (NOT paid_offer_accepted)
- Revenue: sum of completed payments only. Record clicks and interest separately. Never treat interest or "join the list" as revenue.
- CAC: total manually entered ad spend / unique payment_completed (or / unique email_registered if you also show a lead CAC). Ad spend is entered manually on the dashboard (a simple local form / env / localStorage field). If no payments and you show payer CAC, display n/a.

Statistics:
- Show sample sizes (n) for every rate.
- Show Wilson 95% confidence intervals for rates (implement in a pure TS module and unit-test the Wilson helper, including n=0).
- Guard: if the A vs B difference is not statistically meaningful (e.g. CIs overlap, or n below a documented minimum such as 30 completions per variant), display a clear **"not significant, don't call a winner"** message. Never declare a winner from demo or tiny samples.

## 2. Persistence

Users must be able to save calculator entries and return to them later, with a clear **"Delete all my data"** option.

Implementation constraints:
- Use an anonymous ID plus **localStorage** as the default (zero paid services).
- Optional email registration (store email locally associated with the anon ID; do not send email).
- Saved items are per concept / variant; users can list, reopen, and delete one or all.
- Add an **optional Supabase adapter** that only switches on when the relevant env vars are present (e.g. NEXT_PUBLIC_SUPABASE_URL, NEXT_PUBLIC_SUPABASE_ANON_KEY, and maybe a flag). If unset, the app uses localStorage only.
- Do **not** create a Supabase project.
- Document the SQL schema and RLS policies in `docs/supabase-schema.sql` (and a short `docs/supabase.md` explaining how to enable later). RLS must restrict rows to the owning user/anon id.

Validate all form input (already started in run 1; extend to save/register/delete flows).

## 3. Dashboard — /dashboard

Gate it with an environment password **or** make it dev-only (e.g. only when DASHBOARD_PASSWORD is set, or NODE_ENV=development with a documented default). Do not leave it publicly open in a production build without a password.

Show the metrics listed above, broken down by variant A/B, with sample sizes, Wilson CIs, and the significance guard.

Seeded demo data must be **clearly labelled DEMO**. Provide a way to load/unload demo data so empty-state and demo-state are distinguishable. Demo revenue must never be mistaken for real revenue.

Allow manual entry of ad spend for CAC.

## 4. Tests and quality

- Keep existing calculator tests passing.
- Add tests for Wilson intervals, metric formulas / deduping helpers, and persistence helpers where they are pure functions.
- `npm test` and `npm run build` must succeed.

## When you are done

1. Tests and build pass.
2. Update or add `docs/run2-notes.md` listing what was implemented and any env vars introduced (but do not write real secrets).
3. Commit locally. Do not add a remote. Do not deploy. Do not start a long-running dev server.

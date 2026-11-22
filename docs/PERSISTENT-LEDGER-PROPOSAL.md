# Persistent ledger proposal

ATLAS’s daily (US$1) and monthly (US$20) caps are enforced from a SQLite
ledger on the machine that runs the job. On GitHub-hosted runners that
ledger is a **new empty file every run**, so those caps currently reset
between Actions jobs. The US$0.30 per-run cap still holds for a single
run. The US$2 **lifetime** credit limit on the dedicated OpenRouter
`atlas-dev` key is the independent provider-side hard stop across runs.

This is acceptable for a single approved live test. It is **not**
acceptable for any recurring or scheduled operation. A persistent
spend record must exist first.

Options below are scored for security, cost (prefer US$0 extra),
integrity and iPhone operability. No option is implemented here, and
none requires a purchase in this mission.

## (a) Reconcile from OpenRouter’s key-usage API — recommended now

Official endpoint: `GET https://openrouter.ai/api/v1/key`, documented in
[API credit and rate limits](https://openrouter.ai/docs/api_reference/limits)
and [Authentication](https://openrouter.ai/docs/api/reference/authentication).
A valid key returns (among other fields) `limit`, `limit_remaining`,
`limit_reset`, `usage`, `usage_daily`, `usage_weekly`, `usage_monthly`
and `effective_budget`. Once a key has used its credit limit, further
requests are rejected until the limit is raised or, for a daily/weekly/
monthly reset, until it resets at midnight UTC.

At the start of each run (and after a timeout/uncertain call), ATLAS
would read that payload with the same dedicated `atlas-dev` key and
treat provider usage as the source of truth for cross-run spend. The
local SQLite file would still track per-run reservations during the
job.

- Security: no new credential and no write permission. Uses the key
  already intended for the live step. A dedicated key is required, so
  other work cannot hide inside these totals.
- Cost: US$0 extra.
- Integrity: OpenRouter is authoritative for what was actually billed.
  Caveats: daily/monthly windows are midnight UTC, not
  Australia/Brisbane; figures are for the whole key, not per ATLAS job;
  start-of-run check cannot see an in-flight charge from a crashed
  previous job until OpenRouter has recorded it (the lifetime key limit
  still stops further spend).
- iPhone: key limits and remaining credit are visible in the OpenRouter
  Keys dashboard; no extra app.

**Recommendation for the first live test and any later Actions-based
work before a VPS exists:** keep the US$2 lifetime `atlas-dev` limit,
and add a start-of-run reconcile against `GET /api/v1/key` before
enabling any recurring job. That work needs a separate implementation
approval; it is not in this change.

## (b) Commit the ledger to a separate git branch

Append-only (or replace-in-place) `atlas.sqlite` or a JSON ledger on a
dedicated branch, written at the end of each run.

- Security: the workflow would need `contents: write`, which we have
  deliberately not granted. A stolen `GITHUB_TOKEN` with write could
  change the ledger or other branches if permissions are too broad.
- Cost: US$0 extra.
- Integrity: depends on branch protection and no force-push. Git
  history is auditable, but a mid-run crash can lose the latest row.
- iPhone: the branch can be browsed in GitHub, but a SQLite file is
  awkward to inspect on a phone.

Not recommended while the live-test workflow is read-only.

## (c) Carry the ledger in an Actions artifact or cache

Upload the SQLite file at the end of the run and download it at the
start of the next.

- Security: uploading artifacts typically needs `actions: write` once a
  permissions block is set. Caches and artifacts are not a signed
  ledger.
- Cost: US$0 within the plan’s included storage; artifacts accrue
  storage if retained.
- Integrity: caches can be evicted; artifacts expire (this workflow
  retains 7 days). A failed upload leaves the next run with a blank
  ledger again.
- iPhone: artifacts can be downloaded from the Actions UI, poorly
  suited as a system of record.

Not recommended as the spend system of record.

## (d) A small hosted database (Cloudflare D1, Turso, or similar)

A free-tier SQLite-compatible database written by the job over HTTPS.

- Security: a new database credential would have to be stored as
  another GitHub secret. That is a new secret surface.
- Cost: free tiers exist, but they are still extra vendor accounts and
  can later bill for overage.
- Integrity: good if only ATLAS has the write key, and Brisbane
  calendar rules can be applied in our own schema (reservations,
  uncertain charges).
- iPhone: vendor dashboards vary; not as direct as GitHub or a VPS
  you already use.

Possible later if PJ wants to stay on Actions without a VPS, but it
needs an explicit approval for the new account and secret.

## (e) The eventual VPS SQLite database

The long-term ATLAS design from Mission 002: one persistent file on a
small Sydney VPS, with the existing reservation and uncertain-charge
logic.

- Security: no GitHub write permission required; access is whatever is
  configured on the server. Still needs a host secret store for the
  OpenRouter key.
- Cost: about US$5–6 per month, already estimated, **not approved** and
  not purchased.
- Integrity: best match for the spec (Australia/Brisbane day/month,
  atomic reservations, timeout-as-maximum until reconcile).
- iPhone: operations would go through the planned Telegram or other
  mobile-friendly approval path, not the VPS shell.

This remains the right home for the ledger once a VPS is approved.

## Recommendation

1. **Now (single approved live test):** do not schedule anything. Rely
   on the US$0.30 per-run cap, the 24-hour one-run guard, and the US$2
   lifetime OpenRouter `atlas-dev` key limit.
2. **Before any recurring or scheduled operation on GitHub Actions:**
   implement option (a) — start-of-run (and post-timeout) reconcile
   against `GET /api/v1/key` on the dedicated key — so daily and
   monthly spend cannot silently reset. Needs a separate code approval.
3. **When a VPS is approved:** move the authoritative ATLAS ledger to
   option (e). Option (a) can remain as a provider-side cross-check.

Approvals still required before those later steps: implementing (a);
creating any new secret or vendor account for (d); granting
`contents: write` for (b); purchasing or deploying a VPS for (e);
and any scheduled or recurring job.

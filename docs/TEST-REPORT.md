# ATLAS MVP test report

Date: 21 November 2026 (Australia/Brisbane). Branch: `atlas-mvp`. Scope: milestones M1–M4, mocked M5 prep, Mission 004 feed preparation, and the review-feedback follow-up (crawl-delay, bounded DNS/HTTPS timeouts, SSRF/TLS tests, live-test environment research). No live model calls, no merge to `main`, no deploy, and no scheduling were performed.

## Offline test summary

| Run | Result |
|---|---|
| `python -m pytest -q --disable-socket -p no:cacheprovider --cov=atlas --cov-fail-under=85` | **228 passed**, 0 failed, 0 skipped |
| Same suite inside a network-less namespace (`unshare -rn`) | **228 passed**, 0 failed, 0 skipped |
| Coverage | **92.47%** of `atlas` (goal 85%) |

At backup commit `359ce6f`, `runner/` contained only a README, so there were no tests to run then.

### Per-module coverage

| Module | Stmts | Miss | Cover |
|---|---:|---:|---:|
| `atlas/__init__.py` | 0 | 0 | 100% |
| `atlas/__main__.py` | 3 | 3 | 0% |
| `atlas/_fixtures.py` | 35 | 4 | 89% |
| `atlas/approvals.py` | 71 | 1 | 99% |
| `atlas/cli.py` | 138 | 6 | 96% |
| `atlas/clock.py` | 16 | 2 | 88% |
| `atlas/config.py` | 188 | 14 | 93% |
| `atlas/fetch.py` | 288 | 32 | 89% |
| `atlas/jobs.py` | 163 | 15 | 91% |
| `atlas/ledger.py` | 57 | 7 | 88% |
| `atlas/limits.py` | 191 | 11 | 94% |
| `atlas/money.py` | 12 | 0 | 100% |
| `atlas/netsafe.py` | 80 | 9 | 89% |
| `atlas/priority.py` | 33 | 0 | 100% |
| `atlas/reconcile.py` | 18 | 0 | 100% |
| `atlas/router.py` | 72 | 1 | 99% |
| `atlas/throttle.py` | 36 | 2 | 94% |
| `atlas/tools.py` | 160 | 13 | 92% |
| `atlas/transport.py` | 125 | 7 | 94% |
| **TOTAL** | **1686** | **127** | **92%** |

`__main__.py` is uncovered in-process (the CLI is exercised via `atlas.cli.main`; `python -m atlas --help` is tested as a subprocess). Lowest coverage remains `fetch.py`, `netsafe.py` and `ledger.py` at 88%.

### Concurrency

- `test_concurrent_last_reservation` (multiprocess and threaded variants): with US$0.25 remaining and a US$0.20 reservation, exactly one worker succeeds.
- `test_concurrent_routers_send_only_one_request`: still passes.

Both runs used a key-free environment (`env -i` with only `HOME`, `PATH`, `LANG` and `TERM`). `OPENROUTER_API_KEY`, `ATLAS_GITHUB_TOKEN` and other `*KEY*`/`*TOKEN*` variables were unset in the test process. Tests use `MockTransport` and recorded HTTP fixtures only.

## gitleaks

- `gitleaks git --log-opts='359ce6f..atlas-mvp'` on commit `edaabf3`: **no leaks found** (8 commits).
- `gitleaks dir runner docs`: **no leaks found**.
- Full-history scan of `main` still reports a known false positive in commit `827bb0a` on the phrase “credentials requested” in `docs/thataibloke/digital-employees/launch/api-setup-option-2026-11-08.md`. That wording was later changed in `1e86895`. No secret is involved.

## Feed tests (Mission 004)

Free HTTPS GETs only (curl/Python/`feedparser`). User-Agents: `AtlasBot/0.1` and a generic research UA. Public IPs were checked with DNS-over-HTTPS (Cloudflare) and ATLAS `validate_ip` / `validate_url`. This box’s system resolver returns `198.18.0.1` (RFC 2544 / proxy fake-IP) for every host, which ATLAS would reject, so the safety check used public A/AAAA records rather than `socket.getaddrinfo` on the box.

### Candidate sources

| Feed | Result | HTTPS / TLS | Status / redirects | Type | Items | Newest (UTC) | Recent (≤14d) | Robots `*` and AtlasBot | Reliability (3 fetches) | ATLAS URL + public IP | Notes |
|---|---|---|---|---|---:|---|---|---|---|---|---|
| `https://masterbuilders.com.au/feed` | **Kept** as `…/feed/` | OK | 301 → `/feed/`, 200 | RSS 2.0, ~50 KB | 10 | 2026-11-20 | Yes | Allowed | 200/200/200; ~1.5–3.5 s; titles stable, body hash varies | Public `54.66.230.228`, valid | Leading newlines before `<?xml` make feedparser set `bozo`; items still parse. Use the trailing-slash URL. |
| `https://architectureau.com/news/rss.xml` | **Kept** | OK | 200, no redirect | RSS 2.0, ~9 KB | 15 | 2026-11-18 | Yes | Allowed; `Crawl-delay: 5`; GPTBot/ClaudeBot/CCBot disallowed | 200/200/200; ~45–90 ms; identical hashes | Cloudflare IPs, valid | Behind Cloudflare, no challenge. ATLAS now honours the 5s crawl-delay and allowlist `min_interval_s`. |
| `https://eliteagent.com/feed` | **Kept** as `…/feed/` | OK | 301 → `/feed/`, 200 | RSS 2.0, ~990 KB | 100 | 2026-11-20 | Yes | Allowed | 200/200/200; ~1.4–1.9 s; identical hashes | Cloudflare IPs, valid | Category subfeeds 404. Just under the 1 MB default fetch cap; job `max_fetch_bytes` raised to 2 MB. |
| `https://www.realestate.com.au/news/feed/` | **Dropped** | OK | 200 | RSS 2.0, ~710 KB | 50 | 2026-11-21 | Yes | Formal `*` allows the path; preamble prohibits automated access except general search engines | 200/200/200; consistent | Akamai IPs, valid | Dropped for the robots/ToS preamble and size. GPTBot and other AI crawlers are disallowed. |
| `https://www.realestate.com.au/insights/feed/` | **Dropped** | OK | 200 | RSS 2.0, ~1.24 MB | 50 | 2026-11-17 | Yes | Same as above | 200/200/200; consistent | Akamai IPs, valid | Also exceeds the 1 MB default fetch cap. |

### Replacements tested

| Feed | Result | Why |
|---|---|---|
| `https://sourceable.net/feed/` | **Added** (tradie/construction) | RSS 2.0, 10 items, ~15 KB, newest 2026-11-16, robots allow, reliable, Cloudflare IPs valid. |
| `https://www.api.org.au/feed/` | **Added** (real estate / property professionals) | RSS 2.0, 12 items, ~52 KB, newest 2026-11-18, robots allow, ~60 ms, Cloudflare IPs valid. |
| `https://thefifthestate.com.au/feed/` | **Added** (property / built environment) | RSS 2.0, 30 items, ~135 KB, newest 2026-11-19, robots allow, reliable, Automattic IPs `192.0.78.180/200` valid. |
| `https://hia.com.au/feed` and `/news/feed` | Dropped | HTTP 404. |
| `https://www.buildaustralia.com.au/feed/` | Dropped | Valid RSS shell with **0 items**. |
| `https://www.realestatebusiness.com.au/feed` and `/rss` | Dropped | HTTP 404. |
| `https://www.reiq.com/feed` | Dropped | Redirects to an HTML 404 page. |
| `https://www.propertymanagementinsider.com/feed` | Dropped | TLS unexpected-EOF; no public A/AAAA records. |
| `https://www.domain.com.au/news/feed` and related paths | Dropped | HTTP 403. |
| `https://www.theurbandeveloper.com/feed` | Dropped | HTTP 404. |
| `https://www.propertycouncil.com.au/feed` | **Tested, not added** | Valid RSS, 10 items, ~568 KB, newest 2026-11-17, robots `Allow: /`, but `Content-Signal: search=yes,ai-train=no,use=reference`. Held as a spare rather than auto-added. |
| `https://www.smartcompany.com.au/feed/` | **Tested, not added** | Valid RSS, 10 items, recent, robots allow. General small-business news; three on-topic tradie feeds already kept. |
| `https://www.itnews.com.au/RSS/rss.ashx` | **Tested, not added** | Valid RSS, 20 items, recent, robots allow `/RSS/rss.ashx`. `/rss` returns HTML. General tech news; off-category once tradie sources were filled. Body hash varied, titles stable. |

No untested feed was added. Placeholder TechCrunch and HousingWire entries were removed.

### Allowlist now on `atlas-mvp`

Tradie/construction: Master Builders Australia, ArchitectureAU, Sourceable.

Real estate / property: Elite Agent, Australian Property Institute, The Fifth Estate.

The job still needs PJ’s approval of these sources before any live run. ArchitectureAU’s 5-second crawl-delay is now enforced (`min_interval_s` plus robots `Crawl-delay`).

## Keyword pre-filter (before any model call)

`runner/atlas/priority.py` scores each gathered item’s title and summary against the job’s `priorities.terms` (AI adoption, admin bottlenecks, missed leads/calls, customer communication, quoting, scheduling, property-management workflows). Up to `per_feed` items are read per feed (40), then the top `max_items` (20) are passed to the model inside a single untrusted wrapper. Hyphens are treated as spaces (`property-management` matches `property management`). Offline tests cover word-boundary scoring, ranking, and that a tight cap drops off-topic awards and low-score items before the model sees them. A prompt-injection string in a high-scoring fixture item is still wrapped and must not be followed.

`max_fetch_bytes` for the weekly job is 2,000,000 so the ~990 KB Elite Agent feed plus the smaller Australian feeds can be downloaded. `run_job` raises the fetcher byte cap to at least the job cap.

## Known deviations from spec v0.2

1. Money is stored as integer micro-USD (`_micro` suffix). Spec §5 does not name this unit.
2. Extra ledger pieces: `flags` table; approval rows gained summary, expiry, `decided_by`, payload hash, `consumed` and reason; approval IDs are random tokens.
3. Job `external_actions` accepts `none` as well as `require`. The weekly brief uses `none`.
4. The router escalates only to the next configured tier, once. A t2→t1 fallback example in the spec is skipped.
5. Redirect hops resolve DNS again and re-validate; the first hop and its robots fetch share one lookup. Connections pin the first validated IP. Host/SNI preservation is tested through a fake connector, not a live TLS session.
6. A fetch deadline bounds the caller’s wait, but an in-flight blocking DNS or transport call may take longer to unwind.
7. Live OpenRouter, the system resolver and the HTTPS connector refuse to run unless `ATLAS_ALLOW_LIVE=1`. CLI `run` exits 3 without it. `--mock-fixtures DIR` is the offline dry-run mode.
8. ~~`Crawl-delay` in robots.txt is not honoured.~~ **Fixed:** robots `Crawl-delay` and allowlist `min_interval_s` (ArchitectureAU = 5s) are honoured per host, persisted in SQLite, and shared across concurrent jobs. If the required wait would exceed the remaining fetch deadline, the source is skipped with `crawl_delay` rather than hammered.
9. This development box’s system DNS is a fake-IP (`198.18.0.1`) and would fail ATLAS IP checks. The range is explicitly rejected (including IPv4-mapped form). TLS certificate verification is mandatory (`VERIFY_TLS = True`) and cannot be turned off in config. See the live-test environment section below.
10. Provider-side OpenRouter key limits, and the first live run, remain manual approvals for PJ.


## Review follow-up: crawl-delay and bounded timeouts

- ArchitectureAU is configured with `min_interval_s: 5` in `config/allowlist.yaml`. The fetcher also honours `Crawl-delay` from the selected robots group. The effective interval is the maximum of the two.
- Last-fetch timestamps are stored in the `host_fetches` SQLite table and reserved under `BEGIN IMMEDIATE`, so two jobs cannot both fetch the same host inside the interval. Tests use an injectable clock (no real 5-second waits).
- DNS lookups run in a worker with a hard `Queue.get` deadline. HTTPS connect/read use the remaining total deadline as the httpx timeout, and a stalled transport is covered by the same overall fetch deadline. Tests with a hanging resolver and a stalling connector return `FetchBlocked("timeout")` in well under 1.2s for a 0.3s budget. A timed-out gather creates no model `calls` or `reservations`.
- Remaining limitation: a hung OS `getaddrinfo` or a stuck TLS handshake in a daemon thread **cannot be killed**. The caller still returns a timeout, but the thread may linger until the OS call finishes. That does not leak a spend reservation.

## First live test: where to run it (research only, nothing set up)

This box is **not** suitable for the first live run: `getaddrinfo` returns `198.18.0.1` (RFC 2544 / proxy fake-IP). ATLAS correctly rejects that address. A DoH lookup whose answers are still passed through `validate_ip` would be a legitimate way to *resolve* names without weakening SSRF checks, but egress from this box still goes through the proxy. Pinning a connection to a public IP would likely still be tunnelled, and may fail if the proxy only intercepts the fake-IP range. That is a connectivity question, not a reason to allowlist `198.18.0.0/15` or to disable TLS verification. Recommendation: do not use this box for the first live test.

PJ works from an iPhone and has not pointed to a home always-on PC, so that option is unverified and is not recommended unless PJ has one.

Ranked options (no accounts or machines were created):

| Rank | Environment | Cost | DNS | Recommendation |
|---|---|---|---|---|
| 1 | GitHub Actions hosted `ubuntu-latest` on the private repo, **manual `workflow_dispatch` only** | Included compute is **US$12/month on GitHub Free** and **US$18 on Pro** ([official product usage](https://docs.github.com/en/billing/reference/product-usage-included), current as of 21 Nov 2026). Standard Linux is **US$0.006/minute** ([runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing)), so the Free allowance is about 2,000 minutes. One short live job should cost a few cents of that allowance if a budget is set to stop at the included amount. | Normal public DNS on GitHub-hosted runners. | **Preferred**, but only after PJ approves the items below. No workflow was added in this branch. |
| 2 | A free-tier cloud VM PJ already owns, or a new Oracle Cloud Always Free / GCP e2-micro instance | Listed as always-free, but sign-up often needs a credit card and overage is possible. Still “new infrastructure”. | Usually normal DNS. | Only if PJ prefers not to put an OpenRouter key in GitHub Secrets. Needs a separate infrastructure approval. Not set up. |
| 3 | Cursor / this development box | Already paid as part of the existing environment. | Fake-IP DNS; live ATLAS fetch would be blocked. DoH-for-resolution does not fix proxy egress. | Not suitable. |
| — | Cloudflare Workers | Free/paid Workers plans exist. | N/A | Unsuitable for the Python/SQLite runner, as previously reported. |

**Recommendation:** after explicit approval, run the first live weekly-brief test once on a GitHub-hosted Ubuntu runner with `workflow_dispatch` (no cron), spending caps still US$0.30 / US$1 / US$20, and a GitHub billing budget that **stops usage when the included compute is reached**.

PJ would need to approve, before anyone sets this up:

1. Adding a **manual** GitHub Actions workflow to the private repo (no schedule).
2. Storing the existing OpenRouter key as a **GitHub Actions secret** (new credential placement).
3. Using the included Actions compute (Free US$12 or Pro US$18 per month) and turning on a stop-at-budget limit so a runaway workflow cannot bill extra.
4. The live run itself (still not authorised).
5. Not approving: paid VPS, automatic scheduling, or any weakening of SSRF/TLS checks.

## What this branch does not include

- No live OpenRouter or other paid API calls.
- No merge to `main`, no deploy, no cron or scheduler.
- No social posting or customer outreach.
- No credentials in the tree.

The first live weekly-brief run still needs PJ’s explicit approval, a reviewed allowlist, and a provider-side spending limit on the OpenRouter key.

## Mission 005 — Controlled live-test preparation

Added `.github/workflows/atlas-live-test.yml` on `atlas-mvp` only (not merged to `main`). Setup instructions are in `docs/LIVE-TEST-SETUP.md`.

- Trigger is `workflow_dispatch` only, with a fixed job-name allowlist. No push, pull_request, or cron triggers.
- Permissions are `contents: read` and `actions: read` only (no write). 270 offline tests pass (`--disable-socket` and `unshare -rn`), coverage 92.47% of `atlas`.
- Concurrency group `atlas-live` with `cancel-in-progress: false`. Job timeout is 10 minutes.
- The 24-hour one-run guard is `.github/scripts/live_guard.py` (stdlib only). It runs after checkout (`persist-credentials: false`) and before setup-python, pip, or the OpenRouter secret, using the ephemeral `github.token` only in that step. It paginates every run of this workflow, including queued, failed and cancelled, excludes the current run by id, refuses re-runs, and fails closed on API errors, timeouts, bad JSON, missing fields or incomplete pagination. Offline tests cover a queued second dispatch, API failures and multi-page results.
- Actions are pinned by full commit SHA. pip installs with `--require-hashes` from `runner/requirements-ci.txt`.
- Offline pytest runs first. The live step is skipped if tests fail. `ATLAS_ALLOW_LIVE=1` and `OPENROUTER_API_KEY` (from `secrets.ATLAS_OPENROUTER_DEV_KEY`) are set only on the live step.
- **Spending caps on Actions:** each runner starts with a fresh SQLite ledger, so the ATLAS daily (US$1) and monthly (US$20) caps currently reset between runs. Only the US$0.30 per-run cap holds for a single run. The US$2 lifetime OpenRouter `atlas-dev` key limit is the independent provider-side safeguard. A persistent-ledger proposal is in `docs/PERSISTENT-LEDGER-PROPOSAL.md`.
- Guards also refuse a ref other than `refs/heads/atlas-mvp` and an empty secret. Scripts use `set +x` and do not echo the environment.
- Artifact and job summary are the brief markdown plus `atlas spend` ledger summary only.

Static checks: `runner/tests/test_live_workflow.py` asserts triggers, exact read-only permissions, timeout, concurrency, SHA pins, secret isolation and guard step order. `runner/tests/test_live_guard.py` covers the 24-hour guard. `actionlint` v1.7.12 reported no findings on the workflow file.

This work did **not** store a GitHub secret, trigger the workflow, merge to `main`, deploy, or enable scheduling.

Official constraint: a `workflow_dispatch` workflow must exist on the default branch (`main`) before the Run workflow button or the first API/`gh` dispatch will work. See `docs/LIVE-TEST-SETUP.md`. Changing the default branch is not recommended or approved.

## Mission 006 — Model response fix (empty answers and reasoning)

Date: 22 November 2026 (Australia/Brisbane). Branch: `atlas-mvp` only. No live API calls, no merge to `main`, no schedule, no deployment, and no change to the 24-hour guard or spending caps (US$0.30 / US$1 / US$20). `max_out` values were not raised; reservations remain worst-case on the full output budget.

| Run | Result |
|---|---|
| `python -m pytest -q --disable-socket -p no:cacheprovider --cov=atlas --cov-fail-under=85` | **294 passed**, 0 failed, 0 skipped |
| Same suite inside a network-less namespace (`unshare -rn`) | **294 passed**, 0 failed, 0 skipped |
| Coverage | **92.83%** of `atlas` (goal 85%) |
| `actionlint` v1.7.12 on `.github/workflows/atlas-live-test.yml` | No findings |
| `gitleaks detect` (working tree and `359ce6f..HEAD`) | No leaks found |

Changes: each model tier now sends OpenRouter's unified `reasoning` parameter with a safe default of `{effort: low}` (about 20% of `max_tokens` for reasoning, leaving the rest for the visible answer; configurable per tier in `models.yaml`). HTTP 200 replies with null or empty `content` are a distinct `EmptyModelAnswer` (including `finish_reason=length` with reasoning-token exhaustion). A billed empty reply is settled at the actual `usage.cost` (or the token-price estimate if cost is omitted), not left uncertain. Job/CLI reasons now include HTTP status, OpenRouter error code/message excerpt, `finish_reason`, token counts, model slug and generation id. API keys, Authorization headers, prompts and response bodies are not included; redaction is tested.

The first live run's opaque `model request failed` is still only the leading hypothesis for that run (its log did not record OpenRouter usage). A later debug call with `max_tokens: 5` did confirm reasoning-token exhaustion on that request (`completion_tokens=2`, `reasoning_tokens=2`, `content=null`).

## Mission 006 — Diagnostic hardening (local, not pushed)

Date: 22 November 2026 (Australia/Brisbane). Local commit on `atlas-mvp` only; not pushed pending review. No live API calls, no merge to `main`, no schedule, no deployment, no change to the 24-hour guard or spending caps (US$0.30 / US$1 / US$20). Token limits and `max_out` are unchanged.

| Run | Result |
|---|---|
| `python -m pytest -q --disable-socket -p no:cacheprovider --cov=atlas --cov-fail-under=85` | **303 passed**, 0 failed, 0 skipped |
| Same suite inside a network-less namespace (`unshare -rn`) | **303 passed**, 0 failed, 0 skipped |
| Coverage | **92.72%** of `atlas` (goal 85%) |
| `actionlint` v1.7.12 on `.github/workflows/atlas-live-test.yml` | No findings |
| `gitleaks detect` (working tree and `359ce6f..HEAD`) | No leaks found |

Logging now uses allowlisted diagnostic fields only: `category` (fixed enum), HTTP status, integer OpenRouter error code, allowlisted `finish_reason`, integer token counts, the model slug from our config, and a generation id that matches `^gen-[A-Za-z0-9_-]{1,64}$`. Provider message text, headers, prompts and response bodies are not stored on exceptions or written to the job reason, CLI output, ledger or step-summary text. Regression tests use deliberately sensitive mock bodies.

`origin/atlas-mvp` remains `7a1138c` and `origin/main` remains `309d124` (this hardening was not pushed).

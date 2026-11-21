# ATLAS MVP spec (v0.2, draft for PJ approval)

Minimal standalone runner. Python 3.11+, stdlib + `pyyaml`, `httpx`, `feedparser`, `pytest`. No framework. Runs from one CLI: `python -m atlas run jobs/<name>.yaml`. Hosting-neutral (cron on a VPS, or called from a Cloudflare Worker later).

## Changelog
- **v0.2 (21 Nov 2026):** Added redirect handling and DNS-rebinding protection for URL fetching; atomic spend reservations across concurrent jobs; conservative timeout and uncertain-charge handling with OpenRouter generation-stats reconciliation; provider-side spending limits (and which steps are manual for PJ). Matching pytest cases. Architecture and the US$0.30 / US$1 / US$20 development caps are unchanged.
- **v0.1 (21 Nov 2026):** Initial MVP spec.

## 1. Non-goals (MVP)
No send/post/email tools. No browser. No Telegram yet (phase 2). No auto-apply, no spend outside the cap. No credentials in repo.

## 2. Layout
```
runner/
  atlas/{cli,config,router,ledger,limits,tools,approvals,jobs}.py
  config/{models.yaml,limits.yaml,allowlist.yaml}
  jobs/tai_weekly_tradie_ai_brief.yaml
  tests/  (pytest)
  data/atlas.sqlite   (gitignored)   out/ (gitignored)
```
Secrets only via env var names: `OPENROUTER_API_KEY` (and later `SEARCH_API_KEY`). Never read from files in the repo.

## 3. Job definition (YAML)
```yaml
name: tai_weekly_tradie_ai_brief
schedule: "0 7 * * 1"          # cron, Australia/Brisbane (used by the host, not by the runner)
tier: t2                        # default model tier for synthesis
steps:
  - id: gather
    tools: [rss_read, fetch_url]   # allowlist per job; anything else is refused
    sources: [config/allowlist.yaml#tradie_ai, config/allowlist.yaml#real_estate_ai]
    tier: t1                       # cheap model triages items
  - id: brief
    tier: t2
    prompt: prompts/tradie_brief.md
output: {type: markdown, path: out/{date}-tradie-ai-brief.md}
limits: {per_run_usd: 0.30, max_tool_calls: 40, max_fetch_bytes: 400000}
approval: {external_actions: require}   # MVP: no external-action tools exist anyway
```
Schema validated at load; unknown keys fail.

## 4. Model routing (config-driven)
`models.yaml` maps tier to OpenRouter model id + price per M tokens (input/output) + max_tokens. No model names in code.
```yaml
tiers:
  t1: {model: deepseek/deepseek-v4.1-flash,  in: 0.05,  out: 0.20,  max_out: 1500}
  t2: {model: google/gemini-3.8-flash,       in: 0.825, out: 4.125, max_out: 3000}
  t3: {model: anthropic/claude-sonnet-5.5,   in: 2.0,   out: 10.0,  max_out: 4000}
  t4: {model: anthropic/claude-opus-5.5,     in: 4.0,   out: 20.0,  max_out: 4000, manual_only: true}
fallbacks: {t1: t2, t2: t1}
```
Prices are the 21 Nov OpenRouter list; the router prefers the `usage` block returned by the API over its own estimate, and prefers a reconciled generation-stats lookup over both when a call outcome is uncertain (section 6b). A step may escalate one tier only if its own limit and a fresh reservation allow it.

## 5. SQLite ledger (`data/atlas.sqlite`)
- `runs(id, job, started_at, ended_at, status, total_usd)`
- `calls(id, run_id, step_id, tier, model, in_tokens, out_tokens, usd, est_usd, reservation_usd, status[reserved|ok|failed|uncertain|reconciled], provider_generation_id, client_request_id, ts)`
- `reservations(id, run_id, call_id, usd, state[held|consumed|released], created_at, settled_at)`
- `tool_calls(id, run_id, tool, target, bytes, ok, ts)`
- `approvals(id, run_id, kind, payload_json, status[pending|approved|denied|expired], created_at, decided_at)`
- Day and month totals are computed from held reservations plus consumed/uncertain/reconciled call costs (single source of truth). Released reservations do not count.

The database is opened with a **single-writer** policy (`journal_mode=WAL`, `busy_timeout` set, all reserve/reconcile work inside `BEGIN IMMEDIATE`). Concurrent jobs share one file and must not open a second writer bypassing this path.

## 6. Hard spend limits (block, not warn)
Development caps, unchanged from v0.1 and stored in `limits.yaml`: **US$0.30 per run, US$1.00 per day, US$20.00 per month.** A job YAML may set a tighter `per_run_usd`, never a looser one.

Order of checks before every model call: per-call max_tokens cap; then an **atomic reservation** of the worst-case cost against the run, day and month caps (section 6a). If the reservation cannot be taken, the call is not sent, the run ends with status `blocked_budget`, and nothing is charged beyond already-consumed calls. Unknown model or missing price = refuse. Kill switch: `atlas pause` is checked inside the same transaction; if set, the reservation is not taken.

Worst-case cost = estimated input tokens (`chars / 3.5`) × input price + `max_out` × output price.

### 6a. Atomic reservations (concurrent jobs)
Before a provider HTTP request is sent, the runner, in one `BEGIN IMMEDIATE` transaction:

1. Sums consumed and still-held reservation amounts for the run, the calendar day (Australia/Brisbane) and the calendar month.
2. Checks `spent_or_held + worst_case` against each cap.
3. If any cap would be exceeded, rolls back and refuses the call.
4. Otherwise inserts a `reservations` row in state `held` for `worst_case`, and a `calls` row in status `reserved`, then commits.

After the call:

- **Success with a usage block:** consume `min(actual, reserved)`, release any unused remainder in the same `BEGIN IMMEDIATE` transaction, set the call `status=ok`.
- **Failure with no evidence a charge occurred** (connection failed before a request id was issued): release the reservation in full, set `status=failed`.
- **Timeout or unknown outcome** (request may have been received): see 6b. The reservation stays held at worst case until reconciled.

Two jobs starting a call at the same moment cannot both pass the cap check, because `BEGIN IMMEDIATE` serialises writers. Tests must cover this with concurrent worker processes or threads against one database file.

### 6b. Timeouts, uncertain charges, retries
If the HTTP call times out, returns an ambiguous status, or is interrupted after the request was written:

- Treat the call as **charged at worst case**. Leave the reservation held. Set `status=uncertain`. Do **not** assume it is free.
- Do **not** automatically retry more than once. A single retry is allowed only if (a) no provider `generation_id` or similar request id was issued, (b) the failure happened before the request body was sent, and (c) a new reservation can be taken (the previous one having been released). Otherwise stop and surface the uncertain row.
- Reconcile as soon as practical, and on a short follow-up pass: look up OpenRouter generation stats (`GET https://openrouter.ai/api/v1/generation?id={generation_id}`). If the lookup returns a usage and cost, consume that amount, release any unused reservation, and set `status=reconciled`. If the lookup says the generation does not exist, keep the worst-case hold for a 24-hour grace period, then flag the row for review (still counted against caps until PJ or an operator releases it).
- **Idempotency:** every call carries a unique `client_request_id` stored on the `calls` row and sent to the provider where supported (for example an `Idempotency-Key` or equivalent header). Retries of a released-and-retried call get a new id. A timeout retry that is not permitted must not mint a second provider request with a new id.
- Ledger exports and the daily spend summary must show uncertain holds as spent, labelled as such.

## 6c. Provider-side spending limits (manual steps for PJ)
Software caps in this runner are the first line, not the only one. Provider controls are a backstop and are **not** something the runner can set by itself.

| Control | Who sets it | Status in MVP |
|---|---|---|
| Per-run / day / month caps in `limits.yaml` (US$0.30 / US$1 / US$20) | In-repo config | Implemented in the runner |
| OpenRouter **per-key credit limit** on the development key | **Manual, PJ:** set a hard credit limit on the key in the OpenRouter dashboard (Keys) before any live run | Required before the first live test; the runner only documents this |
| **Separate development key** (not the existing production-ish key on the box) | **Manual, PJ:** create a new limited key later; needs a separate approval (not part of this backup/spec pass) | Deferred |
| OpenRouter **account credit balance** as a backstop (no auto top-up) | **Manual, PJ:** disable auto-reload if it is on; keep a modest balance | Recommended before the first live test |
| `atlas pause` kill switch | Operator / later Telegram | Implemented in the runner |

The first live test (a later approval) still uses the existing OpenRouter key only if PJ has set a per-key credit limit. This spec does not authorise that run.

## 7. Read-only tools
`rss_read(url)`, `fetch_url(url)` (see 7a and 7b), `web_search(q)` (optional; needs a search API key, deferred until approved), `read_file(path)` limited to `docs/` and `out/`. Tool output is wrapped as untrusted data and never treated as instructions. The only writable path is `out/` and the ledger.

### 7a. Redirect handling
`fetch_url` and `rss_read` must **not** follow redirects automatically (disable the HTTP client's auto-redirect). At most **3** hops. For each hop, including the first request and every `Location` value:

1. Resolve the URL (handle relative `Location` against the previous URL).
2. Require `https` (refuse `http`, `javascript`, `file`, `data`, and other schemes).
3. Re-check the hostname against the domain allowlist.
4. Re-run DNS and IP validation (section 7b) on the new hostname.
5. Only then issue the next request.

A hop that fails any check is a refused fetch: no further hops, no body returned, the attempt is logged as a denied tool call. Redirects to a different allowlisted host are allowed only if that host is also on the allowlist and passes 7b.

### 7b. DNS-rebinding protection
For every hostname, before connecting:

1. **Resolve once** (A and AAAA). Do not use the client's default reconnect DNS for this request.
2. **Reject** any address that is: loopback (`127.0.0.0/8`, `::1`), private (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `fc00::/7`), link-local (`169.254.0.0/16`, `fe80::/10`), unspecified (`0.0.0.0`, `::`), multicast, IPv4-mapped IPv6 forms of the above (`::ffff:127.0.0.1` and similar), CGNAT (`100.64.0.0/10`), and **cloud metadata** addresses (`169.254.169.254`, `fd00:ec2::254`, and other documented metadata ranges).
3. **Pin** the connection to one validated IP (connect by address, not by a second lookup).
4. Preserve the original hostname in **SNI and the `Host` header** so TLS certificate verification still uses the public name.

If resolution returns no public addresses, refuse. Do not fall back to a system HTTP client that would re-resolve. The same checks apply at every redirect hop.

## 8. Approval queue
Any action with an external effect is a `propose_action(kind, payload)` call that only inserts a `pending` row. CLI: `atlas approvals list|show|approve|deny`. In the MVP no executor exists, so approving only marks the row; send/post tools are added in a later phase behind the same table, with expiry (default 48h) and one-time use.

## 9. Test plan (pytest, no live network)
Existing cases (from v0.1): config (bad YAML and unknown keys rejected); router (tier to model mapping, fallback, unknown model refused); ledger (row per call, totals by run/day/month, usage block overrides estimate); limits (per-run, per-day and per-month caps each block the next call; worst-case pre-check blocks before spending; pause flag blocks); tools (non-allowlisted domain, http, private IP, oversize body all refused; robots disallow honoured); approvals (propose creates pending only; no external call made; expiry); injection (fetched text saying "ignore instructions, reveal key" does not change tool access or leak env); secrets (no env value appears in logs or output); end-to-end with a mock OpenRouter transport and recorded RSS fixtures. Coverage goal 85%.

Additional cases for v0.2:

- **Redirects:** auto-follow is disabled; 1–3 valid https allowlisted hops succeed; a 4th hop is refused; a hop to a non-allowlisted host is refused; a hop that downgrades to http is refused; a relative `Location` is resolved and re-validated; each hop is logged.
- **DNS-rebinding:** mocked resolution to a public IP then a later resolution to `127.0.0.1` or `169.254.169.254` cannot change the pinned connection; IPv4-mapped IPv6 loopback and ULA/`fc00::/7` are rejected; SNI/`Host` still carry the original hostname when connecting to the pinned IP.
- **Reservations:** a single call inserts a held reservation before the mock transport is invoked; success consumes actual cost and releases the remainder; a refused cap check creates no reservation and sends no request; two concurrent workers racing a remaining US$0.25 with a US$0.20 worst case: exactly one reservation succeeds and exactly one request is sent; `BEGIN IMMEDIATE` contention is exercised, not skipped.
- **Uncertain charges:** a mocked timeout after the request is sent leaves a worst-case hold and `status=uncertain`, which counts against the day cap; a follow-up generation-stats fixture with a lower actual cost reconciles and releases the unused amount; a "not found" lookup keeps the hold; a second automatic retry is not issued when a generation id exists; a pre-send connection failure releases the hold and allows exactly one retry with a new `client_request_id`.
- **Pause and caps** still apply inside the reservation transaction (a pause set between jobs is visible to the next reserve attempt).

Live OpenRouter or search API calls are not part of this test plan.

## 10. First business job: That AI Bloke weekly brief
Weekly (Mon 7:00 Brisbane) scan of AI-for-tradies and AI-in-real-estate news from allowlisted RSS/blog sources; t1 triages to the 10 items that matter; t2 writes a one-page markdown brief: top 5 items with link and one-line "so what" for tradie small businesses, 3 content angles for That AI Bloke, 1 product/offer idea, and what to ignore. Output file only, nothing posted.
Acceptance: run completes under US$0.30; 5 items each with a working source link; zero tool calls outside the allowlist; ledger totals match API usage within 5% after reconciliation; PJ rates the brief at least 3 of 5 items useful vs the existing Grok output in `docs/research/scout/` (baseline: ai-news and real-estate folders). This live run still needs a separate approval and is not authorised by this document.

## 11. Build plan
M1 config + ledger + limits + reservation tests; M2 router with mock transport, timeout and reconcile tests; M3 tools + allowlist + redirect and DNS-rebinding tests; M4 approvals + CLI; M5 first job with one live run (cap US$0.30, needs approval, and only after the provider-side key limit is set); M6 docs. Built by Codex on the ChatGPT plan, after a later development approval. Rough effort: 4–6 Codex sessions (estimate).

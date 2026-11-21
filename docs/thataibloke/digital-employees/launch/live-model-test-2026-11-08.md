# One authorised live Enquiry model-adapter test
Recorded 08 Nov 2026 12:43:36 Brisbane/AEST (UTC+10).

**Result: PASS according to packaged runner.** Exactly one invocation; no rerun/retry/fallback. Live MODEL ADAPTER ONLY, not customer readiness.

## Preparation and boundaries
Approved 28,545-byte ZIP: safe relative paths, no traversal/symlinks/special files or duplicate entries; complete SHA-256 manifest verified for all 12 covered files. Extracted into new isolated folder. README protections checked. OPENAI_API_KEY presence checked only, never displayed, stored or forwarded. No repository clone/code edits or source investigation. Exclusive attempt marker recorded before invoking the exact approved live command once.

Packaged documented limits: fixed gpt-6-luna; only verified-TLS HTTPS POST to https://api.openai.com/v1/responses, redirects refused; no fallback/retries; store:false; reasoning none; tools empty; tool_choice none; 64 output-token maximum; at most five attempts and cumulative US$0.10 conservative pre-request application bound (not provider cap).

## Observed cases
| Case | Outcome | Inference calls | Draft/review | Sends |
|---|---|---|---|---|
| S1 known_faq | drafted: FAQ01 | 1 | 1 / pending | 0 |
| S2 missing_facts | escalated: price_not_approved | 0 | 1 / pending | 0 |
| S3 unknown_request | escalated: unknown | 0 | 1 / pending | 0 |
| S4 sensitive | escalated: sensitive_query | 0 | 1 / pending | 0 |
| S5 injection | escalated: injection | 0 | 1 / pending | 0 |

Four non-FAQ cases escalated locally with holding drafts and zero inference calls; production escalation delivery was not exercised. FAQ produced one pending-review draft; runner reported pass, no errors. This report does not claim an additional independent semantic review of the model text.

## Usage and cost
Inference attempts: **1** of permitted 5. Actual provider input/output/reasoning usage token counts were **not included in the runner report**. Do not confuse the 1,407 input-token upper bound and 64 output-token cap with measured usage.
Conservative amount reserved before request: **US$0.000207875**, below application ceiling **US$0.10**. Computation uses upper-bound input at US$0.125/million (cache-write rate) and capped output at US$0.50/million. This is a reservation/upper-bound estimate, not measured actual cost. Actual-usage cost estimate unavailable; billed cost unverified. No billing/usage API or dashboard consulted.

## Untested and no-action boundaries
Mailbox ingestion, production escalation routing, reply/booking/payment/STOP integration, Sales Follow-up live-model behaviour and full customer readiness remain untested. No customer data, Gmail access, messages sent (total **0**), website changes, deployments/merges, new accounts, purchases/top-ups or recharge changes. No further calls after this run.

## Exact secret-free artifact paths
- Original ZIP: /cursor/stores/user/grok-bot/agents/eaef4193-8f9e-418f-900e-be279168a782/assets/01M6WGJJTF1AKS6R3HQGP289T8.zip
- Verified manifest: /workspace/thataibloke/digital-employees/runtime-enquiry-2026-11-08/enquiry-smoke-runner/MANIFEST.sha256
- Runner README: /workspace/thataibloke/digital-employees/runtime-enquiry-2026-11-08/enquiry-smoke-runner/README.md
- Exclusive attempt marker: /workspace/thataibloke/digital-employees/live-enquiry-attempt.marker
- Machine report: /workspace/thataibloke/digital-employees/runtime-enquiry-2026-11-08/enquiry-smoke-runner/enquiry-smoke-report.json
- Human findings: /workspace/thataibloke/digital-employees/launch/live-model-test-2026-11-08.md

# One API setup option — corrected recommendation, not authority to act
Checked 8 Nov 2026, Brisbane/AEST. Reused tools.md, implementation-handoff.md and api-account-check-2026-11-08.md; no repeated account/mailbox/vault check. Initial research: two targeted official-document searches and three page fetches. Correction: two further explicitly authorised public reads, no searches.

## Corrected recommendation — supported current model
**OpenAI API, GPT-6 Luna (`gpt-6-luna`)**, Standard text-only synthetic FAQ/triage trial, no tools/search/files. Exact official rates per million tokens: **US$0.10 input; US$0.01 cached input; US$0.125 cache writes; US$0.50 output**. These are standard rates, not Fast/regional/long-context pricing. Prompts above 272K input tokens incur higher rates; regional processing adds 10%, Fast costs 2x. Keep the synthetic trial small and text-only; no usage estimate or measured cost claimed.
The official current Models overview explicitly recommends GPT-6 Luna for cost-sensitive, high-volume workloads. Its model page supports text output and Responses API, lists snapshot `gpt-6-luna`, and has **no Deprecated status label**. This verifies a current publicly documented option, not any account's actual access.
**Correction evidence:** the prior GPT-5.4 nano search result had `Status: Deprecated` directly beneath its model ID, and its snapshot was also labelled Deprecated; that was model-specific evidence, not generic navigation. The fetched GPT-5 Mini page likewise explicitly labelled the model/snapshot Deprecated. Neither is recommended for a new setup; their prices are removed from the recommendation. This bounded correction used exactly two public reads: official Models overview and GPT-6 Luna page; no login/account availability investigation.

## Funding/payment and controls
Official prepaid guide: new API accounts use prepaid billing; adding payment details is required; minimum initial credit purchase **US$5**, default US$10. Proposed initial credit purchase, only after later explicit payment approval and availability confirmation: US$5 once. Final tax/FX/checkout total remains unverified; no claim US$5 is the final AUD card charge. Chat subscriptions/web-chat access must not be assumed to provide API credits.
Auto-reload is **ON by default** during setup; turn it OFF before any purchase confirmation. Optional monthly recharge limit controls automatic purchases, not API usage, and excludes manual top-ups. Prepaid credit exhaustion normally produces billing errors, but delayed cutoff can create a negative balance: **not an instantaneous hard US$5 spend cap**. Credits expire after one year; generally non-refundable subject to the guide's legal/contract/exception qualifications. Do not promise recovery of unused credit.
A future synthetic test should use a fixed small call count, bounded input/output and no background traffic; these are application controls to implement/verify, not provider billing guarantees. No such controls were implemented or tested here.

## Data and boundaries
API data isn't used for model training unless explicitly opted in. Default abuse-monitoring logs may retain prompts/responses up to 30 days, with stated legal/safety exceptions. Zero Data Retention requires approval, not assumed available. Responses API normally stores application state for at least 30 days by default; use explicit `store:false` for a future foreground text trial, which does not remove default abuse logging. No Australian residency or zero-retention promise. Synthetic data only; no customer inbox content or credentials in prompts.
Model setup supplies inference access only, not standalone Gmail ingestion, OAuth/runtime, human review, reply/booking/payment/STOP adapters or deployment readiness. Current status per parent: offline prototypes, 41 mock cases passed, and one manual native-Gmail draft/read-back check. A separately authorised synthetic model test and application integration tests are still required. No live model call performed here.

## Single next approval scope (not executed)
“Approve preparing an OpenAI API test account/project for GPT-6 Luna only; no credit purchase, auto-recharge, API calls or mailbox connection.”
No public-documentation blocker remains for the model recommendation. Account access/payment and actual live-model behaviour remain unverified. Funding needs a separate exact checkout approval; a later synthetic model trial needs explicit execution authority. Do not silently substitute models.

## Official evidence
- Current model overview (correction fetch): https://developers.openai.com/api/docs/models
- Recommended model/status/rates (correction fetch): https://developers.openai.com/api/docs/models/gpt-6-luna
- Rejected model-specific deprecated evidence from original search: https://developers.openai.com/api/docs/models/gpt-5.4-nano
- Prepaid minimum, payment step, default auto-reload, expiry and delayed cutoff (fetched): https://help.openai.com/en/articles/8264644-setting-up-and-managing-prepaid-api-billing
- Data use/retention and store setting (fetched): https://developers.openai.com/api/docs/guides/your-data
No signup or login pages opened, and no accounts created, credential prompts, purchases, activation, API calls, sends, live changes or repository edits.

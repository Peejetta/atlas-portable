# Own-business Gmail draft-path smoke test
Observed 8 November 2026, 09:15:33 Brisbane/AEST (UTC+10).
**Result: PASS — manual sanctioned-connector smoke test, NOT standalone app end-to-end, no inbound ingestion/real model/stop signal integration proved.**

## Exact scope and actuals
- Native connector: `user-Gmail--thataibloke` only. Tools: exactly one `create_draft`, then one `get_draft` on its returned ID. No other mailbox/draft/account reads.
- Fixture: made-up Harbour Coaching enquiry and supplied fixture-approved opening-hours reply. Not a client fact sheet or real customer interaction.
- Create arguments: `to:""`; exact supplied subject/body; no cc/bcc/from/replyToMessageId or attachment supplied.
- New draft ID: `r-3923283577161646656`.
- Read-back label: `DRAFT`; `to`, `cc`, `bcc`: all empty strings. Attachments: empty list. Body not truncated.
- Subject exactly matched: `[TEST ONLY — DO NOT SEND] Digital Employee draft-path check 2026-11-08`.
- Plain-text body exactly matched all supplied text, paragraph breaks and fixture lines. Connector also returned an equivalent HTML representation; no extra content observed.
- Messages sent: **0**. No send, delete, label update, credential access, account creation, paid service or website/repository change.
- Exactly one labelled test draft remains in Gmail Drafts for PJ. Not deleted or otherwise altered.

## Checks
| Check | Actual result |
|---|---|
| Create exactly one empty-recipient draft | PASS |
| Read only that returned draft ID | PASS |
| Exact subject/plain-text body | PASS |
| Empty To/Cc/Bcc, no attachments | PASS |
| DRAFT label and no sending action | PASS |
| Standalone application/provider integration | SKIPPED — out of scope |
| Live inbound ingestion, live model, reply/booking/payment/STOP integration | SKIPPED — not proved |
| Offline 41 mock cases | NOT REPEATED; parent reported previous mock pass, not tested here |

This proves only manual native Gmail draft creation/read-back with synthetic content. It does not prove that the private-PR application can authenticate, ingest enquiries, ground model responses, enforce stop signals, or operate a deployable product. No blocker on this narrowly scoped roundtrip; further integration needs a separately authorised test.

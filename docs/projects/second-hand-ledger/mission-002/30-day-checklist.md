# 30-day execution checklist (follows brief section 10)

Prepared 2026-11-21 (AEST). "Day 1" = the day PJ approves starting; dates shift with approvals. **Gates marked ⛔ stop all work until PJ approves in writing.** No step auto-continues past Day 30. Owner codes: **GB** = Grok Bot (research, docs, analysis), **CA** = coding agent (builds website, analytics, dashboard, disabled payment flow), **PJ** = approvals and actions only he can do (accounts, payments, posts under his name).

PJ's work pattern is respected: PJ-only tasks are batched into 15–20 minute windows (marked ⏱).

## Days 1–5: Prepare
| Day | Task | Owner | Done when |
|---|---|---|---|
| 1 | Review Mission 001 and fix known gaps (`mission-001-review.md`), incl. the eBay AU free-selling change | GB | Review delivered |
| 1 | ⏱ PJ reads `approvals-needed.md`; answers the 5 blocking approvals (domain/hosting, analytics, Supabase, repo visibility, offer terms) | PJ | Written replies |
| 1–2 | Finalise both offers (price, access period, refund terms) in `payment-flow.md` | GB + PJ | PJ approves the offer text (does **not** enable payments) |
| 2 | Freeze experiment spec, event names, formulas (`experiment-spec.md`) | GB → CA | CA confirms it can implement every event |
| 1–5 | Build website locally: homepage, Landing A, Landing B, two calculators, email registration, privacy page, saved items, delete-my-data | CA | Runs locally; no public deploy |
| 3–4 | Unit tests for financial formulas (A cost per use gross/net; B profit, margin, ROI, break-even; GST included/excluded) | CA; GB supplies hand-calculated cases | All tests pass |
| 4–5 | Configure analytics in a **test** environment (privacy-conscious, no pixels) | CA | Test events visible per concept |
| 4–5 | Prepare payment flow **disabled** (env vars unset; S0 state) | CA | Pricing section shows "Join the early-access list", no payment possible |
| 5 | Draft acquisition materials (done: `acquisition-plan.md`); PJ chooses which channels and accounts, if any | GB + PJ | Channel shortlist |
| 5 | ⏱ PJ reads Facebook group rules for groups he belongs to (private, I cannot access) and reports allowed/not allowed | PJ | List with rule quotes |

## Days 6–7: Quality assurance
| Day | Task | Owner | Done when |
|---|---|---|---|
| 6 | Mobile checks (iPhone Safari, Android Chrome, desktop) | CA | Checklist passed, screenshots saved |
| 6 | Verify formulas against hand examples; edge cases (zero uses, negative profit, large numbers, GST toggle) | CA + GB | 0 mismatches |
| 6 | Privacy and data handling check: only email and item data stored, delete works end-to-end, privacy notice accurate | GB reviews, CA fixes | Signed-off checklist |
| 7 | Registration → save items → return flow tested; duplicate-event and bot/internal exclusion tested | CA | Reconciliation test passes |
| 7 | Confirm every event in `experiment-spec.md` §4 fires once per user | CA + GB | Event audit table |
| 7 | Prepare deployment package for approval (what, where, cost); **do not deploy** | CA | Deploy plan in `approvals-needed.md` |
| 7 | ⛔ **Gate 1:** PJ approves public deployment (domain, hosting, analytics, Supabase) | PJ | Written approval |

## Days 8–14: Customer acquisition (**only after approvals**)
| Day | Task | Owner | Done when |
|---|---|---|---|
| 8 | Publish the site (approved host/domain only) and smoke test live | CA | Live checks pass; analytics receiving |
| 8 | ⛔ **Gate 2:** PJ approves each individual post/modmail text, channel and time | PJ | Per-item written approval |
| 8–10 | Send approved modmails/posts. Respect each community's rules. **One post per community, no cross-posting spam** | PJ (or GB if PJ explicitly delegates posting under his account) | Links and times logged |
| 8–9 | ⛔ **Gate 3:** PJ approves ads (budget A$150 = A$75 + A$75, creative, targeting); Meta Business account is PJ's | PJ | Written approval |
| 9–14 | Run approved ads, identical settings for A and B; no budget moves unless the spec rule allows it | PJ/CA | Spend log matches the cap (≤ A$250 total experiment budget) |
| Daily (5 min) | Check traffic, errors and complaints; no stopping early for success | GB | Daily log |
| 14 | Interim report (descriptive only) incl. qualified-visitor count per concept vs 150 | GB | Report sent |
| 14 | Decision point: if either concept < 75 qualified visitors, recommend extending (needs PJ approval; budget stays within A$250) rather than concluding | GB → PJ | PJ decision recorded |

## Days 15–24: Behaviour measurement
| Day | Task | Owner | Done when |
|---|---|---|---|
| 15–24 | Track registrations, items saved, 7-day returns (window day 7–10 after first save), meaningful actions | GB (reads dashboard) | Weekly reports |
| 15 | ⛔ **Gate 4:** PJ approves sending the 7-day follow-up email to consenting registrants (with unsubscribe link) | PJ | Written approval |
| 15–22 | Send approved follow-ups (prompted returns tagged separately) and collect questionnaire answers | PJ/CA | Responses stored (verbatim) |
| 15–24 | **Test paid demand:** keep payments in S0 unless Gate 5 passed (Stripe account by PJ, deliverable live, offer approved). Record interest clicks separately from payments | PJ/CA | `payment_completed` = real Stripe payments only |
| 15 | ⛔ **Gate 5 (optional):** PJ approves enabling payments (preconditions in `payment-flow.md` §8) | PJ | Written approval |
| 16, 23 | Weekly report using the template | GB | Reports |
| 15–24 | Log technical problems and user feedback | GB/CA | Issue list |
| 24 | **Data cut-off.** Freeze data; run reconciliation (Stripe vs events; bots excluded) | GB + CA | Reconciled dataset |

## Days 25–30: Investment decision
| Day | Task | Owner | Done when |
|---|---|---|---|
| 25 | Compute per-metric k/n, Wilson 95% intervals, verdicts (PASS/FAIL/INCONCLUSIVE) using `experiment_stats.py` | GB | Table per concept |
| 26 | Between-concept comparison only if the spec rule is met; else "no distinguishable difference" | GB | Statement per spec §7 |
| 26–27 | Update financial model with observed data; re-assess A$10k / 100k / 1M / 5M realism with channel saturation | GB | Updated model |
| 28 | Draft final experiment report: data, caveats, qualitative evidence (consented, verbatim), recommendation GO / PIVOT / NO-GO / EXTEND | GB | Report draft |
| 29 | ⏱ PJ reviews the report | PJ | Questions answered |
| 30 | ⛔ **Decision gate:** PJ decides. **Nothing continues automatically;** ads are off and no further spend or work happens until PJ says so | PJ | Written decision |

## Standing rules (apply every day)
- Total experiment spend ≤ **A$250** (ads A$150 + domain/other buffer A$100). Every dollar is logged against it.
- Nothing is published, sent, bought or signed up for without the matching ⛔ gate.
- Never report a winner on statistically insignificant differences; extend or report "no difference".
- No fabricated analytics, feedback, sales or results. Network traffic reported separately.
- If any community or platform objects, stop posting there and tell PJ.

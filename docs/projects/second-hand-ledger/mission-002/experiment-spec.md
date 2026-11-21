# Experiment specification: Second Hand Ledger, 30-day validation

Version 1.1, 2026-11-21 (AEST). Pre-registered: these rules are fixed **before** any public data exists. Labels: [FACT] sourced, [EST] derived, [HYP] hypothesis/decision rule. Numbers in the statistics sections are reproducible with `experiment_stats.py` (output in `experiment-stats-output.csv`).

**v1.1 changes (PJ, 21 Nov 2026):** 150 qualified visitors per concept is an *aspiration*, not a mandatory 30-day target. Decision-making is behaviour-first (real usage, 7-day return, feedback, completed purchases). A winner is never declared from an underpowered sample. The A$150 ad budget stays locked until the landing-page conversion rule in §7.4 is met. The 30-day calendar is a planning aid, not a reason to force a verdict. Concepts A and B stay separate throughout.

## 1. Purpose
Decide whether real people will **use** and **pay for** Concept A (Ownership Intelligence, A$19 one-time early access) or Concept B (Reseller Profit Intelligence, A$29 one-time early access), and whether either deserves more investment. The priority is **finding paying customers**, not completing a 30-day schedule. The six thresholds in the original brief section 8 remain **reference rates, not pass/fail gates at small n**.

## 2. Hypotheses (one pair per concept; identical for A and B)
Let V = qualified unique visitors to that concept's landing page.

| ID | Hypothesis (alternative) | Pass rule |
|---|---|---|
| H1 | ≥35% of V start the calculator | Wilson 95% lower bound ≥ 35% |
| H2 | ≥8% of V register an email | lower bound ≥ 8% |
| H3 | Median items saved per registered user ≥ 3 | 95% CI for median (order-statistic) lower bound ≥ 3 |
| H4 | ≥20% of eligible registered users return in the 7-day window | lower bound ≥ 20% |
| H5 | ≥25% of calculator completers take a meaningful action | lower bound ≥ 25% |
| H6 | ≥1.5% of V complete a paid purchase (only once payments are approved and live) | lower bound ≥ 1.5% |
| H_AB (comparative) | A and B differ on the **primary comparison metric** (registration rate per visitor) | Section 7.3; only when sample-size rules are met |
| H7 (paying-customer bar) | Strangers will complete a paid purchase | At least **3 completed purchases from non-network ("stranger") buyers** on that concept, after payments are approved and live. This is a count bar, not a rate test. |

Null for each rate hypothesis: the true rate is below the threshold. Because lower-bound ≥ threshold is a strict test, **most rate metrics will be inconclusive below n≈150–300** (Section 5). That is expected. At the planned organic sample (about 20–30 interested users across both concepts), report **raw counts**, Wilson intervals where n allows, and qualitative feedback. Do not treat an inconclusive interval as a fail, and do not lower the bar to force a winner.

## 3. Populations, denominators and de-duplication
- **Unique visitor (V):** one random first-party ID (cookieless, hashed; no personal data) with a `landing_page_viewed` event for that concept, excluding PJ/coding-agent/test traffic (allowlist of internal IDs and a `?internal=1` flag), known bots (user-agent list, zero-second sessions), and repeat IDs. One person on two devices counts twice: accepted, disclosed limitation.
- **Qualified visitor [HYP]:** a unique visitor who stays ≥10 seconds or interacts, arriving from an approved channel tagged by UTM (`utm_source`, `utm_medium`, `utm_campaign`, `utm_content=A|B`). The original brief's "150 qualified visitors per concept" used this definition; v1.1 treats 150 as **aspirational**. A nearer operational goal is 20–30 genuinely interested Australian users across both concepts (see `organic-recruitment-plan.md`).
- **Only the first occurrence of each event per user counts** for rates (repeat visits, double-clicks, refreshes do not inflate).
- **Registered user (R):** unique ID with a confirmed email registration.
- **Genuinely interested user [HYP, operational goal]:** a non-internal unique visitor, in Australia where country can be inferred (timezone, self-report, or shipping/country field if later collected; otherwise reported as "AU-unknown"), who **completes the calculator and either registers or saves at least one item**. The 20–30 user goal counts these people, split as evenly as practical across A and B, with the **network stratum listed separately**.
- **Stranger (non-network):** any user not flagged as friends, family, PJ, Chris, or other people PJ contacted directly. Network users may count toward the interested-user goal and may give feedback; they **do not** count toward the 3-purchase GO bar or toward the ad-unlock conversion test.
- **Return cohort:** registered users with first item saved early enough that a full 7-day window can be observed before the analysis date. If the experiment is extended, the cohort cut-off moves with it. There is no fixed "day 14 of a 30-day clock".

## 4. Events, formulas and definitions (coding agent implements; names fixed here)
Every event carries `concept` (`A`|`B`), `anon_id`, `ts` (UTC, display AEST), `utm_*`, `variant_id`.

| Event | Fires when | Notes |
|---|---|---|
| `landing_page_viewed` | page load | counts toward V |
| `calculator_started` | first valid input entered | |
| `calculator_completed` | result displayed with all required inputs valid | |
| `email_registered` | email submitted and confirmed | consent stored |
| `item_saved` (n=1,2,3…) | saved to ledger; `first_item_saved` and `third_item_saved` derived | |
| `user_returned_7d` | session on day 7–10 after first_item_saved (AEST calendar days) | see §3 cohort; "organic" vs "prompted" (arrived via follow-up link) flagged separately |
| `recommendation_action_taken` | A: kept / repair / sell button used or "mark as sold"; B: marked an item sold, or exported CSV | the **meaningful action** for H5 |
| `pricing_viewed` | pricing/early-access section opened | |
| `paid_offer_accepted` | clicked the early-access button | **intent, not purchase** |
| `payment_completed` | Stripe confirmed (webhook or Payment Link success) | **only this counts for H6**; stored separately |
| `referral_link_shared` | share/copy action | |

| Metric | Formula | Threshold |
|---|---|---|
| Calculator start rate | users with `calculator_started` ÷ V | 35% |
| Calculator completion rate | `calculator_completed` ÷ `calculator_started` | none (diagnostic) |
| Email registration rate | R ÷ V | 8% |
| Median items saved | median over R of count of `item_saved` | 3 |
| 7-day return rate | return-cohort users with `user_returned_7d` ÷ return-cohort users | 20% |
| Meaningful action rate | completers with `recommendation_action_taken` ÷ completers | 25% |
| Paid conversion | `payment_completed` users ÷ V | 1.5% |
| Payment intent rate | `paid_offer_accepted` users ÷ V (diagnostic; never reported as revenue) | none |
| CAC (paid) | channel spend ÷ (payments from that channel) | none; report with n |
| Revenue collected | sum of completed payments, gross and net of Stripe fee | none |

## 5. Uncertainty at the planned sample size (n = 150 visitors per concept)
Wilson 95% intervals for a result that exactly equals each threshold (denominator = visitors):

| Metric at threshold | n | observed | 95% Wilson interval |
|---|---|---|---|
| Calculator start 35% | 150 | 52/150 = 34.7% | 27.5% – 42.6% |
| Registration 8% | 150 | 12/150 = 8.0% | 4.6% – 13.5% |
| Paid 1.5% | 150 | 2/150 = 1.3% | 0.4% – 4.7% |
| Calculator start 35% | 300 | 105/300 | 29.8% – 40.6% |
| Registration 8% | 300 | 24/300 | 5.4% – 11.6% |

Paid purchases at n=150 (counts, 95% Wilson): 0 → 0%–2.5%; 1 → 0.1%–3.7%; 2 → 0.4%–4.7%; 3 → 0.7%–5.7%; 5 → 1.4%–7.6%.

**What 150 visitors can and cannot show**
- If the true paid rate is 1.5%, the expected number of buyers is 2.25; P(≥3 buyers) = 39%, P(0 buyers) = 10%. If the true rate is 0.5%, P(≥1 buyer) = 53%. **Counts this small do not separate a 0.5% product from a 1.5% product.**
- Downstream metrics have tiny denominators: 8% of 150 ≈ **12 registered users**. A 7-day return of 3/12 has interval 8.9%–53%; 5/12 has 19%–68%. The 95% CI for a median of 12 values spans roughly the 3rd to 10th ordered value. H3 and H4 will almost always be inconclusive at planned traffic.
- To estimate a rate to ±5 points: 8% needs n≈114; 20% needs n≈246; 35% needs n≈350. To ±3 points: 315, 683, 972.

**Minimum detectable difference between two arms** (two-sided α=0.05, 80% power, normal approximation):

| Baseline rate | n=150 per arm | n=300 per arm | n=600 per arm |
|---|---|---|---|
| 1.5% (paid) | needs ≥ 8.6% (+7.1 pts) | ≥ 5.8% (+4.3) | ≥ 4.2% (+2.7) |
| 8% (registration) | ≥ 19.1% (+11.1 pts) | ≥ 15.4% (+7.4) | ≥ 13.0% (+5.0) |
| 20% (return/action) | ≥ 34.4% (+14.4 pts) | ≥ 29.9% (+9.9) | ≥ 26.9% (+6.9) |
| 35% (calculator start) | ≥ 51.0% (+16.0 pts) | ≥ 46.3% (+11.3) | ≥ 42.9% (+7.9) |

Fisher exact illustrations (150 vs 150): 3 vs 0 buyers p=0.25; 6 vs 2 p=0.28; 12 vs 4 registrations p=0.07; 30 vs 15 registrations p=0.02. **Differences that look large in raw counts are usually not significant at this sample size.**

**Traffic reality [EST, based on cited CPC and community rules]:** Meta's average Australian CPC is A$1.47 (rockingweb.com.au, 2026-05-14; third-party). With A$75 per concept and an assumed 60–100% of clicks becoming landing sessions [HYP], paid ads would deliver only **about 31–51 visitors per concept**, not 150. Most listed communities ban promotion (`acquisition-plan.md`, `organic-recruitment-plan.md`). **v1.1 therefore does not treat 150 visitors as a 30-day requirement.** The near-term goal is 20–30 genuinely interested Australian users through permitted organic channels. At that size, paid-conversion *rates* are almost always inconclusive (3 stranger purchases in 30 interested users is 10%, Wilson interval roughly 3.5%–26% — useful as a count, not as a precise rate). Ads stay unused until the unlock rule in §7.4.

## 6. Traffic design, bias and confounds
- **Channel confound:** Concept A and B naturally attract different audiences from different channels. Differences then reflect "concept + audience + channel", not the concept alone. Keep the funnels **separate**. Report organic, network and (if later unlocked) paid results separately and pooled. Tag everything with UTM. If ads are later unlocked, run identical-targeting sets for A and B with equal first-slice budgets.
- No retargeting, lookalikes or platform auto-optimisation that could skew one arm.
- Friends, family and PJ's network are reported as a separate "network" stratum and **excluded** from the threshold tests (they overstate demand).
- No incentives (discounts, giveaways) beyond the stated early-access price, and no fake scarcity or testimonials.

## 7. Decision rules (v1.1, behaviour-first)

### 7.1 How every result is reported (any sample size)
For each concept, every metric is reported as:
1. **Raw counts** (`k` people out of `n`), never a bare percentage.
2. A **95% Wilson interval** whenever n ≥ 1 (and a 95% interval for the median of items saved when n ≥ 6).
3. The **network vs stranger** split.
4. A **qualitative signal**: consented questionnaire answers and, where possible, short interviews, quoted verbatim. Aim for at least 8 completed questionnaires or 5 conversations across both concepts before any GO/PIVOT/NO-GO write-up; if fewer arrive, say so and do not invent themes.

Rate "PASS/FAIL" labels from v1.0 are used only as **descriptive annotations** when n is large enough (below). They are not a reason to pick a winner at small n.

### 7.2 What the sample size allows
| Situation | Allowed statements |
|---|---|
| Any n, including the 20–30 interested-user goal | Counts, intervals, qualitative notes. No winner. No GO on rates alone. |
| < 50 qualified visitors on a concept | Descriptive only. |
| 50–149 qualified visitors | Provisional rates with intervals. No A-vs-B winner. GO is possible *only* via the paying-customer bar in §7.5 plus usage and feedback, and must say the rate evidence is still thin. |
| ≥ 150 qualified visitors | Per-metric PASS if the Wilson lower bound ≥ the reference rate; FAIL if the upper bound is below it; otherwise INCONCLUSIVE. Downstream rate verdicts need a denominator ≥ 30 or they stay "too small to judge". |
| ≥ 300 visitors per concept (≥ 600 for paid rates) | Between-concept rate comparisons at the MDEs in §5 may be attempted. |

### 7.3 Between-concept comparison
Keep A and B **separate** in every table. The only confirmatory comparison, if it is ever done, is email registration per qualified *stranger* visitor, A vs B. Declare a difference only if (a) both arms have ≥ 150 qualified stranger visitors, (b) the 95% interval for the difference excludes 0 (or Fisher exact p < 0.05), **and** (c) the observed difference is at least the MDE in §5. All other metrics are exploratory; with six metrics there is about a 26% chance (1 − 0.95^6) that at least one looks "significant" by chance alone, so exploratory differences are labelled "signal, not proof". **Do not declare a winner on the paid metric unless both arms have ≥ 600 visitors or a very large count gap (e.g. ≥ 10 stranger buyers vs ≤ 1).** If those conditions are not met — which is the expected case in the first month — the report says **"no distinguishable difference; do not pick a winner from this sample."**

### 7.4 When to unlock the A$150 advertising budget
The ad budget stays at **A$0** until PJ approves a release. Recommend a release only when **all** of the following are true, reported separately for each concept that would receive spend:

1. The site is publicly deployed, analytics reconcile, and there is no open critical bug (broken calculator, lost saves, mobile failure).
2. At least **20 qualified stranger (non-network) visitors** have landed on that concept from organic channels, tagged with UTM.
3. Those visitors show landing-page conversion, not just traffic: **calculator start ≥ 35%** (report `k/n` and the Wilson interval; the point estimate must be ≥ 35% and n ≥ 20 — an interval that still includes values below 35% is acceptable here because n is small, but a point estimate below 35% is not) **and** at least **3 genuinely interested users** (completed calculator and registered or saved an item) from those stranger visitors.
4. The first release is a **capped slice**, recommended **A$30 per concept**, not the full A$150, with the same targeting and dates for both concepts, to confirm tracking and paid conversion before any further spend.
5. If after 20+ stranger visitors the start rate is below 20%, or 0 interested users appear, **do not unlock ads**. Fix the page or the offer and re-test organically.

Reallocate remaining ad budget between concepts only if a later comparison meets §7.3; otherwise keep slices even. Total experiment spend remains ≤ A$250.

### 7.5 When to extend rather than conclude
Extend (with PJ's approval; cap still A$250) rather than invent a verdict when any of these is true:
1. Payments have not yet been enabled, so H7 cannot be tested.
2. Fewer than 3 stranger purchases exist and the qualitative or usage evidence is still mixed or thin.
3. Downstream denominators (registrants, return cohort) are under 8 for the behaviour being described, except as raw counts.
4. More than 70% of stranger traffic came from a single post or a single non-representative channel.
5. A tracking bug or outage affected data quality.
6. A-vs-B rate differences are being used to argue for a winner despite failing §7.3.

There is **no automatic stop on day 30**. If usage or payment signal is still accumulating, recommend continuing the same experiment.

### 7.6 Recommendation rubric (never automatic; PJ decides)
- **GO** (continue one concept): **at least 3 completed purchases from strangers** on that concept (H7); **and** usage evidence that is not a one-off (among stranger users, some items saved and at least some 7-day returns or a clear, consented explanation of why they would return); **and** qualitative feedback that does not contradict the promise; **and** no unresolved critical product issue. If n is still under 150, the GO write-up must state that rate estimates remain imprecise and must not extrapolate to A$100k+ ARR. Network-only purchases are **not** enough for GO.
- **PIVOT:** genuine usage or feedback pull, but weak or absent stranger payment, or a clear mismatch of segment, price or promise. Change one of those and re-test. A concept may be paused while the other continues.
- **NO-GO:** after a fair try (site live, permitted outreach sent, payments enabled for long enough that a willing buyer could have paid) both concepts have **zero stranger purchases**, thin usage (e.g. almost no items saved, almost no returns), and feedback that the tool is not needed. Do not call NO-GO only because 30 days passed or because 150 visitors were missed.
- **EXTEND:** anything inconclusive, including "interested users exist but payments are not yet on".

## 8. Timeline for data
The calendar below is a **planning aid**. It does not force a verdict. Acquisition follows `organic-recruitment-plan.md` and only starts after the relevant approvals.

| Window | Rule |
|---|---|
| Days 1–7 | Finish QA; test data tagged `internal`. No real data. Deploy only after approval. |
| Days 8 onward | Organic recruitment (after approval). Weekly descriptive reports. No stopping early for success; stop early only for harm (bugs, privacy issue, complaints). |
| Once the first interested users exist | Start the 7-day return clock per user; send the approved follow-up and questionnaire. |
| When §7.4 is met | Ask PJ whether to unlock a first ad slice. Until then, ad spend is A$0. |
| When the paying-customer bar or an extend/pivot/no-go condition is met | Write the recommendation. If day 30 arrives first and evidence is still thin, recommend EXTEND, not a forced winner. |

## 9. Data quality checks before any number is reported
1. Duplicate IDs and event de-duplication verified against a manual walk-through. 2. Bot/internal exclusion counts reported. 3. Reconciliation: Stripe completed payments equal `payment_completed` events. 4. Event counts per concept cross-checked against raw logs. 5. Calculator formulas unit-tested against hand-calculated examples (coding agent), including GST included/excluded for B. 6. All results reported as `k/n` with 95% Wilson intervals, never as a bare percentage.

## 10. Qualitative evidence
Short questionnaire, 7-day follow-up and referral ask (see `organic-recruitment-plan.md`) are **supporting** evidence and part of the qualitative signal in §7.1. Quotes are used verbatim with consent; none are invented, paraphrased into testimonials, or published without permission.

## 11. Pre-specified caveats to include in the final report
Small samples; convenience traffic; two audiences differ; one-time prices differ (A$19 vs A$29) so payment rates are not directly comparable for revenue; early-access buyers are not subscribers; short-term conversion must not be extrapolated without churn and channel saturation (see `financial-model-summary.md`).

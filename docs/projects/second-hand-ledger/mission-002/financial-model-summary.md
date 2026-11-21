# Financial model summary: Concept A vs Concept B

Prepared 2026-11-21 (AEST). Files: `financial_model.py` (run `python3 financial_model.py`), `financial-model.csv` (monthly, 6 scenario runs × 36 months), `financial-model-unit-economics.csv`, `financial-model-arr-ladder.csv`, `financial-model-sensitivity.csv`, `financial-model-results.json`.

**Read this first.** Almost every input is a hypothesis. The model is a *structural stress test*: it shows what must be true for each ARR milestone and where the limits are. **It is not evidence, and it must not be used to rank A over B or B over A; only the experiment can do that.** Mission 002 sells one-time A$19/A$29 early access; recurring revenue exists in the model only as a *post-validation subscription [HYP]*.

Labels in the script: [FACT] sourced; [EST] derived; [HYP] hypothesis.

## 1. Inputs (all labelled in the script)
| Input | Value | Label / source |
|---|---|---|
| Early-access price | A$19 (A), A$29 (B) | [FACT] set by PJ in the brief |
| Post-validation annual price | A$39 (A), A$99 (B) | [HYP]. A anchored on competitor US$29.99/yr; B lower than Mission 001's A$149 because eBay AU removed casual-seller fees on 12 May 2026 |
| Stripe fee | 1.65% + A$0.30 domestic; 3.5% + A$0.30 international; 5% of buyers international | [FACT] stripe.com/en-au/pricing 2026-11-21; mix [HYP] |
| Dispute fee | A$25; dispute rate 0.3% | [FACT] fee; rate [HYP] |
| Refund rate (first payment) | 5% (Stripe keeps its fee) | [HYP]; fee non-return [FACT] |
| Hosting | A$0 months 1–3 then A$40/mo + A$0.03 per active payer | [HYP] (free tiers and small plans assumed; unverified) |
| Domain | A$25/yr | [HYP] |
| Support | 5 minutes of PJ time per active payer per year (cash cost A$0; time valued at A$40/h for a time-adjusted line only) | [HYP] |
| Paid acquisition | Meta AU avg CPC A$1.47, 80% click→session, cost per visitor doubles at A$2,000/month spend | CPC [FACT, third-party rockingweb.com.au 2026-05-14]; others [HYP] |
| Visitor→payer | A: 0.8% / 1.5% / 2.5%; B: 0.6% / 1.2% / 2.0% (cons/base/opt) | [HYP]. 1.5% is the brief's *decision threshold*, not a benchmark. B set lower because its price is higher |
| Year-1 retention (annual plan) | A: 28% / 36% / 45%; B: 30% / 40% / 55%; year-2 further 60 / 70 / 75% | [HYP]; the A range follows RevenueCat SOSA 2026 (about 28% after 1 year, mobile subscriptions, secondary) from Mission 001; B has no benchmark |
| GST | PJ unregistered: price = revenue. Once trailing-12-month receipts ≥ A$75,000 the model removes 1/11 | [FACT] ATO threshold. Simplified: ATO also tests *projected* turnover and counts **all** PJ businesses |
| Revenue ceiling | Eligible pool × max share ever paying (0.5% / 1% / 2%). Pools: A ≈ 9.9M (47% of ~21M adults resold; adults figure approximate/unverified), B ≈ 2.0M (active+pro ≈ 20% of resellers; Mission 001 chart reading) | pools [EST]; shares [HYP] |
| Channels | Community (finite pool, depletes), SEO (ramp then cap), paid, referral (visitors per active payer). A community pool 150k, B 60k | [HYP] placeholders; all would be replaced by experiment data |

## 2. Unit economics (per payer)
| Offer | Price | Stripe fee | Expected refund loss (5%) | Dispute cost | **Net per payer** | Break-even visitor→payer conversion for paid ads* | Paid CAC at 1.5% conversion |
|---|---|---|---|---|---|---|---|
| A early access | A$19 | A$0.63 (3.3%) | A$0.95 | A$0.07 | **A$17.34** | 10.6% | A$122 |
| B early access | A$29 | A$0.81 (2.8%) | A$1.45 | A$0.07 | **A$26.67** | 6.9% | A$122 |
| A annual (post-validation) | A$39 | A$0.98 | A$1.95 | A$0.07 | **A$36.00** | 5.1% | A$122 |
| B annual (post-validation) | A$99 | A$2.03 | A$4.95 | A$0.07 | **A$91.95** | 2.0% | A$122 |
*Break-even conversion = paid cost per visitor (A$1.84) ÷ net per payer. **A one-time A$19–29 offer cannot pay back paid acquisition at plausible conversion**; the A$150 ad budget is a learning cost.* Gross margin per payer is above 95% before refunds (cost of goods is hosting plus fees).

Support time: about 0.08 hours per payer-year at the assumed rate; time-adjusted net per payer is A$14.01 (A), A$23.34 (B) for early access.

## 3. Scenario results (36 months)
| Scenario | Active payers M36 | ARR M36 | Year-3 revenue (cash) | Gross margin Y3 | Contribution Y3 (after ads, domain; before PJ's time and income tax) | Monthly contribution M36 | LTV (3-yr net per payer) | First month ARR ≥ A$10k |
|---|---|---|---|---|---|---|---|---|
| A conservative | 67 | A$2.6k | A$2.6k | 74% | A$1.9k | A$205 | A$53 | never |
| A base | 427 | A$16.6k | A$16.6k | 90% | A$11.3k | A$1,233 | A$59 | 26 |
| A optimistic | 1,873 | A$73.0k | A$73.0k | 92% | A$55.3k | A$5,998 | A$66 | 12 |
| B conservative | 38 | A$3.7k | A$3.7k | 81% | A$3.0k | A$314 | A$138 | never |
| B base | 242 | A$24.0k | A$24.0k | 92% | A$18.4k | A$1,950 | A$158 | 21 |
| B optimistic | 1,102 | A$109.1k | A$101.9k | 94% | A$83.2k | A$8,635 | A$185 | 10 (≥A$100k at month 35) |

- **LTV is per payer over at most 3 years and is capped; it is not a perpetuity.** Paid CAC in the base case is about A$141 (A) and A$176 (B) in month 36; LTV:CAC for paid traffic ≈ 0.4 (A) and 0.9 (B) in base, 0.6 and 1.3 in the optimistic case. **Paid acquisition does not pay back in either concept except optimistic B.** Positive contribution comes from modelled unpaid traffic (SEO and communities), which costs PJ time that the model does not price.
- The target of about A$5k/month profit (from the brief context) needs contribution ≥ A$5k/month **before** income tax and PJ's time. Only the optimistic cases reach it (B in month 24, A in month 33). Base cases peak around A$1.2k–2.0k/month at month 36.
- Contribution margin is high (68–82%) because there are no store fees and few variable costs; **it says nothing about whether customers will arrive.**

## 4. Revenue potential versus acquisition capacity, and ARR milestones
Definitions: **revenue potential** = what the eligible market could pay if reached (ceiling = eligible pool × max share paying). **Acquisition capacity** = payers the modelled channels can actually deliver in 36 months after churn and saturation. They are different quantities; milestones need both.

| Target ARR | Payers needed A (A$39) | Payers needed B (A$99) | Within revenue ceiling? (base 1% of pool: A ≈ A$3.9M, B ≈ A$2.0M) | Within 36-month acquisition capacity? (base: A 427 payers, B 242) |
|---|---|---|---|---|
| **A$10,000** | 257 | 102 | Yes | **Yes in base** (A at month 26, B at month 21); not in conservative |
| **A$100,000** | 2,565 | 1,011 | Yes | **No in base** (needs 6.0× A / 4.2× B the modelled capacity); only B optimistic reaches it (month 35) |
| **A$1 million** | 25,642 | 10,102 | Yes only at ≥0.26% (A) / ≥0.5% (B) of eligible people paying, which exceeds anything the experiment can evidence | **No** (60× A / 42× B base capacity; 14× / 9× even optimistic) |
| **A$5 million** | 128,206 | 50,506 | **No in base** (above the 1% ceiling for both; inside the optimistic 2% ceiling for A only, B still above it) | **No** (300× / 209× base capacity) |

**Reading the table**
- **A$10k ARR is plausible in base for both**, if the hypothesised SEO and conversion rates hold. It is a small number: 257 A buyers or 102 B buyers.
- **A$100k is a stretch**, reached only in optimistic B and requires ≈1,000 paying resellers at A$99, about half a percent of the estimated eligible pool, plus retention above 50%.
- **A$1M and A$5M are not credible from this product and these channels.** Revenue potential exists on paper (the market is large) but acquisition capacity is the binding constraint: the modelled community channels deplete (about 30–67% of the reachable pool is reached within 36 months and its monthly yield falls every month), and 79–92% of modelled visitors come from SEO, the **least verified** assumption. Reaching A$1M would require new, unproven channels (partnerships, B2B, more categories) not in this experiment.
- A$5M exceeds the base-case revenue ceiling for both concepts at these prices.
- **Short-term conversion must not be extrapolated** (brief rule): the one-time test measures first-purchase intent only; there is no retention evidence from a one-time purchase, and churn on a later subscription is unknown.

## 5. Sensitivity (base scenario, month-36 ARR)
| Case | A ARR | B ARR |
|---|---|---|
| Base | A$16.6k | A$24.0k |
| SEO volume ×0.5 | A$9.4k | A$14.0k |
| Visitor→payer ×0.5 | A$8.3k | A$11.9k |
| Visitor→payer ×1.5 | A$25.0k | A$36.0k |
| Year-1 retention ×0.7 | A$15.5k | A$22.2k |
| No paid ads | A$15.1k | A$20.7k |
| Community channel = 0 (rules block posting) | A$16.0k | A$23.2k |
| Price (A: A$29 / A$59; B: A$79 / A$149) | A$12.4k / A$25.2k | A$19.1k / A$36.1k |

**Findings:** (1) conversion and SEO volume dominate outcomes: halving either roughly halves ARR; (2) community rules blocking posts barely changes the *model* only because the model leans on SEO, which is itself a hypothesis; (3) price matters as much as conversion, but a higher price will lower conversion in practice and the model does not link them.

## 6. What the experiment will replace
Replace with real measurements: visitor→registration and →payment rates (with Wilson intervals), channel yield and cost, refund rate, support minutes, and (later) subscription retention. Until then, treat all A-vs-B differences in this file as artefacts of my placeholder inputs (B has a higher price; A has a larger eligible pool).

## 7. Known simplifications
No income tax or PJ labour cost; cash-basis revenue with annual prepayment; GST threshold uses trailing-12-month receipts (ATO also uses projected turnover and counts all businesses); the two concepts use the same cost structure and the same channel logic; no seasonality; Stripe Billing fees for subscriptions not included (not verified); FX and international buyers simplified.

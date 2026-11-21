# Mission 001 review (for Mission 002)

Prepared 2026-11-21 (AEST). Labels: **[FACT]** = verified from a cited source; **[EST]** = estimate derived from a cited figure; **[HYP]** = hypothesis or judgement, not evidence. Raw sources: `/workspace/second-hand-ledger/sources.md`, `competitors.md`, `research-notes.md`.

## 0. The one material thing Mission 001 missed

**eBay Australia removed seller transaction fees for casual sellers on 12 May 2026.** I did not include this in Mission 001. It directly affects Concept B.

- [FACT] "From 12 May, we've removed transaction fees"; free to sell up to A$25,000 in a rolling 12 months (incl. tax and shipping), domestic buyers only. Previously casual sellers "typically pay 13.4% transaction fee + $0.33 per order fee". Over A$25k a seller is moved to Pro Starter, where "standard transaction fees apply" (a third-party summary puts the Pro Starter default final value fee at 13.4%). Source: https://pages.ebay.com.au/free-selling-is-coming/ (fetched 2026-11-21); https://ecomli.com/blog/ebay-seller-fees-australia (third-party, 2026).
- [FACT] Non-Pro sellers now get a prepaid Australia Post label (User Agreement change effective 11 Nov 2026), and the *buyer* pays a Buyer Protection fee (A$0.30 + 8% to A$20 + 6% A$20–500 + 4% A$500–5,000, GST-inclusive), which does not reduce the seller payout. Optional extras (Promoted Listings etc.) still cost money. Source: same eBay page; https://community.ebay.com.au/forum/news-updates-44/ .
- **Effect on B [EST/HYP]:** The eBay/Deloitte tiers I used in Mission 001 (casual A$880/yr, active A$2,990/yr, pro A$41,740/yr) mean casual and active sellers are far below A$25k and now pay roughly **no eBay transaction fee**. "Calculate selling fees" is therefore much less valuable to them on eBay. Value shifts to: purchase cost and COGS, postage and repair costs, multi-platform (Facebook Marketplace, Gumtree) comparison, slow-stock tracking, and record-keeping. The sellers who still pay fees (over A$25k) are the ~4% "pro" tier [EST: chart reading], who are also the best served by existing tools (Vendoo, List Perfectly; secondary pricing US$14.99/mo and from US$99/mo).
- **Effect on A:** none direct. It slightly strengthens A's "resale value" angle (more households listing items) but that is [HYP].
- **Action:** the B calculator must not hard-code a 13.4% eBay fee. Offer presets: eBay free selling (0% transaction fee; buyer pays Buyer Protection), eBay Pro (user-entered %), Facebook Marketplace, Gumtree, "other / custom". Show what is included. Note this is a reason B's score in Mission 001 was probably too high; treat the B-over-A lean as a prior to be tested, not a conclusion.

## 1. Main competitive findings (carried forward, App Store checks 21 Nov 2026)

| Group | Findings [FACT unless noted] | Reliability |
|---|---|---|
| Cost-per-use / ownership apps | At least 13 launched Feb 2025–Oct 2026; 12 have zero Australian ratings. CostCurve 0 ratings (GBP 3.99/mo or 29.99/yr); Worth It 2 US ratings (US$0.99 / 5.99 / 9.99 lifetime); Tagworth no ratings; HomeTally 1 rating; Wornio US$29.99/yr or 3.99/wk. | App Store pages (H) |
| Established adjacent apps | What is it Worth? 308 ratings (US$4.99/mo, 29.99/yr); Under My Roof 544 ratings (~US$34.99/yr); Itemtopia 170; Sortly 9,590. Encircle consumer app ended 17 Dec 2025 (competitor blog, M-L). | M–H |
| Reseller tools | Vendoo ≈ US$14.99/mo; List Perfectly Pro Plus from US$99/mo (secondary sources). Mostly cross-listing, US-centric. AU-specific profit tracker gap is **untested [HYP]**. | M-L |
| Market | eBay/Deloitte (eBay-commissioned, Nov 2026): 216M items resold, A$30.3B gross income, 47% of adults resold in 12 months, A$26.6B unused goods; 24% weigh resale value when buying; 11% photograph at purchase; 25% say marketplace tools save 10–30 min/listing. | M (commissioned) |

## 2. Strongest differentiation for each concept (fair comparison)

Both are scored on what *might* be true, not on Mission 001's scores (which were my judgement).

### Concept A — Ownership Intelligence (A$19 one-time early access)
**Strongest differentiation [HYP]:**
1. *Gross vs net cost-per-use "if sold today"* with an explicit keep / repair / sell verdict. Many competitors show cost per use but few show resale-adjusted figures [from app descriptions; not exhaustively verified].
2. *Australian framing and local-first privacy:* A$ pricing, no account needed to calculate, deletion built in. 12 of 13 clones have no AU ratings, so no one has local trust yet.
3. *Wide audience, low acquisition friction:* the calculator is useful to anyone considering a purchase or a clear-out (surf gear, bikes, cameras, tools), which suits search/SEO.

**Weaknesses (equal weight):** a commodity category (13+ clones in 21 months); price anchors are low (Worth It lifetime US$9.99; many at US$29.99/yr), so A$19 one-time may sit above the market for a pure tracker; no natural recurring habit (people log items once); resale value must be user-entered because no legal automated source exists (see §5); only 11% photograph at purchase, a sign that item logging is a chore; WTP unproven.

**What would falsify A:** calculator start <35% or registrations <8% with n≥150; median items saved ≤1; no one returns at 7 days; zero payment intent despite clear offer.

### Concept B — Reseller Profit Intelligence (A$29 one-time early access)
**Strongest differentiation [HYP]:**
1. *Real profit after all costs across Australian platforms,* including Facebook Marketplace and Gumtree where there is no built-in fee reporting. (After 12 May 2026, eBay itself shows zero transaction fee for casual sellers, so the value is in total cost, not eBay fees.)
2. *A clear job-to-be-done with money attached:* resellers can see profit per flip and slow-moving stock; ties to dollars earned, which usually supports a higher price than a lifestyle tracker.
3. *Export for records* (CSV) for ATO record-keeping, without giving tax advice.

**Weaknesses (equal weight):** the fee calculation (the most obvious feature) is now largely moot for casual eBay sellers (§0); sellers who need more already use spreadsheets or established tools; the high-volume sellers who pay fees are only ~4% [EST] and are the hardest to win from existing tools; seller communities ban self-promotion (see `acquisition-plan.md`); needs manual data entry (no marketplace import allowed, §5); tax/GST questions create advice risk; smaller audience than A.

**What would falsify B:** same thresholds as A; additionally, a questionnaire showing sellers already track profit in a spreadsheet and would not switch.

### Fairness rule
Both concepts use identical thresholds, funnel stages, traffic targets and the same decision rules (see `experiment-spec.md`). Prices differ by design (A$19 vs A$29), so payment comparisons must be reported per concept with intervals, not as a "winner" unless the interval separation rule is met.

## 3. Review of Mission 001 financial assumptions

| Assumption in Mission 001 model | Status | Issue | Mission 002 treatment |
|---|---|---|---|
| Subscription A$39.99/yr consumer app | [HYP] anchored on competitors US$29.99/yr | Mission 002 tests **one-time** A$19/A$29, not subscriptions | New model separates early-access one-time economics from a *post-validation* subscription [HYP] |
| Retention (about 28% at 1 year; D30 5–7%) from RevenueCat SOSA 2026 | [FACT] (secondary) for mobile subscriptions | Does not map to one-time web purchases or to a calculator product | Used only as a range for the post-validation model; flagged |
| Freemium conversion ~2%, hard paywall ~11% | [FACT] benchmarks | Mobile-app benchmarks, not web calculators | Model uses 0.6–2.5% visitor→payer [HYP]; 1.5% is a **decision threshold**, not a benchmark |
| Paid install cost A$3, CPI | **Unsourced** | Mission 002 uses web visitors, not installs | Replaced by Meta AU average CPC A$1.47 (rockingweb.com.au, 2026-05-14, third-party) and a landing factor [HYP] |
| Store fees 15% + RevenueCat 1% | [FACT] for app stores | Mission 002 sells on the web via Stripe | Replaced by Stripe AU 1.65% + A$0.30 (domestic), verified |
| ~2.06M active+pro resellers | [EST] chart reading | Tier shares (80/16/4) are my reading | Kept as eligible pool [EST] with ranges |
| B2B ACVs (e.g. A$6k) | **Unsourced** | Not part of Mission 002 | Not used |
| Base month-36 ARR ≈ A$26.4k; optimistic ≈ A$166k | model output | Driven by hypotheses | See `financial-model-summary.md` for the re-run |

## 4. Unsupported or weak claims in my own Mission 001 report

1. Segment and feature scores are **my judgement**, not measured. Recommending B over A rested on these.
2. The reseller split (80/16/4%) is my reading of a chart, not a published number.
3. Paid-install cost (A$3) and CPI figures have no source.
4. "AU reseller tool gap" is a hypothesis; I did not test AU alternatives exhaustively.
5. ~2.06M active+pro estimate is derived, not published.
6. Encircle shutdown date is from a competitor blog, not the company.
7. eBay Marketplace Insights restrictions were cited from a vendor-authored post (dev.to, 21 Oct 2026); the official eBay licence page is the better source.
8. I did not find the Gumtree consumer report I expected; the Gumtree numbers I have are from an ASX filing (29 Aug 2025) only.
9. Retention benchmarks come from subscription apps while Mission 002 tests one-time purchases.
10. **I did not account for eBay AU's free selling change (§0).**
11. Hypothesis customer ACVs were unsourced.

## 5. Marketplace API and data restrictions

| Source | Restriction | Evidence | Consequence |
|---|---|---|---|
| eBay Browse API | Active listings only; 5,000 calls/day free tier [FACT, M] | developer.ebay.com | Cannot give sold prices |
| eBay findCompletedItems | Retired 5 Feb 2025 [FACT, M-L] | dev.to 21 Oct 2026 (vendor) | No sold-price data |
| eBay Marketplace Insights | Approved partners only [FACT, M-L] | same | Not available to us |
| eBay scraping / AI buy-for-me | Prohibited; User Agreement bans AI "buy-for-me" agents since Feb 2026 [FACT, M] | developer.ebay.com/join/api-license-agreement; valueaddedresource.net 21 Jan 2026 | No scraping, no agent actions |
| Facebook Marketplace | No API; Meta Automated Data Collection Terms ban automated collection (eff. 7 Oct 2024) [FACT, H] | facebook.com/apps/site_scraping_tos_terms.php | Manual entry only |
| Gumtree | Terms prohibit automated access [FACT, lower reliability] | Gumtree terms | Manual entry only |

**Design rule (also in the brief): no scraping of any marketplace. Resale values are user-entered and labelled "your estimate, not a market valuation".**

## 6. Privacy and regulatory risks

| Risk | Detail | Mitigation |
|---|---|---|
| Privacy Act small-business exemption | [FACT, M] businesses with turnover ≤ A$3M are generally exempt from the Australian Privacy Principles (4it.com.au, Sept 2026). PJ is a sole trader under this. **Exemption has exceptions** (e.g. trading in personal information); get advice if unsure | Publish a short honest privacy notice anyway; collect only email and item data; do not trade data |
| Statutory privacy tort | [FACT, M] in force from 10 Jun 2025 (serious invasions of privacy) | Don't collect precise locations, photos of homes, or receipts in the MVP |
| Automated decision-making transparency | [FACT, M] from 10 Dec 2026 for APP entities (Allens, Jun 2026) | Our "keep / repair / sell" is a transparent formula on user inputs, not ADM; state the formula |
| Spam Act 2003 | [General knowledge, not fetched this session; verify] commercial email needs consent, sender identification and a working unsubscribe | Double opt-in not required but record consent; unsubscribe link; no purchased lists |
| Misleading conduct (ACL s18) | [General knowledge; verify] no fake scarcity, fake testimonials, or implying the product exists before it does | Offer copy in `payment-flow.md` states exactly what is delivered and when |
| Tracking | Cookie banners are not a general AU requirement but privacy-conscious analytics is in the brief | Cookieless analytics; no Meta pixel; hashed random IDs |
| User data deletion | Brief requires a clear delete route | One-click delete in the saved-items page; email deletion on request |
| Tax advice | B touches GST/ATO | Calculator states if GST is included or excluded; copy says "not tax advice" |

## 7. Minimum functionality needed to test demand

Matches brief section 4; the coding agent builds it. This list is the minimum, in priority order.

**Both concepts**
1. Working calculator with validated inputs and tested formulas.
2. Save results without friction (local storage first), then email registration to keep entries across devices and to enable the 7-day return.
3. Returning user can see saved items; a user can delete everything.
4. Separate URLs and event streams for A and B; event de-duplication.
5. An honest paid-interest step (pricing view → "Join early access list": no payment taken until approved).
6. Privacy notice.

**Concept A:** item name, purchase price/date, ownership expenses, uses, user-entered resale value → gross cost per use, net cost per use if sold today, transparent keep / repair / sell rule.

**Concept B:** item name, purchase cost, sale price, platform fee (presets, see §0), shipping, repair, other → gross profit, net profit, margin, ROI, break-even sale price; states GST included/excluded; CSV export.

**Not needed:** AI image recognition, native apps, automated listing, marketplace integrations, scraping.

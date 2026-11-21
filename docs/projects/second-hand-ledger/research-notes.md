# Second Hand Ledger - research notes (first pass, 21 Nov 2026, AEST)
No prior SHL notes existed in /workspace or /home/box (rg -il 'second hand ledger' returned nothing). Related prior work: /workspace/thataibloke/proposals/subscription-apps-plan-2026-11-19.md (AI-tool cost-per-use prototype idea) - same cost-per-use mechanic.

## Verdict (first pass): PIVOT
Consumer cost-per-use / home-inventory subscription app = crowded, low price anchors (US$6-35/yr), near-zero traction for 2025-26 entrants, math can't reach A$1M+ ARR via AU consumers. Money is where resale is a revenue event (sellers) or where a business pays (B2B). Reposition as ledger for people who SELL (part-time resellers) + keep/sell/repair for high-value gear; validate in 30 days <= A$250.

## Key verified facts (see sources.md for URLs/dates)
- eBay/Deloitte State of Australian Resale (Nov 2026; commissioned by eBay): 216M items resold, A$30.3B gross income; 47% of adults resold in 12m; A$26.6B unused goods in reseller households (avg ~A$2,900); casual A$880/yr, active A$2,990, pro A$41,740 (my reading of chart: 80% casual / 16% active / 4% pro).
- Same report: 65% of resellers changed how they buy/use/care because they may resell; 43% take better care; 24% think about resale value when buying; 29% keep packaging; 11% photograph items at purchase; 25% say marketplace tools save 10-30 min/listing.
- Gumtree Australia Markets (ASX:GUM) FY25: GMV ~A$30B, revenue A$74.4M (-8%), EBITDA continuing A$6.0M.
- RevenueCat SOSA 2026 (115k apps, US$16B): freemium day-35 download-to-paid ~2% (hard paywall 11%); 1-yr retained subs ~28% freemium, 36% low-priced; 17% of new apps hit US$1k MRR in 2 yrs, 4.6% hit US$10k MRR; month-12 median-ish revenue US$72/mo, top quartile >US$429, top 10% >US$2.5k; realised LTV/payer yr1 NA US$32.
- Median D30 retention 5-7% (Adjust-derived, secondary roundups).
- App Store review RSS (US storefront, pulled 21 Nov 2026): Under My Roof complaints dominated by subscription aversion (wants one-time US$5-10), 10-item free cap; Itemtopia complaints: paywall before first item, performance with 3,000+ items, AI addition slowed app, 3,000-item premium cap; What is it Worth: missing market values, data issues.
- Encircle ended its free consumer home-inventory app 17 Dec 2025 (per Itemlist citing Encircle help centre; not yet verified at primary source) and sells restoration software to contractors.
- eBay: findCompletedItems retired 5 Feb 2025; Browse API active listings only; Marketplace Insights (sold ~90 days) limited release / approved partners only (dev.to 21 Oct 2026, medium reliability). eBay User Agreement/robots ban scraping and (Feb 2026) LLM buy-for-me agents. Meta Automated Data Collection Terms (eff. 7 Oct 2024) ban automated collection w/o permission; no official Marketplace API.
- AU Privacy Act: small business exemption (<=A$3M turnover) still in place Sept 2026; ADM transparency (APP 1.7-1.9) from 10 Dec 2026; statutory privacy tort from 10 Jun 2025.

## UNKNOWN (critical, need tests)
1. Real downloads/revenue of any competitor (ratings are a lagging proxy; AppMagic gated).
2. Whether resale advice increases proceeds or just informs.
3. Whether auto-capture improves retention.
4. AU consumer WTP for ownership analytics specifically.
5. Legality/ToS-safe source of AU sold comps at scale.
6. Gumtree Second Hand Economy Report (not found in this pass).

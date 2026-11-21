# Proposed payment flow: Stripe Payment Links (A$19 Concept A, A$29 Concept B)

Prepared 2026-11-21 (AEST). **Status: design only. Payments stay disabled. No Stripe account was created or contacted.** Labels: [FACT] verified from the cited page on the access date; [SECONDARY] third-party; [HYP] proposal for PJ to approve; [VERIFY] general knowledge not checked this session. This is not legal or tax advice; PJ should confirm with an accountant or lawyer before collecting money.

## 1. Rule from the brief
"Do not collect payments until a real deliverable is available and I have approved the offer." No misleading scarcity, no fake testimonials, no pretending an unfinished product is available. Completed purchases are recorded separately from pricing clicks and interest.

## 2. States (what the site does)
| State | Button on pricing section | Money moves? | Counts as |
|---|---|---|---|
| **S0 (default, pre-approval)** | "Join the early-access list" (email only). Text: "Paid early access is not open yet. No payment is taken." | No | `paid_offer_accepted` (interest only) |
| **S1 (test mode)** | Test Payment Link in Stripe test mode, QA only, behind a `?qa=1` flag | No real money | not counted (tagged `internal`) |
| **S2 (live, after PJ approval and §8 checklist)** | "Buy early access A$19 / A$29" → Stripe Payment Link | Yes | `payment_completed` after Stripe webhook |

The code reads the Payment Link URL from an environment variable (`PAYMENT_LINK_A`, `PAYMENT_LINK_B`). If unset, the site stays in S0 by construction.

## 3. Mechanics (Stripe Payment Links)
- Payment Links are included at no extra charge on standard pricing [FACT: https://stripe.com/en-au/pricing, 2026-11-21]. One link per concept, one fixed AUD price, quantity 1.
- Collect customer email at checkout; send email receipts [FACT: https://docs.stripe.com/payment-links/post-payment]. For one-time payments Stripe uses a guest customer.
- After completion, redirect to the site's confirmation page with `{CHECKOUT_SESSION_ID}`; UTM parameters on the link are passed to the redirect, so ad/community source can be attributed [FACT: same doc].
- The `checkout.session.completed` webhook is the source of truth for fulfilment and reconciliation [FACT: same doc]. The site marks that email as an early-access buyer (never trust the redirect alone).
- Optional cap: "Limit the number of payments" deactivates the link after N completed sessions and shows a custom message [FACT: https://docs.stripe.com/payment-links/customize]. **Only use a cap if it reflects a real limit** (e.g. support capacity) and say so truthfully; do not use it for pressure.
- Do not enable bank debits or vouchers in S2 unless needed: they confirm in 2–14 days [FACT: post-payment doc].
- Dashboard metrics (views, sales, revenue) can lag up to 18 hours; do not use them for the experiment's headline numbers. Use the webhook table [FACT: same doc].

## 4. What the buyer receives, when, and limits (proposed offer terms for PJ to approve)
Edit before use: the deliverable must actually exist before S2.

**Common terms [HYP]**
- **Product:** access to the early-access web version of the concept (calculator, saved ledger, export), as it exists on the day of purchase, **plus improvements shipped during the access period**.
- **When:** access is switched on automatically within minutes of payment (webhook) and confirmed by email; if it fails, PJ fixes it within 2 business days [HYP, PJ must be able to meet this].
- **Access period (decision for PJ):** *Option 1 (recommended):* 12 months from purchase, no renewal, no subscription. *Option 2:* "founding access" for as long as the service operates, with 30 days' notice and a pro-rata refund if it closes. Option 1 is clearer and limits an open-ended obligation; "lifetime" must not be promised without a definition.
- **Price:** one-time A$19 (A) / A$29 (B), GST not charged because PJ is not GST registered (see §7). Experimental price, may change for future buyers.
- **Not included:** mobile apps, marketplace integrations or automatic price data (not built), tax or financial advice, support beyond email reply within 2 business days [HYP].
- **Data:** user-entered values only; resale values are the user's own estimates, not market valuations (A). Calculations are only as accurate as what is entered; GST included/excluded is shown (B).
- **Refund:** full refund within 30 days of purchase on request, no questions [HYP, more generous than the law requires; reduces disputes]. The statutory rights below are not limited.
- **Statutory rights wording:** "Our services come with guarantees that cannot be excluded under the Australian Consumer Law." [see §6]

**Buyer-facing copy (draft)**
- *Concept A, A$19:* "Early access to the Ownership Intelligence web app: track what you own, see gross and net cost per use, and a transparent keep / repair / sell guide using your own numbers. You get access immediately after payment (email confirmation). Early version: some features are still basic, and resale values are your own estimates, not market valuations. One payment of A$19, no subscription. Access runs for 12 months from purchase. Full refund within 30 days if it isn't useful."
- *Concept B, A$29:* "Early access to the Reseller Profit web app: record purchase cost, sale price, fees, postage and repairs and see net profit, margin, ROI and break-even price, with CSV export. You get access immediately after payment. Early version; no marketplace imports; not tax advice; GST is shown as included or excluded. One payment of A$29, no subscription. Access runs for 12 months from purchase. Full refund within 30 days."

## 5. Stripe Australia fees (verified)
**Source: https://stripe.com/en-au/pricing, fetched 2026-11-21 (standard pricing).**
- **Domestic cards: 1.65% + A$0.30.** **International cards: 3.5% + A$0.30** ("lower pricing from 1 Apr 2027" appears on the page, rate not stated in the text I read). No setup or monthly fees. Payment Links included on standard pricing.
- **Refunds:** no fee for card refunds; "the payment processing… fees from the original transaction are not returned" [FACT, pricing FAQ].
- **Disputes:** A$25 "dispute received" fee each; A$25 fee if countered (returned if won) [FACT].

| Offer | Domestic fee | Net to PJ (before refunds) | International fee | Net |
|---|---|---|---|---|
| A$19 (A) | A$0.61 (3.2%) | A$18.39 | A$0.97 (5.1%) | A$18.04 |
| A$29 (B) | A$0.78 (2.7%) | A$28.22 | A$1.32 (4.5%) | A$27.69 |

Whether GST applies to Stripe's fees is not stated for card fees on that page (other lines say "Fees include GST" for some methods); confirm in the Stripe Dashboard [UNVERIFIED]. Payout timing and Stripe Billing (for any later subscription) pricing were not verified.

## 6. Australian consumer law notes [not legal advice]
- ACCC: consumer guarantees "are automatic and can't be taken away"; a business can't take them away by "displaying a 'no refunds' sign, or otherwise saying that refunds are not available at all, or not available at all after a certain number of days" and "it is against the law for businesses to mislead consumers about their rights in these ways" [FACT: https://www.accc.gov.au/business/selling-products-and-services/consumer-rights-and-guarantees]. The ACCC page covers goods and services; whether a given digital product is a good or service, and which remedy applies, depends on the facts [VERIFY with a lawyer]. Secondary guidance says "no refunds on digital products" policies cannot override guarantees [SECONDARY: fair-go.app, sprintlaw.com.au, 2026].
- **Practical rules for the offer:** state what is delivered and when; do not claim features that do not exist; no "limited spots" unless true; no "no refunds" statement; keep the 30-day refund and add the statutory-rights sentence; deliver as described or refund.
- Misleading or deceptive conduct (Australian Consumer Law s18) and unfair contract terms rules apply to standard-form consumer contracts [VERIFY]; keep terms short and plain.
- **If later turned into a subscription:** a secondary source says new ACL subscription disclosure rules start 1 July 2027 [SECONDARY: subscriptionplaybook.com/au/australian-consumer-law, 2026; VERIFY]; not relevant to the one-time early-access offer.
- **Spam Act 2003** for any payment-related marketing email: consent, sender identity, unsubscribe [VERIFY].

## 7. Sole trader and GST notes (PJ is not GST registered)
- **GST threshold:** you must register when GST turnover (gross income from **all** businesses, minus GST) is A$75,000 or more, measured on the current month plus previous 11 months, **or when projected** turnover for the current month plus next 11 months is likely to reach A$75,000. Once required, register within 21 days; if you don't, you may owe GST on sales since the date you were required to register, even if you didn't charge it [FACT: https://www.ato.gov.au/businesses-and-organisations/gst-excise-and-indirect-taxes/gst/registering-for-gst, last updated 14 Sept 2026; also business.gov.au].
- **Implication:** this experiment (at most a few hundred dollars) is far below the threshold, **but PJ's other businesses count toward the same A$75k test**. He should check his combined GST turnover with his accountant.
- While unregistered: **do not charge or show GST**; the A$19/A$29 price is the full price. Do not call receipts "tax invoices". If registered later, GST becomes 1/11 of the GST-inclusive price (A$19 → A$1.73; A$29 → A$2.64) unless the price is raised [calculation].
- Needs: an ABN (needed for the Stripe Australia account and for GST registration) [FACT: ATO page says an ABN is needed before registering]. Income is assessable income of the sole trader; keep Stripe payout and fee records. I have not verified Stripe's onboarding requirements; PJ completes them personally [UNVERIFIED].
- Income tax and deductibility (hosting, domain, ads) are outside this experiment's scope; the Mission 001 tax function was simplified. Ask an accountant.

## 8. Preconditions before S2 (all must be true; PJ approves each)
1. The deliverable (§4) is built, deployed, and QA'd, and a test buyer can reach it.
2. PJ has approved the exact offer text, price, access period, refund policy and privacy notice.
3. PJ created and verified his own Stripe account (ABN, bank, identity) and created the Payment Links (or approved creation).
4. Webhook endpoint working in test mode; reconciliation test passes.
5. Refund process tested (test mode) and PJ knows how to refund (Dashboard: Payments → ⋯ → Refund payment; typically 5–10 business days to reach the buyer [FACT: post-payment doc]).
6. Support email set up and monitored.
7. PJ has checked Stripe's restricted-business/pre-sale rules and is comfortable the offer is compliant [UNVERIFIED; not checked].
8. Marketing copy matches the offer exactly (no hype beyond what exists).

## 9. Records and events
`payment_completed` must come only from the Stripe webhook; pricing clicks and list signups are stored separately (`paid_offer_accepted`). Store: Stripe session ID, amount, currency, fee, UTM, concept, email, timestamp, refund status. Dashboard revenue is shown gross and net of Stripe fee and refunds.

## 10. Risks
- Few buyers expected (see `experiment-spec.md` §5); a single refund or dispute (A$25 fee) is material relative to A$19–29 sales.
- "Early access" pricing may anchor future price expectations.
- If the deliverable slips, S2 must not be switched on.

# Published card rates verified 20 Nov 2026 (Australia/Brisbane)

Read straight from each provider's own page on 20 Nov 2026. Nothing taken from comparison sites.

| Provider / plan | In person | Online | Monthly | Key notes | Official source |
|---|---|---|---|---|---|
| ANZ Worldline, EFTPOS machines | 0.95% (domestic Visa, Mastercard, eftpos) | 0.95% + 15c | $25 terminal rental | Overseas Visa/MC 2.80%. GST not stated. | https://anzworldline.com.au/en/home/pricing |
| CommBank, Smart (Single Rate Per Transaction) | 0.99% in-store | Not published on page | $29.50 rental | Includes GST (CommBank newsroom 31 Aug 2026). Amex/JCB if approved. Cut from 1.10% on 1 Oct 2026. | https://www.commbank.com.au/business/payments/eftpos-terminals/fees.html |
| CommBank, Smart Mini | 0.99% in-store | Not published on page | $0 ($59 reader outright) | Online apply for under $1m/yr card sales. | https://www.commbank.com.au/business/payments/eftpos-terminals/smart-mini.html |
| NAB, EFTPOS Simple Pricing | 1.05% (Visa, MC, eftpos, UnionPay) | Not checked on NAB's own page | $25 rental, $0 setup | GST not stated. Negotiated pricing available. | https://www.nab.com.au/business/payments-and-merchants/accepting-in-person-payments/eftpos-terminals |
| Square, Free plan | 1.6% (all cards incl. Amex) | 2.2% (online, MOTO) | $0 | Pre-30 May 2024 sellers may be on 1.9% for some devices. | https://squareup.com/au/en/pricing |
| Stripe, Standard / Terminal | 1.65% + A$0.10 (Terminal, domestic) | 1.65% + A$0.30 (domestic) | $0 | International 3.5% + fixed fee. Tap to Pay +A$0.15/auth. | https://stripe.com/au/pricing , https://stripe.com/au/terminal |
| Westpac, flat transaction rate | 0.79% EFTPOS machines (eftpos, MC, Visa, UnionPay; not Amex/JCB) | OnlinePay 1.25% | From $24.75 (EFTPOS Now) | GST inclusive. Only if under 25% overseas-card transactions. EFTPOS Air app 1.25%, $0 terminal fee. | https://www.westpac.com.au/business-banking/merchants-and-payments/eftpos/eftpos-fees/ , https://www.westpac.com.au/business-banking/merchant-services/ |
| Zeller, standard | 1.4% incl. GST, all cards incl. Amex | Invoices 1.7% + 25c; virtual terminal 1.75% + 25c | $0 | Terminal $99 on sale ($199 normal). POS integrated 1.2%. | https://www.myzeller.com/pricing |
| Tyro, Pro Touch or Pro Key (standard) | 1.3% | Not published on this page | $29 rental | Custom quote if over $20k/month. Page lists Visa, Mastercard, eftpos, Amex and JCB as accepted. GST not clearly marked on the standard figures. | https://www.tyro.com/payments/in-person/eftpos/ |
| Tyro, Pro Lite (standard) | 1.3% | Not published on this page | $19 rental | Same 1.3% standard fee as Pro, lower rental. Custom quote if over $20k/month. GST not clearly marked on the standard figures. | https://www.tyro.com/payments/in-person/eftpos/ |

## Tyro verification notes (20 Nov 2026)
- curl with a normal browser user agent, two attempts: https://www.tyro.com/merchant-payment-costs/ and https://www.tyro.com/pricing/ both returned only an Incapsula challenge page (HTTP 200, 212 bytes). Stopped after two curl attempts.
- WebFetch: https://www.tyro.com/merchant-payment-costs/ returned no usable content. https://www.tyro.com/payments/in-person/eftpos/ loaded and is the official source used above.
- Official help centre https://help.tyro.com/s/ loaded, but article bodies are JavaScript-only, so no rates were taken from there. No official pricing PDF with these figures was used.
- Tyro online / Payment Links and the BYO app rate were not copied, because they were not on the official page I successfully fetched today. Those channels show as "Check quote".
- A time-limited intro offer appeared in search snippets for the same site, but it was not in the page content I fetched, so it is not in the tool.

## Still not verified
- **NAB online gateway and CommBank online rates:** not on the pages checked, shown as "Check quote".

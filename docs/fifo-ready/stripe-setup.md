# Stripe setup for Get FIFO Ready (DRAFT, nothing created)

Approved ladder (17 Oct 2026): $69 Resume Teardown, $249 FIFO Resume Rewrite ($199 founding, first 5 clients), $349 FIFO Application Kit. All AUD, one-off payments. Not GST registered, so no GST is added and Stripe Tax stays off.

Get FIFO Ready is a registered business name of Peter James Adami, ABN 37 114 585 890. Sold through the existing That AI Bloke Stripe account (PJ's decision), so account-level details are shared; see section 2A.

Checked against Stripe's Payment Links docs on 17 Oct 2026: links can be capped at a number of payments, can redirect to your own URL after payment, can accept promotion codes, and can require ticking a terms of service box.

---

## 0. Account decision (made): shared with That AI Bloke

PJ is using the **existing That AI Bloke Stripe account**. That's fine legally: both are PJ's registered business names under the same ABN, so the money goes to the same sole trader. But a lot of Stripe settings are account-wide, so set things up carefully (see section 2A).

The existing That AI Bloke links were created via the Stripe API (ops/stripe-payment-links.md, "created 16 Oct 2026 via API"). The FIFO links should be created the same way, because the per-link statement descriptor suffix is an API setting (see section 2). Whoever runs the API calls uses PJ's existing setup. No new keys needed, and nothing here has been created yet.

---

## 1. Products and prices

### Product 1: Resume Teardown
- **Product name:** Resume Teardown
- **Description (shows at checkout):** Your current resume marked up by PJ, an underground haulage worker, with plain-English notes on what to change for one realistic FIFO role, plus a ticket and licence reality check. Delivered as a PDF within 3 business days of your intake. Not a rewrite. $69 is credited in full if you upgrade to the Rewrite or Application Kit within 14 days.
- **Price:** $69.00 AUD, one-off
- **Payment link name (internal):** Teardown $69

### Product 2: FIFO Resume Rewrite
- **Product name:** FIFO Resume Rewrite
- **Description:** Your resume rewritten for one realistic FIFO pathway. Top third built for a quick skim, your real experience in site language, licences and tickets up front. Word and PDF, one round of changes. Delivered within 5 business days of your intake. No job outcome is guaranteed.
- **Prices (two prices on the one product):**
  - $249.00 AUD one-off (standard)
  - $199.00 AUD one-off, nickname "Founding" (first 5 clients only)
- **Payment link names (internal):** Rewrite $249, Rewrite Founding $199 (cap 5)

### Product 3: FIFO Application Kit
- **Product name:** FIFO Application Kit
- **Description:** Everything in the FIFO Resume Rewrite, plus a cover letter template written for your pathway, a SEEK and LinkedIn profile summary, a target list built from 10 real ads, and 6 honest interview examples drafted from your own experience. Word and PDF, one round of changes. Delivered within 7 business days of your intake. No job outcome is guaranteed.
- **Price:** $349.00 AUD, one-off
- **Optional, PJ to decide (not approved):** a founding Kit price (eg $279, capped at 5). Leave this out unless PJ says yes.

---

## 2. Statement descriptor (shared account, card payments)

How Stripe works here (checked against Stripe's statement descriptor docs, 17 Oct 2026):
- On card payments **you can't set a whole different descriptor per link**. You get an account-wide **shortened descriptor (prefix, 2-10 chars)** plus a **per-payment suffix**. Stripe joins them as `PREFIX* SUFFIX`, max 22 characters including the `*` and space.
- The suffix can be set per payment link through the API (`payment_intent_data[statement_descriptor_suffix]`). The Payment Links dashboard editor doesn't show this field, which is why these links should be made via the API like the That AI Bloke ones.
- The full descriptor has to reflect the trading name, so both prefix and suffix should be recognisable.
- Some banks show descriptors oddly or cut them short. Nothing PJ can do about that.

**Recommended:**
| Setting | Value | Shows as |
|---|---|---|
| Account shortened descriptor (prefix) | `PJ ADAMI` (8 chars, neutral, covers both brands) | |
| Suffix on all 4 FIFO links | `GETFIFOREADY` (12 chars) | `PJ ADAMI* GETFIFOREADY` (exactly 22) |
| Suffix on That AI Bloke links | `THATAIBLOKE` (11 chars) | `PJ ADAMI* THATAIBLOKE` (21) |
| Account static descriptor (non-card) | `PJ ADAMI` or leave as is | |

Watch-outs:
- **Changing the prefix changes how existing That AI Bloke charges show too.** If the existing TAIB links have no suffix, they'll just show `PJ ADAMI` until a suffix is added. Stripe's payment link update call may not let you change `payment_intent_data` on an existing link; if it doesn't, create new TAIB links with the suffix and swap them on thataibloke.com. PJ's call whether to touch TAIB at all right now.
- If PJ would rather leave the TAIB prefix alone (eg it's currently `THATAIBLOKE`, which is 11 chars and too long for a prefix anyway, so Stripe trims it to 10), FIFO charges would show something like `THATAIBLOK* FIFO READY`. That's confusing for a FIFO customer and a dispute risk. That's why the neutral `PJ ADAMI` prefix is recommended.
- Alternative prefix if PJ doesn't want his name on statements: `GFR TAIB`. Recommended against: it means nothing to customers.
- Check `calculated_statement_descriptor` on the first test payment to confirm what actually shows.

## 2A. Things to watch when sharing the account

These are **account-wide** in Stripe, so FIFO customers will see whatever is set for That AI Bloke unless changed:

| Account-wide setting | Where it shows | What to do |
|---|---|---|
| **Public business name** (Settings > Business > Public details) | Top of the checkout page, receipt emails, receipt PDF, bank app in some cases | Set it to a neutral name both brands make sense under, eg **"PJ Adami"**. If it stays "That AI Bloke", a FIFO buyer pays a company they've never heard of. Biggest trust risk |
| **Branding: logo, icon, colours** (Settings > Branding) | Checkout page and receipt emails | Use a neutral icon (eg PJ initials) or no logo. Don't leave the TAIB logo on FIFO checkouts |
| **Support email, phone, URL** | Receipts and checkout | Use an email that works for both, or the general Gmail. Support URL can't be split by brand. Put the FIFO contact URL in each FIFO product description instead |
| **Terms of service and privacy URLs** | The "I agree to the terms" checkbox links to these | **Don't turn on Stripe's terms checkbox for FIFO links**, it would link That AI Bloke's terms. Instead set the link's custom submit text (`custom_text[submit][message]`): "By paying you agree to the Get FIFO Ready terms and refund policy at getfifoready.com/terms" |
| **Store policies / refund policy link on checkout** | Checkout page | Leave off, or point to a neutral page. Put the FIFO refund link in the product description |
| **Receipt emails** | Sent automatically on payment | Fine to keep on. Receipt shows public business name + product name, so the clear product names ("FIFO Resume Rewrite") do the explaining |
| **Coupons and promotion codes** | Shared pool | Always restrict FIFO coupons to FIFO products ("Apply to specific products"), and TAIB coupons to TAIB products, so codes can't cross over |
| **Customers list, payouts, reports** | Dashboard | Add metadata `brand=getfifoready` to each FIFO link (`metadata` and `payment_intent_data[metadata]`) so PJ can filter. Product names starting with "FIFO" also help. One ABN, one tax return, so no legal split needed |
| **Business website on the Stripe account** | Stripe's risk checks | If Stripe asks, getfifoready.com is another trading name of the same sole trader. Keep ABN and "registered business name of Peter James Adami" in the site footer (already there) |

Add to every FIFO product description: "Get FIFO Ready is a registered business name of Peter James Adami, ABN 37 114 585 890." So if the receipt says "PJ Adami", it ties back.

## 3. Payment link settings (same for all four links)

- Quantity: fixed at 1 (don't let customers adjust)
- Collect customer names: on (individual, required)
- Email: Stripe always collects it. Phone and address: **off** (not needed)
- Require terms of service agreement: **off** (it would link the shared account's terms URL). Use custom submit text instead, see 2A
- Statement descriptor suffix: `GETFIFOREADY` (API, see section 2)
- Metadata: `brand=getfifoready`, `product=teardown|rewrite|rewrite_founding|kit`
- Allow promotion codes: **on for Rewrite $249, Rewrite Founding $199 and Kit $349** (so the $69 credit code works), off for Teardown
- Custom field (optional, 1 field): Dropdown "What role are you aiming for?" with Utility/camp, Trainee operator, TA/labour, Stores/logistics, Trade, Not sure. Handy for triage, but the intake form asks it anyway, so skip if you want checkout shorter.
- After payment: **Don't show confirmation page, redirect customers to your website** with the URLs below.
- Receipts: turn on "Email customers about successful payments" in Settings > Customer emails.
- Store policies on the checkout page: account-wide, see 2A.

### Success URLs (after payment)
`{CHECKOUT_SESSION_ID}` is a real Stripe placeholder; Stripe swaps in the session ID, which the intake form saves so PJ can match the form to the payment.

| Link | Success URL |
|---|---|
| Teardown $69 | `https://getfifoready.com/thank-you-teardown?session_id={CHECKOUT_SESSION_ID}` |
| Rewrite $249 | `https://getfifoready.com/thank-you-rewrite?session_id={CHECKOUT_SESSION_ID}` |
| Rewrite Founding $199 | `https://getfifoready.com/thank-you-rewrite?session_id={CHECKOUT_SESSION_ID}&founding=1` |
| Kit $349 | `https://getfifoready.com/thank-you-kit?session_id={CHECKOUT_SESSION_ID}` |

### Cancel URLs
**Stripe Payment Links don't have a cancel URL setting.** If someone backs out they use the browser back button or close the tab, which returns them to whichever page they clicked from. So the "cancel" pages are just the pages the buttons live on:
| Link | Where the buy button lives (effective cancel page) |
|---|---|
| Teardown $69 | `https://getfifoready.com/resume-rewrite#teardown` |
| Rewrite $249 / $199 | `https://getfifoready.com/resume-rewrite#pricing` |
| Kit $349 | `https://getfifoready.com/resume-rewrite#pricing` |

A true cancel URL needs Stripe Checkout Sessions through a small Netlify Function. That's not worth building for 5 clients. Revisit later if abandoned checkouts become a thing.

Set a deactivated-link message on the founding link (below).

---

## 4. The $199 founding price: recommended method

**Recommended: a separate payment link capped at 5 payments.**
1. Create the payment link from the $199 "Founding" price.
2. Tick **Limit the number of payments** and enter 5. Stripe switches the link off automatically after the 5th completed payment.
3. **Change deactivation message:** "The 5 founding spots are gone, thanks heaps to everyone who jumped on. The FIFO Resume Rewrite is still open at $249: getfifoready.com/resume-rewrite"
4. Put this link on the sales page as "Founding price, 5 spots" and in the Facebook/TikTok posts. Once it closes, swap the button to the $249 link (one site edit).

Why this over a promo code: it closes itself at exactly 5, the $199 shows up front with no code to type (fewer drop-offs), and the code box stays free for the $69 teardown credit.

Alternative (if PJ prefers one link): coupon "Founding $50 off", amount off $50 AUD, applies to FIFO Resume Rewrite only, max redemptions 5, with promotion code `FOUNDING5`. Downside: people have to know and type the code, and a customer can only use one code per checkout, so it clashes with the teardown credit.

**PJ's call:** can a founding customer also use their $69 teardown credit (paying $130)? Recommended: yes, it's only possible for people who already paid $69, so they've paid $199 total anyway. If no, turn promotion codes off on the founding link.

---

## 5. How the $69 teardown credit works in practice

Goal: anyone who bought a Teardown can upgrade within 14 days and have the full $69 taken off.

**Setup once (about 10 minutes):**
1. Product catalogue > Coupons > Create coupon: name "Teardown credit", **Amount off $69.00 AUD**, duration Once, **Apply to specific products: FIFO Resume Rewrite and FIFO Application Kit**.
2. Leave it with no promotion codes for now. Codes get made per customer.

**Per customer (2 minutes, done when the teardown PDF is sent):**
1. Open the coupon > Add promotion code. Code: `TD-` plus their first name and a number, eg `TDJORDAN01`.
2. Tick: **Limit to one redemption**, **Limit to a specific customer** (pick the customer Stripe created at their teardown checkout), **Expiration date** = 14 days from the teardown delivery date.
3. Paste it into the delivery email with the pre-filled link, for example:
   `https://buy.stripe.com/XXXX?prefilled_promo_code=TDJORDAN01&prefilled_email=jordan%40example.com`
   They click, the $69 comes off automatically, they pay $180 for the Rewrite or $280 for the Kit.

Notes:
- 14 days counts from when the teardown is delivered, not from payment (fairer, since delivery takes up to 3 business days). The delivery email states the exact expiry date. Terms say the same.
- Use the standard $249 and $349 links for upgrades. Founding link only while spots remain (see PJ's call above).
- If someone misses the window by a day or two, PJ can make a new code. It's his business, his call.
- No refunds or partial credits needed: the code simply makes the second checkout $69 cheaper.

---

## 6. Test before going live (one 15-20 min window)

1. Switch to **Test mode** (or sandbox), create the same four links with the same API settings.
2. Pay each with test card 4242 4242 4242 4242, any future expiry, any CVC.
3. Check: redirect lands on the right thanks page with `session_id` in the URL, the intake form submits, the receipt email arrives and shows the right business name, the statement descriptor reads `PJ ADAMI* GETFIFOREADY`, a test teardown code takes $69 off the Rewrite link and gets rejected on the Teardown link.
4. Recreate the links in live mode (test links don't carry over), and paste the live URLs into the site copy.

## 7. Placeholders to fill once the links exist
- `[STRIPE_LINK_TEARDOWN_69]`
- `[STRIPE_LINK_REWRITE_249]`
- `[STRIPE_LINK_REWRITE_FOUNDING_199]`
- `[STRIPE_LINK_KIT_349]`

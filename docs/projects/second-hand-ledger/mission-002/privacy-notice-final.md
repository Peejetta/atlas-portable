# Privacy notice — Second Hand Ledger

**Status:** draft for PJ’s review only. Do not publish, deploy or paste onto the live site until PJ has approved the wording and any lawyer review he wants. This is not legal advice.

Prepared 21 November 2026 (AEST), and updated the same day after security verification, from the site in `/workspace/second-hand-ledger/site`. If the product changes (for example, if emails start being stored on a server, or payments go live), this notice must be updated before those changes go public.

Text in **[PJ TO CONFIRM]** or **[LAWYER TO CHECK]** needs a decision or professional advice before publication. Placeholders look like `[CONTACT EMAIL]`.

---

## Privacy notice (proposed public wording)

**Last updated:** [DATE — insert when published]

### 1. Who we are

This website is operated by **Peter James Adami**, a sole trader in Queensland, Australia, ABN <ABN_REDACTED>.

“Second Hand Ledger” is the name of this product. **[PJ TO CONFIRM / LAWYER TO CHECK]** It is not currently a registered business name with ASIC. Until a business name is registered, official documents should identify the seller as Peter James Adami. See the early-access offer terms.

**Contact for privacy questions, access, correction or deletion:** [CONTACT EMAIL]  
**[PJ TO CONFIRM]** the email address, and whether a postal address should also be listed.

### 2. How to read this notice

This notice explains how we handle personal information when you use the Second Hand Ledger website (the ownership calculator and the reseller calculator).

The *Privacy Act 1988* (Cth) includes Australian Privacy Principles (APPs). Small businesses with annual turnover of A$3 million or less are often exempt from the APPs, with exceptions. **[LAWYER TO CHECK]** whether any exception applies to this project. Even if an exemption applies, this notice describes what we actually do, and we aim to handle information carefully. This notice is not a promise that every APP applies to us, and it is not legal advice.

Sources: OAIC small-business guidance, https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/organisations/small-business ; *Privacy Act 1988* (Cth).

### 3. You can use the calculators without giving us your name or email

You can run either calculator without registering. We do not require an account.

If you type an optional email address, it is saved **only in your browser** on this device. The site does not send that email to our servers, and we cannot use it to email you. “Register email” and “Join early-access list” do not send a message and do not create a mailing list.

**[PJ TO CONFIRM]** If you later want to send follow-up emails, the product must start collecting email on a server, with consent and an unsubscribe option, and this notice must be updated first. That is not how the site works today.

### 4. What we collect, where it is stored, and why

| What | Where it is stored | Why |
|---|---|---|
| A random browser ID (a UUID created in your browser) | Your browser (`localStorage`) and, when you use a calculator page, our analytics database | To tell repeat visits in the same browser apart from new visitors, and to let you delete your analytics records |
| Calculator entries you choose to save (item name and the numbers you entered) | Your browser only, unless we later turn on an optional cloud save (see section 8) | So you can reopen saved items in this browser |
| Optional email address | Your browser only | So the page can show that you registered in this browser. We do not receive it |
| Early-access interest (that you joined the list) and any referral code | Your browser only | To remember your interest and attribute a referred visit |
| Analytics events: which calculator (A or B), the type of action (for example, page viewed, calculation completed, item saved, referral link copied), the time, and a count of saved items | Our analytics database, hosted by Cloudflare (see section 6) | To measure whether the experiment is useful, without collecting your email or item details |
| If payments are later switched on: a payment reference and the amount in Australian cents, linked to your browser ID | Our analytics database, and Stripe’s systems (see section 7) | To confirm a real payment and issue access or a refund. **Payments are currently off.** |

We ask you not to type addresses, full names of other people, or other personal details into item names or notes.

We do not use fingerprinting. We do not store your email, calculator inputs, item names, referral codes or browser “user agent” in the analytics records. The analytics specification is in the project’s `docs/analytics-spec.md`.

To stop automated abuse, the server temporarily stores the IP address that Cloudflare or the web server reports, together with a hit count, in a separate rate-limit table in the same database. Those records are used only to cap how often a particular address can write analytics or try the dashboard password. Rate-limit records for analytics requests expire after about 60 seconds, and those for dashboard login after about 15 minutes. They are not mixed into the experiment totals, and they are not used for advertising or profiling.

**Important limit:** Cloudflare, which hosts the website, still *receives* ordinary web-request information (which can include your IP address and browser type) in order to deliver the page. We do not copy that information into our analytics database, but Cloudflare may process it as part of providing the service. See section 6.

### 5. Cookies and similar technology

The calculators use **localStorage** in your browser, not advertising cookies. That storage holds your random ID, optional email, saved items, interest flag and referral code.

We set two first-party cookies, both HttpOnly and SameSite=Lax, and marked Secure on HTTPS:

- An **analytics cookie** (`ledger-analytics`), limited to the `/api` path, that links this browser to its random ID so the browser can update or delete its own analytics. It lasts up to 400 days, and is cleared when you use “Delete all my data”. Visitors receive this cookie only after the site records or deletes analytics for their random ID.
- A **dashboard sign-in cookie** (`ledger-dashboard`), used only by the operator (Peter James Adami) to view experiment results. It is limited to the `/dashboard` path and lasts up to 8 hours. Signing out clears it. Visitors to the public calculators do not receive this cookie.

The live `/privacy` page already describes both cookies. This draft was updated on 21 November 2026, Australia/Brisbane, after that behaviour was verified.

We do not use a Meta pixel, Google Analytics, or other third-party advertising trackers.

### 6. Cloudflare and overseas processing (APP 8)

If the site is hosted on Cloudflare Workers, the pages and the analytics database (Cloudflare D1) are provided by Cloudflare, a company based in the United States with a global network.

- By default, D1 places the database near where it was created. Location can be hinted (including Oceania) or limited to certain jurisdictions (the documented options are the EU, the United States, or FedRAMP). There is no Australia-only jurisdiction. Workers can still reach the database from other countries. Source: https://developers.cloudflare.com/d1/configuration/data-location/ (updated 2 October 2026).
- Request traffic is processed on Cloudflare’s global network. That is a **cross-border disclosure** of information that may include personal information (for example, an IP address, and any analytics records that are personal information when linked to a person).

**[PJ TO CONFIRM]** whether, when the database is created, to use an Oceania location hint. That does not remove the overseas-processing disclosure.

Australian Privacy Principle 8 deals with sending personal information overseas. **[LAWYER TO CHECK]** the wording of this section and whether any extra contractual or notice steps are required. We do not sell your information to Cloudflare; they are a service provider hosting the site.

### 7. Payments (Stripe) — not yet switched on

Payments are disabled unless we turn them on with PJ’s approval. If that happens, payment will be taken on **Stripe’s own checkout page** (a Stripe Payment Link), not on a card form hosted on this website.

Stripe will collect the information it needs to process the payment (typically your card or payment details, and often your email for a receipt). Stripe is a separate organisation with its own privacy notice. Card details are not stored on this website.

If a payment is confirmed, we may store a payment reference, the amount, your browser ID and which offer you bought, so we can provide access and handle refunds.

Until payments are on, “Join early-access list” only saves a flag in your browser. No payment is taken and no email is sent.

### 8. Optional services that are off by default

The code can, if switched on later:

- save items in a **Supabase** project under an anonymous session (your email would still stay in the browser, on the current design)
- send **anonymous totals only** (counts of events by calculator, with no browser IDs) to an optional external analytics endpoint

Both are **off by default**. If we ever switch either on, we will update this notice first and name the provider.

### 9. Keep, repair or sell suggestions, and automated decisions

The ownership calculator can show a Keep, Repair or Sell assessment. It is a published formula that uses **only the numbers you typed**, including your own estimate of resale proceeds. It is not a market valuation, and it is not a decision about your credit, insurance, employment or a government benefit.

From 10 December 2026, changes to the Privacy Act about automated decision-making transparency apply to organisations that are subject to the APPs. **[LAWYER TO CHECK]** whether and when those rules apply to this business. We describe the formula here so the assessment is not a hidden process.

Source (secondary legal commentary on the APP 1 amendments): Allens, June 2026, https://www.allens.com.au/insights-news/insights/2026/06/automated-decision-making-transparency-what-app-entities-need-to-know-about-the-app-1-amendments/

### 10. Who we share information with, and sale of data

We do not sell your personal information.

We share information only:

- with **Cloudflare**, to host the site and the analytics database
- with **Stripe**, if and when you choose to pay
- if we are required to by law, or to deal with a genuine legal claim
- with a professional adviser (for example, an accountant or lawyer) who is required to keep it confidential, where needed to run the business

We do not share your information with advertisers.

### 11. How long we keep information

- Information in **your browser** stays until you delete it (see section 12) or you clear the browser’s site data.
- **Analytics records** in our Cloudflare database stay until you delete them with “Delete all my data” from the same browser, or until we delete them. **[PJ TO CONFIRM]** a retention period. Suggested wording, if approved: we will delete analytics records that have had no new activity for **24 months**, and we will delete the experiment database within **12 months** after the validation experiment ends, except for records we must keep for tax, refund or legal reasons (for example, a confirmed payment).

There is no automatic deletion period in the current software. If you approve a period, it has to be carried out in practice (manually or by a later change to the site).

### 12. Access, correction and deletion

**Delete it yourself:** open the [ownership calculator](/ownership#saved-items-title) or the [reseller calculator](/resellers#saved-items-title) in the **same browser**. Under Saved items, choose **Delete all my data** and confirm. Wait for the confirmation before clearing the browser. This removes saved items from both calculators, your optional email, early-access interest, referral codes, the analytics records linked to your browser ID, and the ID itself.

**Limitation:** deletion of server analytics depends on your browser still holding the same random ID. If you clear the browser first, we may not be able to find your analytics records. Copied referral links that you have already shared will still work until someone else deletes their own data. If we had ever sent anonymous totals to an external analytics tool, those totals cannot be tied back to one browser.

**Ask us:** email [CONTACT EMAIL] if you want to know what we hold, want a correction, or want help deleting information. We will need enough detail to find the records (for example, a payment email or reference, if you have paid). We will not ask you to send unnecessary identification.

### 13. Children

This site is intended for adults. It is not directed at children under 18. We do not knowingly collect personal information from children. If you believe a child has provided personal information, contact [CONTACT EMAIL] and we will take reasonable steps to delete it.

**[PJ TO CONFIRM]** this age line, especially before paid early access is offered.

### 14. People outside Australia

The site is built for users in Australia. If you use it from another country, your information may be processed in Australia, on Cloudflare’s global network, and (if you pay) by Stripe in the countries where Stripe operates. Local privacy laws in your country may also apply. **[LAWYER TO CHECK]** if the site is actively marketed overseas.

### 15. Security

We use HTTPS. The operator dashboard is password-protected and uses a signed, HttpOnly cookie. Analytics requests are limited to the same website and a small request size. We do not claim that any website is completely secure.

### 16. Complaints

If you have a privacy complaint, email [CONTACT EMAIL] first and we will try to resolve it.

If you are not satisfied, you can contact the **Office of the Australian Information Commissioner (OAIC)**: https://www.oaic.gov.au/privacy/privacy-complaints . The OAIC is the Australian privacy regulator.

A statutory tort for serious invasions of privacy has applied in Australia since 10 June 2025. That is separate from this notice. We do not collect photographs of homes, precise location, or identity documents in this product.

### 17. Changes

If we change this notice in a way that matters, we will update the “Last updated” date on this page. If we start collecting email on our servers, turn on payments, or switch on Supabase or an external analytics provider, we will update this notice before those changes go live.

---

## What needs to change on the current `/privacy` page

The live draft at `site/src/app/privacy/page.tsx` is shorter and is already out of date in important places. After PJ approves this notice, the page should be replaced with the wording above (or a faithful plain-English cut of it), including:

1. **Who operates the site** — add Peter James Adami, ABN, Queensland, and `[CONTACT EMAIL]`. The current page has no operator or contact.
2. **Hosting and analytics location** — the current page says “the app server keeps a local analytics file”. On Cloudflare, analytics are stored in **Cloudflare D1**, not a local file. The notice must say so.
3. **Overseas disclosure** — the current page does not mention Cloudflare, the United States, or APP 8. This must be added before a public Cloudflare deploy.
4. **Complaints and the OAIC** — add a complaints path. The current page only links OAIC small-business guidance.
5. **Cookies** — describe localStorage, the analytics cookie (`ledger-analytics`) and the operator dashboard cookie. The on-site /privacy page already covers both cookies as of 21 November 2026.
6. **Retention** — state the approved period. The current page has none.
7. **Children and overseas users** — missing from the current page.
8. **Keep / Repair / Sell formula** — missing; add the short automated-assessment explanation.
9. **Future Stripe checkout** — mention it as planned and currently off, so the notice does not have to be rewritten from scratch the day payments are approved.
10. **Optional Supabase / external analytics** — keep the “off by default” wording, but do not let it hide the fact that Cloudflare D1 is the default production store.
11. **Deletion** — keep the current “Delete all my data” instructions and the warning to wait for confirmation. Add the limitation if the browser ID has already been cleared, and the contact email for help.
12. **Title and introduction** — keep the line that you can use the calculators without an email address.

Do not publish the notice until the contact email and the flagged decisions are filled in.

## Decisions and professional checks (summary)

| Item | Who | Notes |
|---|---|---|
| Contact email (and optional postal address) | PJ | Required before publish |
| Analytics retention period | PJ | Suggested: 24 months of inactivity, and 12 months after the experiment ends, subject to legal keep-requirements |
| D1 location hint (e.g. Oceania) | PJ | Does not remove the overseas-processing disclosure |
| Age wording (18+) | PJ | Especially before taking payment |
| Follow-up emails | PJ | Not possible with the current site; would need a product and notice change |
| Whether the Privacy Act / APPs apply, APP 8 wording, ADM rules from 10 Dec 2026, and the small-business exemption | Lawyer | Not legal advice |
| Trading name / business-name issue | PJ + lawyer or accountant | See the offer terms |

## Sources

- Current site: `site/src/app/privacy/page.tsx`, `site/docs/analytics-spec.md`, `site/docs/cloudflare.md`, `site/src/lib/analytics-store.ts`, `site/src/lib/browser-ledger.ts`, `site/src/components/saved-ledger.tsx`, `site/src/app/dashboard/login.ts`
- OAIC small business: https://www.oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/organisations/small-business
- OAIC privacy complaints: https://www.oaic.gov.au/privacy/privacy-complaints
- Cloudflare D1 data location: https://developers.cloudflare.com/d1/configuration/data-location/ (updated 2 October 2026)
- Allens on ADM transparency amendments (secondary): https://www.allens.com.au/insights-news/insights/2026/06/automated-decision-making-transparency-what-app-entities-need-to-know-about-the-app-1-amendments/ (June 2026)
- Statutory privacy tort commencement 10 June 2025: treat as a known law-reform date; **[LAWYER TO CHECK]** any later change

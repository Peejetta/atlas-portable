# Funnel check: how leads and paid customers reach PJ (live site)

Checked: Sun 18 Oct 2026, about 5:45pm Brisbane time (AEST). All checks were read-only. Nothing was changed on Netlify, Stripe, Gmail or the site.

**How I checked**
- `curl` of the live pages on getfifoready.com (/, /resume-rewrite, /thank-you-teardown, /thank-you-rewrite, /thank-you-kit, /contact, /thanks-plan, /thanks-intake)
- netlify-cli as PJ's account (`env -u NETLIFY_AUTH_TOKEN netlify api ...`): listSiteForms, listSiteSubmissions, listFormSubmissions (spam), listHooksBySiteId, getSite on `fifoready-checker` (site id a4859eef-c759-4517-b567-0c638477a563)
- Gmail connector, read-only search of <PJ_PERSONAL_EMAIL> (and pj@thataibloke.com for good measure) for Netlify and Stripe emails since 17 Oct 2026

## 1. What's live right now

Current production deploy published 18 Oct 2026, 12:31am AEST. The 4 new forms were registered by Netlify at 12:14am AEST the same night.

| Form (Netlify name) | Page | Key fields | Verified submissions (all time) | Goes to |
|---|---|---|---|---|
| `checker-plan-email` | Homepage, under the checker result | name, email, email_consent (required), bottleneck, secondary, utm_*, landing_page | **0** (0 in spam) | Netlify + email to <PJ_PERSONAL_EMAIL> |
| `fifo-intake-teardown` | /thank-you-teardown | product, session_id, founding, name, email, delivery_email, location, work_rights, licence, rosters, target_roles, target_ad, applied_so_far, resume_file (upload), work_history, tickets, tickets_pending, physical_work, safety, anything_else, accuracy_confirmed, terms_agreed | **0** | same |
| `fifo-intake-rewrite` | /thank-you-rewrite | same as Teardown | **0** | same |
| `fifo-intake-kit` | /thank-you-kit | same, plus why_fifo, tricky_situations, profile_link | **0** | same |
| `fifoready-guided-journey` | Homepage (the free 30-day cohort) | name, email, current_stage, target_role, email_consent | **0** | same |
| `fifoready-contact` | /contact | name, email, topic, message | **0** | same |
| `getfifoready-community-interest`, `fifoready-no-replies-review`, `fifoready-agent-report` | Old forms from July, no longer on the live pages | | **0** | same |

- Site-wide submissions list: **empty** (0 across all 9 forms). Earlier submissions from the July to Sept trial are not in Netlify any more, so there's no history to mine.
- Notifications: **one** email notification, event `submission_created`, applied to **all forms**, sent to **<PJ_PERSONAL_EMAIL>**. So every checker email, intake and contact message does email PJ. It does not go to pj@thataibloke.com, which is the address we deliver from.
- The checker's own answers (`#form`: location, apps, work rights, roles, experience, resume, assets, pains) are **not** a Netlify form. They're worked out in the browser and nothing is saved unless the person also fills in the email box.
- Thank-you pages copy `session_id` from the Stripe redirect into a hidden field. The hidden `founding` field is still in the form markup (left as is) but the page no longer fills it, since founding pricing was dropped 19 Oct.
- /thanks-plan now says "PJ will email your plan and the top-third checklist personally, usually within a day or two." So the site is promising a personal email from PJ.

## 2. What's in the inbox since 17 Oct

**<PJ_PERSONAL_EMAIL>:** no Netlify form submission emails, no Stripe payment or "successful payment" emails. Only Stripe security notices from our own setup work (sign-in from a new device, verification links on 16 and 17 Oct, a new API key on 16 Oct). Freelancer, JB Hi-Fi and similar promos otherwise.
**pj@thataibloke.com:** no payment or form emails either. A Netlify marketing email and a Netlify credit notice (That AI Bloke team at 50% of 300 credits, 16 Oct). That's the That AI Bloke Netlify team, not the Get FIFO Ready one.

This lines up with the Netlify data: **0 checker emails, 0 intakes, 0 sales so far.** The new funnel has been live for about 17 hours on a Sunday, with no posts or ads pointing at it yet, so zero is expected.

## 3. Gaps

1. **Checker leads only land as a Netlify notification in PJ's personal Gmail.** No auto-reply, no email list, no sequence. The 4-email follow-up in `emails/checker-followup-sequence.md` isn't connected to anything.
2. **We promise a personal email "within a day or two"**, but nobody is assigned to send it, and the **top-third checklist doesn't exist yet** (no checklist file or page on the site).
3. **No customer auto-reply after intake.** The /thanks-intake page covers it on screen, but there's no email confirming we got their details.
4. **Stripe payment alerts to PJ are unconfirmed.** I couldn't check the Stripe notification settings read-only. With 0 sales there's no test email to prove it either. If "successful payments" emails are off, the intake form is our only alert, and a buyer who skips the form could sit unnoticed.
5. **Notifications go to <PJ_PERSONAL_EMAIL> but we reply from pj@thataibloke.com.** Workable, but easy to miss among the JB Hi-Fi promos. No Gmail label or filter yet.
6. **Netlify plan limits not confirmed.** Plan id is `nf_team_dev`. On Netlify's newer credit-based plans, forms are free and unlimited. On legacy free plans it's 100 submissions per site per month and about 10 MB of uploads per month. Ten MB is only roughly 10 to 30 resumes, and going over moves the site to a paid Forms level. The account looks like it was set up in mid 2026, which should mean credit-based, but check under Usage & billing before driving traffic. (The billing warnings Aug to Oct and the $9 invoice on 15 Oct suggest it's on a paid credit plan.)
7. **The free 30-day cohort form is still live** on the homepage, competing with the paid offers. It also emails PJ and has nobody running it.
8. **Google Ads still counts checker completions as conversions,** not purchases (already known). No purchase tracking on the thank-you pages until a Google Ads purchase conversion is created.
9. **Spam Act basics for the follow-up sequence:** needs a working unsubscribe and a sender identity (ABN is in the footer). A postal address or PO box is PJ's call. Fine for one-to-one personal replies, needed for any automated sequence.

## 4. Fix options (simplest first)

| # | Fix | Cost | Effort | Needs PJ approval? |
|---|---|---|---|---|
| A | **Manual for now:** I check Netlify submissions each morning (read-only) and draft the personal "your plan" email (email 1 of the sequence) for each checker lead. PJ sends it from pj@thataibloke.com. Sequence emails 2 to 4 sent manually for the first few weeks | $0 | 1 to 2 min per lead for PJ | Yes, each send (as always). No setup approval needed |
| B | **Make the top-third checklist** (1-page PDF) so email 1 can deliver what the site promises. I draft it, PJ checks, then it's attached to emails (no site change) | $0 | 10 min PJ review | Yes, PJ approves the content |
| C | **Gmail filter** in <PJ_PERSONAL_EMAIL>: anything from Netlify forms for fifoready-checker gets label "GFR leads", is starred and skips promos | $0 | 2 min | Yes (account change) |
| D | **Add pj@thataibloke.com as a second form notification** in Netlify (Site settings > Forms > Notifications) so leads land where we reply from | $0 | 2 min | Yes (Netlify setting change) |
| E | **Confirm Stripe "successful payments" email notifications** are on for <PJ_PERSONAL_EMAIL> (Stripe > Settings > Personal > Communication preferences) | $0 | 2 min, may need a Stripe sign-in with phone approval | Yes (Stripe setting) |
| F | **Confirm the Netlify plan** under Usage & billing. If it's legacy free, switch to the credit-based Free plan or watch the 10 MB upload cap | $0 to check | 2 min | Yes, if switching plan |
| G | **Auto-reply + 4-email sequence via MailerLite Free** (250 subscribers, 2,500 emails/month, 3 automations, as of Oct 2026). Connect by either a Netlify outgoing webhook through Zapier free (100 tasks/month) or swapping the checker email box for a MailerLite embedded form | $0 at our volume (Comfort plan from US$12/month later) | 1 to 2 hours of my setup, plus a live site change if we swap the form | Yes: new account, live site change, sending address and postal address for the footer |
| H | **Close the 30-day cohort form** on the homepage | $0 | Small site edit + deploy | Yes (live site change) |
| I | **Google Ads:** pause now, then later create a purchase conversion fired on the thank-you pages | $0 to pause | 5 min to pause; site change for the tag | Yes (Ads change + live site change) |

**My recommendation:** do A, B, C, D and E this week (all free, no site changes). Close the cohort (H) and pause Ads (I) at the same time. Leave the MailerLite automation (G) until we're getting more than about 5 checker emails a week, because doing it by hand is more personal and converts better while numbers are small.

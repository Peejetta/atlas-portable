# Get FIFO Ready: revenue plan (first paying clients in 2-4 weeks)

Update 17 Oct 2026: PJ approved the ladder ($69 Teardown with full credit within 14 days, $249 Rewrite with $199 founding for first 5, $349 Kit). Stripe: shared That AI Bloke account. Get FIFO Ready is confirmed as a registered business name of Peter James Adami. See stripe-setup.md, site-copy/ and emails/.

Written 17 Oct 2026. Every step below is sized for one 15-20 minute window. Nothing here has been posted, sent or bought. Prices are recommendations for PJ to approve.

## 1. Why months of Ads, TikTok and Facebook got zero sales

It's not that nobody needs help. The site was built to give help away, and the paid bit was hard to find, hard to buy and too small to matter.

1. **Traffic intent was wrong, and Ads were trained on the wrong thing.** The only Google Ads conversion fires when someone finishes the free checker. So Google went looking for people who like free tools. TikTok and Facebook group traffic is cold, scrolling, often 18-25 and skint. They'll use a free checker. They won't pay a stranger off a group post.
2. **Free tools cannibalised the offer.** The checker gives a "likely bottleneck", a 7-day plan and next steps for free. The $49 review promises... a likely bottleneck, pathways and a 7-day plan. Someone who just ran the checker has already had most of the paid product. The site also says "You do not need to buy anything" in several places and runs a free 30-day guided cohort.
3. **Offer clarity: $49 buys notes, not the thing people want.** People with no replies want a resume that's fixed. The $49 product is a PDF of advice that is "not a full resume rewrite", so they still have to do the hard bit themselves. Hard to want.
4. **Price as signal.** At $49, against competitors at $200-700+, it reads as a cheap template job or a hobby. Low price doesn't remove the trust problem, it makes it worse. And at $49, even 10 sales a month barely pays for the Ads that brought them.
5. **Checkout friction.** There's no buy button. You submit a form, wait up to 48 hours for an email with a payment link, then pay, then wait 2-3 business days. Each wait loses most buyers. It also relied on PJ replying quickly from site or at home.
6. **Trust.** Zero testimonials, fictional sample only, labelled "optional" everywhere, plus a lot of repeated disclaimers. The best trust asset (PJ actually works underground and is on ERT) is there but buried under hedging.
7. **No follow-up.** The checker captures no email. Visitors who weren't ready that day were gone forever. Most people buy on the 2nd to 5th touch, not the first visit.

## 2. Recommended offer ladder (free tools stay as the lead-in)

Keep all the free tools. Change their job: they qualify people and show PJ knows his stuff, then point to one clear paid offer.

| Tier | Name | Price | What they get | Delivery |
|---|---|---|---|---|
| Free | Checker, tracker, role guides, interview prep | $0 | As now, plus email capture on the checker result ("email me my plan + the resume top-third checklist") | Automatic |
| Entry | **Resume Teardown** (renamed $49 review) | **$69**, credited in full if they upgrade within 14 days | Marked-up resume with PJ's notes on what to change for one target role, plus the ticket reality check | 3 business days |
| Core (the main offer) | **FIFO Resume Rewrite** | **$249** ($199 founding price for first 5 clients, in exchange for honest feedback/testimonial if they're happy) | Resume rewritten for one realistic target pathway, top third built for a 10-second skim, transferable experience translated into site language, Word + PDF, one round of changes | 5 business days |
| Bundle | **FIFO Application Kit** | **$349** (a founding Kit price is optional and NOT approved; PJ to decide) | Rewrite + cover letter template tailored to the pathway + SEEK/LinkedIn profile summary + "10 ads" target list + 6 honest interview examples drafted from their own experience | 7 business days |

Why this shape:
- The $249 rewrite is the outcome people actually want, priced under most competitors but high enough to be taken seriously and to be worth PJ's limited hours. 2 rewrites a week is about $500/week.
- The $69 teardown is a low-risk first step for the nervous, and the credit pushes them up.
- Turnarounds are realistic for paternity leave. Under-promise, deliver early.
- All async (forms + email). No calls needed, fits 15-20 min windows (a rewrite is roughly 3-4 windows with AI help, PJ doing the judgement and final check).

Wording guardrails for all of it: "built for a quick skim by whoever reads it", never "gets past recruiters" or "lands interviews". One plain line near each buy button: "No one can promise a job, including me. What I can do is make sure your resume isn't the thing holding you back." Only claim tickets/experience the client actually holds.

## 3. Funnel fixes ranked by revenue impact

1. **Add real buy buttons (Stripe Payment Links) for each tier.** Pay first, then the success page sends them to the intake form. Removes the 48-hour wait. Biggest single fix.
2. **Put the $249 Rewrite on the homepage and the checker result.** After the checker result: "Want it done for you? FIFO Resume Rewrite, $249" with a button, not a footnote. Rename nav "Optional Help" to "Resume Rewrite" and add it to every nav.
3. **Email capture on the checker result** (Netlify form, one field). Then a 4-email sequence over 10 days, plain text from PJ, each with one link to the Rewrite.
4. **Reply to any old Netlify form submissions** (review requests and guided-journey sign-ups). Offer them the founding price. These are the warmest leads that exist.
5. **Founding 5 offer**, posted on PJ's own Facebook page and TikTok and sent to warm contacts. Real scarcity (5 places), real reason (needs testimonials).
6. **Fix Google Ads before spending another dollar:** conversion = purchase (Stripe success page) or at least the intake form, not the free checker. Better: pause Ads until 3-5 organic sales prove the page converts.
7. **Trust:** swap "Optional" language for confident worker-side copy, cut repeated disclaimers to one footer line + one line by the offer, show the sample, add first testimonials as they come.
8. **Housekeeping (low revenue impact, do last):** fix /#features "Services" links, compress the 427 KB logo, add og:image, fix canonicals/sitemap to clean URLs, delete Digital Starter Kit and Payhip from policies (or switch to Stripe wording), decide on the free cohort.

Retire the thataibloke.com/fifo-cv draft. Sell FIFO on getfifoready.com only.

## 4. 2-4 week action plan (each line is one 15-20 min window)

### Week 1: make it possible to pay
1. PJ: approve the ladder and prices above (or change them). Decide founding price yes/no.
2. PJ: check the Netlify Forms dashboard for old submissions; forward or paste them to me.
3. PJ: decide payment setup. Option A: same Stripe account as That AI Bloke (fastest; set statement descriptor to GETFIFOREADY). Option B: new Stripe account for Get FIFO Ready. I'll draft the product names, descriptions and success URLs.
4. PJ: create the 3 Stripe Payment Links (I'll give exact copy). Or give me Stripe access to prepare them for approval.
5. PJ: give me site source access (GitHub repo or Netlify deploy access) so I can prepare the changes.
6. Me (no PJ time): build the new offer section, checker CTA, intake form, success pages, email capture, and the policy clean-up as a preview deploy. PJ: review preview on phone, approve.
7. PJ: approve go-live. Reply to old leads with the founding offer (I draft, PJ sends).

### Week 2: put it in front of warm people
8. Post Founding 5 on the Facebook page (draft ready in content/facebook-page-posts.md).
9. Post TikTok script 1 (content/tiktok-scripts.md). Pin a comment with the link.
10. Message 5-10 people PJ knows who are trying to get on site, or whose mates/kids are. Personal, not copy-paste spam. I draft, PJ sends.
11. Join Underground Miners / Aussie Underground Miners as a member (if not already). Answer 2-3 "how do I get in" questions with genuinely useful answers, no links unless asked (content/facebook-group-posts.md).
12. Same again: one value post in a group that allows it, use the DM template for anyone who asks.

### Week 3-4: deliver, collect proof, repeat
13. Deliver each order (roughly 3-4 windows per rewrite). Ask for a testimonial on delivery.
14. Add first testimonials to the site.
15. Post 2 Facebook page posts + 2 TikToks a week from the drafts.
16. Only after 3+ paid orders: restart Google Ads with purchase-based conversion, small daily budget, search terms like "fifo resume writer", "mining resume help", "fifo resume no experience".

Targets: first sale by end of week 2, 5 founding clients by end of week 4 (about $1,000-1,400).

## 5. What PJ needs to provide or approve

1. Approve offer ladder, prices, founding offer and turnarounds.
2. Payment provider choice (Stripe, which account) and create the Payment Links, or grant access.
3. Site source access: GitHub repo or Netlify site access, for preview deploys.
4. Netlify Forms dashboard: check old submissions and where notifications go.
5. Google Ads: pause or approve changing the conversion to purchase. Current monthly spend so far?
7. Decide whether to name Cannington/South32 publicly (employer policy) or stay with "underground haulage and ERT in Queensland".
8. Free 30-day guided cohort: still running, or close it?
9. Email tool for the nurture sequence (Netlify form + manual is fine to start; beehiiv/Kit free tier later).
10. Approve every post, DM and email before it goes out.
11. Facebook page and TikTok handles/links so CTAs point to the right places.

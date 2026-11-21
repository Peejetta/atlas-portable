# Get FIFO Ready analytics check, 21 Oct 2026 (pulled 10:38pm AEST)

Read only. No site changes and nothing sent. Raw JSON is in `research/raw-analytics/`.
Source: Netlify Analytics API (server-side, so it counts bots, scanners and our own curl and crawl checks), Netlify Forms API, and both Gmail inboxes.
Windows: the last 30 days (21 Sep to 21 Oct) and the last 7 days (14 to 21 Oct). Days are bucketed by the API with timezone=Australia/Brisbane.

## Headline numbers
| | 30 days | 7 days |
|---|---|---|
| Pageviews | 3,018 | 1,597 |
| Visitors (sum of daily uniques) | 1,946 | 888 |
| Form submissions, all 10 forms | 0 | 0 |
| Stripe payments | 0 | 0 |

## Daily trend (pageviews / visitors)
- **Baseline, 21 Sep to 14 Oct:** 37 to 113 pageviews and 30 to 68 visitors a day, typically about 60 / 45. This is most likely mainly bots and scanners, because Google sent only 34 referrals in 30 days.
- **15 Oct:** 230 / 60, and **16 Oct:** 136 / 46. That's 3 to 4 pageviews per visitor, consistent with our own crawl and site-mirror work that week.
- **17 Oct:** 259 / 96 (crawl and deploy checks). The site went live with prices on 18 Oct.
- **18 Oct:** 296 / 202. The 5 Facebook group replies were posted that day.
- **19 Oct:** 294 / 243. This is the peak, from the favour post (42 reactions, 9 comments, 3 shares).
- **20 Oct:** 191 / 127.
- **21 Oct:** 126 / 73, a partial day. It's already decaying back toward baseline.

## Sources (referrers)
| Source | 30 days | 7 days | Last 3 days |
|---|---|---|---|
| No referrer (direct, app or bot) | 2,240 | 1,238 | 601 |
| Facebook (facebook.com, lm., m., l.) | 105 | 104 | 104 |
| Google (all Google domains) | 37 | 25 | 3 |
| LinkedIn | 1 | 1 | 1 |
| DuckDuckGo / Bing / t.co | 2 / 1 / 1 | 0 | 0 |
| fifoready.netlify.app | 7 | 1 | 1 |

- Basically all the Facebook traffic arrived in the last 3 days, which is the favour post plus the group replies.
- Organic search is close to nothing.

## Top pages (30 days; .html and clean URLs merged)
1. / : 1,870 (62% of all pageviews; 1,045 in the last 7 days)
2. /about : 96
3. /contact : 70
4. /fifo-jobs : 60
5. /explore-mining : 59
6. /application-tracker : 58
7. /faq : 55
8. /mining-roles : 52
9. /pricing : 52
10. /resume-builder : 49

- Guides like /how-to-get-fifo-job-australia, /fifo-jobs-no-experience and /underground-mining-jobs-no-experience get only 15 to 16 views each in 30 days.
- So the traffic is not "people reading guides". It's mostly homepage hits.

## Offer and paid-intent pages
| Page | 30 days | 7 days |
|---|---|---|
| /pricing (+ .html) | 52 | 32 |
| /resume-rewrite (+ .html) | 31 | 34 (all recent) |
| /sample-review (+ .html) | 40 | 14 |
| /free-resume-check (live since 21 Oct) | 3 | 3 |
| thank-you-teardown / rewrite / kit | 3 / 7 / 6 | same |
| /thanks, /thanks-plan, /thanks-resume-check, /thanks-intake | 11 / 7 / 2 / 2 | |

- The thank-you page views have no matching payments or form submissions, so they're our own deploy checks.
- That means part of the offer-page counts are us too. Real human views of /pricing plus /resume-rewrite in the last 7 days are at most about 66 pageviews.

## Forms (Netlify, all-time counts)
All 10 forms have **0** submissions:
- free-resume-check
- checker-plan-email
- fifo-intake-teardown / rewrite / kit
- fifoready-guided-journey
- getfifoready-community-interest
- fifoready-contact
- fifoready-no-replies-review
- fifoready-agent-report

The submission notification goes to <PJ_PERSONAL_EMAIL> (per ops/funnel-check.md).

## Stripe
- **<PJ_PERSONAL_EMAIL>:** the only Stripe emails since 15 Oct are security notices (new device sign-ins, verification links, a new API key). There are no payment emails. Payment alerts have been on since 19 Oct.
- **pj@thataibloke.com:** one Stripe new-device notice, nothing else.
- **Checkout sessions started or abandoned: NOT AVAILABLE.** Stripe doesn't email these, there's no Stripe CLI on the box, and I didn't use any Stripe keys. PJ can see them in Stripe Dashboard > Payments, filtered to Incomplete.

## 404s and bots (30 days)
- The not_found list is almost all vulnerability scanners: /wp-login.php 134, /xmlrpc.php 128, /.env 60, /.git/config 56, /.env.* variants about 30 each, /.aws/credentials 31, /phpinfo* about 35. That's well over 1,500 scanner hits.
- "/" also shows 105 not-found hits, probably scanners on odd hosts or methods.
- No real missing content pages show up in the list.
- Bots and scanners are a big share of the "direct" 2,240.

## Tracking on the site
- GA4 `G-W69L708R3F` (plus a Google Ads tag) loads via analytics.js on all 38 HTML pages in site-preview.
- Consent mode defaults `analytics_storage` to **denied** until someone accepts the banner, and it's also off under GPC/DNT. So GA4 will undercount humans heavily (modelled data at best). I didn't access GA4 because there's no connector.
- The `begin_checkout` event only fires for **payhip** links. **Stripe checkout clicks are not tracked anywhere**, so there's no data on how many people clicked Buy.
- No Plausible, Clarity, Hotjar or Meta Pixel.

## Verdict: not a price problem (yet)
1. **Real buyer traffic is tiny.** Take away bots, scanners and our own checks, and the human traffic is about 3 days of Facebook (104 referrals; a visitor spike of roughly 300 above baseline on 18 to 20 Oct) plus a trickle from Google (37 in 30 days).
2. **Few people reach the offer.** Of those, at most about 66 pricing or rewrite pageviews in 7 days, and some of those are ours. At a normal 1 to 3% cold-traffic purchase rate, 0 sales from that is expected, not a signal.
3. **Free offers convert at 0% too.** All 10 forms are at 0 submissions, including the free checker email and the free resume check, which costs nothing. If $0 gets zero takers, price isn't the blocker. Intent, trust and visibility are.
4. **The traffic came from the wrong ask.** The 18 to 19 Oct spike was a favour post: mates and well-wishers clicking to support PJ, not FIFO applicants with a resume problem.
5. **It's fading.** Daily visitors dropped from 243 to 127 to 73 within 2 days.
6. **No proof on the page.** There are no testimonials or real before/after, and the seller is a stranger. That's the usual blocker for $69 to $199 bought off a cold click.

Price should only be revisited once there are about 100+ genuine human visits to /pricing or /resume-rewrite plus tracked checkout clicks and still no buyers.

## Recommendations, ranked by expected revenue impact (live changes and sends need PJ's approval)
1. **Turn the favour-post crowd into direct conversations.** Highest impact, $0.
   - DM the 9 commenters, the 3 sharers, the reactors who are job seekers, and the 18 Oct group commenters.
   - Offer 2 to 3 free or $29 teardowns in exchange for a review and permission to show a before/after.
   - The drafts are already in ops/ and funnel-v2/outreach-followups.md. Each send needs approval.
   - This is the fastest path to the first paid clients and to proof.
2. **Make the free resume check the single primary call to action and link straight to it.**
   - Homepage hero CTA goes to /free-resume-check, replacing the old checker/checklist duplicate.
   - Every Facebook or LinkedIn comment links to /free-resume-check?utm_source=facebook (not the homepage).
   - It got 3 views on day one, all ours. It needs to be where the homepage traffic (62%) lands. (Live change: approval.)
3. **Add proof above the pricing.**
   - The "I work in an underground mine" story with a photo.
   - The redacted before/after from the first teardowns, plus 2 to 3 short reviews once they exist.
   - Lift /sample-review into the homepage. It already gets 40 views a month, so people want to see the work. (Live change: approval.)
4. **Fix measurement so the next decision isn't guesswork.** (Approval needed for live edits.)
   - Fire `begin_checkout` on buy.stripe.com clicks.
   - Use UTM links on all posts.
   - PJ checks Stripe Dashboard > Payments > Incomplete for abandoned checkouts.
   - Optionally add cookieless Netlify-side or Plausible-style counting, because GA4 is consent-denied by default.
   - Ignore baseline "direct" traffic as mostly bots.
5. **Hold the prices.**
   - Don't discount publicly. The Teardown credit coupon already lowers the risk.
   - The only price-like test worth doing is a limited "first 5 reviews" beta teardown inside DMs, which supports rec 1.

## What's missing
- Stripe checkout-started data (needs the Dashboard).
- GA4 data (no access, and it's consent-limited anyway).
- Clean bot vs human split: Netlify Analytics doesn't separate them.
- Per-source landing pages: Netlify doesn't cross-tab sources with pages.

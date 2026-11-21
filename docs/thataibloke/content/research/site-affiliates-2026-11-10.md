# Site redesign brief + creative-AI affiliate shortlist
Checked 10 Nov 2026, about 4:55–5:10 PM AEST. Draft only: nothing published, applied for, signed up to, or spent.
Sources reused: content/research/ai-creators-2026-11-10.md, content/content-log.md, research/affiliates.md (old tradie programmes, now superseded for this direction), seo/audit-log.md, seo/deploy-verification-2026-11-06.md, live site files in /workspace/funnel/site.

## 1. Where the site is now (from local copy of live site)
- Every page is still built around the dropped tradie offer. Home title: "Missed-call text-back for Aussie tradies"; H1 "Every caller hears back in 60 seconds..."; nav = How it works / Pricing / Free tools / Blog / Book a chat; prices $990/$1,490/$149; X link in the footer.
- About still sells setups, includes the underground-truck-driver line and the ABN. The 30-day refund promise is there too.
- /tools = missed-call calculator + text-back builder (tradie-only). /free-prompts = "10 AI prompts every tradie should steal".
- Posts: fifo-ai (has paternity/newborn detail, flagged for removal), one-line-better-ai-answers, prompt-that-doesnt-need-rewrites, tradie-ai-prompts, is-this-photo-real. The general-audience ones fit the new direction; tradie-ai-prompts and fifo-ai need rework or redirects.
- SEO basics already working (6 Nov audit): one H1 per page, canonicals, viewport, robots allows all, sitemap 13 URLs, no broken internal links, GA4 tag on posts, BlogPosting schema with dates via blog/build.py.
- Still open: thin descriptions on blog (88 chars), free-prompts (72), privacy, links; about meta description reads only "PJ Adami"; canonical form mix (.html vs pretty URLs); build.py would revert hand-shortened titles on rebuild.
- Traffic (Netlify, 26 Oct–1 Nov, counts bots): 715 visitors, google.com referrals 5. Search Console has not been pulled; no keyword or ranking data exists. Don't quote search volumes.

## 2. Proposed structure (5 items, the same nav on every page)
- **Home**: who PJ is, one line on what he does, two paths ("Start learning" / "See what we're making"), the latest 3 posts, featured free tool, a short honest note on affiliate links.
- **Start Here**: three free beginner lessons, no email wall. (1) Pick one everyday job for AI. (2) Ask it properly and check the answer. (3) Make one small creative thing. Each has a copyable prompt and a privacy warning.
- **Guides** (the blog): practical how-tos and "I tried X to make Y" posts. Each includes the goal, the tool and date tested, time and AUD cost, the steps, the result, what went wrong, and who should skip it. A few categories only: Getting started / Make something / Tool reality checks.
- **The Shed** (tools): two shelves. "Built here" covers free creative tools PJ and the bot make, each marked prototype or ready with its limits. "Tools I rate" covers third-party picks, each with a last-checked date and an affiliate label right beside any link.
- **About**: short, personal first person. An Aussie bloke who's into AI and shares what he learns. No family specifics, roster or income. Drop the ABN-and-pricing framing (ABN can stay in the footer/privacy if wanted).
- Retire or redirect: /#pricing, the book-a-chat CTAs, the tradie calculator/text-back builder (301 to /shed or keep unlisted), /free-prompts (rewrite for general audience or redirect), quick-fixes and demo pages (already noindex). Swap the X footer link for YouTube @ThatAIBlokeAU / TikTok @thataibloke, plus Instagram/Facebook once confirmed.

## 3. Homepage copy direction (draft for PJ to tweak)
- Hero line options:
  - "G'day, I'm PJ. I muck around with AI so you don't have to start from scratch."
  - "Just a bloke doin' stuff with AI." (matches the TikTok bio)
- Sub: "Plain-English guides, honest tool reality checks, and free little tools we've built for fun. No hype, no jargon, and I'll tell you when something's not worth the money."
- Buttons: "Start here" → /start-here · "See the Shed" → /shed
- Strip: "Latest from the blog" (3 cards) · "Free tool of the month" · "Watch on YouTube".
- Trust line near the footer: "Some links are affiliate links. If you sign up I may earn a commission, at no extra cost to you. I only list tools I'd point a mate to."
- Tone: warm, a bit funny, plain Aussie English. No forced tradie persona. Don't claim PJ is non-technical or an expert; let the experiments do the talking.

## 4. SEO foundations for the relaunch (no ranking guarantee)
Google decides rankings. This work only makes the pages crawlable, clear and worth clicking. Real traffic comes slowly, from useful posts and links people share.
1. **One topic per page**: every page gets its own title of about 60 characters or less, a meta description of about 120–160 characters, and one H1 that matches what the page is about. Rewrite home, about, blog, shed and start-here titles and descriptions for the new direction. The tradie wording goes.
2. **Redirects, not dead ends**: 301 old tradie URLs to their closest new page in _redirects, so existing links and anything Google has indexed carry over. Remove retired URLs from the sitemap and update lastmod.
3. **Pick one URL form**: use pretty URLs (/free-prompts, /privacy) everywhere, and keep canonicals, sitemap and internal links the same.
4. **Fix the build script**: make blog/build.py take a `title_tag:` and `description:` from post front-matter, so a rebuild doesn't revert hand-edited titles.
5. **Structured data**: keep BlogPosting (author, datePublished, dateModified). Add Person/Organization schema on About/Home with sameAs links to the real social profiles. Add a visible "Last tested" date to guides.
6. **Internal links**: each guide links to Start Here plus one or two related guides and the relevant Shed tool. Home links to the newest posts.
7. **Search Console**: confirm thataibloke.com is verified (status unknown in notes). Submit the new sitemap after launch, then watch real queries and impressions for 4–8 weeks before picking keywords. That replaces guessing at volumes.
8. **Speed and mobile**: the site is already static HTML on Netlify. Keep images compressed, set width/height, and use descriptive alt text on real screenshots.
9. **Affiliate links**: add rel="sponsored nofollow" to every affiliate link, with the disclosure beside the link (not just in the footer). ElevenLabs terms forbid using its mark in meta tags, alt text or schema to influence rankings, and that's a sensible rule for every brand.
10. **Content first**: one useful guide a week, each answering a question a real person would type, beats more pages. Blog options already going to PJ: ChatGPT for beginners (five everyday jobs); "I tried using AI to make [PJ's pick]"; what I wish I knew before paying for an AI tool. No test claims get written until PJ supplies what he actually did.

## 5. Affiliate shortlist (official pages, checked 10 Nov 2026)
Recommend only tools PJ actually uses or tests on camera. Commission must never decide the pick. Disclosure goes next to every link, and is spoken or shown inside videos (ElevenLabs requires that for video).
None of these pages explicitly says "Australia eligible"; none excludes it either. Payment is via PartnerStack, PayPal or Stripe, which normally covers AU. Confirm during sign-up.

| # | Tool (creative job) | Official commission / duration | Key rules / catches | Needs paid plan to join? | Apply link (checked HTTP 200) |
|---|---|---|---|---|---|
| 1 | **ElevenLabs** (AI voice, voiceovers, sound effects) | 22% of payments for first 12 months on Starter/Creator/Pro/Scale; 11% Business; none on enterprise. Paid via PartnerStack; commission becomes payable ~90 days after the referral's payment | Must be 18+ with an active ElevenLabs account (free is fine). No Google Ads or paid media on brand terms, no self-referrals, and only one account per person. Disclosure must sit beside every link and be in the video itself, not only in captions. A footer attribution line is required wherever the logo is used. Terms updated 10 Jun 2026 | No, a free account works | https://elevenlabs.io/affiliates → application https://dash.partnerstack.com/application?company=elevenlabsinc · terms https://elevenlabs.io/affiliates-terms · guide https://elevenlabs.io/affiliate-partner-guide |
| 2 | **Gamma** (AI slides, docs, one-page sites) | Official help article does not publish a rate. Commission is paid through PartnerStack. Recheck the rate and eligible plans in the dashboard and at https://gamma.app/partners (that terms URL returned Cloudflare 403 this run, so do not treat any third-party 25% figure as confirmed) | Manual approval for "brand alignment", usually 5–10 business days (official help). Help says anyone with an audience who is passionate about Gamma can apply (creators, founders, educators, community builders). Wait for approval before promoting | Not stated as required | https://gammaapp.partnerstack.com/?group=affiliates (also https://dash.partnerstack.com/application?company=gammaapp) · help https://help.gamma.app/en/articles/11048092-how-do-i-join-the-gamma-affiliate-program |
| 3 | **Descript** (edit video/podcasts by editing the transcript) | US$25 one-off per new Creator/Pro subscriber; 30-day window from first click; no renewal commission; paid monthly via PayPal/PartnerStack | Approval takes about a week by its page (up to 30 days per a search summary). No brand-term ads, no Descript name in handles/URLs, no unapproved discounts. Every post needs "ad" or affiliate disclosure. Descript may reuse your content and likeness in its marketing. The page says "Exciting changes coming", so recheck terms at sign-up | No, a free account is needed for the application | https://www.descript.com/affiliate → https://dash.partnerstack.com/application?company=descriptinc&group=affiliates · terms https://www.descript.com/affiliate-terms |
| 4 | **Runway** (AI video generation) — "Runway Rewards" | US$15 per new paid subscriber using your code; followers get 25% off; payouts 1st of month via Stripe; active partners get free Max plan | Starts as a 3-month pilot. Needs a free Runway account email, the country where your bank account is held, and full channel URLs (not handles). It's open to any audience size, including under 1,000 followers. There are no content quotas | No, a free account works | https://runway.com/rewards |
| 5 | **OpusClip** (long video → short clips for TikTok/Reels/Shorts) | 25% for up to 12 months (monthly plans) or one-off on annual; Essential/Pro; US$20 minimum; PayPal on the 15th | All paid ads are banned, including paid influencer posts. No coupon sites or unapproved discounts. The account is deactivated if the link gets no traffic in the first 6 months. The landing FAQ says "as long as subscribed", but the terms cap it at 12 months; the terms win | Not stated | https://www.opus.pro/affiliate · terms https://www.opus.pro/affiliate-terms |

Reserves (checked, if PJ prefers them):
- **VEED** (browser video editor, auto-subtitles): 20% on initial and recurring payments, bonuses up to 50%, free Pro plan + 3,000 credits, via Impact; manual approval. Page: https://www.veed.io/affiliate. Apply button goes to Impact https://app.impact.com/campaign-campaign-info-v2/VEED.brand, which redirects to a sign-up and returns 500 to plain curl; open it in a real browser. Duration of the recurring payments isn't stated.
- **invideo** (AI video from prompt): 50% of first monthly payment or 25% of first annual, not recurring; 120-day click window; via Impact https://app.impact.com/campaign-promo-signup/InVideo.brand. Page: https://invideo.io/make/affiliate-program/
- **Photoroom** (AI product photos): 20% on eligible plans, 30-day cookie, needs approved Awin account. https://www.photoroom.com/affiliates → https://ui.awin.com/merchant-profile/121800
- **Ideogram** (AI images with good text): Creators Club, which needs educational content on YouTube/X/IG/TikTok and active use; rewards not quantified. Form: https://docs.google.com/forms/d/e/1FAIpQLSeiOvWlXx175mlNby4vB72HLBYhBVShaOrslO9j9WhroiRmrA/viewform

Not available / skip for now:
- **Canva**: only via the Canvassador Program, which the official AU help page says is "currently closed for applications" (https://www.canva.com/en_au/help/canva-affiliate-marketing-program/ ; https://public.canva.site/canvassadors). Watch for reopening.
- **Leonardo.Ai**: programme closed 7 Apr 2026 (official help centre).
- **Suno**: suno.com/affiliate returns 404. Third-party listings mention an Impact programme, but I found no official page; unverified.
- **ChatGPT/OpenAI**: no public affiliate programme per Oct notes (help page now behind bot check; not re-verified).
- **Adobe Express / Firefly**: adobe.com returned 403 to fetch. A search extract says Express runs via Partnerize and Firefly has a waitlist; not verified, so recheck in a browser if wanted.

### What PJ needs before applying (each application is a submission and needs his OK)
- Which 3–5 tools he will genuinely use and show. Approval often depends on real content about the tool.
- A free account on each chosen tool. Use pj@thataibloke.com, matching the application email (ElevenLabs recommends this, and Runway requires it).
- Channel URLs to list: https://www.youtube.com/channel/UCS5ZDpKTMSRu4raFxxhPLlg (@ThatAIBlokeAU), https://www.tiktok.com/@thataibloke, thataibloke.com, plus Instagram/Facebook once set up. An honest audience estimate is needed; the channels are new.
- Payout details: PayPal and/or AU bank via PartnerStack, Stripe and Impact. Expect tax forms (W-8BEN as a non-US person) and possibly ID/KYC (ElevenLabs).
- Decide whether to apply now or after 2–4 videos/posts exist. Several programmes review the channel itself, so applying with zero content risks rejection.
- Commissions are taxable income; note it under PJ's ABN.

## 6. Order of work (proposed)
1. PJ approves the structure and copy direction, then I stage the redesign locally and share preview screenshots. Nothing goes live without his approval.
2. PJ picks a blog topic and gives his input, then I draft it, and he approves before it's published.
3. SEO fixes ship with the redesign: redirects, titles/descriptions, sitemap and the build.py fix.
4. Affiliate applications go out once there's some real content, with PJ approving each submission.
5. Free Shed tools come after that. Ideas to scope: a prompt builder for everyday jobs, an "is this AI tool worth paying for?" checklist, and a caption/hook generator for short videos. These would be static, client-side, with no API spend.

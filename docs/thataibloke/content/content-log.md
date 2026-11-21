# That AI Bloke content log

## 2026-11-10 — Lessons from five influential AI creators (AEST)
Research: `research/ai-creators-2026-11-10.md`. References: Matt Wolfe/Future Tools, Rowan Cheung/The Rundown, Ethan Mollick/One Useful Thing, Zain Kahn/Superhuman AI, Allie K. Miller. Evidence-backed shortlist, not a global ranking.
- Person-first homepage; two paths: useful guides and our creative builds.
- One reproducible experiment per guide: result, steps, time, AUD cost, failures, last-tested date and sources.
- Small genuinely tested tool shelf; distinguish third-party picks from original builds.
- Beginner trail and ungated before/after examples; quality over a giant directory or daily news volume.
- Weekly guide plus creative-build idea is a proposed editorial pattern, not a routine change; publishing/major actions need approval.
- Stand out through Aussie warmth, honest local costs/limitations, creative build-in-public learning; no generic AI-system selling. Credit sources, disclose commercial links and keep private family details out.
Status: research saved locally only; nothing published, purchased, subscribed to or messaged.

## 2026-11-10 — Site redesign brief + affiliate shortlist (AEST)
Research: `research/site-affiliates-2026-11-10.md`. Draft only; nothing published or applied for.
- Proposed nav: Home, Start Here, Guides, The Shed, About. Person-first copy; retire tradie sales pages with 301s.
- SEO: keep existing crawl basics, rewrite titles/descriptions, fix URL form and build.py, add Search Console after launch. No ranking guarantee.
- Shortlist to apply after PJ approves and has tested each tool: ElevenLabs, Gamma, Descript, Runway, OpusClip. Canva applications currently closed.

## 2026-11-10 — Beginner ChatGPT draft, affiliate answers, Shed tool concepts (AEST)
Drafts only, unpublished, no applications or accounts: `content/drafts/chatgpt-for-beginners-five-everyday-jobs.md`, `content/drafts/affiliate-applications-elevenlabs-gamma-descript.md`, `content/drafts/shed-free-tool-concepts-2026-11-10.md`.

## 2026-11-11 — Blog: "Before you pay for an AI tool: a 10-minute check" (AEST)
Status: **drafted, awaiting PJ approval**. Nothing published, linked, added to sitemap or deployed.
- Topic: "what I wish I knew before paying for an AI tool" option from `research/site-affiliates-2026-11-10.md` (no Monday plan topic logged yet). Reframed as a general 5-step check, no claims of PJ's own tests or private details.
- Markdown: `content/drafts/before-you-pay-for-an-ai-tool.md` (~1,100 words, meta 153 chars, category Tool reality checks).
- HTML: `/workspace/funnel/site/blog-before-you-pay-for-an-ai-tool.html`, built from the current live blog layout (latest release copy of the blog template) with a temporary `noindex` tag to remove on approval. Not in blog.html, sitemap.xml or _redirects.
- Sources cited inline: chatgpt.com/pricing, OpenAI data controls help, ACCC subscription traps release, ACCC consumer rights page, Justice Connect T&Cs guide, Apple AU cancel-subscription page (all fetched 11 Nov 2026).
- On approval: remove noindex, add to the live release site + Guides listing + sitemap, deploy via the usual Netlify flow.

## 2026-11-11 — On-page SEO pass: "Before paying for an AI tool" (AEST)
Status: **SEO applied to the draft only**. Still awaiting PJ approval. Nothing deployed. Live release sitemap, Guides listing and the live beginners guide were not changed.
- Draft markdown: `content/drafts/before-you-pay-for-an-ai-tool.md`
- Draft HTML: `/workspace/funnel/site/blog-before-you-pay-for-an-ai-tool.html` (noindex still on)
- Staging pack for the approved deploy: `seo/before-you-pay-2026-11-11/`
- Title (44): Before paying for an AI tool | That AI Bloke
- Meta description (143): A 10-minute check before paying for an AI tool: try the free version or free trial, read the AI subscription terms, check privacy, then decide.
- Google Search Console sitemap ping skipped: the old Google ping endpoint is deprecated, and no Search Console API or connector is set up.
On approval / deploy: remove noindex; copy the staged HTML into the live release site; add the staged `_redirects` line and sitemap `lastmod` of 2026-11-11; add the single staged sentence to the beginners guide (nothing else on that page); add the post to the Guides listing; then deploy via the usual Netlify flow.

## 2026-11-11 — Published: "Before paying for an AI tool: a 10-minute check" (AEST)
Status: **LIVE.** Deployed 11 Nov 2026, 11:17:52 AM Australia/Brisbane.
- Live URL: https://thataibloke.com/blog/before-you-pay-for-an-ai-tool
- Deploy id: `6af3c23d441c75c61299991d` (ready, production). Permalink: https://6af3c23d441c75c61299991d--thataibloke.netlify.app
- Rollback remains previous production `6af317c34a9e667ee37ec1a7`.
- Live checks: 59 passed, 0 failed. GSC sitemap ping skipped (deprecated endpoint; no Search Console connector).
- Title: Before paying for an AI tool | That AI Bloke
- Meta description: A 10-minute check before paying for an AI tool: try the free version or free trial, read the AI subscription terms, check privacy, then decide.
- Also live: Guides listing, sitemap lastmod 2026-11-11, and one back-link sentence on the beginners guide.
- Notes: `/workspace/thataibloke/reports/deploy-before-you-pay-2026-11-11.md` and `releases/before-you-pay-20261111-1118/DEPLOY-RESULT.md`.

## 2026-11-11 — Homepage line links to the new guide (AEST)
Status: **LIVE.** Deployed 11 Nov 2026, 11:38:38 AM Australia/Brisbane.
- Replaced only the outdated homepage sentence “A new guide is being drafted and is not up yet.”
- Final wording: “These are published posts. New guide: Before you pay for an AI tool, a 10-minute check.” linking to https://thataibloke.com/blog/before-you-pay-for-an-ai-tool
- Deploy id: `6af3c71be8244c7bf8be3c19`. Rollback remains `6af3c23d441c75c61299991d`.
- Live checks: 25 passed, 0 failed. Other pages unchanged by SHA. Homepage sitemap lastmod bumped to 2026-11-11.
- Appended to `/workspace/thataibloke/reports/deploy-before-you-pay-2026-11-11.md`.

## 2026-11-16 — Monday content plan (AEST)
Status: **proposals only, awaiting PJ approval.** Nothing drafted, published or spent.
- Blog topic: "Should you let AI buy stuff for you? A bloke's look at AI shopping agents". Angle: ChatGPT Wallet (launched 13 Nov 2026, US Pro users only; each purchase approved with Face ID/fingerprint) and Gemini doing food/ride orders (beta, UK/India/Japan) are coming; plain-English what it is, it's not in Australia yet, and a 5-point safety check for when it lands (spending limits, approve-every-buy, subscriptions keep charging, card disputes still apply). Pairs with the "Before you pay" guide. Sources: techcrunch.com/2026/11/13/chatgpts-new-wallet-lets-ai-agents-shop-and-check-out-for-you/, ppc.land (Gemini task automation, 12 Nov), thinkfacility.com (Wallet, 14 Nov). Re-verify on drafting.
- Tool idea: Caption Kitchen (from drafts/shed-free-tool-concepts-2026-11-10.md): browser-only caption workbench with platform character counts, hook line and copy button; no API spend. Effort: medium. (Invite Card Maker already live.)
- Last week: 3 posts went live (Before you pay 11 Nov, ChatGPT Business Hub 14 Nov, First AI agent 15 Nov). Saved notes only have /blog listing 58 views (vs 45 prior week), /shed 40; no per-post numbers saved. Site traffic is mostly ad-driven to /tradies (868).
- Competitor monitor: baseline was refreshed 07:11 today (sources.json checked_on 2026-11-16), so no separate diff this run; next real diff due next Monday.

## 2026-11-16 — Drafts for review: AI buying guide + Caption Kitchen (AEST)
Status: **drafted 16 Nov 2026, then approved and published the same day.** See the published entry below.
- Blog: "Should you let AI buy stuff for you?" Plain-English Aussie piece on ChatGPT Wallet (launched 13 Nov 2026, US ChatGPT Pro only) and Gemini food/ride task automation (beta in India, Japan, South Korea, the UK and the US). Includes a 5-point safety check and links to the live Before you pay guide. Facts re-verified from official pages on 16 Nov 2026.
- Markdown: `content/drafts/should-you-let-ai-buy-stuff-for-you.md` and the same file in the release drafts folder.
- HTML (noindex): staged only in `releases/content-blog-caption-kitchen-20261116-0847/site/blog-should-you-let-ai-buy-stuff-for-you.html`. Redirect exists in the staged `_redirects` for review. Not in `blog.html` or `sitemap.xml`.
- Caption Kitchen: browser-only caption workbench (`caption-kitchen.html` + `caption-kitchen.js`) added to the staged Shed index only. Live character counts for X (280 weighted), Instagram (2,200), TikTok (2,200 UTF-16), Facebook (count only; no official published limit) and LinkedIn (3,000). Hook line, hashtag handling, one-click copy. No API, no upload.
- Checks: 16 unit tests passed; 35 browser checks passed (links, counts, copy, 390px and desktop screenshots). Nothing deployed.
- Notes: `releases/content-blog-caption-kitchen-20261116-0847/REVIEW.md`.

## 2026-11-16 — Published: "Should you let AI buy stuff for you?" + Caption Kitchen (AEST)
Status: **LIVE.** Deployed 16 Nov 2026, 1:23:35 PM Australia/Brisbane.
- Live post: https://thataibloke.com/blog/should-you-let-ai-buy-stuff-for-you
- Caption Kitchen: https://thataibloke.com/caption-kitchen
- Deploy id: `6afa77334a480b196f80e8a1` (ready, production). Permalink: https://6afa77334a480b196f80e8a1--thataibloke.netlify.app
- Rollback remains previous production `6afa304841ec8fe3fabb3fe6`.
- Also live: Guides listing (new post first), homepage "New guide:" line, Shed index, sitemap lastmod 2026-11-16.
- Missed-call functions redeployed unchanged from the demo-alert release. Unsigned voice/sms POSTs still 403.
- Notes: `/workspace/thataibloke/reports/deploy-blog-caption-kitchen-2026-11-16.md`

## 2026-11-18 — Blog: "How to make AI sound like you, not a robot" (AEST)
Status: **drafted, awaiting PJ approval**. Nothing published, linked, added to sitemap or deployed.
- Topic: Monday's 16 Nov topic was already published and the other logged options were done or need PJ's own test results, so I picked a new beginner how-to. It draws on Chris's "sounds like you, not a robot" insight (17 Nov) and links to the one-line guide and Caption Kitchen. PJ can swap it out.
- Markdown: `content/drafts/make-ai-sound-like-you.md` (~1,050 words of prose, meta 151 chars, category Getting started). Five-step "style card" method plus a before/after example (clearly labelled as made up).
- HTML: `/workspace/funnel/site/blog-make-ai-sound-like-you.html`, built from the current live blog layout, with a temporary `noindex`. Not in blog.html, sitemap.xml or _redirects.
- Sources cited inline (fetched 18 Nov 2026): OpenAI Help "ChatGPT Custom Instructions" (all plans; Settings > Personalization; 1,500 chars Free/Go, 5,000 Plus/Pro) and OpenAI Help "Data controls in ChatGPT".
- No private details used. Sign-off "Cheers, PJ".
- On approval: remove noindex, copy into a new release, add to the Guides listing, homepage "New guide" line, sitemap and `_redirects`, then deploy via the usual Netlify flow.

## 2026-11-18 — Staged only: "How to make AI sound like you, not a robot" (AEST)
Status: **STAGED, not published.** Production left on `6afa973ea8a07e0bdaa32326`.
- Release pack: `releases/blog-sound-like-you-20261118-1146/` (based on current live site; noindex removed; Guides listing, homepage "New guide" line, sitemap and pretty URL ready).
- Not deployed: the visible follow-up messages were about the software checker, not an explicit OK to put this post live.
- Notes: `releases/blog-sound-like-you-20261118-1146/STAGED.md`.

## 2026-11-18 — Published: "How to make AI sound like you, not a robot" (AEST)
Status: **LIVE.** Deployed 18 Nov 2026, 11:47:49 AM Australia/Brisbane.
- Live post: https://thataibloke.com/blog/make-ai-sound-like-you
- Deploy id: `6afd03c199b5092d37d11151` (ready, production). Permalink: https://6afd03c199b5092d37d11151--thataibloke.netlify.app
- Rollback remains previous production `6afa973ea8a07e0bdaa32326`.
- Also live: Guides listing (new post first), homepage "New guide:" line, sitemap lastmod 2026-11-18 for `/` and `/blog`.
- Missed-call functions redeployed unchanged from the demo-alert / tradies-pricing payload. Unsigned voice/sms POSTs still 403. /tradies unchanged.
- Live checks: 40 passed, 0 failed.
- Notes: `/workspace/thataibloke/reports/deploy-blog-sound-like-you-2026-11-18.md`.

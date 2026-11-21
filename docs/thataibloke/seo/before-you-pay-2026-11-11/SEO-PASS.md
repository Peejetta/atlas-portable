# On-page SEO pass — Before paying for an AI tool

Date: 11 November 2026 (Australia/Brisbane). Draft only. Not deployed.

## Final title and meta description

- **Title (44 characters):** Before paying for an AI tool | That AI Bloke
- **Meta description (143 characters):** A 10-minute check before paying for an AI tool: try the free version or free trial, read the AI subscription terms, check privacy, then decide.

Both stay within the 60 / 155 character limits. The title uses the main search phrase and the same brand suffix as other guides. The description includes 'before paying for an AI tool', 'free trial' and 'AI subscription', and keeps the original meaning (try the free version or a free trial, then read the terms).

## What changed on this post

- One H1: "Before paying for an AI tool: a 10-minute check" (same meaning as the old "Before you pay..." heading).
- H2s tweaked to natural search phrases only. Body copy, examples, sources and claims are unchanged.
- Slug and canonical kept as `https://thataibloke.com/blog/before-you-pay-for-an-ai-tool` (already clean; changing it would create a new URL).
- Open Graph and Twitter tags completed, using the site's existing `https://thataibloke.com/og-image.png` (1200×630). Image alt: "That AI Bloke wordmark on a black background, with the line Simple AI admin setups for Aussie tradies."
- Article/BlogPosting JSON-LD with headline, datePublished `2026-11-11`, author `That AI Bloke`, and the canonical URL. No FAQ JSON-LD: the post is a 5-step check, not Q&A.
- No content images in the article. The header avatar keeps an empty alt, matching the rest of the site (the site name sits beside it).
- Internal links: ChatGPT beginners guide (already in the close), plus new natural links to `/evo` (EVO Lite, described only as a no-sign-up prototype) and `/shed` (The Shed). The existing link to the one-line prompt guide was left in place.

## Beginners guide back-link (staged, not applied to the live release)

It fits naturally after the existing photo-check sentence, because the beginners guide is about trying the free version:

> And if the free version starts to feel tight, use [Before paying for an AI tool: a 10-minute check](/blog/before-you-pay-for-an-ai-tool) before you subscribe.

Staged copy: `blog-chatgpt-for-beginners-five-everyday-jobs.html`. Nothing else on that page is changed. The live release file was left alone so this link cannot go out before the new post exists.

## Sitemap lastmod (ready, not added to the live sitemap)

Add on deploy, lastmod 2026-11-11:

`<url><loc>https://thataibloke.com/blog/before-you-pay-for-an-ai-tool</loc><lastmod>2026-11-11</lastmod></url>`

If the beginners sentence ships in the same deploy, bump that URL's lastmod from 2026-11-10 to 2026-11-11 as well. Also add the rewrite line:

`/blog/before-you-pay-for-an-ai-tool  /blog-before-you-pay-for-an-ai-tool.html  200`

The draft HTML still has `noindex`. Remove that on approval, and add the post to the Guides listing, before going live.

## Google Search Console sitemap ping

Skipped. Google deprecated the `google.com/ping?sitemap=` endpoint, and this workspace has no Search Console API or connector set up. After deploy, the sitemap can be submitted or recrawled in Search Console if that property is already verified.

## Files

- `/workspace/thataibloke/content/drafts/before-you-pay-for-an-ai-tool.md`
- `/workspace/funnel/site/blog-before-you-pay-for-an-ai-tool.html`
- `/workspace/thataibloke/seo/before-you-pay-2026-11-11/` (HTML, beginners staged copy, sitemap entry, redirects line)

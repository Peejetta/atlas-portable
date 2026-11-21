# getfifoready.com site audit

Crawled 17 Oct 2026, 7:20 pm AEST (Brisbane), read-only with curl. Raw HTML and extracted text are in /workspace/fifo-ready/crawl/ (text.txt has every page as plain text). Nothing was submitted, posted or bought.

## 1. What the site is right now

A free-first FIFO hub on Netlify. The core is free: role guides, a 3-minute "No-Replies Checker" (runs in the browser, captures nothing), a private application tracker (localStorage + CSV export), job-search links, interview prep and first-swing guides. The only paid thing is an optional **AUD $49 FIFO No-Replies Review** (a branded PDF of notes: likely bottleneck, 2-3 pathways, resume top-section notes, ticket check, 7-day plan; terms say "not a full resume rewrite").

### Pages found (all return 200)
Linked: /, /mining-roles, /role-underground-truck-operator, /role-nipper, /role-fifo-utility, /mine-sites, /fifo-jobs, /application-tracker, /explore-mining, /interview-prep, /resume-builder, /sample-review, /faq, /about, /pricing, /contact, /privacy, /terms, /refunds, /thanks, /thanks-community, /downloads/GetFIFOReady-Sample-No-Replies-Review.pdf.
Sitemap-only SEO pages: /how-to-get-fifo-job-australia, /fifo-entry-level-jobs-australia, /underground-mining-jobs-no-experience, /fifo-jobs-no-replies, /fifo-jobs-no-experience, /fifo-resume-no-experience, /fifo-utility-jobs, /mining-tickets-worth-it.
Custom 404 page works. No hard-broken internal pages found.

## 2. How money is (not) taken

- **There is no way to pay on the site.** No Stripe, Payhip or any checkout link anywhere in the HTML.
- Flow is: fill the review request form on the homepage (#review) -> /thanks says "We'll review it and send the next step within 48 hours. If it fits... we'll send the $49 payment link". So a buyer has to submit, wait up to 2 days, then get an email, then pay, then wait 2-3 more business days. Every step leaks buyers, and it depends on PJ replying fast while on paternity leave.
- Terms/Refunds/Privacy name **Payhip** as the processor, but there is no Payhip link on the site. The box only has Stripe links for That AI Bloke products (ops/stripe-payment-links.md), none for FIFO.
- analytics.js has a `begin_checkout` event wired up but there is no checkout to begin.
- Refunds page still describes a **"Digital Starter Kit"** download that is not sold anywhere. Leftover from an earlier offer.

## 3. Lead and email capture

Netlify Forms are set up properly (hidden form-name inputs + honeypot on all four):
| Form name | Where | Goes to |
|---|---|---|
| fifoready-no-replies-review | / #review | /thanks |
| fifoready-guided-journey | / (free 10-person 30-day cohort) | /thanks-community |
| getfifoready-community-interest | /explore-mining | /thanks-community |
| fifoready-contact | /contact | /thanks |

Problems:
- **The checker (main free tool, main Ads conversion) captures no email.** People get their result and leave. No way to follow up.
- No email list/nurture tool connected. No lead magnet download gated by email.
- The guided-journey form actively offers "No payment and no obligation to buy anything", a free programme competing with the paid one.
- Can't see from outside whether Netlify form notifications reach PJ's inbox. **PJ should check the Netlify Forms dashboard for old submissions nobody replied to.** Any unanswered review requests are the warmest leads he has.

## 4. Tracking and ads

- GA4 (G-W69L708R3F) and Google Ads (AW-18303013789) via gtag, consent-gated, with ad_storage always denied.
- **The only Google Ads conversion on the site (AW-18303013789/3yVSCPrSuNEcEJ2nx5dE, value $1) fires when someone completes the free checker.** So Google Ads was being told to find people who use free tools, and it did. It was never told about review requests or payments.
- Because ad_storage is always denied, Ads conversion data is thin and modelled anyway.

## 5. Copy and offer clarity (conversion issues)

The copy repeatedly talks people out of paying:
- Hero: "without paying to get started", "Core Journey Free to Use", "You do not need to buy anything to start moving forward".
- Paid offer is labelled "Optional personal help", "Optional Review", "only if you want it", "Use the free pathway first".
- The checker result ends with a tiny note: "Optional personal help is available only if you want another person to review your situation."
- Nav label for /pricing is "Optional Help" (footer only on most pages; homepage nav has no link to it at all).
- Disclaimers are repeated on every page and section (good legally, but the volume reads as nervous). One clear footer line plus one line near the offer is enough.
- No real testimonials or results anywhere (only a fictional sample). Understandable at zero clients, but it means zero social proof.

## 6. SEO basics

Good: every page has a unique title, meta description and viewport tag. robots.txt allows all and points to sitemap.xml. HTTPS, HSTS and security headers are fine.

Issues:
- **Canonical/URL mismatch:** internal links use clean URLs (/about) but canonicals and sitemap use .html (/about.html). Both versions serve 200, so Google sees duplicates. Pick clean URLs and update canonicals + sitemap.
- Canonical tag missing on /, /faq, /interview-prep, /resume-builder, /sample-review, /pricing, /contact and the SEO pages.
- **No og:image** on the homepage (and likely all pages). Links shared on Facebook/TikTok bio show a blank card. That matters since Facebook is a main channel.
- Thin pages: /fifo-jobs-no-replies, /fifo-resume-no-experience, /mining-tickets-worth-it, /fifo-utility-jobs, /fifo-jobs-no-experience are about 100-150 words each. Unlikely to rank.
- Title on /faq is overlong; homepage H1 and title are generic ("Free Practical FIFO Guidance") rather than a search term people type.

## 7. Broken links and inconsistencies

- **"Services" nav link points to /#features, which doesn't exist on the homepage.** Found on 13 pages: about, faq, interview-prep, resume-builder and all 8 sitemap-only SEO pages. It just lands at the top of the homepage.
- Navigation differs page to page (three or four different nav menus). Some show "Services", some "Optional Help", some neither.
- Homepage nav has no link to the offer or pricing page.
- Brand written as "GetFIFOReady" on site, "Get FIFO Ready" in drafts.

## 8. Mobile and speed red flags (from HTML)

- **Logo PNG is 427 KB but shown at 40x40 px on every page.** Biggest single speed issue on mobile. Should be a ~5 KB WebP/PNG.
- Founder photo 61 KB, fine. No `loading="lazy"` on images, no width/height attributes (layout shift).
- Homepage HTML is 40 KB with a lot of inline styles and inline JS. Not terrible, just messy to edit.
- Viewport tag present, hamburger menu present (inline onclick). No obvious mobile breakage from the HTML, but not tested on a real phone.
- Response times about 1.0-1.5 s from the box (Netlify edge cached), fine.

## 9. Dated or stale content

- Refunds page "Digital Starter Kit" section (product doesn't exist).
- Payhip named in policies, never used.
- "Join the first free guided applicant journey... up to 10 applicants" cohort. Unclear if still running. If not, it's stale; if yes, it competes with the paid offer.
- "New: Explore Mining" banner.
- Policies dated 15 July 2026, fine.

## 10. Box drafts vs live site (conflicts)

/workspace/funnel/ (funnel-plan.md, email-nurture.md, lead-magnet.html, linkedin-profile.md) is **all That AI Bloke** (tradie AI prompts, beehiiv, Cal.com). Not FIFO. Only the structure (lead magnet -> email -> offer) is reusable.

FIFO-related drafts: ops/marketing/getfifoready-landing.md, offers.md section 2, facebook-groups.md section B, fifo-cv-offer.png.

| Topic | Live site | Drafts | Note |
|---|---|---|---|
| What's sold | $49 review (notes only, "not a full rewrite") | $99 CV rewrite, $149 CV + cover letter | Completely different products |
| Where | getfifoready.com | thataibloke.com/fifo-cv (not deployed) | Splits the brand. Should live on getfifoready.com |
| Payment | Manual: form then payment link by email; policies say Payhip | "Pay and fill in a quick form", Stripe links TODO | Neither is live |
| Turnaround | 48 h to reply, then 2-3 business days | 48 h | 48 h is not realistic on paternity leave in 15-20 min windows |
| Free vs paid | Free-first, paid is "optional" | Paid-first, no free tools | Need one story: free tools lead into a paid rewrite |
| Claims | Very careful | "A CV that gets past the mining recruiters", "Stop getting ghosted by recruiters" | Draft headline implies an outcome. Reword |
| Employer | "Underground haulage and ERT worker in Queensland" | Names "Cannington mine" | PJ should decide whether naming the site is OK under South32 policy. Site is safer |
| Business name | "Operated by Peter James Adami, sole trader" | "Get FIFO Ready is a registered business name of Peter James Adami" | Confirmed registered (17 Oct 2026). Update the site footer to say so |
| Price | $49 | $99 / $149 | Both under market. Competitors around $200-700+ |
| Revisions | One clarification email | One round of tweaks | Fine, keep one round |

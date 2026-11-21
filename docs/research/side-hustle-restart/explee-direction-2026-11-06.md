# Explee look (6 Nov 2026 ~12:10 AEST). Public reads only, no signup.
Source: https://explee.com (WebFetch, 6 Nov 2026)

## What it is
AI agent for B2B cold email outreach. Give it your website and it "learns what you sell", scores buyer types
(demo: Event designers 92% fit...), picks decision-makers from "our database of 105M+ companies", writes personalised emails,
follows up, sends from Explee's own "pre-warmed mailboxes" (not your domain), and replies with your booking link.
FAQ: "Yes, if you sell to other businesses" (B2B only).

## Pricing (public; currency shown as "$", not labelled. Presumably USD, unconfirmed)
- "Finding leads is free, and each email sent costs about $0.04"; "$30 in free credits when you set up billing" (card required;
  "temporary $1 hold"); "$30 ... covers roughly your first 750 emails"; daily budget; "Pay as you go with no subscription".
- Page claims "~2–6 Warm leads, ~1 Meetings" per 750 emails; "median cost per hot lead is $9"; "From $1 per warm lead".

## Claims vs proof
- Homepage claims: 80M+ decision makers, own GPU cluster "covering 400M+ people", "97% inbox rate". Unverified marketing.
- Named testimonials with lead counts/cost per lead (e.g. PlotWeaver 409 hot leads $2.62/lead). Self-published, not independent.
- Independent reviews: none found (search). Product Hunt "Explee" page = unrelated animated-video product, no reviews
  (https://www.producthunt.com/products/explee). Third-party comparison describes it consistently
  (https://first10.dev/ai-tools-to-find-first-customers). That's a description, not a proof of results.

## Why it's compelling (product-design lessons)
1. Instant personalised preview: type your URL and see who it would contact, before paying.
2. Tiny, usage-based price (~4c/email, $30 free) with no subscription, so trying it feels low-risk.
3. Sells an outcome ("hot leads", "meetings") rather than software features.
4. It removes the painful setup (domains, DNS, warm-up) that rivals like Instantly/Apollo need, per the testimonial.

## What copying the core would require (why not for PJ)
- A lead database of decision-makers: licensed data (expensive) or scraping personal data (privacy/ToS risk).
- Sending infrastructure + deliverability (mailbox pools, warm-up, blocklist monitoring).
- Spam law: AU Spam Act needs consent/conspicuously-published-address rules, unsubscribe, sender ID; other countries differ.
  Privacy obligations for holding personal contact data. Abuse handling (customers spamming via your mailboxes).
- Ongoing per-email costs and LLM costs; support for deliverability issues. Funded rivals: Instantly, Apollo, etc.
- Same territory as the parked MeetingMate idea (cold-email outbound), only self-serve.
=> Building an analogue on A$500 / 7 h/wk isn't realistic. The transferable bit is the PATTERN, not the product.
- Cheaper cousin category (inbound-intent finders that scan public Reddit/X posts and draft replies the user sends) already has
  several rivals: First10 (free plan; $19/mo), Arena (from $8/mo), IntentHunter (from $29/mo), per first10.dev (self-interested source).
  Crowded, so not proposed.

## Direction
Small self-serve software with "paste X → instant useful free result → cheap pay-per-use" is a sound direction in principle.
It needs a narrow pain with observable buyers, plus a data source that's free/public and legal. No specific tool proposed yet.
Key question for PJ: what made it "cool as": (a) the instant "type your website, see results" demo, (b) the cheap pay-as-you-go
price, or (c) the idea of an AI that finds customers for small businesses?

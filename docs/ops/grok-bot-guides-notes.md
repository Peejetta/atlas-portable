# Grok Bot guides: notes for That AI Bloke (read 17 Oct 2026)

Source index: https://x.ai/bot/guides (all pages read fine with WebFetch)

## Guides read
- Founder-Led Sales (Simon Lackowski, 6 Oct 2026): https://x.ai/bot/guides/grok-bot-for-founder-led-sales
- Marketing (Josh Kim, 24 Sep 2026): https://x.ai/bot/guides/grok-bot-for-marketing
- Templates (Matt Palmer, 8 Sep 2026): https://x.ai/bot/guides/templates-for-grok-bot
- Work (Josh Kim, 24 Sep 2026): https://x.ai/bot/guides/grok-bot-for-work
- SDRs (Stefan Markarian, 24 Sep 2026): https://x.ai/bot/guides/grok-bot-for-sdrs
- Post-Sales (Blake Schuller, 24 Sep 2026): https://x.ai/bot/guides/grok-bot-for-post-sales
- Grok Bot 101 (Matt Palmer, 11 Sep 2026): https://x.ai/bot/guides/grok-bot-101

Listed but not read (less relevant): Performance Marketing, Recruiting, Legal Ops, Engineering, Support, Multiple Teams, Mobile App Dev, Designing Grok Bot, GTM, PMs. Slugs: /bot/guides/grok-bot-for-<name>, how-i-run-multiple-teams-of-grok-bots, designing-grok-bot-with-grok-bot.

## Patterns worth applying

1. KEEP / HOLD / DQ triage on every lead and gig (Founder-Led Sales)
   - KEEP = "Strong ICP fit, real signal, and a path in. Draft staged." HOLD = good fit but missing something like "why now". DQ = already active, already a customer or do-not-contact; "never drafts to these".
   - SDRs guide version: CLEAR (safe to stage) vs FLAG (needs a human decision). "CLEAR contacts keep moving. FLAGS stop."
   - Apply: add a triage column to gig-tracker.csv and lead-tracker.csv. Morning update only shows KEEP and FLAG items. Check trackers before drafting so nobody gets contacted twice.

2. Lead with the signal, not the product (Founder-Led Sales, SDRs)
   - "Draft a short first touch in my voice that opens with the signal, not with our product." "Signal beats title." "Warm history beats a cold template."
   - Apply: every proposal/outreach opens with the specific thing in their post or business (e.g. "saw you're after...", their reviews, their busy season). Warm paths (PJ's FIFO network, people who engaged on X) go first.

3. Follow-up cadence with a hard stop (Founder-Led Sales)
   - Outreach Bot stages "a 5 to 6 day follow-up cadence that stops after about 8 touches", reads the deal tracker first, skips active deals and do-not-contact. "The whole batch waits for my approval."
   - Apply: for tradie/bookkeeper outreach, a follow-up every 5-6 days, capped (we can cap lower, e.g. 3, for a sole trader). Next-touch date in lead-tracker.

4. One merged daily action list, quiet when nothing's new (Founder-Led Sales, Work, Post-Sales)
   - Founder Mode "merges every other Grok Bot's routines and automations into one daily action list." Work guide's Intel Scout formats items as "Source -> Why it matters -> one Do-this", "stay quiet when nothing is new, never invent". Inbox Manager escalates "~3 items that are both important and urgent".
   - Apply: 7am update format = (a) Needs your OK (max ~3, each with one-tap yes/no), (b) Done overnight, (c) Pipeline numbers. Each item: source -> why -> one action.

5. Unfinished promises + unanswered asks watch (Post-Sales)
   - Routines for "Unfinished promises" (things I said I'd do, linked to where) and "Unanswered asks" (messages sent with no reply where "the next move is mine"; "It never replies for me. Most runs are silent.").
   - Apply: track bids/outreach with no reply and any promise to a client (e.g. "free sample summary" for Ema), surface only when action is due.

6. Corrections twice = a saved rule (Founder-Led Sales, SDRs, Post-Sales)
   - "Feedback I give twice becomes a saved instruction." SDRs: "If the same problem happens twice, I update the instructions." Post-Sales: "The delta between the drafts and what is sent is shared as feedback" to the writing bot, plus a weekly "Self-improvement scan" (which routines got ignored, what was asked for by hand three times).
   - Apply: keep a voice/rules log; diff PJ's edits against drafts; weekly (e.g. Wednesday) self-review with yes/no proposals for PJ.

7. Weekly pipeline / win-loss digest (Founder-Led Sales, Marketing)
   - Fridays: "pipeline and win/loss digest", "stale next steps flagged, and a short list of commitments for next week". Mondays: check against incoming revenue. Marketing Analyst "recommends what to scale, cut, or test next" but doesn't change live spend.
   - Apply: Friday digest of bids placed/won/lost by platform and price, outreach reply rates, Stripe revenue; recommend what to double down on. Fits the "3 paying clients" goal.

8. Content feeds sales, staged not posted (Founder-Led Sales, Marketing)
   - Content Bot drafts posts, "anonymized case studies", weekly content calendar, "feeds proof points back" to outreach; "I post everything by hand." Social Bot hands anyone who engages to outreach "as a warm lead". Competitor watch closes with "one counterpositioning move" and "a content angle".
   - Apply: weekly content calendar; every won job becomes an anonymised proof point used in proposals; anyone who engages with X posts gets logged as a warm lead (drafted reply only with OK).

## Other notes
- Permissions start small; "Trust comes from delivered work" (Marketing). Matches our approval rules.
- Never auto-send is the common rule across Founder-Led Sales, SDRs, Work, Post-Sales.
- Founder-Led Sales Monday prompt: "Keep a list of accounts you've already covered and only report new ones. If nothing new matched, send one line saying so." Good for the daily gig hunt (dedupe against gig-tracker).
- Templates: templates are "a recipe, not a clone"; exclude secrets/personal memories; review details before installing anyone else's. Not much direct use for us now.
- Grok Bot 101: rules live in Settings > General > Agent as natural language; a review agent checks actions. Logging into a site with one bot makes it reachable by all bots.
- Post-Sales tip: start from a voice memo describing your day to build the system.

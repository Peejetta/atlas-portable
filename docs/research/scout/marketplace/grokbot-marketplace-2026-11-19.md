# Grok Bot marketplace scan, 19 Nov 2026 (Brisbane)

**Method:** SearchBotTemplates, SearchTeamBots and SearchPlugins weren't available to this subagent; calling them returned "not found". So I read the public catalog at x.ai/bot/marketplace instead: all 92 listings, each detail page, and each Add page. The share ids come from each listing's Add link (x.ai/bot/<id>), which resolves to grokbot://app/v1/bot-template?id=<id>. This is confirmed for Outbound Prospecting; the other ids use the same link pattern. Everything was read only, and nothing was installed or messaged.

**Not covered:** team bots, because SearchTeamBots wasn't available, and the plugin catalog, because SearchPlugins wasn't available. The catalog is mostly US/SaaS/B2B (CRM, Gong, Salesforce). Nothing is built for tradies, real estate, freelancing, bookkeeping/invoicing, digital products or newsletters, so the money-making fit is thin.

The full catalog with ids is in official-catalog-2026-11-19.json, saved alongside this file.

## Shortlist

| # | Template | Share id | What it does | Goal | Overlap | Verdict |
|---|---|---|---|---|---|---|
| 1 | AI Search Visibility (Adam Tanguay) | BFiw9Y7BzTQ-3jFBAro1X | Checks whether AI assistants and Google recommend you, and who they name instead | Money / That AI Bloke (a sellable "does ChatGPT recommend your business?" check for tradies and agents) | None | **Add (trial)**, or borrow the method into That AI Bloke as a paid audit offer |
| 2 | Outbound Prospecting (Krista Letz, Grok Bot Team) | i03IaF768-ielyzegoGye | Builds ICP prospect lists from the public web, with a source URL for every fact, and drafts first messages; sends nothing without a yes | Money / That AI Bloke | Overlaps That AI Bloke's sales work and the Apollo skills | **Borrow ideas** (source-URL-per-row rule, status pipeline new→meeting, Monday list top-up) |
| 3 | Site Audit (Shimecki) | _rzRrKKlUyBD3znUN5b3Q | Scored SEO/content/speed/accessibility/CRO/schema audit with P0/P1/P2 fixes, evidence URLs and a monthly diff | That AI Bloke (lead magnet: free audit of a prospect's site) plus the thataibloke.com and FIFO sites | Partly overlaps the weekly traffic/SEO report skill | **Borrow ideas** |
| 4 | Landing Page Copy Critic (Austen Allred) | 310Ny4COHBcdPGpC0I2P4 | Reads landing pages like a first-time buyer and drafts sharper headlines and CTAs; never touches the site | Money (conversion on the That AI Bloke and Get FIFO Ready pages) | None | **Borrow ideas** (run once on each funnel page) |
| 5 | Customer Proof Desk (Anoop Baliga) | AamPlGjd2lIdDv6seEMXR | Turns call notes into case studies and testimonials using word-for-word quotes; publishes nothing without a yes | That AI Bloke (social proof once the first clients, e.g. Chris, are live) | None | **Borrow ideas** later |
| 6 | Alfred (Robin Delta) | p7Gh6HIrfv4AGzIow6-9X | Audits your Grok Bot org for clear owners and no duplicate jobs, and recommends the smallest structure; changes nothing without an exact yes | Setup / efficiency | Partly overlaps The Researcher's past efficiency audits | **Borrow ideas** (one-off duplicate-jobs review across the 10 bots) |
| 7 | dr eggbot (Lauren Tan, Featured) | _jOdbfkB16zxu7MRcmReE | Designs tight Grok Bots (one job, anti-jobs, quiet when nothing's new); includes a weekly routine-healthcheck token/waste audit | Setup / usage | Overlaps existing standing rules | **Borrow ideas** (Monday quiet routine-healthcheck) |
| 8 | Video Edit Desk (X Freeze) | kGiyk73f5CF8XtBMIh0gW | Trims footage, cuts clips, burns in captions and exports platform-sized versions; never posts | Content (the "AI does the 90s" series) | Partly overlaps The Content Machine | **Skip for now**; add only if video volume grows |


Deep links (grokbot://app/v1/bot-template?id=<id>):

- [AI Search Visibility](grokbot://app/v1/bot-template?id=BFiw9Y7BzTQ-3jFBAro1X) — also https://x.ai/bot/marketplace/bots/ai-search-visibility
- [Outbound Prospecting](grokbot://app/v1/bot-template?id=i03IaF768-ielyzegoGye) — also https://x.ai/bot/marketplace/bots/pg
- [Site Audit](grokbot://app/v1/bot-template?id=_rzRrKKlUyBD3znUN5b3Q) — also https://x.ai/bot/marketplace/bots/site-audit
- [Landing Page Copy Critic](grokbot://app/v1/bot-template?id=310Ny4COHBcdPGpC0I2P4) — also https://x.ai/bot/marketplace/bots/landing-page-copy-critic
- [Customer Proof Desk](grokbot://app/v1/bot-template?id=AamPlGjd2lIdDv6seEMXR) — also https://x.ai/bot/marketplace/bots/customer-stories
- [Alfred](grokbot://app/v1/bot-template?id=p7Gh6HIrfv4AGzIow6-9X) — also https://x.ai/bot/marketplace/bots/alfred
- [dr eggbot](grokbot://app/v1/bot-template?id=_jOdbfkB16zxu7MRcmReE) — also https://x.ai/bot/marketplace/bots/dr-eggbot-v2
- [Video Edit Desk](grokbot://app/v1/bot-template?id=kGiyk73f5CF8XtBMIh0gW) — also https://x.ai/bot/marketplace/bots/best-video-editor

## Skipped (and why)
- **Sell Bot, Sequencer, GTM Prospecting, Signal Prospector, Lead Pipeline Desk:** these duplicate That AI Bloke and are built around a CRM (Salesforce, HubSpot or similar) that isn't in the current setup.
- **X Brief, Overheard, Cooper, last30days, Market Researcher, Competitor Watch:** these duplicate The Researcher (news, mentions and competitor watching). Overheard's "quiet on dead days" digest is the same shape as existing quiet routines.
- **SEO & AEO Desk:** a useful idea, but it needs Search Console or a keyword list. Revisit once the site has traffic.
- **Haggle Bot:** built around the Ramp spend tool, and the subscription work is already done.
- **dial bot:** places outbound Bland AI calls; it's a paid API, and cold calling carries Australian compliance risk.
- **Copy Humanizer, Clip Bot, Video Editor:** these overlap The Content Machine.

## Plugins/connectors seen on listings
Integrations named on listings: X, Slack, Notion, Linear, Gmail, Google Sheets, Google Drive, Google Calendar, Figma, Granola, Gong, HubSpot, Salesforce, Attio, Hunter, Clay, Mixpanel, Profound, Vercel and Remotion.
- **Possibly useful:** Google Sheets (lead lists), Hunter (email finding) and Profound (AI-answer visibility, which pairs with #1). I couldn't confirm price or availability because SearchPlugins wasn't available.
- **Already installed:** Gmail (x2), Google Calendar, X, Apollo, Upwork, Stripe, ElevenLabs, AgentMail, TubeAlfred and Adapter.

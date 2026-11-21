# Video notes: Use Grok Bot Better Than 99% of People (Full Course)

Researched 12 Nov 2026, evening, Australia/Brisbane. Research only: nothing was changed, and no bots were messaged.

- **URL:** https://youtu.be/1cWZ7Ekff6E (canonical: https://www.youtube.com/watch?v=1cWZ7Ekff6E)
- **Title:** Use Grok Bot Better Than 99% of People (Full Course)
- **Channel:** Greg Isenberg ([X-HANDLE-REDACTED])
- **Guest:** Ras Mic (X: [X-HANDLE-REDACTED], YouTube: [X-HANDLE-REDACTED]). Auto-captions often write this as "Ross Mike".
- **Published:** 11 Nov 2026 (TubeAlfred date)
- **Duration:** 48:31
- **Public counts as at about 10:10pm Australia/Brisbane, 12 Nov 2026:** 35,387 views, 624 likes, 40 comments
- **Transcript:** full English auto-generated captions via TubeAlfred `youtube_video_transcript` (1,272 segments, 0:00–48:30). No manual caption track was available. Names and tool spellings below follow the video description and common official forms where the captions are clearly wrong (Grok Bot, Ras Mic, Bezalel, Mobbin, Claude Code, Opus 5.5, Qwen).

Chapters from the description: Intro (0:00); Engineering Bot (1:55); Why use Grok Bot as an Orchestrator (7:57); Grok Bot + Claude Code (14:01); Security Checks (19:43); Designer Bot (21:54); Content Bot (31:12); Business & Finance Bot (37:19); Shopping Bot (42:41); Closing Thoughts (44:53).

## Summary

Greg Isenberg sits down with Ras Mic for a walkthrough of how Ras runs work and life through Grok Bot: as a personal agent, and as an orchestrator that hands engineering to Claude Code. Ras shows five areas — engineering, design, content ideation, business and finance, and shopping — plus the projects they shipped, including Pluto, Bezalel (he says about $200 MRR), a Rust trading app, and a Shopify store for his brother's clothing brand.

1. **One bot per serious project, one general engineering bot for random ideas, and delete the rest.** Ras likes Grok Bot's separate bots (each with its own context, skills and computer) more than a tangle of ChatGPT threads. Pluto, a Bible app and Bezalel each have a bot. A general engineering bot catches one-off ideas (he built a screenshot extension called Still in two prompts; it did not get its own bot). When a bot stops being useful, he right-clicks and deletes it. Permanent bots he keeps include IT (his machine fleet) and ML (local models).
2. **Talk in plain language, review the plan, then build.** For Pluto, he did not start with "build this". He gave the bot a friend's PDF plan and said "review this". It flagged risks and would not approve the plan unchanged. He pasted in his friend's comments, approved a revised plan, then said build it. He talks to bots the way he would talk to a person and no longer worries about fancy prompt engineering.
3. **Grok Bot orchestrates; Claude Code (Opus 5.5) writes the code.** He connects Grok Bot to Claude Code, often via a network of machines on Tailscale and T3 Code, or the easy way: ask the bot to log into Claude Code on its own computer. He uses simple instructions such as "build it out with Claude Code, Opus 5.5, and /goal if you need multiple sessions". He argues the $200/month Claude Code plan is worth $8,000–$12,000 in API credits while the subsidy lasts (his figure, not independently checked here). He prefers this over using Claude Code alone because the phone app feels good, he can review PRs or talk to a bot on speaker while driving, and the same surface can also handle business tasks (one project bot emailed a Canadian GPU provider about a discount and mentioned his YouTube audience without being asked).
4. **Lock the design before any code.** He collects inspiration from X and Mobbin, screenshots it, and has a design bot build a design system in Paper via the Paper MCP (fonts, colours, type, spacing, radii, buttons). He tweaks it, leaves comments in Paper, and tells the bot to address the comments. Only then does it generate code or a Shopify front end. Greg and Ras both say going straight to code creates "AI smell". Ras says his approval is required for design and for how things work. He is not affiliated with Paper; he just uses it. The same flow produced a Christian gothic Shopify storefront for his brother's clothing brand, and Bezalel's site (inspired by family.co, then adjusted).
5. **A YouTube bot for ideation, not full AI scripts.** Twice a day, at 9am and 5pm, it scans X (he says Grok Bot access to the X API feels close to unlimited) and sends three topics that fit his channel, each with source tweets, a title idea and resources. He does not take every idea. He usually scripts videos himself because "people prefer people". An editor bot helps him explore styles and turn rough notes into a brief his human editor can follow; he says no videos from that bot have gone live yet. Greg says he has been experimenting with Opus 5.5 to edit short-form, and some of those videos have gotten hundreds of thousands of views (Greg's claim, not independently checked here).
6. **An advisor bot, fed by finance bots, to fight shiny-object syndrome.** Ras runs ideas past an advisor. Finance bots connect to his accounts through a Grok Bot finance plugin that uses Plaid, so the advisor can see transactions and hold him to his goals. When he sent a real-estate listing, it advised against buying: it would pull cash from other goals, the seller wanted unrepresented buyers only, and the boiler and furnace were from 2009. Other bots scan Canadian government contracts and say which ones fit him. He likes this shared context: Claude Code sessions start cold, but Grok Bot can make engineering decisions with business context (it once reused a family design system from Paper without being asked).
7. **A shopping bot as an interface to the web.** It scans eBay daily for sealed GPUs. For a PS5 Pro, it emailed the seller, found it was a store in Ontario two hours away, gave Ras the number and a script, and bought it once he confirmed. It also found shoes for sciatica and emailed the list to his wife for approval.
8. **Security is thinner in what he would show.** Asked how he knows the shipped apps are secure, he said he runs an "obliterated" (guardrail-removed) model against serious apps, which he would not demonstrate. For everyone else, he would take the best model he has, run /goal, and ask for security checks, rewording in a new thread if the model blocks the request. He says this matters when payments or sensitive user data are involved, and matters less for a free Bible app with no login. Closing advice: think big, just ask the agent and try, and do it before the model subsidies end.

## Fit for PJ's setup

Current context, from `/workspace/scout/bot-context.md` (updated 11 Nov 2026; still names Social Butterfly) and nearby notes:

- PJ already runs a bot-per-job setup close to Ras's: That AI Bloke (personal-brand AI character and tradie/SMB AI admin offers; EVO Lite review is not live; a video-first re-plan is still only a proposal), The Content Machine (formerly Social Butterfly: drafts That AI Bloke content, mainly X, posts only with PJ's approval), FIFO Ready (funnel site, resume teardown/rewrite), The Freelancer, The DP Factory, DTADI, Side Hustle CEO, The Gate Keeper, BTC Accumulator, and The Researcher (light X/research, daily AI news, Grok Bot tips to PJ first).
- Rules that still apply: online only, under AUD500 to start, no income hype, PJ approves every post and live change, private family/roster/income details stay out of public content, and recent efficiency work cut routine frequency (research Mon/Wed/Fri, daily AI news around 8am).
- The Content Machine already drafts at 6am from `/workspace/social-butterfly/content-research/latest.md`. The Researcher already supplies sourced X angles and daily AI news. The 10 Nov video-first re-plan (clip briefs, then a repurpose pack) is still waiting on PJ and was not activated, in part because PJ had just asked to focus on X growth.

## Proposed changes (for PJ's approval only; not applied)

### 1. The Content Machine + The Researcher: add a 3-topic video pack to research that already runs, not a new twice-daily scan
- **Exact change:** In the existing Mon/Wed/Fri research file (and in the daily AI news when a story is genuinely filmable), include up to 3 video-topic cards in Ras Mic's format: source post and link, why it fits That AI Bloke, one title or hook idea, and 1–2 resources. The Content Machine may use those cards when PJ is ready to film. It should not auto-script the video (Ras's own rule: people prefer people) and nothing is posted without PJ's OK. Do not add 9am and 5pm X scans; that would undo the recent usage cuts.
- **Expected benefit:** Turns research PJ already pays for into filmable ideas, and supports the waiting video-first direction without a new routine.
- **Effort:** Low. A small addition to files and prompts that already exist. No new spend.
- **Money-soonest angle:** Better sourced clips and posts for That AI Bloke, which is how the paid tradie/SMB offers get seen. This is still marketing, not a direct sale.

### 2. FIFO Ready and That AI Bloke: lock a short design system before the next site or funnel change
- **Exact change:** Before the next FIFO funnel or That AI Bloke website/front-end change, save a short design-system note the bot must follow (type, colours, spacing, buttons, tone, and what not to copy). PJ comments and approves the design first; only then is code or a live page changed. Do not buy Paper or add a new MCP unless PJ later asks. The useful part of the video is the sequence, not the paid tool.
- **Expected benefit:** Fewer rebuilds and less generic "AI smell" on the two sites meant to convert FIFO rewrites and tradie/SMB setups.
- **Effort:** Low to medium. One reference file per site, plus a rule in the relevant bot. No spend if Paper is skipped.
- **Money-soonest angle:** These sites are already tied to paid offers (FIFO teardown/rewrite ladder, That AI Bloke packages). Cleaner, approved design should help conversion more than another side-project bot.

### 3. PJ (ops, with The Researcher to draft the list): one general scratch bot, permanent bots only for serious money work, delete or park the rest
- **Exact change:** Do a one-time review with PJ. Keep permanent bots for work that is active and money-tied (FIFO Ready, The Freelancer, That AI Bloke, The Content Machine, and so on). Use one general scratch bot for one-off experiments, the way Ras uses his general engineering bot for Still. Do not spin up a new permanent bot for a side quest. Delete or park bots that have stopped being useful, with PJ's OK. This is a review, not an automatic delete.
- **Expected benefit:** Less usage and less mixed context, which matches the efficiency audit already done.
- **Effort:** Low. One review. No spend.
- **Money-soonest angle:** Protects time and usage for FIFO, freelance gigs and That AI Bloke client work, instead of letting new idea-bots pile up.

### 4. The Content Machine: turn a raw clip into an edit brief in plain English
- **Exact change:** When PJ records a phone or screen-recording clip, The Content Machine drafts an edit brief for his approval: hook in the first 2 seconds, suggested cuts, on-screen text, and what to drop. No auto-publish, no income claims, and no full AI script unless PJ asks. This overlaps the 10 Nov video-first re-plan, which is still only a proposal; if PJ later approves that re-plan, fold this into it rather than adding a second workflow.
- **Expected benefit:** Ras's editor-bot idea, sized for PJ (he does not appear to have a separate human editor on staff): faster, clearer clips without pretending the bot is the on-camera talent.
- **Effort:** Low, once there is a clip to work from. No new spend.
- **Money-soonest angle:** Only pays off if PJ is actually filming. If he is still X-first, proposal 1 is enough and this can wait.

## What does not fit (do not implement)

- **Claude Code at $200/month, Tailscale fleets, overnight unattended builds, or auto-emailing vendors.** The subscription is probably under AUD500, but it is recurring, PJ just cut usage, and it is not the shortest path to FIFO or freelance cash. Autonomous emails also break the "PJ approves every send" rule.
- **Plaid / bank-connected finance bots, and a shopping or eBay bot.** Too sensitive, and not tied to current offers. Side Hustle CEO and The Researcher already score ideas; an advisor that can see bank transactions is not worth recommending here.
- **Security via "obliterated" (ungoverned) models, or prompt-rewriting to get around model blocks.** That is not something to copy. For any app that takes payments or personal data, stay with normal, approved security review and PJ's existing Gate Keeper rules.
- **Income or reach claims from the video** (Bezalel's $200 MRR, $8,000–$12,000 of Claude credits, Greg's "hundreds of thousands of views") should not be reused in That AI Bloke content.

## Gaps

- Captions are auto-generated only, so a few names, product titles and tool names are messy in the raw transcript. Official or description spellings were used where the intended word was clear. Nothing in the summary was invented to fill a gap.
- TubeAlfred `youtube_video_get` and `youtube_video_transcript` were used. Related videos and channel-about were not fetched.
- Ras's Claude-credit, security-model and short-form-view claims were not independently verified.
- Other bots' live routine lists are still not fully readable from this workspace, so proposals are written for PJ to approve and the named bot to apply.
- `/workspace/scout/bot-context.md` is a day behind on the Social Butterfly → The Content Machine rename.

## Sources

- TubeAlfred `youtube_url_resolve`, `youtube_video_get`, and `youtube_video_transcript` for https://youtu.be/1cWZ7Ekff6E
- Video description (chapters, key points, and Ras Mic / project name spellings)
- `/workspace/scout/bot-context.md`, `/workspace/social-butterfly/content-research/latest.md`, `/workspace/social-butterfly/video-first-replan-2026-11-10.md`

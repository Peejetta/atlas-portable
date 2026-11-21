# EVO Lite — one-page plan
Drafted 10 November 2026, Australia/Brisbane time. Planning only. No build, no deploy, no accounts, no spend.

## The idea
**EVO** is a little Aussie AI sidekick you raise by doing real, everyday AI jobs. This first version is **EVO Lite**.

The full Project EVO idea — logins, a database, a live AI chat, character classes and a four-week build — is parked. Lite tests whether the game is fun first. It is a static page on thataibloke.com, in the same house style as The Shed and the Invite Card Maker: cream page, dark ink, coral kickers, plain English, and honest about being a prototype.

## Core loop
Built for a five-minute burst on a phone. No sign-up.

1. Name your sidekick.
2. Pick one short quest.
3. Do the job yourself in a free AI chat (ChatGPT or similar) or an existing Shed tool.
4. Check in honestly: *I did this*, *Not yet*, or *Skip for now*.
5. Earn XP, maybe a badge, and watch the sidekick change look at a couple of milestones.
6. Download a PNG card of their name, look and level if you want.

We trust people. No fake verification, no evidence upload, and no XP for just opening a page. Each quest can only be ticked once. If they wander off, the sidekick waits and picks up where they left off. It never nags.

## Starter quests
Eight already have a home on the site. Two stay locked until a new guide exists.

1. **First go** — Try the Start Here packing-list prompt in a free AI chat. → [Start Here](https://thataibloke.com/start-here)
2. **Tonight's dinner** — Plan a few meals from what's in the fridge, without invented ingredients. → [ChatGPT for beginners](https://thataibloke.com/blog/chatgpt-for-beginners-five-everyday-jobs)
3. **The awkward email** — Draft a short, polite email, then check names and facts before sending. → same beginner guide
4. **Make it make sense** — Turn a confusing letter or form into plain English, private details left out. → same beginner guide
5. **Ask first** — Add the "ask me 3 questions" line and see how the answer changes. → [The one line that makes any AI answer better](https://thataibloke.com/blog/one-line-better-ai-answers)
6. **Write it once** — Use the four-part prompt (who, what, facts, tone) on a real job. → [A prompt that doesn't need five rewrites](https://thataibloke.com/blog/prompt-that-doesnt-need-rewrites)
7. **Spot the fake** — Run the two-minute check on a photo or video before you share, buy, or pay. → [Is this photo real?](https://thataibloke.com/blog/is-this-photo-real)
8. **Send the invite** — Lay out a birthday, barbie or catch-up card. → [Invite card maker](https://thataibloke.com/invite-card)
9. **A caption that sounds like you** — Write three short captions for a real photo, then change the last line so it sounds like you. → *needs new post* (Start Here lesson 3 can stand in)
10. **Don't send it yet** — Take any AI draft from an earlier quest and check it like you'd check a mate's work. → *needs new post*

A later optional quest could point at the older tradie prompt guide, for people who actually have that paperwork. It stays out of the starter ten so the first play doesn't lean on a forced tradie persona.

## Evolution, badges and the share card
Three looks, all CSS/SVG. No 3D, no paid art, no image API.

- **Spark** — a small glowing mate, just getting started.
- **Apprentice** — grows a bit of shape after a milestone quest and enough XP.
- **Local Legend** — a prouder look once the starter pack is done.

A few badges are enough: Dinner Planner, Email Sorter, Photo Spotter, Invite Sender, and one for finishing the set. The share card is a PNG drawn in the browser (same idea as the Invite Card Maker): sidekick, name, stage, level, and a That AI Bloke mark. People download it and post it themselves. Nothing is auto-posted.

## Personality
Scripted lines in a knockabout Aussie voice: curious, a bit cheeky, encouraging, never smug. Borrow the useful traits from the longer EVO chat — curiosity, humour, support — and leave "ambition" quiet so it doesn't push. It can feel like a character. It must not pretend to be alive, have feelings, or miss you. No guilt notifications, no "I'm lonely", no punishment for being busy. A couple of dozen written lines, tied to quests and stages, are plenty for v1.

## Privacy
The sidekick's name, progress and any optional note stay in this browser's `localStorage`. They are not sent to us. Clearing site data, or switching phones, wipes the lot, so the page should say that clearly and include a simple export/import file for a backup. The share card is drawn on the device.

The site already loads Google Analytics, so we may see that the EVO page was viewed, not a name or which quest was ticked. If a quest sends someone into ChatGPT or another chat tool, that chat is the other service's, not ours — same warning as Start Here and the privacy page: don't paste passwords, bank details, medical records, or other people's private messages.

## Out of scope for v1
Logins, a database, any AI API or live chat, a paid tier, push or email reminders, quest verification, classes or skill trees, multiplayer, voice, a native app, and the unbuilt Caption Kitchen or comic maker.

## How we'd build it
A static HTML/CSS/JS page that reuses the live `styles.css`, header and footer. Suggested URL: `/evo`, listed under Built here on [The Shed](https://thataibloke.com/shed) and labelled a prototype. Same pattern as the Invite Card Maker.

Build it in a **separate PR** on `Peejetta/turbo-octo-couscous` with the cloud agent. Review only: screenshots, a mobile pass, and a privacy check. No merge and no Netlify publish until PJ approves. Leave the Digital Employees work in PR1 alone.

**Effort:** a long weekend for a playable review build, then a short polish pass on the looks, the share card and the phone layout. About three to five focused sessions, not a four-week project. No new accounts and no API bills.

## Content angles
Good "watch me build a game" videos: naming the sidekick, the first dinner or invite quest, the evolution reveal, and holding up the share card. Film the real build and a real playthrough. Don't invent player numbers.

## How we'd know it's working
We cannot see inside someone's browser, so we should not pretend we can count "players" or completion rates. Honest signals only: EVO page views and return visits in the analytics we already have; clicks through to the guides and the Invite Card Maker; people posting the share card or mentioning it; a few mates trying it; and one straight question to testers — "Would you mind if your sidekick disappeared tomorrow?" If those stay quiet after a fair go, we don't scale it. We also don't invent a success story.

## Later (v2), only if Lite is actually used
Live AI chat, accounts so progress survives a new phone, more quests as new guides and tools land, later evolution stages, and a paid tier if people ask for one. Costs, logins and any price would need a separate approved plan.

# Codex brief: build EVO Lite (review-only static prototype)

Work only inside this folder. The live production copy you must match is in `site/`. You are building a review prototype, not publishing anything.

## Goal
Add a playable static page at `site/evo.html` (plus any extra JS/CSS/SVG assets you need, e.g. `site/evo.js`, `site/assets/evo-*.svg`) for That AI Bloke. URL path is `/evo`. It must work well on a phone (390px wide) in a five-minute burst, with no sign-up.

Follow the product plan in `evo-lite-plan-2026-11-10.md` in this folder. If this brief and the plan conflict on file scope, this brief wins. If they conflict on product behaviour, the plan wins except where this brief gives concrete numbers (XP, thresholds, quest URLs) that the plan left unspecified.

## Allowed file changes
You MAY:
- Create `site/evo.html` and any new supporting assets used only by EVO (`site/evo.js`, `site/evo.css`, `site/assets/evo-*.svg`, etc.).
- Edit `site/shed.html` only to add one "Built here" listing for EVO, clearly marked as a prototype. Keep the existing Invite card maker paragraph unchanged.
- Edit `site/_redirects` only to add this rewrite, keeping every existing line:
  `/evo  /evo.html  200`

You must NOT:
- Edit any other existing page, `styles.css`, `site.js`, `sitemap.xml`, `index.html`, blogs, `netlify.toml`, `robots.txt`, or images already in `assets/`.
- Deploy, push, merge, call Netlify, spend money, or open a PR.
- Add any AI API calls, network calls for game logic, analytics events beyond the same Google Analytics snippet already used on other pages, or any server-side code.

Reuse the live `styles.css` by linking `/styles.css`. Page-specific CSS can live in a `<style>` block in `evo.html` or in a new `evo.css`. Reuse the exact header and footer markup already used on `site/invite-card.html` and `site/shed.html` (same logo, nav, footer, GA snippet, `site.js`). Link `/styles.css` and `/site.js` the same way. Do not duplicate or rewrite the global stylesheet.

## House style
Cream page (`--bg #fbfaf7`), dark ink, coral/orange kickers (`#ffb38f` on dark heroes, `--accent2` otherwise), plain English, `lang="en-AU"`. Look at `invite-card.html` and `shed.html` for the pattern: sticky header, dark hero with kicker + h1 + lead, then a light section with cards/forms, then the standard footer. Use existing classes (`wrap`, `kicker`, `lead`, `note`, `btn`, `btn alt`, `btn-row`, `card`, `hero`, `badge`) wherever they fit. Be honest that this is a prototype. Do not use the old review-copy phrase "This review copy is not a claim that it is published." or "The Shed · review".

Suggested title: `EVO Lite | That AI Bloke`
Canonical: `https://thataibloke.com/evo`
Kicker can be "The Shed · prototype" or similar.
Lead should explain in one or two sentences: a little Aussie AI sidekick you raise by doing real everyday AI jobs; no sign-up; everything stays in this browser.

Keep PJ's private family, income, roster and background details out of all new copy. The existing public footer (name, Gold Coast, email, ABN) may stay as on other pages.

## Core loop (must all work)
1. Name the sidekick (required, short, stored locally). Let them rename later.
2. Show the ten starter quests. Person picks one.
3. The quest tells them to do the job themselves in a free AI chat (ChatGPT or similar) or an existing Shed tool, via a real on-site link.
4. Check in honestly with three choices: **I did this**, **Not yet**, or **Skip for now**.
5. "I did this" can be chosen only once per quest. It awards XP, may unlock a badge, and may change the sidekick's look. Opening a quest or following a link awards nothing.
6. "Not yet" leaves the quest open, no XP.
7. "Skip for now" awards no XP, does not count as completed, and the quest can still be completed later.
8. If they leave and come back, progress resumes from `localStorage`. The sidekick never nags, never says it missed them, never pretends to be alive or have feelings, and never punishes being busy.
9. They can download a PNG share card drawn in the browser (name, look/stage, level, That AI Bloke mark). Nothing is auto-posted.
10. Privacy: say clearly that the name, progress and any optional note stay in this browser's `localStorage`, are not sent to us, and that clearing site data or switching phones wipes the lot. Offer a simple JSON export/import backup, and a reset that asks for confirmation first.
11. Same privacy warning as Start Here: if they use ChatGPT or another chat tool, that chat is the other service's; don't paste passwords, bank details, medical records, or other people's private messages. Google Analytics may see that the page was viewed, not a name or which quest was ticked.

## Quests (use these exact titles, jobs, and hrefs)
All hrefs must point at real pages that already exist in `site/`. Use site-relative paths (the rewrite form, not the `.html` filename), matching the rest of the site:

1. **First go** — Try the Start Here packing-list prompt in a free AI chat. → `/start-here`
2. **Tonight's dinner** — Plan a few meals from what's in the fridge, without invented ingredients. → `/blog/chatgpt-for-beginners-five-everyday-jobs`
3. **The awkward email** — Draft a short, polite email, then check names and facts before sending. → `/blog/chatgpt-for-beginners-five-everyday-jobs`
4. **Make it make sense** — Turn a confusing letter or form into plain English, private details left out. → `/blog/chatgpt-for-beginners-five-everyday-jobs`
5. **Ask first** — Add the "ask me 3 questions" line and see how the answer changes. → `/blog/one-line-better-ai-answers`
6. **Write it once** — Use the four-part prompt (who, what, facts, tone) on a real job. → `/blog/prompt-that-doesnt-need-rewrites`
7. **Spot the fake** — Run the two-minute check on a photo or video before you share, buy, or pay. → `/blog/is-this-photo-real`
8. **Send the invite** — Lay out a birthday, barbie or catch-up card. → `/invite-card`
9. **A caption that sounds like you** — Write three short captions for a real photo, then change the last line so it sounds like you. Dedicated post is not live yet; stand-in is Start Here lesson 3. → `/start-here` (mention the stand-in in the quest copy)
10. **Don't send it yet** — Take any AI draft from an earlier quest and check it like you'd check a mate's work. Dedicated post is not live yet; stand-in can be Start Here's "ask properly, then check the answer" lesson. → `/start-here` (mention the stand-in)

Do not link to missing pages. Do not lean on a forced tradie persona in the starter ten. An optional later tradie quest stays out.

## XP, levels, evolution, badges
Use these concrete rules (the plan left the numbers open):

- Starting state: unnamed until they submit a name; XP 0; Level 1; look = **Spark**; no badges.
- Each quest completed with "I did this" awards **10 XP**, once only. Max 100 XP.
- Level = `1 + floor(XP / 20)`, so levels 1–6 (0 XP → L1, 20 → L2, … 100 → L6).
- Looks, all CSS/SVG (no 3D, no paid art, no image API), clearly different from each other:
  - **Spark** — default; a small glowing mate, just getting started. Until Apprentice unlocks.
  - **Apprentice** — unlocks after **3** quests have been completed with "I did this" (30 XP). Grows a bit of shape.
  - **Local Legend** — unlocks when **all 10** quests are completed with "I did this". A prouder look.
- Badges (award on the matching "I did this", and show them on the page and the share card when earned):
  - **Dinner Planner** — quest 2
  - **Email Sorter** — quest 3
  - **Photo Spotter** — quest 7
  - **Invite Sender** — quest 8
  - **Starter Pack** — all 10 completed
- Show current XP, level, stage name, and a simple progress cue (e.g. XP toward the next level, or quests completed).

## Personality
Include a couple of dozen scripted lines in a knockabout Aussie voice: curious, a bit cheeky, encouraging, never smug. Tie them to naming, quest start, "I did this", "Not yet", "Skip for now", badge unlocks, and the three stages. Borrow curiosity, humour and support. Leave "ambition" quiet so it does not push. It can feel like a character. It must not pretend to be alive, have feelings, or miss you. No guilt, no "I'm lonely", no punishment.

## Share card
Draw a PNG in the browser (canvas, same idea as the Invite Card Maker in `invite-card.html`): sidekick look, name, stage, level, earned badges, and a That AI Bloke mark. Download on the device. Do not auto-post. Works without a network request.

## Backup and reset
- Export: download a JSON file of the local progress (name, XP, completed/skipped quests, badges, optional notes, version field).
- Import: file picker that restores a previously exported file; validate reasonably and confirm before overwriting.
- Reset: confirm, then clear this page's `localStorage` key and return to the name-your-sidekick state.
- Use a dedicated storage key, e.g. `thataibloke-evo-lite`. Do not touch any other keys.

## Shed listing
In the Built here column of `shed.html`, after the Invite card maker paragraph, add one short paragraph with a link to `/evo`. Name it EVO Lite (or EVO) and clearly mark it a prototype. One or two sentences: raise a little Aussie sidekick by doing everyday AI jobs; progress stays in this browser; it is a prototype. Do not present it as a finished product or invent player numbers.

## Quality bar
- Accessible enough: labelled form controls, button types, visible focus (existing CSS already has focus styles), `role="status"` for check-in feedback, keyboard usable.
- No console errors on load or during the core loop.
- Readable and usable at 390px width: no horizontal overflow, tap targets usable, sidekick and quests visible without a broken layout.
- Vanilla HTML/CSS/JS only. No build step, no bundler, no framework, no npm dependencies for the page.
- Do not invent usage metrics, testimonials, or "players".
- When you are done, write a short `BUILD-NOTES.md` in this folder listing the files you created or changed, and how to play the core loop.

Do not deploy. Stop after the files are written and the notes are saved.

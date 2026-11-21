# EVO Lite review prototype

Created `site/evo.html`, `site/evo.css`, and `site/evo.js`. Added one prototype listing after the unchanged Invite card maker paragraph in `site/shed.html`, and appended the `/evo` rewrite in `site/_redirects`. Created this notes file. No deployment, push, PR, dependencies, or API calls.

## Play

Serve `site/` as a static folder and open `/evo.html` locally (or `/evo` with the supplied rewrite). Name the sidekick, open a quest, follow its on-site guide, do the job in a free AI chat or the Invite card maker, then return. “I did this” awards 10 XP once; “Not yet” keeps it open; “Skip for now” parks it without XP. Rename anytime. Optional notes save locally. Download a PNG card, export/import a JSON backup, or reset with confirmation under Backup, privacy & reset.

## All ten quests are playable

Quests 9 and 10 use their existing `/start-here` stand-in links and retain the stand-in labels in their job copy. Both support notes and all three check-in choices, just like the other quests. Completing all ten through “I did this” earns 100 XP, Level 6, Local Legend and the Starter Pack badge. No backup import is needed. Existing progress resumes without migration.

Follow-up changes are limited to `site/evo.html`, `site/evo.js`, and this notes file. No CSS changes, deployment or push.

## Checks

- JavaScript syntax check passed.
- Node-based DOM stub checks passed: naming gate, no XP for skipping/not-yet, repeat completion protection, all ten quests completed through their normal button handlers, 100 XP / Level 6 / Local Legend / Starter Pack, three-quest evolution, all five badges, repeat-completion protection, skip/not-yet behaviour for quests 9 and 10, notes enabled, and persistence of completed progress. Existing backup validation checks passed in the initial build.
- All quest rewrite destinations exist locally.
- Exact shared header/footer/site.js markup verified against Invite card maker. Existing tracked changes are limited to the permitted Shed paragraph and redirect line.
- CSS uses a single column on phones, wrapping controls and fluid canvas sizing. A real 390px visual check, browser console/core-loop check, PNG download and import file-picker smoke test remain unverified: installed headless Chrome failed to launch with a container socket permission error. No claim of a completed browser test.
- Game data uses only `thataibloke-evo-lite`; XP and badges are derived from completion. Import validates version, name, quest IDs, duplicate/conflicting state, XP, badges and bounded notes before confirmation. Storage failures show an export-backup warning.

## Review-only polish pass

Changed only `site/evo.html`, `site/evo.css`, `site/evo.js` and these notes in this pass. Replaced the blob canvas with an original inline SVG mate: a smaller glowing Spark, larger Apprentice in reflective hi-vis, and largest Local Legend with a broad-brim hat and sunnies. Shared SVG geometry and embedded stage styles supply the static, offline 900×1100 PNG export. Added gentle idle/blink and one-second level/evolution celebrations, disabled under reduced motion.

Made the mobile companion sticky below the measured site header, tightened the hero, wrapped badge chips with gaps, and compacted quests into a single-open accordion with short statuses. The next incomplete quest opens after naming/loading/completion; completed actions are hidden and notes use a nested collapsed control. Reset clears open quests and naming opens the first quest again. Added distinct lines for every quest’s opening/completion, stage-specific responses, quest-specific wait/skip replies, and more naming, badge and level lines. Existing rules, links, stand-in descriptions, storage key, validation, privacy text and shared header/footer remain intact.

Validation: `node --check site/evo.js` and `git diff --check` passed. A Node DOM-stub exercise passed naming, skip/not-yet without XP, all ten normal completions, duplicate protection, XP/levels, stage transitions, all five badges, hidden completed actions, next-quest expansion, reset and restart. Browser launch was not retried because of the previously recorded container failure, as the polish brief permits. Actual 390px rendering, CSS motion and PNG raster/download remain browser checks for review; no claim of visual verification. No deployment, push, merge, dependencies, paid art or AI API calls.

## Focused mobile/share-card follow-up

On screens up to 849px, shortened the hero and tucked away its second supporting paragraph. Named/returning players now see a small Rename button instead of the full form; opening it restores the existing naming controls, and saving collapses it again. Unnamed players still get the visible naming form. Moved the PNG button and note after the quest column on mobile and tightened the quest introduction. Desktop retains its full naming form and companion-column share controls. Sticky companion, quest accordion, game rules and quest content are unchanged.

Added `.celebration-stars { opacity: 0 }` inside the SVG’s embedded styles so cloned PNG artwork has no static celebration stars; the page’s CSS animation still overrides opacity during celebration. Changed only the three EVO files and these notes. `node --check site/evo.js` and `git diff --check` passed; no browser run, deployment or push.

## FIX-SHIP follow-up

Hidden the nose only for Local Legend through the SVG’s embedded stage styles, also used by PNG export; Spark and Apprentice retain it. Replaced the quest introduction and separate note with one short instruction retaining self-completion, the once-only 10 XP check-in and quests 9–10’s Start Here stand-ins. Mobile quest lists now start collapsed after naming/loading/check-in so the overview fits; tapping still opens a single quest. Desktop keeps automatic next-quest expansion.

Validation: headless Chrome at 390×844 showed two complete quest rows for a named player in the initial viewport. Browser checks passed stage-specific nose visibility, mobile opening/completion for 10 XP, saved progress, mobile Rename, desktop next-quest expansion and no JavaScript errors. `node --check site/evo.js` and `git diff --check` passed. Changed only `site/evo.html`, `site/evo.js` and these notes; no deployment, push or merge.

Follow-up: restored automatic next-incomplete-quest expansion on mobile and desktop; nose fix and trimmed intro unchanged. JavaScript syntax and diff checks passed; no deploy or push.

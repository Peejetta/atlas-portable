# Codex brief: EVO Lite polish (still review-only)

Work only inside this folder. Do not deploy, push, merge, spend money, or edit any existing site page except `site/evo.html`, `site/evo.css` and `site/evo.js` (plus a new asset under `site/assets/evo-*` only if truly useful; prefer inline SVG in the HTML/JS so the page is self-contained). Update `BUILD-NOTES.md` with what changed.

This is a polish pass on the already-working EVO Lite prototype. Keep the game rules, quests, hrefs, XP (10 per completion, level = 1+floor(XP/20)), badges, stages (Spark < 3 completions, Apprentice at 3–9, Local Legend at 10), localStorage key `thataibloke-evo-lite`, export/import/reset, privacy copy, header/footer, and “no AI API / nothing leaves the browser” behaviour. All ten quests stay completable. Quests 9 and 10 keep their Start Here stand-in labels.

PJ reviewed the prototype and asked for these improvements, in priority order.

## 1. Redesign the sidekick as a charming inline SVG character
The current canvas art is too basic: a glowing blob with stick limbs. Replace it.

- Use an **inline SVG** (as the original plan asked), not a canvas drawing of a circle, and not an image API or paid/stock art.
- Original character only. No copyrighted or lookalike characters (no Minions, no Clippy, no existing mascots).
- It should feel like a little Aussie mate with real personality: a designed head and body (not stick figure limbs), a readable face, and brand colours (coral/peach `#ffb38f`, ink `#0d0d14`, accent orange, lime `#c6ff3d` used sparingly). Cute, tidy, slightly cheeky. Good at 390px and at share-card size.
- One shared body, with a **clearly distinct look for each of the three stages**, including growing size:
  - **Spark** — smaller, soft glow, just getting started. Curious. No work gear yet. Maybe a tiny ember/spark detail.
  - **Apprentice** — visibly bigger, more shape, and a **hi-vis vest** (Aussie worksite vibe, yellow/lime with a couple of reflective stripes). More confident.
  - **Local Legend** — largest/prouder. Wear an **akubra-style hat** and/or **sunnies**. Still the same character, just evolved. No forced tradie cliché beyond the vest/hat accessories.
- Switch looks by showing/hiding SVG groups or swapping a stage class, not by redrawing on a canvas for the on-page character.
- Replace the `#look` canvas in `evo.html` with a wrapper that contains the SVG (keep `id="look"` on the wrapper or SVG and keep the aria-label updated to the stage name + “sidekick”).
- **Idle animation:** a gentle bob and/or a blink. Loop softly.
- **Celebratory animation** on level-up and on evolution (Spark→Apprentice, Apprentice→Local Legend): a short bounce/sparkle, about 0.7–1.2s, then back to idle. Trigger it from the check-in logic when level or stage changes.
- Honour `prefers-reduced-motion: reduce`: no bob, no celebrate motion. Instant look swap is fine. A static character must still be clear.
- Animations via CSS (and tiny class toggles in JS) on the SVG. Keep it accessible; the SVG is decorative-plus-label, not a pile of unlabelled complexity.

## 2. Share card must use the same SVG character
The PNG share card is still drawn in the browser, but it must render **the same SVG character** (current stage, static pose — no need to bake the idle animation into the PNG), not the old canvas blob.

- Serialize or clone the inline SVG, draw it onto the card canvas (`Image` + `drawImage`, or equivalent), then draw the name, stage, level, XP, earned badges, prototype mark, and “That AI Bloke” / `thataibloke.com/evo`.
- Inline any required SVG styles so the rasterised character matches the on-page look (vest, hat, glow, etc.). Avoid external image URLs so the canvas is not tainted.
- The downloaded PNG should look sharp (keep a reasonably high canvas size, e.g. 900×1100 or similar) and still work offline.

## 3. Tighten the mobile page (it is too long)
Make a five-minute phone session scannable at 390px.

- Keep the **sidekick, name, XP, level, stage and progress visible near the top**. On small screens, make the companion card sticky beneath the existing site header (mind z-index and the header’s sticky bar) so it does not scroll away immediately. It can compact a little (smaller SVG, tighter padding) while sticky if needed, but the character and XP must stay readable. Don’t cover quest buttons.
- Make the **quest list a compact collapsible list**. Collapsed rows should be one tight line: number, title, short status. Only **the current/next incomplete quest** is expanded by default. After a successful “I did this”, auto-open the next incomplete quest and collapse the one just finished.
- People can still manually open another quest; prefer one open at a time so the page stays short.
- Completed quests should look done and compact. Hide the check-in buttons once a quest is completed (they are currently shown disabled, which adds height and clutter). Notes can sit inside a nested, collapsed control rather than always taking a textarea’s worth of space.
- Tighten the hero on small screens (less padding, maybe a slightly shorter lead). The backup/privacy `<details>` stays collapsed at the bottom.
- No horizontal overflow at 390px. Tap targets on summaries and buttons stay usable (around 44px where practical).
- Desktop can keep a two-column layout (companion left, quests right). Sticky companion is most important on small screens.

## 4. Fun, varied, Aussie lines
Rewrite the scripted lines so they feel more fun and Aussie, and are **varied per stage and per quest**, not a tiny pool of generic one-liners.

- Keep the voice: knockabout, curious, a bit cheeky, encouraging, never smug.
- Still must **not** pretend to be alive, have feelings, or miss the person. No guilt, no “I’m lonely”, no nagging, no punishment for being busy. “Not yet” and “Skip for now” stay easy-going.
- Cover: naming, opening a quest, “I did this”, “Not yet”, “Skip for now”, badge unlocks, level-up, and the three stage evolutions.
- Opening a quest should not fire a new line every single toggle in a naggy way; once per newly opened quest, or a quiet line, is enough.
- A couple of dozen was the v1 floor; this pass should have a richer set so repeats are uncommon in a single playthrough.

## 5. Other clear usability fixes
Do these too, if not already covered:

- Badge chips must wrap with visible gaps (they currently can run together visually).
- Don’t show a disabled “I did this / Not yet / Skip” row on completed quests.
- After reset, collapse quests and return to the naming state with the next quest ready once a name is saved.
- Keep storage/validation/privacy behaviour. Do not invent player numbers or testimonials.
- Preserve existing control IDs used for the core loop (`#name`, `#name-button`, `#naming`, `#stats`, `#badges`, `#png`, `#export`, `#import`, `#reset`, `#feedback`, `#quests`, `#done-1`…`#done-10`, `#wait-N`, `#skip-N`, `#note-N`, `#display-name`, `#count`, `#progress`, `#stage-note`) so the page stays testable. `#look` may become an SVG wrapper instead of a canvas.
- Vanilla HTML/CSS/JS only. No build step, no npm deps, no frameworks.

## Done when
- The three stage looks are clearly different in the SVG (size + accessories).
- Idle and celebrate animations run, and are off when reduced motion is requested.
- A downloaded PNG card shows the same character as the page, at the current stage.
- At 390px the first screen shows the sidekick and XP, the quest list is compact, and only one (the next) quest is expanded.
- Lines feel more fun and are varied by stage/quest, with no living/guilt language.
- Existing core loop still works. No deploys.

Update `BUILD-NOTES.md` briefly. Do not run a browser if it fails in this container; syntax and logic checks are enough on your side.

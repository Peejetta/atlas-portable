# Codex brief: two small visual/copy fixes (review folder, no deploy)

Work only in this folder. Edit only `site/evo.html` and, if needed, `site/evo.css` / `site/evo.js`. Update `BUILD-NOTES.md` with a short note. Do not deploy, push, merge, or change shed.html, _redirects, sitemap, or any other site page.

Keep all game rules, quest hrefs, IDs, SVG character, animations, share-card export, sticky companion, Rename-on-mobile behaviour, and Prototype labelling. Do not add “review copy” or “not published” wording.

## 1. Local Legend nose must not poke through the sunnies
The triangular nose path (`M161 107 157 118 166 118`, the ink/coral chevron on the face) sits in the gap between the sunglass lenses, so it reads as a mark on the glasses.

Fix it so that at the Local Legend stage the nose sits **cleanly below or behind the glasses**, never in the lens gap and never overlapping the lenses in a messy way. Good options: hide that nose path at `.stage-2` and, if a nose is still wanted, draw a small one fully below the bottom of the frames; or move the existing nose down so the frames clearly cover or sit above it. Spark and Apprentice can keep a visible nose (they have no sunnies).

Do not otherwise redesign the character. Keep the akubra and sunnies.

## 2. Trim the quest intro copy
In the quest column, the heading “Pick one real job” is followed by a long paragraph plus a note about stand-ins. On a 390×844 first screen this leaves only a sliver of the first quest row.

Trim it to **one short line** (or one short line plus a very short stand-in clause) so that several quest rows are visible in the first mobile viewport after the companion, without losing the useful facts: do the job yourself, only “I did this” earns 10 XP, and quests 9–10 use Start Here stand-ins. Keep the “The starter ten” kicker and the “Pick one real job” heading. You may slightly tighten mobile spacing around that intro if it helps, but the main job is shorter copy.

## Done when
- Local Legend SVG has no nose-through-sunnies glitch.
- Quest intro is short enough that a named player on a 390×844 screen can see more than one quest row.
- Syntax check passes. No deploy.

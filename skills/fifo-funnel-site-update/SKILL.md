---
name: FIFO funnel site update
description: >-
  Use when changing the Get FIFO Ready website funnel (offer copy, pricing,
  forms, guides) and staging it for approval before deploying.
---
# FIFO funnel site update

Goal: make funnel or site changes safely. Stage them, show the owner, and deploy only after an explicit yes.

## Steps
1. Start from the current live copy (e.g. `site-preview/`) and any existing staged folders. Don't rebuild from scratch.
2. Copy the site into a new staging folder and make the edits there. Keep a short script or diff of the changes so they can be repeated.
3. Check the copy against the brief and house rules: no em dashes, no job guarantees, never call the owner a recruiter, prices match Stripe, and the terms date is updated. Make sure the FAQ, JSON-LD, terms and thank-you pages all stay consistent with the change.
4. For any form change, keep the existing Netlify form names, add new fields as optional, and note that Netlify needs to detect the new fields after deploy.
5. Write a before/after summary and send it to the owner as normal chat text, numbered item by item for yes or no.
6. Only after explicit approval, deploy:
   - Record the new deploy id and the rollback deploy id.
   - Spot-check the live pages, the forms and the Stripe buy links.
   - Check the sitemap still loads.
7. Update the live-copy folder to match what was deployed, and log the deploy and rollback ids in memory or the scorecard.
8. If a step fails twice, stop and report it. Roll back if live pages break.

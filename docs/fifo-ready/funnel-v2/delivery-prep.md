# Delivery prep: what happens the moment a payment lands (DRAFT process)

Builds on `ops/delivery-playbook.md` (still the source of truth for turnaround, templates A to F and PJ's 15-minute review). This adds the automatic prep step and the new call-script deliverable.

## Trigger
In the morning update (or when PJ forwards a Stripe email), I check Stripe payments and Netlify intake forms (`fifo-intake-teardown`, `fifo-intake-rewrite`, `fifo-intake-kit`) and match them by `session_id`, then email, then name and timing.

## What I create straight away (no approval needed, all on the box)
1. **Job folder:** `bash funnel-v2/delivery/job-template/new-job.sh <tier> <firstname-lastinitial>` creates `delivery/jobs/YYYYMMDD-name-tier/`.
2. **Job card filled in:** payment amount (watch for $130 or $280 = Teardown credit used), intake details, due date, delete-after date.
3. **Tracker:** stage `paid`, product, amount, next_action_date = due date.
4. **Welcome/intake email drafted** (`01-welcome-intake-email.md`) with any questions the form didn't answer. **PJ approves and sends.**
5. **Paid but no intake after 24 hours:** intake chase email (playbook template D) drafted. **PJ approves and sends.**

## Per tier

### Teardown $69 (3 business days)
Folder gets: job card, welcome email, `teardown-report.md` outline.
Prep: 10-ad check for the role, then the report. The "next 7 days" section includes the short agency call script. Ask PJ for the single-use $69 upgrade code (14 days from delivery).
After: day 7 nudge only (playbook C2).

### Rewrite $199 (5 business days)
Folder gets: job card, welcome email, `resume-template.docx`, `what-i-changed.md`, `shared/agency-call-script.md`, `shared/follow-up-email.md`.
Prep: 10-ad check, rewrite into the template (truck, loader, agi, water cart or plant time up top, First Aid and CPR in the tickets line), then **fill in the call script and follow-up email** with their name, role, suburb, airport, start date, real tickets and one-line background. Deliver as Word and PDF plus the two call documents (PDF or pasted into the email).
Needs from intake: airport and start date. The new staged intake fields (`fly_from`, `available_from` in `funnel-v2/site/thank-you-rewrite.html`) collect these. Until they're live, the welcome email asks.
After: day 14 feedback ask (playbook F).

### Kit $349 (7 business days)
Folder gets: everything in Rewrite plus `kit-extras.md` and `agency-call-list.csv`.
Prep: as Rewrite, plus: while pulling the 10 ads, note who posted each one and their public phone number, and fill in `agency-call-list.csv` in the order to ring (most ads first). Then the cover letter, SEEK/LinkedIn summary, target list and 6 interview examples.

## What PJ does
- Approves and sends the welcome/intake email (2 minutes)
- 15-minute review of the finished work (playbook checklist E), plus: does the call script sound like something a real person would say on the phone?
- Sends the delivery email (playbook template B, add one line: "Also attached: your agency call script and follow-up email, already filled in. Ring, say you're keen, then send your resume straight after.")
- Approves the Teardown upgrade code once per job

## Suggested playbook wording fixes (not made, PJ's call)
- Template A footer says "from someone who works underground, not a recruiter". Swap to "from someone who works in an underground mine" to match the new voice rule.
- Template B: add the call-script line above.
- Section 3B and 3C: add the call script step and, for the Kit, the agency call list.

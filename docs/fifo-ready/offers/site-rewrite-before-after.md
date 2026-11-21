# Staged Rewrite changes: before and after (31 Oct 2026, NOT deployed)

Staged folder: /workspace/fifo-ready/site-rewrite-staged (copied from site-preview, which matched live). Full diff: offers/site-rewrite-staged.diff (7 files).

## Rewrite card bullets (resume-rewrite.html, pricing.html, index.html)

**Before**
- Your resume rewritten for one realistic entry-level role
- Top third built for a 10-second skim: role, tickets (First Aid and CPR up front), location and rosters
- Your truck, loader, agi, water cart, hospo, warehouse or farm experience in site language, nothing made up
- **Your agency call script and follow-up email, filled in for your role**
- Word and PDF, one round of changes within 14 days
- Back within 5 business days

**After**
- Your resume rewritten for one realistic entry-level role, built off 3 real job ads you'd actually apply for
- Skills map: what those ads ask for, matched to what you've really done, with any gaps marked straight and whether they matter at entry level
- Your truck, loader, agi, water cart, hospo, warehouse or farm experience rewritten line by line: what you did and how it went, using only your real numbers. Nothing made up
- Top third built for a 10-second skim: role, tickets (First Aid and CPR up front), location and rosters
- **Your agency call script and follow-up email, filled in for your role**
- If I'm missing something I ask you once, I don't guess. Then Word and PDF, plus one round of changes within 14 days
- Back within 5 business days

Price $199 and Stripe link unchanged. Kit card unchanged (it already says "Everything in the Rewrite").

## Intake form fields (thank-you-rewrite.html and thank-you-kit.html)

Form names `fifo-intake-rewrite` and `fifo-intake-kit` kept. All existing field names kept (none removed or renamed).

| Field | Before | After |
|---|---|---|
| `target_ad` | "Anything specific? Paste a link to an ad you'd love to get, or describe it" | "Job ad 1: paste a link to a current ad you'd actually apply for, or paste the ad text" + help: up to 3 ads for the same role, I'll find the rest if you can't |
| `target_ad_2` | (none) | NEW "Job ad 2 (link or ad text)" |
| `target_ad_3` | (none) | NEW "Job ad 3 (link or ad text)" |
| `work_history` help | "...dates, and what you actually did day to day." | "...start and finish month and year, and what you actually did day to day." |
| `accomplishments` | (none) | NEW "Your real wins at work". Help: only numbers you know are true, examples, "If you're not sure of a number, leave it out and I'll ask." |
| `machines_operated` | (none) | NEW "Machines and vehicles you've operated". Help: say what licence, ticket or VOC covered it. |

All new fields optional, so no paid client gets blocked at the form.

## Other staged edits
- resume-rewrite.html How it works: step 2 now asks for up to 3 job ads and real wins (about 15 minutes). Step 3: "I match what your ads ask for against what you've actually done. Anything I'm not sure about, I ask you in one email instead of guessing. The clock pauses until you reply, and it doesn't use up your round of changes."
- JSON-LD Rewrite description updated on resume-rewrite, pricing, index.
- faq.html: new Q "What if you don't know something about my work?" (HTML and FAQ schema).
- terms.html: Rewrite description mentions up to 3 ads, skills map, gaps and one clarifying round. Turnaround section: clarifying questions in one email don't count as the round of changes, nothing added that the client hasn't said. Last updated set to 31 October 2026 (change to the go-live date if it ships later).
- thank-you-rewrite.html / thank-you-kit.html "What happens next" wording matches the one-email-of-questions rule.

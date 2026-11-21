# Quick offers (direct, paid by Stripe link)

Created 18 Oct 2026. AUD, one-time, no GST added (not registered). ABN 37 114 585 890.
All three checkouts collect: **email, full name, phone, and a required "Job you're going for" field.** After payment, Stripe redirects to https://thataibloke.com/thanks.html (same as the existing links).

| Offer | Price | Stripe link | Turnaround | Includes |
|---|---|---|---|---|
| Resume Refresh (24 to 48 hr) | $79 | https://buy.stripe.com/6oU7sM0bb2G3d4igGRa3u09 | 24 to 48 hrs from getting everything on the checklist | Existing resume tidied, reworded and tailored to one target job. Word + PDF. 1 round of changes |
| LinkedIn About Rewrite | $59 | https://buy.stripe.com/fZu9AU4rra8vaWa4Y9a3u0a | 48 hrs | New About section + headline suggestion. No password needed. 1 round of changes |
| Cover Letter | $39 | https://buy.stripe.com/00w00k0bbgwT4xMaita3u0b | 48 hrs | One tailored cover letter for one job. Word + PDF. 1 round of changes |
| Spreadsheet Tidy-Up (one sheet, up to ~500 rows) | $49 | https://buy.stripe.com/fZucN62jj3K71lA0HTa3u0c | 48 hrs from getting the file | Duplicates removed, columns/formats fixed, consistent names and dates, simple totals or filters, change note. 1 round of changes. Added 25 Oct; asks "What's the sheet for?" instead of the job field |

Heads up:
- **Thanks page:** the current /thanks.html says "lock in a time for your session", which doesn't quite fit these buyers. Until we can batch a site tweak into the next deploy, the first email to each buyer sets them straight (template below).
- **Overlap with Get FIFO Ready:** Stripe also has the getfifoready.com "FIFO Resume Rewrite" products. The $79 Resume Refresh is the quick, light-touch version (tidy and tailor what they've got). The Rewrite stays the from-scratch option. Keep FIFO group posts pointing at one offer at a time so people aren't confused.
- **Turnaround clock starts when we've got everything on the checklist**, not at payment. Say that in the first email.
- Log every sale in ops/gigs/jobs-goal.csv with platform = Direct.

---

## First email after payment (draft, PJ OKs before sending)

Subject: Got your order, here's what I need

Hi [first name],

Thanks for that, payment's come through. To get started I just need a few things (list below). Reply to this email with them, and your [24 to 48 hour / 48 hour] turnaround starts once I've got the lot.

[paste the checklist for their offer]

Any questions, just reply here.

Cheers,
PJ

---

## Intake checklist: Resume Refresh ($79)

Must have:
- [ ] Current resume (Word or PDF; a photo of a printed one is OK if that's all they've got)
- [ ] The job they're going for: a link to the ad or a copy and paste of it (we already have the job title from checkout)
- [ ] Best phone and email to show on the resume, plus suburb or town (no full street address needed)
- [ ] Anything that's changed since the resume was last updated: new jobs, dates, tickets, licences
- [ ] Tickets and licences with rough expiry dates (HR/HC, VOCs, inductions, first aid, white card, etc.)
- [ ] Roster and location preferences (FIFO, DIDO, residential; 8/6, 2/1, etc.)

Nice to have:
- [ ] 2 or 3 things they're proud of at work (training a new starter, a clean safety record, a machine they're known for)
- [ ] Anything they want left out, or gaps to explain
- [ ] Referees, or whether to put "available on request"

Rules: we don't make up experience, tickets or dates. Anything we're unsure about goes back to the client as a question.

## Intake checklist: LinkedIn About Rewrite ($59)

Must have:
- [ ] Link to their LinkedIn profile (public view is fine) or a copy of their current headline and About
- [ ] The work they want next (role and industry), plus who they want messaging them (recruiters, clients, employers)
- [ ] 3 to 5 bullet points on what they actually do day to day
- [ ] Tickets, licences or qualifications worth naming

Nice to have:
- [ ] Their current resume (saves a lot of back and forth)
- [ ] A tone preference: straight and simple, or a bit more personality
- [ ] Anything they don't want mentioned (current employer, location)

Rules: no passwords. We send the text and they paste it in.

## Intake checklist: Cover Letter ($39)

Must have:
- [ ] The job ad (link or copy and paste) and the company name
- [ ] Their current resume
- [ ] Hiring manager's name if the ad gives one
- [ ] Why they want this job, in a sentence or two (roster, site, career step, location)

Nice to have:
- [ ] One or two examples that match what the ad asks for
- [ ] When they can start, and any notice period

Rules: one page, plain English, tailored to the one ad. Additional ads are another $39 each, or an upsell to the Resume Refresh.

---

## Upsells at delivery (one line only, no pressure)
- Resume Refresh buyer → "Want a cover letter to go with it? $39." (Cover Letter link)
- Cover Letter buyer → "If you want the resume tidied to match, it's $79." (Resume Refresh link)
- Either → "LinkedIn About to match for $59."

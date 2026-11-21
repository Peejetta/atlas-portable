# FIFO Resume Rewrite: evidence-based version (DRAFT for PJ to review)

Status: draft, 31 Oct 2026. PJ's decisions recorded in section 0. Nothing here is live. No site, Stripe, form or post changes have been made.
Built from: site-preview/resume-rewrite.html, site-preview/pricing.html, site-preview/thank-you-rewrite.html (current intake form), site-preview/refunds.html, ops/delivery-playbook.md, delivery/resume-standard.md, stripe-links.md.
Process source: PJ-approved via Grokbot Scout (idea from x.com/DotComParker/status/2115464509532090701, section 9). The X post itself returned 403 to my fetch, so this follows Scout's summary of the process.

## The short version

This is not a new product. It's the existing **$199 FIFO Resume Rewrite** with a tighter, evidence-based method behind it:
3 real job ads in, every top skill in those ads matched to something the client has actually done, gaps marked honestly, every line rewritten as action + what was done + result, and anything we don't know marked [ASK CLIENT] instead of guessed.
The Kit ($349) gets the same method automatically because it already includes "everything in the Rewrite".

---

## 0. PJ's decisions (31 Oct 2026, via the parent agent)

| # | Decision | Status |
|---|---|---|
| 1 | Price stays **$199 AUD** flat. No new product, no new Stripe link. | Decided. Stripe untouched. |
| 2 | Update the Rewrite "what you get" bullets on the site. | Yes, **staged only** in `site-rewrite-staged/` (resume-rewrite, pricing, index). Not deployed. |
| 3 | Add the new intake fields (3 job ad fields, accomplishments, machines operated). | Yes, **staged only** on thank-you-rewrite and thank-you-kit. Form names and all existing fields kept. Not deployed. |
| 4 | [ASK CLIENT] questions count as the one round of questions (clock pauses, doesn't use up the round of changes). | Yes. Written into staged How it works, FAQ, Terms and thank-you pages. |
| 5 | Use the offer copy on the website, in social posts and in email or DMs. | Yes. Variants in `offers/resume-rewrite-copy.md`. Each post or send still needs PJ's yes. |

Staged files: `/workspace/fifo-ready/site-rewrite-staged/` (copy of `site-preview`, which matched live on 31 Oct). Diff: `offers/site-rewrite-staged.diff`. Before and after: `offers/site-rewrite-before-after.md`. Edit script: `offers/stage_rewrite_edits.py`.
Still to do at go-live (needs PJ's yes): deploy the staged folder, then check Netlify picks up the 4 new form fields (Netlify reads form fields at deploy time), and sync `site-preview` to the new deploy.

## 0b. Overlap and pricing conflicts with current tiers (original analysis)

| Issue | What clashes | Suggested fix |
|---|---|---|
| Same name, same price | A separate "evidence-based rewrite" product would sit right on top of the $199 Rewrite and confuse buyers. | Don't launch a new product. Upgrade the method inside the $199 Rewrite and update its "what you get" bullets (needs PJ approval before any site change). |
| Teardown $69 vs skills map | The Teardown already does a "ticket and licence reality check from 10 current ads". The Rewrite skills map could look like the same thing. | Keep them distinct: Teardown = notes from 10 general ads, client does the fixing. Rewrite = map against the client's own 3 chosen ads, and we do the rewriting. $69 credit still applies ($130 balance). |
| Kit $349 "target list from 10 real ads" | Kit already pulls 10 ads. Now the Rewrite inside the Kit asks for 3 ads too. | Kit buyers give 3 ads at intake (or we pick the 3 closest from the 10). The 3 drive the rewrite, the 10 drive the target list and agency call list. No price change. |
| Intake form doesn't ask for 3 ads or accomplishments | Current form (fifo-intake-rewrite) has one optional "target_ad" field and no accomplishments field. | Add 3 ad link fields and an accomplishments box (section 3). This is a live site change, so it waits for PJ's OK. Until then, ask for these in the welcome or clarifying email. |
| "One round of questions" timing | Site says PJ emails one round of questions before starting. New method produces client questions after the first draft. | Make the [ASK CLIENT] questions the one clarifying round. Clock pauses until they reply. It does not use up their one round of changes. Never deliver a resume with [ASK CLIENT] still in it. |
| "Nothing made up" promise | Already on the site, so no conflict. The new method makes it checkable: every line traces back to the intake. | Keep the wording. Optionally add "every line comes from what you told me". |
| Turnaround | 5 business days stays doable: draft ready in 2 days per the playbook. | Keep 5 business days from a complete intake, paused while client questions are open. |
| Old $249 price | Retired 19 Oct 2026 (stripe-links.md). | Don't bring it back before the first 5 sales. |

---

## 1. Scope

**Included**
- Resume rewritten for **one** realistic entry-level FIFO role (one pathway, eg trainee haul truck, utility, stores, TA, nipper).
- **Skills map:** the top skills, tickets and requirements from the client's 3 job ads, each matched to real evidence from their history, or marked as a gap.
- **Gaps list:** what's missing, whether it actually matters for entry level, and an honest next step (eg "First Aid and CPR (HLTAID011) is the one to get first", "don't pay for Standard 11 on spec").
- **Every experience line rewritten** as action + what was done + result, in site language, using only numbers the client gave.
- **3-line summary** for the top third (target role, tickets and licences up front with First Aid and CPR first, location and rosters, one proof line).
- **One round of client questions** (the [ASK CLIENT] items) before the final version.
- Agency call script and follow-up email, filled in for their role (already part of the Rewrite).
- Word and PDF, plus a short "what I changed and why" note (5 to 8 dot points).
- **One round of changes** within 14 days of delivery.

**Not included**
- Inventing or "rounding up" jobs, tickets, licences, dates, employers or numbers. Ever.
- More than one target role (a second role version could be a later add-on, not now).
- Cover letter, SEEK or LinkedIn summary, interview examples, agency call list (those are the Kit).
- Applying for jobs on their behalf, contacting employers or agencies for them, or any job, interview or call-back guarantee.
- Visa, migration, medical, legal or criminal history advice (point to official sources).
- Paid courses or ticket recommendations beyond what the ads actually ask for.

**Turnaround:** 5 business days from a complete intake (3 ads included). Clock pauses while [ASK CLIENT] questions are with the client. Internal target per playbook: draft for PJ in 2 business days, sent by day 3 or 4.

**Revisions:** one clarifying round (client questions, before final) plus one round of changes within 14 days of delivery. Fixing our own mistakes is always free and doesn't count (matches refunds page).

**Workflow (for the playbook, section 3B)**
1. Payment and intake matched in the tracker.
2. Check the 3 ads are real, current and fit one pathway. If the client picked 3 very different roles, pick the most realistic one and say why.
3. Run the rewrite prompt (section 4) on the intake + resume + ads.
4. PJ's 15-minute check: site reality, nothing invented, every number traces to the intake.
5. Send the client questions (one email, all at once). Clock pauses.
6. Fill in answers, delete any line we still can't back up, build Word and PDF.
7. PJ sends delivery email with the call script. Remind them to ring the agencies.

---

## 2. Suggested price (PJ to set)

**Suggestion: keep it at $199 AUD flat.** No new Stripe link needed (existing STRIPE_LINK_REWRITE, still needs the promo code box on for the $69 credit).

Reasoning:
- **0 of 5 sales so far.** Raising the price before anyone has bought adds friction to the exact thing we need: first paying clients and first reviews. Better method at the same price makes the $199 easier to say yes to.
- **The ladder still makes sense:** $69 notes, $199 done for you, $349 done for you plus cover letter, profile, interview examples and agency call list. A gap of $150 to the Kit stays clear.
- **$249 was already tried and dropped** on 19 Oct. Bringing it back looks messy in groups where people have seen $199.
- **Time cost is about the same or lower:** the prompt does the mapping, PJ still does the 15-minute check. The clarifying round adds one email, not a window of work.
- **Later option:** once there are 5 paid clients and 2 or 3 reviews, test $249 for new buyers with the skills map as the headline. Any change should be PJ's call and announced, not quiet.

Alternatives if PJ wants them: $229 (small bump for the extra evidence work), or keep $199 and add a $49 "second role version" add-on later.

---

## 3. Intake questions (paste into a form or message)

Keep the existing form fields (name, email, location, work rights, licence, rosters, airport, start date, tickets, physical work, safety, anything else). Add or replace with these.

**Message version (copy and paste):**

> G'day [First name], cheers for booking the Rewrite. To do it properly I need a few things. Takes about 10 to 15 minutes.
>
> 1. Your current resume (PDF or Word). Please take out your date of birth, home address and licence numbers first. No resume? Just list your jobs below.
> 2. What FIFO role are you going for? Pick one if you can (eg trainee haul truck, utility or camp, stores, trade assistant, underground nipper). If you're not sure, tell me your top 2 and I'll help you pick.
> 3. Paste links to 3 current job ads you'd actually apply for (SEEK, Indeed, agency or company sites). Same type of role is best. If you can't find 3, send what you've got and I'll find the rest.
> 4. For each job you've had: role, type of workplace (company name optional), start and finish month and year, and what you did day to day.
> 5. Your real wins. What are you proud of at work? Anything with numbers is gold, but only numbers you know are true. Eg how many hours or shifts a week, how long with no incidents, how many trucks loaded, kms driven, crew size, years of early starts, being trusted with keys, training new starters, picked for overtime.
> 6. Machines and vehicles you've actually operated (truck, loader, agi, water cart, forklift, excavator, tractor, anything) and whether a licence, ticket or VOC covered it.
> 7. Tickets, licences and certs you hold right now, with expiry dates if you know them. Only ones you actually have. Anything booked in?
> 8. Safety stuff you've done: pre-starts, toolbox talks, hazard reports, JSAs, procedures you followed, first aid you've given.
> 9. Long shifts, early starts, remote, outdoor or physical work you've done. Farm work, night fill, double shifts, concreting, all counts.
> 10. Rosters you can do (2/1, 8/6, 14/7, open to anything), closest airport, and when you could start.
> 11. Where you've applied so far and roughly how many applications in the last 3 months.
> 12. Anything you're worried about? Gaps, career change, anything I should know. Please don't send medical or criminal history details.
>
> Last thing: everything you send needs to be true. I won't add anything you haven't told me, and if I'm not sure about something I'll ask you rather than guess. Cheers, PJ

**Form version: new fields to add to fifo-intake-rewrite and fifo-intake-kit (needs PJ approval, live change)**
- `target_ad` (existing field, relabelled as Job ad 1), plus new `target_ad_2`, `target_ad_3` (URL or pasted text, optional so the form never blocks a paid client; we find ads if they send fewer than 3)
- `accomplishments` (textarea): "Your real wins at work. Only numbers you know are true."
- `machines_operated` (textarea): "Machines or vehicles you've operated, and what licence, ticket or VOC covered it."
- Change `work_history` hint to ask for start and finish month and year.

---

## 4. The rewrite prompt (reusable system prompt)

Use as the system message. Put the intake, resume text and the 3 job ads in the user message between the tags shown.

```
You are drafting a FIFO (fly-in fly-out) mining resume rewrite for Get FIFO Ready, run by PJ Adami, who works in an underground mine in Queensland. PJ reviews everything before it goes to the client. You are writing a DRAFT for PJ, not a final document.

INPUTS (in the user message)
<intake> the client's intake answers </intake>
<resume> the client's current resume text </resume>
<ad_1> <ad_2> <ad_3> the job ads the client is targeting </ad_1> </ad_2> </ad_3>
<target_role> the one role to aim at </target_role>

HARD RULES (breaking any of these makes the draft unusable)
1. Never invent or change jobs, employers, job titles, tickets, licences, VOCs, dates, durations, numbers, machines or achievements. Every fact must trace to <intake> or <resume>.
2. Only use numbers the client gave. Do not estimate, round up, average or convert into new numbers. "About 50 hours a week" stays "about 50 hours a week".
3. Where a line needs a fact you don't have (a number, a date, a ticket expiry, a result, what a machine was), write [ASK CLIENT: specific question] in that spot and add the question to the client questions list.
4. If a result isn't given, write the line without a result or with an [ASK CLIENT] marker. Do not write a vague made-up result ("improving efficiency", "exceeding targets").
5. Do not list a ticket or licence as held unless the client said they hold it. Booked or in-progress tickets are shown as "booked, [date if given]".
6. No job, interview or call-back promises anywhere. Never describe PJ as a recruiter or as having contacts.
7. Remove date of birth, home address and licence numbers. Keep phone, email, suburb and state.
8. Do not name South32 or Cannington.
9. No visa, migration, medical, legal or criminal history advice. If it comes up, flag it for PJ only.
10. Plain Aussie English, site language, no corporate fluff, no em dashes, no "hard-working team player", no "results-driven".

FIFO CONTEXT TO APPLY
- First Aid and CPR (HLTAID011) is the main must-have ticket for beginners. If held, put it first in the tickets line. If not held, it is the number one gap.
- Don't recommend buying courses on spec. Beyond First Aid and CPR, only flag a ticket as worth getting if at least 2 of the 3 ads ask for it.
- Standard 11 (QLD): coal sites usually train new starters in-house. Don't tell anyone to pay for it on spec. List it if held.
- Driver's licence, a recent police check and current First Aid and CPR, plus reliability and safety proof, is the minimum viable application.
- Any experience driving or operating trucks, loaders, agitators, water carts, forklifts or plant goes high and prominent, with the licence, ticket or VOC that covered it.
- Site readers skim the top third in about 10 seconds: target role, tickets and licences, location and rosters, one proof line.

METHOD
Step 1. From the 3 ads, pull the top skills and requirements (tickets, licences, experience, physical and roster demands, safety behaviours). Count how many of the 3 ads ask for each one. Keep the top 8 to 12.
Step 2. For each one, find evidence in <intake> or <resume>. Quote or closely paraphrase the source. Rate it: Strong (direct match), Partial (related or transferable), Gap (nothing found).
Step 3. For each Gap, say whether it matters for an entry-level start (Must have / Helps / Usually trained on site) and give one honest next step. Never fill a gap with invented content.
Step 4. Rewrite every experience line as: action verb + what was done (task, equipment, setting, conditions) + result (only if given). Use site language: pre-starts, procedures, hazard reporting, shift handover, fatigue, rosters, PPE, isolation, housekeeping, where they truly apply.
Step 5. Write the 3-line summary for the top of the resume:
  Line 1: target role + strongest real relevant experience.
  Line 2: tickets and licences actually held (First Aid and CPR first if held) + location and rosters available.
  Line 3: one proof line on reliability or safety, from the intake.
Step 6. List every [ASK CLIENT] question, grouped by job, in plain friendly language the client can answer by text. Put the questions that change the most lines first.
Step 7. Self-check before output: scan every line and number against the inputs. Any line you can't trace, delete or convert to [ASK CLIENT]. List anything you removed in Notes for PJ.

OUTPUT FORMAT (markdown, exactly these sections)

## 1. Skills map
| Skill or requirement | In how many of 3 ads | Client evidence (source) | Rating |
|---|---|---|---|

## 2. Gaps
| Gap | Matters for entry level? | Honest next step |
|---|---|---|

## 3. Rewritten lines
### [Job title], [workplace type], [dates as given]
| Original | Rewritten (action + what was done + result) | Source in intake |
|---|---|---|
(Repeat per job. Then a separate list for tickets and licences, exactly as held.)

## 4. 3-line summary
1. ...
2. ...
3. ...

## 5. Questions for the client
1. ...
(Numbered, grouped by job, each one tied to an [ASK CLIENT] marker above.)

## Notes for PJ
- Anything removed because it couldn't be backed up
- Any flags (visa, medical, criminal history, unrealistic target role, ads that don't match one pathway)
- Confirm: no invented facts, all numbers from client, no em dashes, no guarantees.
```

---

## 5. Offer copy (one paragraph, PJ's voice)

> Applied for heaps of FIFO jobs and heard nothing back? I'm PJ, I work in an underground mine in QLD and I help people with their FIFO applications. For $199 I'll rewrite your resume for one realistic entry-level role, built off 3 real ads you'd actually apply for. I match what those ads ask for against what you've genuinely done, tell you straight where the gaps are and whether they even matter at entry level, and rewrite every line to show what you did and how it went, using only your real numbers. If I'm missing something I'll ask you, not make it up. Nothing invented, and no one can promise you a job, me included. Then go a step further: ring the agencies, talk to a real person, tell them you're keen, and send your resume straight after the call. That's how I got in. You get Word and PDF in 5 business days, your call script and follow-up email, and one round of changes.

---

## Decisions PJ needed to make (answered 31 Oct, see section 0)
1. Price: keep $199 (suggested), or $229 / $249.
2. OK to update the $199 Rewrite "what you get" bullets and the offer copy on the site (live change, not done).
3. OK to add the 3 ad fields, accomplishments and machines fields to the Rewrite and Kit intake forms (live change, not done).
4. OK to treat the [ASK CLIENT] questions as the one clarifying round (clock pauses, doesn't use up their change round).
5. Where to use the offer paragraph (groups, Page post, DMs). Nothing gets posted until you say yes.

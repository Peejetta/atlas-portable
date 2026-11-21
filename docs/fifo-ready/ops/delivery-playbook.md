# Delivery playbook: what happens when someone pays

Who does what, start to finish, for the $69 Teardown, the $199 Rewrite and the $349 Application Kit.
Rule of thumb: **I (the AI) do the reading, drafting and admin. PJ does a 15-minute check and hits send.** Nothing goes to a customer without PJ seeing it.

Sender for all customer emails: **pj@thataibloke.com** (display name "PJ from Get FIFO Ready"). Stripe receipts will show "PJ Adami".

---

## 1. How we find out someone paid

| Signal | Where it lands | What it tells us |
|---|---|---|
| Stripe payment | Stripe dashboard (acct shared with That AI Bloke, public name "PJ Adami") and, if notifications are on, a "successful payment" email to <PJ_PERSONAL_EMAIL> | Product, amount, buyer email, Checkout session ID, whether a Teardown code was used |
| Netlify intake form | Forms `fifo-intake-teardown`, `fifo-intake-rewrite`, `fifo-intake-kit` on site fifoready-checker. Netlify emails every submission to <PJ_PERSONAL_EMAIL> | Everything we need to do the work, plus the resume file and the `session_id` that matches it to the payment |
| Thank-you page | /thank-you-teardown, /thank-you-rewrite, /thank-you-kit (Stripe redirects there with `session_id`) | The intake form sits on that page so most people fill it in straight away |

**Daily check (part of the morning update):** I check Stripe payments and Netlify intake submissions, match them by email and `session_id`, and add both to `ops/lead-tracker.csv` (stage `paid`).

**Mismatches to watch for:**
- Paid, no intake after 24 hours: send the intake-chase email (template D).
- Intake, no matching payment: check Stripe by email. If still nothing, PJ asks them politely which email they paid with. Never start work without a payment.
- Paid with a different email than the intake: match on `session_id`; if blank, match on name and timing, and confirm with the customer.

## 2. Turnaround (business days, counted from a complete intake form)

| Offer | Target | Promised on site |
|---|---|---|
| Teardown $69 | Draft ready for PJ within 1 business day, sent by day 2 | 3 business days |
| Rewrite $199 | Draft ready within 2 business days, sent by day 3 or 4 | 5 business days |
| Application Kit $349 | Draft ready within 3 business days, sent by day 5 | 7 business days |

Buffer is on purpose. PJ is on paternity leave and works in short windows. If one round of clarifying questions is needed, the clock pauses until the customer replies (that's in the site copy). If something's going to run late, we email them before the deadline, not after.

## 3. Step by step per offer

### A. Resume Teardown ($69)
1. **Payment + intake matched.** I log it in the tracker, note the 14-day upgrade window starts on the day we deliver.
2. **I read everything:** resume file, target role, tickets, location, rosters, applied-so-far.
3. **Quick ad check:** I pull up to 10 current ads for their target role and tally the tickets, licences and experience they ask for.
4. **I draft the Teardown report** (template A below) as a Word doc and PDF, plus a marked-up copy of their resume where useful.
5. **I create the $69 upgrade code** in Stripe (single use, $69 off, expires 14 days after delivery) and put it in the delivery email. *Needs PJ's OK to make Stripe promo codes, see decisions.*
6. **PJ's 15-minute review** (checklist E). He fixes anything that doesn't sound like site reality.
7. **PJ sends** the delivery email (template C) from pj@thataibloke.com with the PDF attached.
8. **Day 7 after delivery:** if no upgrade, one short nudge (template C2). **Day 13:** last-day reminder only if they replied or opened a conversation. Never more than 2 follow-ups.
9. Tracker stage `delivered`. If they upgrade, add a new row for the Rewrite or Kit.

### B. FIFO Resume Rewrite ($199)
1. **Payment + intake matched.** Check the amount in Stripe ($199, or $130 if a Teardown code was used).
2. **Gaps check.** If anything important is missing (dates, what they actually did, which tickets are current), I draft one clarifying email with all questions in one go. PJ sends it. Clock pauses.
3. **Ad check** for the one target role (as above).
4. **I draft the new resume** in Word: top third (target role, licences and tickets, location and rosters, one proof line), then experience rewritten in site language, nothing invented. Export a PDF.
5. **I draft "what I changed and why"** (5 to 8 dot points) to go in the email.
6. **PJ's 15-minute review** (checklist E).
7. **PJ sends** the delivery email (template B) with Word and PDF attached.
8. **Changes:** one round within 14 days. I draft the changes, PJ checks and sends.
9. **Day 14 after delivery:** PJ asks for honest feedback (template F), optional for the client. Only use it publicly with written permission, first name and role only.

### C. FIFO Application Kit ($349)
Same as the Rewrite, plus:
- Cover letter template for their pathway (one page, with clear spots to tweak per ad)
- SEEK and LinkedIn summary (about 60 to 100 words)
- Target list from 10 real current ads, with what they keep asking for
- 6 interview examples drafted from their own intake answers (safety, teamwork, fatigue, shift work, conflict, why FIFO), in a simple situation, what I did, result format
- Optional 20-minute phone call with PJ if they want to run through interview answers (PJ's call whether to offer this)

Deliver as one email with a zip or 4 attachments, using template B with the Kit paragraph.

## 4. What I draft vs what PJ checks

| Task | AI (me) | PJ |
|---|---|---|
| Spot payments and intakes, match them, update tracker | Yes | No |
| Chase missing intakes | Draft | Approve and send |
| Ad research and ticket tally | Yes | Spot-check |
| Teardown report, Rewrite, Kit documents | Full draft | 15-min review, fixes site-reality stuff |
| Delivery and follow-up emails | Draft | Approve and send |
| Stripe upgrade codes | Prepare (once approved) | Approve the setup once |
| Refunds or disputes | Draft reply, flag | Decide and action |
| Anything about visas, medicals, criminal history | Flag only, no advice | Decide how to respond (usually point to official sources) |

## 5. Hard rules for every piece of work
- Never invent experience, tickets, dates or employers. If it's not in the intake, it doesn't go in.
- Never promise jobs, interviews or call-backs. Never imply PJ is a recruiter or has contacts.
- Don't name South32 or Cannington in customer documents unless PJ decides to.
- Strip date of birth, home address and licence numbers from any resume we deliver.
- Customer files stay in PJ's Gmail and Netlify. Don't share them anywhere else. Delete Netlify uploads once delivered and the 14-day change window closes (check the privacy page wording matches).
- No em dashes, no corporate speak. Write like PJ talks.

---

## Templates

### A. Teardown report template (PDF, 2 to 4 pages)

**Title:** Resume Teardown for [First name]
**Sub-title:** Aimed at: [one target role, eg Trainee haul truck operator, open cut, QLD or WA]
**Prepared by:** PJ Adami, Get FIFO Ready. [Date]

**1. The quick verdict (3 to 4 lines)**
Plain-English summary. eg "Your experience is better than your resume shows. The forklift licence and 4 years of 5am starts are exactly what stores and utility roles look for, but they're on page 2. Fix the top third and aim at one role and this goes from skimmable to readable."

**2. What someone skimming sees in the first few seconds**
- What they see now: [quote or describe the top third]
- What they're looking for: target role, tickets and licences, location and rosters, proof you handle long shifts and follow procedures
- Gap: [the 1 to 3 things missing up top]

**3. Your target role, and why this one**
One realistic pathway for their background, with one sentence on why. If they asked for "anything FIFO", explain the pick.

**4. Ticket and licence reality check**
| Ticket / licence | Asked for in X of 10 current ads | You have it? | Worth getting? |
|---|---|---|---|
| eg White Card | 6/10 | Yes | Already got, put it up top |
| eg HR licence | 3/10 | No | Only if going for haul truck roles, hold off for now |

**5. Top-third fixes (do these first)**
Numbered, exact. eg "1. Replace 'Hard-working team player...' with: [suggested 2-line summary]."

**6. Experience section: line-by-line notes**
For each job: what to keep, what to cut, and a rewritten example bullet in site language.
eg Before: "Worked in a busy cafe." After: "Followed food safety procedures and completed daily temperature and cleaning logs across double shifts."

**7. Layout and file stuff**
Length, fonts, file name, phone-friendly, remove DOB and address, PDF vs Word.

**8. Your next 7 days**
1. Make the top-third changes
2. Pull 10 ads for [role] and tick off what you've got
3. Apply to 10, track each one in the free tracker (getfifoready.com/application-tracker)
4. Follow up after 5 to 7 days where the ad allows it

**9. Want it done for you?**
"If you'd rather I rewrite it, your $69 comes off the Rewrite or the Application Kit if you upgrade within 14 days. Your code: [CODE], valid until [date]."

**Footer:** "This is honest feedback from someone who works underground, not a recruiter. Nobody can guarantee a job, and I don't. Get FIFO Ready, a registered business name of Peter James Adami, ABN 37 114 585 890."

### B. Rewrite (or Kit) delivery email

**Subject:** Your FIFO resume is done, [First name]

G'day [First name],

Your new resume is attached, in Word (so you can tweak it for each ad) and PDF (for sending).

I aimed it at **[target role]**. Here's what I changed and why:
- [Top third now shows your target role, tickets and location straight up]
- [Moved your forklift licence and White Card from page 2 to the top]
- [Rewrote your hospo jobs in site language: procedures, logs, double shifts]
- [Cut the generic objective statement]
- [Anything else, 5 to 8 points total]

A couple of things only you can check:
- Make sure every date, ticket and expiry is right. I've only used what you gave me.
- [Any specific question, eg "Is your first aid still current?"]

**(Kit only)** Also attached: your cover letter template, SEEK and LinkedIn summary, a target list from 10 current ads, and 6 interview examples built from your own stories. Practise the examples out loud a few times. They're there to jog your memory, not to be read word for word.

You've got one round of changes within 14 days, so just reply to this email with anything you want tweaked.

When you start applying, track every one (the free tracker is here: getfifoready.com/application-tracker) and follow up after 5 to 7 days where the ad allows it.

I can't promise anyone a job, but your resume shouldn't be the thing holding you back now. Good luck with it.

Cheers,
PJ
Get FIFO Ready

### C. Teardown delivery email with upgrade offer

**Subject:** Your Resume Teardown, [First name]

G'day [First name],

Your Teardown is attached. The short version: [one-line verdict, eg "your experience is solid, it's just buried. Fix the top third first."]

The three things I'd do this week:
1. [Fix 1]
2. [Fix 2]
3. [Fix 3]

Everything else is in the PDF, with example rewrites you can copy.

If you'd rather I do the rewrite for you, your $69 comes straight off:
- **FIFO Resume Rewrite** ($199, so $130 for you): https://buy.stripe.com/fZu8wQbTT4Ob8O2eyJa3u07
- **FIFO Application Kit** ($349, so $280 for you, adds cover letter, SEEK/LinkedIn summary and interview examples): https://buy.stripe.com/5kQcN6bTTbcz8O2cqBa3u08

Pop in code **[CODE]** at checkout. It's good until **[date, 14 days from today]**. No pressure at all, plenty of people make the changes themselves and that's fine by me.

Any questions about the notes, just reply.

Cheers,
PJ
Get FIFO Ready

#### C2. Day 7 nudge (only one, skip if they've already replied or upgraded)

**Subject:** How'd the changes go?

G'day [First name],

Just checking in. Did you get a chance to fix the top third?

If you're stuck or short on time, your $69 credit for the Rewrite is still good until [date] with code [CODE]. Otherwise, all the best with the applications.

Cheers,
PJ

### D. Intake chase email (paid, no intake after 24 hours)

**Subject:** Quick one so I can start on your resume

G'day [First name],

Thanks for grabbing the [Teardown / Rewrite / Application Kit]. I can't get started until I've got your details, and I haven't seen your form come through yet.

It takes about 10 minutes: [https://getfifoready.com/thank-you-teardown | /thank-you-rewrite | /thank-you-kit]

If it's easier, just reply to this email with:
- Your current resume (remove your date of birth, home address and licence numbers first)
- The role you're going for (or "not sure")
- Where you're based and what rosters you can do
- Tickets and licences you currently hold

Your [3 / 5 / 7] business days start once I've got it.

Cheers,
PJ
Get FIFO Ready

(Second chase at day 4 if still nothing, one line: "Still keen to get this done for you, just need your details. Reply here whenever suits.")

### E. PJ's 15-minute review checklist

Do it on the phone or laptop. Tick through, fix in the doc, then send.

**Minutes 0 to 3: the basics**
- [ ] Right name, right email, right product (check Teardown credit)
- [ ] Target role makes sense for this person
- [ ] Nothing invented: every ticket, job and date is from their intake
- [ ] DOB, home address and licence numbers removed

**Minutes 3 to 10: site reality (the bit only PJ can do)**
- [ ] Would a supervisor or hiring person on site get it in a few seconds?
- [ ] Tickets advice is realistic (not telling them to buy stuff they don't need)
- [ ] Site language is right and not overdone (no fake jargon)
- [ ] The role pick is realistic for their location, work rights and licence
- [ ] Anything you'd tell a mate differently? Change it

**Minutes 10 to 15: the email**
- [ ] No job or interview promises, no recruiter vibe
- [ ] Sounds like you, not a robot (fix any line you wouldn't say)
- [ ] Attachments are there (Word + PDF, or the Teardown PDF)
- [ ] Upgrade code and expiry date correct (Teardown only)
- [ ] Hit send from pj@thataibloke.com, then tell me so I update the tracker

### F. Feedback ask (day 14 after delivery)

**Subject:** How's it going with the new resume?

G'day [First name],

How have the applications been going since the rewrite?

I'd really appreciate a couple of honest lines on what it was like working with me and whether the resume helped. Good or bad, both help me.

If you're happy for me to share it on the site or Facebook, let me know and I'll only use your first name and the role you're going for. If you'd rather keep it private, that's completely fine.

Cheers,
PJ

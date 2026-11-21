# Checker plan email (personal, one per checker lead)

DRAFT TEMPLATE. Each send still goes past PJ first.

**When:** within 1 business day of a `checker-plan-email` submission (the site promises "usually within a day or two").
**Who gets it:** only people who ticked the consent box on the checker email form.
**From:** PJ from Get FIFO Ready <pj@thataibloke.com>
**Attach:** `/workspace/fifo-ready/assets/top-third-checklist.pdf`. Name the attachment `Resume-Top-Third-Checklist.pdf`.
**Teardown link:** https://buy.stripe.com/eVqdRabTTa8v8O28ala3u05 (more info: https://getfifoready.com/resume-rewrite)

## How it runs
1. Each morning I check Netlify (read-only) for new `checker-plan-email` submissions.
2. For each one, I fill this template in: name, bottleneck paragraph, secondary line and a P.S. matched to how they found us.
3. The filled-in draft goes in the morning update. PJ reads it, tweaks a line if he wants, and sends it from pj@thataibloke.com with the PDF attached.
4. I log it in `ops/lead-tracker.csv` (source "Checker", stage "replied"). If they reply, the stage moves to "engaged" and I draft the next message for PJ.

## Merge fields (what the form actually captures)

The checker email form only sends these fields. Their other checker answers (location, roles, tickets, experience) are worked out in the browser and **not saved**, so the email can't quote them.

| Field | Form name | Example |
|---|---|---|
| [first name] | `name` | Jess |
| [email] | `email` | jess@example.com |
| [bottleneck] | `bottleneck` | Resume positioning issue |
| [secondary] | `secondary` | Role targeting issue |
| [source] | `utm_source` / `landing_page` | facebook, google, tiktok, (blank) |

The checker can give one of six results: `Resume positioning issue`, `Role targeting issue`, `Ticket confusion issue`, `Application system issue`, `Missing basics / proof issue`, `Work-rights/location scope issue`.

---

## The email

**Subject:** Your FIFO plan, [first name] (plus the checklist)
**Preview text:** What the checker picked up, and the first thing I'd fix.

G'day [first name],

PJ here from Get FIFO Ready. Thanks for running the checker. As promised, here's your plan and the resume top-third checklist (attached).

**What the checker picked up**
Main thing: **[bottleneck]**
Worth a look too: **[secondary]**

[BOTTLENECK PARAGRAPH: paste the matching block from below]

**Your next 7 days**
1. Pick one target role. Not "anything FIFO".
2. Pull up 10 current ads for that role and write down what keeps coming up.
3. Fix the top third of your resume using the attached checklist.
4. Send 10 applications and track every one (free tracker: getfifoready.com/application-tracker).
5. Follow up after 5 to 7 days where the ad allows it.

If you only do one thing this week, do number 3. It's the bit you control.

**If you want a second set of eyes**
I do a Resume Teardown for $69. I go through your resume line by line for one realistic FIFO role and send back plain-English notes, example rewrites and a ticket reality check from 10 current ads, within 3 business days. If you then want me to rewrite it, the $69 comes off the Rewrite or the Application Kit within 14 days.
Grab one here: https://buy.stripe.com/eVqdRabTTa8v8O28ala3u05
No pressure though. Plenty of people use the checklist, sort it themselves, and that's sweet by me.

Got a question? Just hit reply and tell me what role you're going for. I read every reply.

Cheers,
PJ
Underground mine worker and ERT, Get FIFO Ready
getfifoready.com

[P.S. LINE: optional, see below]

*You're getting this because you asked for your FIFO plan at getfifoready.com. If you don't want any more emails from me, just reply "stop". Get FIFO Ready, a registered business name of Peter James Adami, ABN <ABN_REDACTED>.*

---

## Bottleneck paragraphs (paste the one that matches [bottleneck])

**Resume positioning issue**
You've probably got useful experience, but your resume isn't showing it fast enough. Whoever opens it might only give it a few seconds, and if your licences, tickets and shift work are on page 2, they don't get seen. The checklist is built for exactly this. Start with section 1 (the four must-haves) and the fill-in-the-blanks top third on page 2.

**Role targeting issue**
It looks like you might be applying too broadly, or for roles that aren't realistic entry points yet. A resume aimed at "anything FIFO" reads weaker than one aimed at one job. Utility, camp, trade assistant, stores and trainee operator roles are where a lot of people get their start. Pick the one that fits what you've already done, then do the 10-ad test in section 4 of the checklist.

**Ticket confusion issue**
Sounds like you might be stuck on "which ticket do I buy?". If you haven't got it, get First Aid with CPR (HLTAID011) first. Every site needs it before you step on site. Past that, hold off: a lot of sites train you for the role you get. Before you spend on anything else, do the 10-ad test in section 4 of the checklist. If a ticket shows up in 7 out of 10 ads for your role, it's worth thinking about. If it shows up once as "desirable", hold your money. And whatever tickets you already have should be in your top third, not at the bottom.

**Application system issue**
Your process might be a bit random or low on volume. Getting into FIFO is mostly a numbers game with good aim: one target role, a sharp resume, 10 or more tracked applications a week, and a follow-up where the ad allows it. The free tracker on the site helps, and section 5 of the checklist covers what to check before each one goes out.

**Missing basics / proof issue**
You might be missing a few proof points that make you look site-ready. The base kit is a driver's licence, a recent police check and current First Aid with CPR. People get in through recruitment agencies with just those. Then add clear availability for rosters, or safety and procedure language on your resume. Some of these cost nothing to fix. Put your roster availability and location up top, and describe the procedures you already follow at work (pre-starts, checklists, food safety, PPE). Sections 1 and 3 of the checklist walk through it.

**Work-rights/location scope issue** (no Teardown pitch for this one)
Most of what I do is for people already in Australia with full work rights, and visa questions really need official advice. The Department of Home Affairs website (immi.homeaffairs.gov.au) or a registered migration agent is the place to start. The checklist will still help with your resume, but I'd sort the work-rights side first.
*For this result, delete the "If you want a second set of eyes" section from the email.*

## Secondary line (optional, one sentence after the main paragraph)
- Resume positioning: "Second thing: once your role is picked, make sure the top third says it."
- Role targeting: "Second thing: make sure every application is for the same one role."
- Ticket confusion: "Second thing: apart from First Aid and CPR, don't buy any tickets until you've done the 10-ad test."
- Application system: "Second thing: start tracking every application so you know what's working."
- Missing basics / proof: "Second thing: get licence, police check and First Aid/CPR into the top third, then register with a few recruitment agencies."
- Work-rights/location scope: "Second thing: check your work rights before spending money on tickets or courses."

## P.S. lines (pick one, or none)
- Came from Facebook: "P.S. If you saw me in one of the FIFO groups, cheers for clicking through."
- Came from TikTok: "P.S. If you found me on TikTok, there are more short tips going up each week."
- Rewrite: "P.S. If you'd rather I just do it for you, the full Rewrite is $199: getfifoready.com/resume-rewrite"

## Rules
- No job or interview promises. No recruiter claims. No em dashes.
- Don't invent checker answers we don't have. Only use [bottleneck] and [secondary].
- One email only from this template. Any more follow-up goes through `emails/checker-followup-sequence.md`, and only once PJ has set up an unsubscribe and postal address (or kept it as personal one-to-one replies).

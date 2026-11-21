# m4lkxx Grok Bot setup article — what applies to us

Date: Thursday, 19 Nov 2026 (Australia/Brisbane)
Source: [@m4lkxx, "Grok Bot: 6 Bots, 200+ Agents, a Smaller Bill (Full Setup)"](https://x.com/m4lkxx/status/2115775972536434946)
Status: read-only comparison. No routine, bot, or file outside `/workspace/scout` was changed, and no bot was messaged.

## 2-line summary

The article says Grok Bot usage is mostly wake-ups times re-reads: people who exported their usage (the author included) reported 75–88% of tokens going to re-reading old chat, not doing work. Its fix is a six-seat team (Chief, Ops, Checker, two specialists, Misc), with routines on a fresh bot, a check-before-run state file, one job per chat, proof before "done", and a gate based on what is hard to undo.

## Usage snapshot (this account only)

Figures below are from the Grok Bot usage report. No token or re-read share is available here, so none is estimated.

- Plan: Premium. The weekly usage limit is shared with the other apps on the plan.
- This week: **5.1% used**. Resets Thursday, 26 Nov 2026 at 12:45 Australia/Brisbane time. Additional usage credits left: **$0**.
- Last 7 days (12–19 Nov, UTC), shares of all Grok Bot usage: The Content Machine 37% (32% not from a routine); That AI Bloke 34% (33% not from a routine); The Freelancer 15% (Gig scan batches 6%, about 14 runs a week; 9% not from a routine); The Researcher 10% (Daily AI news 1%, Mon/Wed/Fri research 1%, pain-point scan <1%; 8% not from a routine). FIFO Ready 4%. Everyone else under 1%.
- Last 30 days (20 Oct–19 Nov, UTC): The Content Machine 29% (23% not from a routine); That AI Bloke 26% (25% not from a routine); The Freelancer 23% (Gig scan batches 9%, about 14 runs a week); FIFO Ready 7%; The Researcher 6% (each named routine 1% or less). On-demand usage was 4% of Grok Bot usage in this period.

Most usage is chat work, not scheduled routines. That matters for which tips are worth acting on.

## Tips we already follow

These line up with rules already in place, or with cuts already made:

- Stay silent unless there is real progress; updates in a few lines.
- Stop after two failed attempts.
- PJ's explicit approval before any send, post, publish, spend or live change (the article's "gate": reversible work first, stop at the irreversible step).
- Start from saved files and only re-check what changed (a looser version of check-before-run). The Researcher already keeps `seen.md`, opportunities and pain-point tallies, and stays quiet when a scan finds nothing new.
- Use ChatGPT Plus for heavy lifting (same direction as "script or a cheaper path before a long model pass").
- Work is already split by domain (That AI Bloke, The Content Machine, The Freelancer, FIFO Ready, and so on), not one bot wearing every hat.
- Autopilot is already off for anything external: drafts only, PJ sends or posts.
- The "brake" is already on: additional usage credits are $0, so work stops when included usage runs out.
- Several routines are already paused, merged or retired (Content Machine afternoon news scan; FIFO morning update and Messenger check; That AI Bloke tradie engagement and a merged site check; The DP Factory trimmed to a weekly sales check; Side Hustle CEO parked).

## Proposals (only what clearly applies and is not already in place)

Nothing below should be changed until PJ says yes. No savings figure is estimated, because the report does not show what a change would save.

### 1. The Freelancer — Gig scan batches: add a strict check-before-run

- **Bot / routine:** The Freelancer / Gig scan batches (about 14 runs a week; 6% of last-7-day usage, 9% of last-30-day usage — the largest live routine).
- **Exact change:** At the start of each run, read only a cheap signal (for example newest gig ID, result count, or last-updated time) and compare it to a small state file. If it matches, log `no_change` and stop. Do not open the boards or "take a quick look around" unless the signal changed. Then save the new value and do the full scan.
- **Expected benefit:** Unchanged boards would cost a short check instead of a full scan, without changing how often new gigs are caught. This is the article's Leak 4, aimed at the routine that actually uses a noticeable share.

### 2. The Researcher — move the four scheduled routines off this chat onto a routine-only bot

- **Bot / routine:** The Researcher / Daily 8am AI news; Mon/Wed/Fri 4:45am research; Mon/Wed/Fri 5:30am Facebook and Reddit scan; monthly backup. All four currently run inside this same long chat.
- **Exact change:** Give those routines their own fresh bot (same files, same rules, not used for daily chatting). Keep this bot for conversation and one-off research. Optionally repeat later for The Content Machine and That AI Bloke, whose chats are the two biggest usage shares, but whose named routines are a much smaller slice (a few percent each).
- **Expected benefit:** The article's Leak 1: a routine run would no longer re-read the daily conversation. Caveat: those four Researcher routines are only about 2% of last-7-day usage and 1% or less each over 30 days, and we cannot see a re-read share, so this is a structural cleanup more than a proven usage cut. Do not use this as a reason to start a new chat for the conversational work.

### 3. All bots — do not message a bot while one of its routines is running

- **Bot / routine:** House rule for PJ, and for bot-to-bot hand-offs (Researcher to The Content Machine or That AI Bloke, and the reverse).
- **Exact change:** If a routine is mid-run, wait until it finishes before sending a new message to that bot. Also cap a hand-off loop at two rounds with no progress (we already stop after two failed attempts at the same approach; this just applies the same cap to bot-to-bot chatter).
- **Expected benefit:** Avoids the article's Leak 9, where messaging a bot during a routine makes the routine run again, and Leak 5, where bot-to-bot turns each count against the week. Costs nothing to adopt.

### 4. The Content Machine — check-before-run on the two daily scheduled jobs

- **Bot / routine:** The Content Machine / Morning X stats + 1–2 creative post drafts (2% last 7 days, 3% last 30 days, about 7 runs a week) and Daily reply check + drafts (1% in both windows, about 7 runs a week).
- **Exact change:** Same pattern as proposal 1: compare a last-stats snapshot or last-seen reply timestamp to a state file first; if nothing changed, stay silent and stop. Keep the current "draft only, PJ approves" rule.
- **Expected benefit:** Quiet mornings would not turn into a full stats or inbox pass. Smaller share than the Freelancer scans, but these run every day.

### 5. The Content Machine and That AI Bloke — a short "done when" checklist before a job is reported done

- **Bot / routine:** The two highest-usage bots, on one-off chat work (32% and 33% of last-7-day usage, not from a routine), not on a new scheduled routine.
- **Exact change:** Add 2–3 pass/fail lines to each bot's description (for example: source cited; no private details in public copy; the exact approval question is included). Before it says a job is done, it must write pass or fail for each line and stop if any fail.
- **Expected benefit:** The article's Level 2 "proof before done". This is mainly fewer redo turns, not a scheduled-usage cut. No saving is claimed.

## Already considered, not recommended

- **Rebuild as six seats (Chief, Ops, Checker, two specialists, Misc), or add a 30-minute Ops board sweep.** We already have more than two real specialist domains. A frequent Ops sweep would add wake-ups, which is the opposite of what this roster needs. Dr. Eggbot's one-shot install is the same rebuild.
- **Duplicate or restart long chats to cut re-reads.** The article argues this is the big saving (one user reported a turn falling from 158.8K tokens to 35.7K after Duplicate). We cannot see token re-reads on this account, and most usage here is the chat work itself, so this is not a proposal.
- **Raise autonomy, or add Allow rules for 3am jobs.** PJ already wants drafts and an explicit yes before anything goes out. Leave that as it is.
- **Trim Side Hustle CEO, The DP Factory, or other low-use bots again.** Already parked or trimmed; last-7-day share for each is under 1%.
- **A new weekly "Friday receipt" routine.** A usage audit was already done in mid-November, and a new weekly audit would itself use usage. Revisit only if the weekly limit starts getting close.

## Claims in the article that look unverified, or do not apply here

- **75–88% of tokens spent re-reading old chat, and figures such as $397/month or 12x for a 5-minute vs hourly routine.** These are other people's usage exports or Grok 4.6 API-rate models, not this account's bill. The article itself says every $397 and 90% in posts is a yardstick, and the only meter that is real is yours. We cannot confirm a re-read share from the usage report we have.
- **Lingxi Li running 200+ cloud agents with six bots, and Lauren Tan shipping 2,000+ PRs in a month.** Team anecdotes from people who build Grok Bot. They are not evidence that this roster should look the same.
- **Tight clocks (every 5 or 15 minutes) as the main leak.** None of our live routines run faster than about twice a day. The expensive pattern here is a small number of chatty specialist bots, plus The Freelancer's 14 weekly gig-scan runs.
- **Group chats where every bot answers every message.** Deleted bots, group chats and other people's bots were under 1% of last-7-day and last-30-day usage, so this is not a current problem.
- **One shared computer is not six security zones.** Worth remembering (browser logins and files are shared across the roster, including BTC Accumulator and The Gate Keeper), but it is a warning, not a setup change proposed here.

## Suggested order if PJ wants to act

Ask first, then change one thing at a time: (1) Freelancer check-before-run, (2) the no-message-during-a-routine house rule, (3) Content Machine check-before-run, (4) Researcher routine-only bot, (5) done-when checklists. Measure the weekly % used before and after each change. Nothing is to be applied until PJ approves the specific change.

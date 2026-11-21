# Follow-up rules: how leads move through the tracker

Applies to `ops/lead-tracker.csv`. Backup of the file before these columns were added: `ops/lead-tracker.bak-20261021.csv`.
Nothing here sends anything by itself. Every message is drafted by me, shown in the morning update, and sent by PJ (or by me only after PJ approves that exact message).

## Columns added 21 Oct 2026
- **activity** (was called `stage`): what we last did, in plain words (replied, skipped, posted, superseded, referral partner). Kept so no history is lost.
- **stage**: where the lead sits in the sales funnel. One of: `new`, `engaged`, `offered`, `followup1`, `followup2`, `paid`, `lost`.
- **next_action_date**: the date (YYYY-MM-DD, Brisbane time) the next check or draft is due. Blank means nothing is due.

A blank `stage` means the row isn't a sales lead: a duplicate (superseded) row, the favour post, or a referral partner (Chris Fleming). Count only the latest row per person.

## Stages

| Stage | Means | Next action | next_action_date |
|---|---|---|---|
| `new` | PJ replied publicly (group comment) or they're on a list, but they haven't responded yet | Check the thread for a reply. Don't DM them. | Day 3 after PJ's reply, then day 7 |
| `engaged` | They replied, asked a question, messaged PJ or signed up for the free check | Draft the offer DM (`funnel-v2/outreach-followups.md` #1) for PJ | Same day or next morning |
| `offered` | The offer DM (or a reply with a paid mention) has been sent | Wait. If no reply, draft nudge 1 | Offer date + 3 days |
| `followup1` | Nudge 1 sent | Wait. If no reply, draft nudge 2 | Nudge 1 date + 4 days (day 7 overall) |
| `followup2` | Nudge 2 (final) sent | Wait for a reply. If none, close | Nudge 2 date + 7 days |
| `paid` | Payment matched in Stripe | Delivery prep (`funnel-v2/delivery-prep.md`) | Delivery due date |
| `lost` | Not a fit, said no, PJ chose not to follow up, or no reply after the full sequence | Nothing. Only re-open if they message first | Blank |

## The rules
1. **Public reply with no response (`new`):** check on day 3 and day 7. No response by day 7 = `lost`. We never DM someone who hasn't engaged.
2. **They respond (any stage):** move to `engaged`, stop any nudges, and draft a proper answer that fits what they said. Read their full post and comments first. If they ask a price question, use template #4; "is it worth it", template #5.
3. **Offer sent:** stage `offered`, next_action_date = +3 days.
4. **No reply at day 3:** draft nudge 1. Once sent: `followup1`, next_action_date = +4 days.
5. **No reply at day 7:** draft nudge 2 (final). Once sent: `followup2`, next_action_date = +7 days.
6. **No reply 7 days after nudge 2:** `lost`. Stop. Never more than one offer and two nudges.
7. **Paid:** `paid`, record amount in `amount`, product in `offer`, then follow the delivery playbook. Teardown buyers get their own upgrade follow-ups (playbook C2), not these nudges.
8. **"No thanks", "not now" or any sign they're annoyed:** `lost` straight away, with a friendly one-line reply if it suits.
9. **Low paid-fit:** overseas or visa-dependent with no Aussie work rights, working holiday "any work" posts, joke posts, or anyone PJ says to leave. Goodwill replies only, stage `lost`.
10. **Old posts (over 4 weeks old when we replied):** one check at day 3, then `lost`.
11. **Free check signups:** stage `engaged` the day they sign up (source "free-resume-check form"). They get the 3-email sequence (`funnel-v2/email-sequence.md`), not DMs. If they reply to an email, treat it like rule 2.

## Morning update routine (approval-gated)
Each morning I:
1. **Sort new leads.** New group comments, message requests, Netlify `free-resume-check` and contact form signups, and Stripe payments. Add a row for each with a stage and next_action_date.
2. **List what's due.** Every row where `next_action_date` is today or earlier, grouped as: checks (no draft needed), drafts to approve, closes (moving to `lost`).
3. **Draft follow-ups.** For each one due, a ready-to-send message filled in from their own post, for PJ to approve.
4. **Prep delivery.** For any new `paid` row, create the job folder from `funnel-v2/delivery/job-template/` and draft the intake or welcome email.
5. **Report the scoreboard.** Paid so far against the goal of 5 by mid-November, plus counts per stage.

After PJ sends something, I update `stage`, `next_action_date` and `notes` with what went out and when.

## Current state (21 Oct 2026, after backfill)
- Paid: 0 of 5.
- `offered`: Zac Pearce (soft paid mention 20 Oct). Nudge 1 due 23 Oct.
- `new`, check due today (21 Oct): Sharnae Parker (warmest), Yuka Yamashita and Shawn Bwack Bowes (close if no reply).
- `new`, check due 22 Oct: Valentine Delom, Michael Donaldson. 23 Oct: CharmingElk2309, Harry Shon, John Silvestre. 24 Oct: Sonny Innes. 25 Oct: MagicalLlama4720.
- Chris Fleming (referral partner, no stage): 22 Oct reminder to ask PJ about the LinkedIn post he offered to reshare.

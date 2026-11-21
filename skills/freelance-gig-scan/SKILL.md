---
name: Freelance gig scan
description: >-
  Use when running a scheduled scan of freelance marketplaces (Upwork,
  Freelancer and similar) for jobs worth bidding on, and deciding whether to
  tell the user.
---
# Freelance gig scan

1. **Start from saved state.** Read the scan state file and the gig tracker CSV first: last scan time, bids placed today against the daily cap, Connects or credit balance, live proposals and follow-ups due. Only re-check what's new since the last scan.
2. **Pull new jobs per lane.** Use a connector where one exists (for example the Upwork connector's job search) before the browser. Search only the user's approved lanes and skip any lanes they've dropped.
3. **Filter hard.** Keep a job only if:
   - the client is payment-verified with decent reviews or spend
   - it fits the lane and budget band
   - competition is reasonable (not crowded)
   - there's no blocker (needs a licence or credential the user lacks, preferred qualifications they don't meet, or a skipped category)
4. **Rank** the survivors by money soonest and fit. Paid trials that lead to repeat work rank high.
5. **Draft the best one or two** with the freelance proposal draft skill, and save each to a dated file.
6. **Check live work.** Look for client replies in marketplace messages and email, payments received, and any offers or interviews.
7. **Update files.** Append to the scan state file and update tracker rows with status and file paths.
8. **Decide whether to message the user.** Only message for a bid worth placing, a client reply, money in, or something urgent. Keep it short (about 4 lines) and never send "nothing new" posts. Spending, applying and sending all wait for the user's explicit OK.
9. **Stop rule.** After 2 failed attempts on the same step, note it in the state file and move on.

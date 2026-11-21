# Battery Rebate Watch: plan

*Written 26 Oct 2026 (AEST). Nothing has been bought, signed up for, emailed or published yet.*

## 1. The brand
**Battery Rebate Watch.** It's a plain-English site and newsletter for Aussies with solar who are thinking about a home battery. It counts down to each rebate cut, works out your rebate, lists state extras, and (once people share them) shows real prices paid.

## 2. Domain options (checked 26 Oct 2026, 11:30 pm AEST, using RDAP)
"Not registered" means the official registry RDAP server returned "not found". That's a strong sign it's free, but confirm at checkout because some names are reserved or premium.

| Domain | Result | Notes |
|---|---|---|
| **batteryrebatewatch.com.au** | Not registered | **Top pick.** Aussies trust .com.au. Needs an ABN, which you have. |
| batteryrebatewatch.au | Not registered | Short .au. Grab it too only if it's cheap, to protect the name. |
| batteryrebatewatch.com | Not registered | Good backup. No ABN needed. |
| rebatewatch.com.au | Not registered | Shorter and broader (could cover solar and EV rebates later). Needs an ABN. |
| homebatterywatch.com.au | Not registered | Alternative. Needs an ABN. |

Registries checked: rdap.cctld.au (.au), rdap.verisign.com (.com). I tested known domains first to confirm the lookup works.

## 3. Things that need your OK (with costs)
Nothing below has been done. Just reply "yes" to each one you want.

| # | Step | Cost | What I need from you |
|---|---|---|---|
| 1 | Buy **batteryrebatewatch.com.au** | About $10 to $25 a year (check the price at checkout) | Your yes, plus your ABN at checkout |
| 2 | Create a free Cloudflare account and deploy the site to Cloudflare Pages, then connect the domain | Free | Yes, plus you sign in once |
| 3 | Create a free Beehiiv newsletter and connect the signup box | Free plan | Yes, plus the sending email address |
| 4 | Apply to **Solar Sumo**'s affiliate program (about $25 a lead, from earlier research) | Free | Yes. They may want your ABN and bank details |
| 5 | Apply to **VoltX** via Commission Factory | Free | Yes |
| 6 | Apply to **Solar Choice**'s partner program | Free | Yes |
| 7 | Apply to **Why Solar**'s partner program | Free | Yes |
| 8 | Switch on the "What Aussies paid" form (free form backend such as Cloudflare Pages Functions plus a free database, or a free Tally/Google Form) | Free | Yes |
| 9 | Optional: free Google Search Console and Cloudflare Web Analytics | Free | Yes |
| 10 | Optional: email the NSW Government asking to be listed as a VPP comparison site (their VPP page lists comparison sites, and invites others to apply by email) | Free | Yes, and approve the exact email first |

**Total cash: about $10 to $25.** That's well under your $50.

## 4. 9-week launch plan (to 1 Jan 2027)
| Week | Dates | Goal |
|---|---|---|
| 1 | 27 Oct – 2 Nov | You approve steps 1 to 3. Buy the domain, deploy, connect the newsletter. Site goes live. |
| 2 | 3 – 9 Nov | Apply to affiliates (steps 4 to 7). Switch on the quote form. Submit the site to Google. |
| 3 | 10 – 16 Nov | Publish 3 guides: "Is my battery quote fair?", "Usable vs nominal kWh", "Install before 1 Jan: what to ask your installer". |
| 4 | 17 – 23 Nov | First newsletter. Share the calculator in Aussie solar communities (Reddit, Facebook groups, Whirlpool), following each group's rules. |
| 5 | 24 – 30 Nov | Put affiliate links into the "Get quotes" slots once approved. Add state pages (e.g. "WA battery rebate + federal combined"). |
| 6 | 1 – 7 Dec | "4 weeks left" push: newsletter plus social posts. Publish the first real prices if 5 or more have been shared. |
| 7 | 8 – 14 Dec | Guide: "Missed the 1 Jan cut? What 5.7 means for you". Update the countdown for the 1 Jul 2027 step-down (5.7 to 5.2). |
| 8 | 15 – 21 Dec | Final reminder newsletter. Re-check all official sources. |
| 9 | 22 Dec – 1 Jan | On 1 Jan the site switches automatically to the 5.7 factor and counts down to 1 Jul 2027. Post a "the rebate just dropped" update. |

Note: the countdown and calculator roll over by themselves. They read the schedule in `data/rebates.json`.

## 5. Weekly autopilot
**What the AI does each week (about 1 hour, no input needed):**
1. Re-checks every source URL in `data/rebates.json` (CER, DCCEEW and the state pages). It updates the figures and `date_checked`, runs `scripts/build_data.py` and `scripts/build_pages.py`, and flags any change to you.
2. Drafts the weekly newsletter: countdown, any rule changes, one guide, and new shared prices.
3. Moderates new price submissions (removes junk and personal info) and publishes only real ones.
4. Drafts 1 new guide or state page and 3 short social posts.
5. Checks affiliate dashboards and site stats, then sends you a 5-line summary.

**What you do (under 15 minutes):**
1. Read the 5-line summary (2 min).
2. Approve or tweak the newsletter draft and hit send, or let me send once you've said that's OK (5 min).
3. Approve any data change or new guide (5 min).
4. Answer any partner or reader email that needs a human (3 min).

## 6. Facts and caveats
- The federal factors (6.8 now, 5.7 from 1 Jan 2027, then 5.2, 4.6, 4.1, 3.6, 3.1, 2.6, 2.1), the taper (100% / 60% / 15%), the 50 kWh cap and the 5 to 100 kWh eligibility were all verified on Clean Energy Regulator pages on 26 Oct 2026.
- The DCCEEW pages could not be fetched directly (server error). Their content was confirmed through the search index, and it matches CER.
- The $40 STC price is the fixed Clearing House price (excl. GST, per CER). Real discounts can be lower. The site says so and lets users change it.
- Affiliate payout figures come from the earlier research and have not been re-verified.

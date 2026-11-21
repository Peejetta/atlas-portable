# Funnel v2: everything at a glance

Prepared Wed 21 Oct 2026. Goal: 5 paying clients by mid-November. Currently 0.

## Deploy status (LIVE, 21 Oct 2026 ~1:50pm AEST, approved by PJ)
- Prod deploy: `6ad8367b196ed770fb53a4fe`. Rollback: `6ad7ccf2f5436cf687dafb93` (SEO fixes). Backup of pre-deploy site-preview + ROLLBACK.txt: `/tmp/bak-funnelv2-20261021-134914/`
- Live: new offer copy on index, pricing, resume-rewrite; intake fields (fly_from, available_from) on thank-you-rewrite and thank-you-kit; `/free-resume-check` (form `free-resume-check`, detected by Netlify, id 6ad8368293f4bbc611f7652f); `/thanks-resume-check` (noindex, not in sitemap); `/downloads/10-second-resume-check.pdf`.
- **Agency call list LIVE (approved by PJ 21 Oct, deployed ~2:50pm AEST)**: prod deploy `6ad8442491d9cd74246d79cc`, rollback `6ad8367b196ed770fb53a4fe`. Backup + ROLLBACK.txt: `/tmp/bak-kitcalllist-20261021-144753/`. Diff: `kit-calllist.diff`. Kit card line on index, pricing, resume-rewrite: "Agency call list: the recruitment and labour-hire agencies advertising your role in your area right now, from current ads, and who to ring first". Kit JSON-LD offer descriptions, index hero Kit note, faq (visible + JSON-LD), terms Kit clause and thank-you-kit delivery line updated to match. Restored in `tools/patch_site.py` (dry-run against the pre-v2 backup passes).
- "Not a recruiter" removed from about, faq (incl. JSON-LD), terms; replaced with "works in an underground mine" wording. FAQ "language that mining recruiters respect" reworded. 4 em dashes cleaned on about.html.
- Sitemap: `/free-resume-check` added (29 URLs), lastmod bumped on changed pages. Breadcrumb JSON-LD added to free-resume-check.
- Stripe links unchanged. site-seo-staged guides still held, not deployed.
- Still not done: email sequence sending (form page says "I'll email you a copy too" and "3 short emails over a week", so downloads need manual follow-up from PJ until a sender is set up).

## What's here
| File | What it is |
|---|---|
| `offer-v2.md` | Tightened copy for the $69 Teardown, $199 Rewrite (hero) and $349 Kit: pain, outcome, exact deliverables, turnaround, who it's for and not for, FAQ, and a quick plan to test it on the next 10 to 15 leads |
| `site/` | Copies of only the affected pages with the new copy applied (same design and CSS): `index.html`, `pricing.html`, `resume-rewrite.html`, `thank-you-rewrite.html` and `thank-you-kit.html` (2 new intake fields: airport and start date), plus new `free-resume-check.html`, `thanks-resume-check.html`, `downloads/10-second-resume-check.pdf` |
| `site.diff` | Line-by-line diff of `site/` against `site-preview/` (live) |
| `10-second-resume-check.pdf` | The free lead magnet, 2 printable A4 pages. Source in `lead-magnet/` (`.md`, `.html`, `render.py`) |
| `email-sequence.md` | 3 plain-text emails over 7 days for checklist downloaders (day 0 checklist + agency tip, day 3 mistakes + Teardown, day 7 soft close on $69/$199) |
| `outreach-followups.md` | Facebook DM templates: offer DM after someone engages, day 3 nudge, day 7 final nudge, then stop. Plus "how much?" and "is it worth it?" replies |
| `delivery-prep.md` | What gets created the moment a payment lands, per tier |
| `delivery/job-template/` | The job folder template and `new-job.sh` (job card, welcome/intake email, resume template, agency call script, follow-up email, Teardown report outline, Kit extras and agency call list) |
| `content/sales-posts-week1.md` | 2 posts (How I actually got in; before and after resume section), LinkedIn and Facebook versions, each with a soft offer |
| `tools/patch_site.py` | Rebuilds `site/` from `site-preview/` (rerun if live pages change first) |

Also changed outside funnel-v2 (box only, not live):
- `ops/lead-tracker.csv`: old `stage` column renamed `activity`; new `stage` and `next_action_date` columns filled for all 25 rows. Backup: `ops/lead-tracker.bak-20261021.csv`
- `ops/follow-up-rules.md`: the stage logic and the morning-update routine

## Needs PJ's approval before going live
(1-3 and 7 approved and deployed 21 Oct.)
1. **Site copy** (`site/` pages): the new hero, pricing cards and FAQ. One deploy.
2. **Free resume check page + PDF + Netlify form** (`free-resume-check`): adds a new form and an email signup. Same deploy. Also add `/free-resume-check` to the sitemap and decide where to link it (suggest: pricing page, rewrite page, footer guides row).
3. **New intake fields** (airport, start date) on the Rewrite and Kit thank-you pages. Same deploy.
4. **Email sequence:** how to send it (manual by PJ at first, or a free Kit/MailerLite account), the sending address, and a postal address or PO box for the Spam Act footer.
5. **Each DM** before it's sent (templates are drafts; I fill them per person).
6. **Each post** before it goes up. Post 1 has an optional line only PJ can write.
7. ~~**Kit change:** agency call list in the $349 Kit.~~ Approved and live 21 Oct.

## Recommended order
1. **Today:** use the new offer DM and the "how much?" reply on anyone who engages. No site change needed. Zac Pearce nudge 1 is due 23 Oct.
2. **Thu 22 Oct:** post 1 (How I got in) on LinkedIn and PJ's Facebook. Use the homepage checker link if the free check page isn't live yet.
3. **Once PJ OKs it:** deploy `site/` in one go (copy, free check page, PDF, intake fields). Rollback = the current prod deploy.
4. **Set up the email sequence** (manual to start is fine).
5. **Mon 26 Oct:** post 2 (before and after).
6. **After 10 offers:** read the numbers in the tracker and adjust (see the validation plan in `offer-v2.md`).

## Loose ends spotted (not touched)
- "Not a recruiter" fixed on live pages 21 Oct. Still in the old top-third checklist (`assets/`). Also in the delivery playbook's Teardown footer.
- Em dashes are on about 12 live pages (eg `how-to-get-fifo-job-australia.html`, `underground-mining-jobs-no-experience.html`, `sample-review.html`, `thanks.html` title) and in `explore-mining.html`. Worth a clean-up pass in the next deploy.
- The homepage checker form promises the old top-third checklist. Could swap it for the new 10-second check later so there's only one lead magnet.


## Deploy 21 Oct 2026, ~11:15pm AEST: free check CTA, proof section, buy-click tracking
- Prod deploy: `6ad8bacb1ce431601df79120`. Rollback: `6ad8442491d9cd74246d79cc`.
- Details and verification are in `site-staged-cta/README.md`. Diffs are in `site-staged-cta-diffs/`.
- Buy clicks now show in Netlify Analytics as /ck/buy-teardown, /ck/buy-rewrite and /ck/buy-kit, and in GA4 as `begin_checkout`.

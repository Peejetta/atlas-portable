# That AI Bloke: Freelance Playbook (goal: 5 paid jobs by 31 Oct 2026, reset 22 Oct; was 15)

Written 18 Oct 2026. Covers Fiverr (@peejetta), Freelancer (@Thataibloke), Airtasker and whether to bother with Upwork.
**APPROVAL RULE (18 Oct 2026, overrides anything below):** The 17 Oct standing bid permission is REVOKED. Every bid, offer, message, submission, post or spend needs PJ's explicit OK in chat first. Bids go to him in numbered batches (7am, 12pm, 6pm, 9pm) and only the approved numbers are placed. Any mention of a 'standing permission' or 'speed mode' auto-bidding below is outdated.


> **BID RULES AND GOAL (22 Oct 2026, 6:51pm AEST, PJ approved; overrides the old 21 Oct "Freelancer bids only at 18/20+" rule and any 15-job target below):**
> - **Goal:** 5 paid jobs by 31 Oct 2026 (1 of 5 done: J01 John). Direct Stripe-paid jobs still count.
> - **Freelancer:** bid only when a job scores **15/20 or more AND passes all early-bid filters**: posted under 3 hrs ago, under 25 bids (any count OK for a multi-hire paid test), payment verified client, fixed price US$50 to 300 (or AUD/GBP equivalent). About 2 bids a day; keep 3 spare for a hot lead.
> - **Airtasker:** free, so 11/20+ is still fine. Target tasks under 2 hrs old with under 15 offers. **Price at budget or 10 to 15% under it until we have 3 reviews. No A$150 floor** on Airtasker (the Specialist A$150 floor no longer applies there).
> - Lanes (6:51pm, now superseded by the 7:29pm Lanes block below): short writing jobs and paid writing tests on Freelancer, fresh resume and cover letter tasks on Airtasker. Social media only when it's a standout defined deliverable. Detail: ops/strategy/hit-rate-review-2026-10-22.md.
> - Approval rules unchanged: nothing applied for, sent, submitted or spent without PJ's explicit OK.

> **LANES (22 Oct 2026, 7:29pm AEST, PJ approved; overrides the Lanes line above):** Detail: ops/strategy/niche-and-pricing-research-2026-10-22.md.
> 1. **MAIN lane: spreadsheet and data fixes.** Excel and Google Sheets cleanup, dedupe, formulas (SUMIFS, XLOOKUP, IF and friends), simple dashboards, PDF to Excel, CSV merges. Scan Freelancer, Airtasker ("excel", "spreadsheet", "google sheets", "pdf to excel", "data cleaning", "csv") and run one Fiverr gig (draft: ops/fiverr/gig-spreadsheet-cleanup-draft.md, not live until PJ OKs it).
>    - **Price bands:** Freelancer US$30 to 150 fixed (for spreadsheet jobs the early-bid budget floor drops from US$50 to US$30). Airtasker A$40 to 150 (at or just under budget until 3 reviews). Fiverr packages US$15 / 35 / 75.
>    - **Proof:** ops/proof-pack/spreadsheets/ (customer list before and after, sales tracker dashboard, gig images in previews/). All made-up data, say so if asked.
>    - **Proposal:** offer-templates.md section (d), free fix of the first 20 rows as a mini sample.
>    - **Only bid when** the file type and size are clear enough to quote, the job doesn't need macros/VBA, Power BI, a live database login or ongoing data entry by hand.
> 2. **Review builder: quick A$30 to 80 Airtasker tasks.** Resume, cover letter and proofread jobs we can turn around same day. Goal is reviews, not margin. **After 5 reviews, lift prices 20 to 30%** (and drop the "at or under budget" rule).
> 3. **PARKED: chatbot and automation marketplace bids** (chatbots, Zapier, Make, n8n, GHL) until we have **3+ reviews**. Keep the templates (a) to (c) for direct local leads only.
> 4. Writing tests on Freelancer stay in (that's how we won J01). Social media only when it's a standout defined deliverable.
>
> **Spreadsheet delivery checklist (every job):**
> - [ ] Back up the original file untouched (client_original_YYYY-MM-DD.xlsx) before any change.
> - [ ] Work on a copy. Add a **'Change log' tab**: step, what changed, rows affected.
> - [ ] **Verify row counts:** rows in, minus dupes or blanks removed, equals rows out. Show it on a Summary tab.
> - [ ] **No formulas broken:** recalc (LibreOffice headless or openpyxl check), zero #REF, #N/A, #VALUE, #DIV/0. Totals match the source where they should.
> - [ ] Never invent data. Blanks stay blank and get flagged in a Check column.
> - [ ] Dates in Aussie or the client's format, numbers stored as numbers, not text.
> - [ ] Spot-check 10 random rows against the original (PJ, about 5 minutes) before delivery.
> - [ ] Hand over: cleaned file, short note of what changed, one round of tweaks included.

Sources are listed at the bottom with URLs. Where I give a number that isn't from a source, it's marked **(my estimate)**.

> **Update 18 Oct 2026, 6pm AEST: PJ approved all 5 recommendations.** Direct Stripe-paid jobs (platform = Direct in jobs-goal.csv) **count toward the 15**. Bid batches run up to 4 times a day. Quick-offer Stripe links: Resume Refresh $79 https://buy.stripe.com/6oU7sM0bb2G3d4igGRa3u09 · LinkedIn About Rewrite $59 https://buy.stripe.com/fZu9AU4rra8vaWa4Y9a3u0a · Cover Letter $39 https://buy.stripe.com/00w00k0bbgwT4xMaita3u0b (details in ops/quick-offers.md). Proof pack: ops/proof-pack/. Facebook drafts: ops/marketing/fb-fifo-drafts.md (not posted).

---

## 1. The honest bit first: is 15 paid jobs in 13 days realistic?

**Short answer: not from cold platform bidding alone. It's a stretch even with everything going right.** Here's why:

- **We're starting from zero.** As of today: about 10 bids and offers are out across Freelancer and Airtasker, nothing has been awarded, and John's Freelancer job (US$150) is the warmest lead.
- **Fiverr is slow for new sellers.** New sellers on r/Fiverr report waiting anywhere from a few days to several months for a first order, with 1 to 3 months commonly mentioned (these are self-reported anecdotes, not data) [R1][R2]. Fiverr itself says new freelancers with no orders mainly have keywords to work with, and that you should give gig changes 3 to 4 weeks before judging them [F1]. So Fiverr probably adds 0 to 2 orders by 31 Oct **(my estimate)**. Worth having, but you can't plan around it.
- **Freelancer caps bids.** Free members get 6 bids a month and Plus gets 100 [FL1]. The Plus trial is the only reason volume is possible there. Freelancer's own ranking guide says new accounts win by bidding early, writing relevant proposals and sponsoring bids [FL2].
- **Airtasker is crowded.** The tasks we've offered on already had 82 to 95 offers each (from our tracker). Airtasker offers are free to make, though, and you only pay the fee when assigned [AT1], so volume costs time, not money.
- **New-account win rates are low.** Reddit threads from new Upwork freelancers report first hires after anywhere from about 5 to over 100 proposals [R3][R4]. Treat that as the spread of luck, not a rate.
- **Hiring happens fast or not at all.** One agency's analysis of about 30,000 Upwork posts (Jul to Sep 2026) found only about 11% of posts reported a hire, with a median of about 10.6 hours from posting to hire and 76% of hires inside 24 hours [UW5]. It's a self-interested agency blog, but it lines up with Freelancer's "bid early" advice [FL2]. The point is that a once-a-day bid batch misses most of the window.
- **"Paid" and "completed" take extra time.** Fiverr earnings clear 14 days after completion for new sellers [F5]. A Fiverr order completed on 25 Oct won't be cash in hand by 31 Oct. We should count a job when **the client has paid into escrow and the work is accepted**, not when the cash clears.

**What it would actually take (my estimate):**

| Lever | Volume needed | Likely wins by 31 Oct |
|---|---|---|
| Airtasker remote offers (resume, writing, admin) | 8 to 12 tailored offers a day, made within an hour or two of posting | 2 to 5 |
| Freelancer (Plus trial bids) | 4 to 6 bids a day on fresh, small, fixed-price, payment-verified writing jobs | 1 to 4 |
| Fiverr (3 live gigs) | Fast replies, samples, no fiddling | 0 to 2 |
| Direct and warm network (FIFO Facebook groups, mates, past workmates), paid by Stripe link | 1 or 2 posts plus personal messages, PJ approved | 2 to 6 |
| Repeat and add-ons from early clients (cover letter after a resume, etc.) | Offer one at every delivery | 1 to 3 |
| **Total range** | | **about 6 to 20, middle case about 8 to 10** |

So: **15 is only on the table if we (a) count direct Stripe-paid jobs as well as platform jobs, (b) push hard on small fixed-price jobs at entry prices, and (c) bid within hours, not once a day.** If PJ only wants platform jobs to count, a realistic target is 5 to 8, and that would still be a great start (it gets Fiverr close to Level 1 and gives every platform its first reviews).

**PJ needs to make two calls:**
1. Do direct (Stripe) jobs count toward the 15? I recommend yes. They're real paid digital freelance jobs.
2. Can Freelancer and Airtasker bids go out as I find them, under the standing permission, instead of waiting for the 7am batch? I recommend yes, because speed is the biggest single lever we control. The morning batch then covers everything outside that permission.

---

## 2. Top tactics (what's working for top freelancers right now)

### Across every platform
1. **Bid early on fresh jobs.** Freelancer says early bidders "consistently win more projects" [FL2]. Upwork says to aim to be among the first few proposals and to skip posts that have been up a while [UW2]. The agency data above says the window is hours [UW5].
2. **Small, clear jobs first.** Upwork's own advice for a first job is to go for "a quick win" with a small, relatively easy project and nail the review [UW3]. Freelancer says "you don't need every project" and to bid only on genuine matches [FL3].
3. **Never copy and paste.** Freelancer says relevant proposals are "orders of magnitude more likely to be awarded" than generic ones [FL2]. Fiverr says to avoid generic templates for Mira and brief responses [F3]. Airtasker says to address the poster by name and tailor every offer [AT2].
4. **Short and specific.** Upwork suggests 100 to 300 words [UW1]. Freelancer says walls of text get skipped [FL4]. Upwork freelancer Hannes Jacobsson's structure: confirm what they need in their own words, show how you've solved it, then ask questions or suggest next steps [UW3].
5. **Lead with their problem in the first two lines.** That preview is all the client sees in the list. Danny Margulies, a well-known Upwork copywriter, recommends answering the client's screening questions first and making the opening all about them [UW2][UW6].
6. **Show proof, even with zero reviews.** Use portfolio and spec samples ("dream client" mock-ups are fine) plus a real photo and an intro video [F2][UW3]. For PJ: the FIFO article at thataibloke.com/blog/fifo-ai, plus a de-identified sample resume and a sample LinkedIn About section.
7. **Reply fast.** Fiverr: clients message several freelancers at once, so respond quickly, even with a Quick Response while you prepare a proper answer [F1]. Airtasker: try to respond within 30 minutes [AT3].
8. **Don't race to the bottom.** Freelancer: "You do not have to be the cheapest freelancer to be the right freelancer" [FL3]. Airtasker: price fairly and explain what's included [AT3].
9. **Vet the client.** Check payment verification, hiring history and how clear the brief is. Vague posts are a red flag [UW3]. We're already putting unverified Freelancer clients on HOLD, so keep doing that.
10. **Turn one job into two.** Upwork's advice is to treat every job as the start of a relationship [UW3]. Offer one natural add-on at delivery (cover letter, LinkedIn update, a second version).

### Fiverr (new seller)
- **Keywords are the main lever with no reviews.** Use the search bar autocomplete to find real buyer search terms. Put the strongest keyword in the title, and use tags for related terms rather than repeats [F1]. Titles start with "I will" plus a strong verb plus the main keyword [F4].
- **Diagnose by stage.** Low impressions point to keywords or demand. Impressions without clicks point to the thumbnail, title or price. Clicks without orders point to trust, so fix the description, gallery and FAQs, and add a video [F1].
- **Don't keep editing.** Give changes 3 to 4 weeks [F1]. So: one solid pass now, then leave it.
- **One gig focus is recommended, and new sellers are capped at 4** [F6][F7]. We have 3, so don't add a 4th until there are reviews.
- **Mira has replaced Briefs** [F8]. Fiverr's AI matching doesn't send job descriptions to freelancers when the client's budget is under $500 [F9]. So for small jobs, buyers find you through search and gig pages. Respond to any Mira matches quickly and personally.
- **Level 1 needs** a Success Score of 5+, a 4.4+ rating, an 80% response rate, 5 orders, 3 unique clients and $400 earned [F7]. That unlocks 10 gigs and Fiverr Ads [F7]. Fiverr Ads aren't available at New level [F7].
- **Reviews: be careful.** Fiverr bans asking for positive or five-star reviews and offering anything in exchange for one. It can mean permanent suspension [F10]. **No "discount for a review" on Fiverr, ever.** (The website's founding-client offer stays off Fiverr.)
- **Fees:** Fiverr keeps 20%, so you get 80% [F4][F5].

### Freelancer
- **Bid early, keep it relevant, think about sponsoring** [FL2]. Sponsoring costs money, so it needs PJ's OK.
- **Exams boost rank for new accounts** [FL2]. Check which exams are free before doing any. Paid ones need an OK.
- **Read the whole brief and check any files** before bidding [FL3].
- **Fee:** 10% of a fixed-price project or US$5, whichever is more [FL5]. A US$20 job loses a quarter to fees, so **avoid jobs under about US$50** unless they're a quick review grab.
- **Bid limits:** free 6 a month, Plus 100 a month [FL1]. The Plus trial ends 17 Nov and **we cancel before it renews** (PJ's instruction).

### Airtasker
- **Offers are free; the fee is 12.5 to 20% plus tax, charged only if you're assigned** [AT1]. Volume costs time, not money.
- **Top Offers are about 2x more likely to be assigned** (Airtasker's own figure) [AT3]. To get there: verify the account, collect badges, respond within 30 minutes, price fairly, be specific about scope and availability, and write it like a cover letter [AT3].
- **Name the poster, ask the questions you need in the comments, and act fast. More offers means more chances** [AT2].
- **Don't cancel. Reschedule instead, and keep scope or price changes on Airtasker** [AT4]. Completion rate matters [AT5].
- **Remote categories exist** for resume writing, writing and admin [AT6]. PJ's on-the-ground Aussie and FIFO angle is a genuine edge here over offshore bidders **(my view)**.
- Optional "Get verified" ID check: Airtasker lists verification as a ranking factor [AT3], so it's worth PJ's 5 minutes.

### Upwork: worth joining now?
- **Free to join.** Basic gets 10 free Connects a month. Freelancer Plus is US$19.99 a month for 100. Connects cost US$0.15 each. The 50-Connect new-account bonus only comes **after buying Connects or subscribing** [UW1]. Fees are 0 to 15% per contract and shown up front [UW4].
- **Proposals cost Connects** (the amount varies by job) and the advice is to be selective [UW1][UW7].
- **Verdict:** low payoff for this 13-day sprint. There's profile setup, possible approval delays, only 10 free Connects, and any Connects purchase needs PJ's OK. **Set it up as a 15-minute job this week if PJ wants a longer game, use the free Connects on 1 or 2 perfect FIFO resume or ghostwriting fits, and don't buy anything yet.** Revisit in November.

---

## 3. Proposal template (short, opens with their problem)

Target 80 to 150 words. Max 200. Answer any screening questions first. One sample link. One question.

```
Hi [Name],

[Their problem in their words, 1 line. e.g. "You need your resume reshaped for APS roles by 14 Nov, without losing the youth work experience."]

[What I'd do, 2 to 3 short lines, specific to the brief:]
- [Step 1 tied to their brief]
- [Step 2 tied to their brief]
- [What they get, and by when]

[Proof, 1 line:] Here's a recent piece with my name on it: [link to the most relevant sample].

[Price and timing, 1 line:] $[X] fixed, delivered in [N] days, [N] round(s) of changes included.

[One smart question:] Quick one: [a real question that shows you read it, e.g. "Is the Brisbane role the priority, or should both versions be equal?"]

Cheers,
PJ
```

Rules:
- The first line must mention something only their brief says. No "Dear Sir/Madam", no "I am the best".
- No AI-sounding fluff, no em dashes, Aussie plain English.
- Never promise anything we can't deliver in PJ's 15 to 20 minute review windows.
- Log any promise ("free summary if you reply") in the tracker's promises column.

**Fiverr version (reply to an enquiry):** a Quick Response within minutes ("Thanks [Name], reading your brief now, back to you shortly with a plan"), then the template above, ending with a custom offer.
**Airtasker version:** same structure, plus availability ("I can start tonight and have a first draft to you by [day]") and any questions posted in the comments first if scope is unclear [AT4].

---

## 4. Pricing ladder

Prices are what the client pays. Fees: Fiverr 20%, Freelancer 10% (min US$5), Airtasker 12.5 to 20% plus tax [F4][FL5][AT1].

| Stage | Trigger | Fiverr (USD) | Freelancer (USD) | Airtasker (AUD) | Direct (AUD, Stripe) |
|---|---|---|---|---|---|
| **0: First reviews** | 0 to 2 reviews | Keep current gigs ($35 to $45 Basic). Custom offers for micro jobs from $25 | Bid at or a bit under the posted average on jobs above about $50 | $50 to $120 for remote resume, cover letter or writing tasks | "Resume refresh" $79, "LinkedIn About rewrite" $59, "Cover letter" $39 **(PJ to OK prices)** |
| **1: Proof** | 3 to 5 reviews at 4.8+ | Lift Basic about 20% (already the plan in fiverr-gigs.md) | Bid at the posted average | Up about 15 to 20% | Same |
| **2: Level up** | Fiverr Level 1 (5 orders, 3 clients, $400 [F7]) | Lift again, add extras (rush, extra version) | Bid on bigger jobs, consider sealed or sponsored bids (PJ OK) | Hold | Move to website prices |
| **3: Productised** | Repeat clients | Packages built around what actually sold | Repeat client direct work on platform | Hold | $249 / $790 / $99 a month offers |

Rules:
- **Quick-win micro jobs** (proofread, LinkedIn headline and About, one cover letter, a short blog post) are where early reviews come from. Aim for 24 to 48 hour delivery.
- **Don't go below a floor** where fees eat the job: under about US$15 net on Fiverr, or under about US$50 on Freelancer.
- **Raise prices for new clients only.** Keep existing clients on their price for a bit.

---

## 5. Daily operating rhythm (fits the 7am update)

**What I do (scheduled scans, plus whenever PJ pings):**
- **Scan 1 (about 6:30am), scan 2 (about 12pm), scan 3 (about 6pm), scan 4 (about 9pm), all AEST.** Each scan:
  1. Check Freelancer for writing, resume, ghostwriting, proposal and content jobs posted in the last few hours with verified payment and under about 30 bids.
  2. Check Airtasker for new remote resume, writing and admin tasks.
  3. Check Fiverr and Freelancer messages, and draft Quick Responses.
  4. Triage each lead as KEEP, HOLD or DQ.
- **Under the standing permission (if PJ OKs speed mode):** bids on Freelancer and Airtasker go out within the hour for KEEP jobs. Target 8 to 12 Airtasker offers and 4 to 6 Freelancer bids a day.
- **Delivery work:** AI drafts the deliverable, I check it against the brief, and it lands in PJ's review queue.

**PJ's 15 to 20 minute windows:**
- **Window 1, 7am (morning update):**
  - Up to 3 OK items (Fiverr custom offers, client messages outside the standing permission, anything that spends money).
  - New wins, the jobs-goal count, and what's due today.
- **Window 2, midday:** review 1 or 2 deliverables (resume or article drafts), tick or edit, and I send them.
- **Window 3, evening (optional):** approve any delivery or reply that came in during the day, and answer any client question only he can answer.

**Weekly:**
- **Friday scorecard:** bids, wins, win rate by platform, average price, reviews, and goal progress.
- **Follow-ups:** every 5 to 6 days, max 4 touches.

---

## 6. 15-job tracker

File: `/workspace/ops/gigs/jobs-goal.csv` (created with 15 empty slots, J01 to J15). The pipeline (bids and offers) stays in `gig-tracker.csv`. This file only holds **won** jobs.

Columns:

| Column | What goes in it |
|---|---|
| job_id | J01 to J15 (add J16 and up if we beat it) |
| date_won | YYYY-MM-DD |
| platform | Fiverr / Freelancer / Airtasker / Upwork / Direct |
| client | First name or handle only |
| service | resume, cover letter, LinkedIn, article, ghostwriting, proposal, admin template, data cleanup, AI setup |
| link | Order, project or task URL |
| price | Amount the client pays |
| currency | USD / AUD |
| fee_pct | Platform fee % |
| net_aud_est | Rough take-home in AUD |
| due_date | Promised delivery date |
| status | won / in progress / delivered / revision / completed / cancelled |
| delivered_date | When we delivered |
| completed_date | When the client accepted or completed it |
| counts_toward_goal | yes once paid into escrow and accepted |
| review | none / pending / 5 / 4 ... |
| repeat_or_upsell | What add-on was offered and the result |
| promises | Anything promised to the client |
| notes | Anything else |

---

## 7. Top 5 changes starting tomorrow (Mon 19 Oct)

1. **Switch to speed mode on Freelancer and Airtasker.** Bids go out within an hour of finding a KEEP job, under the standing permission (PJ to confirm). Four scans a day. Skip jobs over about 30 bids, any job open more than 24 hours, and unverified clients.
2. **Go hard on Airtasker volume.** 8 to 12 tailored offers a day on remote resume, cover letter, LinkedIn and writing tasks, each naming the poster and quoting their brief, plus PJ doing the 5-minute "Get verified" check [AT3].
3. **Launch three quick-win micro offers** (resume refresh, LinkedIn About rewrite, cover letter) at entry prices with 24 to 48 hour turnaround. Use them as Fiverr custom offers, Airtasker offers and a direct Stripe offer. **PJ to OK the prices and the Stripe links.**
4. **Open the warm channel.** One honest Facebook post in the FIFO and underground miner groups, plus a few personal messages to mates and ex-workmates offering FIFO resumes and LinkedIn tidy-ups at founding prices. **Drafts for PJ to approve; nothing posts without his OK.** This is the most likely way to close the gap to 15.
5. **Build a proof pack and use it on every bid.**
   - What's in it: the FIFO article link, plus a de-identified sample FIFO resume and a sample LinkedIn About section, as a one-page PDF or a /samples page.
   - Batch the /samples page into the next Netlify deploy to save credits.
   - On Fiverr, fix any gaps (intro video, gallery, FAQs) in **one** pass, then leave the gigs alone for 3 to 4 weeks [F1].

Also: John's Freelancer job (US$150) is the warmest lead. If it's awarded, it's job J01, so prioritise the writers test.

---

## 8. Specialist mode (added 18 Oct 2026, 9pm AEST)

PJ's refinement: put more effort into **higher-value jobs that turn around fast**, and keep the volume track running toward 15. Specialist mode decides which jobs get the extra research and the sharper proposal. The quick $39 to $99 offers and small platform jobs stay on the volume track.

### Patterns I'm borrowing (and where from)

- **Research before you draft.** The Grok Bot SDR guide starts every account with a "research packet" (account story, history, past conversations), and only then drafts a first touch "with a real account signal, not a generic template" [GB1]. The GTM Account Research template's brief brings together "company changes, key people, relationship history, open questions, and the sources behind every finding" [GB4].
- **Signal beats title, warm history beats a cold template.** "We reach out because of what the account is doing", and drafts open "with the signal, not with our product" [GB2][GB1]. For us, the signal is the exact thing the client asked for, plus anything their history tells us.
- **Use sourced facts or mark it Unknown.** This is a hard rule in the GTM Prospecting template [GB5]. Every research note we write is either from the job page or the client profile, or it says Unknown.
- **CLEAR vs FLAG, KEEP / HOLD / DQ.** Clean items keep moving. Anything with an edge case stops for a human [GB1][GB2]. That's our gates below.
- **Dedupe and check before touching anyone.** Check the tracker before drafting "so we do not work the same person twice" [GB1][GB2].
- **One job per bot.** The SDR and Founder-Led Sales setups split the work into separate roles: research, drafting and tracking [GB1][GB2]. We run the same lanes in order in each batch: Scout (find), Researcher (5-minute packet), Drafter (proposal), Tracker (funnel columns).
- **Stay quiet when nothing's new.** Only report new items, and send one line if nothing matched [GB2][GB3].
- **Repeated feedback becomes a rule.** If PJ fixes the same thing twice in a proposal, it goes into the rules [GB1][GB2].
- **Draft for approval, one message at a time.** Sell Bot never quotes a price or term the user hasn't approved [GB6]. Every bid goes to PJ for OK, including ones inside the price bands.
- **Read the client like a buyer.** Upwork shows a client's hire rate "to help you decide if you'd like to work with a given client" [UW8]. Upwork lists unverified payment, lots of negative reviews and vague posts as red flags [UW9]. Freelancer's own guidance says to check the employer's reviews, ratings and payment verification, and to insist on a Milestone Payment before starting [FL6][FL7].

### Gates (any one fails = no Specialist bid)

| Gate | Result if it fails |
|---|---|
| Payment verified (Freelancer/Upwork) or a real poster profile (Airtasker) | HOLD |
| Brief allows AI-assisted work, needs no licence or certification we lack, and has no location lock we fail | DQ |
| Nothing dodgy (fake reviews, academic cheating, AI-detector dodging, off-platform payment) | DQ |
| Can be scoped in one message and delivered in 24 to 72 hours (see "Scope fast") | Volume track or HOLD |
| Gross value at or above the Specialist floor (A$150) (Freelancer only; no floor on Airtasker from 22 Oct) | Volume track |

### Scoring rubric (out of 20)

Score every new find in each batch. Write it in the `score` column as `15/20 (V4 S3 W3 C5)`.

| Score | V: Value (gross, AUD approx) | S: Speed to complete | W: Win odds | C: Client quality |
|---|---|---|---|---|
| 5 | $350+ | Under 24 hrs after inputs | Under 10 bids, a strong fit, and they asked for something in our proof pack | Verified, 4.8+ rating, several past hires with good written feedback |
| 4 | $200 to $349 | 24 to 48 hrs | 10 to 24 bids | Verified, some history, no red flags |
| 3 | $100 to $199 | About 72 hrs | 25 to 49 bids, or the client is already talking to us | Verified but new, or Airtasker poster with a normal profile |
| 2 | $50 to $99 | 4 to 7 days | 50 to 89 bids | Thin profile, mixed feedback |
| 1 | Under $50 | Ongoing or over a week | 90+ bids, or our rank is in the bottom quarter | Unverified, or negative reviews |

How to use it:
- **22 Oct override:** Freelancer bids need 15/20+ plus the early-bid filters (see the BID RULES block at the top). Airtasker 11+ is fine.
- **Specialist bid:** 14+ and all gates pass. Each batch, pick the **top 3 to 5** and give them the full research packet and the value-framed proposal.
- **Volume bid:** 11 to 13, small and quick. Short tailored proposal, entry pricing.
- **Skip or HOLD:** 10 or under, or any gate fails.
- **Tie-breakers:** higher C first (it's the best predictor of getting paid without drama, in my view), then S (we need completions before 31 Oct), then V.
- **Bid budget:** Freelancer Plus gives 100 bids a month [FL1], so Specialist and volume bids together should stay at about 4 to 6 a day there. Airtasker offers are free [AT1], so volume lives there.

Currency conversions in the scores are rough (INR, USD, GBP and CAD to AUD). They're good enough for ranking. Check the live rate before quoting.

### 5-minute research checklist (per opportunity)

Write the result into `research_notes` as 2 to 4 short lines. Unknowns say "Unknown".

1. **What they actually asked for (1 min).** Read the brief twice. List the deliverables, length or format, deadline, files attached and any screening questions. Note the exact words they use for the problem.
2. **Client history (1.5 min).**
   - Freelancer: payment, email and identity verification, star rating and what past freelancers wrote, number of past projects, member since, country.
   - Upwork: hire rate, total spent, average hourly rate paid, and reviews [UW8].
   - Airtasker: poster's reviews and past tasks.
3. **Budget signals (30 sec).** Posted range vs the average bid shown, what they've paid before (if visible), and whether the posted budget is low for the scope.
4. **Competition and timing (30 sec).** Bid or offer count, how long the post has been up, and where we'd likely rank. If it's over 24 hrs old with 50+ bids, it's probably too late.
5. **Fit and proof (30 sec).** Which proof-pack sample matches (resume, LinkedIn, cover letter, social posts, FIFO article)? Is there anything they want that we don't have?
6. **Gates and diagnosis (1 min).** Run the gates. Write the two-line diagnosis: "Their real problem is X. We win by Y." This is the opening of the proposal.

Hard stop at 5 minutes. If the answer still isn't clear, it's a HOLD, not a guess.

### Proposal structure with value framing

Target 100 to 180 words. Upwork's guidance is 100 to 300 words [UW1].

1. **Signal line (1 to 2 lines).** Their problem in their words plus one detail from research. For example: "You need three B2B pieces that don't read like AI wrote them, and you've already been through a few writers to find that."
2. **The outcome, in their terms (1 line).** What changes for them: more interview callbacks, a page they can send to buyers, an hour a week back. **No invented numbers or guarantees.**
3. **The plan (3 bullets).** What we'll do, in order, with the delivery time for each step.
4. **A tiny proof of work, when the brief allows it.** A rewritten headline, an opening line, or a two-line outline, plus the closest proof-pack sample. Only a taste, never the whole job for free.
5. **Price anchored to scope.** "For X, Y and Z it's $A fixed, delivered within N hours of getting your files." Where it fits, give **two options**: Core, and Plus with one add-on such as a cover letter or a second version. That lets them choose how much rather than whether.
6. **Risk reducer within the platform's rules.** Milestone paid through the platform, and one round of changes included.
7. **One question that proves we read it.**

What we don't do: discount for a review (Fiverr bans it [F10]), promise results, or pad it with "I am a highly skilled...".

### "Scope fast" rule

Specialist mode only takes jobs where **all** of these are true:
- The deliverable is named and countable (for example, 1 resume + 1 cover letter, or 5 posts of about 150 words).
- We can list **every input we need in one message** (the intake checklists in ops/quick-offers.md cover most of them).
- It's done within **24 to 72 hours** of getting those inputs, inside PJ's 15 to 20 minute review windows. AI drafts, we check against the brief, and PJ reviews.
- No live calls are needed to do the work (a short Q&A in chat is fine).
- Payment runs through a platform milestone, an Airtasker assignment, a Fiverr order or a Stripe link before we start.

If a job fails any of these, it's volume work at volume pricing, or a HOLD.

### Target price bands (our pricing decisions, not market data)

| Band | Gross (AUD) | Typical Specialist jobs | Turnaround |
|---|---|---|---|
| Volume (existing) | $39 to $149 | Cover letter, LinkedIn About, resume refresh, single short post | 24 to 48 hrs |
| **A** | **$150 to $249** | Resume + cover letter bundle. Full LinkedIn profile (headline, About, experience). One 800 to 1,200 word article or blog post. Paid writing tests (like John's US$150) | 24 to 48 hrs |
| **B** | **$250 to $449** | Resume + cover letter + LinkedIn pack. 3 to 5 blog posts. A batch of 6 to 10 LinkedIn posts from voice notes. Capability statement or proposal rewrite (no licensed content). Admin template pack (email templates, simple SOP doc) | 48 to 72 hrs |
| **C** | **$450 to $800** | Short white paper (after a passed test). 3 to 5 page website copy. Simple AI setup pack (prompt pack + templates), only if it's scoped in one message | 72 hrs |

Pricing rules:
- Quote inside the client's posted range when their history says they pay it. Quote the top of the range when the client is high quality (C5) and we can show a matching sample.
- Anything above Band C, or longer than 72 hours, goes to PJ as a decision. Flag it as a bigger call.
- Fees still apply: Freelancer 10% or US$5, whichever is more [FL5]. Airtasker 12.5 to 20% plus tax [AT1]. Fiverr 20% [F4].

**Mix to hit 5 by 31 Oct (goal reset 22 Oct):** J01 done, then roughly 1 more Freelancer win, 1 to 2 Airtasker wins, John's white paper client if it lands, and 0 to 3 warm-network Stripe sales. (The old 15-job mix was 4 to 6 Specialist plus 9 to 11 volume jobs.)

### Funnel tracking (gig-tracker.csv)

New columns, back-filled 18 Oct where known: `score, research_notes, sent_at, viewed, replied_at, shortlisted, won, paid, amount`.

| Stage | Column | How we fill it |
|---|---|---|
| Scored | score | Every new find, each batch |
| Researched | research_notes | The 5-minute packet (2 to 4 lines), Unknowns marked |
| Sent | sent_at | Date and time in AEST when the bid or offer went out. Older rows say "time not logged" |
| Viewed | viewed | yes / no / unknown (Freelancer and Upwork sometimes show it; Airtasker doesn't) |
| Replied | replied_at | First client reply, AEST |
| Shortlisted | shortlisted | yes / in talks / no |
| Won | won | pending / yes (date) / lost |
| Paid | paid | no / escrow (milestone funded) / released. A won job also goes into jobs-goal.csv |
| Amount | amount | Our bid or offer amount and currency |

Rules:
- **Friday scorecard:** the conversion at each step, by platform and by score band. The question to answer: do 14+ jobs actually win more often than 11 to 13?
- **Stale rules:** no reply 5 to 6 days after sending means one polite follow-up where the platform allows it, max 4 touches. A post that's closed or awarded to someone else becomes `won = lost`.
- **Dedupe:** check the url and client before drafting, and never bid twice on the same post.

Sources for this section: [GB1] to [GB6], [UW8], [UW9], [FL6], [FL7], plus the earlier [UW1], [FL1], [FL5], [AT1], [F4], [F10]. Two third-party guides helped shape the research checklist: AiProposer's 5-minute pre-proposal checklist [X1] and GigUp's client-history guide [X2]. Their rules of thumb are opinions, so I haven't copied any of their numbers in as facts.


---

## Sources

**Fiverr**
- [F1] Fiverr Community, "The Fiverr starter guide for new freelancers" (Jul 2026): https://community.fiverr.com/public/resources/the-fiverr-starter-guide-for-new-freelancers-2026-07-14
- [F2] Fiverr Community, "How to build credibility on Fiverr when you have no reviews": https://community.fiverr.com/public/blogs/how-to-build-credibility-on-fiverr-when-you-have-no-reviews-2025-09-23
- [F3] Fiverr Community, "Nail your brief responses with these few tips": https://community.fiverr.com/public/blogs/nail-your-brief-responses-with-these-few-tips-2025-06-02
- [F4] Fiverr Help, "Gigs best practices": https://help.fiverr.com/hc/en-us/articles/360010452317-Gigs-best-practices
- [F5] Fiverr Help, order process and clearance: https://help.fiverr.com/hc/en-us/articles/360010639617-Managing-your-orders-A-freelancer-s-guide-to-the-Fiverr-order-process (fee: https://www.fiverr.com/start_selling)
- [F6] Fiverr Help, "Requirements and guidelines for your Gig": https://help.fiverr.com/hc/en-us/articles/360011421218-Requirements-and-guidelines-for-your-Gig
- [F7] Fiverr Help, "Understanding Fiverr's freelancer levels": https://help.fiverr.com/hc/en-us/articles/360010560118-Understanding-Fiverr-s-freelancer-levels
- [F8] Fiverr Help, "Personalized offers (Briefs) for freelancers" (Mira replaced Briefs): https://help.fiverr.com/hc/en-us/articles/4415608857745-Personalized-offers-Briefs-for-freelancers
- [F9] Fiverr Help, "Finding talent with Mira": https://help.fiverr.com/hc/en-us/articles/48756531483537-Finding-talent-with-Mira
- [F10] Fiverr Help, "Community Standards: Integrity and Authenticity": https://help.fiverr.com/hc/en-us/articles/32243087473553-Community-Standards-Integrity-and-Authenticity

**Freelancer**
- [FL1] Freelancer FAQ, "What is my bid limit?": https://www.freelancer.com/faq/question.php?code=bid-limit
- [FL2] Freelancer, "The Freelancer.com Bid Ranking Guide": https://www.freelancer.com/community/articles/the-freelancer-com-bid-ranking-guide
- [FL3] Freelancer, "New to Freelancer.com? A Simple Guide...": https://www.freelancer.com/community/articles/new-to-freelancer-com-a-simple-guide-to-how-it-works-essential-do-s-and-don-ts
- [FL4] Freelancer, "How-To: Make Your First Bid": https://www.freelancer.com/community/articles/how-to-make-your-first-bid (also "How to write a winning bid": https://www.freelancer.com/articles/freelancer-insights/writing-a-winning-bid)
- [FL5] Freelancer, "Fees and Charges": https://www.freelancer.com/feesandcharges

**Airtasker**
- [AT1] Airtasker Support, "What is the service fee?" (updated Jun 2026): https://support.airtasker.com/hc/en-au/articles/200294499-What-is-the-service-fee
- [AT2] Airtasker Support, "How do I make a quality offer on a task?": https://support.airtasker.com/hc/en-us/articles/14636201474073-How-do-I-make-a-quality-offer-on-a-task
- [AT3] Airtasker Blog, "How our offer ranking system works": https://www.airtasker.com/blog/us/offer-ranking-system/
- [AT4] Airtasker Support, "Tips to help you complete your assigned tasks": https://support.airtasker.com/hc/en-us/articles/360019906052-Tips-to-help-you-complete-your-assigned-tasks
- [AT5] Airtasker Support, "Star rating and completion rate": https://support.airtasker.com/hc/en-gb/articles/21392381613593-What-is-the-difference-between-star-rating-and-completion-rate
- [AT6] Airtasker AU, Resume Writing jobs: https://www.airtasker.com/au/jobs/resume-writing/ and Writing jobs: https://www.airtasker.com/au/jobs/writing/

**Upwork**
- [UW1] Upwork, "How To Get Free Connects on Upwork in 2026" (Apr 2026): https://www.upwork.com/resources/how-to-get-free-connects
- [UW2] Upwork, "How To Use Upwork as a Freelancer: A Beginner's Guide" (Sep 2026): https://www.upwork.com/resources/upwork-for-beginners
- [UW3] Upwork, "How Long Does It Take to Get a Project on Upwork?": https://www.upwork.com/resources/how-long-project-on-upwork
- [UW4] Upwork Help, "Freelancer Service Fee": https://support.upwork.com/hc/en-us/articles/211062538-Learn-about-the-Freelancer-Service-Fee
- [UW5] AppSpring Tech (agency blog, self-interested), "The real demand on Upwork: ~30,000 job postings" (Sep 2026): https://www.appspringtech.com/blog/upwork-real-demand-analysis/
- [UW6] Upwork, "How to Write Proposals on Upwork: Advice From Freelancers": https://www.upwork.com/resources/leading-voices/write-proposals-freelancer-advice
- [UW7] Upwork, "What Are Connects on Upwork?": https://www.upwork.com/resources/maximizing-your-upwork-connects


**Grok Bot guides and marketplace templates** (read 18 Oct 2026)
- [GB1] Grok Bot for SDRs (Stefan Markarian): https://x.ai/bot/guides/grok-bot-for-sdrs
- [GB2] Grok Bot for Founder-Led Sales (Simon Lackowski): https://x.ai/bot/guides/grok-bot-for-founder-led-sales
- [GB3] Grok Bot for GTM (Krista Letz), "Prospecting bot... deep research... customizes messaging": https://x.ai/bot/guides/grok-bot-for-gtm
- [GB4] GTM Account Research template: https://x.ai/bot/marketplace/bots/account-research
- [GB5] GTM Prospecting template ("Use sourced facts or mark Unknown"): https://x.ai/bot/marketplace/bots/prospector
- [GB6] Sell Bot template: https://x.ai/bot/marketplace/bots/sell-bot
- Guides index: https://x.ai/bot/guides (earlier notes: ops/grok-bot-guides-notes.md)

**Client research**
- [UW8] Upwork Help, "What is the hire rate I see on a client's profile?": https://support.upwork.com/hc/en-us/articles/360011238913-What-is-the-hire-rate-I-see-on-a-client-s-profile
- [UW9] Upwork, "Signs that a Client May Not Be The Right Fit": https://www.upwork.com/resources/client-red-flags
- [FL6] Freelancer, "Freelancer Scams: 10 Red Flags and Warning Signs": https://www.freelancer.com/community/articles/freelancer-scams-10-red-flags-and-warning-signs
- [FL7] Freelancer, "Freelancer reviews and what to look out for": https://www.freelancer.com/community/articles/freelancer-reviews-and-what-to-look-out-for
- [X1] AiProposer, "How to Read an Upwork Job Post Before You Bid" (third party): https://aiproposer.com/guides/upwork-proposals/upwork-read-job-post
- [X2] GigUp, "Upwork Client History Metrics" (third party): https://giguphq.com/blog/upwork-client-history-metrics

**Reddit** (anecdotes only. These are titles and search summaries, because Reddit blocked the full page fetch from the box.)
- [R1] r/Fiverr, "How and when do we get our FIRST order?": https://www.reddit.com/r/Fiverr/comments/1sl8rdl/help_how_and_when_do_we_get_our_first_order/
- [R2] r/Fiverr, "New seller question": https://www.reddit.com/r/Fiverr/comments/1t0n5iv/discussion_new_seller_question/
- [R3] r/Upwork, "I got my first job on Upwork using only free Connects": https://www.reddit.com/r/Upwork/comments/1vn32cq/i_got_my_first_job_on_upwork_using_only_free/
- [R4] r/Upwork, "40+ proposals, 0 earnings": https://www.reddit.com/r/Upwork/comments/1sfvs01/40_proposals_0_earnings_how_to_get_my_first/

**X:** I searched for new-freelancer first-client tips. The results were thin and low-engagement, so nothing from X is relied on here.

## 9. Sales system (added 21 Oct 2026, PJ's standing upgrade)

Applies to every scan, proposal and morning update. The approval rules don't change: nothing gets applied for, sent, submitted or spent without PJ's explicit OK.

### 9.1 Offer design (every proposal, 100 to 180 words)
1. **Hook (niche + pain):** one line that proves we read their post. Name their situation and the real problem behind the ask.
2. **Outcome:** what they'll have and why it matters to them (more interviews, a launch-ready page, fewer errors).
3. **Deliverables:** 2 to 4 concrete bullets with formats and turnaround.
4. **Pricing logic:** a fixed price plus what it covers (rounds of changes, files, timing, payment held by the platform). If we're under or over their budget, say why in a few words.
5. **Proof:** honest only. Use proof-pack samples, the demo bot and PJ's own setup. Never claim past paid AI clients or a hire.
6. **Objection pre-empt:** one line killing the most likely worry (see 9.3).
7. **Easy-yes question:** one question that's simple to answer and moves them toward awarding.
Keep every offer solo-deliverable by the bot within 24 to 72 hrs.

### 9.2 Interest to payment
- **When a client replies:** in the next batch, draft a reply that answers their question, restates price and delivery time, lists exactly what we need from them, and asks for the award or acceptance. Direct leads get the matching Stripe quick-offer link (ops/stripe-payment-links.md).
- **When they award:** accept (with OK), send a kickoff message (what we need, delivery time), then draft the deliverable straight away.
- **On delivery:** send a short handover with a one-line ask to release payment and leave a review (with OK).

### 9.3 Objection bank (one line each, pick the one that fits)
- "Is it just AI?": "AI does the grunt work, I do the thinking and the edit, and you approve before anything's final."
- "No reviews yet": "No risk your end, payment's held till you're happy, and you get one round of changes."
- "Too cheap / too dear": "Fixed price covers X, Y and Z, so no surprises."
- "Will it sound like me?": "I work from your notes and phrasing, and you get a draft to tweak first."
- "Time": "Back to you in X hrs, faster than most."
- Automation jobs: "You own the account and the tool plan, I just build and hand it over with a 1-page guide."

### 9.4 Follow-up logic (drafts only, PJ approves)
- **Open bids or offers with no reply:** touch 1 at about 48 hrs if the job is still unassigned. Add value, like a tiny tip or sample line about their job, never "just checking in". Touch 2 at day 5. Max 3 touches, then mark it lost.
- **Replied but quiet:** nudge at 24 hrs, then 72 hrs.
- **Lost:** log the reason (price, speed, reviews, scope) in the notes so the scorecard can learn.
- The scans list due nudges with drafts ready. Nothing is sent without OK.

### 9.5 Lead capture
- Demo bot leads (Netlify "demo-bot-lead" form to pj@thataibloke.com) get checked every scan, with a reply drafted within the batch.
- Stripe quick offers ($79 resume refresh, $59 LinkedIn About, $39 cover letter) are the close for any direct lead.
- Every reply-ready lead goes in lead-tracker.csv with a next_touch date.

### 9.6 Automation layer (approval-gated)
Highest leverage first:
1. Auto research and drafts per KEEP in every scan (live).
2. Follow-up drafts auto-generated from the tracker's next_touch (live from 21 Oct).
3. Reply watch drafts a response for any client reply or award (live from 21 Oct).
4. Funnel tracking via the tracker columns plus the Friday scorecard (live).
5. A reusable proposal snippet library (proof-pack/proposal-snippets.md) built from what gets replies.

Every send stays approval-gated.

### 9.7 Content engine (light, revenue only)
At most 1 proof piece a week, drafted for PJ's OK and never posted without it:
- an anonymised before and after resume line
- a proposal or offer teardown
- a 30-second demo bot clip idea

It has to tie back to a service someone can buy. No vanity posts. X belongs to the AI Social teammate, so hand X ideas there only with PJ's OK.

## 10. Efficiency rules (added 21 Oct 2026, PJ's standing rule to save usage)
1. **Check notes first.** Before any scan or research, read /workspace/ops/gigs/scan-state.md (last scan time per source, dead URLs, client and research notes) plus the tracker. Start from there.
2. **Delta only.** Only scan posts newer than the last scan time for each source. Skip sources that keep returning nothing (see "quiet sources" in scan-state). Don't re-read task pages already in the tracker unless you're checking status on open bids, and use the cheapest check you can (API or JSON over a full page or browser).
3. **Reuse.** Build proposals from proof-pack, offer-templates and proposal snippets, and reuse past research on the same client, platform or niche. Save new reusable research, sources and finished drafts to files.
4. **Two strikes.** After 2 failed attempts on the same step, stop. Log it in scan-state ("blocked") and report it in one line. Don't loop. The next run resumes from the last good point.
5. **Short outputs.** Chat and morning updates stay short. Long research and full drafts go in the dated gig file, and chat just points there.
6. **Verify before approval.** Check every draft against its brief: right name, the ask answered, the price matching the budget logic, platform rules followed (no links or contacts on Airtasker), no em dashes, no false claims, 100 to 180 words. Fix it before it goes to PJ.
7. **Update scan-state at the end of every run.**

## 10b. Efficiency standing rule (PJ, 24 Oct 2026, supersedes section 10 wording)
Filter before reading, reuse before generating, check for changes, stop failed loops.
- Check scan-state.md and gig-tracker.csv first; only scan posts newer than the last scan and skip anything already in the tracker.
- Pull small extracts (title, budget, bids, age, client status, brief) not full pages.
- Reuse proposal frames, proof-pack samples and past drafts; save every batch to /workspace/ops/gigs/<date>-<time>.md.
- Stop and report after 2 failed attempts on a step; never restart the whole job.
- Routine runs with nothing new stay quiet; no empty status pings.
- Chat updates short, full text in files.
- Check every draft against the client's brief (scope, price, deliverables, platform limits like 1500 chars) before it goes to PJ.

## 11. Level-up 29 Oct 2026 (PJ: "Jobs need to be outstanding work and second to none")
- **Quality standard:** every writing and spreadsheet job follows `/workspace/ops/quality-standard.md`. That covers intake, process by job type, the QA checklist, editor notes and source map, revisions and wow extras. No delivery skips the QA checklist.
- **Positioning:** lead with ghostwriting, white papers, case studies, B2B content and editing. Proof: the paid test win and the US$1,000 paper delivered two days early. Drafts are in `profiles/freelancer-profile-v2.md`, the sample is in `proof-pack/sample-white-paper/`, and the Upwork plan is in `upwork-setup-plan.md`.
- **Widened standing OK (PJ, 29 Oct):**
  - Up to **4 bids a day** without asking first.
  - **Premium writing bids up to US$500** for payment-verified clients. Report each one to PJ after placing it.
  - **Quick replies on live jobs** are OK (status, questions, clarifications), but **no price changes or new commitments**.
  - **Still needs PJ's OK:** submitting deliverables, contests, any spending (Connects, sponsoring, memberships), and anything over US$500.
- John retainer pitch is drafted in `gigs/john-retainer-pitch.md` (not sent).

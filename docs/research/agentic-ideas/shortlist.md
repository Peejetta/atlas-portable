# Agent-run business shortlist (target about A$5k/month, PJ approves only)
Researched Wed 28 Oct 2026 (AEST). Nothing signed up, bought or emailed.
Figures marked (est.) are my estimates. Every other figure comes from the linked page as read on 28 Oct 2026. USD and AUD are labelled.

## The honest headline
- I found few genuinely empty niches. Every self-serve niche I checked already has rivals, and many of them look AI-built:
  - **Tender alerts:** Helm, a Brisbane AI tool, plus 5 or more paid services.
  - **Citizenship tests:** 5 or more paid practice sites.
  - **Forklift practice tests:** Examzify, OpenExamPrep and TestReady AU.
  - **Visa sponsorship jobs:** 482Jobs, SponsorTalent and Harbour.
  - **NDIS jobs:** Newly, Found and Novida.
  - **Remote AU jobs:** Remotely Australia.
  - **Etsy "Australian sole trader BAS spreadsheet":** several recent listings.
- 100% hands-off at A$5k/month is rare. The comparable sites that reached about US$5k/month took 1 to 3 years, and most had a human doing the creative work or the community posting.
- **Realistic base case for any option at 12 months (est.):** A$0 to A$1,500/month. A$5k/month is the upside case, not the expected one.
- **Where PJ still has to be involved:**
  - Account and identity setup: ABN, Etsy or Stripe identity checks, bank details. Only he can do these.
  - Approving products and posts. Etsy's AI rules require real human curation, so this step is needed anyway.
  - The odd customer message, refund or dispute.
  - Tax (BAS/GST once registered).

## Ranked top 3

### 1. "Aussie Life Admin" template shop (Etsy first, Pinterest second). MY PICK
- **What it is:** Australian-specific spreadsheets and printables. Agents design them, and buyers download instantly.
- **Example products:**
  - Parental leave pay and baby budget planner (AU rules)
  - Rental property ATO expense tracker
  - HECS/super-aware budget
  - State school-term planners for 2027 (one per state, easy to produce programmatically)
  - AUD wedding budget
  - NDIS participant plan budget tracker
- **Avoid:**
  - FIFO roster products (overlap with Get FIFO Ready)
  - Tradie products (overlap with That AI Bloke)
  - The crowded sole-trader BAS spreadsheet
- **Who pays and how much:** Australian households and small businesses, A$10 to A$40 per file.
  - For A$5k/month: about 250 to 350 sales a month at an average of A$15 to A$20 (est. maths).
  - That is roughly 8 to 12 sales a day.
- **How customers find it (no selling):**
  - Etsy search.
  - Pinterest pins scheduled by agents.
  - Optional AI-written FB group and Reddit posts by PJ, following each group's rules.
- **Proof of demand:**
  - Planprintland (Aussie seller): A$82,053 from one Etsy shop in 2022, working 10 to 15 hours a month. A second shop made A$78,187 in its first year. https://www.selfwage.com/digital-product-income-report-2022/
    - Caveat: this was before the AI flood, and the page promotes a course.
  - Elevate Her Studio (AU): A$12,460 in 8 months of 2025 from 854 orders at a 3.3% conversion rate. That is about A$1.5k/month, well short of A$5k. https://www.elevateherstudio.co/blogs/the-blog/how-i-made-over-12k-on-etsy-in-2025-selling-digital-products
  - The same Planprintland report shows its Gumroad shops with no traffic earned A$68 to A$567 a year. The Etsy marketplace traffic is the key; an own store with no traffic sells almost nothing.
- **Competition:** heavy for generic planners. It is lighter for products that only make sense in Australia, but rivals are moving in, as the sole-trader BAS listings show.
- **Agent stack:**
  - Research agent: keyword and competitor checks, using Etsy search and optionally eRank.
  - Builder agent: Python with openpyxl and Google Sheets copies, PDF printables, mockup images.
  - Listing agent: titles, tags, descriptions and AI disclosure. Etsy Open API v3 can create draft listings and upload files. The Etsy API needs an approved developer app, which needs a check (to confirm).
  - Pinterest scheduler agent.
  - Weekly report.
- **Where PJ is still involved:**
  - Customer messages. I don't believe Etsy's API exposes conversations (to confirm), so PJ would check the Etsy app messages.
  - Approving each new batch.
- **PJ's weekly time (est.):** 15 to 30 minutes, approving about 5 to 10 new listings and answering messages.
- **Startup cost (est.):** A$30 to A$80.
  - Etsy listing fee is US$0.20 (about A$0.28) each, so 100 listings is about A$28. Fees: https://www.etsy.com/legal/fees/
  - Optional domain about A$20.
- **Monthly cost (est.):** A$0 to A$20 (optional eRank).
- **Per-sale fees (Etsy):**
  - 6.5% transaction fee.
  - Payment processing of 3% + A$0.25 for domestic orders, or 4% + A$0.25 for international.
  - Plus listing renewals.
- **Time to A$5k/month (est.):** 12 to 24 months, if it happens at all.
  - Odds (est.): about 10 to 20%.
  - Odds of A$500 to A$1.5k/month within 12 months (est.): about 35 to 50%.
- **Risks:**
  - **Etsy AI policy:** AI-assisted digital downloads are allowed with disclosure and the seller's own creative input. Entirely bot-generated items, AI "functional instructions" (patterns, manuals, how-to ebooks) and prompt bundles are banned. https://www.etsy.com/seller-handbook/article/1275449912004
  - Etsy shop suspensions.
  - Copycats.
  - Accuracy of the Australian rules inside the templates. Add "not financial or tax advice" wording.
  - Reliance on one platform.
- **Legal:**
  - ACL: refunds for faulty digital goods can't be excluded.
  - GST only once turnover reaches A$75k a year.
  - No email marketing without opt-in (Spam Act).
  - Declare Etsy gross income.

### 2. Self-serve niche directory or job board (paid featured listings, ads, affiliate)
- **What it is:** a programmatic site that agents keep filled.
  - Listings come from scraping or ATS feeds, or from Job Boardly's backfiller.
  - Businesses pay through Stripe for featured or expedited listings, and the site also earns from ads and affiliate links.
- **Who pays and how much:**
  - Featured listings at about US$97 to US$199.
  - Display ads.
  - Optional seeker subscription at about US$5 to US$10/month.
  - For A$5k/month: for example, 15 featured listings a month plus ads (est.).
- **How customers find it:** Google, including programmatic long-tail pages. Also Reddit and Hacker News launches, and increasingly AI-assistant citations.
- **Proof:**
  - OpenAlternative: about US$6k in one month, of which US$3.5k was recurring from ads and featured listings ($197/month featured, $97 expedited). It took about a year for search traffic to arrive. https://www.indiehustle.co/p/making-6000-monthly-running-a-directory
  - Real Work From Anywhere: US$5k+/month for 3 months after 3 years of building, mostly AdSense. https://www.indiehackers.com/post/my-job-board-has-passed-5k-mrr-after-3-years-of-building-527416c1c1
  - Remote Rocketship: US$2k MRR within 5 months, using ATS scraping, programmatic SEO, $199 posts and a $10/month seeker plan. https://www.indiehackers.com/post/job-board-making-2k-month-after-5-months-via-seo-48aced87f9
  - Counter-example: a fully automated job board earned US$92.50 in its first paid month. https://www.indiehackers.com/post/i-launched-two-job-boards-and-earned-92-50-in-my-first-month-of-charging-fully-automated-9105160b52
- **Competition:** the obvious Australian job niches are already taken.
  - Visa sponsorship: 482jobs.com, sponsortalent.com.au, harbourjobs.co
  - NDIS: Newly, Found, Novida
  - Remote: remotelyaustralia.com
  - The niche would need a separate validation pass, and global or tech niches have more traffic. Not yet validated.
- **Agent stack:**
  - Build: a static site on Cloudflare Pages (free) with Stripe Payment Links for featured slots, or Job Boardly (US$60/120/240 a month, about 33% cheaper billed annually). https://www.jobboardly.com/pricing
  - Agents scrape and refresh listings, write the programmatic pages, draft Reddit launch posts and send a weekly report.
- **PJ's weekly time (est.):** 10 to 20 minutes, plus optional community posts.
- **Startup cost (est.):** A$20 to A$100.
- **Monthly cost (est.):** A$0 to A$10 if self-built on Cloudflare, or about A$65 to A$95 on Job Boardly Standard.
- **Time to A$5k/month (est.):** 18 to 36 months. Odds (est.): about 10%.
- **Risks:**
  - Slow SEO.
  - Google penalising thin programmatic pages.
  - Scraping terms of service. Some portals forbid commercial aggregation; Helm, for example, notes Buying for Victoria needs consent.
  - Ad income in Australia is low.
- **Legal:** a privacy policy if it collects seeker data; the Spam Act for any alert emails (opt-in only); ACL.

### 3. Australian licence and test practice network (freemium question banks)
- **What it is:** practice tests for Australian exams and licences, such as:
  - Citizenship test
  - QLD boat and PWC licence
  - High Risk Work Licence (forklift etc.)
  - Learner licence by state
- **Business model:** free questions with ads, plus a paid pass.
- **Who pays and how much:** A$6 to A$15 per pass.
  - Rival citizenship prices: CitizenTest A$14.99 lifetime; CitizenshipTest.com.au A$8.99/month; Citizen Pass A$5.99 for 7 days or A$9.99 for 90 days; the ACE app A$9.99.
  - TestReady AU charges A$10 for 30 days of all tests.
- **Demand:** 214,356 citizenship-by-conferral applications were lodged in 2024–25 (Home Affairs annual report). https://www.transparency.gov.au/publications/home-affairs/department-of-home-affairs/department-of-home-affairs-annual-report-2024-25/part-2%3A-annual-performance-statement/outcome-2
- **How customers find it:** Google ("practice test" searches), app stores, and community groups for migrants and learners.
- **Proof:**
  - A small indie US DMV practice site was reported at about US$329 to US$412 a month (ads plus study packs). That came from a sale listing via search, which I couldn't open fully, so treat it as unverified.
  - Big DMV apps make far more, but those are third-party estimates.
- **Competition:** heavy and already AI-farmed.
  - Citizenship: https://www.thecitizentest.com.au/pricing , citizenshiptest.com.au, citizenshiptest.au, citizen-pass.com
  - Forklift: easyguides.com.au, testreadyau.com, Examzify/Passetra, open-exam-prep.com, licenceme.com.au
- **Agent stack:** agents write question banks from official free source material (e.g. "Our Common Bond", state handbooks), check them against the source, build the quiz site, add a Stripe paywall and run SEO.
- **PJ's weekly time (est.):** 10 to 20 minutes.
- **Startup cost (est.):** A$20 to A$60.
- **Monthly cost (est.):** A$0 to A$20.
- **Time to A$5k/month (est.):** 18 to 36 months. Odds (est.): 5 to 10%.
- **Risks:**
  - Accuracy: wrong answers are an ACL "misleading" risk and a reputational one.
  - Official bodies change the tests.
  - Crowding.
  - Copyright: write original questions rather than copying the official booklets.

## Checked and dropped
- **AI tender alerts for SMEs:** Helm (helmtender.com.au, Brisbane) already does AI matching across AusTender, QTenders, QBuild and VendorPanel councils from A$79/month.
  - Paid incumbents start at A$67/month (Australian Tenders, TenderSearch), and QTenders and VendorPanel alerts are free.
  - The AusTender OCDS API only covers contract notices (awarded contracts), not open tenders.
  - Too crowded.
- **Australian job boards for visa sponsorship, NDIS or remote work:** crowded (see #2).
- **Pure Gumroad or own-store digital products with no marketplace:** no traffic. The Planprintland report shows Gumroad shops earning A$68 to A$567 a year.

## Why #1
- It's the cheapest (under A$100), has the shortest path to a first dollar (weeks, not a year) and needs no selling. Etsy brings the buyers.
- PJ's "approve on phone" role is exactly the human curation Etsy's AI rules require.
- There is an Australian proof point at A$80k/year, although that was pre-AI.
- Products tied to Australian rules keep foreign AI shops out more than generic planners do.
- **Kill rule (est.):**
  - Under A$300/month after 6 months, or under A$1,500/month after 12 months, means stop.
  - In that case, reuse the products on a #2-style site.
- **First setup steps needing PJ:**
  - An Etsy seller account in his name or ABN. This needs his ID, bank details and a card for listing fees.
  - An Etsy developer app if we want API posting.
  - A Pinterest business account.
  - Each of these needs his explicit approval.
- **South32:** check outside-business-interest disclosure (no conflict expected).

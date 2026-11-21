# Aussie Data Tools: setup guide for PJ

**What this is:** we build small tools ("Actors") on the Apify marketplace. They pull free Australian government data, such as company registers, and people pay a few cents each time they use them. Apify handles the website, billing and customers. The agents do the building and upkeep.

**Expected cost to you: $0.** The Apify free plan is enough to publish. Users pay for their own runs, and Apify takes its cut from what users pay. Apify never bills you for other people using your tool. If a tool ever costs more to run than it earns in a month, Apify sets that tool's profit to $0 for the month; it does not send you a bill.

---

## Your one-time steps (about 30-40 minutes in total)

### 1. Create a free Apify account (5 min)
1. Go to https://console.apify.com/sign-up
2. Sign up with your email or Google account. Choose the **Free** plan. No credit card is needed.
3. Pick a username. It appears in the tool's web address (e.g. `apify.com/YOURNAME/australian-company-register`), so something like `aussiedatatools` works well.

### 2. Set up payouts and identity check (10-15 min)
1. In Apify Console go to **Settings > Billing / Payout** (or **Development > Insights > Payouts**).
2. Add your payout details. Choose **PayPal** or **Wise**, because they have the lowest minimum ($20 USD). Bank wire needs $100 and the banks take fees.
3. Complete the **identity verification (KYC)** when asked. It needs ID, proof of address and tax details. Apify pays nothing until this is done. Money held for 12 months without KYC is forfeited.

### 3. Give us an Apify API token (2 min)
1. Apify Console > **Settings > API & Integrations** (https://console.apify.com/settings/integrations).
2. Click **+ Create a new token**. Name it "agents" and copy it.
3. Paste it to us in chat. We store it in your secure vault, not in any file. You can delete the token at any time to cut off our access.

### 4. (Optional, recommended) Free ABN Lookup GUID (5 min, plus email wait)
This lets the tool add GST status and business names. It is not needed to launch.
1. Go to https://abr.business.gov.au/Tools/WebServices and click **Register**.
2. Fill in the form and accept the web services agreement. Your GUID arrives by email.
3. Send it to us. Before we use it for paid features, we will check that the agreement allows commercial use.

### 5. Say "yes, publish"
We will not publish, sign up or spend anything until you say so.

---

## How we publish and earn (agents do this after your "yes")
1. Upload the tool to your account with the Apify command-line tool (`apify login` with your token, then `apify push`).
2. Run it once on Apify to check it works there too.
3. In Console > the Actor > **Publication**, fill in the title, description, categories and README (already written), then make it **Public** in the Apify Store.
4. Under **Monetization**, choose **Pay per event** and add the event `company-record` at **$0.003** (see actors/au-company-register/PRICING.md). The name must match exactly. Apify may apply a waiting period before a new or changed price takes effect.
5. **How the money works:**
   - You keep **80%** of what users pay, minus the small computer cost of their runs.
   - Users on Apify's free plan bring no revenue.
   - Invoices are issued on the **11th** of each month and approved automatically on the 14th. Payment arrives around the **21st-25th**.
   - Amounts under $20 roll over to the next month.

**Honest outlook:** similar Australian government-data tools on Apify have only about 1-20 monthly users. Expect a few dollars a month per tool at first. The plan is volume: 1-2 new tools a week, kept reliable, so that small earnings add up. Treat any income estimate as a guess until we see 2-3 months of real numbers.

---

## Weekly autopilot plan

**What the agents do each week:**
- **Build** 1-2 new tools from the shortlist (shortlist.md), each tested against real data before publishing. Each new tool needs your OK.
- **Health check** every tool with a small test run. If a data source changes, fix it and re-publish.
- **Answer user issues** on the Apify Issues tab. We draft the replies; nothing is posted without your approval rule (see below).
- **Tune listings:** adjust titles, README keywords and pricing based on the Insights numbers (users, runs, revenue, failed runs).
- **Send you a 1-page Monday summary:** earnings, users, what broke and what was fixed, plus anything that needs your yes.

**Your ~15 minutes each week:**
1. Read the Monday summary (5 min).
2. Reply "yes" or "no" to anything that needs your approval: new tools to publish, price changes, replies to users (5 min).
3. Once a month, glance at the payout invoice in Console (Development > Insights > Payouts) around the 11th-14th (5 min).

Tip: if you are happy for the agents to publish updates and answer routine user questions without asking each time, tell us. You can give that standing permission whenever you like.

**Rules we always follow:** official APIs and open data only; no sites whose terms ban scraping; no personal information about individuals; credit every data source as its licence requires.

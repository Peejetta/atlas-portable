# AI answer check + fix plan: thataibloke.com
**Sample run, "Check + Fix Plan" tier.** Prepared by Master Freelancer for PJ Adami / That AI Bloke, 3 Nov 2026 (tests run about 7:50am AEST, Brisbane time).
**Read-only.** Nothing on the site was changed, nothing was posted, and nobody was contacted. Everything in the "fix plan" and "sample blocks" sections is a suggestion for That AI Bloke to take or leave.

---

## The short version
- **When people search the brand or the offer name, AI search gets you right.** It describes That AI Bloke accurately, quotes the $990 founding price, the 7 business days and the 30-day guarantee, straight off the homepage.
- **On generic buyer questions you mostly don't show up.** You came up on 2 of the 8 general questions I tested (both about done-for-you missed-call text-back, one of them Gold Coast). On price, "best AI receptionist", ServiceM8 quote follow-ups, Brisbane and electricians, the answers were built from other businesses' pages and comparison articles.
- **The trust question is the weak spot.** Asked "is That AI Bloke legit", the AI answer said there's "no meaningful independent review base to judge it". That's honest and fair for a new business, but it's what a buyer would read.
- **The technical basics are solid.** AI crawlers aren't blocked, there's a sitemap, every page has a proper title, description and canonical, and the homepage has business schema. The gaps are things like FAQ schema, an About page, dates on blog posts and a clearer single description of what the business is.

---

## 1. What I tested and how

**Tool used:** Grok Bot's built-in WebSearch tool only. It returns ranked web results plus a short AI-written answer ("synthesis") with citations, which is a fair stand-in for how AI-driven search answers a question.

**Tools NOT used:** I didn't have direct access to ChatGPT, Perplexity, Gemini or Google AI Overviews for this run, so there are **no results from those tools in this report**. Their answers could differ. That's the first thing to add on a paid run.

**Caveat:** AI answers change day to day and by location and login. These are one snapshot, not a ranking.

## 2. Results, question by question

"Listed" = which position thataibloke.com held in the result links (out of 5). "Named in answer" = whether the AI-written answer mentioned That AI Bloke.

| # | Buyer question (as searched) | Listed? | Named in answer? | What the answer leaned on instead |
|---|---|---|---|---|
| 1 | who sets up an AI missed-call text-back for tradies on the Gold Coast | Yes, #3 | Yes: "offers done-for-you missed-call text-back, integrated with existing tools such as ServiceM8 and Tradify" | Four other Gold Coast/SEQ providers' service pages |
| 2 | done-for-you missed call text back setup for Australian tradies | Yes, #1 | Yes, first, with "$990 setup, live in 7 business days" | Five other providers' pricing pages |
| 3 | best AI receptionist for plumbers Australia | No | No | A "9 providers compared" article, a vendor's own comparison page, product pages |
| 4 | how much does missed call text back cost for a tradie in Australia | No | No | Vendor pages with monthly prices and a vendor comparison article |
| 5 | set up automatic quote follow-ups in ServiceM8 or Tradify for me Australia | No | No | ServiceM8's own help centre, plus how-to guides from small AU providers |
| 6 | AI admin help for sole trader electrician Queensland missed calls after hours enquiries | No | No | AI receptionist product pages (industry and city pages) |
| 7 | AI automation consultant for small business Gold Coast tradies | No | No | Gold Coast "AI consultant" and "AI agency" location pages |
| 8 | missed call text back Brisbane plumber | No | No | Brisbane-specific and plumber-specific landing pages |
| 9 | Never Miss a Job Setup tradies (offer name) | Yes, #1 | Yes, with "$990 setup with no lock-in" | Other "never miss a job" style offers |
| 10 | That AI Bloke (brand) | Yes, #1 to #4 | Yes, accurate summary: Gold Coast, PJ Adami, done for you, 30-day guarantee | Site pages, plus an X mirror site |
| 11 | thataibloke.com (domain) | Yes, #1 to #5 | Yes, but it also says the business does "spreadsheet, resume and cover-letter work" | Homepage, /tools, /quick-fixes, /blog |
| 12 | is That AI Bloke legit reviews | Yes (blog, demo, links) | Yes: "small, new AI-content account and blog... no meaningful independent review base" | Site pages and two X mirror sites showing a low follower count and "joined October 2026" |

**Score for this snapshot:** listed and named on 2 of 8 general buyer questions (1 and 2), plus all 4 brand or offer-name questions (9 to 12).

**Patterns I saw (my read, not measured):**
- Pages that won the general questions were **built around that exact question**: a city page, a trade page, a "how much does it cost" page, or a "compared" article.
- The cost question was answered almost entirely from pages that **state a clear price in plain text**. Your site has clear prices, but no page that answers "how much does missed-call text-back cost?" directly.
- On the trust question, the AI had **nothing off-site to go on** except X mirror pages. No reviews, directory listings or other sites mentioning you turned up.

## 3. Technical check (live pages fetched 3 Nov 2026)

| Check | Result | Status |
|---|---|---|
| robots.txt | `User-agent: * / Allow: /` with the sitemap listed | Good |
| AI crawlers | Homepage returned 200 for GPTBot, OAI-SearchBot, ChatGPT-User, PerplexityBot, ClaudeBot, Google-Extended and CCBot user agents | Good, nothing blocked |
| sitemap.xml | Live, 13 URLs. No `lastmod` dates. Lists `/privacy.html` (fine, that's the canonical). **/quick-fixes isn't in it**, even though it's live and indexed | Fix |
| llms.txt | 404, not there | Optional (see note in fix plan) |
| Titles and descriptions | Every page checked has a unique title, meta description and canonical | Good |
| Homepage schema | `ProfessionalService` with name, URL, email, founder, Gold Coast QLD address, area served AU, description | Good start. Missing links to your X and LinkedIn (`sameAs`), logo/image, the offer and price |
| FAQ | 10 good FAQs on the homepage, but **no FAQPage schema** | Quick win |
| Blog schema | `BlogPosting` on all 5 posts, but **no publish dates**, URL or image, and no visible dates on the posts | Fix |
| Other pages' schema | /tools, /quick-fixes, /blog, /demo have none | Low priority |
| About page | No /about page. The "G'day, I'm PJ" section on the homepage does the job for people, but there's no single page that explains the business | Fix |
| NAP (name, area, contact) | "That AI Bloke · PJ Adami · Gold Coast, QLD · pj@thataibloke.com · ABN" is identical in the footer of every page checked. No phone number anywhere (fine for an online service, but some AI answers and directories expect one) | Good, consistent |
| Entity description | Homepage says missed-call setups for tradies. /quick-fixes sells resumes, cover letters and spreadsheets. The FIFO blog post says it helps "tradies, small businesses and FIFO workers". The X bio says "testing AI tools". AI search repeated that mix back (question 11) | Fix: pick one main line |
| Internal links | All internal links checked return 200. On /links, "Packages and prices" points to `/#packages`, but the homepage section is `id="pricing"`, so it lands at the top of the page | Small fix |
| /quick-fixes | Not linked from the homepage or blog footer, not in the sitemap | Decide (see fix plan) |
| www | `https://www.thataibloke.com` redirects (301) to `https://thataibloke.com` | Good |
| Plain http:// redirect | Couldn't test. My own network blocks plain http, so this one is **not checked** | Not checked |
| Google Business Profile, directory listings | **Not checked** in this run | Not checked |

## 4. Fix plan, quick wins first

**Quick wins (an hour or two all up, site edits only)**
1. **Add FAQPage schema** for the 10 FAQs already on the homepage, word for word. It helps machines read the Q&A as Q&A.
2. **Fill out the homepage business schema:** add `sameAs` (X and LinkedIn), `logo`, `image`, `serviceType`, and an `Offer` for the Never Miss a Job Setup with the price. A draft is in section 5.
3. **Sitemap tidy:** add `lastmod` dates, and add /quick-fixes if it's staying.
4. **Fix the /links button** from `/#packages` to `/#pricing`.
5. **Add dates to blog posts**, both on the page and as `datePublished` in the schema (the blog build script already writes the schema, so it's one change there).

**Medium (a day or so of writing)**
6. **Add an About page** (/about) with one clear sentence on what the business is, who it's for, where it's based and how it works. Draft in section 5.
7. **Write 3 question pages** for the gaps in section 2, each answering one buyer question in the first paragraph:
   - "How much does missed-call text-back cost in Australia?" Lay out DIY app vs done-for-you honestly, with your own prices. No knocking anyone.
   - "Missed-call text-back for Gold Coast and Brisbane tradies" (a real local page, not a copy-paste suburb page).
   - "How to set up quote follow-ups in ServiceM8 or Tradify", a genuinely useful guide, with the done-for-you option at the end.
8. **Pick one main line for the domain.** Either keep /quick-fixes but label it clearly as a side service, or move it somewhere else, so AI search describes That AI Bloke as "missed-call and follow-up setups for tradies" every time.
9. **Add llms.txt** (a short plain-text summary of the business and key pages). It's cheap, but to be honest, there's no public confirmation that the big AI search tools use it, so treat it as nice-to-have.

**Longer (off-site, ongoing, and only with real stuff)**
10. **Get mentioned somewhere other than your own site.** A Google Business Profile as a service-area business, a LinkedIn page, and a short hand-picked list of legit Aussie business directories with the same name, area and email as the site. No directory blasts.
11. **Real reviews and testimonials** from the first founding clients, once they exist. Never invented.
12. **Re-test the same 12 questions in 30 days**, ideally in ChatGPT, Perplexity, Gemini and Google AI Overviews as well.

## 5. Sample blocks (suggestions only, That AI Bloke to choose)

### Sample A: About blurb (for a new /about page or the top of the "Who's behind it" section)
> **About That AI Bloke**
> That AI Bloke is a done-for-you setup service for Aussie tradies and small service businesses. I set up missed-call text-back, after-hours replies, quote follow-ups, invoice reminders and Google review requests in the phone, inbox and job app you already use, like ServiceM8, Tradify, Fergus, Gmail or Xero.
> I'm PJ Adami. I'm based on the Gold Coast and work with tradies Australia-wide, all online. I work underground driving trucks and loaders, so I know what it's like to miss a call because you're flat out.
> It's one fixed setup fee, live in 7 business days, and if it hasn't caught or chased at least one enquiry you'd otherwise have missed in the first 30 days, I refund the setup fee. You own everything, there's no lock-in, and Care is optional.
> That AI Bloke · Gold Coast, QLD · pj@thataibloke.com · ABN <ABN_REDACTED>

Every fact in it is already on the live homepage. Nothing new is claimed.

### Sample B: FAQ block aimed at the questions where you didn't show up
> **How much does missed-call text-back cost?**
> It depends on whether you want an app you set up yourself or someone to do it for you. Apps usually charge a monthly fee and you do the setup. My Never Miss a Job Setup is a one-off $1,490 ($990 founding price for the first 5 tradies), with no ongoing fee from me unless you want Care at $149 a month. If your setup needs a phone tool, I'll tell you its running cost in writing before you pay anything.
>
> **Do you set up missed-call text-back for Gold Coast and Brisbane tradies?**
> Yes. I'm on the Gold Coast and do the whole thing online, so it's the same for a sparky in Southport, a plumber in Brisbane or anyone else in Australia. A 15-minute chat, a 45-minute kickoff, then I build it remotely.
>
> **Can you set up quote follow-ups in ServiceM8 or Tradify?**
> Yes. Quote follow-ups on day 2, 5 and 10 are part of the setup, written in your voice, in the job app you already use. You approve every message before it goes live.
>
> **What's the difference between missed-call text-back and an AI receptionist?**
> Text-back sends the caller a text when you miss the call, so they know you'll ring back. An AI receptionist answers the call itself, takes the job details and puts emergencies through to you. Text-back is in the standard setup. The AI receptionist is a +$790 add-on, best for emergency trades that miss a lot of calls.

All prices and steps come from the live homepage. "Southport" is just an example suburb.

### Sample C: schema snippet (for the developer, goes in the homepage head)
```json
{
  "@context": "https://schema.org",
  "@type": "ProfessionalService",
  "name": "That AI Bloke",
  "url": "https://thataibloke.com/",
  "logo": "https://thataibloke.com/assets/that-ai-bloke-avatar.webp",
  "image": "https://thataibloke.com/og-image.png",
  "email": "pj@thataibloke.com",
  "description": "Done-for-you missed-call text-back, after-hours replies, quote follow-ups and review requests for Australian tradies, set up in the tools they already use.",
  "serviceType": "Missed-call text-back and lead follow-up setup",
  "areaServed": {"@type": "Country", "name": "Australia"},
  "address": {"@type": "PostalAddress", "addressLocality": "Gold Coast", "addressRegion": "QLD", "addressCountry": "AU"},
  "founder": {"@type": "Person", "name": "PJ Adami", "sameAs": ["https://www.linkedin.com/in/pj-adami-a03477444"]},
  "sameAs": ["https://x.com/ThatAIBloke", "https://www.linkedin.com/in/pj-adami-a03477444"],
  "makesOffer": {"@type": "Offer", "name": "Never Miss a Job Setup", "price": "1490", "priceCurrency": "AUD"}
}
```
Plus a FAQPage block for the existing 10 FAQs. Run both through Google's Rich Results Test before going live.

## 6. What this check can't promise
AI answers change all the time and nobody can promise a spot in them. This is an honest snapshot, clear fixes and some ready-to-use writing. I used AI tools to run the tests and draft, and checked everything against the live pages myself.

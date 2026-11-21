# Staged SEO changes (NOT live)

- **Staged copy:** `/workspace/fifo-ready/site-seo-staged/`, a full copy of `site-preview` with the changes below.
- **Unified diff:** `seo/site-seo-staged.diff` (`diff -ruN site-preview site-seo-staged`).
- **Rebuild from scratch:** `seo/build.sh`. It copies site-preview fresh, then applies `stage.py`, the CSS additions, the 2 new pages, `_redirects`, `contextual_links.py` and `sitemap.py`. It never deploys.

Nothing has been deployed, pushed or changed live. Deploying needs PJ's OK. It would be the usual Netlify prod deploy, but pointed at `site-seo-staged` instead of `site-preview`.

## 1. Head tags on every indexable page (28 existing pages plus 2 new)
- **New `<title>` and meta description.**
  - Every title ends in "| Get FIFO Ready" (the registered business name).
  - No em dashes. Titles are 41 to 65 characters, descriptions 91 to 160.
- **Canonical** on every page, using the extensionless URL (`https://getfifoready.com/about`). This matches the internal links and Netlify's pretty URLs. It replaces the mixed `.html` and missing canonicals.
- **OG tags:** og:type (article for guides, website otherwise), og:site_name, og:locale en_AU, og:title, og:description, og:url, og:image (PJ underground photo) and og:image:alt.
- **Twitter tags:** summary_large_image card with title, description and image.
- **Removed:** the old OG/Twitter tags, the old JSON-LD and `<meta name="author" content="GetFIFOReady">`.
- **Kept untouched:** theme-color, robots, analytics, stylesheet and favicon.
- **Not touched at all:** thank-you and thanks pages (already noindex). 404.html only gained `noindex`.

## 2. JSON-LD schema (one `@graph` per page, all validated as JSON)
| Where | Types |
|---|---|
| `/` | Organization + ProfessionalService "Get FIFO Ready" (`#organization`: ABN 37 114 585 890 as identifier, areaServed Australia, founder PJ, contact email pj@thataibloke.com, logo, alternateName GetFIFOReady), WebSite, Person PJ Adami (`/about#pj-adami`), FAQPage **rebuilt from the 6 visible Q&As**, and 3 Service+Offer entries (Resume Teardown A$69, FIFO Resume Rewrite A$199, FIFO Application Kit A$349, each pointing to its Stripe link) |
| `/about` | AboutPage, Person, Organization, BreadcrumbList |
| `/pricing` | 3 Service+Offer entries, BreadcrumbList |
| `/resume-rewrite` | 3 Service+Offer entries, FAQPage rebuilt from its 13 visible Q&As, BreadcrumbList |
| `/faq` | FAQPage built from the 12 visible Q&As (previously had none), BreadcrumbList |
| `/contact` | ContactPage, BreadcrumbList |
| 8 guide pages + interview-prep + resume-builder | Article (author PJ, publisher Get FIFO Ready), BreadcrumbList |
| 3 role guides | Article, BreadcrumbList (Home > Mining roles > role) |
| hubs, tracker, sample, legal | BreadcrumbList |
| 2 new guides | Article, BreadcrumbList, FAQPage (Q&As that are visible on the page) |

Person schema facts are limited to what the site already says publicly: works in an underground mine, ERT member, Queensland, and the name Peter James Adami (already in the footer). No employer name. No sameAs links yet: add PJ's LinkedIn and the Get FIFO Ready LinkedIn and Facebook pages once they exist (see listings.md).

## 3. Headings and visible changes (small, all SEO-driven)
- `/pricing` H1: "Pricing" becomes "FIFO resume help pricing".
- **Site-wide "Guides" footer row** on every indexable page. It links the 8 orphaned guide pages, the 2 new guides and /pricing. Orphans go from 0 inbound links to about 28 to 30 each. Small CSS added for it.
- **"Related guides" line** (one line each) at the end of 6 existing guide pages, linking the 2 new guides.
- **New pages:**
  - `how-to-actually-get-a-fifo-job.html` (~1,500 words): PJ's ring-the-agency method, with a call script and a same-hour follow-up email.
  - `what-tickets-do-you-need-for-mining.html` (~1,260 words): first aid and CPR first, then the ads decide.
  - Both use the existing styling plus a small `.article-body` CSS block.
- **Replaced:** the thin `/mining-tickets-worth-it` (134 words) is removed in staging and 301-redirected (via new `_redirects`) to `/what-tickets-do-you-need-for-mining`. The one link to it (on /fifo-jobs) now points to the new page.

## 4. sitemap.xml and robots.txt
- sitemap.xml is regenerated: 29 extensionless canonical URLs, lastmod 2026-10-20, and the 2 new guides added. Noindex pages, 404 and the redirected page are left out.
- robots.txt was already fine and is unchanged.

## 5. Titles: before and after
| Page | Old title | New title | New canonical |
|---|---|---|---|
| about.html | About GetFIFOReady — Built from Current Underground Site Experience | About PJ Adami, Underground Mine Worker / Get FIFO Ready | /about |
| application-tracker.html | Free FIFO Application Tracker / GetFIFOReady | Free FIFO Job Application Tracker / Get FIFO Ready | /application-tracker |
| contact.html | Contact GetFIFOReady — Support and Service Enquiries | Contact Get FIFO Ready / FIFO Resume Questions | /contact |
| explore-mining.html | Explore Australian Mining Careers / GetFIFOReady | Explore Australian Mining Careers and FIFO Roles / Get FIFO Ready | /explore-mining |
| faq.html | FAQ / GetFIFOReady / Frequently Asked Questions About FIFO Jobs & Mining Applications | FIFO Jobs and Resume FAQ / Get FIFO Ready | /faq |
| fifo-entry-level-jobs-australia.html | FIFO Entry Level Jobs Australia — No Experience Needed / GetFIFOReady | Entry Level FIFO Jobs Australia: Realistic Roles / Get FIFO Ready | /fifo-entry-level-jobs-australia |
| fifo-jobs-no-experience.html | FIFO Jobs With No Experience — Australia / GetFIFOReady | FIFO Jobs With No Experience: Where to Start / Get FIFO Ready | /fifo-jobs-no-experience |
| fifo-jobs-no-replies.html | Applied for FIFO Jobs and Got No Replies? / GetFIFOReady | Applied for FIFO Jobs and Heard Nothing? / Get FIFO Ready | /fifo-jobs-no-replies |
| fifo-jobs.html | Australian FIFO and Mining Job Search Hub / GetFIFOReady | FIFO Jobs Australia: Job Search Links and Tips / Get FIFO Ready | /fifo-jobs |
| fifo-resume-no-experience.html | FIFO Resume With No Mining Experience / GetFIFOReady | FIFO Resume With No Mining Experience / Get FIFO Ready | /fifo-resume-no-experience |
| fifo-utility-jobs.html | FIFO Utility Jobs No Experience / GetFIFOReady | FIFO Utility Jobs With No Experience / Get FIFO Ready | /fifo-utility-jobs |
| how-to-actually-get-a-fifo-job.html | (new page) | How to Actually Get a FIFO Job: Ring the Agency / Get FIFO Ready | /how-to-actually-get-a-fifo-job |
| how-to-get-fifo-job-australia.html | How to Get a FIFO Job in Australia — Beginner's Guide / GetFIFOReady | How to Get a FIFO Job With No Experience / Get FIFO Ready | /how-to-get-fifo-job-australia |
| index.html | GetFIFOReady / FIFO Resume Help From an Underground Operator | FIFO Resume Help by an Underground Mine Worker / Get FIFO Ready | / |
| interview-prep.html | FIFO Interview Prep — Walk Into Your Interview Confident / GetFIFOReady | FIFO Interview Questions and Prep / Get FIFO Ready | /interview-prep |
| mine-sites.html | Australian Mine Sites and Mining Regions / GetFIFOReady | Australian Mine Sites and Mining Regions / Get FIFO Ready | /mine-sites |
| mining-roles.html | Australian Mining Role Guides / GetFIFOReady | Entry Level Mining Roles Explained / Get FIFO Ready | /mining-roles |
| pricing.html | Resume Teardown, Rewrite and Application Kit / Get FIFO Ready | FIFO Resume Help Prices: $69, $199, $349 / Get FIFO Ready | /pricing |
| privacy.html | Privacy Policy / GetFIFOReady | Privacy Policy / Get FIFO Ready | /privacy |
| refunds.html | Refunds, Revisions and Remedies / GetFIFOReady | Refunds, Revisions and Remedies / Get FIFO Ready | /refunds |
| resume-builder.html | FIFO Resume Support — Practical FIFO Resume Positioning / GetFIFOReady | FIFO Resume Tips: Write a Mining-Ready Resume / Get FIFO Ready | /resume-builder |
| resume-rewrite.html | FIFO Resume Rewrite by an Underground Worker / Get FIFO Ready | FIFO Resume Rewrite, $199, by a Mine Worker / Get FIFO Ready | /resume-rewrite |
| role-fifo-utility.html | FIFO Utility Worker Role Guide Australia / GetFIFOReady | FIFO Utility Worker Role Guide Australia / Get FIFO Ready | /role-fifo-utility |
| role-nipper.html | Underground Nipper Role Guide Australia / GetFIFOReady | Underground Nipper Role Guide Australia / Get FIFO Ready | /role-nipper |
| role-underground-truck-operator.html | Underground Haulage Truck Operator Role Guide Australia / GetFIFOReady | Underground Truck Operator Role Guide / Get FIFO Ready | /role-underground-truck-operator |
| sample-review.html | Sample FIFO Resume Teardown / GetFIFOReady | Sample FIFO Resume Teardown (Fictional Example) / Get FIFO Ready | /sample-review |
| terms.html | Terms of Service / GetFIFOReady | Terms of Service / Get FIFO Ready | /terms |
| underground-mining-jobs-no-experience.html | Underground Mining Jobs No Experience — How to Start / GetFIFOReady | Underground Mining Jobs With No Experience / Get FIFO Ready | /underground-mining-jobs-no-experience |
| what-tickets-do-you-need-for-mining.html | (new page) | What Tickets Do You Need for Mining? / Get FIFO Ready | /what-tickets-do-you-need-for-mining |

## Needs PJ's approval before going live
1. Deploying `site-seo-staged` to prod. Everything above is staged only.
2. The visible changes in section 3: footer Guides row, related-guides lines, pricing H1, the 2 new guide pages and removing or redirecting /mining-tickets-worth-it. **PJ should read both new guides in full.** They're written in his voice and make claims about his experience ("that's how I got in", "every site I know of wants it").
3. **Visible-copy issues spotted but NOT changed** (they'd need PJ's OK):
   - `/how-to-get-fifo-job-australia` Step 2 says first aid isn't "universally required". This conflicts with PJ's advice. Suggest: "First Aid with CPR (HLTAID011) is the one I'd get regardless. Past that, check what repeats in the ads."
   - Em dashes in visible copy (e.g. "Step 1 — Pick a realistic entry pathway") on about, explore-mining, fifo-entry-level, how-to, interview-prep, resume-builder, sample-review, underground and others.
   - The homepage trust bar says "Not Recruiter Claims". Fine for the site, but PJ asked replies to say "I work in an underground mine" instead.
4. **After deploy:**
   - Submit the new sitemap in Google Search Console and request indexing for the 2 new guides and the orphaned pages.
   - Test 2 or 3 URLs in Google's Rich Results Test.

---
## DEPLOYED 21 Oct 2026, ~6:25am Brisbane time
PJ approved: "Go live with the fixes, hold the guides".
- **New prod deploy:** 6ad7ccf2f5436cf687dafb93. Built from `site-seo-deploy/` by `seo/make_deploy.py` and checked with `seo/check_deploy.py`.
- **Rollback:**
  - Previous prod deploy is 6ad4d4cbc6740f374f3f7010.
  - The source backup is at `/tmp/bak-seo-20261021-061907/site-preview`.
- **Went live:**
  - Head tags: titles, meta, canonicals, OG and Twitter.
  - JSON-LD.
  - The footer Guides row (existing guides only).
  - /pricing H1.
  - New sitemap (28 URLs) and 404 noindex.
  - /mining-tickets-worth-it kept with its original body and gained the new head tags.
- **Held** (still in `site-seo-staged/` only):
  - how-to-actually-get-a-fifo-job.html
  - what-tickets-do-you-need-for-mining.html
  - the `_redirects` 301
  - the "Related guides" lines
- **Synced:** `site-preview/` now matches the deployed copy.
- **Note on rebuilding:** `build.sh` now starts from an already-SEO'd site-preview. Before reusing it, drop the CSS append step or it will duplicate the CSS block.

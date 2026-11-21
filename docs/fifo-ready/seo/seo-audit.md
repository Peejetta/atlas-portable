# getfifoready.com: on-page SEO audit

Audited 20 Oct 2026 (Brisbane time) against `/workspace/fifo-ready/site-preview/`, the source that is live on Netlify prod deploy 6ad4d4cb. I also spot-checked the live site with curl.
- The script is `seo/audit.py`. Word counts are visible body text only, with scripts and hidden sections excluded.
- "Inbound links" counts internal links from other pages.
- Nothing live was changed.

## Headline findings

1. **8 of the 9 SEO guide pages are orphans.** They have zero internal links pointing at them and are only in the sitemap:
   - /how-to-get-fifo-job-australia
   - /fifo-entry-level-jobs-australia
   - /underground-mining-jobs-no-experience
   - /fifo-jobs-no-experience
   - /fifo-jobs-no-replies
   - /fifo-resume-no-experience
   - /fifo-utility-jobs
   - /pricing

   /mining-tickets-worth-it is the ninth. It has a single link, from /fifo-jobs.

   Google gives orphan pages little weight. This is the single biggest cheap fix.
2. **Duplicate URLs and mixed canonicals.** Netlify serves every page at both `/about` and `/about.html` with a 200 status (checked live).
   - Internal links use the extensionless form.
   - The sitemap lists the `.html` form.
   - Canonicals are a mix: `.html` on 9 pages, extensionless on 3, and **missing on 16 indexable pages**.
   - Google has to guess which URL is the real one.
3. **No entity schema.** Nothing tells Google who "Get FIFO Ready" is: no Organization, ProfessionalService, Person or WebSite schema anywhere.
   - The homepage only has a "Service" for the *free* journey (price 0) and a FAQPage.
   - The paid offers ($69, $199, $349) are marked up only on /resume-rewrite, and only minimally.
4. **The homepage FAQ schema doesn't match the visible FAQ.** Four of the six JSON-LD questions and answers differ from what's on the page. Google's guidelines require structured data to match visible content. The /faq page has 12 visible Q&As and **no** FAQPage schema.
   - Google now shows FAQ rich results mainly for authoritative government and health sites, so the gain here is entity and AI-answer clarity, not a rich snippet.
5. **Thin content.** 6 indexable pages have fewer than 200 words: fifo-jobs-no-replies (159), fifo-jobs-no-experience (167), fifo-resume-no-experience (138), fifo-utility-jobs (128), mining-tickets-worth-it (134), application-tracker (172, but that one is a tool).
6. **Social sharing tags are patchy.**
   - 13 indexable pages have no OG tags at all, including every guide page.
   - Only 3 pages have og:image.
   - Only about.html has Twitter tags.
   - Shared links in the Facebook groups will often render with no image.
7. **Inconsistent brand name in titles.** Titles use "GetFIFOReady" (most), "Get FIFO Ready" (newer pages) and "GetFIFOReady —" with em dashes.
   - The registered business name is **Get FIFO Ready**.
   - A competitor, **FIFO Ready (fifoready.ai)**, sells FIFO resume help from $199, and a web search for our brand returned their pages first.
   - Brand consistency matters more than usual here.
8. **Titles and meta lengths.**
   - faq.html title is 85 characters.
   - 6 meta descriptions run over 160 characters and get cut off: how-to (203), faq (200), resume-builder (187), index (172), underground (172), fifo-utility (170).
   - sample-review's description is short (80).
9. **Em dashes** appear in 8 titles, and 13 files contain at least one when you count titles plus visible copy. This breaks the house style, but it isn't an SEO problem. I fixed the titles in staging. Visible copy is listed below for PJ to approve.
10. **Content conflict on first aid.** /how-to-get-fifo-job-australia Step 2 says first aid is not "universally required for every FIFO role". The /faq page and PJ's own advice say first aid with CPR is the one ticket to get regardless. Worth aligning (needs PJ's approval because it's visible copy).
11. **H1s are mostly fine** (one per page). Exceptions:
    - /pricing H1 is just "Pricing". Staged as "FIFO resume help pricing".
    - /sample-review has 2 H1s. The second is inside the sample document. That's minor, so I left it alone and noted it.
    - The homepage H1 ("Applied everywhere, heard nothing? I'll fix your resume.") has no keyword. I kept it deliberately: it converts, it's PJ-approved hero v3, and the title and meta carry the keywords.
12. **sitemap.xml and robots.txt exist and are valid.**
    - robots.txt allows everything and points to the sitemap. Fine.
    - The sitemap uses .html URLs, has no lastmod, and doesn't list /resume-rewrite's priority. Thank-you pages are correctly excluded and set to noindex.
    - 404.html has no noindex. Netlify returns a real 404 status, so that's harmless, but noindex is staged anyway.
13. **Images.**
    - All `<img>` tags have alt text.
    - The logo is a 1024×1024 PNG (427 KB) shown at 40px on every page.
    - site-photo-8 and site-photo-9 (about 370 KB each, 1920px) aren't referenced by any page.
    - A logo resize to about 96px would cut page weight. That's a performance item, not staged.
14. **Google Search Console:** no `google-site-verification` meta tag or verification file in the source. DNS verification can't be checked from here, so PJ needs to confirm whether GSC is set up. Without it we have no impression or query data.

## Page-by-page (current live source)

| Page | Title (chars) | Meta desc chars | Canonical | OG tags | H1 | Words | Inbound links | Schema | In sitemap |
|---|---|---|---|---|---|---|---|---|---|
| 404.html | Page not found (14) | MISSING | MISSING | none | Page not found | 45 | 0 | none | no |
| about.html | About GetFIFOReady — Built from Current Underground Site Experience (67) | 162 | /about.html | description,site_name,title,type,url | Built by someone who actually works FIFO. | 858 | 64 | none | yes |
| application-tracker.html | Free FIFO Application Tracker / GetFIFOReady (44) | 116 | /application-tracker.html | description,title,type,url | FIFO application tracker | 172 | 24 | none | yes |
| contact.html | Contact GetFIFOReady — Support and Service Enquiries (52) | 125 | MISSING | none | Questions before you pay? | 189 | 44 | none | yes |
| explore-mining.html | Explore Australian Mining Careers / GetFIFOReady (48) | 124 | /explore-mining.html | description,title,type,url | From first application to your next mining role. | 431 | 52 | none | yes |
| faq.html | FAQ / GetFIFOReady / Frequently Asked Questions About FIFO Jobs & Mining Applications (85) | 200 | MISSING | description,title,type,url | Frequently asked questions. | 911 | 55 | none | yes |
| fifo-entry-level-jobs-australia.html | FIFO Entry Level Jobs Australia — No Experience Needed / GetFIFOReady (69) | 164 | MISSING | none | FIFO entry-level jobs in Australia. | 527 | 0 | none | yes |
| fifo-jobs-no-experience.html | FIFO Jobs With No Experience — Australia / GetFIFOReady (55) | 148 | MISSING | none | Trying to get FIFO work with no mining experience? | 167 | 0 | none | yes |
| fifo-jobs-no-replies.html | Applied for FIFO Jobs and Got No Replies? / GetFIFOReady (56) | 154 | MISSING | none | Applied for FIFO jobs and got no replies? | 159 | 0 | none | yes |
| fifo-jobs.html | Australian FIFO and Mining Job Search Hub / GetFIFOReady (56) | 131 | /fifo-jobs.html | description,title,type,url | Find current ads. Read the requirements. Track the evidence. | 282 | 13 | none | yes |
| fifo-resume-no-experience.html | FIFO Resume With No Mining Experience / GetFIFOReady (52) | 155 | MISSING | none | Your FIFO resume has to look site-ready fast. | 138 | 0 | none | yes |
| fifo-utility-jobs.html | FIFO Utility Jobs No Experience / GetFIFOReady (46) | 170 | MISSING | none | FIFO utility jobs can be a real entry pathway. | 128 | 0 | none | yes |
| how-to-get-fifo-job-australia.html | How to Get a FIFO Job in Australia — Beginner's Guide / GetFIFOReady (68) | 203 | MISSING | none | How to get a FIFO job in Australia. | 386 | 0 | none | yes |
| index.html | GetFIFOReady / FIFO Resume Help From an Underground Operator (60) | 172 | / | description,image,title,type,url | Applied everywhere, heard nothing? I'll fix your resume. | 1647 | 122 | FAQPage,Service | yes |
| interview-prep.html | FIFO Interview Prep — Walk Into Your Interview Confident / GetFIFOReady (71) | 142 | MISSING | description,title,type,url | Walk Into Your FIFO Interview Confident | 544 | 6 | none | yes |
| mine-sites.html | Australian Mine Sites and Mining Regions / GetFIFOReady (55) | 123 | /mine-sites.html | description,title,type,url | Understand where the work is — and what to verify. | 309 | 9 | none | yes |
| mining-roles.html | Australian Mining Role Guides / GetFIFOReady (44) | 124 | /mining-roles.html | description,title,type,url | Know the job before you apply for it. | 263 | 19 | none | yes |
| mining-tickets-worth-it.html | Which Mining Tickets Are Worth It? / GetFIFOReady (49) | 121 | MISSING | none | Before buying mining tickets, check this. | 134 | 1 | none | yes |
| pricing.html | Resume Teardown, Rewrite and Application Kit / Get FIFO Ready (61) | 135 | /pricing | description,image,title,type | Pricing | 360 | 0 | none | yes |
| privacy.html | Privacy Policy / GetFIFOReady (29) | 124 | MISSING | none | Privacy Policy | 790 | 36 | none | yes |
| refunds.html | Refunds, Revisions and Remedies / GetFIFOReady (46) | 125 | MISSING | none | Refunds, Revisions and Remedies | 559 | 43 | none | yes |
| resume-builder.html | FIFO Resume Support — Practical FIFO Resume Positioning / GetFIFOReady (70) | 187 | MISSING | description,title,type,url | Practical FIFO Resume Positioning | 554 | 5 | none | yes |
| resume-rewrite.html | FIFO Resume Rewrite by an Underground Worker / Get FIFO Ready (61) | 159 | /resume-rewrite | description,image,title,type | Your FIFO resume, rewritten by someone who actually works underground | 1522 | 81 | FAQPage,Service | yes |
| role-fifo-utility.html | FIFO Utility Worker Role Guide Australia / GetFIFOReady (55) | 149 | /role-fifo-utility.html | description,title,type,url | FIFO Utility Worker | 409 | 1 | none | yes |
| role-nipper.html | Underground Nipper Role Guide Australia / GetFIFOReady (54) | 143 | /role-nipper.html | description,title,type,url | Underground Nipper | 421 | 1 | none | yes |
| role-underground-truck-operator.html | Underground Haulage Truck Operator Role Guide Australia / GetFIFOReady (70) | 143 | /role-underground-truck-operator.html | description,title,type,url | Underground Haulage Truck Operator | 416 | 1 | none | yes |
| sample-review.html | Sample FIFO Resume Teardown / GetFIFOReady (42) | 80 | MISSING | none | Sample Resume Teardown / FIFO No-Replies Review | 781 | 2 | none | yes |
| terms.html | Terms of Service / GetFIFOReady (31) | 91 | MISSING | none | Terms of Service | 791 | 37 | none | yes |
| thank-you-kit.html (noindex) | Payment received: FIFO Application Kit / Get FIFO Ready (55) | 65 | MISSING | description,image,title,type | Payment received. Let's get your application sorted. | 623 | 0 | none | no |
| thank-you-rewrite.html (noindex) | You're in: FIFO Resume Rewrite / Get FIFO Ready (47) | 65 | MISSING | description,image,title,type | You're in. Cheers for backing me. | 556 | 0 | none | no |
| thank-you-teardown.html (noindex) | Payment received: Resume Teardown / Get FIFO Ready (50) | 65 | MISSING | description,image,title,type | Payment received. Cheers! | 545 | 0 | none | no |
| thanks-community.html (noindex) | Thanks for Shaping GetFIFOReady (31) | 65 | /thanks-community.html | description,title,type,url | Feedback received. | 136 | 0 | none | no |
| thanks-intake.html (noindex) | Got it / Get FIFO Ready (23) | 16 | MISSING | description,image,title,type | Got it. I'm on it. | 119 | 0 | none | no |
| thanks-plan.html (noindex) | Got it / Get FIFO Ready (23) | 40 | MISSING | description,image,title,type | Got it. Thanks! | 145 | 0 | none | no |
| thanks.html (noindex) | GetFIFOReady — Request Received (31) | 100 | MISSING | none | Message received. | 83 | 0 | none | no |
| underground-mining-jobs-no-experience.html | Underground Mining Jobs No Experience — How to Start / GetFIFOReady (67) | 172 | MISSING | none | Underground mining jobs with no experience. | 696 | 0 | none | yes |

## What's missing, by page type
- **Home:** Organization/ProfessionalService, WebSite and Person schema. Service and Offer markup for the 3 paid products. FAQ schema that matches the visible FAQ. og:site_name and Twitter tags.
- **About:** Person schema for PJ, AboutPage. Canonical is .html.
- **Pricing and Resume Rewrite:** Service and Offer schema with AUD prices on /pricing (none currently). /pricing has 0 inbound links.
- **FAQ:** FAQPage schema (12 visible Q&As unmarked), canonical, shorter title and meta.
- **Guide pages (8):** canonical, OG and Twitter, Article and Breadcrumb schema, internal links in, internal links between guides. Five of them need more depth.
- **Role guides (3):** each has a single inbound link. They'd benefit from links from the guides.
- **Legal pages:** canonical only.

## Staged fixes
See `staged-changes.md` and `site-seo-staged.diff`. After staging:
- Every indexable page has a canonical (extensionless), OG and Twitter tags.
- Schema is staged as listed in `staged-changes.md`.
- The orphans now have 28 to 30 inbound links each, from a site-wide "Guides" footer row.

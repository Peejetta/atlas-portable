# Free listings and profiles for entity signals

**Goal:** make "Get FIFO Ready" one clear, consistent entity everywhere, so Google and AI answer engines connect the site, PJ and the business. They currently confuse us with **FIFO Ready (fifoready.ai)**, a competing FIFO resume service.

## Use the exact same details everywhere (NAP+)
| Field | Use exactly |
|---|---|
| Business name | **Get FIFO Ready** (the registered business name. Not "GetFIFOReady", not "FIFO Ready") |
| Website | https://getfifoready.com |
| Owner | PJ Adami (legal: Peter James Adami, sole trader) |
| ABN | <ABN_REDACTED>. **Verified on ABN Lookup 20 Oct 2026:** Active from 15 Feb 2026, not registered for GST, main business location QLD 4221, business name "Get FIFO Ready" registered from 15 Jul 2026 (also THAT AI BLOKE). This matches the site footer and the "no GST" note on pricing. |
| Category | Resume service / Career counselling (Google: "Resume service". Secondary: "Career guidance service") |
| Service area | Australia (online). **Hide the street address.** It's a home-based, service-area business |
| Short description (use as-is) | "FIFO and mining resume help from PJ, who works in an underground mine in Queensland. Free bottleneck checker, $69 Resume Teardown, $199 FIFO Resume Rewrite, $349 FIFO Application Kit. No made-up experience, no job guarantees." |
| Email | Currently pj@thataibloke.com. **Recommend a getfifoready.com address** (e.g. pj@getfifoready.com) so listings don't point at another brand. PJ to decide |
| Phone | Optional. Most listings work without one. If PJ adds a number, use the same one everywhere |

## Priority list
| # | Listing | Why it matters | Cost | Needs PJ? | Notes |
|---|---|---|---|---|---|
| 1 | **Google Search Console** (not a listing, but first) | Indexing, sitemap submission, real query data | Free | **Yes.** Verify via a DNS TXT record at the domain registrar, or I can stage an HTML-file or meta-tag verification in the site if PJ prefers (that needs a deploy) | Without it we're blind. Then submit `/sitemap.xml` |
| 2 | **Google Business Profile** as a service-area business | Knowledge panel, reviews and brand searches. It's the main defence against the fifoready.ai confusion | Free | **Yes.** Needs PJ's Google account plus verification (Google may require a video or postcard to the QLD 4221 address, which stays hidden) | Category "Resume service". Service area: Queensland and Western Australia, or Australia. Add the 3 services with prices, the website and PJ's photo. Ask the first 5 clients for Google reviews |
| 3 | **LinkedIn company page** "Get FIFO Ready" | Strong entity signal. Gives Chris's 9k-connection reshare something to tag and follow | Free | **Yes.** Has to be created from PJ's personal LinkedIn | Add to Organization schema `sameAs` once live. Link PJ's profile "Experience" to the page |
| 4 | **Bing Places for Business** | Bing, plus it feeds ChatGPT/Copilot search and DuckDuckGo results | Free | **Yes.** Can import straight from Google Business Profile once GBP is verified | Hide address, service-area business |
| 5 | **Facebook Page** "Get FIFO Ready" | Entity signal, plus somewhere for group members to land other than PJ's personal profile | Free | **Yes.** Created from PJ's profile (needs his approval to create anything public) | Same name, URL and description. Add to sameAs |
| 6 | **Apple Business Connect** | Apple Maps / Siri brand results | Free | **Yes.** Apple ID plus verification | Lower priority |
| 7 | **ABN Lookup / ASIC Business Names** | Already consistent. Just keep the site footer matching | Free | No action now | If PJ moves house, update ASIC so the state on listings stays consistent |
| 8 | **Hotfrog (hotfrog.com.au)** | Easy free citation, allows a hidden address | Free | Yes (account signup and email verification) | I can prepare the copy. PJ signs up |
| 9 | **TrueLocal** | Long-standing AU directory citation | Free basic | Yes | Check whether it allows hiding the address before listing. If it forces a street address, skip it |
| 10 | **Yellow Pages / Yellow (yellow.com.au)** free listing | AU citation | Free basic | Yes | Paid upsells. Decline them |
| 11 | **StartLocal (startlocal.com.au)** | Free AU citation | Free | Yes | Optional |
| 12 | **TikTok / Instagram handle "getfifoready"** | Reserve the name and keep it consistent. Ties in with the TikTok scripts | Free | Yes | Even if unused, grab the handle before someone else does |
| 13 | **Trustpilot or Google reviews link** | Reviews show up on brand searches. Competitors show 14 to 547 Google reviews | Free | Yes | Start after the first paid client. Google reviews come first |

## Not worth it right now
- **Paid directories, or "submit to 100 directories" services.** Low value, and they need money (ask-first rule).
- **[FB-GROUP-REDACTED] group business posts** at $199/month (noted in ops/marketing/facebook-groups.md). They cost money.
- **Mass citation tools** like BrightLocal and Yext. Paid.

## Once profiles exist: staged follow-up (needs deploy)
Add a `sameAs` array to the Organization schema in `site-seo-staged/index.html` with:
- the LinkedIn company URL
- the Facebook Page URL
- the Google Business Profile Maps URL

Add PJ's LinkedIn URL to the Person `sameAs`.

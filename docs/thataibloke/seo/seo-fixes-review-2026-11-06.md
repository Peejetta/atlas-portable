# SEO tidy-up for review (6 Nov 2026)
**Draft only. Not published.** Nothing on /workspace/funnel/site or redesign-src-v2 was changed, and nothing was deployed.
Staged copies: staged-2026-11-06/ (paths match the site root; orig/ has untouched copies). Patch: seo-fixes-2026-11-06.patch

Character counts are for the text as shown, with entities decoded. Shorter titles and descriptions are less likely to be cut off in search results. This is a tidy-up, not a ranking fix, and Google may rewrite snippets anyway.

## Titles
| Page | Old (chars) | Proposed (chars) | Why |
|---|---|---|---|
| index.html | That AI Bloke \| Done-for-you missed-call text-back for Aussie tradies (69) | Missed-call text-back for Aussie tradies \| That AI Bloke (56) | Main service first, brand last, shorter |
| tools.html | Free tools & guides for tradies \| Missed calls cost calculator \| That AI Bloke (78) | Free tradie tools & missed-call cost calculator \| That AI Bloke (63) | Merges two overlapping phrases; keeps the calculator wording |
| blog-is-this-photo-real.html | Is this photo real? A 2-minute check before you share or pay \| That AI Bloke (76) | Is this photo real? A 2-minute check \| That AI Bloke (52) | Keeps the hook; H1 still carries the full line |
| blog-prompt-that-doesnt-need-rewrites.html | How to write a prompt that doesn't need five rewrites \| That AI Bloke (69) | A prompt that doesn't need five rewrites \| That AI Bloke (56) | Drops "How to write"; same meaning |

## Meta descriptions
| Page | Old (chars) | Proposed (chars) | Why |
|---|---|---|---|
| index.html | Done for you, not another app. Missed-call text-back, auto-replies, quote follow-ups and review requests set up in the tools you already use. Live in 7 business days, setup fee back if it catches nothing in 30 days. (215) | Done-for-you missed-call text-back, quote follow-ups and review requests for Aussie tradies, set up in the tools you already use. Live in 7 business days. (154) | Within about 160 characters. Leaves out the 30-day refund line (it's still on the page) |
| about.html | That AI Bloke is PJ Adami's done-for-you setup service for Aussie tradies: missed-call text-back, after-hours replies, quote follow-ups and review requests. Gold Coast based, 100% online. (187) | PJ Adami's done-for-you setups for Aussie tradies: missed-call text-back, after-hours replies, quote follow-ups and review requests. Gold Coast, 100% online. (157) | Same facts, fewer words |

## Sitemap
Removed `<url><loc>https://thataibloke.com/demo-bot</loc><lastmod>2026-11-03</lastmod></url>`. The page is noindex, and that tag is kept in demo-bot.html. The sitemap goes from 14 to 13 URLs, and the other records are unchanged.

## Left unchanged (out of scope)
og:title and og:description tags, H1s, body copy, canonicals, robots, scripts, prices and other pages.

## Verification
- The patch changes exactly 13 lines: 4 title lines, 2 description lines and 1 sitemap line, each removed and replaced, except the sitemap line, which is only removed.
- The staged sitemap.xml parses as valid XML, has 13 URLs and no demo-bot entry.
- Each staged page has exactly 1 title and 1 meta description.
- demo-bot.html is byte-identical to the original and still has noindex.
- SHA-256 hashes of every file in the live site and redesign-src-v2 match before and after: sources unchanged.

## To publish later (needs PJ's yes)
Back up the site, copy the staged files into /workspace/funnel/site and redesign-src-v2, then deploy.

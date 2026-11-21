# Delivery review: AI visibility sample (thataibloke.com), 3 Nov 2026
Read-only review against the brief from the parent task (PJ approved the free sample run on That AI Bloke's own site, read-only, Check + Fix Plan tier).

## Requirement checklist
| Requirement | Status | Note |
|---|---|---|
| Read-only: no site changes, posts, messages or contact | Verified | Only GET/HEAD requests and searches. Nothing edited in /workspace/thataibloke either |
| Started from saved That AI Bloke files | Verified | Used live/staging site source, blog build script, offers, competitor list, traffic report |
| 8 to 10 realistic buyer questions | Verified | 8 general + 4 brand/offer-name = 12. Slightly over, which fits the "about" |
| Test AI-driven search, record exactly what came back and which tool | Verified | WebSearch only, positions and answer quotes logged per question |
| Don't claim results from unused tools | Verified | ChatGPT, Perplexity, Gemini and AI Overviews explicitly marked as not used |
| Technical check: robots, sitemap, llms.txt, schema, titles/meta, entity description, About, NAP, FAQ, real pages fetched | Verified | 28 URLs fetched live (including 404 checks for llms.txt, /about, /faq, /contact). Plain-http redirect and Google Business Profile marked "not checked" |
| Prioritised fix plan, quick wins first | Verified | 12 items in 3 bands |
| 2 sample rewritten blocks, marked as suggestions | Verified | 3 provided (About, FAQ, schema), header says "suggestions only" |
| Client report path and voice, no em dashes, no invented figures | Verified | Grep found no em or en dashes. All prices are from the live homepage |
| Unverifiable results labelled | Verified | "Not checked" rows; llms.txt benefit labelled unconfirmed; "my read, not measured" on patterns |
| Anonymised portfolio, no competitors named or attacked | Verified | Grep found no competitor or brand names |

## Claims spot-checked
- Q1, Q2, Q9, Q10, Q11, Q12 quotes match the WebSearch syntheses word for word where quoted.
- $990 / $1,490 / $149 Care / +$790 AI Receptionist / day 2, 5, 10 follow-ups / 7 business days / 30-day refund: all on the live homepage.
- Logo URL in the schema snippet returns 200 (image/webp). og-image returns 200 (image/png).
- /links `/#packages` vs homepage `id="pricing"`: confirmed in fetched HTML.

## Not checked
- How ChatGPT, Perplexity, Gemini or Google AI Overviews answer these questions.
- Plain http:// to https:// redirect (box network blocks plain http; every http request returned the box proxy's own 500).
- Whether a Google Business Profile or directory listings exist.

## Readiness
**Ready** as a sample and portfolio piece. Non-blocking: the "listed on 2 of 8" figure is one snapshot from one tool, so keep that caveat whenever it's quoted in a bid.

# Card Fee Watch (private prototype)

Built 20 Nov 2026 for the 14-day two-horse test (`/workspace/thataibloke/14-day-test-2026-11-20.md`). Private. A private unlisted preview link was added on 20 Nov 2026 for PJ's phone only (see `/workspace/thataibloke/reports/preview-card-fee-watch-2026-11-20.md`). Not on the live site, not posted, $0 spent.

## What it does
1. Owner enters monthly card sales and total card fees (Quick), or in-person / online sales, transaction fees and terminal rental (Breakdown). Optional average sale and current provider.
2. Shows effective fee rate, yearly card fees (x12) and fees per $100.
3. Side-by-side table of published flat-rate plans verified on 20 Nov 2026, each linked to the official page, with estimated yearly cost and the difference vs what they paid. Default order A to Z, user can sort by estimated cost. No "best" badges or recommendations.
4. Downloads a monthly reminder `.ics` (plus a one-off 1 May 2027 reminder for the first new-style statement under the RBA rules).

Browser-only for the numbers you type: no uploads, no cookies, no personal data, no external requests (tested). A same-origin visit counter records only that the page was opened, not what you type. `noindex,nofollow`.

## Run it
```
python3 serve.py 8765   # then open http://127.0.0.1:8765/
tests/run.sh            # unit + E2E (needs Playwright + Chrome)
```

## Files
- `index.html`, `styles.css`, `app.js`: UI (Shed look). `app.js` pings `/api/visit` on load with an empty body.
- `netlify/functions/visit.js`: privacy-friendly page-view counter (Netlify Blobs, $0, no new account). GET `/api/visit` returns `{ visits, started }`. Local `serve.py` mocks the same path in memory.
- `core.js`: maths, rate data (`PLANS`), `.ics` builder. Update rates and `CHECKED` here.
- `rates-verified-2026-11-20.md`: where every rate came from.
- `tests/core.test.js`, `tests/e2e.py`, `tests/results.json`, `tests/last-run.txt`, `tests/downloaded.ics`.
- `screenshots/`: desktop 1280 and mobile 390x844.

## Before anything goes public
- Re-verify every rate on the day and update `CHECKED`.
- Follow `/workspace/thataibloke/proposals/card-fee-watch-compliance-check-2026-11-20.md`.
- PJ's OK for any preview link, Shed listing or post.

## Visit count (private preview only)
On the unlisted draft, open:

https://6b0004402891a27841809bd0--tab-card-fee-watch-priv-20nov.netlify.app/api/visit

It returns `{ visits, started }`. No cookies, no personal data, and it does not include the numbers someone types. Do not share this URL publicly. Details: `/workspace/thataibloke/reports/preview-card-fee-watch-visits-2026-11-20.md`.

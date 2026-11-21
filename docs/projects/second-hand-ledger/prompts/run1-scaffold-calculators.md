You are building the Second Hand Ledger Mission 002 validation website.

WORKING DIRECTORY: /workspace/second-hand-ledger/site
This directory is already a local Git repo (no remotes). It already contains:
- docs/MISSION-002-brief.txt
- docs/research-notes.md
- docs/competitors.md
- docs/CONSTRAINTS.md

Read those docs first. Follow docs/CONSTRAINTS.md strictly.

## Your job for this run (run 1 of 3)

Scaffold the app and implement both calculators with thorough tests. Do not implement persistence, analytics dashboard, payments, or the full privacy/README polish yet (those are later runs). You MAY add minimal layout/nav so the pages are usable.

## Stack

Mobile-first Next.js (App Router) + TypeScript + Tailwind CSS. Use Vitest (not Jest) for unit tests of financial formulas.

The folder already has docs/ and .git, so create-next-app may refuse a non-empty directory. If so, scaffold package.json / Next.js / Tailwind / tsconfig manually, or init in a temp folder and move files in without deleting docs/ or .git. Prefer the current Next.js stable App Router.

Suggested create-next-app flags if you use it in a clean temp dir:
npx create-next-app@latest tmp-app --typescript --tailwind --eslint --app --src-dir --import-alias "@/*" --use-npm --disable-git --yes

Use src/ app router. Add a .gitignore that excludes node_modules, .next, .env*.local, and screenshots (we will add screenshots later).

## Brand and routes

Shared brand: "Second Hand Ledger". Professional, calm, Australian English, amounts in AUD formatted like A$1,200.00.

Routes to implement now:
- `/` homepage with shared brand, a short intro, and two clear paths into the two concepts (do not pick a winner; present both fairly).
- `/ownership` Concept A
- `/resellers` Concept B

Leave stubs or skip for now: /dashboard, /privacy, /pricing (later runs). A simple shared header/footer with links is enough.

## Concept A — /ownership

Headline: "Find out what your stuff is really costing you."
Supporting: Track what you own, how often you use it and what it could be worth if you sold it.

Calculator inputs (all validated):
- Item name (required, non-empty)
- Purchase price (required, number >= 0, AUD)
- Purchase date (required, valid date, not in the future)
- Ownership expenses (required, number >= 0, AUD; may be 0)
- Number of uses (required, integer >= 0)
- User-estimated resale value / estimated net sale proceeds (required, number >= 0, AUD)

Outputs, shown as SEPARATE metrics:
- Gross cost per use = (purchase price + ownership expenses) / uses
- Net cost per use if sold today = (purchase price + ownership expenses − estimated net sale proceeds) / uses

Edge cases (must be handled and tested):
- Zero uses: do NOT divide by zero. Show a clear validation/result message that cost per use cannot be calculated until uses >= 1. Still allow saving later, but do not display a numeric cost-per-use.
- Resale above cost: net cost per use may be negative (a gain). Display it clearly as a negative cost / gain, do not hide or clamp it.
- Invalid/missing numbers: inline validation errors, no crash.

Labelling (mandatory):
- Label resale values as **user estimates**, not market valuations.
- Make **no claims about future prices**.
- Show a transparent keep / repair / sell assessment that **displays its rules** on the page (not a black box). Recommendations must not imply certainty about future resale prices.

Use deterministic, documented rules in a shared TypeScript module (so tests can cover them). Suggested starting rules (you may refine if you document and display the exact rules):
- If uses < 1: no keep/repair/sell recommendation; ask for uses.
- SELL if estimated net sale proceeds >= 50% of (purchase price + ownership expenses) AND uses < 5, OR if estimated proceeds exceed (purchase + expenses).
- REPAIR if ownership expenses >= 20% of purchase price (and purchase price > 0) AND estimated proceeds are still > 0 AND the SELL rule is not met.
- KEEP otherwise.
Show the rule that fired.

Put all financial math in a pure TS module, e.g. `src/lib/ownership.ts`, imported by the UI and by tests. Do not hide formulas only inside React components.

## Concept B — /resellers

Headline: "Stop guessing how much profit you're making."
Supporting: Know your real profit after purchase costs, selling fees, postage and other expenses.

Inputs (validated):
- Item name (required)
- Purchase cost (required, number >= 0)
- Sale price (required, number >= 0)
- Marketplace fees: amount OR percentage (user chooses; validate accordingly). Percentage is 0–100 exclusive of the 100%+ invalid case; 100% or more is invalid when used as a rate against sale price.
- Shipping expenses (number >= 0, default 0)
- Repair expenses (number >= 0, default 0)
- Other selling costs (number >= 0, default 0)

Outputs:
- Gross profit = sale price − purchase cost
- Net profit = sale price − purchase cost − fee amount − shipping − repairs − other costs
  where fee amount = entered amount, OR sale price * (percent/100) when percentage mode is used
- Margin = net profit / sale price (undefined / error if sale price is 0; do not divide by zero)
- ROI = net profit / total costs, where total costs = purchase cost + fee amount + shipping + repairs + other costs (undefined / error if total costs are 0)
- Break-even sale price:
  - If fees are a fixed amount: purchase + fees + shipping + repairs + other
  - If fees are a percentage of sale price: (purchase + shipping + repairs + other) / (1 − feeRate). Invalid if feeRate >= 1.

Edge cases to handle and test: negative profit, zero sale price, zero costs, 0% fees, percentage fees, fixed fees, resale/sale below cost, high percentage fees.

Labelling (mandatory):
- Label results as **GST/tax-exclusive** and **not tax advice**.
- Do NOT include marketplace fee presets unless you have a sourced, dated figure AND a visible "verify current fees" note. Prefer no presets; let the user enter fees.

Put math in a pure TS module, e.g. `src/lib/reseller.ts`.

## Tests (required in this run)

Add Vitest and a script `"test": "vitest run"` (and `"test:watch": "vitest"`).

Cover every financial formula, including:
- The $1,200 surfboard example: purchase 1200, expenses e.g. 80, uses 16, estimated resale 700.
  Gross CPU = (1200+80)/16 = 80
  Net CPU if sold today = (1200+80-700)/16 = 36.25
- Zero uses
- Resale above cost (negative net CPU)
- Negative profit
- Percentage fees and the break-even formula
- Fixed fees
- Zero sale price / zero total costs (no division by zero)
- Keep/repair/sell rule branches

Tests must pass: `npm test`.
The app must also build: `npm run build`.

## UX

Mobile-first, usable at 390px and 1280px. Large tap targets, readable type, AUD formatting, accessible labels. Australian English spelling (organisation, travelling not required much, but use "realise" etc. if those words appear).

## When you are done

1. `npm test` passes and `npm run build` succeeds.
2. Leave a short `docs/run1-notes.md` listing files created, formulas implemented, and anything deferred to later runs.
3. Commit locally if git user is configured (it is: "Second Hand Ledger" / shl-local@localhost). Do not add a remote.

Do not start a dev server and leave it running. Do not deploy. Do not install paid services.

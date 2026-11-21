You are finishing the Second Hand Ledger Mission 002 validation website.

WORKING DIRECTORY: /workspace/second-hand-ledger/site
This is a local Git repo only (no remotes). Read docs/CONSTRAINTS.md and follow it strictly. Read existing docs/run1-notes.md, docs/run2-notes.md, docs/analytics-spec.md, and the current source. Extend, do not rewrite working calculators.

## Your job for this run (run 3 of 3)

Add early-access pricing (payments DISABLED by default), referral links, a plain-English privacy page, README, and QA polish so the site is ready for local verification.

## 1. Early-access pricing

- Concept A: A$19 one-off early access
- Concept B: A$29 one-off early access

Copy must be honest about:
- What the customer would receive
- When they would receive it
- What limitations apply
- That this is a validation / early-access offer for a product still being developed

Do **not** use fake scarcity, fake testimonials, or imply the full product already exists.

Stripe Payment Links come from env vars (e.g. NEXT_PUBLIC_STRIPE_PAYMENT_LINK_A, NEXT_PUBLIC_STRIPE_PAYMENT_LINK_B) and are **DISABLED by default** behind a feature flag (e.g. NEXT_PUBLIC_PAYMENTS_ENABLED=false). While the flag is off, the CTA records interest only ("join early-access list") and fires the appropriate analytics event (interest / paid_offer_accepted must NOT be treated as payment_completed or revenue). `payment_completed` may only fire when payments are enabled and a completed-payment signal exists (you can document a success-query-param handler for later, but it must be inert unless the flag is on).

Add a pricing view for each variant (a section on /ownership and /resellers and/or `/pricing` with variant query/path). Fire `pricing_viewed` when seen.

## 2. Referral share link

Each variant gets a referral share link (e.g. `/?ref=...&variant=a` or `/ownership?ref=...`). A share control copies the link and fires `referral_shared` (deduped per the analytics spec). Works without any third-party shortener.

## 3. Privacy page — /privacy

Plain-English privacy page, Australian Privacy Act aware. Cover:
- What is stored (calculator entries, optional email, anonymous id, analytics events)
- That data is stored locally by default
- Optional Supabase only if later enabled
- How to delete all data
- That resale figures are user estimates
- That calculations are GST/tax-exclusive and not tax advice
- That the small-business exemption and current AU law may apply; do not give legal advice; keep the language humble and accurate
- No unnecessary PII

Link it in the footer.

## 4. README

Write a clear README.md covering:
- What this prototype is (validation site, not a launched product)
- How to run locally (`npm install`, `npm run dev`, `npm test`, `npm run build`)
- All env vars and their defaults
- How to enable payments, Supabase, and an external analytics provider (all optional, off by default)
- How to open the dashboard
- Deploy steps, with a prominent note that **deploy requires PJ's explicit approval** and must not be done from this repo without it
- Constraints: no remotes, no spending, no public launch without approval

Include a `.env.example` with empty/placeholder values and comments. Never commit secrets.

## 5. QA polish

- Validate all forms (calculators, email registration, delete confirmation, interest signup).
- Confirm both funnels stay separate (URLs, analytics variant tags, saved items, pricing, referrals).
- Mobile-first: check obvious overflow/spacing issues for a 390px-wide phone and 1280px desktop in CSS (you don't need to take screenshots; the orchestrator will).
- Header/footer/nav for: Home, Ownership, Resellers, Privacy, and pricing entry points. Dashboard should not be prominently marketed on the public homepage; a discreet or unlinked route is fine.
- `npm test` and `npm run build` must pass.
- If any TypeScript or lint errors are easy to fix, fix them.

## When you are done

1. Tests and build pass.
2. Write `docs/run3-notes.md` listing routes, env vars, feature flags, and anything still incomplete.
3. Commit locally. Do not add a remote. Do not deploy. Do not start a long-running dev server.

## 6. Concept B fee presets (added requirement)

eBay Australia removed seller transaction fees for casual sellers on 12 May 2026 (free to sell up to A$25,000 in a rolling 12 months, domestic buyers). Do not hard-code 13.4% or any other eBay percentage.

Update the `/resellers` calculator so that:
- The fee input stays **fully editable** at all times (amount or %). Users can always type a custom fee.
- Include a clear preset/option: **"No fee (eBay casual seller / FB Marketplace local pickup")** that sets the fee to 0 (amount mode, value 0). Mention that Buyer Protection is paid by the buyer and does not reduce the seller payout, and that optional extras (e.g. Promoted Listings) may still cost money — the user should add those under other costs if they apply.
- You MAY add other sourced presets such as "eBay Pro (enter current % — do not assume 13.4%)", "Gumtree", "Facebook Marketplace (non-local / other)", and "Other / custom". Do not invent fee percentages. If a preset would need a number you cannot source here, leave the field empty for the user to enter and do not fill a default %.
- Every preset must show a visible **"Verify current fees"** note. Fees change; the tool does not fetch live marketplace rates.
- Add or update Vitest tests if you introduce new helper logic (e.g. applying a no-fee preset). Existing formula tests must still pass.

See `docs/mission-001-review.md` section 0 for the sourced fee facts.

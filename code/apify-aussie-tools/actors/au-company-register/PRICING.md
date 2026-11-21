# Monetisation settings to enter in Apify Console (Publication > Monetization)

- Pricing model: Pay per event
- Event 1: name `company-record` (must match exactly), title "Company record", description "One Australian company returned", price $0.003
- Do NOT add a price for the default dataset item event (not-found rows are free).
- Optional: actor start event left at Apify's default (or $0).
- Rationale: rivals charge $0.002 (ABN lookup) to $0.08 (nexgendata ASIC search). $0.003 is cheap enough for bulk lead lists and still earns on volume.
- Revenue math: 1,000 records = $3.00 gross. Apify keeps 20%, minus platform compute (~256MB, a few seconds per run, i.e. cents), so we net roughly $2.30-2.40.

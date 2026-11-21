---
name: Crypto ratio accumulation check
description: >-
  Use when running a scheduled or ad-hoc check on whether to convert one crypto
  holding into another (e.g. SOL into BTC) against predefined ratio, dip and fee
  triggers, alerting only when a trigger is clearly met.
---
# Crypto ratio accumulation check

Alert-only. Never place, execute or approve a trade; at most draft a conversion idea for the user to approve and place themselves. Conservative: no leverage, memecoins or frequent flipping.

## Steps
1. Read the saved baseline file named by the routine or bot (holdings, baseline prices, trigger thresholds, alert log). Only fetch what is new.
2. Fetch current prices from a free public API (e.g. CoinGecko `simple/price` for both coins in the user's fiat and USD, plus the cross rate), the target coin's 30-day fiat range, and the held/target ratio's 90-day range. Retry a failed fetch once; after two failures, note it in the file and stop.
3. Evaluate the triggers the baseline defines. Typical set:
   - Ratio trigger: held/target ratio at or below the saved threshold (e.g. its 90-day low, meaningfully below baseline).
   - Dip trigger: target coin at or near its 30-day low and at least ~10% below its 30-day high. Skip a dip already in the alert log unless it fell a further ~5%.
   - Change trigger: material change in the holding or the exchange's fees/spread/rules.
4. Optional read-only exchange check (only if the bot's routine asks and the browser session is still signed in): read the balance and buy/sell prices; never open trade confirm screens or try to sign in during a scheduled run.
5. If nothing fired: send nothing. If something fired: message the user in 3-6 lines with prices, which trigger fired, simple context (no predictions), the fee/spread cost, and optionally a small staged conversion draft (e.g. a third of the holding).
6. Append any alert and newly verified balance to the baseline file's log.

Keep account details, logins and codes out of files and messages.

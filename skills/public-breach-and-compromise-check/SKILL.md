---
name: Public breach and compromise check
description: >-
  Use this when running a recurring or one-off public-info check for signs that
  a person's or business's accounts, domains or social handles are breached,
  spoofable or impersonated, without logging into anything.
---
# Public breach and compromise check

Public information only: never log into accounts or read private inboxes. Change nothing.

## 1. Start from saved notes
- Read the notes folder named by the caller first (the watch list or checklist, plus the latest dated sweep file).
- Note the date of the last check and what it found. Only re-check items that could have changed since then, or items that are missing. Skip anything still covered.

## 2. Checks (only where something may have changed)
- **Breach lists:** fetch the free public HaveIBeenPwned list (`https://haveibeenpwned.com/api/v3/breaches`, no key needed). Keep only breaches added since the last check, and flag any that touch the watched services, the country's services, or the person's tool categories. Per-email lookups need a paid key, so say that rather than guessing.
- **Domains:** check DNS for SPF, DMARC (`_dmarc.<domain>` TXT) and DKIM (common selectors such as `google._domainkey`), plus RDAP/WHOIS for transfer lock status, registrar, expiry and DNSSEC. Note whether the site is up.
- **Social handles:** confirm the profile still looks normal (name, bio, link). Test about 10 lookalike handles (swapped l/I, 0/o, extra underscores, _official, _au), and search recent posts mentioning the brand with hacked, scam, fake or impersonation words.
- **Web mentions:** run one quick search for the domain or brand in a breach, paste or leak context.
- **News:** at most one or two relevant recent scam or security items from reputable sources (national scam alert pages, bank alerts, major security news), with links.

## 3. Rules
- Keep inputs small: use short extracts, not full pages.
- Stop and report after 2 failed attempts on any step, then move on.
- Verify anything alert-worthy against a second source or the original before reporting it.

## 4. Save and report
- Save findings to a new dated file in the notes folder, covering what changed, what was unchanged and what couldn't be checked.
- Rank findings by urgency. If something is suspicious, hand off to the security alert drafting skill. If nothing changed, return a one-line all-quiet result plus at most one open checklist reminder.

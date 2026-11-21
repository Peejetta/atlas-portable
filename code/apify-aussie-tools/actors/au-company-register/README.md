# Australian Company Lookup & New Company Registrations (ASIC + ABN)

**Look up any Australian company by ABN, ACN or name, or get a daily list of brand-new Pty Ltd companies registered with ASIC.** You get clean JSON, CSV or Excel. It uses the official ASIC Company Dataset (open data, CC BY 3.0 AU), with optional ABN Lookup enrichment. There is no scraping, no browser and no personal data.

**$3 per 1,000 companies found. Not-found and invalid numbers are free.**

## What can it do?

| Mode | You give | You get |
|---|---|---|
| `lookup` | A list of ABNs and/or ACNs (any format, spaces OK) | One record per company: legal name, former names, type, class, status, registration date, ABN, ACN |
| `search` | Company names or keywords (e.g. `solar battery`) | The best-matching companies for each search |
| `newRegistrations` | A date range (default: last 7 days), plus optional keyword / type / status filters | Every company ASIC registered in that window. Great for B2B lead lists. |

### Popular uses
- **Lead generation:** a weekly list of new companies in your niche (e.g. names containing *ELECTRICAL*, *SOLAR*, *CONSTRUCTION*, *CAFE*) to reach before your competitors do.
- **KYB / onboarding checks:** confirm a supplier's or customer's ABN/ACN, legal name and registered/deregistered status in bulk.
- **CRM cleanup:** add official names, ACNs and ABNs to thousands of company records in one run.
- **Market research:** count new company registrations by keyword or type over time.
- **AI agents and automations:** call it from Make, Zapier, n8n or the Apify API, and get structured JSON back.

## Input examples

**Lookup by ABN/ACN**
```json
{"mode": "lookup", "identifiers": ["49 004 028 077", "000 000 019", "13640855101", "123456789", "88000014675", "51824753556"]}
```

**Search by name**
```json
{"mode": "search", "companyNames": ["solar battery", "canva"], "maxResultsPerSearch": 5}
```

**New registrations (weekly lead list)**
```json
{"mode": "newRegistrations", "dateFrom": "2026-10-19", "dateTo": "2026-10-25", "companyTypes": ["APTY"], "statuses": ["REGD"], "nameKeywords": ["SOLAR", "ELECTRICAL", "PLUMBING", "BUILD", "CONSTRUCTION"], "excludeSubClasses": ["PSTC", "HUNT"], "maxResults": 50}
```

Optional settings:
- `abrGuid`: your free ABN Lookup web services GUID. It adds ABN status, GST registration date, main business state/postcode and business names.
- `maxResults`: a hard cap on companies returned.
- `minSecondsBetweenRequests`: politeness delay (default 0.5s).

## Output example

```json
{
  "query": "49 004 028 077",
  "matchedBy": "abn",
  "found": true,
  "acn": "004028077",
  "abn": "49004028077",
  "abnChecksumValid": true,
  "companyName": "BHP GROUP LIMITED",
  "formerNames": [
    "BHP BILLITON LIMITED",
    "BHP LIMITED",
    "THE BROKEN HILL PROPRIETARY COMPANY LIMITED"
  ],
  "currentNameSince": "2018-11-19",
  "type": "APUB",
  "typeLabel": "Australian public company",
  "class": "LMSH",
  "classLabel": "Limited by shares",
  "subClass": "LIST",
  "subClassLabel": "Listed public company",
  "status": "REGD",
  "statusLabel": "Registered",
  "isRegistered": true,
  "registrationDate": "1885-08-13",
  "deregistrationDate": null,
  "previousStateOfRegistration": "VIC",
  "stateRegistrationNumber": "C0000948S",
  "modifiedSinceLastReport": false,
  "abnLookupUrl": "https://abr.business.gov.au/ABN/View?abn=49004028077",
  "sourceSnapshotDate": "2026-10-26",
  "source": "ASIC Company Dataset (data.gov.au)",
  "attribution": "Contains ASIC Company Dataset data from data.gov.au, licensed under CC BY 3.0 AU.",
  "retrievedAt": "2026-10-26T21:34:21+00:00"
}
```

A number that is not a valid ABN/ACN, or is not a company, comes back free of charge, like this:
```json
{
  "query": "123456789",
  "found": false,
  "reason": "Not a valid ABN (11 digits) or ACN/ARBN (9 digits) - checksum failed.",
  "retrievedAt": "2026-10-26T21:34:21+00:00"
}
```

Real sample from a `newRegistrations` run (19–25 Oct 2026, keyword filter):

| Company | ACN | ABN | Registered |
|---|---|---|---|
| COASTAL PALMS ELECTRICAL PTY LTD | 703047705 | — | 2026-10-21 |
| CAILLOU CONSTRUCTION PTY LTD. | 703319715 | 41703319715 | 2026-10-19 |
| CRAFT ELECTRICAL WA PTY LTD | 703321546 | 94703321546 | 2026-10-19 |
| SYLVASOLAR PTY LTD | 703332941 | 16703332941 | 2026-10-19 |
| LP ELECTRICAL SOLUTIONS PTY LTD | 703336421 | 73703336421 | 2026-10-19 |

Download results as JSON, CSV, Excel, XML or HTML, or fetch them through the Apify API.

## Pricing (pay per event)

| Event | Price |
|---|---|
| `company-record`: one company returned | **$0.003** ($3 per 1,000) |
| Not-found, invalid or duplicate input | Free |

The Actor respects your **max cost per run**. It stops cleanly when the limit is reached and tells you so in the run status. A typical weekly lead list of 500 new companies costs about $1.50.

## Data source, freshness and licence
- **Source:** ASIC Company Dataset on data.gov.au, read through the official CKAN DataStore API. ASIC refreshes the dataset weekly, so data can be up to about 7 days old. Each record carries `sourceSnapshotDate`.
- **Licence:** Creative Commons Attribution 3.0 Australia. Every record includes the required attribution: *"Contains ASIC Company Dataset data from data.gov.au, licensed under CC BY 3.0 AU."* Keep it if you republish the data.
- Companies deregistered long ago may not appear. ASIC's dataset covers current companies and recent deregistrations.
- **Not included (by design):** directors, shareholders, addresses of individuals, or any other personal information. Sole traders, trusts and partnerships are not companies, so they are not in this register.
- This is not an official ASIC product. For legal certainty, confirm with ASIC Connect or ABN Lookup.

## Reliability
- Uses official APIs only, sends one request at a time with a polite delay, and declares a clear User-Agent.
- Automatic retries with exponential backoff (honours `Retry-After`) for timeouts, 429 and 5xx errors.
- Finds the newest monthly ASIC resource automatically, so it keeps working when data.gov.au rotates files.
- Clear error messages for bad input (e.g. date ranges over 92 days, a wrong GUID).

## FAQ
**Is this legal?** Yes. The data is published by the Australian Government as open data under CC BY 3.0 AU, and ASIC recommends using the data.gov.au API to access it.

**Why is the ABN empty for some new companies?** Many new companies register for an ABN days or weeks after ASIC registration. ASIC shows `0` for these, which we return as `null`.

**Can I schedule it?** Yes. Use Apify Schedules (e.g. every Wednesday, after ASIC's Tuesday refresh) with `newRegistrations` and get the results by email, Slack, Google Sheets or webhook.

**Found a bug or need a field?** Open an issue on the Issues tab. We usually respond within a week.

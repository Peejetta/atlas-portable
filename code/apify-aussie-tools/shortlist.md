# Aussie Data Tools: ranked shortlist of 10 Apify Actor ideas
Researched 27 Oct 2026 (AEST). User counts come from the public Apify Store API: users in the last 30 days / all-time users.

**Big caveat:** most Australian public-data Actors on Apify have only 1-20 monthly users. The busy AU Actors scrape sites whose terms ban scraping (SEEK 294/30d, Coles 267/30d, ALDI 264/30d, Yellow Pages 57/30d), and we excluded those. So expect small, slow revenue per Actor. The plan only works if we build many small, cheap, reliable tools.

| # | Idea | Outputs | Buyers | Closest Actors (30d/total users, price) | Source & terms status | PPE price | Risk |
|---|---|---|---|---|---|---|---|
| 1 | **AU Company Lookup & New Registrations** (BUILT) | ABN/ACN lookup, name search, weekly new-company lists | B2B sales, accountants, KYB/onboarding, CRM cleanup | openactor/business-entity-search 17/141 ($0.002, 33/130 runs failed); nexgendata/australia-asic-company-search 5/18 ($0.08); scrapeworks ASIC ACN 2/14 ($0.02); foxlabs/australia-company-data 2/5; inovaflow new-business-registrations 2/2 ($0.02); jpopendata/au-asic-companies 1/2 | ASIC Company Dataset, data.gov.au CKAN API, CC BY 3.0 AU. ASIC recommends the API. No personal data. | $0.003/company | Low |
| 2 | ABN Bulk Verifier | ABN status, GST, entity type, business names | Accounts payable, e-commerce, fintech | ryanclinton/australia-abn-lookup 1/47 ($0.002) | ABR ABN Lookup web services (free GUID). Resale/commercial-use clause of the GUID agreement not yet verified. Must drop or redact sole-trader (individual) names. | $0.004 | Low-Med |
| 3 | ACNC Charity Register + new charities | Charity details, size, purposes, new registrations | Fundraising, grant consultants, CSR teams | ~2 users each | ACNC register on data.gov.au, CC BY. Exclude responsible-person names. | $0.003 | Low |
| 4 | AusTender contract notices (OCDS API) | Contracts awarded: agency, supplier, value, category | Gov sales teams, bid writers | ~15 rivals incl. he_work/au-gov-tenders-scraper 8/28 | api.tenders.gov.au official OCDS API. The HTML site blocked our box (CloudFront 403), so rivals' scrapers may be fragile. | $0.005 | Med |
| 5 | NSW development applications | DA address, type, value, status, dates | Builders, trades, suppliers | few/none AU-specific | NSW Planning Portal API. Must exclude applicant/owner names. Terms to verify. | $0.005 | Med |
| 6 | Fuel prices (WA FuelWatch + NSW FuelCheck) | Station prices by fuel type, history | Fleet managers, apps, analysts | low | FuelWatch RSS is public. FuelCheck API needs a key. Terms unverified. | $0.002 | Med |
| 7 | ASIC licensee registers (companies only) | AFS/credit licensees, status | Compliance, fintech partnerships | very few | data.gov.au, CC BY. Drop the individual registers (FAR, auditors, liquidators). | $0.003 | Low-Med |
| 8 | IP Australia trademarks | Marks, owner (company), class, status | Brand/IP lawyers, startups | nexgendata/uspto-trademark-search (incl. AU) 8/50 ($0.05) | Official IP Australia API (needs registration). robots.txt only allows the quick-search pages, so API only. Filter out individual owners. | $0.01 | Med |
| 9 | GrantConnect grant awards | Grants awarded: agency, recipient org, value | Grant consultants, NFPs | few | grants.gov.au blocked our box (403). Terms unverified. Recipient individuals must be removed. | $0.005 | Med-High |
| 10 | AEMO NEM electricity price & demand | 5-min prices/demand by region | Energy traders, solar/battery analysts | few | nemweb public CSVs. Licence/copyright terms unverified. | $0.002 per interval-batch | Low-Med |

**Excluded:** SEEK, realestate.com.au, Domain, Yellow Pages, Coles/Woolworths/ALDI (terms ban scraping); BOM (copyright, commercial licence, robots.txt); ASX announcements (terms likely restrict; unverified); AHPRA, lawyer, builder (QBCC) and other individual-licensee registers (personal information, Privacy Act).

Research files: research/store_au_actors.tsv (213 AU-related Actors sorted by 30-day users), research/store*.json, research/robots_*.txt, research/asic_help.pdf.

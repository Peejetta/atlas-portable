# ThatAIBloke sales funnel plan

Prepared 16 October 2026 (AEST). Prices are placeholders [PJ to confirm]. Tool pricing checked on official sites on 16 Oct 2026; plans change, so re-check at sign-up.

## 1. The funnel map

```
X @ThatAIBloke / LinkedIn / YouTube Shorts (free content, build-in-public)
        │  bio link → thataibloke.com/links
        ▼
Lead magnet: /free-prompts.html  ("10 AI prompts every tradie should steal" PDF)
        │  Netlify Form "newsletter" → thanks page with PDF download
        │  subscriber copied into beehiiv (or Kit)
        ▼
Email nurture: 5-email welcome sequence (email-nurture.md), then weekly tips email
        │  every email has one soft CTA to the intake form
        ▼
Intake form: thataibloke.com/#intake  (Netlify Form "intake", qualifies the lead)
        │  thanks page → Cal.com 20-min video call link
        ▼
20-min video call (Google Meet via Cal.com) → PJ sends written scope + fixed price
        │  Stripe Payment Link, paid up front
        ▼
Build remotely (client owns all accounts) → recorded handover video + written guide
        │  14 days of fixes included
        ▼
Care Plan offer (monthly) + review / referral ask at day 14
        │  referral: [reward, PJ to confirm], de-identified case study (with permission) becomes X/LinkedIn content
        └──────────────► back to the top
```

Direct path: hot leads from X or LinkedIn DMs skip the magnet and go straight to /#intake or /links.

### What to measure (weekly)
Profile visits to link clicks, magnet sign-ups, intake forms, calls booked, calls to paid, paid to referral. Netlify Forms counts submissions; beehiiv/Kit counts subscribers; Cal.com counts bookings.

## 2. Recommended tools (verified 16 Oct 2026)

| Job | Tool | Plan | Cost | Notes |
|---|---|---|---|---|
| Website hosting + forms | Netlify | Free | US$0 forever, 300 credits/month | Custom domain + SSL included. Production deploys cost 15 credits each, bandwidth 20 credits/GB, so ~20 deploys a month fits. Personal plan US$9/mo if needed. Netlify Forms is built in; check form submission limits in the dashboard. (netlify.com/pricing) |
| Booking | Cal.com | Free | US$0 forever, 1 user | Unlimited event types, Google Meet, booking questions, Stripe payments, redirect on booking. Teams US$12/user/mo (yearly) not needed. (cal.com/pricing) |
| Newsletter | beehiiv | Free | US$0, up to 2,500 subscribers, unlimited sends | Free has a welcome email but **no automations** (multi-email sequences need Lite, US$49/mo yearly or US$59 monthly). Custom domain is Lite only. (beehiiv.com/pricing) |
| Newsletter alt. | Kit (ConvertKit) | Newsletter (free) | Check kit.com/pricing at sign-up | Kit's pricing page didn't show free-tier limits when checked. Kit has historically included a free plan, but confirm whether automated sequences are included before choosing. |
| Payments | Stripe Payment Links | Standard | 1.65% + A$0.30 domestic cards, 3.5% + A$0.30 international, fees incl. GST; no monthly fee; dispute fee A$25 | Payment Links included at no extra charge. Needs ABN + bank account + ID. (stripe.com/au/pricing) |
| Forms alt. | Tally | Free | €0, unlimited forms and submissions (fair use) | Only needed if you want conditional logic or payment-in-form. Pro €20/mo. (tally.so/pricing) |
| Email | Google Workspace Business Starter | Existing | about A$12/mo (PJ's figure) | pj@thataibloke.com |

**My pick to start:** Netlify Free + Cal.com Free + Stripe + beehiiv Free. Total fixed cost: A$0 on top of Workspace. Because beehiiv Free can't run a 5-email sequence, either (a) send email 1 as the beehiiv welcome email and send emails 2 to 5 as scheduled weekly posts for the first month, or (b) upgrade to Lite once the list is worth it, or (c) test Kit's free plan if it includes sequences. Netlify Forms to beehiiv is a manual CSV import at first (weekly); automate later with Zapier/Make or a beehiiv embed form if preferred.

## 3. DNS records at Crazy Domains

Checked 16 Oct 2026: thataibloke.com has MX `1 smtp.google.com` only. **No SPF TXT record is live yet**, so add it now.

Keep / add:

| Type | Host | Value | TTL | Status |
|---|---|---|---|---|
| MX | @ | smtp.google.com (priority 1) | default | Keep, already live |
| TXT | @ | `v=spf1 include:_spf.google.com ~all` | default | **Add (missing)** |
| A | @ | `75.2.60.5` | 3600 | Add (Netlify load balancer; Crazy Domains doesn't support ALIAS/ANAME, so use the A record fallback) |
| CNAME | www | `<your-site-name>.netlify.app` | 3600 | Add, using the exact name Netlify gives you |

Rules: delete any existing A record on @ or www that points to Crazy Domains parking first. Don't touch the MX. Only one SPF record allowed; if one exists, edit it. Later, beehiiv/Stripe/Google may ask for extra TXT or CNAME records for verification or DKIM; add those alongside, they don't clash. Recommended extra: Google Workspace DKIM (Admin console > Apps > Gmail > Authenticate email, gives a TXT at `google._domainkey`) and a DMARC TXT at `_dmarc` with `v=DMARC1; p=none; rua=mailto:pj@thataibloke.com`.

In Netlify: Domain management > add `www.thataibloke.com` as primary (Netlify adds the apex automatically and redirects it). SSL is issued automatically once DNS resolves (up to 24h).

## 4. PJ's to-do list (needs your identity, I can't do these)

1. **ABN**: apply free at abr.gov.au if you don't have one (needed for Stripe and the site footer).
2. **Netlify**: sign up (GitHub or email), then drag-and-drop the `site` folder into Netlify Drop / "Deploy manually". Note the `.netlify.app` name. In Site settings > Forms, turn on form detection and add email notifications to pj@thataibloke.com for both forms.
3. **Crazy Domains DNS**: add the 4 records above (SPF, A, www CNAME; MX stays).
4. **Cal.com**: sign up with pj@thataibloke.com, connect Google Calendar, create a 20-min event "Free AI admin chat" with Google Meet, booking questions (business name, trade), minimum notice 12h, buffer 10 min. Send me the link and I'll swap it into thanks.html and links.html.
5. **Stripe**: sign up with ABN, bank account and ID. Create one Payment Link per package once you confirm prices. Decide on GST (only required at A$75k turnover).
6. **beehiiv** (or Kit): sign up, create the publication "That AI Bloke", set the welcome email to email 1, and send me the login-free steps you want automated.
7. **LinkedIn**: create/refresh your personal profile using linkedin-profile.md (needs your phone/ID verification).
8. **Confirm**: package prices, founding-client offer, 1 to 2 true lines about your background for the About section, and whether you'll register for GST.
9. **Insurance**: get quotes for professional indemnity and public liability before the first paid job.
10. **Privacy policy**: have someone qualified glance over privacy.html; it's a starter, not legal advice.

## 5. What's ready in /workspace/funnel
- `site/` deploy-ready static site: index (landing + intake form), free-prompts (magnet signup), thanks (PDF download + booking link), links (X bio), privacy, `downloads/10-ai-prompts-for-tradies.pdf`, `netlify.toml`, `_redirects`.
- Placeholders to replace: `PJ-CALCOM-USERNAME`, `PJ-LINKEDIN-HANDLE`, `[PJ to confirm]` prices, ABN, About lines, newsletter tool in privacy policy.

## 25 Oct 2026: /quick-fixes page deployed
- Source of truth for the live site: /workspace/funnel/site (matches live by sha1). Older copies in thataibloke/website/site-staging are stale.
- Deploy: `cd /workspace/funnel/site && netlify deploy --prod --dir . --site f6ae3fdb-6aa4-4f7e-adc6-bbb3b423244e --json </dev/null` (uses NETLIFY_AUTH_TOKEN env; `env -u NETLIFY_AUTH_TOKEN` fails with "Project not found").
- Added quick-fixes.html, nav link on index.html, /quick-fixes redirect. Backup: /workspace/tmp/site-backup-20261025-pre-quickfixes. Deploy id 6add54bf0110c67cf91ea3dd.
- 25 Oct 11:30am: "Quick fixes" nav link added site-wide (links.html has no nav), thanks.html reworded for quick fixes + sessions. Deploy 6add5b69de8e246d1b3c52fd. Backup: /workspace/tmp/site-backup-20261025-pre-navthanks.

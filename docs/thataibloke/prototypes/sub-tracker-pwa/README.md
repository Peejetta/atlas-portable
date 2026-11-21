# ADHD Tax Tracker PWA (private prototype)

19 November 2026, Australia/Brisbane. Private. Not live. Nothing here should be deployed, posted or indexed until PJ says yes.

This is the installable version of `/workspace/thataibloke/prototypes/sub-tracker/`. Same product: Aussie subscription presets, yearly totals, cancel-by dates, and a list that stays on the device. The additions are a web app manifest, icons, a service worker for offline use, Add to Home Screen support, and in-browser reminders where the platform allows them. The `.ics` calendar export is still the reliable reminder, especially on iPhone.

## What's in this folder

- `index.html`, `styles.css`, `app.js`, `core.js`: the app. Data is stored in `localStorage` only (`tab-adhd-tax-v1`). A small reminder snapshot is also written into Cache Storage on the device so the service worker can check cancel-by dates. Nothing is uploaded.
- `manifest.webmanifest` and `icons/`: name, theme colour, 192 and 512 icons (any and maskable), plus an Apple touch icon.
- `sw.js`: precaches the app shell and serves it offline. It does not phone home.
- `serve.py`: local static server with the correct manifest MIME type. Local only.
- `tests/`: unit tests for the core helpers, plus a Playwright pass for installability, offline reload, sample totals, custom add, `.ics` download, and viewport screenshots.

## How to run it locally

From this folder:

```bash
python3 serve.py 8765
```

Then open `http://127.0.0.1:8765/` in a desktop browser. To rerun checks:

```bash
bash tests/run.sh
```

A localhost URL is enough for desktop testing. A real phone cannot use `127.0.0.1` on the computer, and Add to Home Screen on a phone needs HTTPS (localhost is the exception, and that only works on the same device).

## How PJ can try it on his phone, privately

Do not publish this to the live site, and do not run a deploy until PJ says yes. `noindex,nofollow` is already on the page.

The practical private option is a **Netlify draft or preview deploy** of this folder only, or of a release that contains this folder at a path such as `/adhd-tax/` and is not linked from the live homepage, Shed, or sitemap. That gives PJ an HTTPS URL he can open on his phone. After it is up, he can:

1. Open the preview URL on his phone. On iPhone, use Safari, not Chrome or an in-app browser.
2. Android / Chrome: if an Install or Add to Home Screen button appears, use it. If the in-page button is visible, that is the same prompt.
3. iPhone / iPad: tap Share, then Add to Home Screen, then Add.
4. Open it from the home screen, load a sample list or add a couple of his own subs, and try "Download cancel-by reminders (.ics)" into the Calendar app.
5. If he wants to try in-app reminders, tap "Turn on in-app reminders" and allow notifications. On iPhone this is limited (see below). The calendar file is the one that will actually fire if he never opens the app.

**Catch, and it matters:** the list is stored on that exact origin. A preview URL such as `https://<deploy-id>--thataibloke.netlify.app` is a different origin from `thataibloke.com`. If we later publish the same app on the main domain, the home-screen icon and the saved list will not carry across. He should use "Export JSON backup" before any later move. If the preview URL itself changes, the install and the data are tied to the old URL.

Other private options, all still needing his OK before anyone does them: a password-protected preview, or a Netlify Draft deploy that is not listed. Do not add it to the Shed, sitemap or socials for a first try.

This file is only a note. No deploy has been run.

## What in-app reminders can and cannot do

- When the app is open, and notification permission has been granted, it can ping if a cancel-by date is today, overdue, or tomorrow.
- On some Android Chrome installs, Periodic Background Sync may also check about twice a day. It is not guaranteed.
- iPhone does not give web apps reliable scheduled local notifications. Web Push on an installed iOS PWA would need a push server, which would take a reminder list off the device. That is out of scope here.
- The `.ics` file is the reliable fallback on every platform, and it is the one to recommend on iPhone.

## What a later App Store / Google Play build would need

Only go native if people actually use the PWA, and only after PJ says yes. The main reason to do it is reminders that fire on a set day even if the app is closed, which phones already give to native apps.

Rough requirements, checked 19 Nov 2026:

- **Apple:** enrol in the [Apple Developer Program](https://developer.apple.com/help/account/membership/program-enrollment/). The annual fee is 99 USD, or the local-currency equivalent where Apple offers it, plus tax if it applies. Organization enrolment can need a D-U-N-S number and identity checks. PJ would upload any ID himself. TestFlight is included and is the sensible private beta before a store listing.
- **Google:** a [Play Console](https://support.google.com/googleplay/android-developer/answer/6112435) developer account. Official help still lists a US$25 one-time registration fee, not an annual fee. Identity checks can apply, and personal accounts can have a closed-testing step before production. Again, PJ uploads any ID himself.
- **Build path:** wrap this same web app with something like Capacitor, or rebuild the screens in a small native project. The store reason is local scheduled notifications (and maybe a widget), not a new feature set. Keep data on the device. Do not add a bank login or an account unless there is a clear later reason.
- **Store work, not just the binary:** privacy policy, a plain-English "data stays on the device" statement, App Store nutrition labels / Play Data safety, screenshots, a support URL, and an age rating. Do not present this as medical treatment or financial advice. "ADHD tax" stays community slang, with the same disclaimer as the web page.
- **Names and listings:** do not copy another app's name, icon or screenshots. Substat, TrialBell, CancelProof, Funance and others already sit in this category, as noted in `/workspace/thataibloke/proposals/subscription-apps-plan-2026-11-19.md`.
- **Cost beyond the store fees:** a developer Mac (or a cloud Mac) for iOS builds, plus review time. There is no need to spend this until the PWA has been tried.

Suggested order: PJ tries the PWA on his phone from a private preview, we fix anything that niggles, then decide whether a store listing is worth the fees.

## Tests and screenshots

- Unit tests: `node tests/core.test.js`
- Browser and PWA checks, plus screenshots: `python3 tests/e2e.py`
- Screenshots are 390x844 viewports, not full-page strips, in `screenshots/`.

## Test results, 19 Nov 2026, Australia/Brisbane

- Unit tests: 15 passed, 0 failed (`node tests/core.test.js`).
- Browser checks: service worker registered and controlling the page, offline reload still showed the app, sample totals were A$129.97 / A$1,559.64 / A$335.88, a custom add worked, and the `.ics` download was a valid calendar file.
- Chrome installability (CDP): the only error in the headless run was `in-incognito`, which is expected in that test browser. No manifest or service-worker blocker.
- Lighthouse 12.8.2 no longer has a PWA category. Accessibility scored 0.92. For installability we also ran Lighthouse 11.7.1: PWA category score 1. Audits that passed (score 1): `installable-manifest`, `splash-screen`, `themed-omnibox`, `content-width`, `viewport`, `maskable-icon`.
- Screenshots are 390x844 CSS pixels at 2x (780x1688), viewport only, not full-page strips.

Nothing was deployed.

# REA (Reverse Engineer Anything) — video and brand-fit notes

18 Nov 2026, morning, Australia/Brisbane (UTC+10). For PJ Adami / That AI Bloke. Research only: nothing was built or published.

## Video

- Title: People Are Using AI to Hack Everything They Own
- Channel: Slop Architect ([[X-HANDLE-REDACTED]](https://www.youtube.com/[X-HANDLE-REDACTED]))
- URL: https://youtu.be/YtBrjCXQUkg (id `YtBrjCXQUkg`)
- Published: 26 Oct 2026 (third-party mirrors; one copy lists 25 Oct, likely a timezone split)
- Length: about 15 minutes 46 seconds (third-party summaries)
- Views: about 821,000 on one 26 Oct mirror. Treat as approximate; not checked against YouTube's official API.

The video is a tour of a viral GitHub project called **REA (Reverse Engineer Anything)** and a wave of people pointing AI coding agents at smart TVs, photo frames, printers, air fryers and similar devices they already own. It covers why people want to do this (forced ads, dead companion apps, vendor lock-in), examples of custom dashboards and replacement drivers, privacy findings inside a Samsung TV, pushback from AI companies, fake malware copies of the repo, bricked devices, and a short "is this legal?" section. The creator argues companies should document official APIs instead of locking devices down harder.

This note is based on public metadata and a spoken-text extract, not a watched viewing.

## How the video was sourced (and gaps)

TubeAlfred was tried first (`youtube_url_resolve`, `youtube_video_get`, `youtube_video_transcript`) but did not run: the connected account had 0 credits. That is a credit gap, not a missing-captions result.

Fallbacks used:

- YouTube oEmbed for the official title and channel name
- The public YouTube watch page, which returned a continuous spoken-text extract (no timestamps)
- Third-party mirrors for the chapter list, publish date, approximate views and duration
- GitHub API, the official README, DISCLAIMER.md, npm, and [rea.tools](https://rea.tools/) for the tool itself

Gap: there is no official TubeAlfred transcript and no timestamped caption track in this file. The spoken-text extract matches the video's chapter list and several independent summaries, so the identification is confident. Channel subscriber counts from third-party trackers (about 16,600 in early November) were not verified against YouTube's API.

## The tool (verified)

- Name: **REA — Reverse Engineer Anything**
- Repo: [https://github.com/morluto/rea](https://github.com/morluto/rea) — confirmed live via the GitHub API on 18 Nov 2026
- Official site: [https://rea.tools](https://rea.tools/)
- npm package: [rea-agents](https://www.npmjs.com/package/rea-agents) v6.9.0 (MIT; about 376,000 weekly downloads at the time of the check)
- Owner: GitHub user `morluto`. The video says there is no public real name or company; this note does not try to identify the author further.
- Description (from the API): "Reverse engineer anything with agents, from app behavior down to native binaries."
- Stars: **466,215**. Forks: 114,080. Open issues: 1,538. Repo watchers: 1,753.
- Licence: **MIT**, Copyright (c) 2026 morluto. The badge and LICENSE file both say MIT.
- Created: 14 Apr 2026, 10:51am Australia/Brisbane
- Last GitHub push: 18 Nov 2026, 9:08am Australia/Brisbane (same morning as this check). Repo is active, not archived.
- Latest tagged release: `rea-agents` v6.9.0, published 12 Nov 2026, 6:59pm Australia/Brisbane
- Main language: TypeScript (by far the largest language in the repo), plus JavaScript, some Python, and many smaller supporting languages
- Topics include MCP, CLI, Node.js, security, Android, and several coding-agent names

The video said REA went from under 10,000 stars to nearly 400,000 in about three weeks in October. The current API figure is higher than that October claim, which is consistent with continued growth. Use the verified 466,215 figure, not the video's older number.

The official README warns people to install only from `morluto/rea`, rea.tools, or the `rea-agents` npm package. A similar repo name or copied README does not mean a download is official. The video also warns that malware-laden fakes appeared quickly.

## What it does, in plain English

REA is a toolkit that plugs into an AI coding agent (or can be run from the terminal). You point the agent at a program, app or website and ask how a feature works. REA inspects the program itself — not the original source, which the user may not have — and hands the agent evidence such as functions, scripts, network observations or decompiled output. The agent then explains the behaviour or tries to rebuild a version.

It is not a single small script. It is a large local MCP server and CLI. Setup is typically `npx rea-agents@latest setup`. Analysis is designed to run on the user's machine. For deep inspection of native programs (the compiled code inside many desktop apps and devices) it can hook into existing professional tools such as Ghidra, Hopper, IDA or Kuna. Simpler jobs, such as reading a JavaScript/Electron app or a .NET assembly, can work without those. The project's own docs also cover websites, Android APKs, firmware images, packet captures and more.

The project's disclaimer says it is for lawful research, education, interoperability, software preservation, and analysis of software you own or are authorised to examine. It says it will not help with circumventing DRM or licence checks, copying proprietary software, bypassing access controls on systems you are not authorised to test, or evading AI-provider safety rules.

## Licence: can we fork or adapt it?

MIT allows copying, modifying, distributing and selling REA's own code, including commercially, if the copyright and permission notice is kept. That is a software-licence green light for the REA code itself.

It is not a green light to reverse engineer other companies' apps, firmware or hidden APIs, or to ship a "That AI Bloke" product that does that. MIT does not grant rights in the software you point REA at. Third-party engines such as Hopper, IDA Pro and JEB keep their own paid licences; REA does not include those, and IDA-class tools alone can cost far more than A$500. The disclaimer is explicit: cracked tools and licence bypasses are not authorised.

## Legal and terms-of-service risks (explicit)

This is a risk flag, not legal advice.

A lookalike tool, or a That AI Bloke service that uses REA (or a fork) to inspect other companies' apps, device firmware, or unofficial APIs, carries real legal and brand risk:

- The targets are other companies' products. Even "I bought the TV / I have the app on my phone" does not automatically make every inspection, traffic intercept, or rebuild lawful.
- In Australia, the Copyright Act includes rules against circumventing technological protection measures. Vendor contracts and app store terms often ban reverse engineering, decompiling, and intercepting traffic. Unauthorised access to a system or network can also engage computer-offence laws. The US has a similar (not identical) overlay, which the video itself flags.
- Rebuilding a feature "without the source code" can still infringe copyright or trade marks, and can breach the original app's terms, even if you do not paste their code.
- Intercepting device-to-app traffic (the "private language" the video describes) can also create privacy problems if other people's data is on the same network or account.
- Practical harm is already showing up in the video and in REA's own warnings: fake repos with malware, bricked TVs, software updates that undo the work, and at least one report of an OpenAI account being closed after reverse-engineering posts. Shipping or recommending this under the brand would put PJ, not just the end user, near that liability.

**Recommendation: do not fork REA, do not rebrand it, and do not sell or publish a That AI Bloke reverse-engineering tool or "we'll take apart their app" service.**

The interesting part of the video for the brand is the customer pain, not the hacking method: junk companion apps, lock-in, dead drivers, and companies that will not document a normal API.

## Does a similar tool fit That AI Bloke?

That AI Bloke sells simple AI setups to Aussie tradies and small businesses, and posts AI explainers on X. PJ is a beginner in Python and wants start costs under A$500. A professional reverse-engineering MCP (huge TypeScript codebase, optional paid decompilers, dual-use legal risk) does not fit that brand, skill level, budget, or audience.

Two concrete options do fit. Neither is a REA clone.

### Option 1 (recommended first): content, not a product

A short X thread or talking-head video: "This AI tool just hit 466,000 GitHub stars. Here's what it actually is, and why small business owners should care about lock-in." Stay at explainer level. Cover: official APIs beat locked apps; beware fake GitHub copies; do not jailbreak work devices; ask vendors for documentation and export. Hand the source, headline and angle to The Content Machine for a caption, then wait for PJ's approval before anything goes up.

- Effort: about 1–2 hours of drafting. No new coding.
- Cost: A$0 beyond tools already in use.
- Why this first: the video is timely, the star count is a hook, and it can send people to That AI Bloke without taking on RE legal risk.
- Guardrail: no how-to for bypassing locks, intercepting traffic, or copying another company's app.

### Option 2: a free lead-magnet web tool in the same spirit, using official docs only

A simple "Do you actually own your software?" checker for Aussie tradies and small businesses. The user ticks or types the tools they already use (for example Xero, Fergus, ServiceM8, simPRO, JobWatch, Deputy, a booking app, their phone system). The site returns a plain-English card for each one: is there an official API or export, an official Zapier/Make/n8n connector, and what happens if the vendor changes the app or shuts the door. End with a "want help connecting the official ones?" lead form.

- Stack: a small website (static pages or a simple Next.js/Cloudflare/Vercel site) plus a spreadsheet or JSON file built only from public vendor documentation. Optional email capture with a form PJ already uses. Heavy lifting can go through ChatGPT Plus or a cloud coding agent; PJ reviews the copy and the source list.
- Effort: roughly 1–3 days for a first useful version covering 15–25 common Aussie tradie/SMB tools, not a full directory.
- Cost: well under A$500. Hosting can be free on a plan PJ already has, or a cheap domain if he wants a clean URL. No paid decompiler, no GPU, no always-on analysis server.
- Why it fits: it keeps the "don't get stuck with a junk app" promise, and it feeds the existing missed-call / after-hours / automation offer. It does not inspect hidden endpoints or decompile anything.
- Guardrail: official, publicly documented integrations only. If a vendor has no public API, the answer is "no official API found — ask the vendor," not "let's reverse it."

A paid micro-tool in this space is not the first move. Charge later for the setup service (connecting official tools with n8n or similar), which is already the brand's path to money.

## Effort and cost if someone tried to clone REA anyway

This is listed only to show why it is a poor start, not as a build plan.

REA is a large, actively maintained TypeScript MCP project, not a weekend Python script. Deep native analysis may need Ghidra (free) or commercial tools that can blow the A$500 cap on their own. Hosting a public "upload an app and we'll take it apart" service would add server cost and a much sharper legal problem. For a beginner, even a thin fork would be weeks of expert work and still would not be something That AI Bloke should put its name on.

## Sources

- YouTube oEmbed and the public watch page for https://www.youtube.com/watch?v=YtBrjCXQUkg
- GitHub API: https://api.github.com/repos/morluto/rea (stars, licence, dates, language) on 18 Nov 2026, morning Australia/Brisbane
- https://github.com/morluto/rea, https://raw.githubusercontent.com/morluto/rea/main/README.md, https://raw.githubusercontent.com/morluto/rea/main/DISCLAIMER.md
- Latest release: https://github.com/morluto/rea/releases/tag/rea-agents-6.9.0
- https://rea.tools/ and https://www.npmjs.com/package/rea-agents
- Third-party video mirrors used only for date, chapters, duration and approximate views

## Bottom line

The video is about **REA (Reverse Engineer Anything)** at [https://github.com/morluto/rea](https://github.com/morluto/rea): a real, MIT-licensed, actively updated AI-agent toolkit with 466,215 stars. It helps an agent inspect how software works without the original source. That is not a product That AI Bloke should copy. The useful follow-up is a careful explainer post (Option 1) and, if PJ wants a tool, an official-API lock-in checker that feeds the existing small-business setup offer (Option 2). Both stay under A$500. Neither requires forking REA.

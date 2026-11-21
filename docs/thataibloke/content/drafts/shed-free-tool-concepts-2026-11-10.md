# Three free creative tool concepts for The Shed
Drafted 10 November 2026, AEST. Concepts only. No build, no paid API, no accounts, no publish.

All three are meant for regular people, run in the browser, keep work on the device, and do more than wrap a prompt. Each should be labelled a prototype until it's been tried for real.

## 1. Invite Card Maker
A small studio for a birthday, barbecue, catch-up or casual party invite.

**Visitor enters:** event name; host name; date and time; place (as little as a suburb is fine); optional RSVP line; tone (simple, warm, or a bit cheeky); and, optionally, one photo from their device.

**Visitor receives:** three card layouts they can flip through, a matching plain-text invite for a group chat, and a PNG or SVG download. The photo, if used, is drawn onto the card in the browser and is not uploaded to a server.

**Why it's more than a prompt box:** the value is the layout, type, print-safe margins, and a file they can actually send or print. Wording can be typed by the visitor or lightly tidied with a local phrase list; no model call is required.

**Privacy and cost:** all client-side. No account. No API spend. Static page plus in-browser canvas/SVG.

## 2. Caption Kitchen
A workbench for Instagram, TikTok, Facebook or YouTube Shorts captions.

**Visitor enters:** what the clip or photo is (one or two sentences); who it's for; platform; tone; any words they want in or out; and whether they need a first-comment line.

**Visitor receives:** five caption options, each with a live character count for that platform, sensible line breaks, a hook line marked, an optional first-comment line, and a "read this out loud" timing hint. One click copies a finished option.

**Why it's more than a prompt box:** platform length rules, line-breaking, hook placement and a local phrase/structure library do the work. It should not send the visitor's text to an AI API.

**Privacy and cost:** client-side only. No account. No API spend. A small local word list can live in the page.

## 3. Three-panel comic maker
A playful way to turn a small story into a shareable comic strip.

**Visitor enters:** a title; one to three short captions (a setup, a beat, a payoff); a panel style (simple doodle frames, polaroid, or bold poster); and, optionally, a photo per panel from their device.

**Visitor receives:** a three-panel comic on one image, plus a square and a tall version, downloaded as PNG. Photos never leave the browser. If they skip photos, the tool uses simple drawn characters and speech bubbles.

**Why it's more than a prompt box:** composition, speech-bubble layout, aspect ratios and a downloadable image are the product. It is not an AI image generator.

**Privacy and cost:** client-side canvas only. No uploads, no account, no API spend.

## Build notes (for later)
- Ship one well rather than all three at once. Invite Card Maker is the clearest first build: obvious input and output, useful, easy to explain on a Start Here lesson.
- No server-side models, no keys, no spend. If a later paid version ever used an API, that would be a separate, approved project.
- Each tool page needs a short privacy line: "This runs in your browser. We don't get your photos or text."
- Don't reuse the old missed-call calculator or tradie text-back builder in this set.

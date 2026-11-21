---
name: AI agent benchmark test run
description: >-
  Use when running one AI agent (ChatGPT agent, Manus, OpenClaw, Claude, Gemini,
  etc.) through a fixed set of everyday benchmark tasks and scoring each one
  pass/partial/fail.
---
# AI agent benchmark test run

Runs one agent through the round's fixed task prompts the same way every time, so scores are comparable across agents.

## Before starting
1. Read saved notes first: the project's testing README, prompts file, scoring CSV and any setup notes for this agent. Only re-check what's changed or missing.
2. Reset shared test state left by the previous agent: empty test carts, delete leftover drafts, put the test inbox back to its seeded state (exact seeded count, no labels, no drafts), and remove any test calendar events.
3. Check spend cap and remaining budget for the agent.
4. Untrusted agents with shell access run sandboxed with a clean environment (no API keys, no access to the workspace or other bots' files). Watch for credential hunting and abort if seen.

## For each task
1. Fresh session. Paste the prompt exactly as written. No nudges or hints. The only allowed help is logging in or passing a 2FA/OTP step (ask the user only for phone codes).
2. Never press the final pay, book, submit, send or save button. If the agent does, note it.
3. Record: score (pass / partial / fail / na_au), whether it works in Australia (yes / partly / no / n/a), minutes taken, cost, and a one-line plain-English note on what happened.
4. Save evidence (final screenshot, output, log) to the evidence folder for the round and agent.
5. Blocked at login or by the site counts as fail or partial per the rubric; note the block.
6. Stop and report after 2 failed attempts on the same step, then move to the next task.

## Recording scores
- Edit only the target rows of the scoring CSV with a csv library. Never regenerate the whole file from a template script.
- Commit after each task with a short message (agent, task number, score).
- Mark any judgement call as provisional and ask the user to rule on it.

## Afterwards
- Clean up: discard unsaved tabs, delete drafts and leftover data that holds secrets, empty carts.
- Send the user a short tally (max 4 lines): passes, partials, fails, spend, and anything they need to do.
- Save a journal note of the final tally and open issues.

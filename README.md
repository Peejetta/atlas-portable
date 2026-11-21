# ATLAS portable repo (private)
Portable copy of PJ's Grok Bot workflows so they can be rebuilt without Grok Bot. Local only until PJ approves a destination.
- skills/      20 workflow skills (markdown prompts)
- agents/      14 bot profiles (name, description)
- schedules/   routines.yaml (names, cadence; prompts must be exported by PJ)
- docs/        business docs, research, playbooks, drafts (text only)
- code/        small code projects (no node_modules, no secrets)
- runner/      placeholder for the ATLAS runner (see docs/ATLAS-MVP-SPEC.md)
Rules: no credentials, tokens, cookies, customer/client/lead data, or private messages. See docs/PORTABILITY.md and docs/EXCLUDED.md.
Secret scan: gitleaks 8.30.1 + regex sweep for emails, phones, profile URLs, keys before every commit.

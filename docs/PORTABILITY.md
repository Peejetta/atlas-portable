# Portable vs Grok Bot-proprietary

| Asset | Where it lives | Portable? | In this repo |
|---|---|---|---|
| 20 user workflow skills (SKILL.md) | ~/agent-data/workflows | Yes (plain markdown prompts) | skills/ |
| Bot name + description (instructions) | agents/*/profile.json | Yes (description only; no separate system prompt is readable) | agents/ (ABN and crypto holding redacted) |
| Business docs, playbooks, research, drafts | /workspace | Yes (text only) | docs/ |
| Small code (didtheagentdoit src/scripts, apify tools, md2docx) | /workspace | Yes | code/ |
| Setup backup (1 Nov) | /workspace/backups | Yes | docs/grok-bot/ |
| Routine names/cadence | usage report | Partly (names + cadence only) | schedules/routines.yaml |
| Routine prompts | inside each bot | NOT readable from outside; PJ must export | missing |
| Per-bot memory / shared memory / transcripts | Grok Bot store.db, cloud | No (Grok-hosted) | -- |
| Routines engine, approval cards, canvases, bot-to-bot | Grok Bot | No | -- |
| Connectors (Gmail, Calendar, Upwork, X, ElevenLabs...) | Grok Bot-managed OAuth | No (re-auth directly with each provider) | -- |
| Browser sessions / cookies / 1Password / WebAuthn proxy | box profile | No, and never exported | -- |
| 71 managed skills + plugin skills | Cursor-managed | No (reinstall from vendor) | -- |
| Websites (funnel, FIFO site, DTADI, SHL site) | /workspace/*/site*, Netlify/Cloudflare | Separate repos recommended, not in this repo | -- |
| Large media, gig deliverables, proof packs, videos | /workspace | Not text; back up separately if wanted | -- |

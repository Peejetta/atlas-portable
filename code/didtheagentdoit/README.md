# Did The Agent Do It? (didtheagentdoit.com)

Monthly leaderboard of consumer AI agents tested on the same 10 everyday Australian jobs.
Plain static HTML/CSS, built by a dependency-free Python script.

## Build & preview
```
python3 build.py                      # writes dist/
python3 -m http.server 8787 -d dist   # http://localhost:8787
```

## Monthly update (one edit)
Edit `data/results.json` only: set each task score (`pass` / `partial` / `fail` / `na_au`), each agent's `works_in_au`
(`yes` / `partly` / `no`), optional per-task `notes`, then `status: "published"` + `published` date. Run `python3 build.py`.
For a new round, append a new object to `rounds` and bump `current_round`.

- `data/tasks.json`: the 10 tasks, exact prompts, pass/partial/fail criteria (also feeds `testing/`).
- `data/agents.json`: agent profiles (and "coming soon" agents).
- `scripts/make_testing.py`: regenerates `testing/` (prompts, scoring CSV, seeded inbox, meeting thread).
- `scripts/make_og.py`: regenerates `src/static/og.png`.
- `testing/README.md`: the test protocol and accounts needed.

## Placeholders to fill
- Newsletter: `signup_box()` in build.py + `src/static/signup.js` post to `functions/api/subscribe.js` (Pages Function), which calls Kit server-side. Secrets KIT_API_KEY, KIT_TAG_ID and optional KIT_FORM_ID are encrypted env vars on the Pages project (set with `scripts/set_pages_secrets.py`). If KIT_FORM_ID is set the form is used (double opt-in), otherwise the tag.
- Tally "get tested" form: `TALLY_EMBED`. Stripe payment link: `STRIPE_PAYMENT_LINK`. Price A$249 is TBC.
- Test Gmail address in `scripts/make_testing.py` (`TEST_ADDR`).

## Deploy (Cloudflare Pages), not done yet
Framework preset: None. Build command: `python3 build.py`. Output directory: `dist`.
Or drag-and-drop the built `dist/` folder via Pages "Direct Upload". Then add the custom domain didtheagentdoit.com.

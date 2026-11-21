# ATLAS runner

M1 includes strict configuration loading, the SQLite ledger, and atomic budget
reservations. Run the offline tests from this directory.

```sh
python -m pytest -q --disable-socket --basetemp=/workspace/atlas-repo/runner/.tmp_pytest -p no:cacheprovider
```

Before the first separately approved live test, PJ must set a hard credit limit
on the OpenRouter key in the provider dashboard. Section 6c of the MVP spec
also recommends disabling auto-reload and keeping a modest account balance.

## Weekly brief offline dry run

From `runner/`, use the checked-in RSS and scripted model responses. The
fixture option uses local files even if the live flag is set. Using a separate
ledger and output directory keeps dry-run spend and briefs separate.

```sh
mkdir -p out
python -m atlas --db out/tai-dry-run.sqlite run jobs/tai_weekly_tradie_ai_brief.yaml \
  --mock-fixtures tests/fixtures --out-dir out/dry-run
```

The fixture directory needs a `manifest.json`. See the example in
`tests/fixtures/` for the URL-to-file mapping and ordered chat responses.
HTTP URLs missing from the manifest receive a mock 404. Chat usage and costs
are scripted, with costs expressed in integer micro-USD.

The job's schedule is metadata for the host. A successful run writes
`tai-weekly-brief-YYYY-MM-DD.md` using the Brisbane date. A brief that fails
link validation is saved with the `.md.rejected` suffix and reported as
failed. `run` without fixtures requires `ATLAS_ALLOW_LIVE=1`. The configured
feeds are unverified and PJ must review and approve them before the first
live run.

The weekly brief allowlist is in `config/allowlist.yaml` (Australian RSS sources tested 21 Nov 2026). Offline dry runs use `--mock-fixtures tests/fixtures`. Keyword pre-filtering is configured on the job as `priorities` and happens before any model call.

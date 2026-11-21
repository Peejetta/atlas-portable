# ATLAS portable-repo tools

- `redact_backup.py` — redacts Facebook group URLs and third-party profile links in the working tree. Writes `redaction-log.tsv` with **counts only** (never original URLs or names). Optional `--names-file PATH` applies a list of community names; that file must live **outside** this repo and must not be committed.
- `build_manifest.py` — regenerates `docs/EXCLUDED.md` by diffing known source trees against this repo.

Run from the repo root. These tools do not push, deploy, or call paid APIs.

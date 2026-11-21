#!/usr/bin/env python3
"""Build docs/EXCLUDED.md by diffing known source trees against this repo.

Does not print or copy file contents. Counts only. Run from the repo root:
  python3 tools/build_manifest.py
"""
from __future__ import annotations

import csv
import os
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WORK = Path("/workspace")
SAND = Path("/home/box/sand-data")
HOME = Path("/home/box")

TEXT_EXT = {".md", ".py", ".sh", ".yml", ".yaml"}
SIZE_CAP = 150_000

# source dir (under /workspace) -> dest prefix in repo
MAP = {
    "ops": "docs/ops",
    "thataibloke": "docs/thataibloke",
    "fifo-ready": "docs/fifo-ready",
    "funnel": "docs/fifo-ready/funnel",
    "social-butterfly": "docs/social",
    "scout": "docs/research/scout",
    "entrepreneur": "docs/research/entrepreneur",
    "side-hustle-ceo-2": "docs/research/side-hustle-ceo-2",
    "side-hustle-restart": "docs/research/side-hustle-restart",
    "agentic-ideas": "docs/research/agentic-ideas",
    "creator-ideas": "docs/research/creator-ideas",
    "second-hand-ledger": "docs/projects/second-hand-ledger",
    "didtheagentdoit": "code/didtheagentdoit",
    "digital-product-factory": "docs/projects/digital-product-factory",
    "launch-kit": "docs/thataibloke/launch-kit",
    "copy-critic": "docs/thataibloke/copy-critic",
    "freelancer": "docs/ops/freelancer-state",
    "battery-rebate-watch": "docs/projects/battery-rebate-watch",
    "roster-coach": "docs/projects/roster-coach",
    "meetingmate": "docs/projects/meetingmate",
    "apify-aussie-tools": "code/apify-aussie-tools",
    "linkedin": "docs/social/linkedin",
    "wp": "docs/thataibloke/wp",
}

# directory names skipped wherever they appear
SKIP_DIR_REASON = {
    "node_modules": "heavy_or_binary",
    ".git": "vcs",
    "clients": "customer_client_lead",
    "delivery": "customer_client_lead",
    "emails": "customer_client_lead",
    "outreach": "customer_client_lead",
    "prospects": "customer_client_lead",
    "proposals": "customer_client_lead",
    "first-client": "customer_client_lead",
    "backups": "heavy_or_binary",
    "lead": "customer_client_lead",
    "interview": "customer_client_lead",
    "gigs": "customer_client_lead",
    "proof-pack": "customer_client_lead",
    "releases": "heavy_or_binary",
    "demo": "heavy_or_binary",
    "tmp": "heavy_or_temporary",
    "evidence": "heavy_or_binary",
    "testing": "heavy_or_binary",
    "crawl": "heavy_or_binary",
    "codex-logs": "heavy_or_binary",
    "facebook": "facebook_group_or_profile_privacy",
    "fifo-fb": "facebook_group_or_profile_privacy",
    "reddit": "heavy_or_binary",
    "twilio": "personal_financial_security",
    "security": "personal_financial_security",
    ".next": "heavy_or_binary",
    "dist": "heavy_or_binary",
    "build": "heavy_or_binary",
    "site": "website_source_separate_repo",
    "site-mirror-original": "website_source_separate_repo",
}

SKIP_NAME_SUBSTR = (
    ".bak",
    "lead-tracker",
    "warm-list",
    "warm-messages",
    "scorecard",
    "bookkeeper-prospects",
    "bookkeeper-emails",
    "bookkeeper-outreach",
)

# top-level /workspace dirs not in MAP
UNMAPPED_REASON = {
    "atlas-repo": "this_repo",
    "atlas-review": "review_output",
    "atlas": "working_notes",
    "moneyprinter": "third_party_clone",
    "tmp": "heavy_or_temporary",
    "btc-accumulator": "personal_financial_security",
    "security": "personal_financial_security",
    "twilio": "personal_financial_security",
    "facebook": "facebook_group_or_profile_privacy",
    "ep": "heavy_or_binary",
    "b4": "heavy_or_binary",
    "part1-post": "heavy_or_binary",
    "tooltest": "heavy_or_temporary",
    "x-kickoff": "heavy_or_binary",
    "drafts": "heavy_or_temporary",
    "wp2": "heavy_or_binary",
    "social-butterfly": None,  # mapped
}

ROOT_KEEP = {
    "ai-business-ideas.md",
    "ai-growth-plan.md",
    "week1-posts.md",
    "md2docx.py",
    "starplatinum-readme.md",
}


def count_files(path: Path) -> int:
    n = 0
    if not path.exists():
        return 0
    if path.is_file():
        return 1
    for root, dirs, files in os.walk(path, followlinks=False):
        n += len(files)
    return n


def skip_dir_reason(name: str, parent: Path) -> str | None:
    if name in SKIP_DIR_REASON:
        return SKIP_DIR_REASON[name]
    if name.startswith("site-") and "fifo-ready" in parent.as_posix():
        return "website_source_separate_repo"
    if name.startswith(("site", "redesign")) and "funnel" in parent.as_posix():
        return "website_source_separate_repo"
    if name.startswith("."):
        return "dotfile_or_hidden"
    return None


def file_exclude_reason(path: Path, src_root_name: str) -> str | None:
    name = path.name
    ext = path.suffix.lower()
    if any(s in name for s in SKIP_NAME_SUBSTR):
        return "customer_client_lead_or_backup_filename"
    if src_root_name == "second-hand-ledger" and ext == ".csv":
        return None
    if ext not in TEXT_EXT:
        return "wrong_type_or_media"
    try:
        if path.stat().st_size > SIZE_CAP:
            return "oversized"
    except OSError:
        return "unreadable"
    return None


def sanitize_path(p: str) -> str:
    """Keep paths auditable without leaking client identifiers in filenames."""
    import re
    p = re.sub(r"/clients/[^/]+", "/clients/<CLIENT_REDACTED>", p)
    p = re.sub(r"(lead-tracker[^`\|]*)", lambda m: re.sub(r"bak-.*", "bak-<SUFFIX_REDACTED>", m.group(1), count=1), p)
    p = re.sub(r"(warm-list[^`\|]*|warm-messages[^`\|]*)", "<LEADFILE_REDACTED>", p)
    p = re.sub(r"bookkeeper-[^/`\|]+", "bookkeeper-<SUFFIX_REDACTED>", p)
    return p


def write_excluded() -> None:

    dir_exclusions: list[tuple[str, int, str]] = []
    file_exclusions: list[tuple[str, str]] = []
    included_expected = 0
    missing_from_repo: list[tuple[str, str]] = []  # would-copy but dest absent

    # --- mapped workspace trees ---
    for src_name, dest_prefix in MAP.items():
        src = WORK / src_name
        if not src.exists():
            continue
        for root, dirs, files in os.walk(src, followlinks=False):
            rp = Path(root)
            kept = []
            for d in list(dirs):
                reason = skip_dir_reason(d, rp)
                if reason:
                    p = rp / d
                    dir_exclusions.append((str(p), count_files(p), reason))
                else:
                    kept.append(d)
            dirs[:] = kept
            for f in files:
                p = rp / f
                rel = p.relative_to(src).as_posix()
                dest = REPO / dest_prefix / rel
                reason = file_exclude_reason(p, src_name)
                if reason:
                    file_exclusions.append((str(p), reason))
                    continue
                included_expected += 1
                if not dest.is_file():
                    missing_from_repo.append((str(p), "post_scan_or_manual_removal"))

    # --- unmapped /workspace top-level ---
    for entry in sorted(WORK.iterdir()):
        name = entry.name
        if name in MAP or name in {"atlas-repo", "atlas-review", "atlas"}:
            continue
        if entry.is_dir():
            dir_exclusions.append((str(entry) + "/", count_files(entry), UNMAPPED_REASON.get(name, "not_in_portable_scope")))
        else:
            if name in ROOT_KEEP or name == "backups":
                continue
            if name == "grok-bot-setup-backup-2026-11-01.md":
                continue
            reason = "personal_financial_security" if name in {"hibp.json", "codex_login.log", "pj-avatar.jpg"} else "not_in_portable_scope"
            if name.endswith((".mp4", ".mov", ".png", ".jpg", ".jpeg", ".docx", ".pdf", ".zip", ".html", ".b64")):
                reason = "heavy_or_binary"
            file_exclusions.append((str(entry), reason))

    # backups dir: only the one md was copied
    bak = WORK / "backups"
    if bak.is_dir():
        for p in bak.iterdir():
            if p.name != "grok-bot-setup-backup-2026-11-01.md":
                file_exclusions.append((str(p), "not_in_portable_scope"))

    # --- Grok / box proprietary ---
    grok_dirs = [
        (SAND / "agents", "grok_proprietary_memory_and_runtime"),
        (SAND / "managed-skills", "grok_proprietary_managed_skills"),
        (SAND / "plugins", "grok_proprietary_managed_skills"),
        (SAND / "telemetry", "grok_proprietary"),
        (HOME / ".openclaw", "grok_or_openclaw_runtime"),
        (HOME / ".oc-sbx", "grok_or_openclaw_runtime"),
        (HOME / "chrome-profile", "credential_or_session"),
        (HOME / "tools" / "openclaw", "openclaw_install"),
        (HOME / ".codex", "credential_or_session"),
    ]
    for p, reason in grok_dirs:
        if p.exists():
            dir_exclusions.append((str(p) + "/", count_files(p), reason))

    grok_files = [
        SAND / "box-secrets.json",
        SAND / "host-secrets.json",
        SAND / "chrome-cookie-seed.json",
        SAND / "chrome-cookie-signouts.json",
        SAND / "teach-queue-key.json",
        SAND / "gateway.json",
        HOME / ".codex" / "auth.json",
    ]
    for p in grok_files:
        if p.exists():
            file_exclusions.append((str(p), "credential_or_session"))

    # workflows: all SKILL.md should be in repo; anything else excluded
    wf = SAND / "workflows"
    if wf.exists():
        for p in wf.rglob("*"):
            if p.is_file() and p.name != "SKILL.md":
                file_exclusions.append((str(p), "not_a_skill_md"))

    # redaction log
    redaction_rows = []
    log = REPO / "tools" / "redaction-log.tsv"
    totals = defaultdict(int)
    if log.exists():
        with log.open() as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                redaction_rows.append(row)
                for part in row["kinds"].split(","):
                    if ":" in part:
                        k, v = part.split(":")
                        totals[k] += int(v)

    abn_files = sorted(
        p.relative_to(REPO).as_posix()
        for p in REPO.rglob("*")
        if p.is_file() and ".git" not in p.parts and "tools" not in p.parts
        and "<ABN_REDACTED>" in p.read_text(encoding="utf-8", errors="ignore")
    )
    email_ph = sorted(
        p.relative_to(REPO).as_posix()
        for p in REPO.rglob("*")
        if p.is_file() and ".git" not in p.parts and "tools" not in p.parts
        and "<PJ_PERSONAL_EMAIL>" in p.read_text(encoding="utf-8", errors="ignore")
    )

    def fmt_dirs(items):
        lines = []
        for path, n, reason in sorted(items, key=lambda x: x[0].lower()):
            lines.append(f"| `{sanitize_path(path)}` | {n} | {reason} |")
        return "\n".join(lines)

    # group files by reason for readability, still one row per file
    def fmt_files(items):
        lines = []
        for path, reason in sorted(items, key=lambda x: (x[1], x[0].lower())):
            lines.append(f"| `{sanitize_path(path)}` | {reason} |")
        return "\n".join(lines)

    redaction_table = "\n".join(
        f"| `{r['path']}` | {r['redactions']} | {r['kinds']} |"
        for r in redaction_rows
    )
    missing_table = "\n".join(
        f"| `{sanitize_path(p)}` | {reason} |" for p, reason in sorted(missing_from_repo)
    ) or "| (none) | |"

    md = f"""# EXCLUDED.md — exact inventory (generated)

This file is generated by `python3 tools/build_manifest.py`.
Do not hand-edit; re-run the script after changing what is in the repo.
Generated against source trees on the Grok Bot box and the current `/workspace/atlas-repo` tree.
No file contents, credentials or community names are included here.

## 1. Redaction rules (applied in-repo; originals stay only on the box)

Rule applied for this backup (conservative):

1. **Facebook groups.** Every `facebook.com/groups` and `fb.com/groups` URL (with or without a scheme), including login redirects that target a group, is replaced with `[FB-GROUP-REDACTED]`. Specific community names in research and draft files are replaced with the same placeholder. The name list is **not** stored in this repo (passed at runtime via `--names-file` on a path outside the repo).
2. **Third-party personal profile links.** `facebook.com/profile.php`, `facebook.com/share`, `linkedin.com/in/<person>` (except PJ's own), `linkedin.com/posts/<person>` (except a company page), `linkedin.com/feed/update/...`, `tiktok.com/@<person>` (except `@thataibloke`), and `x.com`/`twitter.com` profile and post URLs are replaced with `[PROFILE-REDACTED]`, `[LINKEDIN-POST-REDACTED]`, `[TIKTOK-PROFILE-REDACTED]`, `[X-PROFILE-REDACTED]` or `[X-POST-REDACTED]`. Bare `@handles` in markdown are replaced with `[X-HANDLE-REDACTED]` except allowlisted accounts and non-social tokens (JSON-LD `@type`, npm scopes, etc.). `x.com/i/status/...` (author-hiding short links) is treated as a third-party post and redacted.
3. **Kept.** PJ's own accounts (`@thataibloke`, `@ThatAIBloke`, `@ThatAIBlokeAU`, `@peejetta`, `linkedin.com/in/pj-adami-a03477444`, `linkedin.com/in/pjadami`, `linkedin.com/in/thataibloke`, TikTok and Instagram `@thataibloke`, Facebook Page reels and `permalink.php` posts for PJ's own Pages). Official company/product accounts: `x.com/OpenAI`, `x.com/grok`, `x.com/zapier`, `x.com/XDevelopers`, and X system paths (`x.com/intent`, `x.com/i/jf/...`). Public company/news/docs URLs (LinkedIn blog and help, Reapit company post, Facebook policy pages, `facebook.com/australianfifominingjobs` as a public Page). Official operator websites (not group URLs).
4. **In-place value redactions.** Personal Gmail → `<PJ_PERSONAL_EMAIL>`. ABN → `<ABN_REDACTED>`. Crypto holding in the BTC agent description → `<holding redacted>`. One Stripe *price id* (`price_1…`) → `<STRIPE_PRICE_ID>`. Public `buy.stripe.com` checkout links already used on the site are kept.

## 2. Files redacted in this revision (from tools/redaction-log.tsv)

Kind totals: {", ".join(f"{k}={v}" for k, v in sorted(totals.items()))}.
Files: {len(redaction_rows)}. Replacements: {sum(int(r["redactions"]) for r in redaction_rows)}.

| Path | Count | Kinds |
|---|---:|---|
{redaction_table}

### Other in-place placeholders

| Placeholder | Files |
|---|---:|
| `<ABN_REDACTED>` | {len(abn_files)} |
| `<PJ_PERSONAL_EMAIL>` | {len(email_ph)} |

ABN placeholder files:

{chr(10).join("- `" + p + "`" for p in abn_files) or "- (none)"}

Personal-email placeholder files:

{chr(10).join("- `" + p + "`" for p in email_ph) or "- (none)"}

## 3. Intentionally retained

- Business email `pj@thataibloke.com` (and `pj@getfifoready.com` where it appears).
- Dummy `@example.com` / `@example` addresses in test fixtures.
- Public `buy.stripe.com` checkout links that already appear on the live sites.
- PJ's own public profile and post URLs (listed in section 1).
- Public company, documentation and news URLs.
- PJ's legal name in public business copy (already on the websites), with the ABN digits removed.

## 4. Candidate files that matched the copy rules but are not in the repo

These are text files that the original portable-copy rules would have included, then removed after the privacy scan (third-party emails or phone-like numbers, Facebook group content, other people's profile links, prospect-identifying reports) or never committed.

| Source path | Reason |
|---|---|
{missing_table}

## 5. Excluded directories (exact paths, with file counts)

| Path | Files | Reason category |
|---|---:|---|
{fmt_dirs(dir_exclusions)}

## 6. Excluded individual files (exact paths)

Files under mapped trees that were skipped by type, size or name, plus unmapped files at `/workspace`, plus known credential files. Whole directories appear in section 5 and are not repeated file-by-file.

| Path | Reason category |
|---|---|
{fmt_files(file_exclusions)}

## 7. What is Grok Bot–proprietary (not portable)

- Per-bot memory, transcripts, approval cards, canvases, routines engine and scheduled prompt text (only names and cadence are in `schedules/routines.yaml`; full prompts must be exported by PJ).
- Connector OAuth sessions (Gmail, Calendar, Upwork, X, ElevenLabs and others).
- Browser sessions, cookies, 1Password / WebAuthn proxy material.
- 71 managed skills and plugin skills (reinstall from the vendor).
- The shared Grok Bot box itself (not independent hosting).

## 8. Copy rules used for the portable set (for audit)

Included extensions: `.md`, `.py`, `.sh`, `.yml`, `.yaml` (plus `.csv` under `second-hand-ledger` only). Max size 150 KB. Skills: all `SKILL.md` under `{SAND}/workflows`. Agents: name and description only, from `profile.json` (Atlas skipped). Mapped source trees are listed in `MAP` inside this script. Nothing is pushed; this repo has no remote.
"""

    out = REPO / "docs" / "EXCLUDED.md"
    out.write_text(md)
    print(
        f"wrote {out} dirs={len(dir_exclusions)} files={len(file_exclusions)} "
        f"missing={len(missing_from_repo)} redacted_files={len(redaction_rows)} "
        f"expected_text={included_expected}"
    )


if __name__ == "__main__":
    write_excluded()

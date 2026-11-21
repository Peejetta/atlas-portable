#!/usr/bin/env python3
"""Redact Facebook group links and third-party personal profile links.

Usage:
  python3 tools/redact_backup.py [--names-file PATH]

The optional names file is a longest-first list of Facebook community names
to replace with [FB-GROUP-REDACTED]. It must NOT be stored in this repo.
Writes tools/redaction-log.tsv with per-file counts only (never original
URLs or names). Skips tools/, .git, and binary files.
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# PJ's own accounts, official company/product accounts, and X system paths.
ALLOWED_X = {
    "thataibloke",
    "thataiblokeau",
    "peejetta",
    "xdevelopers",
    "openai",
    "grok",
    "zapier",
    "i",
    "intent",
    "share",
    "search",
    "home",
    "explore",
    "settings",
    "hashtag",
}
ALLOWED_LI_IN = {"pj-adami-a03477444", "pjadami", "thataibloke"}
ALLOWED_LI_POSTS_PREFIX = ("reapitsales",)  # company page
ALLOWED_TIKTOK = {"thataibloke"}
ALLOWED_IG = {"thataibloke"}

FB_GROUP_URL = re.compile(
    r"(?:https?://)?(?:www\.|m\.)?(?:facebook|fb)\.com/groups/[^\s)\]>\"',]+",
    re.I,
)
FB_LOGIN_GROUP = re.compile(
    r"https?://(?:www\.)?facebook\.com/login/\?[^\s)\]>\"']*groups[^\s)\]>\"']*",
    re.I,
)
FB_PROFILE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:facebook|fb)\.com/profile\.php[^\s)\]>\"']*",
    re.I,
)
FB_SHARE = re.compile(
    r"(?:https?://)?(?:www\.)?(?:facebook|fb)\.com/share/[^\s)\]>\"']+",
    re.I,
)
X_URL = re.compile(
    r"https?://(?:www\.)?(?:x|twitter)\.com/([^/\s)\]>\"']+)(/[^\s)\]>\"']*)?",
    re.I,
)
LI_IN = re.compile(
    r"https?://(?:[a-z]+\.)?linkedin\.com/in/([^/\s)\]>\"']+)(/[^\s)\]>\"']*)?",
    re.I,
)
LI_POSTS = re.compile(
    r"https?://(?:[a-z]+\.)?linkedin\.com/posts/([^/\s)\]>\"']+)",
    re.I,
)
TT_URL = re.compile(
    r"https?://(?:www\.)?tiktok\.com/@([^/\s)\]>\"',]+)(/[^\s)\]>\"']*)?",
    re.I,
)
IG_URL = re.compile(
    r"https?://(?:www\.)?instagram\.com/([^/\s)\]>\"']+)(/[^\s)\]>\"']*)?",
    re.I,
)
AT_HANDLE = re.compile(r"(?<![A-Za-z0-9._])@([A-Za-z0-9_]{2,30})(/[A-Za-z0-9._-]+)?" )

TEXT_EXT = {".md", ".py", ".yml", ".yaml", ".txt", ".sh", ".csv", ".html", ".toml"}
SKIP_DIRS = {".git", "tools"}

# @-handles that are not social profiles
AT_SKIP = {
    "type",
    "context",
    "graph",
    "id",
    "handle",
    "mention",
    "param",
    "staticmethod",
    "classmethod",
    "property",
    "override",
    "abstractmethod",
    "pytest",
    "app",
    "router",
    "dataclass",
    "contextmanager",
    "import",
    "media",
    "font-face",
    "keyframes",
}


def load_names(path: Path | None) -> list[str]:
    if not path:
        return []
    names = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    names.sort(key=len, reverse=True)
    return names


def redact_x(m: re.Match) -> str:
    handle = m.group(1).lower()
    rest = m.group(2) or ""
    # x.com/i/status/... hides the author; treat as a third-party post.
    if handle == "i" and "/status/" in rest:
        return "[X-POST-REDACTED]"
    if handle in ALLOWED_X or handle == "i":
        return m.group(0)
    if "/status/" in rest or "/article/" in rest:
        return "[X-POST-REDACTED]"
    return "[X-PROFILE-REDACTED]"


def redact_li_in(m: re.Match) -> str:
    slug = m.group(1).rstrip("/").lower()
    if slug in ALLOWED_LI_IN:
        return m.group(0)
    return "[PROFILE-REDACTED]"


def redact_li_posts(m: re.Match) -> str:
    slug = m.group(1).split("_", 1)[0].lower()
    if slug.startswith(ALLOWED_LI_POSTS_PREFIX) or slug in ALLOWED_LI_IN:
        return m.group(0)
    return "[PROFILE-REDACTED]"


LI_FEED = re.compile(
    r"https?://(?:[a-z]+\.)?linkedin\.com/feed/update/[^\s)\]>\"']+",
    re.I,
)


def redact_tt(m: re.Match) -> str:
    if m.group(1).lower() in ALLOWED_TIKTOK:
        return m.group(0)
    return "[TIKTOK-PROFILE-REDACTED]"


def redact_ig(m: re.Match) -> str:
    if m.group(1).lower() in ALLOWED_IG:
        return m.group(0)
    return "[PROFILE-REDACTED]"


def redact_at(m: re.Match) -> str:
    handle = m.group(1)
    low = handle.lower()
    if m.group(2):  # @scope/package
        return m.group(0)
    if low in ALLOWED_X or low in ALLOWED_TIKTOK or low in ALLOWED_IG or low in AT_SKIP:
        return m.group(0)
    return "[X-HANDLE-REDACTED]"


def apply(text: str, path: Path, group_names: list[str]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = defaultdict(int)
    md = path.suffix.lower() in {".md", ".txt"}

    def sub(pat, repl, kind, s):
        n = 0

        def _r(m, r=repl):
            nonlocal n
            out = r(m) if callable(r) else r
            if out != m.group(0):
                n += 1
            return out

        out = pat.sub(_r, s)
        if n:
            counts[kind] += n
        return out

    text = sub(FB_GROUP_URL, "[FB-GROUP-REDACTED]", "fb-group-url", text)
    text = sub(FB_LOGIN_GROUP, "[FB-GROUP-REDACTED]", "fb-group-url", text)
    text = sub(FB_PROFILE, "[PROFILE-REDACTED]", "fb-profile-url", text)
    text = sub(FB_SHARE, "[PROFILE-REDACTED]", "fb-share-url", text)
    for name in group_names:
        n = text.count(name)
        if n:
            text = text.replace(name, "[FB-GROUP-REDACTED]")
            counts["fb-group-name"] += n
    text = sub(X_URL, redact_x, "x-url", text)
    text = sub(LI_IN, redact_li_in, "linkedin-in", text)
    text = sub(LI_POSTS, redact_li_posts, "linkedin-posts", text)
    text = sub(LI_FEED, "[LINKEDIN-POST-REDACTED]", "linkedin-feed", text)
    text = sub(TT_URL, redact_tt, "tiktok-url", text)
    text = sub(IG_URL, redact_ig, "instagram-url", text)
    if md:
        text = sub(AT_HANDLE, redact_at, "at-handle", text)
    return text, counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--names-file", type=Path, default=None)
    args = ap.parse_args()
    names = load_names(args.names_file)

    rows = []
    totals: dict[str, int] = defaultdict(int)
    files_changed = 0
    for path in sorted(p for p in ROOT.rglob("*") if p.is_file()):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() not in TEXT_EXT:
            continue
        raw = path.read_text(encoding="utf-8", errors="surrogateescape")
        new, counts = apply(raw, path, names)
        if not counts:
            continue
        if new != raw:
            path.write_text(new, encoding="utf-8", errors="surrogateescape")
            files_changed += 1
        rows.append(
            {
                "path": path.relative_to(ROOT).as_posix(),
                "redactions": sum(counts.values()),
                "kinds": ",".join(f"{k}:{v}" for k, v in sorted(counts.items())),
            }
        )
        for k, v in counts.items():
            totals[k] += v

    log_path = ROOT / "tools" / "redaction-log.tsv"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["path", "redactions", "kinds"], delimiter="\t")
        w.writeheader()
        w.writerows(rows)
    print(f"files_changed={files_changed} rows={len(rows)} totals={dict(totals)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

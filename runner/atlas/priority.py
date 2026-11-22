"""Keyword scoring applied to gathered RSS items before any model call."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence
from datetime import datetime
from email.utils import parsedate_to_datetime
from functools import lru_cache


@lru_cache(maxsize=128)
def _term_re(term: str) -> re.Pattern[str]:
    parts = re.split(r"\s+", term.strip())
    body = r"\s+".join(re.escape(part) for part in parts)
    return re.compile(rf"(?<![A-Za-z0-9]){body}(?![A-Za-z0-9])", re.IGNORECASE)


def _normalise(text: str) -> str:
    return " ".join(text.replace("-", " ").split())


def score_text(text: str, terms: Sequence[str]) -> int:
    haystack = _normalise(text)
    return sum(1 for term in terms if term and _term_re(_normalise(term)).search(haystack))


def _published(value: str) -> datetime | None:
    try:
        parsed = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return parsed


def prioritise(
    items: Iterable[dict[str, str]], terms: Sequence[str], max_items: int,
) -> list[dict[str, str]]:
    ranked: list[tuple[int, datetime | None, int, dict[str, str]]] = []
    for index, item in enumerate(items):
        text = " ".join(item.get(field, "") for field in ("title", "summary"))
        ranked.append((score_text(text, terms), _published(item.get("published", "")), index, item))

    def key(row: tuple[int, datetime | None, int, dict[str, str]]) -> tuple:
        score, published, index, _ = row
        stamp = published.timestamp() if published is not None else float("-inf")
        return (-score, published is None, -stamp, index)

    ranked.sort(key=key)
    return [row[3] for row in ranked[:max_items]]

"""Job-scoped read tools and their audit records."""

import hashlib
import json
import os
import re
import sqlite3
import stat
from contextlib import ExitStack
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

import feedparser

from .clock import Clock, SystemClock
from .config import Job, Step
from .fetch import FetchBlocked, SafeFetcher
from .ledger import immediate
from .netsafe import UnsafeAddress, validate_url

_TOOLS = {"rss_read", "fetch_url", "read_file"}
_BLOCK_TAGS = {"br", "p", "div", "section", "article", "li", "h1", "h2", "h3", "tr"}
_MARKER = re.compile(r"<(?=/?untrusted_data\b)", re.IGNORECASE)


class _TextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.hidden: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if not self.hidden and tag in {"script", "style"}:
            self.hidden = tag
        elif not self.hidden and tag in _BLOCK_TAGS:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if self.hidden == tag:
            self.hidden = None
        elif not self.hidden and tag in _BLOCK_TAGS:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            self.parts.append(data)


def _text(value: str, cap: int) -> str:
    parser = _TextParser()
    parser.feed(value)
    parser.close()
    return " ".join("".join(parser.parts).split())[:cap]


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="surrogatepass")).hexdigest()


def wrap_untrusted(source: str, value: str) -> str:
    return f'<untrusted_data source="{escape(source, quote=True)}">{_MARKER.sub("&lt;", value)}</untrusted_data>'


class ToolRegistry:
    """Bind one tool registry to a run and optionally narrow it to a step."""

    def __init__(
        self, job: Job, run_id: str, conn: sqlite3.Connection, fetcher: SafeFetcher,
        root: Path, *, feeds: tuple[str, ...] = (), step: Step | None = None,
        clock: Clock | None = None, max_file_bytes: int = 1_000_000,
        cumulative_rss_bytes: bool = False,
    ):
        if step is not None and step not in job.steps:
            raise ValueError("step must belong to job")
        self.allowed = frozenset(tool for item in (job.steps if step is None else (step,)) for tool in item.tools)
        self.job = job
        self.run_id = run_id
        self.conn = conn
        self.fetcher = fetcher
        self.root = root.resolve()
        self.feeds = frozenset(validate_url(feed, fetcher.allowlist).geturl() for feed in feeds)
        self.clock = clock if clock is not None else SystemClock()
        if max_file_bytes < 0:
            raise ValueError("invalid file size limit")
        self.max_file_bytes = max_file_bytes
        self._rss_bytes_remaining = job.max_fetch_bytes if cumulative_rss_bytes else None

    def call(self, tool: str, **args: Any) -> str:
        hops: list[str] = []
        output = ""
        reason: str | None = "interrupted"
        target = _digest(json.dumps({
            key: value if type(value) in (str, int, bool, float) else None
            for key, value in args.items()
        }, sort_keys=True))
        with immediate(self.conn):
            count = self.conn.execute(
                "SELECT COUNT(*) FROM tool_calls WHERE run_id = ?", (self.run_id,)
            ).fetchone()[0]
            row = self.conn.execute(
                """INSERT INTO tool_calls (run_id, tool, target, bytes, ok, blocked_reason, ts)
                   VALUES (?, ?, ?, 0, 0, 'interrupted', ?)""",
                (self.run_id, tool if tool in _TOOLS else "unknown", target, self.clock.now().isoformat()),
            )
            call_id = row.lastrowid
        try:
            if tool not in _TOOLS or tool not in self.allowed:
                raise FetchBlocked("tool_denied")
            if count >= self.job.max_tool_calls:
                raise FetchBlocked("tool_limit")
            handler = {
                "rss_read": self._rss_read, "fetch_url": self._fetch_url, "read_file": self._read_file,
            }[tool]
            output = wrap_untrusted(tool, handler(hops, **args))
            reason = None
            return output
        except FetchBlocked as exc:
            reason = exc.reason
            raise
        except (TypeError, ValueError):
            reason = "tool_arguments"
            raise FetchBlocked(reason) from None
        except Exception:
            reason = "tool_failure"
            raise FetchBlocked(reason) from None
        finally:
            with immediate(self.conn):
                self.conn.execute(
                    "UPDATE tool_calls SET bytes = ?, ok = ?, blocked_reason = ? WHERE id = ?",
                    (len(output.encode("utf-8")), reason is None, reason, call_id),
                )
                self.conn.executemany(
                    "INSERT INTO tool_hops (tool_call_id, hop, target) VALUES (?, ?, ?)",
                    ((call_id, index, _digest(url)) for index, url in enumerate(tuple(hops))
                     if isinstance(url, str)),
                )

    def rss_read(self, feed_url: str, max_items: int = 10) -> str:
        return self.call("rss_read", feed_url=feed_url, max_items=max_items)

    def fetch_url(self, url: str) -> str:
        return self.call("fetch_url", url=url)

    def read_file(self, path: str) -> str:
        return self.call("read_file", path=path)

    def _rss_read(self, hops: list[str], feed_url: str, max_items: int) -> str:
        if type(max_items) is not int or max_items < 0:
            raise FetchBlocked("tool_arguments")
        try:
            url = validate_url(feed_url, self.fetcher.allowlist).geturl()
        except UnsafeAddress as exc:
            raise FetchBlocked(str(exc)) from None
        if url not in self.feeds:
            raise FetchBlocked("feed_denied")
        remaining = self._rss_bytes_remaining
        if remaining == 0:
            raise FetchBlocked("size")
        try:
            result = self.fetcher.fetch(
                url, max_bytes=self.job.max_fetch_bytes if remaining is None else remaining, hops=hops,
            )
        except FetchBlocked as exc:
            if remaining is not None and exc.reason == "size":
                self._rss_bytes_remaining = 0
            raise
        if remaining is not None:
            self._rss_bytes_remaining = remaining - len(result.body)
        entries = feedparser.parse(result.body).entries
        return json.dumps([
            {
                "title": _text(entry.get("title", ""), 300),
                "link": entry.get("link", "")[:2048],
                "published": dict.get(entry, "published", dict.get(entry, "updated", ""))[:100],
                "summary": _text(entry.get("summary", ""), 1000),
            }
            for entry in entries[:max_items]
        ], ensure_ascii=False)

    def _fetch_url(self, hops: list[str], url: str) -> str:
        result = self.fetcher.fetch(url, max_bytes=self.job.max_fetch_bytes, hops=hops)
        decoded = result.body.decode("utf-8", errors="replace")
        return _text(decoded, 20_000) if result.content_type == "text/html" else decoded[:20_000]

    def _read_file(self, hops: list[str], path: str) -> str:
        requested = Path(path)
        if ".." in requested.parts:
            raise FetchBlocked("file_path")
        try:
            original = (self.root / requested).relative_to(self.root)
            relative = (self.root / original).resolve(strict=True).relative_to(self.root)
            if (
                not original.parts or len(relative.parts) < 2
                or original.parts[0] not in {"docs", "out"}
                or relative.parts[0] not in {"docs", "out"}
            ):
                raise FetchBlocked("file_path")
            # Walk the resolved path without following replacement symlinks.
            with ExitStack() as stack:
                flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
                parent = os.open(self.root, flags)
                stack.callback(os.close, parent)
                for part in relative.parts[:-1]:
                    parent = os.open(part, flags, dir_fd=parent)
                    stack.callback(os.close, parent)
                before = os.stat(relative.name, dir_fd=parent, follow_symlinks=False)
                if not stat.S_ISREG(before.st_mode):
                    raise FetchBlocked("file_type")
                fd = os.open(
                    relative.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent
                )
                stack.callback(os.close, fd)
                info = os.fstat(fd)
                if not stat.S_ISREG(info.st_mode):
                    raise FetchBlocked("file_type")
                if info.st_size > self.max_file_bytes:
                    raise FetchBlocked("size")
                with os.fdopen(fd, "rb", closefd=False) as stream:
                    data = stream.read(self.max_file_bytes + 1)
        except FetchBlocked:
            raise
        except (OSError, RuntimeError, ValueError):
            raise FetchBlocked("file_path") from None
        if len(data) > self.max_file_bytes:
            raise FetchBlocked("size")
        return data.decode("utf-8", errors="replace")

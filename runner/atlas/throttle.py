"""Persist per-host fetch spacing across concurrent jobs."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta

from .clock import Clock
from .ledger import immediate


def ensure_host_fetches(conn: sqlite3.Connection) -> None:
    conn.execute(
        """CREATE TABLE IF NOT EXISTS host_fetches (
            host TEXT PRIMARY KEY NOT NULL,
            last_fetch_at TEXT NOT NULL
        )"""
    )


class HostCooldown:
    """Reserve a host slot under BEGIN IMMEDIATE so concurrent jobs serialise."""

    def __init__(self, conn: sqlite3.Connection, clock: Clock):
        self.conn = conn
        self.clock = clock
        ensure_host_fetches(conn)

    def claim(self, host: str, interval_s: float, deadline: datetime) -> float:
        """Return seconds the caller must wait, or raise if the wait would miss the deadline.

        A positive wait also reserves the slot at the future instant so another
        writer queues behind this one instead of doubling up.
        """
        if interval_s < 0 or interval_s != interval_s or interval_s == float("inf"):
            raise ValueError("invalid crawl interval")
        now = self.clock.now()
        with immediate(self.conn):
            row = self.conn.execute(
                "SELECT last_fetch_at FROM host_fetches WHERE host = ?", (host,),
            ).fetchone()
            last = datetime.fromisoformat(row[0]) if row is not None else None
            earliest = now
            if last is not None and interval_s > 0:
                if last.tzinfo is None and now.tzinfo is not None:
                    last = last.replace(tzinfo=now.tzinfo)
                earliest = max(now, last + timedelta(seconds=interval_s))
            wait = (earliest - now).total_seconds()
            if wait <= 0:
                self._touch(host, now)
                return 0.0
            if earliest > deadline:
                from .fetch import FetchBlocked
                raise FetchBlocked("crawl_delay")
            self._touch(host, earliest)
            return wait

    def _touch(self, host: str, when: datetime) -> None:
        stamp = when.isoformat(timespec="microseconds")
        self.conn.execute(
            """INSERT INTO host_fetches (host, last_fetch_at) VALUES (?, ?)
               ON CONFLICT(host) DO UPDATE SET last_fetch_at = excluded.last_fetch_at""",
            (host, stamp),
        )

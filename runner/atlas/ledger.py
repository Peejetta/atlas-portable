"""SQLite ledger shared by concurrent jobs.

Use one connection per worker and route mutations through immediate().
WAL permits concurrent readers, while BEGIN IMMEDIATE serializes writers.
"""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from pathlib import Path

_APPROVALS_SCHEMA = """
CREATE TABLE IF NOT EXISTS approvals (
    id TEXT PRIMARY KEY NOT NULL,
    run_id TEXT NOT NULL REFERENCES runs(id),
    kind TEXT NOT NULL,
    summary TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('pending','approved','denied','expired')),
    decided_at TEXT,
    decided_by TEXT,
    reason TEXT,
    payload_sha256 TEXT NOT NULL,
    consumed INTEGER NOT NULL DEFAULT 0 CHECK (consumed IN (0,1))
)"""

_SCHEMA = f"""
BEGIN IMMEDIATE;
CREATE TABLE IF NOT EXISTS runs (
    id TEXT PRIMARY KEY NOT NULL,
    job TEXT NOT NULL,
    started_at TEXT NOT NULL,
    ended_at TEXT,
    status TEXT NOT NULL,
    total_usd_micro INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS calls (
    id INTEGER PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES runs(id),
    step_id TEXT NOT NULL,
    tier TEXT NOT NULL,
    model TEXT NOT NULL,
    in_tokens INTEGER,
    out_tokens INTEGER,
    usd_micro INTEGER,
    est_usd_micro INTEGER NOT NULL,
    reservation_usd_micro INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('reserved','ok','failed','uncertain','reconciled')),
    provider_generation_id TEXT,
    client_request_id TEXT NOT NULL UNIQUE,
    ts TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS reservations (
    id INTEGER PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES runs(id),
    call_id INTEGER NOT NULL UNIQUE REFERENCES calls(id),
    usd_micro INTEGER NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('held','consumed','released')),
    created_at TEXT NOT NULL,
    settled_at TEXT
);
CREATE TABLE IF NOT EXISTS tool_calls (
    id INTEGER PRIMARY KEY,
    run_id TEXT NOT NULL REFERENCES runs(id),
    tool TEXT NOT NULL,
    target TEXT NOT NULL,
    bytes INTEGER NOT NULL,
    ok INTEGER NOT NULL,
    ts TEXT NOT NULL,
    blocked_reason TEXT
);
CREATE TABLE IF NOT EXISTS tool_hops (
    tool_call_id INTEGER NOT NULL REFERENCES tool_calls(id),
    hop INTEGER NOT NULL,
    target TEXT NOT NULL,
    PRIMARY KEY (tool_call_id, hop)
);
{_APPROVALS_SCHEMA};
CREATE TABLE IF NOT EXISTS flags (
    key TEXT PRIMARY KEY NOT NULL,
    value TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS calls_run_id ON calls(run_id);
CREATE INDEX IF NOT EXISTS calls_ts ON calls(ts);
CREATE TABLE IF NOT EXISTS host_fetches (
    host TEXT PRIMARY KEY NOT NULL,
    last_fetch_at TEXT NOT NULL
);
COMMIT;
"""


def connect(path: str | Path) -> sqlite3.Connection:
    # Fetch workers use this connection for host cooldown while the caller is
    # blocked on the fetch, so the same object is touched from two threads,
    # never at the same time. BEGIN IMMEDIATE still serialises writers.
    conn = sqlite3.connect(path, isolation_level=None, check_same_thread=False)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000")
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(_SCHEMA)
        if not any(row["name"] == "blocked_reason" for row in conn.execute("PRAGMA table_info(tool_calls)")):
            with immediate(conn):
                columns = {row["name"] for row in conn.execute("PRAGMA table_info(tool_calls)")}
                if "blocked_reason" not in columns:
                    conn.execute("ALTER TABLE tool_calls ADD COLUMN blocked_reason TEXT")
        _migrate_approvals(conn)
    except BaseException:
        conn.close()
        raise
    return conn


@contextmanager
def immediate(conn: sqlite3.Connection) -> Iterator[None]:
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.commit()
    except BaseException:
        conn.rollback()
        raise


def _migrate_approvals(conn: sqlite3.Connection) -> None:
    def columns() -> set[str]:
        return {row["name"] for row in conn.execute("PRAGMA table_info(approvals)")}

    if "consumed" in columns():
        return
    with immediate(conn):
        existing = columns()
        if "consumed" in existing:
            return
        if "expires_at" in existing:
            conn.execute(
                "ALTER TABLE approvals ADD COLUMN consumed INTEGER NOT NULL "
                "DEFAULT 0 CHECK (consumed IN (0,1))"
            )
            return
        conn.execute("ALTER TABLE approvals RENAME TO old_approvals")
        conn.execute(_APPROVALS_SCHEMA)
        for row in conn.execute("SELECT * FROM old_approvals"):
            created = datetime.fromisoformat(row["created_at"])
            if created.utcoffset() is None:
                created = created.replace(tzinfo=UTC)
            expires = created.astimezone(UTC) + timedelta(hours=48)
            payload = row["payload_json"]
            conn.execute(
                """INSERT INTO approvals
                   (id, run_id, kind, summary, payload_json, status, created_at,
                    expires_at, decided_at, payload_sha256)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (str(row["id"]), row["run_id"], row["kind"], row["kind"], payload,
                 row["status"], row["created_at"], expires.isoformat(timespec="microseconds"),
                 row["decided_at"], sha256(payload.encode("utf-8")).hexdigest()),
            )
        conn.execute("DROP TABLE old_approvals")

"""Persist and decide approval records. The MVP has no action executor."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import UTC, timedelta
from hashlib import sha256
from secrets import compare_digest, token_hex
from typing import Iterator

from .clock import Clock, SystemClock
from .ledger import immediate
from .limits import _timestamp

STATUSES = ("pending", "approved", "denied", "expired")
MAX_PAYLOAD_BYTES = 16 * 1024


class ApprovalError(ValueError):
    pass


class ApprovalQueue:
    def __init__(self, conn: sqlite3.Connection, clock: Clock | None = None):
        self.conn = conn
        self.clock = clock if clock is not None else SystemClock()

    def propose_action(
        self, run_id: str, kind: str, summary: str, payload: object,
        clock: Clock | None = None,
    ) -> str:
        try:
            encoded = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (TypeError, ValueError, RecursionError):
            raise ApprovalError("payload must be valid JSON") from None
        if len(encoded) > MAX_PAYLOAD_BYTES:
            raise ApprovalError("payload exceeds 16 KB")
        with immediate(self.conn):
            now = (clock or self.clock).now()
            created = _timestamp(now)
            # Compute elapsed time in UTC even when the injected clock uses a local zone.
            expires = _timestamp(now.astimezone(tz=UTC) + timedelta(hours=48))
            approval_id = token_hex(16)
            self.conn.execute(
                """INSERT INTO approvals
                   (id, run_id, kind, summary, payload_json, created_at,
                    expires_at, status, payload_sha256)
                   VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?)""",
                (approval_id, run_id, kind, summary, encoded.decode("utf-8"), created,
                 expires, sha256(encoded).hexdigest()),
            )
        return approval_id

    @contextmanager
    def _current(self) -> Iterator[str]:
        with immediate(self.conn):
            now = _timestamp(self.clock.now())
            self.conn.execute(
                "UPDATE approvals SET status = 'expired' "
                "WHERE status IN ('pending', 'approved') AND consumed = 0 AND expires_at <= ?",
                (now,),
            )
            yield now

    def list(self, status: str | None = None) -> list[sqlite3.Row]:
        if status is not None and status not in STATUSES:
            raise ApprovalError("invalid approval status")
        with self._current():
            return self.conn.execute(
                "SELECT * FROM approvals WHERE (? IS NULL OR status = ?) ORDER BY created_at, id",
                (status, status),
            ).fetchall()

    def show(self, approval_id: str) -> sqlite3.Row:
        with self._current():
            row = self._find(approval_id)
        if row is None:
            raise ApprovalError("approval not found")
        return row

    def approve(self, approval_id: str, decided_by: str) -> None:
        self._decide(approval_id, decided_by, "approved", None)

    def deny(self, approval_id: str, decided_by: str, reason: str | None = None) -> None:
        self._decide(approval_id, decided_by, "denied", reason)

    def _decide(
        self, approval_id: str, decided_by: str, status: str, reason: str | None,
    ) -> None:
        with self._current() as now:
            changed = self.conn.execute(
                """UPDATE approvals SET status = ?, decided_at = ?, decided_by = ?, reason = ?
                   WHERE id = ? AND status = 'pending'""",
                (status, now, decided_by, reason, approval_id),
            ).rowcount
        if not changed:
            raise ApprovalError("approval is missing or no longer pending")

    def consume(self, approval_id: str) -> None:
        """Record one use after verifying the approved payload's stored digest."""
        error = None
        with self._current():
            row = self._find(approval_id)
            if row is None or row["status"] != "approved" or row["consumed"]:
                error = "approval is missing, unavailable, or already consumed"
            elif not compare_digest(
                sha256(row["payload_json"].encode("utf-8")).hexdigest(),
                row["payload_sha256"],
            ):
                error = "approval payload hash mismatch"
            else:
                self.conn.execute("UPDATE approvals SET consumed = 1 WHERE id = ?", (approval_id,))
        if error is not None:
            raise ApprovalError(error)

    def _find(self, approval_id: str) -> sqlite3.Row | None:
        return self.conn.execute("SELECT * FROM approvals WHERE id = ?", (approval_id,)).fetchone()

"""Atomic spend reservations and settlement."""

import sqlite3
from datetime import UTC, datetime, timedelta
from typing import Literal

from .clock import BRISBANE, Clock, SystemClock
from .config import Job, Limits, Models
from .transport import safe_generation_id
from .ledger import immediate

Reason = Literal["run", "day", "month", "paused", "unknown_model"]


class BudgetBlocked(RuntimeError):
    def __init__(self, reason: Reason):
        self.reason = reason
        super().__init__(reason)


def _nonnegative(*values: int) -> None:
    if any(type(value) is not int or value < 0 for value in values):
        raise ValueError("expected nonnegative integers")


def worst_case_micro(input_chars: int, price_in: int, price_out: int, max_out: int) -> int:
    _nonnegative(input_chars, price_in, price_out, max_out)
    numerator = 2 * input_chars * price_in + 7 * max_out * price_out
    denominator = 7_000_000
    return (numerator + denominator - 1) // denominator


def _timestamp(now: datetime) -> str:
    if now.utcoffset() is None:
        raise ValueError("expected a timezone-aware datetime")
    return now.astimezone(UTC).isoformat(timespec="microseconds")


def _period(now: datetime, month: bool) -> tuple[str, str]:
    local = now.astimezone(BRISBANE)
    start = local.replace(hour=0, minute=0, second=0, microsecond=0)
    if month:
        start = start.replace(day=1)
        end = (start + timedelta(days=32)).replace(day=1)
    else:
        end = start + timedelta(days=1)
    return _timestamp(start), _timestamp(end)


_TOTAL = """
SELECT COALESCE(SUM(CASE
    WHEN r.state = 'held' THEN r.usd_micro
    WHEN c.status IN ('ok', 'reconciled') THEN c.usd_micro
    ELSE 0 END), 0)
FROM calls AS c JOIN reservations AS r ON r.call_id = c.id
"""


class BudgetGuard:
    def __init__(
        self, conn: sqlite3.Connection, limits: Limits, models: Models, clock: Clock | None = None
    ):
        self.conn = conn
        self.limits = limits
        self.models = models
        self.clock = clock if clock is not None else SystemClock()

    def start_run(self, run_id: str, job: Job | str) -> None:
        name = job if isinstance(job, str) else job.name
        with immediate(self.conn):
            self.conn.execute(
                "INSERT INTO runs (id, job, started_at, status) VALUES (?, ?, ?, 'running')",
                (run_id, name, _timestamp(self.clock.now())),
            )
            if isinstance(job, Job):
                _nonnegative(job.per_run_micro)
                if job.per_run_micro > self.limits.per_run_micro:
                    raise ValueError("job per-run cap exceeds global per-run cap")
                self._set_flag(f"run_cap:{run_id}", str(job.per_run_micro))
                if job.max_tier is not None:
                    if job.max_tier not in self.models.tiers:
                        raise ValueError("unknown max_tier")
                    self._set_flag(f"max_tier:{run_id}", job.max_tier)
                if job.allow_fallback:
                    self._set_flag(f"allow_fallback:{run_id}", "1")

    def can_fallback(self, run_id: str) -> bool:
        return self._flag(f"allow_fallback:{run_id}") == "1"

    def tier_allowed(self, run_id: str, tier: str) -> bool:
        tiers = list(self.models.tiers)
        maximum = self._flag(f"max_tier:{run_id}")
        return tier in tiers and (
            maximum is None or (maximum in tiers and tiers.index(tier) <= tiers.index(maximum))
        )

    def total_run(self, run_id: str, *, uncertain_only: bool = False) -> int:
        return self._total("c.run_id = ?", (run_id,), uncertain_only)

    def total_day(self, now: datetime | None = None, *, uncertain_only: bool = False) -> int:
        bounds = _period(now if now is not None else self.clock.now(), month=False)
        return self._total("c.ts >= ? AND c.ts < ?", bounds, uncertain_only)

    def total_month(self, now: datetime | None = None, *, uncertain_only: bool = False) -> int:
        bounds = _period(now if now is not None else self.clock.now(), month=True)
        return self._total("c.ts >= ? AND c.ts < ?", bounds, uncertain_only)

    def _total(self, condition: str, values: tuple[str, ...], uncertain_only: bool) -> int:
        query = _TOTAL + " WHERE " + condition
        if uncertain_only:
            query += " AND c.status = 'uncertain'"
        return self.conn.execute(query, values).fetchone()[0]

    def reserve(
        self, run_id: str, step_id: str, tier: str, model: str,
        worst_case_micro: int, client_request_id: str, *,
        retry_request_id: str | None = None, clock: Clock | None = None,
    ) -> int:
        _nonnegative(worst_case_micro)
        with immediate(self.conn):
            now = (clock or self.clock).now()
            reason = self._blocked_reason(run_id, tier, model, worst_case_micro, now)
            if reason is None:
                ts = _timestamp(now)
                call_id = self.conn.execute(
                    """INSERT INTO calls
                       (run_id, step_id, tier, model, est_usd_micro, reservation_usd_micro,
                        status, client_request_id, ts)
                       VALUES (?, ?, ?, ?, ?, ?, 'reserved', ?, ?)""",
                    (run_id, step_id, tier, model, worst_case_micro, worst_case_micro,
                     client_request_id, ts),
                ).lastrowid
                assert call_id is not None
                self.conn.execute(
                    """INSERT INTO reservations (run_id, call_id, usd_micro, state, created_at)
                       VALUES (?, ?, ?, 'held', ?)""",
                    (run_id, call_id, worst_case_micro, ts),
                )
                if retry_request_id is not None:
                    self._set_flag(f"retry_request_id:{call_id}", retry_request_id)
                return call_id
            self.conn.execute(
                "UPDATE runs SET status = 'blocked_budget', ended_at = ? WHERE id = ?",
                (_timestamp(now), run_id),
            )
        raise BudgetBlocked(reason)

    def _blocked_reason(
        self, run_id: str, tier: str, model: str, cost: int, now: datetime
    ) -> Reason | None:
        if self.is_paused():
            return "paused"
        entry = self.models.tiers.get(tier)
        if (
            not model or entry is None or entry.model != model
            or not self.tier_allowed(run_id, tier)
            or any(type(price) is not int or price < 0
                   for price in (entry.price_in_micro, entry.price_out_micro))
        ):
            return "unknown_model"
        run = self.conn.execute("SELECT status FROM runs WHERE id = ?", (run_id,)).fetchone()
        if run is None:
            raise ValueError(f"unknown run {run_id}")
        if run["status"] == "blocked_budget":
            return "run"
        job_cap = self._flag(f"run_cap:{run_id}")
        run_cap = self.limits.per_run_micro
        if job_cap is not None:
            run_cap = min(run_cap, int(job_cap))
        if self.total_run(run_id) + cost > run_cap:
            return "run"
        if self.total_day(now) + cost > self.limits.per_day_micro:
            return "day"
        if self.total_month(now) + cost > self.limits.per_month_micro:
            return "month"
        return None

    def consume(
        self, call_id: int, actual_micro: int, *,
        usage: tuple[int, int, str | None] | None = None,
    ) -> None:
        _nonnegative(actual_micro)
        with immediate(self.conn):
            self._settle(self._call(call_id), "reserved", "ok", actual_micro)
            self._record_usage(call_id, usage)

    def release(self, call_id: int) -> None:
        """Release a confirmed uncharged call or an operator-cleared hold."""
        with immediate(self.conn):
            call = self._call(call_id)
            previous = "uncertain" if call["status"] == "uncertain" else "reserved"
            self._settle(call, previous, "failed", 0)
            self._clear_flag(f"needs_review:{call_id}")

    def mark_uncertain(
        self, call_id: int, generation_id: str | None = None, *, clock: Clock | None = None,
    ) -> None:
        with immediate(self.conn):
            status = self._call(call_id)["status"]
            if status == "uncertain":
                return
            if status != "reserved":
                raise ValueError(f"cannot mark a {status} call uncertain")
            self.conn.execute(
                "UPDATE calls SET status = 'uncertain', provider_generation_id = ? WHERE id = ?",
                (safe_generation_id(generation_id), call_id),
            )
            self._set_flag(f"uncertain_since:{call_id}", _timestamp((clock or self.clock).now()))

    def uncertain_calls(self) -> list[sqlite3.Row]:
        return self.conn.execute(
            """SELECT c.id, c.provider_generation_id,
                      COALESCE(f.value, c.client_request_id) AS client_request_id
               FROM calls c LEFT JOIN flags f ON f.key = 'retry_request_id:' || c.id
               WHERE c.status = 'uncertain' ORDER BY c.id"""
        ).fetchall()

    def reconcile(
        self, call_id: int, actual_micro: int | None, *,
        usage: tuple[int, int, str | None] | None = None,
        now: datetime | None = None, skip_settled: bool = False,
    ) -> None:
        with immediate(self.conn):
            call = self._call(call_id)
            if skip_settled and call["status"] != "uncertain":
                return
            if actual_micro is not None:
                _nonnegative(actual_micro)
                self._settle(call, "uncertain", "reconciled", actual_micro, now=now)
                self._record_usage(call_id, usage)
                self._clear_flag(f"needs_review:{call_id}")
                return
            if call["status"] != "uncertain":
                raise ValueError("not-found handling requires an uncertain call")
            since = self._flag(f"uncertain_since:{call_id}") or call["ts"]
            current = now if now is not None else self.clock.now()
            if current - datetime.fromisoformat(since) >= timedelta(hours=24):
                self._set_flag(f"needs_review:{call_id}", "1")

    def _record_usage(self, call_id: int, usage: tuple[int, int, str | None] | None) -> None:
        if usage is not None:
            prompt, completion, generation_id = usage
            _nonnegative(prompt, completion)
            generation_id = safe_generation_id(generation_id)
            self.conn.execute(
                """UPDATE calls SET in_tokens = ?, out_tokens = ?,
                   provider_generation_id = COALESCE(?, provider_generation_id) WHERE id = ?""",
                (prompt, completion, generation_id, call_id),
            )

    def _settle(
        self, call: sqlite3.Row, previous: str, status: str, actual: int,
        *, now: datetime | None = None,
    ) -> None:
        if call["status"] == status and call["usd_micro"] == actual:
            return
        if call["status"] != previous:
            raise ValueError(f"cannot settle a {call['status']} call as {status}")
        call_id = call["id"]
        reserved = call["reservation_usd_micro"]
        # Keep the original hold on the call and only the consumed portion on
        # the settled reservation. The unused portion drops out of the totals.
        self.conn.execute(
            """UPDATE reservations SET usd_micro = ?, state = ?, settled_at = ?
               WHERE call_id = ?""",
            (reserved if status == "failed" else min(actual, reserved),
             "released" if status == "failed" else "consumed",
             _timestamp(now if now is not None else self.clock.now()), call_id),
        )
        self.conn.execute("UPDATE calls SET status = ?, usd_micro = ? WHERE id = ?",
                          (status, actual, call_id))
        self.conn.execute("UPDATE runs SET total_usd_micro = total_usd_micro + ? WHERE id = ?",
                          (actual, call["run_id"]))
        if actual > reserved:
            self._set_flag(f"over_reserve:{call_id}", "1")
        self._clear_flag(f"uncertain_since:{call_id}")

    def _call(self, call_id: int) -> sqlite3.Row:
        row = self.conn.execute("SELECT * FROM calls WHERE id = ?", (call_id,)).fetchone()
        if row is None:
            raise ValueError(f"unknown call {call_id}")
        return row

    def is_paused(self) -> bool:
        return self._flag("pause") == "1"

    def finish_run(self, run_id: str, status: str) -> int:
        with immediate(self.conn):
            total = self.total_run(run_id)
            # Settlement maintains the consumed total separately from uncertain holds.
            self.conn.execute(
                "UPDATE runs SET status = ?, ended_at = ? WHERE id = ?",
                (status, _timestamp(self.clock.now()), run_id),
            )
        return total

    def set_pause(self) -> None:
        with immediate(self.conn):
            self._set_flag("pause", "1")

    def clear_pause(self) -> None:
        with immediate(self.conn):
            self._clear_flag("pause")

    def _flag(self, key: str) -> str | None:
        row = self.conn.execute("SELECT value FROM flags WHERE key = ?", (key,)).fetchone()
        return row[0] if row is not None else None

    def _set_flag(self, key: str, value: str) -> None:
        self.conn.execute(
            "INSERT INTO flags VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )

    def _clear_flag(self, key: str) -> None:
        self.conn.execute("DELETE FROM flags WHERE key = ?", (key,))

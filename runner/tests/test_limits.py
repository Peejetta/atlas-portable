import multiprocessing
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from threading import Barrier

import pytest

from atlas.clock import brisbane_day_key, brisbane_month_key
from atlas.config import Job, Limits, Models, ModelTier
from atlas.ledger import connect, immediate
from atlas.limits import BudgetBlocked, BudgetGuard, worst_case_micro

NOW = datetime(2026, 11, 21, 23, 30, tzinfo=UTC)
MODELS = Models({"t1": ModelTier("mock/model", 50000, 200000, 1500)}, {})
DEFAULT = Limits(300000, 1000000, 20000000)


@dataclass
class FixedClock:
    current: datetime = NOW

    def now(self) -> datetime:
        return self.current

    def sleep(self, seconds: float) -> None:
        self.current = self.current + timedelta(seconds=seconds)


@pytest.fixture
def guard(tmp_path):
    with closing(connect(tmp_path / "ledger.sqlite")) as conn:
        result = BudgetGuard(conn, DEFAULT, MODELS, FixedClock())
        result.start_run("a", "job")
        yield result


def reserve(guard, run_id="a", cost=200000, request_id="request"):
    return guard.reserve(run_id, "step", "t1", "mock/model", cost, request_id)


def test_ledger_schema_and_rollback(guard):
    conn = guard.conn
    assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
    assert conn.execute("PRAGMA busy_timeout").fetchone()[0] > 0
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    expected = {
        "runs": "id job started_at ended_at status total_usd_micro",
        "calls": (
            "id run_id step_id tier model in_tokens out_tokens usd_micro est_usd_micro "
            "reservation_usd_micro status provider_generation_id client_request_id ts"
        ),
        "reservations": "id run_id call_id usd_micro state created_at settled_at",
        "tool_calls": "id run_id tool target bytes ok ts blocked_reason",
        "tool_hops": "tool_call_id hop target",
        "approvals": (
            "id run_id kind summary payload_json created_at expires_at status decided_at "
            "decided_by reason payload_sha256 consumed"
        ),
        "flags": "key value",
    }
    for table, columns in expected.items():
        rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
        assert [row["name"] for row in rows] == columns.split()
        assert all(row["type"] == "INTEGER" for row in rows if row["name"].endswith("_micro"))
    with pytest.raises(RuntimeError), immediate(conn):
        conn.execute("INSERT INTO flags VALUES ('probe', '1')")
        raise RuntimeError
    assert conn.execute("SELECT * FROM flags").fetchall() == []


@pytest.mark.parametrize(("chars", "expected"), [(0, 300), (1, 301), (70, 301), (71, 302)])
def test_worst_case(chars, expected):
    assert worst_case_micro(chars, 50000, 200000, 1500) == expected


def test_reserve_and_consume(guard):
    call = reserve(guard)
    conn = guard.conn
    assert tuple(conn.execute(
        "SELECT id, status, reservation_usd_micro, client_request_id FROM calls"
    ).fetchone()) == (call, "reserved", 200000, "request")
    assert tuple(conn.execute(
        "SELECT state, usd_micro, settled_at FROM reservations"
    ).fetchone()) == ("held", 200000, None)
    assert guard.total_run("a") == guard.total_day() == guard.total_month() == 200000

    guard.consume(call, 75000)
    guard.consume(call, 75000)
    assert guard.total_run("a") == guard.total_day() == guard.total_month() == 75000
    assert tuple(conn.execute("SELECT state, usd_micro FROM reservations").fetchone()) == (
        "consumed", 75000
    )
    assert tuple(conn.execute("SELECT status, usd_micro FROM calls").fetchone()) == ("ok", 75000)
    assert conn.execute("SELECT total_usd_micro FROM runs").fetchone()[0] == 75000
    reserve(guard, cost=225000, request_id="exact-fit")


def test_release_and_request_id_uniqueness(guard):
    call = reserve(guard)
    guard.release(call)
    guard.release(call)
    assert guard.total_run("a") == guard.total_day() == guard.total_month() == 0
    assert guard.conn.execute("SELECT state FROM reservations").fetchone()[0] == "released"
    assert guard.conn.execute("SELECT status FROM calls").fetchone()[0] == "failed"
    with pytest.raises(sqlite3.IntegrityError):
        reserve(guard)
    assert guard.conn.execute("SELECT COUNT(*) FROM reservations").fetchone()[0] == 1
    reserve(guard, request_id="fresh")


@pytest.mark.parametrize(("caps", "run", "reason"), [
    (Limits(300000, 1000000, 20000000), "a", "run"),
    (Limits(300000, 300000, 20000000), "b", "day"),
    (Limits(300000, 1000000, 300000), "b", "month"),
])
def test_caps_block_atomically(guard, caps, run, reason):
    guard.limits = caps
    guard.start_run("b", "job")
    reserve(guard)
    with pytest.raises(BudgetBlocked, match=reason) as exc:
        reserve(guard, run, request_id="blocked")
    assert exc.value.reason == reason
    assert guard.conn.execute("SELECT COUNT(*) FROM calls").fetchone()[0] == 1
    assert guard.conn.execute("SELECT COUNT(*) FROM reservations").fetchone()[0] == 1
    row = guard.conn.execute("SELECT status, ended_at FROM runs WHERE id = ?", (run,)).fetchone()
    assert row["status"] == "blocked_budget"
    assert row["ended_at"] is not None


def test_persisted_job_cap(guard):
    job = Job("sample", "cron", "t1", (), "markdown", "out/test", 150000, 1, 1, "require")
    guard.start_run("tight", job)
    other = BudgetGuard(guard.conn, DEFAULT, MODELS, guard.clock)
    with pytest.raises(BudgetBlocked, match="run"):
        reserve(other, "tight")


@pytest.mark.parametrize(("tier", "model", "models"), [
    ("unknown", "mock/model", MODELS),
    ("t1", "mock/other", MODELS),
    ("t1", "mock/model", Models({"t1": ModelTier("mock/model", -1, 1, 1)}, {})),
])
def test_unknown_model(guard, tier, model, models):
    guard.models = models
    with pytest.raises(BudgetBlocked, match="unknown_model"):
        guard.reserve("a", "step", tier, model, 0, "request")
    assert guard.conn.execute("SELECT COUNT(*) FROM calls").fetchone()[0] == 0


def test_brisbane_boundaries(guard):
    before = datetime(2026, 11, 30, 13, 59, 59, 999999, tzinfo=UTC)
    boundary = before + timedelta(microseconds=1)
    assert brisbane_day_key(NOW) == "2026-11-22"
    assert brisbane_month_key(boundary) == "2026-12"
    guard.clock.current = before
    reserve(guard)
    guard.start_run("b", "job")
    guard.clock.current = boundary
    assert guard.total_day() == guard.total_month() == 0
    reserve(guard, "b", request_id="new-month")
    assert guard.total_day(before) == guard.total_month(before) == 200000
    assert guard.total_day(boundary) == guard.total_month(boundary) == 200000
    assert guard.total_day(boundary + timedelta(days=1)) == 0
    assert guard.total_month(boundary + timedelta(days=1)) == 200000


def test_day_cap_uses_brisbane_date_at_2330_utc(guard):
    guard.limits = Limits(300000, 300000, 20000000)
    reserve(guard)
    previous_local_day = NOW.replace(hour=13)
    assert guard.total_day(previous_local_day) == 0
    assert guard.total_day(NOW) == 200000
    guard.clock.current = NOW + timedelta(hours=2)
    guard.start_run("b", "job")
    with pytest.raises(BudgetBlocked, match="day"):
        reserve(guard, "b", request_id="next-utc-day")


def test_pause_between_connections(tmp_path):
    path = tmp_path / "ledger.sqlite"
    with closing(connect(path)) as conn, closing(connect(path)) as other:
        operator = BudgetGuard(conn, DEFAULT, MODELS, FixedClock())
        worker = BudgetGuard(other, DEFAULT, MODELS, FixedClock())
        worker.start_run("a", "job")
        operator.set_pause()
        with pytest.raises(BudgetBlocked, match="paused"):
            reserve(worker)
        operator.clear_pause()
        worker.start_run("b", "job")
        reserve(worker, "b")


def test_uncertain_not_found_and_reconcile(guard):
    call = reserve(guard)
    guard.mark_uncertain(call)
    guard.mark_uncertain(call)
    assert guard.conn.execute("SELECT status FROM calls").fetchone()[0] == "uncertain"
    guard.limits = Limits(300000, 300000, 20000000)
    guard.start_run("b", "job")
    with pytest.raises(BudgetBlocked, match="day"):
        reserve(guard, "b", request_id="blocked")

    guard.clock.current += timedelta(hours=23, minutes=59)
    guard.reconcile(call, None)
    assert guard.total_run("a") == guard.total_day(NOW) == 200000
    flag = f"needs_review:{call}"
    assert guard.conn.execute("SELECT value FROM flags WHERE key = ?", (flag,)).fetchone() is None

    guard.clock.current += timedelta(minutes=1)
    guard.reconcile(call, None)
    assert guard.conn.execute("SELECT value FROM flags WHERE key = ?", (flag,)).fetchone()[0] == "1"
    assert guard.total_run("a") == guard.total_day(NOW) == guard.total_month() == 200000
    guard.reconcile(call, 50000)
    guard.reconcile(call, 50000)
    assert guard.total_run("a") == guard.total_day(NOW) == guard.total_month() == 50000
    assert guard.conn.execute("SELECT status FROM calls").fetchone()[0] == "reconciled"
    assert tuple(guard.conn.execute("SELECT state, usd_micro FROM reservations").fetchone()) == (
        "consumed", 50000
    )
    assert guard.conn.execute("SELECT value FROM flags WHERE key = ?", (flag,)).fetchone() is None


@pytest.mark.parametrize("uncertain", [False, True])
def test_actual_above_reserve_counts(guard, uncertain):
    call = reserve(guard)
    if uncertain:
        guard.mark_uncertain(call)
        guard.reconcile(call, 320000)
    else:
        guard.consume(call, 320000)
    assert guard.total_run("a") == guard.total_day() == guard.total_month() == 320000
    assert guard.conn.execute(
        "SELECT value FROM flags WHERE key = ?", (f"over_reserve:{call}",)
    ).fetchone()[0] == "1"
    assert guard.conn.execute("SELECT usd_micro FROM reservations").fetchone()[0] == 200000


def test_operator_clears_uncertain_hold(guard):
    call = reserve(guard)
    guard.mark_uncertain(call)
    guard.clock.current += timedelta(hours=24)
    guard.reconcile(call, None)
    guard.release(call)
    assert guard.total_run("a") == guard.total_day(NOW) == 0
    assert guard.conn.execute("SELECT COUNT(*) FROM flags").fetchone()[0] == 0


RACE_LIMITS = Limits(300000, 1000000, 20000000)
WORKERS = 4


def _seed_race(path):
    with closing(connect(path)) as conn:
        guard = BudgetGuard(conn, RACE_LIMITS, MODELS, FixedClock())
        for index in range(3):
            run_id = f"seed-{index}"
            guard.start_run(run_id, "job")
            guard.consume(reserve(guard, run_id, 250000, run_id), 250000)


def _race(path, index, barrier):
    with closing(connect(path)) as conn:
        guard = BudgetGuard(conn, RACE_LIMITS, MODELS, FixedClock())
        run_id = f"race-{index}"
        guard.start_run(run_id, "job")
        barrier.wait(timeout=15)
        try:
            reserve(guard, run_id, request_id=run_id)
            return "success"
        except BudgetBlocked as exc:
            return exc.reason


def _process_race(path, index, barrier, results):
    results.put(_race(path, index, barrier))


@pytest.mark.parametrize("processes", [True, False], ids=["spawn", "threads"])
def test_concurrent_last_reservation(tmp_path, processes):
    path = tmp_path / "ledger.sqlite"
    _seed_race(path)
    if processes:
        ctx = multiprocessing.get_context("spawn")
        barrier = ctx.Barrier(WORKERS)
        with closing(ctx.Queue()) as results:
            children = [
                ctx.Process(target=_process_race, args=(path, index, barrier, results))
                for index in range(WORKERS)
            ]
            try:
                for child in children:
                    child.start()
                outcomes = [results.get(timeout=20) for _ in children]
                for child in children:
                    child.join(timeout=10)
                    assert child.exitcode == 0
            finally:
                for child in children:
                    if child.is_alive():
                        child.terminate()
                        child.join(timeout=10)
                    child.close()
    else:
        barrier = Barrier(WORKERS)
        with ThreadPoolExecutor(max_workers=WORKERS) as pool:
            outcomes = list(pool.map(lambda index: _race(path, index, barrier), range(WORKERS)))

    assert sorted(outcomes) == ["day"] * (WORKERS - 1) + ["success"]
    with closing(connect(path)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM reservations WHERE state = 'held'").fetchone()[0] == 1
        assert BudgetGuard(conn, RACE_LIMITS, MODELS).total_day(NOW) == 950000

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from threading import Barrier

import pytest

from atlas.config import Job, Limits, Models, ModelTier
from atlas.ledger import connect
from atlas.limits import BudgetBlocked, BudgetGuard
from atlas.reconcile import reconcile_uncertain
from atlas.router import Router
from atlas.transport import (
    ChatResponse, EmptyModelAnswer, GenStats, MockTransport, PreSendError, ProviderError,
    TimeoutAfterSend, UnknownOutcome,
)

MODELS = Models({
    "t1": ModelTier("mock/first", 50_000, 200_000_000, 2_000),
    "t2": ModelTier("mock/second", 100_000, 250_000_000, 2_000),
    "t3": ModelTier("mock/third", 150_000, 290_000_000, 2_000),
    "t4": ModelTier("mock/manual", 150_000, 290_000_000, 2_000, True),
}, {"t1": "t2", "t2": "t3"})
DEFAULT = Limits(300_000, 1_000_000, 20_000_000)
MESSAGES = [{"role": "user", "content": ""}]
SUCCESS = ChatResponse("answer", "gen-test", 20, 1, 10)


@dataclass
class FixedClock:
    current: datetime = datetime(2026, 11, 21, tzinfo=UTC)

    def now(self) -> datetime:
        return self.current

    def sleep(self, seconds: float) -> None:
        self.current = self.current + timedelta(seconds=seconds)


@pytest.fixture
def guard(tmp_path):
    with closing(connect(tmp_path / "ledger.sqlite")) as conn:
        result = BudgetGuard(conn, DEFAULT, MODELS, FixedClock())
        result.start_run("run", "job")
        yield result


def call(guard, transport, *, run="run", tier="t1", max_out=1_000, models=MODELS):
    return Router(models, guard, transport, guard.clock).call(
        run, "step", tier, MESSAGES, max_out,
    )


def rows(guard, columns):
    return [tuple(row) for row in guard.conn.execute(f"SELECT {columns} FROM calls ORDER BY id")]


@pytest.mark.parametrize(("cost", "expected"), [(10, 10), (None, 201), (0, 0)])
def test_usage_and_reservation(guard, cost, expected):
    class InspectHold(MockTransport):
        def chat(self, request):
            assert rows(guard, "model, status, reservation_usd_micro, client_request_id") == [
                ("mock/first", "reserved", 200_000, request.client_request_id),
            ]
            assert guard.total_run("run") == 200_000
            return super().chat(request)

    response = ChatResponse("answer", "gen-test", 20, 1, cost)
    transport = InspectHold([response])
    assert call(guard, transport) == response
    assert rows(guard, "status, usd_micro, in_tokens, out_tokens, provider_generation_id") == [
        ("ok", expected, 20, 1, "gen-test"),
    ]
    assert guard.total_run("run") == expected
    assert tuple(guard.conn.execute("SELECT state, usd_micro FROM reservations").fetchone()) == (
        "consumed", expected,
    )
    assert len(transport.requests) == 1


@pytest.mark.parametrize("status", [400, 429, 500])
def test_definite_provider_error_releases(guard, status):
    transport = MockTransport([ProviderError(status, "error")])
    with pytest.raises(ProviderError, match=str(status)):
        call(guard, transport)
    assert rows(guard, "status") == [("failed",)]
    assert guard.total_run("run") == 0
    assert len(transport.requests) == 1


@pytest.mark.parametrize("error", [
    TimeoutAfterSend("timeout", generation_id="gen-test"),
    UnknownOutcome("unknown", generation_id="gen-test"),
    PreSendError("contradictory provider ID", generation_id="gen-test"),
    ProviderError(503, "", generation_id="gen-test"),
    KeyboardInterrupt(),
])
def test_uncertain_never_resends_and_reduces_headroom(guard, error):
    transport = MockTransport([error, SUCCESS])
    with pytest.raises(type(error)):
        call(guard, transport)
    assert rows(guard, "status, provider_generation_id") == [
        ("uncertain", getattr(error, "generation_id", None)),
    ]
    assert guard.total_run("run") == guard.total_day() == 200_000
    with pytest.raises(BudgetBlocked, match="run"):
        call(guard, transport)
    assert len(transport.requests) == 1


@pytest.mark.parametrize(("caps", "reason"), [
    (Limits(199_999, 1_000_000, 20_000_000), "run"),
    (Limits(300_000, 199_999, 20_000_000), "day"),
    (Limits(300_000, 1_000_000, 199_999), "month"),
])
def test_caps_prevent_send(guard, caps, reason):
    guard.limits = caps
    transport = MockTransport()
    with pytest.raises(BudgetBlocked, match=reason):
        call(guard, transport)
    assert transport.requests == []
    assert rows(guard, "status") == []
    assert guard.conn.execute("SELECT status FROM runs").fetchone()[0] == "blocked_budget"


@pytest.mark.parametrize(("tier", "models"), [
    ("unknown", MODELS),
    ("t4", MODELS),
    ("t1", Models({"t1": ModelTier("mock/unconfigured", 10, 10, 2000)}, {})),
    ("t1", Models({"t1": ModelTier("mock/first", -1, 10, 2000)}, {})),
])
def test_unknown_or_unavailable_model(guard, tier, models):
    transport = MockTransport()
    with pytest.raises(BudgetBlocked, match="unknown_model"):
        call(guard, transport, tier=tier, models=models)
    assert transport.requests == []


@pytest.mark.parametrize("max_out", [0, True, 2001])
def test_max_out_precedes_reservation(guard, max_out):
    transport = MockTransport()
    with pytest.raises(ValueError, match="max_out"):
        call(guard, transport, max_out=max_out)
    assert transport.requests == []
    assert rows(guard, "status") == []


@pytest.mark.parametrize("second", [SUCCESS, PreSendError("second failure")])
def test_presend_retries_once_with_same_wire_id(guard, second):
    transport = MockTransport([PreSendError("connection"), second, SUCCESS])
    if isinstance(second, PreSendError):
        with pytest.raises(PreSendError, match="second failure"):
            call(guard, transport)
    else:
        assert call(guard, transport) == SUCCESS
    assert len(transport.requests) == 2
    assert transport.requests[0].client_request_id == transport.requests[1].client_request_id
    assert rows(guard, "status") == [("failed",), ("failed" if isinstance(second, PreSendError) else "ok",)]


def test_retry_requires_fresh_budget(guard):
    class ChangedBudget(MockTransport):
        def chat(self, request):
            guard.limits = Limits(300_000, 199_999, 20_000_000)
            return super().chat(request)

    transport = ChangedBudget([PreSendError("connection"), SUCCESS])
    with pytest.raises(BudgetBlocked, match="day"):
        call(guard, transport)
    assert len(transport.requests) == 1
    assert rows(guard, "status") == [("failed",)]


def start_job(guard, *, cap=300_000, max_tier=None, allow_fallback=True):
    guard.start_run("job", Job(
        "job", "cron", "t1", (), "markdown", "out/test", cap, 1, 1, "require",
        max_tier=max_tier, allow_fallback=allow_fallback,
    ))


@pytest.mark.parametrize("second", [SUCCESS, ProviderError(500, "again")])
def test_fallback_once(guard, second):
    start_job(guard)
    transport = MockTransport([ProviderError(500, "failure"), second, SUCCESS])
    if isinstance(second, ProviderError):
        with pytest.raises(ProviderError):
            call(guard, transport, run="job")
    else:
        assert call(guard, transport, run="job") == SUCCESS
    assert [request.model for request in transport.requests] == ["mock/first", "mock/second"]
    assert len({r.client_request_id for r in transport.requests}) == 2


@pytest.mark.parametrize("case", ["no-opt-in", "max-tier", "cap", "uncertain"])
def test_fallback_restrictions(guard, case):
    start_job(
        guard, allow_fallback=case != "no-opt-in", max_tier="t1" if case == "max-tier" else None,
        cap=225_000 if case == "cap" else 300_000,
    )
    error = TimeoutAfterSend("timeout") if case == "uncertain" else ProviderError(400, "error")
    transport = MockTransport([error, SUCCESS])
    with pytest.raises(BudgetBlocked if case == "cap" else type(error)):
        call(guard, transport, run="job")
    assert len(transport.requests) == 1


def test_direct_call_obeys_max_tier(guard):
    start_job(guard, max_tier="t1")
    transport = MockTransport()
    with pytest.raises(BudgetBlocked, match="unknown_model"):
        call(guard, transport, run="job", tier="t2")
    assert transport.requests == []


def test_reconcile_missing_then_found(guard):
    transport = MockTransport([TimeoutAfterSend("timeout", generation_id="gen-test")])
    with pytest.raises(TimeoutAfterSend):
        call(guard, transport)
    clock = FixedClock(guard.clock.now() + timedelta(hours=24, microseconds=-1))
    reconcile_uncertain(guard, transport, clock)
    flag = "SELECT value FROM flags WHERE key = 'needs_review:1'"
    assert guard.conn.execute(flag).fetchone() is None
    clock.current += timedelta(microseconds=1)
    reconcile_uncertain(guard, transport, clock)
    assert guard.conn.execute(flag).fetchone()[0] == "1"
    assert guard.total_run("run") == 200_000
    transport.stats["gen-test"] = GenStats(15, 2, 50, "gen-test")
    reconcile_uncertain(guard, transport, clock)
    reconcile_uncertain(guard, transport, clock)
    assert guard.conn.execute(flag).fetchone() is None
    assert rows(guard, "status, usd_micro, in_tokens, out_tokens, provider_generation_id") == [
        ("reconciled", 50, 15, 2, "gen-test"),
    ]
    assert guard.total_run("run") == 50
    assert transport.stats_requests == ["gen-test"] * 3
    assert len(transport.requests) == 1


def test_reconcile_by_client_request_id_after_retry(guard):
    class LookupTransport(MockTransport):
        def lookup_by_client_request_id(self, client_request_id):
            assert client_request_id == transport.requests[0].client_request_id
            return GenStats(2, 3, 500, "gen-recovered")

    transport = LookupTransport([PreSendError(), TimeoutAfterSend()])
    with pytest.raises(TimeoutAfterSend):
        call(guard, transport)
    reconcile_uncertain(guard, MockTransport(), guard.clock)
    assert guard.total_run("run") == 200_000
    reconcile_uncertain(guard, transport, guard.clock)
    assert rows(guard, "status, provider_generation_id") == [
        ("failed", None), ("reconciled", "gen-recovered"),
    ]
    assert guard.total_run("run") == 500


def test_concurrent_routers_send_only_one_request(tmp_path):
    path = tmp_path / "race.sqlite"
    caps = Limits(300_000, 250_000, 20_000_000)
    barrier = Barrier(2)
    with closing(connect(path)):
        pass

    class HoldAtSend(MockTransport):
        def chat(self, request):
            barrier.wait(timeout=5)
            return super().chat(request)

    transport = HoldAtSend([SUCCESS])

    def race(run_id):
        with closing(connect(path)) as conn:
            guard = BudgetGuard(conn, caps, MODELS, FixedClock())
            guard.start_run(run_id, "job")
            try:
                call(guard, transport, run=run_id)
                return "ok"
            except BudgetBlocked as exc:
                barrier.wait(timeout=5)
                return exc.reason

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(race, ["a", "b"])) == ["day", "ok"]
    assert len(transport.requests) == 1


@pytest.mark.parametrize("fallback", ["t3", "t1"])
def test_fallback_cannot_skip_or_go_down_a_tier(guard, fallback):
    start_job(guard)
    tier = "t1" if fallback == "t3" else "t2"
    models = Models(MODELS.tiers, {tier: fallback})
    transport = MockTransport([ProviderError(500, "failure"), SUCCESS])
    with pytest.raises(ProviderError):
        call(guard, transport, run="job", tier=tier, models=models)
    assert len(transport.requests) == 1


def test_pause_prevents_router_send(guard):
    guard.set_pause()
    transport = MockTransport([SUCCESS])
    with pytest.raises(BudgetBlocked, match="paused"):
        call(guard, transport)
    assert transport.requests == []
    assert rows(guard, "status") == []


def test_failed_stats_lookup_preserves_hold(guard):
    class UnavailableStats(MockTransport):
        def generation_stats(self, generation_id):
            raise ProviderError(503, "unavailable")

    transport = UnavailableStats([TimeoutAfterSend(generation_id="gen-test")])
    with pytest.raises(TimeoutAfterSend):
        call(guard, transport)
    clock = FixedClock(guard.clock.now() + timedelta(hours=25))
    reconcile_uncertain(guard, transport, clock)
    assert guard.total_run("run") == 200_000
    assert rows(guard, "status") == [("uncertain",)]
    assert guard.conn.execute(
        "SELECT value FROM flags WHERE key = 'needs_review:1'",
    ).fetchone() is None


def _empty_answer(**overrides):
    fields = dict(
        generation_id="gen-empty", prompt_tokens=8, completion_tokens=2,
        cost_micro=15, finish_reason="length", reasoning_tokens=2,
        model="mock/first",
    )
    fields.update(overrides)
    return EmptyModelAnswer(**fields)


def test_empty_answer_settles_actual_cost(guard):
    transport = MockTransport([_empty_answer()])
    with pytest.raises(EmptyModelAnswer, match="model returned no answer") as exc:
        call(guard, transport)
    assert "finish_reason=length" in str(exc.value)
    assert "reasoning_tokens=2" in str(exc.value)
    assert rows(guard, "status, usd_micro, in_tokens, out_tokens, provider_generation_id") == [
        ("ok", 15, 8, 2, "gen-empty"),
    ]
    assert guard.total_run("run") == 15
    assert tuple(guard.conn.execute("SELECT state, usd_micro FROM reservations").fetchone()) == (
        "consumed", 15,
    )
    assert len(transport.requests) == 1
    assert transport.requests[0].reasoning == {"effort": "low"}


def test_empty_answer_without_usage_cost_uses_token_price(guard):
    transport = MockTransport([_empty_answer(cost_micro=None)])
    with pytest.raises(EmptyModelAnswer):
        call(guard, transport)
    # 8 * 50_000 + 2 * 200_000_000 = 400_400_000 / 1_000_000 rounded up = 401
    assert rows(guard, "status, usd_micro") == [("ok", 401)]


def test_empty_answer_fallback_once(guard):
    start_job(guard)
    transport = MockTransport([_empty_answer(), SUCCESS])
    assert call(guard, transport, run="job") == SUCCESS
    assert [request.model for request in transport.requests] == ["mock/first", "mock/second"]
    assert rows(guard, "status, usd_micro, model") == [
        ("ok", 15, "mock/first"),
        ("ok", 10, "mock/second"),
    ]
    assert guard.total_run("job") == 25


def test_empty_answer_fallback_respects_cap(guard):
    # t2 worst-case reservation for this call is US$0.25 (250_000 micro).
    # Settling the empty t1 reply at 15 micro leaves too little headroom.
    start_job(guard, cap=250_010)
    transport = MockTransport([_empty_answer(cost_micro=15), SUCCESS])
    with pytest.raises(BudgetBlocked, match="run"):
        call(guard, transport, run="job")
    assert len(transport.requests) == 1
    assert rows(guard, "status, usd_micro") == [("ok", 15)]

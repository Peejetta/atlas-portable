"""Offline tests for the fail-closed ATLAS live-test 24-hour guard."""

from __future__ import annotations

import importlib.util
import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / ".github" / "scripts" / "live_guard.py"
SPEC = importlib.util.spec_from_file_location("live_guard", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
guard = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(guard)

NOW = datetime(2026, 11, 21, 14, 0, 0, tzinfo=timezone.utc)
TOKEN = "test-token-not-a-secret"
BASE_ENV = {
    "GITHUB_TOKEN": TOKEN,
    "GITHUB_API_URL": "https://api.github.com",
    "GITHUB_REPOSITORY": "Peejetta/atlas-portable",
    "GITHUB_RUN_ID": "100",
    "GITHUB_RUN_NUMBER": "5",
    "GITHUB_RUN_ATTEMPT": "1",
    "ATLAS_WORKFLOW_FILE": "atlas-live-test.yml",
}


def _iso(delta: timedelta = timedelta()) -> str:
    return (NOW + delta).strftime("%Y-%m-%dT%H:%M:%SZ")


def _run(
    *,
    id: int,
    run_number: int,
    created: timedelta = timedelta(),
    status: str = "completed",
    conclusion: str | None = "success",
    run_attempt: int = 1,
) -> dict:
    payload = {
        "id": id,
        "run_number": run_number,
        "run_attempt": run_attempt,
        "status": status,
        "created_at": _iso(created),
    }
    if conclusion is not None:
        payload["conclusion"] = conclusion
    return payload


def current(**kwargs) -> dict:
    values = dict(id=100, run_number=5, created=timedelta())
    values.update(kwargs)
    return _run(**values)


class FakeResponse:
    def __init__(self, body: bytes, status: int = 200):
        self._body = body
        self.status = status

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args) -> bool:
        return False


class FakeAPI:
    def __init__(self, pages: list | dict | bytes, *, errors: list[BaseException] | None = None):
        if isinstance(pages, (dict, bytes)):
            pages = [pages]
        self.pages = pages
        self.errors = list(errors or [])
        self.calls: list[str] = []
        self.headers: list[dict] = []

    def __call__(self, request: Request, timeout=None):
        self.calls.append(request.full_url)
        self.headers.append(dict(request.header_items()))
        if self.errors:
            err = self.errors.pop(0)
            raise err
        page = 1
        if "page=" in request.full_url:
            for part in request.full_url.split("&"):
                if part.split("page=")[-1].isdigit() and "page=" in part:
                    # last page= wins; also handles ?page=
                    try:
                        page = int(part.split("page=")[-1])
                    except ValueError:
                        page = 1
            query = request.full_url.split("?", 1)[-1]
            params = dict(item.split("=", 1) for item in query.split("&") if "=" in item)
            page = int(params.get("page", "1"))
        if page < 1 or page > len(self.pages):
            payload = {"total_count": self.pages[0].get("total_count", 0), "workflow_runs": []}
        else:
            payload = self.pages[page - 1]
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        return FakeResponse(body)


def _page(runs: list[dict], total: int | None = None) -> dict:
    return {"total_count": len(runs) if total is None else total, "workflow_runs": runs}


def _eval_ok(runs, **kwargs):
    parsed = [guard.parse_run(item) for item in runs]
    return guard.evaluate(
        parsed,
        current_id=kwargs.get("current_id", 100),
        current_attempt=kwargs.get("current_attempt", 1),
        now=kwargs.get("now", NOW),
    )


def _guard(pages, env=None, now=NOW, per_page=100, errors=None, max_pages=10):
    api = FakeAPI(pages, errors=errors)
    return guard.run_guard(
        env or BASE_ENV,
        urlopen=api,
        now=now,
        per_page=per_page,
        max_pages=max_pages,
    ), api


def _main(pages, env=None, now=NOW, errors=None, per_page=100):
    api = FakeAPI(pages, errors=errors)
    out, err = io.StringIO(), io.StringIO()
    code = guard.main(
        env=env or BASE_ENV,
        urlopen=api,
        now=now,
        stdout=out,
        stderr=err,
    )
    return code, out.getvalue(), err.getvalue(), api


def test_first_ever_run_allowed():
    message, api = _guard(_page([current()]))
    assert message == "ok"
    assert len(api.calls) == 1
    assert "atlas-live-test.yml/runs" in api.calls[0]
    assert "per_page=100" in api.calls[0]


@pytest.mark.parametrize(
    "status,conclusion",
    [
        ("completed", "success"),
        ("completed", "failure"),
        ("completed", "cancelled"),
        ("completed", "timed_out"),
        ("completed", "skipped"),
        ("queued", None),
        ("in_progress", None),
        ("pending", None),
        ("waiting", None),
        ("requested", None),
        ("action_required", None),
    ],
)
def test_earlier_run_within_24h_rejected_regardless_of_status(status, conclusion):
    earlier = _run(
        id=90, run_number=4, created=timedelta(hours=-3),
        status=status, conclusion=conclusion,
    )
    with pytest.raises(guard.GuardError, match="another live-test run started"):
        _guard(_page([current(), earlier]))


def test_earlier_run_older_than_24h_allowed():
    earlier = _run(id=90, run_number=4, created=timedelta(hours=-24, seconds=-1))
    message, _api = _guard(_page([current(), earlier]))
    assert message == "ok"


def test_later_queued_dispatch_does_not_block_current():
    later = _run(
        id=110, run_number=6, created=timedelta(minutes=1),
        status="queued", conclusion=None,
    )
    message, _api = _guard(_page([later, current()]))
    assert message == "ok"


def test_queued_second_dispatch_is_rejected_when_it_starts():
    earlier = _run(
        id=100, run_number=5, created=timedelta(hours=-1),
        status="completed", conclusion="success",
    )
    env = dict(BASE_ENV, GITHUB_RUN_ID="110", GITHUB_RUN_NUMBER="6")
    later = _run(id=110, run_number=6, created=timedelta(), status="in_progress", conclusion=None)
    with pytest.raises(guard.GuardError, match="another live-test run started"):
        _guard(_page([later, earlier]), env=env)


def test_rerun_attempt_two_rejected():
    env = dict(BASE_ENV, GITHUB_RUN_ATTEMPT="2")
    with pytest.raises(guard.GuardError, match="re-runs are not allowed"):
        _guard(_page([current(run_attempt=2)]), env=env)


def test_current_run_missing_from_api_rejected():
    other = _run(id=90, run_number=4, created=timedelta(hours=-48))
    with pytest.raises(guard.GuardError, match="was not present"):
        _guard(_page([other]))


def test_api_http_500_exhausted_retries_rejected():
    err = HTTPError("https://api.github.com/x", 500, "boom", hdrs=None, fp=io.BytesIO())
    with pytest.raises(guard.GuardError, match="HTTP 500"):
        _guard(_page([current()]), errors=[err, HTTPError("https://api.github.com/x", 500, "boom", hdrs=None, fp=io.BytesIO())])


def test_api_http_500_then_success_retries():
    err = HTTPError("https://api.github.com/x", 500, "boom", hdrs=None, fp=io.BytesIO())
    message, api = _guard(_page([current()]), errors=[err])
    assert message == "ok"
    assert len(api.calls) == 2


def test_api_http_403_rejected_without_using_token_in_message():
    err = HTTPError("https://api.github.com/x", 403, "nope", hdrs=None, fp=io.BytesIO())
    with pytest.raises(guard.GuardError, match="HTTP 403") as info:
        _guard(_page([current()]), errors=[err])
    assert TOKEN not in str(info.value)


def test_api_timeout_rejected():
    with pytest.raises(guard.GuardError, match="timed out"):
        _guard(_page([current()]), errors=[TimeoutError("timed out"), TimeoutError("timed out")])


def test_api_timeout_then_success():
    message, _api = _guard(_page([current()]), errors=[TimeoutError("timed out")])
    assert message == "ok"


def test_invalid_json_rejected():
    with pytest.raises(guard.GuardError, match="non-JSON"):
        _guard([b"<!doctype html> not json"])


def test_missing_fields_rejected():
    with pytest.raises(guard.GuardError, match="missing total_count or workflow_runs"):
        _guard({"workflow_runs": [current()]})
    with pytest.raises(guard.GuardError, match="missing the 'id' field"):
        _guard(_page([{"run_number": 5, "created_at": _iso()}]))


def test_incomplete_pagination_rejected():
    first = _page([current()], total=2)
    # page 2 empty, so collected != total_count
    second = _page([], total=2)
    with pytest.raises(guard.GuardError, match="total_count does not match"):
        _guard([first, second], per_page=1)


def test_pagination_cap_exceeded_rejected():
    page = _page([current(id=100, run_number=5)], total=3)
    # each "page" would need unique ids if we returned data; cap is hit first
    # Build three pages of one run each but max_pages=2
    p1 = _page([_run(id=90, run_number=4, created=timedelta(hours=-48))], total=3)
    p2 = _page([current()], total=3)
    p3 = _page([_run(id=80, run_number=3, created=timedelta(hours=-72))], total=3)
    with pytest.raises(guard.GuardError, match="pagination exceeded"):
        _guard([p1, p2, p3], per_page=1, max_pages=2)


def test_multi_page_pagination_allowed():
    earlier = _run(id=90, run_number=4, created=timedelta(hours=-48))
    later = _run(id=110, run_number=6, created=timedelta(minutes=1), status="queued", conclusion=None)
    pages = [
        _page([later], total=3),
        _page([current()], total=3),
        _page([earlier], total=3),
    ]
    message, api = _guard(pages, per_page=1)
    assert message == "ok"
    assert len(api.calls) == 3
    assert "page=1" in api.calls[0]
    assert "page=3" in api.calls[2]


def test_unparseable_timestamp_rejected():
    bad = current()
    bad["created_at"] = "last Tuesday"
    with pytest.raises(guard.GuardError, match="could not be parsed"):
        _guard(_page([bad]))


def test_naive_timestamp_rejected():
    bad = current()
    bad["created_at"] = "2026-11-21T14:00:00"
    with pytest.raises(guard.GuardError, match="missing a timezone"):
        _guard(_page([bad]))


def test_future_created_at_rejected():
    future = current(created=timedelta(hours=2))
    with pytest.raises(guard.GuardError, match="unreasonably in the future"):
        _guard(_page([future]))


def test_missing_env_rejected():
    env = dict(BASE_ENV)
    del env["GITHUB_TOKEN"]
    with pytest.raises(guard.GuardError, match="GITHUB_TOKEN"):
        _guard(_page([current()]), env=env)


def test_http_error_is_not_url_error_with_token():
    code, out, err, api = _main(_page([current()]))
    assert code == 0
    assert "OK:" in out
    assert TOKEN not in out
    assert TOKEN not in err
    sent = api.headers[0]
    # urllib stores headers with leading capitals or title case
    auth = sent.get("Authorization") or sent.get("authorization")
    assert auth == f"Bearer {TOKEN}"


def test_main_failure_does_not_print_token():
    code, out, err, _api = _main(
        _page([current(), _run(id=90, run_number=4, created=timedelta(hours=-1))])
    )
    assert code == 1
    assert "another live-test run started" in err
    assert TOKEN not in out
    assert TOKEN not in err


def test_url_error_rejected():
    with pytest.raises(guard.GuardError, match="request failed"):
        _guard(_page([current()]), errors=[URLError("connection refused"), URLError("connection refused")])


def test_equal_run_number_tie_breaks_by_created_at_then_id():
    # Same run_number should be unusual, but an earlier created_at must still refuse.
    twin = _run(id=99, run_number=5, created=timedelta(minutes=-2))
    with pytest.raises(guard.GuardError, match="another live-test run started"):
        _eval_ok([current(), twin])


def test_evaluate_does_not_treat_current_as_other():
    assert _eval_ok([current()]) == "ok"

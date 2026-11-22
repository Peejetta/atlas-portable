"""Fail-closed 24-hour one-live-run guard for the ATLAS Actions workflow.

This script is run in GitHub Actions *after* checkout (so the reviewed
source is present) and *before* setup-python, dependency install, or any
step that receives ATLAS_OPENROUTER_DEV_KEY. It uses only the Python
standard library and the ephemeral ``GITHUB_TOKEN`` (``github.token``).
It never prints that token.

Checkout is required because the guard is a versioned, unit-tested file
in the repository. ubuntu-latest already has Python 3, so hashed pip
install is not needed for this step.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Mapping, Sequence

WINDOW = timedelta(hours=24)
HTTP_TIMEOUT_S = 10
HTTP_ATTEMPTS = 2
PER_PAGE = 100
MAX_PAGES = 10
FUTURE_SKEW = timedelta(minutes=15)
API_VERSION = "2022-11-28"

REQUIRED_ENV = (
    "GITHUB_TOKEN",
    "GITHUB_API_URL",
    "GITHUB_REPOSITORY",
    "GITHUB_RUN_ID",
    "GITHUB_RUN_NUMBER",
    "GITHUB_RUN_ATTEMPT",
    "ATLAS_WORKFLOW_FILE",
)

UrlOpen = Callable[..., Any]


class GuardError(Exception):
    """Refuse the run, or fail closed. The message must never include secrets."""


def parse_iso8601(value: Any) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise GuardError("Refused: a workflow run timestamp is missing or not a string.")
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError as exc:
        raise GuardError("Refused: a workflow run timestamp could not be parsed.") from exc
    if parsed.tzinfo is None:
        raise GuardError("Refused: a workflow run timestamp is missing a timezone.")
    return parsed.astimezone(timezone.utc)


def load_context(env: Mapping[str, str]) -> dict[str, Any]:
    missing = [name for name in REQUIRED_ENV if not str(env.get(name, "")).strip()]
    if missing:
        raise GuardError(
            "Refused: missing required environment variable(s): "
            + ", ".join(missing) + "."
        )
    try:
        run_id = int(str(env["GITHUB_RUN_ID"]).strip())
        run_number = int(str(env["GITHUB_RUN_NUMBER"]).strip())
        run_attempt = int(str(env["GITHUB_RUN_ATTEMPT"]).strip())
    except ValueError as exc:
        raise GuardError(
            "Refused: GITHUB_RUN_ID, GITHUB_RUN_NUMBER or "
            "GITHUB_RUN_ATTEMPT is not an integer."
        ) from exc
    if run_id <= 0 or run_number <= 0 or run_attempt <= 0:
        raise GuardError("Refused: run identifiers must be positive integers.")
    api = str(env["GITHUB_API_URL"]).strip().rstrip("/")
    if not api.startswith("https://"):
        raise GuardError("Refused: GITHUB_API_URL must be an https URL.")
    repo = str(env["GITHUB_REPOSITORY"]).strip()
    parts = repo.split("/")
    if len(parts) != 2 or not all(parts):
        raise GuardError("Refused: GITHUB_REPOSITORY is not in owner/repo form.")
    workflow = str(env["ATLAS_WORKFLOW_FILE"]).strip()
    if (
        not workflow
        or "/" in workflow
        or "\\" in workflow
        or ".." in workflow
        or not workflow.endswith((".yml", ".yaml"))
    ):
        raise GuardError("Refused: ATLAS_WORKFLOW_FILE is not a plain workflow filename.")
    return {
        "token": env["GITHUB_TOKEN"],
        "api": api,
        "repo": repo,
        "run_id": run_id,
        "run_number": run_number,
        "run_attempt": run_attempt,
        "workflow": workflow,
    }


def parse_run(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise GuardError("Refused: a workflow run entry is not an object.")
    for key in ("id", "run_number", "created_at"):
        if key not in raw:
            raise GuardError(f"Refused: a workflow run is missing the '{key}' field.")
    if not isinstance(raw["id"], int) or isinstance(raw["id"], bool) or raw["id"] <= 0:
        raise GuardError("Refused: a workflow run id is not a positive integer.")
    if (
        not isinstance(raw["run_number"], int)
        or isinstance(raw["run_number"], bool)
        or raw["run_number"] <= 0
    ):
        raise GuardError("Refused: a workflow run_number is not a positive integer.")
    attempt = raw.get("run_attempt", 1)
    if not isinstance(attempt, int) or isinstance(attempt, bool) or attempt <= 0:
        raise GuardError("Refused: a workflow run_attempt is not a positive integer.")
    status = raw.get("status")
    if status is not None and not isinstance(status, str):
        raise GuardError("Refused: a workflow run status is not a string.")
    return {
        "id": raw["id"],
        "run_number": raw["run_number"],
        "run_attempt": attempt,
        "created_at": parse_iso8601(raw["created_at"]),
        "status": status,
    }


def is_earlier(other: Mapping[str, Any], current: Mapping[str, Any]) -> bool:
    if other["run_number"] < current["run_number"]:
        return True
    if other["run_number"] > current["run_number"]:
        return False
    if other["created_at"] < current["created_at"]:
        return True
    if other["created_at"] > current["created_at"]:
        return False
    return other["id"] < current["id"]


def evaluate(
    runs: Sequence[Mapping[str, Any]],
    *,
    current_id: int,
    current_attempt: int,
    now: datetime,
    window: timedelta = WINDOW,
) -> str:
    if current_attempt != 1:
        raise GuardError("Refused: re-runs are not allowed for live tests.")
    current = next((run for run in runs if run["id"] == current_id), None)
    if current is None:
        raise GuardError(
            "Refused: the current workflow run was not present in the Actions API result."
        )
    if current["created_at"] - now > FUTURE_SKEW:
        raise GuardError("Refused: the current run's created_at is unreasonably in the future.")
    if now - current["created_at"] > timedelta(days=7):
        raise GuardError("Refused: the current run's created_at is unreasonably in the past.")
    cutoff = now - window
    for run in runs:
        if run["id"] == current_id:
            continue
        if is_earlier(run, current) and run["created_at"] >= cutoff:
            raise GuardError(
                "Refused: another live-test run started in the last 24 hours."
            )
    return "ok"


def _urlopen_once(request: urllib.request.Request, urlopen: UrlOpen, timeout: float) -> bytes:
    try:
        with urlopen(request, timeout=timeout) as response:
            status = getattr(response, "status", None)
            if status is not None and status != 200:
                raise GuardError(f"Refused: GitHub API returned HTTP {status}.")
            return response.read()
    except urllib.error.HTTPError as exc:
        code = getattr(exc, "code", 0)
        raise GuardError(f"Refused: GitHub API returned HTTP {code}.") from exc
    except TimeoutError as exc:
        raise GuardError("Refused: GitHub API request timed out.") from exc
    except (urllib.error.URLError, OSError, ValueError) as exc:
        reason = exc.reason if isinstance(exc, urllib.error.URLError) else exc
        name = type(reason).__name__ if not isinstance(reason, str) else type(exc).__name__
        if name in {"TimeoutError", "timeout", "timeout"} or "timed out" in str(reason).lower():
            raise GuardError("Refused: GitHub API request timed out.") from exc
        raise GuardError("Refused: GitHub API request failed.") from exc


def github_get(
    url: str,
    token: str,
    *,
    urlopen: UrlOpen,
    timeout: float = HTTP_TIMEOUT_S,
    attempts: int = HTTP_ATTEMPTS,
) -> Any:
    request = urllib.request.Request(
        url,
        method="GET",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": API_VERSION,
            "User-Agent": "atlas-live-guard",
        },
    )
    last: GuardError | None = None
    for attempt in range(1, attempts + 1):
        try:
            raw = _urlopen_once(request, urlopen, timeout)
            break
        except GuardError as exc:
            last = exc
            retryable = "timed out" in str(exc) or str(exc).endswith("HTTP 500.") or "HTTP 502." in str(exc) or "HTTP 503." in str(exc) or "HTTP 504." in str(exc)
            if not retryable or attempt >= attempts:
                raise
    else:
        raise last or GuardError("Refused: GitHub API request failed.")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise GuardError("Refused: GitHub API returned a non-UTF-8 body.") from exc
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise GuardError("Refused: GitHub API returned non-JSON.") from exc


def fetch_all_runs(
    ctx: Mapping[str, Any],
    *,
    urlopen: UrlOpen,
    per_page: int = PER_PAGE,
    max_pages: int = MAX_PAGES,
) -> list[dict[str, Any]]:
    collected: list[dict[str, Any]] = []
    seen: set[int] = set()
    total: int | None = None
    workflow = urllib.parse.quote(ctx["workflow"], safe="")
    base = f"{ctx['api']}/repos/{ctx['repo']}/actions/workflows/{workflow}/runs"
    for page in range(1, max_pages + 1):
        query = urllib.parse.urlencode({"per_page": per_page, "page": page})
        payload = github_get(f"{base}?{query}", ctx["token"], urlopen=urlopen)
        if not isinstance(payload, dict):
            raise GuardError("Refused: GitHub API result is not an object.")
        if "total_count" not in payload or "workflow_runs" not in payload:
            raise GuardError("Refused: GitHub API result is missing total_count or workflow_runs.")
        if not isinstance(payload["total_count"], int) or isinstance(payload["total_count"], bool):
            raise GuardError("Refused: GitHub API total_count is not an integer.")
        if payload["total_count"] < 0:
            raise GuardError("Refused: GitHub API total_count is negative.")
        if not isinstance(payload["workflow_runs"], list):
            raise GuardError("Refused: GitHub API workflow_runs is not a list.")
        if total is None:
            total = payload["total_count"]
        elif payload["total_count"] != total:
            raise GuardError("Refused: GitHub API total_count changed between pages.")
        for entry in payload["workflow_runs"]:
            run = parse_run(entry)
            if run["id"] in seen:
                raise GuardError("Refused: GitHub API returned a duplicate run id.")
            seen.add(run["id"])
            collected.append(run)
        if len(payload["workflow_runs"]) == 0:
            break
        if len(collected) >= total:
            break
    else:
        raise GuardError("Refused: GitHub API pagination exceeded the page cap.")
    if total is None or len(collected) != total:
        raise GuardError(
            "Refused: GitHub API total_count does not match the number of collected runs."
        )
    return collected


def run_guard(
    env: Mapping[str, str],
    *,
    urlopen: UrlOpen = urllib.request.urlopen,
    now: datetime | None = None,
    per_page: int = PER_PAGE,
    max_pages: int = MAX_PAGES,
) -> str:
    ctx = load_context(env)
    clock = now if now is not None else datetime.now(timezone.utc)
    if clock.tzinfo is None:
        raise GuardError("Refused: the guard clock is missing a timezone.")
    clock = clock.astimezone(timezone.utc)
    runs = fetch_all_runs(ctx, urlopen=urlopen, per_page=per_page, max_pages=max_pages)
    return evaluate(
        runs,
        current_id=ctx["run_id"],
        current_attempt=ctx["run_attempt"],
        now=clock,
    )


def main(
    argv: Sequence[str] | None = None,
    *,
    env: Mapping[str, str] | None = None,
    urlopen: UrlOpen = urllib.request.urlopen,
    now: datetime | None = None,
    stdout=None,
    stderr=None,
) -> int:
    del argv  # no CLI arguments; configuration comes from the environment
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    try:
        run_guard(os.environ if env is None else env, urlopen=urlopen, now=now)
    except GuardError as exc:
        print(str(exc), file=err)
        return 1
    print("OK: no earlier live-test run in the last 24 hours.", file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())

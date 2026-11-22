"""Execute the RSS, triage and Markdown brief workflow."""

import json
import re
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import urlsplit
from uuid import uuid4

from .clock import Clock, brisbane_day_key
from .config import ConfigError, Job, Limits, Models, SourceGroup
from .fetch import FetchBlocked, FetchLimits, SafeFetcher
from .throttle import HostCooldown
from .priority import prioritise
from .limits import BudgetBlocked, BudgetGuard
from .netsafe import DomainRule
from .router import Router
from .tools import ToolRegistry, wrap_untrusted
from .transport import EmptyModelAnswer, ProviderError, Transport, UnknownOutcome, describe_model_failure

_SCHEME = re.compile(r"https?://", re.IGNORECASE)
_LINK = re.compile(r"(?<!!)\[[^\[\]\n]+\]\((?:<([^<>\s]+)>|([^()<>\s]+))\)")


@dataclass(frozen=True)
class JobConfig:
    limits: Limits
    models: Models
    allowlist: dict[str, SourceGroup]
    root: Path


@dataclass(frozen=True)
class RunResult:
    run_id: str
    status: str
    total_micro: int
    reason: str | None = None
    output_path: Path | None = None


class _JobFailed(ValueError):
    pass


def gather_sources(job: Job, config: JobConfig) -> tuple[tuple[DomainRule, ...], tuple[str, ...]]:
    if tuple(step.id for step in job.steps) != ("gather", "triage", "write"):
        raise ConfigError("expected gather, triage and write steps in order")
    gather, *model_steps = job.steps
    if gather.tools != ("rss_read",) or not gather.sources or gather.prompt is not None:
        raise ConfigError("gather must use rss_read with allowlist sources")
    if any(step.tools or step.sources or not step.prompt for step in model_steps):
        raise ConfigError("triage and write require prompts and cannot use tools")
    groups = []
    for source in gather.sources:
        path, _, name = source.partition("#")
        if path != "config/allowlist.yaml" or name not in config.allowlist:
            raise ConfigError("unknown gather source group")
        groups.append(config.allowlist[name])
    return (
        tuple(dict.fromkeys(rule for group in groups for rule in group.domains)),
        tuple(dict.fromkeys(feed for group in groups for feed in group.feeds)),
    )


def _is_web_link(link: str) -> bool:
    if re.search(r"[\s\\<>\x00-\x1f\x7f]", link):
        return False
    try:
        url = urlsplit(link)
        return url.scheme in {"http", "https"} and bool(url.hostname) and "@" not in url.netloc
    except ValueError:
        return False


def _gather(
    registry: ToolRegistry, feeds: tuple[str, ...], call_limit: int, per_feed: int,
) -> tuple[list[str], dict[str, dict[str, str]]]:
    wrapped_feeds = []
    items: dict[str, dict[str, str]] = {}
    for feed in feeds[:call_limit]:
        try:
            wrapped = registry.rss_read(feed, max_items=per_feed)
        except FetchBlocked:
            continue
        wrapped_feeds.append(wrapped)
        # The registry supplies one wrapper around the serialized RSS records.
        payload = wrapped.partition(">")[2].removesuffix("</untrusted_data>")
        for item in json.loads(payload):
            if _is_web_link(item["link"]):
                items.setdefault(item["link"], item)
    if not wrapped_feeds:
        raise _JobFailed("no RSS feed succeeded")
    return wrapped_feeds, items


def _select_for_model(
    items: dict[str, dict[str, str]], job: Job,
) -> tuple[str, dict[str, dict[str, str]]]:
    """Rank items before any model call. The model only sees the kept set."""
    if job.priorities is None:
        selected = list(items.values())
    else:
        selected = prioritise(items.values(), job.priorities.terms, job.priorities.max_items)
    visible = {item["link"]: item for item in selected}
    return wrap_untrusted("prioritised_rss", json.dumps(selected, ensure_ascii=False)), visible


def _unique_object(pairs: list[tuple[str, str]]) -> dict[str, str]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def _triage(text: str, items: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    try:
        selected = json.loads(text, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        raise _JobFailed("invalid triage JSON") from None
    if (
        not isinstance(selected, list)
        or len(selected) != min(10, len(items))
        or any(
            not isinstance(row, dict) or row.keys() != {"link"}
            or not isinstance(row["link"], str) or row["link"] not in items
            for row in selected
        )
        or len({row["link"] for row in selected}) != len(selected)
    ):
        raise _JobFailed("invalid triage JSON: expected unique gathered links")
    return [items[row["link"]] for row in selected]


def _valid_brief(text: str, items: dict[str, dict[str, str]]) -> bool:
    # The prompt uses an inline-link Markdown subset so every URL can be checked.
    if re.search(r"`|~~~|\\|<!--|<\s*/?\s*[a-z][a-z0-9-]*(?=[\s>])|^ {4}|^\t",
                 text, re.IGNORECASE | re.MULTILINE):
        return False
    links = [left or right for left, right in _LINK.findall(text)]
    return (
        len(links) == len(set(links)) == 5
        and all(link in items for link in links)
        and not _SCHEME.search(_LINK.sub("", text))
        and not re.search(r"!\[|^\s*\[[^\n]+\]:", text, re.MULTILINE)
    )


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(text)
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def _output_path(job: Job, out_dir: Path, date: str) -> Path:
    relative = Path(job.output_path.replace("{date}", date))
    if relative.parts[:1] != ("out",) or len(relative.parts) != 2 or relative.suffix != ".md":
        raise ConfigError("expected a Markdown file directly under out/")
    if "{" in relative.name or "}" in relative.name:
        raise ConfigError("unknown output path placeholder")
    return out_dir / relative.name


def run_job(
    job: Job, *, config: JobConfig, conn: sqlite3.Connection, transport: Transport,
    fetcher: SafeFetcher, clock: Clock, out_dir: Path,
) -> RunResult:
    domains, feeds = gather_sources(job, config)
    destination = _output_path(job, out_dir, brisbane_day_key(clock.now()))
    guard = BudgetGuard(conn, config.limits, config.models, clock)
    run_id = uuid4().hex
    guard.start_run(run_id, job)
    status, reason, output = "failed", None, None
    try:
        if guard.is_paused():
            raise BudgetBlocked("paused")
        gather, triage, write = job.steps
        # Narrow a broader fetcher before it can follow redirects.
        limits = FetchLimits(
            max_bytes=max(fetcher.limits.max_bytes, job.max_fetch_bytes),
            timeout_seconds=fetcher.limits.timeout_seconds,
        )
        cooldown = fetcher.cooldown or HostCooldown(conn, clock)
        if (
            fetcher.allowlist != domains or fetcher.limits != limits
            or fetcher.cooldown is not cooldown
        ):
            fetcher = SafeFetcher(
                domains, fetcher.resolver, fetcher.connector, clock, limits, cooldown,
            )
        registry = ToolRegistry(job, run_id, conn, fetcher, config.root,
                                feeds=feeds, step=gather, clock=clock, cumulative_rss_bytes=True)
        _gathered, items = _gather(
            registry, feeds, job.max_tool_calls,
            job.priorities.per_feed if job.priorities is not None else 10,
        )
        router = Router(config.models, guard, transport, clock)
        selections, visible = _select_for_model(items, job)
        for step in (triage, write):
            assert step.prompt is not None
            prompt = (config.root / step.prompt).resolve()
            if not prompt.is_relative_to(config.root.resolve() / "prompts"):
                raise ConfigError("prompt must be inside prompts/")
            messages = [
                {"role": "system", "content": prompt.read_text(encoding="utf-8")},
                {"role": "user", "content": selections},
            ]
            response = router.call(run_id, step.id, step.tier, messages,
                                   config.models.tiers[step.tier].max_out)
            if step == triage:
                selected = _triage(response.text, visible)
                selections = wrap_untrusted("triaged_rss", json.dumps(selected, ensure_ascii=False))
        brief = response.text
        if not _valid_brief(brief, visible):
            rejected = destination.with_suffix(".md.rejected")
            _atomic_write(rejected, brief)
            output = rejected
            raise _JobFailed("invalid brief: expected five distinct gathered HTTP(S) links")
        _atomic_write(destination, brief)
        output = destination
        status = "ok"
    except BudgetBlocked as exc:
        status = "paused" if exc.reason == "paused" else "blocked_budget"
        reason = exc.reason
    except _JobFailed as exc:
        reason = str(exc)
    except (EmptyModelAnswer, ProviderError, UnknownOutcome) as exc:
        reason = describe_model_failure(exc)
    except (OSError, UnicodeError):
        reason = "could not read a prompt or write the brief"
    finally:
        total = guard.finish_run(run_id, status)
    return RunResult(run_id, status, total, reason, output)

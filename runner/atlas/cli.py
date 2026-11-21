"""Command-line entry point for the offline MVP runner."""

import argparse
import os
import pwd
import sqlite3
import sys
from collections.abc import Sequence
from contextlib import closing
from pathlib import Path
from typing import TextIO

from ._fixtures import recorded_transports
from .approvals import STATUSES, ApprovalError, ApprovalQueue
from .clock import Clock, SystemClock, brisbane_day_key, brisbane_month_key
from .config import ConfigError, load_allowlist, load_job, load_limits, load_models
from .fetch import SafeFetcher, https_connector, system_resolver
from .jobs import JobConfig, gather_sources, run_job
from .ledger import connect
from .limits import BudgetBlocked, BudgetGuard
from .money import from_micro
from .reconcile import reconcile_uncertain
from .transport import MockTransport, OpenRouterTransport

_ROOT = Path(__file__).resolve().parents[1]


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        # Parser messages can echo arbitrary arguments.
        self.print_usage()
        self.exit(1, "invalid command or arguments\n")

    def _print_message(self, message: str, file: TextIO | None = None) -> None:
        if message:
            self.out.write(message)


def _parser(out: TextIO) -> _Parser:
    parser = _Parser(prog="python -m atlas")

    def set_output(argparser: _Parser) -> None:
        argparser.out = out

    set_output(parser)
    parser.add_argument("--db", type=Path, default=_ROOT / "data" / "atlas.sqlite")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run")
    run.add_argument("job_yaml", type=Path)
    run.add_argument("--mock-fixtures", type=Path, metavar="DIR", help="offline dry-run fixtures")
    run.add_argument("--out-dir", type=Path, default=_ROOT / "out")
    approvals = commands.add_parser("approvals")
    actions = approvals.add_subparsers(dest="action", required=True)
    actions.add_parser("list").add_argument("--status", choices=STATUSES)
    for action in ("show", "approve", "deny"):
        subparser = actions.add_parser(action)
        subparser.add_argument("id")
        if action == "deny":
            subparser.add_argument("--reason")
    for command in ("pause", "resume", "spend", "reconcile"):
        commands.add_parser(command)
    for subparser in (*commands.choices.values(), *actions.choices.values()):
        set_output(subparser)
    return parser


def _approval(args: argparse.Namespace, queue: ApprovalQueue, out: TextIO) -> None:
    if args.action == "list":
        for row in queue.list(args.status):
            print(row["id"], row["status"], row["kind"], row["summary"], file=out)
    elif args.action == "show":
        row = queue.show(args.id)
        for field in ("id", "run_id", "kind", "summary", "status", "created_at",
                      "expires_at", "decided_at", "decided_by", "reason",
                      "payload_sha256", "consumed"):
            if row[field] is not None:
                print(f"{field} {row[field]}", file=out)
    else:
        user = pwd.getpwuid(os.geteuid()).pw_name
        if args.action == "approve":
            queue.approve(args.id, user)
            print("approved", file=out)
        else:
            queue.deny(args.id, user, args.reason)
            print("denied", file=out)


def _spend(guard: BudgetGuard, clock: Clock, out: TextIO) -> None:
    now = clock.now()
    # Keep all totals on the same ledger snapshot.
    guard.conn.execute("BEGIN")
    try:
        periods = [
            (f"Today {brisbane_day_key(now)}", guard.total_day(now),
             guard.total_day(now, uncertain_only=True)),
            (f"Month {brisbane_month_key(now)}", guard.total_month(now),
             guard.total_month(now, uncertain_only=True)),
        ]
        for (run_id,) in guard.conn.execute("SELECT id FROM runs ORDER BY id"):
            periods.append((f"Run {run_id}", guard.total_run(run_id),
                            guard.total_run(run_id, uncertain_only=True)))
    finally:
        guard.conn.rollback()
    for label, total, uncertain in periods:
        print(f"{label} US${from_micro(total):.4f} "
              f"(uncertain US${from_micro(uncertain):.4f})", file=out)


def main(
    argv: Sequence[str] | None = None, *, clock: Clock | None = None,
    out: TextIO | None = None,
) -> int:
    out = sys.stdout if out is None else out
    clock = SystemClock() if clock is None else clock
    try:
        args = _parser(out).parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)
    try:
        return _dispatch(args, clock, out)
    except (ApprovalError, BudgetBlocked) as exc:
        print(str(exc), file=out)
        return 3
    except ConfigError:
        print("invalid job or runner configuration", file=out)
        return 1
    except (OSError, sqlite3.Error):
        print("could not access the runner database or files", file=out)
        return 3


def _dispatch(args: argparse.Namespace, clock: Clock, out: TextIO) -> int:
    command = args.command
    live_enabled = os.getenv("ATLAS_ALLOW_LIVE") == "1"
    if not live_enabled and (command == "reconcile" or (
        command == "run" and args.mock_fixtures is None
    )):
        print("live transport disabled", file=out)
        return 3

    if command != "approvals":
        limits = load_limits(_ROOT / "config" / "limits.yaml")
        models = load_models(_ROOT / "config" / "models.yaml")
    if command == "run":
        job = load_job(args.job_yaml, limits, models)
        config = JobConfig(limits, models, load_allowlist(_ROOT / "config" / "allowlist.yaml"), _ROOT)
        domains, _ = gather_sources(job, config)
        if args.mock_fixtures is None:
            transport = OpenRouterTransport("OPENROUTER_API_KEY")
            resolver, connector = system_resolver, https_connector
        else:
            transport, resolver, connector = recorded_transports(args.mock_fixtures)
        fetcher = SafeFetcher(domains, resolver, connector, clock)

    if args.db == _ROOT / "data" / "atlas.sqlite":
        args.db.parent.mkdir(exist_ok=True)
    with closing(connect(args.db)) as conn:
        if command == "approvals":
            _approval(args, ApprovalQueue(conn, clock), out)
            return 0
        guard = BudgetGuard(conn, limits, models, clock)
        if command == "pause":
            guard.set_pause()
            print("paused", file=out)
        elif command == "resume":
            guard.clear_pause()
            print("resumed", file=out)
        elif command == "spend":
            _spend(guard, clock, out)
        elif command == "reconcile":
            reconcile_uncertain(guard, MockTransport(), clock)
            print("mock reconciliation complete", file=out)
        elif command == "run":
            result = run_job(job, config=config, conn=conn, transport=transport,
                             fetcher=fetcher, clock=clock, out_dir=args.out_dir)
            print(result.status + (f" ({result.reason})" if result.reason else ""), file=out)
            if result.output_path is not None:
                print(result.output_path, file=out)
            return 0 if result.status == "ok" else 3
    return 0

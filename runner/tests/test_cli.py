import os
import pwd
import subprocess
import sys
from contextlib import closing
from datetime import timedelta
from io import StringIO
from types import ModuleType

import pytest

from atlas import cli
from atlas.approvals import ApprovalQueue
from atlas.config import load_limits, load_models
from atlas.ledger import connect
from atlas.limits import BudgetBlocked, BudgetGuard
from atlas.transport import GenStats, MockTransport
from test_approvals import FixedClock


@pytest.fixture
def cli_ledger(tmp_path):
    db = tmp_path / "cli.sqlite"
    clock = FixedClock()

    def invoke(*args):
        out = StringIO()
        code = cli.main(["--db", str(db), *args], clock=clock, out=out)
        return code, out.getvalue()

    with closing(connect(db)) as conn:
        guard = BudgetGuard(conn, load_limits("config/limits.yaml"),
                            load_models("config/models.yaml"), clock)
        guard.start_run("r1", "brief")
        yield invoke, guard, clock


def test_approvals_commands(cli_ledger):
    invoke, guard, clock = cli_ledger
    queue = ApprovalQueue(guard.conn, clock)
    yes = queue.propose_action("r1", "post", "Draft one", {"message": "draft body"})
    no = queue.propose_action("r1", "post", "Draft two", {})
    code, output = invoke("approvals", "list", "--status", "pending")
    assert code == 0
    assert yes in output and no in output
    code, output = invoke("approvals", "show", yes)
    assert code == 0
    assert "summary Draft one" in output and "status pending" in output
    assert "draft body" not in output
    assert invoke("approvals", "approve", yes) == (0, "approved\n")
    assert invoke("approvals", "deny", no, "--reason", "Needs revision") == (0, "denied\n")
    assert invoke("approvals", "approve", yes)[0] == 3
    assert invoke("approvals", "show", "missing")[0] == 3
    assert invoke("approvals", "list", "--status", "pending") == (0, "")
    assert queue.show(yes)["decided_by"] == pwd.getpwuid(os.geteuid()).pw_name
    assert queue.show(no)["reason"] == "Needs revision"


def test_pause_resume_and_spend(cli_ledger):
    invoke, guard, clock = cli_ledger
    model = guard.models.tiers["t1"].model
    clock.instant -= timedelta(microseconds=1)
    old = guard.reserve("r1", "gather", "t1", model, 100_000, "prior-month")
    guard.consume(old, 40_000)
    clock.instant += timedelta(microseconds=1)
    assert invoke("pause") == (0, "paused\n")
    with pytest.raises(BudgetBlocked, match="paused"):
        guard.reserve("r1", "gather", "t1", model, 80_000, "paused-call")
    assert invoke("resume") == (0, "resumed\n")
    guard.start_run("r2", "brief")
    call = guard.reserve("r2", "gather", "t1", model, 80_000, "current-month")
    guard.mark_uncertain(call, "generation")
    assert invoke("spend") == (0,
        "Today 2026-12-01 US$0.0800 (uncertain US$0.0800)\n"
        "Month 2026-12 US$0.0800 (uncertain US$0.0800)\n"
        "Run r1 US$0.0400 (uncertain US$0.0000)\n"
        "Run r2 US$0.0800 (uncertain US$0.0800)\n")


@pytest.fixture
def job_yaml(tmp_path):
    job = tmp_path / "job.yaml"
    job.write_text("""name: brief
schedule: '0 7 * * 1'
tier: t1
steps: [{id: brief}]
output: {type: markdown, path: out/brief.md}
limits: {max_tool_calls: 2, max_fetch_bytes: 4096}
approval: {external_actions: require}
""", encoding="utf-8")
    return job


def test_usage_and_missing_m5(cli_ledger, job_yaml):
    invoke, _, _ = cli_ledger
    assert invoke("run", str(job_yaml)) == (2, "run not implemented until M5\n")
    assert invoke("run", str(job_yaml.with_name("missing.yaml")))[0] == 1
    assert invoke("approvals", "list", "--status", "invalid")[0] == 1
    assert invoke("run")[0] == 1
    assert invoke()[0] == 1


def test_run_guard_and_future_hook(cli_ledger, job_yaml, monkeypatch):
    invoke, _, clock = cli_ledger
    invocations = []
    jobs = ModuleType("atlas.jobs")

    def run_job(job, **options):
        invocations.append((job, options))

    jobs.run_job = run_job
    monkeypatch.setitem(sys.modules, "atlas.jobs", jobs)
    monkeypatch.delenv("ATLAS_ALLOW_LIVE", raising=False)
    assert invoke("run", str(job_yaml)) == (3, "live transport disabled\n")
    assert invocations == []
    monkeypatch.setenv("ATLAS_ALLOW_LIVE", "1")
    assert invoke("run", str(job_yaml))[0] == 0
    (job, options), = invocations
    assert job.name == "brief"
    assert options["clock"] is clock
    assert isinstance(options["transport"], MockTransport)


def test_reconcile_guard_then_mock(cli_ledger, monkeypatch):
    invoke, guard, _ = cli_ledger
    transport = MockTransport(stats={"generation": GenStats(1, 2, 30_000, "generation")})
    monkeypatch.setattr(cli, "MockTransport", lambda: transport)
    model = guard.models.tiers["t1"].model
    call = guard.reserve("r1", "brief", "t1", model, 80_000, "request")
    guard.mark_uncertain(call, "generation")
    monkeypatch.delenv("ATLAS_ALLOW_LIVE", raising=False)
    assert invoke("reconcile") == (3, "live transport disabled\n")
    assert transport.stats_requests == []
    monkeypatch.setenv("ATLAS_ALLOW_LIVE", "1")
    assert invoke("reconcile") == (0, "mock reconciliation complete\n")
    assert transport.stats_requests == ["generation"]
    assert guard.total_run("r1") == 30_000
    assert guard.uncertain_calls() == []


def test_module_help():
    result = subprocess.run([sys.executable, "-m", "atlas", "--help"], capture_output=True,
                            text=True, check=True)
    assert "usage: python -m atlas" in result.stdout
    assert "approvals" in result.stdout

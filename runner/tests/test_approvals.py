import json
import re
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import pytest

from atlas.approvals import ApprovalError, ApprovalQueue
from atlas.ledger import connect


@dataclass
class FixedClock:
    instant: datetime = datetime(2026, 11, 30, 14, tzinfo=UTC)

    def now(self) -> datetime:
        return self.instant

    def sleep(self, seconds: float) -> None:
        self.instant = self.instant + timedelta(seconds=seconds)


@pytest.fixture
def queue(tmp_path):
    with closing(connect(tmp_path / "ledger.sqlite")) as conn:
        conn.execute("INSERT INTO runs (id, job, started_at, status) VALUES (?, ?, ?, ?)",
                     ("r1", "brief", FixedClock().now().isoformat(), "running"))
        yield ApprovalQueue(conn, FixedClock())


def test_lifecycle_and_single_use(queue):
    approval_id = queue.propose_action("r1", "post", "Publish brief", {"text": "draft"})
    denied_id = queue.propose_action("r1", "post", "Publish brief", {"text": "draft"})
    assert re.fullmatch(r"[0-9a-f]{32}", approval_id)
    assert denied_id != approval_id
    pending = queue.show(approval_id)
    assert pending["status"] == "pending"
    assert json.loads(pending["payload_json"]) == {"text": "draft"}
    assert pending["summary"] == "Publish brief"
    assert pending["decided_at"] is None
    with pytest.raises(ApprovalError):
        queue.consume(approval_id)
    queue.approve(approval_id, "reviewer")
    approved, = queue.list("approved")
    assert approved["decided_by"] == "reviewer"
    assert datetime.fromisoformat(approved["decided_at"]) == queue.clock.now()
    assert approved["consumed"] == 0
    with pytest.raises(ApprovalError):
        queue.deny(approval_id, "reviewer", "changed my mind")
    queue.consume(approval_id)
    with pytest.raises(ApprovalError):
        queue.consume(approval_id)
    assert queue.show(approval_id)["consumed"] == 1
    queue.deny(denied_id, "reviewer", "revise first")
    assert queue.show(denied_id)["reason"] == "revise first"
    assert queue.show(denied_id)["status"] == "denied"
    with pytest.raises(ApprovalError):
        queue.approve(denied_id, "reviewer")
    with pytest.raises(ApprovalError):
        queue.consume(denied_id)


@pytest.mark.parametrize("operation", ["list", "show", "approve", "deny", "consume"])
def test_exact_expiry(queue, operation):
    approval_id = queue.propose_action("r1", "post", "Draft", {}, queue.clock)
    queue.clock.instant += timedelta(hours=48, microseconds=-1)
    assert queue.show(approval_id)["status"] == "pending"
    if operation == "consume":
        queue.approve(approval_id, "reviewer")
    queue.clock.instant += timedelta(microseconds=1)
    if operation == "list":
        assert queue.list("pending") == []
    elif operation == "show":
        assert queue.show(approval_id)["status"] == "expired"
    elif operation == "consume":
        with pytest.raises(ApprovalError):
            queue.consume(approval_id)
    else:
        with pytest.raises(ApprovalError):
            getattr(queue, operation)(approval_id, "reviewer")
    assert queue.conn.execute("SELECT status FROM approvals").fetchone()[0] == "expired"


def test_payload_tamper(queue):
    approval_id = queue.propose_action("r1", "post", "Draft", {})
    queue.approve(approval_id, "reviewer")
    queue.conn.execute("UPDATE approvals SET payload_json = 'null' WHERE id = ?", (approval_id,))
    with pytest.raises(ApprovalError, match="hash mismatch"):
        queue.consume(approval_id)
    assert queue.show(approval_id)["consumed"] == 0


@pytest.mark.parametrize("payload", [object(), float("nan"), {1, 2}, "\ud800"])
def test_invalid_json(queue, payload):
    with pytest.raises(ApprovalError, match="valid JSON"):
        queue.propose_action("r1", "post", "Draft", payload)
    assert queue.list() == []


def test_payload_byte_limit(queue):
    queue.propose_action("r1", "post", "Draft", "é" * 8191)
    with pytest.raises(ApprovalError, match="16 KB"):
        queue.propose_action("r1", "post", "Draft", "é" * 8192)


def test_external_action_is_only_a_ledger_record(queue, tmp_path):
    target = tmp_path / "must-not-exist"
    statements = []
    queue.conn.set_trace_callback(statements.append)
    approval_id = queue.propose_action("r1", "write_file", "Draft", {"path": str(target)})
    assert [sql.split()[0] for sql in statements] == ["BEGIN", "INSERT", "COMMIT"]
    assert queue.show(approval_id)["status"] == "pending"
    queue.approve(approval_id, "reviewer")
    queue.consume(approval_id)
    assert all(
        "approvals" in sql or sql.split()[0] in ("BEGIN", "COMMIT") for sql in statements
    )
    assert not target.exists()


def test_legacy_table_migration(tmp_path):
    db = tmp_path / "legacy.sqlite"
    clock = FixedClock()
    with closing(connect(db)) as conn:
        conn.execute("DROP TABLE approvals")
        conn.execute("""CREATE TABLE approvals (
            id INTEGER PRIMARY KEY, run_id TEXT, kind TEXT, payload_json TEXT,
            status TEXT, created_at TEXT, decided_at TEXT
        )""")
        conn.execute("INSERT INTO runs (id, job, started_at, status) VALUES (?, ?, ?, ?)",
                     ("r1", "brief", clock.now().isoformat(), "running"))
        conn.execute("INSERT INTO approvals VALUES (1, 'r1', 'post', '{}', 'pending', ?, NULL)",
                     (clock.now().isoformat(),))
    with closing(connect(db)) as conn:
        queue = ApprovalQueue(conn, clock)
        assert queue.show("1")["summary"] == "post"
        queue.approve("1", "reviewer")
        queue.consume("1")
        assert queue.show("1")["consumed"] == 1

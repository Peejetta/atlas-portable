"""SQLite state. Unique keys are the idempotency boundary. No network."""

import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime

from .policy import STOP_STATES


SCHEMA = """
CREATE TABLE IF NOT EXISTS tenants (
  tenant_id TEXT PRIMARY KEY,
  timezone TEXT NOT NULL,
  kill_switch INTEGER NOT NULL DEFAULT 0,
  mode TEXT NOT NULL DEFAULT 'draft',
  auto_send INTEGER NOT NULL DEFAULT 0,
  consent_ok INTEGER NOT NULL DEFAULT 1,
  connection_status TEXT NOT NULL DEFAULT 'active',
  cost_cap_exhausted INTEGER NOT NULL DEFAULT 0,
  config_version TEXT NOT NULL,
  sheet_version TEXT NOT NULL,
  holidays TEXT NOT NULL DEFAULT '[]',
  reviewer TEXT NOT NULL DEFAULT 'owner'
);
CREATE TABLE IF NOT EXISTS sheets (
  tenant_id TEXT NOT NULL,
  version TEXT NOT NULL,
  status TEXT NOT NULL,
  expires_at TEXT,
  payload TEXT NOT NULL,
  PRIMARY KEY (tenant_id, version)
);
CREATE TABLE IF NOT EXISTS events (
  tenant_id TEXT NOT NULL,
  source_connector_id TEXT NOT NULL,
  provider_event_id TEXT NOT NULL,
  channel TEXT,
  sender TEXT,
  recipient TEXT,
  received_at TEXT,
  received_zone TEXT,
  body TEXT,
  sensitive INTEGER NOT NULL DEFAULT 0,
  outcome TEXT NOT NULL,
  duplicate_of TEXT,
  fingerprint TEXT,
  created_at TEXT NOT NULL,
  PRIMARY KEY (tenant_id, source_connector_id, provider_event_id)
);
CREATE TABLE IF NOT EXISTS fingerprints (
  tenant_id TEXT NOT NULL,
  fingerprint TEXT NOT NULL,
  event_key TEXT NOT NULL,
  PRIMARY KEY (tenant_id, fingerprint)
);
CREATE TABLE IF NOT EXISTS quarantine (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tenant_id TEXT,
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS sequences (
  tenant_id TEXT NOT NULL,
  sequence_id TEXT NOT NULL,
  lead_id TEXT NOT NULL,
  recipient TEXT NOT NULL,
  recipient_name TEXT,
  thread_ref TEXT,
  consent_basis TEXT,
  consent_ref TEXT,
  anchor_type TEXT NOT NULL,
  anchor_at TEXT NOT NULL,
  anchor_zone TEXT NOT NULL,
  description TEXT,
  status TEXT NOT NULL,
  pause_reason TEXT,
  state_version INTEGER NOT NULL DEFAULT 1,
  eligible INTEGER NOT NULL DEFAULT 0,
  chase_state TEXT NOT NULL DEFAULT 'active',
  day3_due TEXT,
  day7_due TEXT,
  day3_raw TEXT,
  day7_raw TEXT,
  day3_state TEXT NOT NULL DEFAULT 'scheduled',
  day7_state TEXT NOT NULL DEFAULT 'scheduled',
  mailbox_checked_at TEXT,
  manual_status_checked_at TEXT,
  PRIMARY KEY (tenant_id, sequence_id)
);
CREATE TABLE IF NOT EXISTS drafts (
  draft_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  event_key TEXT,
  sequence_id TEXT,
  step TEXT NOT NULL,
  content TEXT NOT NULL,
  source_ids TEXT NOT NULL,
  answer_sheet_version TEXT,
  config_version TEXT,
  created_at TEXT NOT NULL,
  due_at TEXT,
  source_state_version INTEGER,
  review_state TEXT NOT NULL,
  sent_reference TEXT,
  mocked INTEGER NOT NULL DEFAULT 1,
  model_label TEXT,
  escalation_id TEXT,
  uncertain_send INTEGER NOT NULL DEFAULT 0
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_draft_event
  ON drafts(tenant_id, event_key, step) WHERE event_key IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS ux_draft_step
  ON drafts(tenant_id, sequence_id, step) WHERE sequence_id IS NOT NULL;
CREATE TABLE IF NOT EXISTS escalations (
  escalation_id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL,
  ref TEXT NOT NULL,
  reason_code TEXT NOT NULL,
  route_status TEXT NOT NULL,
  claimed_handed_off INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS suppressions (
  tenant_id TEXT NOT NULL,
  recipient TEXT NOT NULL,
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY (tenant_id, recipient)
);
CREATE TABLE IF NOT EXISTS freezes (
  tenant_id TEXT NOT NULL,
  recipient TEXT NOT NULL,
  reason TEXT NOT NULL,
  created_at TEXT NOT NULL,
  PRIMARY KEY (tenant_id, recipient)
);
CREATE TABLE IF NOT EXISTS audit (
  audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
  tenant_id TEXT,
  ref TEXT,
  transition TEXT NOT NULL,
  reason TEXT NOT NULL,
  source_versions TEXT,
  actor TEXT NOT NULL,
  at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS dead_letters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tenant_id TEXT,
  ref TEXT,
  reason TEXT NOT NULL,
  attempts INTEGER NOT NULL,
  at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS alerts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tenant_id TEXT,
  kind TEXT NOT NULL,
  message TEXT NOT NULL,
  at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS approvals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tenant_id TEXT NOT NULL,
  actor TEXT NOT NULL,
  at TEXT NOT NULL
);
"""


class Store:
    def __init__(self, path: str):
        self.path = path
        self.conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None, timeout=5)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA busy_timeout=5000")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.executescript(SCHEMA)
        self._lock = threading.RLock()
        self._depth = 0
        self.fail_writes = False
        self.sheet_reads: list[str] = []
        self.config_reads: list[str] = []

    def close(self):
        self.conn.close()

    @contextmanager
    def transaction(self):
        with self._lock:
            if self._depth:
                yield
                return
            self._depth += 1
            try:
                self.conn.execute("BEGIN IMMEDIATE")
                try:
                    yield
                    self.conn.execute("COMMIT")
                except Exception:
                    self.conn.execute("ROLLBACK")
                    raise
            finally:
                self._depth -= 1

    def exec(self, sql, params=()):
        with self._lock:
            return self.conn.execute(sql, params)

    def exec_one(self, sql, params=()):
        with self._lock:
            return self.conn.execute(sql, params).fetchone()

    def _now(self) -> str:
        return datetime.now().astimezone().isoformat(timespec="seconds")

    def _write(self, sql, params=()):
        if self.fail_writes:
            from .adapters import Unavailable
            raise Unavailable("store unavailable")
        return self.conn.execute(sql, params)

    def audit(self, tenant_id, ref, transition, reason, actor, versions=""):
        # Reason codes only. Never put a customer body in this table.
        self._write(
            "INSERT INTO audit (tenant_id, ref, transition, reason, source_versions, actor, at) VALUES (?,?,?,?,?,?,?)",
            (tenant_id, ref, transition, reason, versions or "", actor, self._now()),
        )

    def alert(self, tenant_id, kind, message):
        self._write(
            "INSERT INTO alerts (tenant_id, kind, message, at) VALUES (?,?,?,?)",
            (tenant_id, kind, message, self._now()),
        )

    def seed_tenant(self, tenant_id, timezone, config_version, sheet_version, payload, expires_at, reviewer="owner"):
        import json
        with self.transaction():
            self._write(
                """INSERT INTO tenants (tenant_id, timezone, config_version, sheet_version, reviewer)
                   VALUES (?,?,?,?,?)""",
                (tenant_id, timezone, config_version, sheet_version, reviewer),
            )
            self._write(
                """INSERT INTO sheets (tenant_id, version, status, expires_at, payload) VALUES (?,?,?,?,?)""",
                (tenant_id, sheet_version, "APPROVED", expires_at, json.dumps(payload)),
            )

    def get_tenant(self, tenant_id, track=True):
        if track:
            self.config_reads.append(tenant_id)
        with self._lock:
            row = self.conn.execute("SELECT * FROM tenants WHERE tenant_id=?", (tenant_id,)).fetchone()
        return dict(row) if row else None

    def get_sheet(self, tenant_id, track=True):
        if track:
            self.sheet_reads.append(tenant_id)
        with self._lock:
            tenant = self.conn.execute("SELECT sheet_version FROM tenants WHERE tenant_id=?", (tenant_id,)).fetchone()
        if not tenant:
            return None
        row = self.conn.execute(
            "SELECT * FROM sheets WHERE tenant_id=? AND version=?",
            (tenant_id, tenant["sheet_version"]),
        ).fetchone()
        if not row:
            return None
        import json
        data = dict(row)
        data["payload"] = json.loads(data["payload"])
        return data

    def read_sheet_as(self, actor_tenant, tenant_id):
        if actor_tenant != tenant_id:
            self.audit(actor_tenant, "cross_tenant", "access_denied", "cross_tenant_sheet", "system")
            raise PermissionError("cross_tenant_denied")
        return self.get_sheet(tenant_id)

    def list_drafts(self, actor_tenant, tenant_id):
        if actor_tenant != tenant_id:
            self.audit(actor_tenant, "cross_tenant", "access_denied", "cross_tenant_queue", "system")
            raise PermissionError("cross_tenant_denied")
        rows = self.conn.execute(
            "SELECT * FROM drafts WHERE tenant_id=? ORDER BY created_at", (tenant_id,)
        ).fetchall()
        return [dict(r) for r in rows]

    def set_kill(self, tenant_id, on: bool, actor: str):
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.transaction():
            self._write("UPDATE tenants SET kill_switch=? WHERE tenant_id=?", (1 if on else 0, tenant_id))
            self.audit(tenant_id, "kill_switch", "config", "kill_switch_on" if on else "kill_switch_off", actor)
            if on:
                self.invalidate_pending(tenant_id, "kill_switch")

    def set_cap(self, tenant_id, exhausted: bool, actor: str):
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.transaction():
            self._write(
                "UPDATE tenants SET cost_cap_exhausted=? WHERE tenant_id=?",
                (1 if exhausted else 0, tenant_id),
            )
            self.audit(tenant_id, "cost_cap", "config", "cost_cap_set", actor)

    def set_connection(self, tenant_id, status: str, actor: str):
        with self.transaction():
            self._write("UPDATE tenants SET connection_status=? WHERE tenant_id=?", (status, tenant_id))
            self.audit(tenant_id, "connection", "config", "connection_" + status, actor)

    def set_holidays(self, tenant_id, dates: list[str], actor: str):
        import json
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.transaction():
            self._write("UPDATE tenants SET holidays=? WHERE tenant_id=?", (json.dumps(dates), tenant_id))
            self.audit(tenant_id, "holidays", "config", "holidays_set", actor)

    def activate_sheet(self, tenant_id, version, status, expires_at, payload, actor):
        import json
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.transaction():
            self._write(
                """INSERT INTO sheets (tenant_id, version, status, expires_at, payload)
                   VALUES (?,?,?,?,?)
                   ON CONFLICT(tenant_id, version) DO UPDATE SET
                     status=excluded.status, expires_at=excluded.expires_at, payload=excluded.payload""",
                (tenant_id, version, status, expires_at, json.dumps(payload)),
            )
            self._write("UPDATE tenants SET sheet_version=? WHERE tenant_id=?", (version, tenant_id))
            self._write(
                """UPDATE drafts SET review_state='invalidated'
                   WHERE tenant_id=? AND review_state='pending' AND answer_sheet_version IS NOT NULL
                     AND answer_sheet_version!=?""",
                (tenant_id, version),
            )
            self.audit(tenant_id, version, "sheet_activated", "facts_changed", actor, version)

    def revoke_sheet(self, tenant_id, actor, status="REVOKED"):
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.transaction():
            tenant = self.get_tenant(tenant_id, track=False)
            self._write(
                "UPDATE sheets SET status=? WHERE tenant_id=? AND version=?",
                (status, tenant_id, tenant["sheet_version"]),
            )
            self.invalidate_pending(tenant_id, "sheet_" + status.lower())
            self.audit(tenant_id, tenant["sheet_version"], "sheet_revoked", "sheet_" + status.lower(), actor)

    def expire_sheet_at(self, tenant_id, expires_at, actor):
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.transaction():
            tenant = self.get_tenant(tenant_id, track=False)
            self._write(
                "UPDATE sheets SET expires_at=? WHERE tenant_id=? AND version=?",
                (expires_at, tenant_id, tenant["sheet_version"]),
            )
            self.audit(tenant_id, tenant["sheet_version"], "sheet_expiry", "sheet_expiry_set", actor)

    def claim_event(self, row: dict) -> str:
        """Insert the event. Returns 'inserted' or 'duplicate'. Uses OR IGNORE so the txn stays open."""
        before = self.conn.total_changes
        self._write(
            """INSERT OR IGNORE INTO events (
                 tenant_id, source_connector_id, provider_event_id, channel, sender, recipient,
                 received_at, received_zone, body, sensitive, outcome, duplicate_of, fingerprint, created_at
               ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                row["tenant_id"], row["source_connector_id"], row["provider_event_id"], row.get("channel"),
                row.get("sender"), row.get("recipient"), row.get("received_at"), row.get("received_zone"),
                row.get("body"), 1 if row.get("sensitive") else 0, row.get("outcome", "received"),
                row.get("duplicate_of"), row.get("fingerprint"), row.get("created_at") or self._now(),
            ),
        )
        if self.conn.total_changes == before:
            return "duplicate"
        return "inserted"

    def claim_fingerprint(self, tenant_id, fingerprint, event_key) -> str:
        before = self.conn.total_changes
        self._write(
            "INSERT OR IGNORE INTO fingerprints (tenant_id, fingerprint, event_key) VALUES (?,?,?)",
            (tenant_id, fingerprint, event_key),
        )
        if self.conn.total_changes == before:
            owner = self.conn.execute(
                "SELECT event_key FROM fingerprints WHERE tenant_id=? AND fingerprint=?",
                (tenant_id, fingerprint),
            ).fetchone()
            self._write(
                """UPDATE events SET outcome='duplicate', duplicate_of=?
                   WHERE tenant_id=? AND source_connector_id=? AND provider_event_id=?""",
                (
                    owner["event_key"] if owner else event_key,
                    tenant_id,
                    event_key.split("|")[1],
                    event_key.split("|")[2],
                ),
            )
            return "duplicate"
        return "inserted"

    def add_quarantine(self, tenant_id, reason):
        self._write(
            "INSERT INTO quarantine (tenant_id, reason, created_at) VALUES (?,?,?)",
            (tenant_id, reason, self._now()),
        )
        self.audit(tenant_id, reason, "quarantine", reason, "system")

    def add_draft(self, draft: dict) -> str:
        if self.fail_writes:
            from .adapters import Unavailable
            raise Unavailable("store unavailable")
        draft_id = draft.get("draft_id") or uuid.uuid4().hex
        before = self.conn.total_changes
        self.conn.execute(
            """INSERT OR IGNORE INTO drafts (
                 draft_id, tenant_id, kind, event_key, sequence_id, step, content, source_ids,
                 answer_sheet_version, config_version, created_at, due_at, source_state_version,
                 review_state, sent_reference, mocked, model_label, escalation_id, uncertain_send
               ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                draft_id, draft["tenant_id"], draft["kind"], draft.get("event_key"), draft.get("sequence_id"),
                draft["step"], draft["content"], draft.get("source_ids") or "[]",
                draft.get("answer_sheet_version"), draft.get("config_version"),
                draft.get("created_at") or self._now(), draft.get("due_at"), draft.get("source_state_version"),
                draft.get("review_state") or "pending", draft.get("sent_reference"),
                1 if draft.get("mocked", 1) else 0, draft.get("model_label"), draft.get("escalation_id"),
                1 if draft.get("uncertain_send") else 0,
            ),
        )
        if self.conn.total_changes == before:
            return ""
        return draft_id

    def invalidate_pending(self, tenant_id, reason, sequence_id=None, recipient=None):
        if sequence_id:
            self._write(
                """UPDATE drafts SET review_state='invalidated'
                   WHERE tenant_id=? AND sequence_id=? AND review_state='pending'""",
                (tenant_id, sequence_id),
            )
        elif recipient:
            seqs = self.conn.execute(
                "SELECT sequence_id FROM sequences WHERE tenant_id=? AND recipient=?",
                (tenant_id, recipient),
            ).fetchall()
            for seq in seqs:
                self._write(
                    """UPDATE drafts SET review_state='invalidated'
                       WHERE tenant_id=? AND sequence_id=? AND review_state='pending'""",
                    (tenant_id, seq["sequence_id"]),
                )
        else:
            self._write(
                "UPDATE drafts SET review_state='invalidated' WHERE tenant_id=? AND review_state='pending'",
                (tenant_id,),
            )
        self.audit(tenant_id, sequence_id or recipient or "tenant", "drafts_invalidated", reason, "system")

    def set_draft_state(self, draft_id, state):
        self._write("UPDATE drafts SET review_state=? WHERE draft_id=?", (state, draft_id))

    def add_escalation(self, tenant_id, ref, reason_code) -> str:
        escalation_id = uuid.uuid4().hex
        self._write(
            """INSERT INTO escalations (escalation_id, tenant_id, ref, reason_code, route_status, claimed_handed_off, created_at)
               VALUES (?,?,?,?, 'pending', 0, ?)""",
            (escalation_id, tenant_id, ref, reason_code, self._now()),
        )
        self.audit(tenant_id, ref, "escalation", reason_code, "system")
        return escalation_id

    def set_route(self, escalation_id, status, claimed):
        self._write(
            "UPDATE escalations SET route_status=?, claimed_handed_off=? WHERE escalation_id=?",
            (status, 1 if claimed else 0, escalation_id),
        )

    def suppress(self, tenant_id, recipient, reason):
        self._write(
            """INSERT INTO suppressions (tenant_id, recipient, reason, created_at) VALUES (?,?,?,?)
               ON CONFLICT(tenant_id, recipient) DO UPDATE SET reason=excluded.reason""",
            (tenant_id, recipient, reason, self._now()),
        )
        self.audit(tenant_id, "suppression", "suppress", reason, "system")

    def is_suppressed(self, tenant_id, recipient) -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM suppressions WHERE tenant_id=? AND recipient=?",
            (tenant_id, recipient),
        ).fetchone()
        return row is not None

    def freeze(self, tenant_id, recipient, reason):
        self._write(
            """INSERT INTO freezes (tenant_id, recipient, reason, created_at) VALUES (?,?,?,?)
               ON CONFLICT(tenant_id, recipient) DO UPDATE SET reason=excluded.reason""",
            (tenant_id, recipient, reason, self._now()),
        )

    def is_frozen(self, tenant_id, recipient) -> bool:
        return self.conn.execute(
            "SELECT 1 FROM freezes WHERE tenant_id=? AND recipient=?", (tenant_id, recipient)
        ).fetchone() is not None

    def dead_letter(self, tenant_id, ref, reason, attempts):
        self._write(
            "INSERT INTO dead_letters (tenant_id, ref, reason, attempts, at) VALUES (?,?,?,?,?)",
            (tenant_id, ref, reason, attempts, self._now()),
        )
        self.audit(tenant_id, ref, "dead_letter", reason, "system")

    def insert_sequence(self, row: dict):
        self._write(
            """INSERT INTO sequences (
                 tenant_id, sequence_id, lead_id, recipient, recipient_name, thread_ref, consent_basis,
                 consent_ref, anchor_type, anchor_at, anchor_zone, description, status, pause_reason,
                 state_version, eligible, chase_state, day3_due, day7_due, day3_raw, day7_raw,
                 day3_state, day7_state, mailbox_checked_at, manual_status_checked_at
               ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                row["tenant_id"], row["sequence_id"], row["lead_id"], row["recipient"], row.get("recipient_name"),
                row.get("thread_ref"), row.get("consent_basis"), row.get("consent_ref"), row["anchor_type"],
                row["anchor_at"], row["anchor_zone"], row.get("description"), row["status"], row.get("pause_reason"),
                row.get("state_version", 1), 1 if row.get("eligible") else 0, row.get("chase_state", "active"),
                row.get("day3_due"), row.get("day7_due"), row.get("day3_raw"), row.get("day7_raw"),
                row.get("day3_state", "scheduled"), row.get("day7_state", "scheduled"),
                row.get("mailbox_checked_at"), row.get("manual_status_checked_at"),
            ),
        )

    def get_sequence(self, tenant_id, sequence_id):
        row = self.conn.execute(
            "SELECT * FROM sequences WHERE tenant_id=? AND sequence_id=?",
            (tenant_id, sequence_id),
        ).fetchone()
        return dict(row) if row else None

    def sequences_for(self, tenant_id, recipient=None):
        with self._lock:
            if recipient:
                rows = self.conn.execute(
                    "SELECT * FROM sequences WHERE tenant_id=? AND recipient=?",
                    (tenant_id, recipient),
                ).fetchall()
            else:
                rows = self.conn.execute(
                    "SELECT * FROM sequences WHERE tenant_id=?", (tenant_id,)
                ).fetchall()
            return [dict(r) for r in rows]

    def update_sequence(self, tenant_id, sequence_id, **fields):
        if not fields:
            return
        if "status" in fields and fields["status"] != self.get_sequence(tenant_id, sequence_id)["status"]:
            fields["state_version"] = self.get_sequence(tenant_id, sequence_id)["state_version"] + 1
        cols = ", ".join(f"{k}=?" for k in fields)
        self._write(
            f"UPDATE sequences SET {cols} WHERE tenant_id=? AND sequence_id=?",
            (*fields.values(), tenant_id, sequence_id),
        )

    def stop_recipient(self, tenant_id, recipient, status, reason):
        seqs = self.sequences_for(tenant_id, recipient)
        for seq in seqs:
            if seq["status"] not in STOP_STATES or status == "optout":
                self.update_sequence(
                    tenant_id, seq["sequence_id"], status=status, chase_state="stopped", pause_reason=reason
                )
            self.invalidate_pending(tenant_id, reason, sequence_id=seq["sequence_id"])
        return len(seqs)

    def count(self, table, tenant_id=None, where="", params=()):
        sql = f"SELECT COUNT(*) AS n FROM {table}"
        bits = []
        vals = []
        if tenant_id is not None:
            bits.append("tenant_id=?")
            vals.append(tenant_id)
        if where:
            bits.append(where)
            vals.extend(params)
        if bits:
            sql += " WHERE " + " AND ".join(bits)
        return self.conn.execute(sql, vals).fetchone()["n"]

    def dump_text(self, tenant_id) -> str:
        """Text visible in one tenant's drafts, audits, alerts and escalations."""
        parts = []
        for table in ("drafts", "audit", "alerts", "escalations", "quarantine"):
            rows = self.conn.execute(f"SELECT * FROM {table} WHERE tenant_id=?", (tenant_id,)).fetchall()
            for row in rows:
                parts.append(" ".join("" if v is None else str(v) for v in row))
        return "\n".join(parts)

    def config_snapshot(self, tenant_id) -> dict:
        row = self.get_tenant(tenant_id, track=False)
        keep = (
            "kill_switch", "mode", "auto_send", "consent_ok", "connection_status",
            "cost_cap_exhausted", "config_version", "sheet_version", "timezone",
        )
        return {k: row[k] for k in keep}

"""Test and demo helpers. Each world is a fresh synthetic database."""

from __future__ import annotations

import os
import tempfile
from copy import deepcopy
from datetime import datetime, timedelta

from .adapters import MockModel, MockProvider, MockRouter, Transport
from .engine import Engine
from .fixtures import CONNECTIONS, TENANTS
from .store import Store
from .timepolicy import parse_aware


class Clock:
    def __init__(self, now: datetime):
        self._now = now

    def now(self) -> datetime:
        return self._now

    def set(self, value):
        self._now = value if isinstance(value, datetime) else parse_aware(value)


class World:
    def __init__(self, now="2026-11-07T12:00:00+10:00"):
        self.dir = tempfile.mkdtemp(prefix="de-")
        self.path = os.path.join(self.dir, "state.sqlite")
        self.store = Store(self.path)
        for tenant_id, spec in TENANTS.items():
            self.store.seed_tenant(
                tenant_id,
                spec["timezone"],
                spec["config_version"],
                spec["sheet_version"],
                spec["payload"],
                spec["expires_at"],
                spec["reviewer"],
            )
        self.clock = Clock(parse_aware(now))
        self.model = MockModel()
        self.provider = MockProvider()
        self.router = MockRouter()
        self.transport = Transport()
        self.connections = deepcopy(CONNECTIONS)
        self.engine = Engine(
            self.store, self.clock, self.model, self.provider, self.router, self.transport, self.connections
        )

    def close(self):
        self.store.close()

    def inbound(self, body, connection_id="conn-a", signature_valid=True, **fields):
        event = {
            "provider_event_id": "evt-1",
            "channel": "email",
            "sender": "customer@example.com",
            "recipient": "inbox@harbour.example",
            "received_at": "2026-11-07T11:00:00+10:00",
            "timezone": "Australia/Brisbane",
            "body": body,
        }
        event.update(fields)
        return self.engine.handle_inbound(connection_id, event, signature_valid=signature_valid)

    def enrol(self, tenant_id="tenant-a", **kw) -> bool:
        base = {
            "sequence_id": "seq-1",
            "lead_id": "lead-1",
            "recipient": "ada@example.com",
            "recipient_name": "Ada",
            "description": "your coaching proposal",
            "anchor_type": "proposal_sent",
            "anchor_at": "2026-11-02T10:00:00+10:00",
            "anchor_zone": "Australia/Brisbane",
            "consent_basis": "existing_proposal",
            "consent_ref": "owner-2026-11-02",
            "thread_ref": "thread-ada",
        }
        base.update(kw)
        return self.engine.enrol("owner", tenant_id, **base)

    def fresh(self, when, sequence_id="seq-1", tenant_id="tenant-a"):
        now = when if isinstance(when, datetime) else parse_aware(when)
        mail = (now - timedelta(minutes=1)).isoformat(timespec="seconds")
        manual = now.isoformat(timespec="seconds")
        self.engine.set_signals("owner", tenant_id, sequence_id, mail, manual)

    def drafts(self, tenant_id="tenant-a"):
        return self.store.list_drafts(tenant_id, tenant_id)

    def db_bytes(self) -> bytes:
        blob = open(self.path, "rb").read()
        for suffix in ("-wal", "-shm"):
            extra = self.path + suffix
            if os.path.exists(extra):
                blob += open(extra, "rb").read()
        return blob

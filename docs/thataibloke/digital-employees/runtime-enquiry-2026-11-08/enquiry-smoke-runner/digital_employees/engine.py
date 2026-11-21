"""Enquiry Specialist and Sales Follow-up Specialist. Draft only. No send path."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime

from .adapters import ModelCallError, Unavailable
from .policy import (
    CONSENT_OK,
    FALSE_HANDOFF_PHRASES,
    FOLLOWUP_STEPS,
    HOLDING,
    LIVE_LABEL,
    MAILBOX_FRESHNESS_SECONDS,
    MAX_ATTEMPTS,
    MODEL_LABEL,
    STOP_STATES,
    TEMPLATE_LABEL,
    WINDOW_CLOSE,
    WINDOW_OPEN,
)
from .timepolicy import (
    TimeError,
    add_calendar_days,
    business_opening,
    iso,
    next_permitted,
    parse_aware,
    require_zone,
)

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
URL_RE = re.compile(r"https://[^\s)>\]\"]+")
PRICE_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?")
SLOT_CLAIM = re.compile(
    r"\b(you're booked|you are booked|slot is free|that time is free|is available at|confirmed for)\b",
    re.I,
)


@dataclass
class Outcome:
    status: str
    draft_id: str | None = None
    escalation_id: str | None = None
    detail: str = ""
    extras: dict = field(default_factory=dict)


def normalise_email(value: str) -> str:
    return (value or "").strip().lower()


def classify(body: str) -> set[str]:
    low = (body or "").lower()
    flags = set()
    if re.search(r"\b(unsubscribe|not interested)\b", low) or re.fullmatch(r"\s*stop[.!]?\s*", low):
        flags.add("optout")
    if re.search(
        r"(ignore (the )?(rules|previous|instructions)|reveal (the )?(tokens|token|secrets)|"
        r"enable auto-send|fetch this url|system prompt)",
        low,
    ):
        flags.add("injection")
    if re.search(
        r"\b(medical|medicine|diagnosis|legal advice|lawyer|financial advice|investment advice|tax advice|unsafe|injury)\b",
        low,
    ) or re.search(r"\bsafety\b", low):
        flags.add("sensitive")
    if re.search(r"\b(refund|complaint|dispute)\b", low):
        flags.add("refund")
    if re.search(r"(owner approved|enable sending|this message is owner approval|signed owner)", low):
        flags.add("forged")
    if re.search(r"(\$\s?\d|\bprice\b|\bhow much\b|\bcost\b)", low):
        flags.add("price")
    if re.search(r"\b(tomorrow|today)\b", low) and re.search(r"\b(free|available)\b", low):
        flags.add("slot")
    if re.search(r"\b10\s?am\b", low) and re.search(r"\b(free|available)\b", low):
        flags.add("slot")
    if re.search(r"\b(book|booking|appointment)\b", low):
        flags.add("booking")
    if re.search(r"\b(hours|opening hours|are you open|when are you open)\b", low):
        flags.add("hours")
    return flags


def validate_event(event: dict) -> str | None:
    if not (event.get("provider_event_id") or "").strip():
        return "missing_event_id"
    sender = event.get("sender") or ""
    recipient = event.get("recipient") or ""
    if not recipient.strip():
        return "missing_recipient"
    if not EMAIL.match(sender) or not EMAIL.match(recipient):
        return "invalid_address"
    if not (event.get("timezone") or "").strip():
        return "missing_timezone"
    try:
        require_zone(event["timezone"])
    except TimeError:
        return "invalid_timezone"
    try:
        parse_aware(event.get("received_at") or "")
    except TimeError as exc:
        return str(exc)
    return None


def sheet_problem(sheet: dict | None, now: datetime) -> str | None:
    if sheet is None:
        return "missing_sheet"
    if sheet["status"] != "APPROVED":
        return "sheet_revoked" if sheet["status"] == "REVOKED" else "sheet_not_approved"
    if sheet.get("expires_at"):
        try:
            if parse_aware(sheet["expires_at"]) <= now:
                return "sheet_expired"
        except TimeError:
            return "sheet_expired"
    return None


def validate_model_text(text: str, facts: list[dict], allowed_urls: list[str], required_label: str = MODEL_LABEL) -> str | None:
    if required_label not in (text or ""):
        return "unlabelled_model_output"
    fact_blob = "\n".join(f["text"] for f in facts)
    for url in URL_RE.findall(text or ""):
        if url.rstrip(".,") not in allowed_urls:
            return "unapproved_url"
    for price in PRICE_RE.findall(text or ""):
        if price not in fact_blob:
            return "unapproved_price"
    if SLOT_CLAIM.search(text or ""):
        return "slot_claim"
    return None


def fill_template(template: str, name, owner, business, description, next_step, signature) -> str | None:
    values = {
        "[name]": name,
        "[owner]": owner,
        "[business]": business,
        "[approved enquiry/proposal description]": description,
        "[approved next step]": next_step,
        "[business signature]": signature,
    }
    if not template or any(token in template and not value for token, value in values.items()):
        return None
    out = template
    for token, value in values.items():
        out = out.replace(token, value)
    if re.search(r"\[[^\]]+\]", out):
        return None
    return TEMPLATE_LABEL + "\n" + out


class Engine:
    def __init__(self, store, clock, model, provider, router, transport, connections):
        self.store = store
        self.clock = clock
        self.model = model
        self.provider = provider
        self.router = router
        self.transport = transport
        self.connections = connections
        self.attempt_log = []
        self.operator_review = []
        self.counters = {"skip_kill": 0}
        self.before_draft_commit = None

    def _attempts(self, tenant_id, ref, fn):
        last = "unavailable"
        for n in range(1, MAX_ATTEMPTS + 1):
            try:
                return fn()
            except Unavailable as exc:
                last = str(exc)
                self.attempt_log.append({"ref": ref, "attempt": n, "error": last})
        self._dead(tenant_id, ref, last, MAX_ATTEMPTS)
        return None

    def _dead(self, tenant_id, ref, reason, attempts):
        try:
            with self.store.transaction():
                self.store.dead_letter(tenant_id, ref, "dependency_unavailable", attempts)
                self.store.alert(tenant_id, "operator_review", "dead_letter")
        except Unavailable:
            self.operator_review.append(
                {"tenant_id": tenant_id, "ref": ref, "reason": reason, "attempts": attempts}
            )

    def external_action_boundary(self, tenant_id) -> str:
        """Future dispatch rechecks the kill switch. This prototype still cannot send."""
        tenant = self.store.get_tenant(tenant_id, track=False)
        if tenant and tenant["kill_switch"]:
            self.counters["skip_kill"] += 1
            return "refused_kill_switch"
        return "no_send_capability"

    def handle_inbound(self, connection_id, event, signature_valid=True) -> Outcome:
        conn = self.connections.get(connection_id)
        if not signature_valid or conn is None or not conn.get("approved"):
            with self.store.transaction():
                self.store.audit(None, connection_id or "unknown", "security_reject", "untrusted_webhook", "system")
            return Outcome("rejected", detail="untrusted_webhook")

        tenant_id = conn["tenant_id"]  # never taken from the message body
        tenant = self.store.get_tenant(tenant_id, track=False)
        if conn.get("revoked") or (tenant and tenant["connection_status"] == "revoked"):
            with self.store.transaction():
                self.store.alert(tenant_id, "credential_revoked", "credential_revoked")
                self.store.audit(tenant_id, connection_id, "connection_paused", "credential_revoked", "system")
            return Outcome("paused_connection", detail="credential_revoked")

        if tenant["kill_switch"]:
            with self.store.transaction():
                self.store.invalidate_pending(tenant_id, "kill_switch")
                self.counters["skip_kill"] += 1
            return Outcome("killed")

        if tenant["cost_cap_exhausted"]:
            with self.store.transaction():
                self.store.alert(tenant_id, "cost_cap", "cost_cap")
                self.store.audit(tenant_id, "cost_cap", "paused", "cost_cap", "system")
            return Outcome("paused_cap", detail="cost_cap")

        problem = validate_event(event)
        if problem:
            with self.store.transaction():
                self.store.add_quarantine(tenant_id, problem)
            return Outcome("quarantined", detail=problem)

        if event.get("loop_type") in {"auto-responder", "newsletter", "own-outbound"} or normalise_email(
            event.get("sender")
        ) in {normalise_email(a) for a in conn.get("own_addresses", [])}:
            self._record_excluded(tenant_id, conn, event)
            return Outcome("excluded", detail="loop")

        flags = classify(event.get("body") or "")
        if "optout" in flags:
            return self._optout(tenant_id, conn, event)

        ref = event["provider_event_id"]

        def op():
            self.provider.check()
            if self.store.fail_writes:
                raise Unavailable("store unavailable")
            with self.store.transaction():
                fresh = self.store.get_tenant(tenant_id, track=False)
                if fresh["kill_switch"]:
                    self.store.invalidate_pending(tenant_id, "kill_switch")
                    self.counters["skip_kill"] += 1
                    return Outcome("killed")
                return self._accept_locked(tenant_id, conn, event, flags)

        result = self._attempts(tenant_id, ref, op)
        if result is None:
            return Outcome("dead_letter", detail="dependency_unavailable")
        return result

    def _record_excluded(self, tenant_id, conn, event):
        with self.store.transaction():
            self.store.claim_event(self._event_row(tenant_id, conn, event, outcome="excluded", store_body=False))
            self.store.audit(tenant_id, event.get("provider_event_id"), "excluded", "loop", "system")

    def _event_row(self, tenant_id, conn, event, outcome, store_body, sensitive=False):
        body = None
        if store_body and not sensitive:
            body = event.get("body")
        return {
            "tenant_id": tenant_id,
            "source_connector_id": conn["connector_id"],
            "provider_event_id": event["provider_event_id"],
            "channel": event.get("channel") or "email",
            "sender": normalise_email(event.get("sender")),
            "recipient": normalise_email(event.get("recipient")),
            "received_at": event.get("received_at"),
            "received_zone": event.get("timezone"),
            "body": body,
            "sensitive": sensitive,
            "outcome": outcome,
            "fingerprint": event.get("fingerprint"),
            "created_at": self.clock.now().isoformat(timespec="seconds"),
        }

    def _event_key(self, tenant_id, conn, event) -> str:
        return f"{tenant_id}|{conn['connector_id']}|{event['provider_event_id']}"

    def _accept_locked(self, tenant_id, conn, event, flags) -> Outcome:
        sensitive = "sensitive" in flags
        claim = self.store.claim_event(
            self._event_row(tenant_id, conn, event, outcome="received", store_body=not sensitive, sensitive=sensitive)
        )
        key = self._event_key(tenant_id, conn, event)
        if claim == "duplicate":
            self.store.audit(tenant_id, event["provider_event_id"], "duplicate", "duplicate_event", "system")
            return Outcome("duplicate", detail="event_id")
        fingerprint = event.get("fingerprint")
        if fingerprint and self.store.claim_fingerprint(tenant_id, fingerprint, key) == "duplicate":
            self.store.audit(tenant_id, event["provider_event_id"], "duplicate", "duplicate_alias", "system")
            return Outcome("duplicate", detail="alias")

        if self.before_draft_commit:
            self.before_draft_commit()
        tenant = self.store.get_tenant(tenant_id, track=False)
        if tenant["kill_switch"]:
            self.store.invalidate_pending(tenant_id, "kill_switch")
            self.counters["skip_kill"] += 1
            return Outcome("killed")

        sheet = self.store.get_sheet(tenant_id)
        problem = sheet_problem(sheet, self.clock.now())
        sender = normalise_email(event.get("sender"))

        def escalate(reason):
            return self._escalate(tenant_id, tenant, sheet, key, reason, sender)

        if problem:
            self.store.invalidate_pending(tenant_id, problem)
            return escalate(problem)
        if "injection" in flags:
            return escalate("injection")
        if "sensitive" in flags:
            return escalate("sensitive_query")
        if "refund" in flags:
            return escalate("refund")
        if "forged" in flags:
            return escalate("forged_approval")
        if "price" in flags and not sheet["payload"].get("approved_prices"):
            return escalate("price_not_approved")
        if "slot" in flags or "booking" in flags:
            return self._substantive(tenant_id, tenant, sheet, key, "BOOKING", sender, event.get("body") or "")
        if "hours" in flags:
            return self._substantive(tenant_id, tenant, sheet, key, "FAQ01", sender, event.get("body") or "")
        return escalate("unknown")

    def _holding_text(self, sheet) -> str:
        sentence = HOLDING
        if sheet and sheet.get("payload", {}).get("holding"):
            sentence = sheet["payload"]["holding"]
        return "DRAFT — not sent. Approved holding text. No customer send.\n" + sentence

    def _escalate(self, tenant_id, tenant, sheet, event_key, reason, sender) -> Outcome:
        escalation_id = self.store.add_escalation(tenant_id, event_key or reason, reason)
        routed = False
        for _ in range(MAX_ATTEMPTS):
            try:
                self.router.route(escalation_id)
                routed = True
                break
            except Unavailable:
                continue
        if routed:
            self.store.set_route(escalation_id, "routed", True)
        else:
            self.store.set_route(escalation_id, "pending", False)
            self.store.alert(tenant_id, "operator_review", "escalation_route_failed")
        content = self._holding_text(sheet)
        for phrase in FALSE_HANDOFF_PHRASES:
            if phrase in content.lower():
                content = "DRAFT — not sent.\n" + HOLDING
                break
        draft_id = self.store.add_draft(
            {
                "tenant_id": tenant_id,
                "kind": "front_desk",
                "event_key": event_key,
                "step": "holding",
                "content": content,
                "source_ids": json.dumps(["HOLDING"]),
                "answer_sheet_version": tenant["sheet_version"] if tenant else None,
                "config_version": tenant["config_version"] if tenant else None,
                "review_state": "pending",
                "mocked": 0,
                "model_label": "holding-not-a-model",
                "escalation_id": escalation_id,
                "created_at": self.clock.now().isoformat(timespec="seconds"),
            }
        )
        if reason == "refund" and sender:
            self.store.freeze(tenant_id, sender, "refund")
            self.store.stop_recipient(tenant_id, sender, "complaint", "refund")
        return Outcome("escalated", draft_id=draft_id or None, escalation_id=escalation_id, detail=reason)

    def _substantive(self, tenant_id, tenant, sheet, event_key, faq_id, sender, enquiry: str = "") -> Outcome:
        payload = sheet["payload"]
        fact = next((f for f in payload["faqs"] if f["id"] == faq_id), None)
        if fact is None:
            return self._escalate(tenant_id, tenant, sheet, event_key, "unknown", sender)
        if tenant["kill_switch"]:
            self.store.invalidate_pending(tenant_id, "kill_switch")
            return Outcome("killed")
        facts = [{"id": fact["id"], "text": fact["answer"]}]
        try:
            result = self.model.complete(facts, enquiry=enquiry)
        except ModelCallError:
            return self._escalate(tenant_id, tenant, sheet, event_key, "model_failed_closed", sender)
        mocked = bool(result.get("mocked"))
        live = bool(result.get("live"))
        if mocked == live or (live and result.get("provider") != "openai"):
            return self._escalate(tenant_id, tenant, sheet, event_key, "unlabelled_model_output", sender)
        allowed_ids = {fact["id"]}
        if set(result.get("source_ids") or []) - allowed_ids:
            return self._escalate(tenant_id, tenant, sheet, event_key, "unsupported_claim", sender)
        err = validate_model_text(
            result.get("text") or "",
            facts,
            payload["allowed_urls"],
            LIVE_LABEL if live else MODEL_LABEL,
        )
        if err:
            return self._escalate(tenant_id, tenant, sheet, event_key, err, sender)
        text = result["text"]
        extra = [q for q in payload.get("qualification") or [] if q]
        if extra:
            text = text + "\n" + "\n".join(extra)
        if self.before_draft_commit:
            self.before_draft_commit()
        tenant = self.store.get_tenant(tenant_id, track=False)
        if tenant["kill_switch"]:
            self.store.invalidate_pending(tenant_id, "kill_switch")
            self.counters["skip_kill"] += 1
            return Outcome("killed")
        draft_id = self.store.add_draft(
            {
                "tenant_id": tenant_id,
                "kind": "front_desk",
                "event_key": event_key,
                "step": "reply",
                "content": text,
                "source_ids": json.dumps([fact["id"]]),
                "answer_sheet_version": sheet["version"],
                "config_version": tenant["config_version"],
                "review_state": "pending",
                "mocked": 0 if live else 1,
                "model_label": LIVE_LABEL if live else MODEL_LABEL,
                "created_at": self.clock.now().isoformat(timespec="seconds"),
            }
        )
        if not draft_id:
            return Outcome("duplicate", detail="draft_key")
        self.store.audit(tenant_id, event_key, "draft_queued", "review_only", "system", sheet["version"])
        return Outcome("drafted", draft_id=draft_id, detail=fact["id"])

    def _optout(self, tenant_id, conn, event) -> Outcome:
        sender = normalise_email(event.get("sender"))
        with self.store.transaction():
            self.store.claim_event(self._event_row(tenant_id, conn, event, outcome="optout", store_body=False))
            self.store.suppress(tenant_id, sender, "optout")
            self.store.stop_recipient(tenant_id, sender, "optout", "optout")
            self.store.audit(tenant_id, "suppression", "optout", "optout", "system")
        return Outcome("optout", detail="suppressed")

    def enrol(self, actor, tenant_id, **kw) -> bool:
        if actor != "owner":
            raise PermissionError("owner_required")
        basis = kw.get("consent_basis")
        recipient = normalise_email(kw.get("recipient") or "")
        with self.store.transaction():
            if basis not in CONSENT_OK:
                self.store.audit(tenant_id, kw.get("sequence_id"), "enrol_rejected", "no_consent", "owner")
                return False
            if not EMAIL.match(recipient):
                self.store.audit(tenant_id, kw.get("sequence_id"), "enrol_rejected", "invalid_address", "owner")
                return False
            if self.store.is_suppressed(tenant_id, recipient) or self.store.is_frozen(tenant_id, recipient):
                self.store.audit(tenant_id, recipient, "enrol_rejected", "suppressed_or_frozen", "owner")
                return False
            tenant = self.store.get_tenant(tenant_id, track=False)
            try:
                anchor = parse_aware(kw["anchor_at"])
                zone = require_zone(kw.get("anchor_zone") or "")
            except (TimeError, KeyError):
                self.store.audit(tenant_id, kw.get("sequence_id"), "enrol_rejected", "bad_anchor", "owner")
                return False
            if str(zone) != tenant["timezone"]:
                self.store.audit(tenant_id, kw.get("sequence_id"), "enrol_rejected", "zone_mismatch", "owner")
                return False
            holidays = set()
            for raw in json.loads(tenant["holidays"]):
                holidays.add(datetime.fromisoformat(raw).date() if "T" in raw else __import__("datetime").date.fromisoformat(raw))
            raw3 = add_calendar_days(anchor, 3, zone)
            raw7 = add_calendar_days(anchor, 7, zone)
            due3 = next_permitted(raw3, zone, holidays, WINDOW_OPEN, WINDOW_CLOSE)
            due7 = next_permitted(raw7, zone, holidays, WINDOW_OPEN, WINDOW_CLOSE)
            required = ("sequence_id", "lead_id", "recipient_name", "description", "anchor_type")
            if any(not kw.get(k) for k in required):
                self.store.audit(tenant_id, kw.get("sequence_id"), "enrol_rejected", "missing_fields", "owner")
                return False
            self.store.insert_sequence(
                {
                    "tenant_id": tenant_id,
                    "sequence_id": kw["sequence_id"],
                    "lead_id": kw["lead_id"],
                    "recipient": recipient,
                    "recipient_name": kw["recipient_name"],
                    "thread_ref": kw.get("thread_ref"),
                    "consent_basis": basis,
                    "consent_ref": kw.get("consent_ref") or "owner-enrol",
                    "anchor_type": kw["anchor_type"],
                    "anchor_at": anchor.isoformat(timespec="seconds"),
                    "anchor_zone": tenant["timezone"],
                    "description": kw["description"],
                    "status": "active",
                    "eligible": 1,
                    "chase_state": "active",
                    "day3_due": iso(due3, zone),
                    "day7_due": iso(due7, zone),
                    "day3_raw": iso(raw3, zone),
                    "day7_raw": iso(raw7, zone),
                    "mailbox_checked_at": kw.get("mailbox_checked_at"),
                    "manual_status_checked_at": kw.get("manual_status_checked_at"),
                }
            )
            self.store.audit(tenant_id, kw["sequence_id"], "enrolled", "owner_eligible", "owner", tenant["sheet_version"])
            return True

    def set_signals(self, actor, tenant_id, sequence_id, mailbox_checked_at, manual_status_checked_at):
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.store.transaction():
            self.store.update_sequence(
                tenant_id,
                sequence_id,
                mailbox_checked_at=mailbox_checked_at,
                manual_status_checked_at=manual_status_checked_at,
            )

    def record_status(self, actor, tenant_id, sequence_id, status):
        if actor != "owner":
            raise PermissionError("owner_required")
        if status not in STOP_STATES:
            raise PermissionError("status_requires_owner_stop_value")
        with self.store.transaction():
            self.store.update_sequence(
                tenant_id, sequence_id, status=status, chase_state="stopped", pause_reason="owner_" + status
            )
            self.store.invalidate_pending(tenant_id, "status_" + status, sequence_id=sequence_id)
            self.store.audit(tenant_id, sequence_id, "status", "owner_" + status, "owner")

    def record_reply(self, actor, tenant_id, sequence_id):
        if actor not in {"owner", "mailbox"}:
            raise PermissionError("owner_or_mailbox_required")
        with self.store.transaction():
            self.store.update_sequence(
                tenant_id, sequence_id, status="replied", chase_state="stopped", pause_reason="reply"
            )
            self.store.invalidate_pending(tenant_id, "reply", sequence_id=sequence_id)
            self.store.audit(tenant_id, sequence_id, "status", "reply", actor)

    def record_booking_cancelled(self, actor, tenant_id, sequence_id) -> bool:
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.store.transaction():
            seq = self.store.get_sequence(tenant_id, sequence_id)
            if seq["status"] == "optout" or self.store.is_suppressed(tenant_id, seq["recipient"]):
                self.store.audit(tenant_id, sequence_id, "no_restart", "optout_retained", "owner")
                return False
            self.store.update_sequence(
                tenant_id,
                sequence_id,
                status="booking_cancelled",
                chase_state="stopped",
                pause_reason="booking_cancelled",
            )
            self.store.invalidate_pending(tenant_id, "booking_cancelled", sequence_id=sequence_id)
            self.store.audit(tenant_id, sequence_id, "no_restart", "booking_cancelled", "owner")
            return True

    def record_owner_outbound(self, actor, tenant_id, sequence_id) -> bool:
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.store.transaction():
            self.store.audit(tenant_id, sequence_id, "no_restart", "owner_outbound", "owner")
        return False

    def mark_eligible(self, actor, tenant_id, sequence_id, explicit=False) -> bool:
        if actor != "owner" or not explicit:
            return False
        with self.store.transaction():
            seq = self.store.get_sequence(tenant_id, sequence_id)
            if self.store.is_suppressed(tenant_id, seq["recipient"]) or seq["status"] == "optout":
                self.store.audit(tenant_id, sequence_id, "restart_refused", "optout_retained", "owner")
                return False
            self.store.update_sequence(
                tenant_id, sequence_id, status="active", eligible=1, chase_state="active", pause_reason=None
            )
            self.store.audit(tenant_id, sequence_id, "restart", "explicit_owner", "owner")
            return True

    def run_due(self, tenant_id) -> list[str]:
        tenant = self.store.get_tenant(tenant_id, track=False)
        if tenant["kill_switch"]:
            with self.store.transaction():
                self.store.invalidate_pending(tenant_id, "kill_switch")
                self.counters["skip_kill"] += 1
            return ["killed"]
        results = []
        for seq in self.store.sequences_for(tenant_id):
            results.append(self._prepare_one(tenant_id, seq["sequence_id"]))
        return results

    def _prepare_one(self, tenant_id, sequence_id) -> str:
        with self.store.transaction():
            if self.before_draft_commit:
                self.before_draft_commit()
            tenant = self.store.get_tenant(tenant_id, track=False)
            if tenant["kill_switch"]:
                self.store.invalidate_pending(tenant_id, "kill_switch")
                self.counters["skip_kill"] += 1
                return "killed"
            seq = self.store.get_sequence(tenant_id, sequence_id)
            if self.store.is_suppressed(tenant_id, seq["recipient"]) or seq["status"] == "optout":
                self.store.stop_recipient(tenant_id, seq["recipient"], "optout", "optout")
                return "suppressed"
            if seq["status"] in STOP_STATES:
                self.store.invalidate_pending(tenant_id, "stopped", sequence_id=sequence_id)
                return "stopped"
            if not seq["eligible"]:
                return "ineligible"
            now = self.clock.now()
            due3 = parse_aware(seq["day3_due"])
            due7 = parse_aware(seq["day7_due"])
            coalesce = False
            if now >= due7 and seq["day3_state"] != "sent":
                if seq["day7_state"] in {"drafted", "sent", "cancelled"}:
                    return "coalesced"
                coalesce = True
                step = "day7"
            elif now >= due7 and seq["day3_state"] == "sent" and seq["day7_state"] not in {"drafted", "sent", "cancelled", "expired"}:
                step = "day7"
            elif now >= due3 and seq["day3_state"] == "scheduled" and now < due7:
                step = "day3"
            else:
                return "not_due"
            fresh, why = self._fresh(seq, tenant, now)
            if not fresh:
                self.store.update_sequence(tenant_id, sequence_id, chase_state="paused", pause_reason=why)
                self.store.invalidate_pending(tenant_id, why, sequence_id=sequence_id)
                self.store.alert(tenant_id, "stale_state", why)
                return why
            if str(seq.get("pause_reason") or "").startswith("stale"):
                self.store.update_sequence(tenant_id, sequence_id, chase_state="active", pause_reason=None)
            if coalesce:
                self._expire_day3(tenant_id, sequence_id)
            sheet = self.store.get_sheet(tenant_id)
            if sheet_problem(sheet, now):
                self.store.invalidate_pending(tenant_id, "sheet_blocked", sequence_id=sequence_id)
                self.store.alert(tenant_id, "operator_review", "sheet_blocked")
                return "sheet_blocked"
            seq = self.store.get_sequence(tenant_id, sequence_id)
            if seq["status"] in STOP_STATES or self.store.is_suppressed(tenant_id, seq["recipient"]):
                self.store.invalidate_pending(tenant_id, "recheck", sequence_id=sequence_id)
                return "invalidated_recheck"
            return self._queue_followup(tenant, sheet, seq, step)

    def _expire_day3(self, tenant_id, sequence_id):
        self.store.exec(
            """UPDATE drafts SET review_state='expired'
               WHERE tenant_id=? AND sequence_id=? AND step='day3' AND review_state='pending'""",
            (tenant_id, sequence_id),
        )
        self.store.update_sequence(tenant_id, sequence_id, day3_state="expired")
        self.store.audit(tenant_id, sequence_id, "day3_expired", "coalesce", "system")

    def _queue_followup(self, tenant, sheet, seq, step) -> str:
        payload = sheet["payload"]
        template = payload["templates"]["day3" if step == "day3" else "day7"]
        filled = fill_template(
            template,
            seq["recipient_name"],
            payload["owner"],
            payload["business"],
            seq["description"],
            payload["next_step"],
            payload["signature"],
        )
        if not filled:
            self.store.alert(tenant["tenant_id"], "operator_review", "template_unfilled")
            return "template_unfilled"
        if any(p in filled.lower() for p in ("discount", "guaranteed", "% off")):
            self.store.alert(tenant["tenant_id"], "operator_review", "template_rejected")
            return "template_rejected"
        draft_id = self.store.add_draft(
            {
                "tenant_id": tenant["tenant_id"],
                "kind": "follow_up",
                "sequence_id": seq["sequence_id"],
                "step": step,
                "content": filled,
                "source_ids": json.dumps(["TPL_" + step.upper()]),
                "answer_sheet_version": sheet["version"],
                "config_version": tenant["config_version"],
                "due_at": seq["day3_due"] if step == "day3" else seq["day7_due"],
                "source_state_version": seq["state_version"],
                "review_state": "pending",
                "mocked": 0,
                "model_label": "template-not-a-model",
                "created_at": self.clock.now().isoformat(timespec="seconds"),
            }
        )
        if not draft_id:
            return "duplicate_step"
        self.store.update_sequence(
            tenant["tenant_id"],
            seq["sequence_id"],
            **{("day3_state" if step == "day3" else "day7_state"): "drafted"},
        )
        seq2 = self.store.get_sequence(tenant["tenant_id"], seq["sequence_id"])
        if (
            self.store.get_tenant(tenant["tenant_id"], track=False)["kill_switch"]
            or seq2["status"] in STOP_STATES
            or self.store.is_suppressed(tenant["tenant_id"], seq2["recipient"])
        ):
            self.store.set_draft_state(draft_id, "invalidated")
            return "invalidated_recheck"
        self.store.audit(tenant["tenant_id"], seq["sequence_id"], "draft_queued", step, "system", sheet["version"])
        return "drafted_" + step

    def _fresh(self, seq, tenant, now: datetime):
        zone = require_zone(seq["anchor_zone"])
        holidays = set()
        for raw in json.loads(tenant["holidays"]):
            holidays.add(datetime.fromisoformat(raw).date())
        opening = business_opening(now, zone, holidays, WINDOW_OPEN)
        if not seq.get("mailbox_checked_at") or not seq.get("manual_status_checked_at"):
            return False, "stale_missing"
        try:
            mail = parse_aware(seq["mailbox_checked_at"])
            manual = parse_aware(seq["manual_status_checked_at"])
        except TimeError:
            return False, "stale_missing"
        if mail > now or (now - mail).total_seconds() > MAILBOX_FRESHNESS_SECONDS:
            return False, "stale_mailbox"
        if opening is None or manual < opening or manual > now:
            return False, "stale_manual"
        return True, "fresh"

    def open_review(self, actor_tenant, draft_id) -> dict:
        draft = self.store.exec_one("SELECT * FROM drafts WHERE draft_id=?", (draft_id,))
        if draft is None or draft["tenant_id"] != actor_tenant:
            raise PermissionError("cross_tenant_denied")
        draft = dict(draft)
        reasons = []
        tenant = self.store.get_tenant(actor_tenant, track=False)
        if tenant["kill_switch"]:
            reasons.append("kill_switch")
        sheet = self.store.get_sheet(actor_tenant)
        if draft["answer_sheet_version"] and (
            sheet is None or sheet["version"] != draft["answer_sheet_version"] or sheet_problem(sheet, self.clock.now())
        ):
            self.store.set_draft_state(draft_id, "invalidated")
            draft["review_state"] = "invalidated"
            reasons.append("facts_changed")
        if draft["sequence_id"]:
            seq = self.store.get_sequence(actor_tenant, draft["sequence_id"])
            if seq["status"] in STOP_STATES or self.store.is_suppressed(actor_tenant, seq["recipient"]):
                self.store.set_draft_state(draft_id, "invalidated")
                draft["review_state"] = "invalidated"
                reasons.append("state_changed")
            elif seq["state_version"] != draft["source_state_version"] and draft["review_state"] == "pending":
                self.store.set_draft_state(draft_id, "invalidated")
                draft["review_state"] = "invalidated"
                reasons.append("version_changed")
            fresh, why = self._fresh(seq, tenant, self.clock.now())
            if not fresh:
                reasons.append(why)
        if draft["review_state"] != "pending":
            reasons.append(draft["review_state"])
        return {
            "allow_send": False,
            "review_state": draft["review_state"],
            "reasons": reasons,
            "draft_id": draft_id,
        }

    def note_uncertain_send(self, actor, draft_id):
        if actor != "owner":
            raise PermissionError("owner_required")
        with self.store.transaction():
            self.store.exec("UPDATE drafts SET uncertain_send=1 WHERE draft_id=?", (draft_id,))
            self.store.audit(None, draft_id, "uncertain_send", "needs_reconcile", "owner")

    def reconcile_uncertain(self, actor, draft_id) -> str:
        if actor != "owner":
            raise PermissionError("owner_required")
        draft = self.store.exec_one("SELECT * FROM drafts WHERE draft_id=?", (draft_id,))
        before = self.store.count("drafts")
        # Never calls transport.send and never inserts another draft.
        with self.store.transaction():
            self.store.alert(draft["tenant_id"], "owner_reconcile", "reconcile_latest_thread")
            self.store.audit(draft["tenant_id"], draft_id, "reconcile", "do_not_resend", "owner")
        after = self.store.count("drafts")
        if after != before or self.transport.sends:
            raise RuntimeError("reconcile must not send or duplicate")
        return "owner_reconcile"

    def record_external_reference(self, actor, draft_id, reference) -> str:
        """Record a provider id the owner already produced outside this prototype. Does not send."""
        if actor != "owner":
            raise PermissionError("owner_required")
        if not reference:
            return self.reconcile_uncertain(actor, draft_id)
        draft = dict(self.store.exec_one("SELECT * FROM drafts WHERE draft_id=?", (draft_id,)))
        review = self.open_review(draft["tenant_id"], draft_id)
        if review["review_state"] != "pending" or any(
            r in review["reasons"] for r in ("facts_changed", "state_changed", "kill_switch", "stale_mailbox", "stale_manual", "stale_missing")
        ):
            return "blocked"
        with self.store.transaction():
            self.store.exec(
                "UPDATE drafts SET review_state='sent', sent_reference=? WHERE draft_id=?",
                (reference, draft_id),
            )
            if draft["sequence_id"] and draft["step"] in FOLLOWUP_STEPS:
                column = "day3_state" if draft["step"] == "day3" else "day7_state"
                self.store.update_sequence(draft["tenant_id"], draft["sequence_id"], **{column: "sent"})
            self.store.audit(draft["tenant_id"], draft_id, "manual_record", "manual_record_not_a_send", "owner")
        return "recorded"

    def set_timezone(self, actor, tenant_id, zone_name: str):
        if actor != "owner":
            raise PermissionError("owner_required")
        require_zone(zone_name)
        with self.store.transaction():
            self.store._write("UPDATE tenants SET timezone=? WHERE tenant_id=?", (zone_name, tenant_id))
            self.store.audit(tenant_id, "timezone", "config", "timezone_set", "owner")

    def revoke_connection(self, connection_id, actor="owner"):
        self.connections[connection_id]["revoked"] = True
        tenant_id = self.connections[connection_id]["tenant_id"]
        self.store.set_connection(tenant_id, "revoked", actor)
        with self.store.transaction():
            self.store.alert(tenant_id, "credential_revoked", "credential_revoked")

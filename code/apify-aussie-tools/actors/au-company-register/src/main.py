"""Australian Company Register - lookup, name search and new-company feed from ASIC's official open data.

Source: ASIC Company Dataset on data.gov.au (CC BY 3.0 AU), queried through data.gov.au's public CKAN DataStore API.
Optional: ABN Lookup web services (ATO / ABR) when the user supplies their own free GUID.
Only company-level data is returned. No officer, director or shareholder (personal) data is collected.
"""
from __future__ import annotations

import logging
from datetime import date, datetime, timedelta, timezone
from typing import Any

from apify import Actor

from .client import PoliteClient, SourceError
from .codes import CLASSES, STATUSES, SUB_CLASSES, TYPES
from .identifiers import classify, is_valid_abn

EVENT_RESULT = "company-record"
ATTRIBUTION = "Contains ASIC Company Dataset data from data.gov.au, licensed under CC BY 3.0 AU."
MAX_DAYS = 92
LOOKUP_BATCH = 25
PAGE_SIZE = 1000

log = logging.getLogger("au-company-register")


def _iso(d: str | None) -> str | None:
    if not d:
        return None
    try:
        return datetime.strptime(d.strip(), "%d/%m/%Y").date().isoformat()
    except ValueError:
        return d.strip() or None


def _clean(v: Any) -> Any:
    return v.strip() if isinstance(v, str) else v


def build_record(rows: list[dict], *, snapshot: str | None, query: str | None, matched_by: str) -> dict[str, Any]:
    rows = [{k: _clean(v) for k, v in r.items()} for r in rows]
    current = next((r for r in rows if r.get("Current Name Indicator") == "Y"), rows[0])
    former: list[str] = []
    name_since = None
    for r in rows:
        if r is current:
            continue
        name_since = name_since or _iso(r.get("Current Name Start Date"))
        n = r.get("Company Name")
        if n and n != current.get("Company Name") and n not in former:
            former.append(n)
    abn = current.get("ABN")
    abn = abn if abn and abn != "0" else None
    t, c, sc, st = (current.get(k) for k in ("Type", "Class", "Sub Class", "Status"))
    return {
        "query": query,
        "matchedBy": matched_by,
        "found": True,
        "acn": current.get("ACN"),
        "abn": abn,
        "abnChecksumValid": is_valid_abn(abn) if abn else None,
        "companyName": current.get("Company Name"),
        "formerNames": former,
        "currentNameSince": name_since,
        "type": t, "typeLabel": TYPES.get(t or ""),
        "class": c, "classLabel": CLASSES.get(c or ""),
        "subClass": sc, "subClassLabel": SUB_CLASSES.get(sc or ""),
        "status": st, "statusLabel": STATUSES.get(st or ""),
        "isRegistered": st == "REGD",
        "registrationDate": _iso(current.get("Date of Registration")),
        "deregistrationDate": _iso(current.get("Date of Deregistration")),
        "previousStateOfRegistration": current.get("Previous State of Registration"),
        "stateRegistrationNumber": current.get("State Registration number"),
        "modifiedSinceLastReport": current.get("Modified since last report") == "Y",
        "abnLookupUrl": f"https://abr.business.gov.au/ABN/View?abn={abn}" if abn else None,
        "sourceSnapshotDate": snapshot,
        "source": "ASIC Company Dataset (data.gov.au)",
        "attribution": ATTRIBUTION,
        "retrievedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def not_found(query: str, reason: str) -> dict[str, Any]:
    return {"query": query, "found": False, "reason": reason,
            "retrievedAt": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def group_by_acn(records: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for r in records:
        groups.setdefault((r.get("ACN") or "").strip(), []).append(r)
    return groups


class Runner:
    def __init__(self, client: PoliteClient, resource_id: str, snapshot: str | None, inp: dict[str, Any]) -> None:
        self.client = client
        self.rid = resource_id
        self.snapshot = snapshot
        self.max_results = int(inp.get("maxResults") or 100)
        self.abr_guid = (inp.get("abrGuid") or "").strip() or None
        self.pushed = 0
        self.not_found = 0
        self.stopped_by_limit = False
        # Safety net: if the Actor is not pay-per-event, or the event name in Console doesn't match,
        # push normally so users never get an empty dataset.
        pi = Actor.get_charging_manager().get_pricing_info()
        self.charge_event = EVENT_RESULT if (pi.is_pay_per_event and EVENT_RESULT in pi.per_event_prices) else None
        if pi.is_pay_per_event and self.charge_event is None:
            log.warning("Pay-per-event pricing has no '%s' event - results will not be charged.", EVENT_RESULT)

    @property
    def full(self) -> bool:
        return self.stopped_by_limit or self.pushed >= self.max_results

    async def rows_for(self, field: str, values: list[str]) -> list[dict]:
        out: list[dict] = []
        for i in range(0, len(values), LOOKUP_BATCH):
            chunk = values[i:i + LOOKUP_BATCH]
            offset = 0
            while True:
                res = await self.client.datastore_search(self.rid, filters={field: chunk}, limit=PAGE_SIZE, offset=offset)
                recs = res.get("records", [])
                out.extend(recs)
                if len(recs) < PAGE_SIZE:
                    break
                offset += PAGE_SIZE
        return out

    async def enrich(self, rec: dict[str, Any]) -> None:
        if not self.abr_guid or not rec.get("abn"):
            return
        try:
            d = await self.client.abn_details(rec["abn"], self.abr_guid)
        except SourceError as exc:
            if "GUID" in str(exc):
                raise
            rec["abnEnrichmentError"] = str(exc)
            return
        names = d.get("BusinessName") or []
        rec.update({
            "abnStatus": d.get("AbnStatus") or None,
            "abnStatusFrom": d.get("AbnStatusEffectiveFrom") or None,
            "gstRegisteredFrom": d.get("Gst") or None,
            "isGstRegistered": bool(d.get("Gst")),
            "abrEntityType": d.get("EntityTypeName") or None,
            "mainBusinessState": d.get("AddressState") or None,
            "mainBusinessPostcode": d.get("AddressPostcode") or None,
            "businessNames": names if isinstance(names, list) else [names],
        })

    async def push(self, rec: dict[str, Any]) -> None:
        if self.full:
            return
        if rec.get("found"):
            await self.enrich(rec)
            result = await Actor.push_data(rec, charged_event_name=self.charge_event)
            self.pushed += 1
            if self.charge_event and result is not None and result.event_charge_limit_reached:
                self.stopped_by_limit = True
                log.info("Reached the maximum cost you set for this run - stopping early.")
        else:
            self.not_found += 1
            await Actor.push_data(rec)  # free: you only pay for companies we actually find

    # ---- mode: lookup by ABN / ACN ----
    async def lookup(self, identifiers: list[str]) -> None:
        parsed = [(raw, *classify(raw)) for raw in identifiers]
        acns = list(dict.fromkeys(n for _, k, n in parsed if k == "acn"))
        abns = list(dict.fromkeys(n for _, k, n in parsed if k == "abn"))
        by_acn = group_by_acn(await self.rows_for("ACN", acns)) if acns else {}
        by_abn: dict[str, list[dict]] = {}
        if abns:
            for r in await self.rows_for("ABN", abns):
                by_abn.setdefault((r.get("ABN") or "").strip(), []).append(r)
        for raw, kind, norm in parsed:  # results come back in the same order as your input
            if self.full:
                return
            if kind == "acn":
                if norm in by_acn:
                    await self.push(build_record(by_acn[norm], snapshot=self.snapshot, query=raw, matched_by="acn"))
                else:
                    await self.push(not_found(raw, "No company with this ACN in ASIC's current dataset (it may have been deregistered more than a year ago)."))
            elif kind == "abn":
                if norm in by_abn:
                    for acn_rows in group_by_acn(by_abn[norm]).values():
                        await self.push(build_record(acn_rows, snapshot=self.snapshot, query=raw, matched_by="abn"))
                else:
                    await self.push(not_found(raw, "No company with this ABN in ASIC's dataset. Sole traders, trusts and partnerships are not companies, so they are not in this register."))
            else:
                await self.push(not_found(raw, "Not a valid ABN (11 digits) or ACN/ARBN (9 digits) - checksum failed."))

    # ---- mode: search by company name ----
    async def search(self, names: list[str], per_name: int) -> None:
        for name in names:
            if self.full:
                return
            name = (name or "").strip()
            if len(name) < 2:
                await self.push(not_found(name, "Search term too short."))
                continue
            res = await self.client.datastore_search(self.rid, q={"Company Name": name}, limit=min(500, per_name * 4))
            order: list[str] = []
            for r in res.get("records", []):
                acn = (r.get("ACN") or "").strip()
                if acn and acn not in order:
                    order.append(acn)
            order = order[:per_name]
            if not order:
                await self.push(not_found(name, "No company names matched this search."))
                continue
            groups = group_by_acn(await self.rows_for("ACN", order))
            for acn in order:
                if acn in groups:
                    await self.push(build_record(groups[acn], snapshot=self.snapshot, query=name, matched_by="name-search"))

    # ---- mode: new company registrations feed ----
    async def new_registrations(self, inp: dict[str, Any]) -> None:
        today = date.today()
        d_to = date.fromisoformat(inp["dateTo"]) if inp.get("dateTo") else today
        d_from = date.fromisoformat(inp["dateFrom"]) if inp.get("dateFrom") else d_to - timedelta(days=6)
        if d_from > d_to:
            raise ValueError("dateFrom must be on or before dateTo.")
        if (d_to - d_from).days + 1 > MAX_DAYS:
            raise ValueError(f"Please use a date range of {MAX_DAYS} days or less per run.")
        days = [(d_from + timedelta(days=i)).strftime("%d/%m/%Y") for i in range((d_to - d_from).days + 1)]
        filters: dict[str, Any] = {"Date of Registration": days, "Current Name Indicator": "Y"}
        if inp.get("companyTypes"):
            filters["Type"] = list(inp["companyTypes"])
        if inp.get("statuses"):
            filters["Status"] = list(inp["statuses"])
        keywords = [k.strip().upper() for k in (inp.get("nameKeywords") or []) if k and k.strip()]
        exclude_sub = set(inp.get("excludeSubClasses") or [])
        offset = 0
        total = None
        while not self.full:
            res = await self.client.datastore_search(self.rid, filters=filters, limit=PAGE_SIZE, offset=offset, sort="_id")
            total = res.get("total", total)
            recs = res.get("records", [])
            for r in recs:
                name = (r.get("Company Name") or "").upper()
                if keywords and not any(k in name for k in keywords):
                    continue
                if (r.get("Sub Class") or "").strip() in exclude_sub:
                    continue
                await self.push(build_record([r], snapshot=self.snapshot, query=f"{d_from}..{d_to}", matched_by="registration-date"))
                if self.full:
                    break
            if len(recs) < PAGE_SIZE:
                break
            offset += PAGE_SIZE
        log.info("New registrations in range (before keyword filter): %s", total)


async def main() -> None:
    async with Actor:
        inp: dict[str, Any] = await Actor.get_input() or {}
        mode = inp.get("mode") or "lookup"
        client = PoliteClient(min_interval_s=float(inp.get("minSecondsBetweenRequests") or 0.5))
        try:
            await Actor.set_status_message("Finding the latest ASIC company dataset on data.gov.au...")
            resource = await client.find_asic_resource()
            snapshot = (resource.get("last_modified") or resource.get("created") or "")[:10] or None
            Actor.log.info(f"Using ASIC dataset resource {resource['id']} ({resource.get('name')}), snapshot {snapshot}")
            runner = Runner(client, resource["id"], snapshot, inp)

            if mode == "lookup":
                ids = [s for s in (inp.get("identifiers") or []) if str(s).strip()]
                if not ids:
                    raise ValueError("Add at least one ABN or ACN in 'ABNs or ACNs to look up'.")
                await Actor.set_status_message(f"Looking up {len(ids)} ABNs/ACNs...")
                await runner.lookup(ids)
            elif mode == "search":
                names = [s for s in (inp.get("companyNames") or []) if str(s).strip()]
                if not names:
                    raise ValueError("Add at least one company name to search for.")
                await Actor.set_status_message(f"Searching {len(names)} company names...")
                await runner.search(names, int(inp.get("maxResultsPerSearch") or 10))
            elif mode == "newRegistrations":
                await Actor.set_status_message("Collecting newly registered companies...")
                await runner.new_registrations(inp)
            else:
                raise ValueError(f"Unknown mode '{mode}'. Use lookup, search or newRegistrations.")

            summary = {
                "mode": mode, "companiesReturned": runner.pushed, "notFound": runner.not_found,
                "stoppedByCostLimit": runner.stopped_by_limit, "sourceSnapshotDate": snapshot,
                "sourceRequests": client.request_count, "attribution": ATTRIBUTION,
            }
            await Actor.set_value("OUTPUT", summary)
            await Actor.set_status_message(
                f"Done: {runner.pushed} companies returned, {runner.not_found} not found."
                + (" Stopped early: your max cost per run was reached." if runner.stopped_by_limit else ""), is_terminal=True)
        except (ValueError, SourceError) as exc:
            Actor.log.error(str(exc))
            await Actor.fail(status_message=str(exc)[:500])
        finally:
            await client.close()

"""Polite HTTP client for the data.gov.au CKAN API and the ABN Lookup JSON API.

- One request at a time, with a minimum gap between requests (default 0.5 s, i.e. <= 2 req/s).
- Retries on network errors, timeouts, HTTP 429 and 5xx with exponential backoff, honouring Retry-After.
- Clear error messages when the source changes or rejects us.
"""
from __future__ import annotations

import asyncio
import json
import logging
import random
import re
import time
from typing import Any

import httpx

log = logging.getLogger("au-company-register")

CKAN_BASE = "https://data.gov.au/data/api/3/action"
ASIC_PACKAGE_ID = "asic-companies"
ABR_JSON_BASE = "https://abr.business.gov.au/json"
USER_AGENT = "AU-Company-Register-Apify-Actor/1.0 (+https://apify.com; open-data client; polite rate limit)"


class SourceError(RuntimeError):
    """Raised when a data source returns something we cannot use, even after retries."""


class PoliteClient:
    def __init__(self, min_interval_s: float = 0.5, max_retries: int = 5, timeout_s: float = 60.0) -> None:
        self._min_interval = max(0.2, min_interval_s)
        self._max_retries = max_retries
        self._last_request = 0.0
        self._lock = asyncio.Lock()
        self._http = httpx.AsyncClient(
            timeout=httpx.Timeout(timeout_s, connect=20.0),
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
            follow_redirects=True,
        )
        self.request_count = 0

    async def close(self) -> None:
        await self._http.aclose()

    async def _throttle(self) -> None:
        wait = self._min_interval - (time.monotonic() - self._last_request)
        if wait > 0:
            await asyncio.sleep(wait)
        self._last_request = time.monotonic()

    async def get(self, url: str, params: dict[str, Any] | None = None) -> httpx.Response:
        last_exc: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            async with self._lock:
                await self._throttle()
                try:
                    self.request_count += 1
                    resp = await self._http.get(url, params=params)
                except (httpx.TimeoutException, httpx.TransportError) as exc:
                    last_exc = exc
                    resp = None
            if resp is not None:
                if resp.status_code < 400:
                    return resp
                if resp.status_code not in (408, 409, 425, 429) and resp.status_code < 500:
                    raise SourceError(f"{url} returned HTTP {resp.status_code}: {resp.text[:300]}")
                last_exc = SourceError(f"{url} returned HTTP {resp.status_code}")
                retry_after = resp.headers.get("Retry-After", "")
                delay = float(retry_after) if retry_after.isdigit() else None
            else:
                delay = None
            if attempt == self._max_retries:
                break
            delay = delay if delay is not None else min(60.0, 2 ** attempt + random.uniform(0, 1))
            log.warning("Request failed (%s), attempt %d/%d - retrying in %.1fs", last_exc, attempt, self._max_retries, delay)
            await asyncio.sleep(delay)
        raise SourceError(f"Giving up on {url} after {self._max_retries} attempts: {last_exc}")

    # ---------- data.gov.au CKAN ----------
    async def ckan(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        resp = await self.get(f"{CKAN_BASE}/{action}", params=params)
        try:
            body = resp.json()
        except json.JSONDecodeError as exc:
            raise SourceError(f"data.gov.au returned non-JSON for {action}: {resp.text[:200]}") from exc
        if not body.get("success"):
            raise SourceError(f"data.gov.au {action} failed: {body.get('error')}")
        return body["result"]

    async def find_asic_resource(self) -> dict[str, Any]:
        """Find the current, API-queryable ASIC company dataset resource (its id changes every month)."""
        pkg = await self.ckan("package_show", {"id": ASIC_PACKAGE_ID})
        candidates = [
            r for r in pkg.get("resources", [])
            if r.get("datastore_active") and str(r.get("format", "")).upper() in ("CSV", "TSV", "TXT")
        ]
        if not candidates:
            raise SourceError(
                "Could not find a queryable ASIC company dataset on data.gov.au "
                "(package 'asic-companies'). The publisher may have changed the dataset layout."
            )
        candidates.sort(key=lambda r: r.get("last_modified") or r.get("created") or "", reverse=True)
        return candidates[0]

    async def datastore_search(self, resource_id: str, *, filters: dict | None = None, q: Any = None,
                               limit: int = 100, offset: int = 0, sort: str | None = None) -> dict[str, Any]:
        params: dict[str, Any] = {"resource_id": resource_id, "limit": limit, "offset": offset}
        if filters:
            params["filters"] = json.dumps(filters)
        if q is not None:
            params["q"] = json.dumps(q) if isinstance(q, dict) else q
        if sort:
            params["sort"] = sort
        return await self.ckan("datastore_search", params)

    # ---------- ABN Lookup (optional, needs the user's own free GUID) ----------
    async def abn_details(self, abn: str, guid: str) -> dict[str, Any]:
        resp = await self.get(f"{ABR_JSON_BASE}/AbnDetails.aspx", params={"abn": abn, "guid": guid, "callback": "cb"})
        m = re.search(r"^\s*cb\((.*)\)\s*;?\s*$", resp.text, re.S)
        if not m:
            raise SourceError(f"ABN Lookup returned an unexpected response: {resp.text[:200]}")
        data = json.loads(m.group(1))
        msg = (data.get("Message") or "").strip()
        if msg and "not recognised" in msg.lower():
            raise SourceError(f"ABN Lookup rejected the GUID: {msg}. Check your ABN Lookup web services GUID.")
        return data

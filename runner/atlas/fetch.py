"""Pinned HTTPS fetching with per-run robots caching."""

import os
import re
import socket
import zlib
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import AbstractContextManager, contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta
from queue import Empty, Queue
from threading import Event, Lock, Thread
from typing import Protocol
from urllib.parse import SplitResult, urljoin

import httpx

from .clock import Clock, SystemClock
from .netsafe import DomainRule, UnsafeAddress, validate_ip, validate_url

USER_AGENT = "AtlasBot/0.1"
VERIFY_TLS = True
_CONTENT_TYPES = frozenset({
    "text/html", "text/plain", "application/rss+xml", "application/atom+xml",
    "application/xml", "text/xml", "application/json",
})
_REDIRECTS = {301, 302, 303, 307, 308}
_ABSOLUTE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*://")
_SCHEME_PREFIX = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


class FetchBlocked(ValueError):
    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


@dataclass(frozen=True)
class FetchLimits:
    max_bytes: int = 1_000_000
    timeout_seconds: float = 15

    def __post_init__(self) -> None:
        if self.max_bytes < 0 or not 0 < self.timeout_seconds < float("inf"):
            raise ValueError("invalid fetch limits")


@dataclass(frozen=True)
class Fetched:
    body: bytes
    content_type: str
    url: str


class Connector(Protocol):
    def __call__(self, request: httpx.Request) -> AbstractContextManager[httpx.Response]: ...


Resolver = Callable[[str], Sequence[str]]


def _require_live() -> None:
    if os.environ.get("ATLAS_ALLOW_LIVE") != "1":
        raise FetchBlocked("live_disabled")


def system_resolver(host: str) -> list[str]:
    _require_live()
    # An absolute DNS name avoids local resolver search suffixes.
    return [info[4][0] for info in socket.getaddrinfo(
        host + ".", None, type=socket.SOCK_STREAM
    )]


@contextmanager
def https_connector(request: httpx.Request) -> Iterator[httpx.Response]:
    _require_live()
    # The URL carries the IP. httpcore uses sni_hostname for TLS SNI and
    # certificate verification, while HTTP uses the explicit Host header.
    # A fresh client prevents reuse of a TLS connection for another hostname.
    # TLS verification is mandatory and is not configurable.
    with httpx.Client(trust_env=False, follow_redirects=False, verify=VERIFY_TLS) as client:
        response = client.send(request, stream=True, follow_redirects=False)
        try:
            yield response
        finally:
            response.close()


@dataclass(frozen=True)
class _Deadline:
    clock: Clock
    end: datetime
    cancelled: Event

    def remaining(self) -> float:
        seconds = (self.end - self.clock.now()).total_seconds()
        if seconds <= 0 or self.cancelled.is_set():
            raise FetchBlocked("timeout")
        return seconds


def _robots_policy(body: bytes) -> tuple[tuple[tuple[bool, str], ...], float]:
    groups: list[tuple[list[str], list[tuple[bool, str]], float]] = []
    agents: list[str] = []
    rules: list[tuple[bool, str]] = []
    delay = 0.0
    seen_rule = False
    for line in body.decode("utf-8-sig", errors="replace").splitlines():
        field, _, value = line.split("#", 1)[0].partition(":")
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if seen_rule:
                groups.append((agents, rules, delay))
                agents, rules, delay, seen_rule = [], [], 0.0, False
            agents.append(value.lower())
        elif field == "crawl-delay" and agents:
            try:
                parsed = float(value)
            except ValueError:
                continue
            if 0 <= parsed < float("inf"):
                delay = max(delay, parsed)
        elif field in {"allow", "disallow"} and agents:
            seen_rule = True
            if value:
                rules.append((field == "allow", value))
    groups.append((agents, rules, delay))
    specific = [group for group in groups if "atlasbot" in group[0]]
    selected = specific or [group for group in groups if "*" in group[0]]
    return (
        tuple(rule for group in selected for rule in group[1]),
        max((group[2] for group in selected), default=0.0),
    )


def _robots_rules(body: bytes) -> tuple[tuple[bool, str], ...]:
    return _robots_policy(body)[0]


def _robots_allowed(rules: tuple[tuple[bool, str], ...], url: SplitResult) -> bool:
    # Normalize percent-encoded unreserved characters before matching.
    def normalize(value: str) -> str:
        value = "".join(
            char if char.isascii() else "".join(f"%{byte:02X}" for byte in char.encode("utf-8"))
            for char in value
        )

        def replace(match: re.Match[str]) -> str:
            char = chr(int(match[0][1:], 16))
            return char if re.fullmatch(r"[A-Za-z0-9._~-]", char) else match[0].upper()
        return re.sub(r"%[0-9a-fA-F]{2}", replace, value)

    path = normalize((url.path or "/") + ("?" + url.query if url.query else ""))
    best = (0, True)
    for allowed, rule in rules:
        pattern = normalize(rule.removesuffix("$"))
        # Search ordered literal segments instead of using a backtracking regex.
        segments = pattern.split("*")
        if not path.startswith(segments[0]):
            continue
        end = len(path)
        if rule.endswith("$"):
            if len(segments) == 1:
                if path != segments[0]:
                    continue
            elif not path.endswith(segments[-1]):
                continue
            else:
                end -= len(segments.pop())
        position = len(segments[0])
        for segment in segments[1:]:
            start = path.find(segment, position, end)
            if start < 0:
                break
            position = start + len(segment)
        else:
            if position <= end:
                best = max(best, (len(pattern), allowed))
    return best[1]


class SafeFetcher:
    def __init__(
        self, allowlist: Iterable[DomainRule | str], resolver: Resolver = system_resolver,
        connector: Connector = https_connector, clock: Clock | None = None,
        limits: FetchLimits = FetchLimits(), cooldown: object | None = None,
    ):
        self.allowlist = tuple(
            DomainRule(entry) if isinstance(entry, str) else entry for entry in allowlist
        )
        self.resolver = resolver
        self.connector = connector
        self.clock = clock if clock is not None else SystemClock()
        self.limits = limits
        self.cooldown = cooldown
        self._robots: dict[str, tuple[tuple[tuple[bool, str], ...], float]] = {}
        self._lock = Lock()

    def fetch(
        self, url: str, *, max_bytes: int | None = None, hops: list[str] | None = None,
    ) -> Fetched:
        """Record attempted URLs in hops, if supplied. Persist only their hashes."""
        deadline = _Deadline(
            self.clock, self.clock.now() + timedelta(seconds=self.limits.timeout_seconds), Event()
        )
        size = self.limits.max_bytes if max_bytes is None else min(max_bytes, self.limits.max_bytes)
        result: Queue[Fetched | Exception] = Queue(maxsize=1)

        def run() -> None:
            try:
                result.put(self._fetch(url, deadline, size, hops, robots=False))
            except Exception as exc:
                result.put(exc)

        # Blocking DNS or a slow peer cannot extend the caller's deadline.
        # The worker checks cancellation before connecting or following a redirect.
        Thread(target=run, daemon=True).start()
        try:
            outcome = result.get(timeout=self.limits.timeout_seconds)
        except Empty:
            deadline.cancelled.set()
            raise FetchBlocked("timeout") from None
        if isinstance(outcome, FetchBlocked):
            raise outcome
        if isinstance(outcome, Exception):
            raise FetchBlocked("transport") from None
        deadline.remaining()
        return outcome

    def _fetch(
        self, url: str, deadline: _Deadline, size: int, hops: list[str] | None, *, robots: bool,
        initial_ips: tuple[str, ...] = (),
    ) -> Fetched:
        for hop in range(4):
            deadline.remaining()
            if hops is not None:
                hops.append(url)
            try:
                target = validate_url(url, self.allowlist)
                host = target.hostname
                assert host is not None
                addresses = (
                    initial_ips if hop == 0 and initial_ips
                    else self._resolve(host, deadline)
                )
                if not addresses:
                    raise FetchBlocked("dns_empty")
                for address in addresses:
                    validate_ip(address)
            except UnsafeAddress as exc:
                raise FetchBlocked(str(exc)) from None
            except OSError:
                raise FetchBlocked("dns_failure") from None
            deadline.remaining()
            normalized = httpx.URL(target.geturl())
            if not robots:
                target = validate_url(str(normalized), self.allowlist)
                self._check_robots(target, deadline, hops, addresses)
            self._pace(host, deadline)
            pinned = normalized.copy_with(host=addresses[0])
            request = httpx.Request(
                "GET", pinned, headers={
                    "Host": target.netloc, "User-Agent": USER_AGENT, "Accept-Encoding": "gzip",
                },
                extensions={
                    "sni_hostname": host,
                    "timeout": httpx.Timeout(deadline.remaining()).as_dict(),
                },
            )
            try:
                with self.connector(request) as response:
                    deadline.remaining()
                    if response.status_code in _REDIRECTS:
                        if hop == 3:
                            raise FetchBlocked("redirect_limit")
                        location = response.headers.get("location", "")
                        absolute = _ABSOLUTE.match(location)
                        if (
                            not location or location.startswith("//")
                            or re.search(r"[\s\\\x00-\x1f\x7f]", location)
                            or (_SCHEME_PREFIX.match(location) and not absolute)
                        ):
                            raise FetchBlocked("invalid_redirect")
                        url = location if absolute else urljoin(target.geturl(), location)
                        continue
                    if robots and 400 <= response.status_code < 500:
                        return Fetched(b"", "text/plain", target.geturl())
                    if not 200 <= response.status_code < 300:
                        raise FetchBlocked("robots_unavailable" if robots else "http_status")
                    content_type = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
                    if content_type not in _CONTENT_TYPES:
                        raise FetchBlocked("content_type")
                    return Fetched(self._body(response, deadline, size), content_type, target.geturl())
            except (httpx.TimeoutException, TimeoutError):
                raise FetchBlocked("timeout") from None
            except (httpx.HTTPError, OSError):
                raise FetchBlocked("transport") from None
        raise FetchBlocked("redirect_limit")

    def _check_robots(
        self, target: SplitResult, deadline: _Deadline, hops: list[str] | None,
        addresses: tuple[str, ...],
    ) -> None:
        with self._lock:
            policy = self._robots.get(target.netloc)
        if policy is None:
            robots_url = f"https://{target.netloc}/robots.txt"
            try:
                result = self._fetch(
                    robots_url, deadline, self.limits.max_bytes, hops, robots=True,
                    # The initial robots request uses the already-validated DNS snapshot.
                    initial_ips=addresses,
                )
            except FetchBlocked as exc:
                if exc.reason in {"timeout", "live_disabled", "crawl_delay"}:
                    raise
                raise FetchBlocked("robots_unavailable") from None
            policy = _robots_policy(result.body)
            with self._lock:
                self._robots[target.netloc] = policy
        if not _robots_allowed(policy[0], target):
            raise FetchBlocked("robots_disallowed")


    def _resolve(self, host: str, deadline: _Deadline) -> tuple[str, ...]:
        remaining = deadline.remaining()
        outcome: Queue[tuple[bool, object]] = Queue(maxsize=1)

        def run() -> None:
            try:
                outcome.put((True, tuple(self.resolver(host))))
            except Exception as exc:
                outcome.put((False, exc))

        # A hung OS lookup cannot be cancelled; this only bounds the wait.
        Thread(target=run, daemon=True).start()
        try:
            ok, payload = outcome.get(timeout=remaining)
        except Empty:
            raise FetchBlocked("timeout") from None
        if ok:
            return payload  # type: ignore[return-value]
        if isinstance(payload, FetchBlocked):
            raise payload
        if isinstance(payload, OSError):
            raise FetchBlocked("dns_failure") from None
        raise FetchBlocked("dns_failure") from None

    def _interval(self, host: str) -> float:
        configured = 0.0
        for rule in self.allowlist:
            if host == rule.domain or (
                rule.include_subdomains and host.endswith("." + rule.domain)
            ):
                configured = max(configured, rule.min_interval_s)
        with self._lock:
            cached = [delay for netloc, (_, delay) in self._robots.items() if netloc.split(":")[0] == host]
        return max([configured, *cached], default=configured)

    def _pace(self, host: str, deadline: _Deadline) -> None:
        interval = self._interval(host)
        if self.cooldown is None or interval <= 0:
            return
        wait = self.cooldown.claim(host, interval, deadline.end)  # type: ignore[attr-defined]
        if wait <= 0:
            return
        # Sleep in short steps so a cancelled deadline can still abort the wait.
        until = self.clock.now() + timedelta(seconds=wait)
        while True:
            leftover = (until - self.clock.now()).total_seconds()
            if leftover <= 0:
                return
            deadline.remaining()
            self.clock.sleep(leftover if leftover < 0.05 else 0.05)

    @staticmethod
    def _body(response: httpx.Response, deadline: _Deadline, size: int) -> bytes:
        encoding = response.headers.get("content-encoding", "identity").strip().lower()
        if encoding not in {"gzip", "identity"}:
            raise FetchBlocked("content_encoding")
        decoder = zlib.decompressobj(16 + zlib.MAX_WBITS) if encoding == "gzip" else None
        body = bytearray()
        try:
            for chunk in response.iter_raw():
                deadline.remaining()
                if decoder is not None:
                    chunk = decoder.decompress(chunk, size - len(body) + 1)
                    if decoder.unused_data:
                        raise FetchBlocked("content_encoding")
                if len(body) + len(chunk) > size:
                    raise FetchBlocked("size")
                body.extend(chunk)
        except zlib.error:
            raise FetchBlocked("content_encoding") from None
        if decoder is not None and not decoder.eof:
            raise FetchBlocked("content_encoding")
        deadline.remaining()
        return bytes(body)

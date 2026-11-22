"""URL and resolved-address checks for outbound reads."""

import ipaddress
import re
from collections.abc import Iterable
from dataclasses import dataclass
from urllib.parse import SplitResult, urlsplit


class UnsafeAddress(ValueError):
    pass


_NAT64 = ipaddress.IPv6Network("64:ff9b::/96")
_LOCAL_NAT64 = ipaddress.IPv6Network("64:ff9b:1::/48")
# Keep these special-use checks consistent across ipaddress versions.
_SPECIAL_V4 = tuple(map(ipaddress.IPv4Network, ("192.0.0.0/24", "192.88.99.0/24", "198.18.0.0/15")))
_SPECIAL_V6 = tuple(map(ipaddress.IPv6Network, (
    "100::/64", "100:0:0:1::/64", "2001::/23", "2001:db8::/32",
    "3fff::/20", "fec0::/10",
)))


def validate_ip(ip: str) -> None:
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        raise UnsafeAddress("invalid_ip") from None
    if isinstance(address, ipaddress.IPv6Address):
        if address.scope_id is not None:
            raise UnsafeAddress("unsafe_ip")
        if address.ipv4_mapped is not None:
            return validate_ip(str(address.ipv4_mapped))
        if address.sixtofour is not None:
            return validate_ip(str(address.sixtofour))
        if address.teredo is not None:
            for embedded in address.teredo:
                validate_ip(str(embedded))
            return
        if address in _NAT64:
            return validate_ip(str(ipaddress.IPv4Address(int(address) & 0xffffffff)))
        if address in _LOCAL_NAT64 or any(address in net for net in _SPECIAL_V6):
            raise UnsafeAddress("unsafe_ip")
    elif any(address in net for net in _SPECIAL_V4):
        raise UnsafeAddress("unsafe_ip")
    if not address.is_global or address.is_multicast or address.is_reserved:
        raise UnsafeAddress("unsafe_ip")


def normalize_domain(domain: str) -> str:
    try:
        host = domain.encode("idna").decode("ascii").lower()
    except UnicodeError:
        raise UnsafeAddress("invalid_host") from None
    labels = host.split(".")
    if len(host) > 253 or not all(
        re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
        for label in labels
    ):
        raise UnsafeAddress("invalid_host")
    if re.fullmatch(r"(?:[0-9]+|0x[0-9a-f]*)", labels[-1]):
        raise UnsafeAddress("ip_literal")
    if host == "metadata" or host == "metadata.google.internal" or host.endswith(
        ".metadata.google.internal"
    ):
        raise UnsafeAddress("metadata_host")
    return host


@dataclass(frozen=True)
class DomainRule:
    domain: str
    include_subdomains: bool = False
    ports: tuple[int, ...] = (443,)
    min_interval_s: float = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, "domain", normalize_domain(self.domain))
        interval = self.min_interval_s
        if type(interval) not in (int, float) or not 0 <= interval < float("inf"):
            raise UnsafeAddress("invalid_interval")
        object.__setattr__(self, "min_interval_s", float(interval))


def validate_url(url: str, allowlist: Iterable[DomainRule | str]) -> SplitResult:
    if not isinstance(url, str) or re.search(r"[\s\\\x00-\x1f\x7f]", url):
        raise UnsafeAddress("invalid_url")
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        raise UnsafeAddress("invalid_url") from None
    if parts.scheme != "https":
        raise UnsafeAddress("scheme")
    if "@" in parts.netloc or "[" in parts.netloc or not parts.hostname:
        raise UnsafeAddress("invalid_host")
    host = normalize_domain(parts.hostname)
    port = 443 if port is None else port
    for entry in allowlist:
        rule = DomainRule(entry) if isinstance(entry, str) else entry
        if port in rule.ports and (
            host == rule.domain or rule.include_subdomains and host.endswith("." + rule.domain)
        ):
            authority = host if port == 443 else f"{host}:{port}"
            return parts._replace(netloc=authority, fragment="")
    raise UnsafeAddress("allowlist")

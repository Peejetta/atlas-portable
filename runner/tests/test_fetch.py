import gzip
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta

import httpx
import pytest

from atlas.fetch import FetchBlocked, FetchLimits, SafeFetcher
from atlas.netsafe import DomainRule, UnsafeAddress, validate_ip, validate_url


@pytest.mark.parametrize("address", [
    "127.0.0.1", "::1", "10.0.0.1", "172.31.0.1", "192.168.0.1", "fc00::1", "fd00:ec2::254",
    "169.254.0.1", "169.254.169.254", "fe80::1", "100.64.0.1", "100.127.255.255",
    "224.0.0.1", "ff02::1", "0.0.0.0", "::", "240.0.0.1", "192.0.2.1", "198.51.100.1",
    "203.0.113.1", "2001:db8::1", "3fff::1", "::ffff:127.0.0.1", "::ffff:169.254.169.254",
    "2002:7f00:1::", "64:ff9b::a9fe:a9fe", "64:ff9b:1::1",
    "2001:0:808:808:0:0:f5ff:fffe", "2001:0:a00:1:0:0:f7f7:f7f7", "fe80::1%eth0",
])
def test_unsafe_addresses(address):
    with pytest.raises(UnsafeAddress):
        validate_ip(address)


@pytest.mark.parametrize("address", ["8.8.8.8", "2606:4700::1111", "::ffff:8.8.8.8"])
def test_public_addresses(address):
    validate_ip(address)


@pytest.mark.parametrize("url", [
    "http://example.com", "https://me@example.com", "https://example.com:444", "https://example.com.",
    "https://example.com。", "https://notexample.com", "https://example.com.evil", "https://metadata.google.internal",
    "https://2130706433", "https://017700000001", "https://0x7f000001", "https://0177.0.0.1",
    "https://127.1", "https://[::1]", "https://[2606:4700::1111]", "https://%65xample.com",
])
def test_url_refusal(url):
    with pytest.raises(UnsafeAddress):
        validate_url(url, [DomainRule("example.com", True)])


def test_domain_rules():
    rules = [DomainRule("BÜCHER.example", True, (443, 8443))]
    assert validate_url("https://Sub.Bücher.example:8443/a#b", rules).geturl() == (
        "https://sub.xn--bcher-kva.example:8443/a"
    )
    with pytest.raises(UnsafeAddress, match="allowlist"):
        validate_url("https://sub.example.com", ["example.com"])


class Chunks(httpx.SyncByteStream):
    def __init__(self, chunks):
        self.chunks = chunks

    def __iter__(self):
        yield from self.chunks


def reply(status=200, body=(b"hello",), **headers):
    return httpx.Response(status, headers={"content-type": "text/plain", **headers}, stream=Chunks(body))


class Fake:
    def __init__(self, routes=None, resolve=None):
        self.routes = routes or {}
        self.resolve = resolve or (lambda host: ["8.8.8.8"])
        self.lookups = []
        self.requests = []

    def resolver(self, host):
        self.lookups.append(host)
        return self.resolve(host)

    @contextmanager
    def connector(self, request):
        self.requests.append(request)
        path = request.url.path
        key = (request.headers["Host"], path)
        response = self.routes.get(key, self.routes.get(path))
        if response is None:
            response = reply(404) if path == "/robots.txt" else reply()
        try:
            yield response
        finally:
            response.close()

    def fetcher(self, **kwargs):
        return SafeFetcher(["news.example", "next.example"], self.resolver, self.connector, **kwargs)


def test_pinned_rebinding_and_robots_cache():
    answers = iter([["2606:4700::1111"], ["127.0.0.1"]])
    fake = Fake(resolve=lambda host: next(answers))
    fetcher = fake.fetcher()
    assert fetcher.fetch("https://news.example/story").body == b"hello"
    assert fake.lookups == ["news.example"]
    for request in fake.requests:
        assert request.url.host == "2606:4700::1111"
        assert request.headers["Host"] == request.extensions["sni_hostname"] == "news.example"
        assert request.headers["User-Agent"] == "AtlasBot/0.1"
        assert "cookie" not in request.headers and "authorization" not in request.headers
    with pytest.raises(FetchBlocked, match="unsafe_ip"):
        fetcher.fetch("https://news.example/story")


@pytest.mark.parametrize("answers, reason", [(["8.8.8.8", "10.0.0.1"], "unsafe_ip"), ([], "dns_empty")])
def test_every_dns_answer_is_checked(answers, reason):
    fake = Fake(resolve=lambda host: answers)
    with pytest.raises(FetchBlocked, match=reason):
        fake.fetcher().fetch("https://news.example/")
    assert not fake.requests


@pytest.mark.parametrize("location, reason", [
    ("https://next.example/story", "unsafe_ip"),
    ("https://other.example/story", "allowlist"),
    ("http://news.example/story", "scheme"),
    ("https:///news.example/story", "invalid_host"),
    ("//news.example/story", "invalid_redirect"),
    ("/\\other.example/story", "invalid_redirect"),
])
def test_redirect_checks(location, reason):
    fake = Fake({"/": reply(302, location=location)}, lambda host: [
        "169.254.169.254" if host == "next.example" else "8.8.8.8"
    ])
    with pytest.raises(FetchBlocked, match=reason):
        fake.fetcher().fetch("https://news.example/")
    assert [req.url.path for req in fake.requests] == ["/robots.txt", "/"]


@pytest.mark.parametrize("count", [1, 2, 3, 4])
def test_redirect_limit_and_relative_hops(count):
    fake = Fake({
        f"/p{i}": reply(302, location=f"p{i+1}", **{"set-cookie": "fixture=1"})
        for i in range(count)
    })
    fetcher = fake.fetcher()
    if count == 4:
        with pytest.raises(FetchBlocked, match="redirect_limit"):
            fetcher.fetch("https://news.example/p0")
    else:
        assert fetcher.fetch("https://news.example/p0").url == f"https://news.example/p{count}"
    assert fake.lookups == ["news.example"] * min(count + 1, 4)
    assert sum(req.url.path == "/robots.txt" for req in fake.requests) == 1
    assert all("cookie" not in req.headers for req in fake.requests)


def test_allowlisted_cross_host_redirect():
    fake = Fake({"/": reply(302, location="https://next.example/story")})
    assert fake.fetcher().fetch("https://news.example/").url == "https://next.example/story"
    assert fake.requests[-1].extensions["sni_hostname"] == "next.example"


@pytest.mark.parametrize("status, path, reason", [
    (200, "/private/file", "robots_disallowed"), (200, "/private/public", None),
    (200, "/else/%73ecret", "robots_disallowed"), (404, "/private/file", None),
    (503, "/", "robots_unavailable"),
])
def test_robots(status, path, reason):
    fake = Fake({"/robots.txt": reply(status, (
        b"User-agent: *\nDisallow: /\nUser-agent: AtlasBot\n"
        b"Disallow: /private/\nAllow: /private/public\nDisallow: /*/secret$\n",
    ))})
    if reason:
        with pytest.raises(FetchBlocked, match=reason):
            fake.fetcher().fetch("https://news.example" + path)
        assert len(fake.requests) == 1
    else:
        assert fake.fetcher().fetch("https://news.example" + path).body == b"hello"


@pytest.mark.parametrize("body, headers, reason", [
    ((b"a" * 5, b"b" * 5), {}, "size"),
    ((gzip.compress(b"a" * 100_000),), {"content-encoding": "gzip"}, "size"),
    ((b"hello",), {"content-type": "image/png"}, "content_type"),
    ((b"bad gzip",), {"content-encoding": "gzip"}, "content_encoding"),
    ((gzip.compress(b"hello"),), {"content-encoding": "gzip"}, None),
])
def test_stream_limits(body, headers, reason):
    fetcher = Fake({"/": reply(200, body, **headers)}).fetcher(limits=FetchLimits(max_bytes=8))
    if reason:
        with pytest.raises(FetchBlocked, match=reason):
            fetcher.fetch("https://news.example/")
    else:
        assert fetcher.fetch("https://news.example/").body == b"hello"


def test_robots_timeout_from_total_deadline():
    class FakeClock:
        now_value = datetime(2026, 11, 21, tzinfo=UTC)

        def now(self):
            return self.now_value

    clock = FakeClock()

    def slow_robots():
        clock.now_value += timedelta(seconds=2)
        yield b"User-agent: *"

    fake = Fake({"/robots.txt": reply(200, slow_robots())})
    with pytest.raises(FetchBlocked, match="timeout"):
        fake.fetcher(clock=clock, limits=FetchLimits(timeout_seconds=1)).fetch("https://news.example/")
    assert len(fake.requests) == 1


def test_same_host_redirect_requires_fresh_dns_validation():
    answers = iter([["8.8.8.8"], ["169.254.169.254"]])
    fake = Fake({"/": reply(302, location="/new")}, resolve=lambda host: next(answers))
    with pytest.raises(FetchBlocked, match="unsafe_ip"):
        fake.fetcher().fetch("https://news.example/")
    assert [req.url.path for req in fake.requests] == ["/robots.txt", "/"]
    assert fake.lookups == ["news.example", "news.example"]


def test_relative_robots_redirect_is_pinned_and_checked():
    fake = Fake({
        "/robots.txt": reply(301, location="/rules"),
        "/rules": reply(200, (b"User-agent: AtlasBot\nDisallow: /private",)),
    })
    with pytest.raises(FetchBlocked, match="robots_disallowed"):
        fake.fetcher().fetch("https://news.example/private")
    assert [req.url.path for req in fake.requests] == ["/robots.txt", "/rules"]
    assert fake.lookups == ["news.example", "news.example"]

"""Recorded HTTP and provider responses for the offline CLI mode."""

import json
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import httpx

from .config import ConfigError
from .fetch import Connector, Resolver
from .transport import ChatResponse, MockTransport


def recorded_transports(directory: Path) -> tuple[MockTransport, Resolver, Connector]:
    def fixture(name: str) -> bytes:
        if not isinstance(name, str) or Path(name).name != name:
            raise ValueError("expected a fixture filename")
        return (directory / name).read_bytes()

    try:
        manifest = json.loads(fixture("manifest.json"))
        replies = {
            url: (row["content_type"], fixture(row["file"]))
            for url, row in manifest["http"].items()
        }
        script = []
        for row in manifest["chat"]:
            counts = [row[field] for field in ("prompt_tokens", "completion_tokens", "cost_micro")]
            if any(type(value) is not int or value < 0 for value in counts):
                raise ValueError("expected nonnegative integer usage and cost")
            script.append(ChatResponse(fixture(row["file"]).decode("utf-8"), None, *counts))
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as exc:
        raise ConfigError("invalid mock fixture manifest") from exc

    def resolve(host: str) -> list[str]:
        return ["93.184.216.34"]

    @contextmanager
    def connect(request: httpx.Request) -> Iterator[httpx.Response]:
        url = request.url.copy_with(netloc=request.headers["Host"].encode("ascii"))
        if str(url) not in replies:
            yield httpx.Response(404)
            return
        content_type, body = replies[str(url)]
        yield httpx.Response(
            200, headers={"Content-Type": content_type}, stream=httpx.ByteStream(body),
        )

    return MockTransport(script), resolve, connect

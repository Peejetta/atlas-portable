"""Provider transport boundary and offline scripted transport."""

import json
import os
from collections import deque
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol

import httpx

from .money import to_micro


@dataclass(frozen=True)
class ChatRequest:
    model: str
    messages: Sequence[Mapping[str, str]]
    max_tokens: int
    client_request_id: str
    timeout_s: float


@dataclass(frozen=True)
class ChatResponse:
    text: str
    generation_id: str | None
    prompt_tokens: int
    completion_tokens: int
    cost_micro: int | None = None


@dataclass(frozen=True)
class GenStats:
    prompt_tokens: int
    completion_tokens: int
    cost_micro: int
    generation_id: str | None = None


class Transport(Protocol):
    def chat(self, request: ChatRequest) -> ChatResponse: ...
    def generation_stats(self, generation_id: str) -> GenStats | None: ...


class UnknownOutcome(RuntimeError):
    def __init__(self, message: str = "", *, generation_id: str | None = None):
        self.generation_id = generation_id
        super().__init__(message)


class PreSendError(UnknownOutcome):
    pass


class TimeoutAfterSend(UnknownOutcome):
    pass


class ProviderError(RuntimeError):
    def __init__(
        self, status: int, body_excerpt: str, *, generation_id: str | None = None,
    ):
        self.status = status
        self.body_excerpt = body_excerpt
        self.generation_id = generation_id
        super().__init__(f"provider HTTP {status}")

    @property
    def definite(self) -> bool:
        return 400 <= self.status < 600 and bool(self.body_excerpt.strip())


class MockTransport:
    def __init__(
        self, script: Iterable[ChatResponse | BaseException] = (),
        stats: Mapping[str, GenStats] | None = None,
    ):
        self.script = deque(script)
        self.stats = dict(stats or {})
        self.requests: list[ChatRequest] = []
        self.stats_requests: list[str] = []

    def chat(self, request: ChatRequest) -> ChatResponse:
        self.requests.append(request)
        outcome = self.script.popleft()
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome

    def generation_stats(self, generation_id: str) -> GenStats | None:
        self.stats_requests.append(generation_id)
        return self.stats.get(generation_id)


def _count(value: object) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("invalid provider token count")
    return value


def _cost(value: str | int | Decimal) -> int:
    if Decimal(value) < 0:
        raise ValueError("invalid provider charge")
    return to_micro(value)


class OpenRouterTransport:
    _base_url = "https://openrouter.ai/api/v1"

    def __init__(
        self, key_env: str, *, http_transport: httpx.MockTransport | None = None,
        credential_reader: Callable[[str], str | None] = os.getenv,
    ):
        self.key_env = key_env
        self._http_transport = http_transport
        self._credential_reader = credential_reader

    def _request(
        self, method: str, path: str, timeout: float, *,
        body: dict | None = None, params: Mapping[str, str] | None = None,
        request_id: str | None = None,
    ) -> httpx.Response:
        if os.getenv("ATLAS_ALLOW_LIVE") != "1":
            raise PreSendError("OpenRouter requires ATLAS_ALLOW_LIVE=1")
        key = self._credential_reader(self.key_env)
        if not key:
            raise PreSendError("OpenRouter credential is missing")
        headers = {"Authorization": f"Bearer {key}"}
        if request_id is not None:
            headers["X-Client-Request-Id"] = request_id
        try:
            with httpx.Client(
                transport=self._http_transport, follow_redirects=False, trust_env=False,
            ) as client:
                response = client.request(
                    method, self._base_url + path, headers=headers, json=body,
                    params=params, timeout=timeout,
                )
        except (httpx.ConnectError, httpx.ConnectTimeout, httpx.PoolTimeout):
            raise PreSendError("connection failed before sending") from None
        except httpx.TimeoutException:
            raise TimeoutAfterSend("provider request timed out") from None
        except httpx.HTTPError:
            raise UnknownOutcome("provider request failed") from None
        if not response.is_success:
            raise ProviderError(
                response.status_code, response.text.replace(key, "[redacted]")[:256],
            )
        return response

    def chat(self, request: ChatRequest) -> ChatResponse:
        response = self._request(
            "POST", "/chat/completions", request.timeout_s, request_id=request.client_request_id,
            body={
                "model": request.model,
                "messages": [dict(message) for message in request.messages],
                "max_tokens": request.max_tokens,
                "metadata": {"client_request_id": request.client_request_id},
            },
        )
        generation_id = None
        try:
            data = json.loads(response.content, parse_float=Decimal)
            identifier = data.get("id")
            if isinstance(identifier, str) and identifier:
                generation_id = identifier
            usage = data["usage"]
            content = data["choices"][0]["message"]["content"]
            if not isinstance(content, str):
                raise ValueError("invalid provider content")
            cost = usage.get("cost")
            return ChatResponse(
                content, generation_id, _count(usage["prompt_tokens"]),
                _count(usage["completion_tokens"]), _cost(cost) if cost is not None else None,
            )
        except (ValueError, ArithmeticError, AttributeError, TypeError, KeyError, IndexError):
            raise UnknownOutcome("invalid provider response", generation_id=generation_id) from None

    def generation_stats(self, generation_id: str) -> GenStats | None:
        try:
            response = self._request("GET", "/generation", 30, params={"id": generation_id})
        except ProviderError as exc:
            if exc.status == 404:
                return None
            raise
        try:
            data = json.loads(response.content, parse_float=Decimal)["data"]
            return GenStats(
                _count(data["native_tokens_prompt"]), _count(data["native_tokens_completion"]),
                _cost(data["total_cost"]), generation_id,
            )
        except (ValueError, ArithmeticError, TypeError, KeyError):
            raise UnknownOutcome("invalid generation stats") from None

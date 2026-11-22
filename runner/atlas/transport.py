"""Provider transport boundary and offline scripted transport."""

import json
import re
from collections import deque
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol
import os

import httpx

from .money import to_micro

_SECRET_PATTERN = re.compile(
    r"(?i)(?:bearer\s+[a-z0-9._\-]+|sk-or-v1-[a-z0-9]+|sk-[a-z0-9]{8,})"
)
_CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f]+")


@dataclass(frozen=True)
class ChatRequest:
    model: str
    messages: Sequence[Mapping[str, str]]
    max_tokens: int
    client_request_id: str
    timeout_s: float
    reasoning: Mapping[str, object] | None = None


@dataclass(frozen=True)
class ChatResponse:
    text: str
    generation_id: str | None
    prompt_tokens: int
    completion_tokens: int
    cost_micro: int | None = None
    finish_reason: str | None = None
    reasoning_tokens: int | None = None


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
    def __init__(
        self, message: str = "", *, generation_id: str | None = None,
        model: str | None = None, http_status: int | None = None,
    ):
        self.generation_id = generation_id
        self.model = model
        self.http_status = http_status
        super().__init__(message)


class PreSendError(UnknownOutcome):
    pass


class TimeoutAfterSend(UnknownOutcome):
    pass


class ProviderError(RuntimeError):
    def __init__(
        self, status: int, body_excerpt: str, *, generation_id: str | None = None,
        model: str | None = None, error_code: str | None = None,
        error_message: str | None = None,
    ):
        self.status = status
        self.body_excerpt = body_excerpt
        self.generation_id = generation_id
        self.model = model
        self.error_code = error_code
        self.error_message = error_message
        super().__init__(f"provider HTTP {status}")

    @property
    def definite(self) -> bool:
        return 400 <= self.status < 600 and bool(self.body_excerpt.strip())


class EmptyModelAnswer(RuntimeError):
    """HTTP 200 with a billed response that contained no usable answer."""

    def __init__(
        self, message: str = "", *, generation_id: str | None = None,
        prompt_tokens: int, completion_tokens: int, cost_micro: int | None,
        finish_reason: str | None = None, reasoning_tokens: int | None = None,
        model: str | None = None, http_status: int = 200,
    ):
        self.generation_id = generation_id
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.cost_micro = cost_micro
        self.finish_reason = finish_reason
        self.reasoning_tokens = reasoning_tokens
        self.model = model
        self.http_status = http_status
        super().__init__(message or format_empty_answer(self))

    def as_response(self) -> ChatResponse:
        return ChatResponse(
            "", self.generation_id, self.prompt_tokens, self.completion_tokens,
            self.cost_micro, self.finish_reason, self.reasoning_tokens,
        )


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


def redact_secret(text: str, key: str | None = None) -> str:
    if key:
        text = text.replace(key, "[redacted]")
    return _SECRET_PATTERN.sub("[redacted]", text)


def safe_excerpt(value: object, key: str | None = None, limit: int = 160) -> str:
    text = redact_secret(str(value), key)
    text = _CONTROL_CHARS.sub(" ", text).strip()
    return text[:limit]


def format_empty_answer(exc: EmptyModelAnswer) -> str:
    parts = [
        f"finish_reason={exc.finish_reason}",
        f"reasoning_tokens={exc.reasoning_tokens}",
        f"completion_tokens={exc.completion_tokens}",
        f"prompt_tokens={exc.prompt_tokens}",
    ]
    if exc.model:
        parts.append(f"model={safe_excerpt(exc.model, limit=80)}")
    if exc.generation_id:
        parts.append(f"generation_id={safe_excerpt(exc.generation_id, limit=80)}")
    parts.append(f"http_status={exc.http_status}")
    return "model returned no answer (" + ", ".join(parts) + ")"


def describe_model_failure(exc: BaseException, key: str | None = None) -> str:
    """User-facing reason: status, error excerpt, tokens, model and id. Never the key."""
    if isinstance(exc, EmptyModelAnswer):
        return redact_secret(str(exc), key)
    model = getattr(exc, "model", None)
    generation_id = getattr(exc, "generation_id", None)
    http_status = getattr(exc, "http_status", None)
    parts: list[str] = []
    if isinstance(exc, ProviderError):
        parts.append(f"http_status={exc.status}")
        if exc.error_code:
            parts.append(f"error_code={safe_excerpt(exc.error_code, key, 64)}")
        if exc.error_message:
            parts.append(f"error={safe_excerpt(exc.error_message, key)}")
        elif exc.body_excerpt.strip():
            parts.append(f"error={safe_excerpt(exc.body_excerpt, key)}")
    else:
        if http_status is not None:
            parts.append(f"http_status={http_status}")
        message = safe_excerpt(exc, key)
        if message:
            parts.append(f"reason={message}")
    if model:
        parts.append(f"model={safe_excerpt(model, key, 80)}")
    if generation_id:
        parts.append(f"generation_id={safe_excerpt(generation_id, key, 80)}")
    detail = ", ".join(parts)
    return redact_secret(
        "model request failed" + (f" ({detail})" if detail else ""), key,
    )


def _count(value: object) -> int:
    if type(value) is not int or value < 0:
        raise ValueError("invalid provider token count")
    return value


def _cost(value: str | int | Decimal) -> int:
    if Decimal(value) < 0:
        raise ValueError("invalid provider charge")
    return to_micro(value)


def _reasoning_tokens(usage: object) -> int | None:
    if not isinstance(usage, Mapping):
        return None
    details = usage.get("completion_tokens_details")
    if not isinstance(details, Mapping):
        details = usage.get("output_tokens_details")
    source = details if isinstance(details, Mapping) else usage
    value = source.get("reasoning_tokens")
    if value is None:
        return None
    try:
        return _count(value)
    except ValueError:
        return None


def _provider_error_fields(
    text: str, key: str | None,
) -> tuple[str, str | None, str | None]:
    excerpt = safe_excerpt(text, key, 256)
    code = message = None
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return excerpt, None, None
    error = data.get("error") if isinstance(data, dict) else None
    if isinstance(error, dict):
        raw_code = error.get("code", error.get("type"))
        raw_message = error.get("message")
        if isinstance(raw_code, (str, int)):
            code = safe_excerpt(raw_code, key, 64)
        if isinstance(raw_message, str):
            message = safe_excerpt(raw_message, key)
    elif isinstance(error, str):
        message = safe_excerpt(error, key)
    return excerpt, code or None, message or None


def _chat_body(request: ChatRequest) -> dict[str, object]:
    body: dict[str, object] = {
        "model": request.model,
        "messages": [dict(message) for message in request.messages],
        "max_tokens": request.max_tokens,
        "metadata": {"client_request_id": request.client_request_id},
    }
    if request.reasoning:
        body["reasoning"] = dict(request.reasoning)
    return body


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
        request_id: str | None = None, model: str | None = None,
    ) -> httpx.Response:
        if os.getenv("ATLAS_ALLOW_LIVE") != "1":
            raise PreSendError("OpenRouter requires ATLAS_ALLOW_LIVE=1", model=model)
        key = self._credential_reader(self.key_env)
        if not key:
            raise PreSendError("OpenRouter credential is missing", model=model)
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
            raise PreSendError("connection failed before sending", model=model) from None
        except httpx.TimeoutException:
            raise TimeoutAfterSend("provider request timed out", model=model) from None
        except httpx.HTTPError:
            raise UnknownOutcome("provider request failed", model=model) from None
        if not response.is_success:
            excerpt, code, message = _provider_error_fields(response.text, key)
            raise ProviderError(
                response.status_code, excerpt, model=model,
                error_code=code, error_message=message,
            )
        return response

    def chat(self, request: ChatRequest) -> ChatResponse:
        response = self._request(
            "POST", "/chat/completions", request.timeout_s, request_id=request.client_request_id,
            body=_chat_body(request), model=request.model,
        )
        return _parse_chat_response(response, request.model)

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


def _parse_chat_response(response: httpx.Response, model: str | None) -> ChatResponse:
    generation_id = None
    billed: dict[str, object] | None = None
    try:
        data = json.loads(response.content, parse_float=Decimal)
        identifier = data.get("id")
        if isinstance(identifier, str) and identifier:
            generation_id = identifier
        usage = data["usage"]
        prompt_tokens = _count(usage["prompt_tokens"])
        completion_tokens = _count(usage["completion_tokens"])
        cost = usage.get("cost")
        cost_micro = _cost(cost) if cost is not None else None
        reasoning_tokens = _reasoning_tokens(usage)
        billed = {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "cost_micro": cost_micro,
            "reasoning_tokens": reasoning_tokens,
            "finish_reason": None,
        }
        choice = data["choices"][0]
        finish_reason = choice.get("finish_reason")
        if finish_reason is not None and type(finish_reason) is not str:
            raise ValueError("invalid finish_reason")
        billed["finish_reason"] = finish_reason
        content = choice["message"]["content"]
        if isinstance(content, str) and content.strip():
            return ChatResponse(
                content, generation_id, prompt_tokens, completion_tokens,
                cost_micro, finish_reason, reasoning_tokens,
            )
        raise _empty_answer(billed, generation_id, model, response.status_code)
    except EmptyModelAnswer:
        raise
    except (ValueError, ArithmeticError, AttributeError, TypeError, KeyError, IndexError):
        if billed is not None:
            raise _empty_answer(billed, generation_id, model, response.status_code) from None
        raise UnknownOutcome(
            "invalid provider response", generation_id=generation_id,
            model=model, http_status=response.status_code,
        ) from None


def _empty_answer(
    billed: Mapping[str, object], generation_id: str | None, model: str | None, status: int,
) -> EmptyModelAnswer:
    exc = EmptyModelAnswer(
        generation_id=generation_id,
        prompt_tokens=int(billed["prompt_tokens"]),  # type: ignore[arg-type]
        completion_tokens=int(billed["completion_tokens"]),  # type: ignore[arg-type]
        cost_micro=billed["cost_micro"],  # type: ignore[arg-type]
        finish_reason=billed.get("finish_reason"),  # type: ignore[arg-type]
        reasoning_tokens=billed.get("reasoning_tokens"),  # type: ignore[arg-type]
        model=model, http_status=status,
    )
    return exc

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
_GENERATION_ID = re.compile(r"^gen-[A-Za-z0-9_-]{1,64}$")
_MODEL_SLUG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._/-]{0,79}$")

# Allowlisted diagnostic categories only. Provider message text is never logged.
ERROR_CATEGORIES = frozenset({
    "auth", "insufficient_credits", "rate_limited", "bad_request",
    "model_unavailable", "provider_error", "timeout", "empty_answer",
    "invalid_response", "unknown",
})
FINISH_REASONS = frozenset({
    "stop", "length", "content_filter", "tool_calls", "function_call", "error",
})
_STATUS_CATEGORY = {
    400: "bad_request",
    401: "auth",
    403: "auth",
    402: "insufficient_credits",
    404: "model_unavailable",
    408: "timeout",
    413: "bad_request",
    415: "bad_request",
    422: "bad_request",
    429: "rate_limited",
}
# String provider codes inform the category only; they are never printed.
_CODE_CATEGORY = {
    "invalid_api_key": "auth",
    "no_endpoints": "model_unavailable",
    "model_not_found": "model_unavailable",
    "payload_too_large": "bad_request",
}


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
        category: str | None = None,
    ):
        self.generation_id = safe_generation_id(generation_id)
        self.model = safe_model_slug(model)
        self.http_status = _http_status(http_status)
        self.category = category if category in ERROR_CATEGORIES else "unknown"
        super().__init__(message)


class PreSendError(UnknownOutcome):
    pass


class TimeoutAfterSend(UnknownOutcome):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("category", "timeout")
        super().__init__(*args, **kwargs)


class ProviderError(RuntimeError):
    def __init__(
        self, status: int, body: str | None = None, *, generation_id: str | None = None,
        model: str | None = None, error_code: object = None,
        definite: bool | None = None, category: str | None = None,
    ):
        # `body` is accepted only to decide whether the HTTP error is definite,
        # then discarded so it cannot appear in str/repr or logs.
        self.status = status
        self.generation_id = safe_generation_id(generation_id)
        self.model = safe_model_slug(model)
        self.error_code = error_code if _is_int(error_code) else None
        self.category = (
            category if category in ERROR_CATEGORIES
            else classify_provider_error(status, error_code)
        )
        if definite is None:
            self._definite = 400 <= status < 600 and bool((body or "").strip())
        else:
            self._definite = bool(definite)
        super().__init__(format_diagnostic(self))

    def __repr__(self) -> str:
        return f"ProviderError({format_diagnostic(self)})"

    @property
    def definite(self) -> bool:
        return self._definite


class EmptyModelAnswer(RuntimeError):
    """HTTP 200 with a billed response that contained no usable answer."""

    def __init__(
        self, message: str = "", *, generation_id: str | None = None,
        prompt_tokens: int, completion_tokens: int, cost_micro: int | None,
        finish_reason: str | None = None, reasoning_tokens: int | None = None,
        model: str | None = None, http_status: int = 200,
    ):
        self.generation_id = safe_generation_id(generation_id)
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.cost_micro = cost_micro
        self.finish_reason = safe_finish_reason(finish_reason)
        self.reasoning_tokens = reasoning_tokens
        self.model = safe_model_slug(model)
        self.http_status = _http_status(http_status) or 200
        self.category = "empty_answer"
        super().__init__(format_diagnostic(self))

    def __repr__(self) -> str:
        return f"EmptyModelAnswer({format_diagnostic(self)})"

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


def _is_int(value: object) -> bool:
    return type(value) is int and not isinstance(value, bool)


def _http_status(value: object) -> int | None:
    if _is_int(value) and 100 <= value <= 599:
        return value
    return None


def safe_generation_id(value: object) -> str | None:
    if isinstance(value, str) and _GENERATION_ID.fullmatch(value):
        return value
    return None


def safe_model_slug(value: object) -> str | None:
    if isinstance(value, str) and _MODEL_SLUG.fullmatch(value):
        return value
    return None


def safe_finish_reason(value: object) -> str | None:
    if isinstance(value, str) and value in FINISH_REASONS:
        return value
    return None


def classify_provider_error(status: object, error_code: object = None) -> str:
    if isinstance(error_code, str) and error_code in _CODE_CATEGORY:
        return _CODE_CATEGORY[error_code]
    if _is_int(error_code) and error_code in _STATUS_CATEGORY:
        return _STATUS_CATEGORY[error_code]
    if _is_int(status):
        if status in _STATUS_CATEGORY:
            return _STATUS_CATEGORY[status]
        if 500 <= status <= 599:
            return "provider_error"
    return "unknown"


def redact_secret(text: str, key: str | None = None) -> str:
    if key:
        text = text.replace(key, "[redacted]")
    return _SECRET_PATTERN.sub("[redacted]", text)


def format_diagnostic(exc: object) -> str:
    """Allowlisted fields only: no provider message, headers, prompts or bodies."""
    if isinstance(exc, EmptyModelAnswer):
        prefix = "model returned no answer"
        category = "empty_answer"
        status = exc.http_status
    elif isinstance(exc, ProviderError):
        prefix = "model request failed"
        category = exc.category if exc.category in ERROR_CATEGORIES else "unknown"
        status = exc.status
    elif isinstance(exc, TimeoutAfterSend):
        prefix = "model request failed"
        category = "timeout"
        status = getattr(exc, "http_status", None)
    elif isinstance(exc, UnknownOutcome):
        prefix = "model request failed"
        category = exc.category if exc.category in ERROR_CATEGORIES else "unknown"
        if category == "unknown" and str(exc) == "invalid provider response":
            category = "invalid_response"
        status = getattr(exc, "http_status", None)
    else:
        prefix = "model request failed"
        category = "unknown"
        status = getattr(exc, "http_status", None)
    parts = [f"category={category}"]
    status = _http_status(status)
    if status is not None:
        parts.append(f"http_status={status}")
    code = getattr(exc, "error_code", None)
    if _is_int(code):
        parts.append(f"error_code={code}")
    reason = safe_finish_reason(getattr(exc, "finish_reason", None))
    if reason is not None:
        parts.append(f"finish_reason={reason}")
    for name in ("prompt_tokens", "completion_tokens", "reasoning_tokens"):
        value = getattr(exc, name, None)
        if _is_int(value) and value >= 0:
            parts.append(f"{name}={value}")
    model = safe_model_slug(getattr(exc, "model", None))
    if model is not None:
        parts.append(f"model={model}")
    generation_id = safe_generation_id(getattr(exc, "generation_id", None))
    if generation_id is not None:
        parts.append(f"generation_id={generation_id}")
    return prefix + " (" + ", ".join(parts) + ")"


def describe_model_failure(exc: BaseException, key: str | None = None) -> str:
    """User-facing reason built from allowlisted fields only."""
    return redact_secret(format_diagnostic(exc), key)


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


def _provider_error_code(text: str) -> object:
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return None
    error = data.get("error") if isinstance(data, dict) else None
    if isinstance(error, dict):
        return error.get("code", error.get("type"))
    return None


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
            raise ProviderError(
                response.status_code, response.text, model=model,
                error_code=_provider_error_code(response.text),
                definite=bool(response.text.strip()),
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
        generation_id = safe_generation_id(identifier)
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
        finish_reason = safe_finish_reason(choice.get("finish_reason"))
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
            category="invalid_response",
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

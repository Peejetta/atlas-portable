import json

import httpx
import pytest

from atlas.transport import (
    ChatRequest, ChatResponse, GenStats, OpenRouterTransport, PreSendError,
    TimeoutAfterSend, UnknownOutcome,
)


def test_openrouter_guard_and_request_shape(monkeypatch, caplog):
    requests = []
    credentials_read = []
    fixture_credential = "fixture-placeholder"

    def credential_reader(name):
        credentials_read.append(name)
        return fixture_credential

    def handler(request):
        requests.append(request)
        assert request.headers["Authorization"].startswith("Bearer ")
        if request.method == "GET":
            assert request.url.path == "/api/v1/generation"
            assert request.url.params["id"] == "gen-test"
            return httpx.Response(200, json={"data": {
                "native_tokens_prompt": 2, "native_tokens_completion": 4, "total_cost": 0.0000041,
            }})
        assert request.url.path == "/api/v1/chat/completions"
        assert request.headers["X-Client-Request-Id"] == "request-id"
        assert json.loads(request.content) == {
            "model": "mock/model", "messages": [{"role": "user", "content": "hello"}],
            "max_tokens": 12, "metadata": {"client_request_id": "request-id"},
        }
        assert request.extensions["timeout"]["read"] == 3
        return httpx.Response(200, json={
            "id": "gen-test", "choices": [{"message": {"content": "answer"}}],
            "usage": {"prompt_tokens": 2, "completion_tokens": 4, "cost": 0.0000031},
        })

    transport = OpenRouterTransport(
        "OPENROUTER_API_KEY", http_transport=httpx.MockTransport(handler),
        credential_reader=credential_reader,
    )
    chat = ChatRequest("mock/model", [{"role": "user", "content": "hello"}], 12, "request-id", 3)
    monkeypatch.delenv("ATLAS_ALLOW_LIVE", raising=False)
    with pytest.raises(PreSendError, match="ATLAS_ALLOW_LIVE"):
        transport.chat(chat)
    assert requests == credentials_read == []
    monkeypatch.setenv("ATLAS_ALLOW_LIVE", "1")
    with caplog.at_level("DEBUG"):
        assert transport.chat(chat) == ChatResponse("answer", "gen-test", 2, 4, 4)
        assert transport.generation_stats("gen-test") == GenStats(2, 4, 5, "gen-test")
    assert len(requests) == 2
    assert credentials_read == ["OPENROUTER_API_KEY"] * 2
    assert fixture_credential not in caplog.text


@pytest.mark.parametrize(("failure", "expected"), [
    (httpx.ConnectError("connection"), PreSendError),
    (httpx.WriteTimeout("write"), TimeoutAfterSend),
    (httpx.ReadTimeout("read"), TimeoutAfterSend),
    (httpx.RemoteProtocolError("protocol"), UnknownOutcome),
])
def test_openrouter_classifies_http_failures(monkeypatch, failure, expected):
    def handler(request):
        raise failure

    monkeypatch.setenv("ATLAS_ALLOW_LIVE", "1")
    transport = OpenRouterTransport(
        "OPENROUTER_API_KEY", http_transport=httpx.MockTransport(handler),
        credential_reader=lambda _: "fixture-placeholder",
    )
    with pytest.raises(expected) as exc:
        transport.chat(ChatRequest("mock/model", [], 12, "request-id", 3))
    assert type(exc.value) is expected


def test_openrouter_missing_stats_and_incomplete_chat(monkeypatch):
    def handler(request):
        if request.method == "GET":
            return httpx.Response(404, json={"error": "missing generation"})
        return httpx.Response(200, json={"id": "gen"})

    monkeypatch.setenv("ATLAS_ALLOW_LIVE", "1")
    transport = OpenRouterTransport(
        "OPENROUTER_API_KEY", http_transport=httpx.MockTransport(handler),
        credential_reader=lambda _: "fixture-placeholder",
    )
    assert transport.generation_stats("gen") is None
    with pytest.raises(UnknownOutcome) as exc:
        transport.chat(ChatRequest("mock/model", [], 12, "request-id", 3))
    assert exc.value.generation_id is None


from atlas.transport import (
    EmptyModelAnswer, ProviderError, describe_model_failure, redact_secret,
)

KEY = "sk-or-v1-fixturekeyvalueforredactiontests"


def _live_transport(handler, monkeypatch, key=KEY):
    monkeypatch.setenv("ATLAS_ALLOW_LIVE", "1")
    return OpenRouterTransport(
        "OPENROUTER_API_KEY", http_transport=httpx.MockTransport(handler),
        credential_reader=lambda _: key,
    )


def _chat(reasoning=None):
    return ChatRequest(
        "google/gemini-3.8-flash", [{"role": "user", "content": "hello"}],
        5, "request-id", 3, reasoning,
    )


def test_reasoning_parameter_is_sent_in_request_body(monkeypatch):
    bodies = []

    def handler(request):
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={
            "id": "gen-1",
            "choices": [{"message": {"content": "answer"}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 2, "completion_tokens": 4, "cost": 0.0000031},
        })

    transport = _live_transport(handler, monkeypatch)
    response = transport.chat(_chat({"effort": "low"}))
    assert response.text == "answer"
    assert response.finish_reason == "stop"
    assert bodies == [{
        "model": "google/gemini-3.8-flash",
        "messages": [{"role": "user", "content": "hello"}],
        "max_tokens": 5,
        "metadata": {"client_request_id": "request-id"},
        "reasoning": {"effort": "low"},
    }]


@pytest.mark.parametrize(("content", "finish_reason", "details"), [
    (None, "length", {"reasoning_tokens": 2}),
    ("", "length", {"reasoning_tokens": 2}),
    ("   ", "stop", None),
])
def test_empty_or_null_content_raises_empty_answer(monkeypatch, content, finish_reason, details):
    usage = {"prompt_tokens": 8, "completion_tokens": 2, "cost": 0.000012}
    if details is not None:
        usage["completion_tokens_details"] = details

    def handler(request):
        return httpx.Response(200, json={
            "id": "gen-empty",
            "choices": [{"message": {"content": content}, "finish_reason": finish_reason}],
            "usage": usage,
        })

    transport = _live_transport(handler, monkeypatch)
    with pytest.raises(EmptyModelAnswer) as exc:
        transport.chat(_chat({"effort": "low"}))
    error = exc.value
    assert error.generation_id == "gen-empty"
    assert error.prompt_tokens == 8
    assert error.completion_tokens == 2
    assert error.cost_micro == 12
    assert error.finish_reason == finish_reason
    assert error.http_status == 200
    assert error.model == "google/gemini-3.8-flash"
    if details is not None:
        assert error.reasoning_tokens == 2
        assert "reasoning_tokens=2" in str(error)
        assert "finish_reason=length" in str(error)
    assert str(error).startswith("model returned no answer")
    assert KEY not in str(error)


def test_length_finish_with_reasoning_exhaustion(monkeypatch):
    def handler(request):
        return httpx.Response(200, json={
            "id": "gen-think",
            "choices": [{"message": {"content": None}, "finish_reason": "length"}],
            "usage": {
                "prompt_tokens": 3, "completion_tokens": 2, "cost": 0.0000001,
                "completion_tokens_details": {"reasoning_tokens": 2},
            },
        })

    transport = _live_transport(handler, monkeypatch)
    with pytest.raises(EmptyModelAnswer) as exc:
        transport.chat(_chat())
    assert exc.value.reasoning_tokens == 2
    assert exc.value.completion_tokens == 2
    assert "finish_reason=length" in str(exc.value)
    assert "generation_id=gen-think" in str(exc.value)


@pytest.mark.parametrize(("status", "body", "category", "code"), [
    (402, {"error": {"code": 402, "message": f"Payment required for key {KEY}"}}, "insufficient_credits", 402),
    (400, {"error": {"code": "no_endpoints", "message": "No endpoints match your data policy"}}, "model_unavailable", None),
    (500, {"error": "upstream failed"}, "provider_error", None),
])
def test_http_errors_use_allowlisted_fields(monkeypatch, caplog, status, body, category, code):
    def handler(request):
        return httpx.Response(status, json=body)

    transport = _live_transport(handler, monkeypatch)
    with caplog.at_level("DEBUG"):
        with pytest.raises(ProviderError) as exc:
            transport.chat(_chat())
    error = exc.value
    assert error.status == status
    assert error.model == "google/gemini-3.8-flash"
    assert error.category == category
    assert error.error_code == code
    reason = describe_model_failure(error, KEY)
    assert reason.startswith("model request failed")
    assert f"category={category}" in reason
    assert f"http_status={status}" in reason
    assert "google/gemini-3.8-flash" in reason
    if code is not None:
        assert f"error_code={code}" in reason
    else:
        assert "error_code=" not in reason
    for leaked in (KEY, "Payment required", "No endpoints", "upstream failed", "hello", "Authorization"):
        assert leaked not in reason
        assert leaked not in str(error)
        assert leaked not in repr(error)
    assert KEY not in caplog.text
    assert not hasattr(error, "body_excerpt")
    assert not hasattr(error, "error_message")


def test_key_never_appears_in_failure_output(monkeypatch, caplog):
    def handler(request):
        return httpx.Response(401, json={
            "error": {
                "code": 401,
                "message": f"Unauthorized Bearer {KEY} and Authorization: Bearer {KEY}",
            }
        })

    transport = _live_transport(handler, monkeypatch)
    with caplog.at_level("DEBUG"):
        with pytest.raises(ProviderError) as exc:
            transport.chat(_chat())
    reason = describe_model_failure(exc.value, KEY)
    for blob in (reason, str(exc.value), repr(exc.value), caplog.text):
        assert KEY not in blob
        assert "Bearer sk-or-v1-" not in blob
    assert "category=auth" in reason
    assert "error_code=401" in reason


def test_incomplete_usage_stays_unknown(monkeypatch):
    def handler(request):
        return httpx.Response(200, json={"id": "gen", "choices": [{"message": {"content": None}}]})

    transport = _live_transport(handler, monkeypatch)
    with pytest.raises(UnknownOutcome) as exc:
        transport.chat(_chat())
    assert type(exc.value) is UnknownOutcome
    assert exc.value.generation_id is None
    reason = describe_model_failure(exc.value)
    assert "category=invalid_response" in reason
    assert "invalid provider response" not in reason


def test_redact_helpers():
    raw = f"Bearer {KEY} leaked and sk-or-v1-othersecret too"
    assert KEY not in redact_secret(raw, KEY)
    assert "sk-or-v1-othersecret" not in redact_secret(raw)

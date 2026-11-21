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
            assert request.url.params["id"] == "gen"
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
            "id": "gen", "choices": [{"message": {"content": "answer"}}],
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
        assert transport.chat(chat) == ChatResponse("answer", "gen", 2, 4, 4)
        assert transport.generation_stats("gen") == GenStats(2, 4, 5, "gen")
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
    assert exc.value.generation_id == "gen"

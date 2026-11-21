"""The hosted-model path of the RAG chat: key rotation, thinking switched off, fallback to Ollama. No network."""
import json

import httpx
import pytest

import llm_client

OK = {"choices": [{"message": {"content": " hello "}}]}


@pytest.fixture
def wire(monkeypatch):
    """Route every HTTP call through a handler we control. Returns the list of (key, body) the handler saw."""
    seen = []

    def install(handler):
        def wrapped(request: httpx.Request):
            seen.append((request.headers.get("authorization", "").replace("Bearer ", ""), json.loads(request.content)))
            return handler(len(seen), request)
        monkeypatch.setattr(llm_client, "_client", httpx.AsyncClient(transport=httpx.MockTransport(wrapped)))
        return seen
    monkeypatch.setattr(llm_client, "_nv_next", 0)
    return install


def keys(monkeypatch, value="k1,k2"):
    monkeypatch.setenv("NVIDIA_API_KEYS", value)


async def test_request_turns_thinking_off_and_asks_for_json_when_told(monkeypatch, wire):
    keys(monkeypatch)
    seen = wire(lambda n, r: httpx.Response(200, json=OK))
    assert await llm_client.nvidia_chat([{"role": "user", "content": "x"}], json_mode=True, max_tokens=50) == "hello"
    _, body = seen[0]
    assert body["chat_template_kwargs"] == {"enable_thinking": False}
    assert body["response_format"] == {"type": "json_object"} and body["max_tokens"] == 50
    assert body["model"].startswith("nvidia/")


async def test_a_rate_limited_key_hands_over_to_the_next(monkeypatch, wire):
    keys(monkeypatch)
    seen = wire(lambda n, r: httpx.Response(429) if n == 1 else httpx.Response(200, json=OK))
    assert await llm_client.nvidia_chat([{"role": "user", "content": "x"}]) == "hello"
    assert [k for k, _ in seen] == ["k1", "k2"]


async def test_keys_take_turns_across_calls(monkeypatch, wire):
    keys(monkeypatch)
    seen = wire(lambda n, r: httpx.Response(200, json=OK))
    for _ in range(3):
        await llm_client.nvidia_chat([{"role": "user", "content": "x"}])
    assert [k for k, _ in seen] == ["k1", "k2", "k1"]


@pytest.mark.parametrize("status", [401, 403, 429, 500, 503])
async def test_when_every_key_fails_the_result_is_empty_not_an_error(monkeypatch, wire, status):
    keys(monkeypatch)
    seen = wire(lambda n, r: httpx.Response(status))
    assert await llm_client.nvidia_chat([{"role": "user", "content": "x"}]) == ""
    assert len(seen) == 2


async def test_bad_payloads_and_no_keys_give_an_empty_answer(monkeypatch, wire):
    keys(monkeypatch)
    seen = wire(lambda n, r: httpx.Response(200, json={"unexpected": 1}))
    assert await llm_client.nvidia_chat([{"role": "user", "content": "x"}]) == ""
    sent = len(seen)
    keys(monkeypatch, "")
    assert await llm_client.nvidia_chat([{"role": "user", "content": "x"}]) == "" and len(seen) == sent   # no key: no request


def test_provider_needs_both_the_setting_and_a_key(monkeypatch):
    keys(monkeypatch, "k1")
    monkeypatch.setenv("RAG_LLM", "nvidia")
    assert llm_client.rag_provider() == "nvidia"
    monkeypatch.setenv("RAG_LLM", "ollama")
    assert llm_client.rag_provider() == "ollama"
    monkeypatch.setenv("RAG_LLM", "nvidia")
    keys(monkeypatch, "")
    assert llm_client.rag_provider() == "ollama"                              # asked for it, but there is no key
    monkeypatch.delenv("RAG_LLM")
    keys(monkeypatch, "k1")
    assert llm_client.rag_provider() == "ollama"                              # local is the default


async def test_rag_chat_uses_the_hosted_model_when_selected(monkeypatch, wire):
    keys(monkeypatch, "k1"); monkeypatch.setenv("RAG_LLM", "nvidia")
    wire(lambda n, r: httpx.Response(200, json=OK))

    async def never(*a, **k):
        raise AssertionError("Ollama must not be called")
    monkeypatch.setattr(llm_client, "ollama_chat", never)
    assert await llm_client.rag_chat([{"role": "user", "content": "x"}], model="gemma3:4b") == "hello"


async def test_rag_chat_falls_back_to_ollama_when_the_hosted_model_returns_nothing(monkeypatch, wire):
    keys(monkeypatch, "k1"); monkeypatch.setenv("RAG_LLM", "nvidia")
    wire(lambda n, r: httpx.Response(500))
    got = {}

    async def fake_ollama(messages, model=None, temperature=None, json_mode=False, max_tokens=None):
        got.update(model=model, json_mode=json_mode)
        return "local answer"
    monkeypatch.setattr(llm_client, "ollama_chat", fake_ollama)
    assert await llm_client.rag_chat([{"role": "user", "content": "x"}], model="gemma3:4b", json_mode=True) == "local answer"
    assert got == {"model": "gemma3:4b", "json_mode": True}


async def test_rag_chat_is_plain_ollama_by_default(monkeypatch, wire):
    keys(monkeypatch, "k1"); monkeypatch.delenv("RAG_LLM", raising=False)
    seen = wire(lambda n, r: httpx.Response(200, json={"message": {"content": "from ollama"}}))
    assert await llm_client.rag_chat([{"role": "user", "content": "x"}]) == "from ollama"
    assert "chat_template_kwargs" not in seen[0][1] and seen[0][1]["keep_alive"]


async def test_diligence_uses_the_hosted_model_only_when_its_own_setting_says_so(monkeypatch, wire):
    keys(monkeypatch, "k1"); monkeypatch.setenv("RAG_LLM", "nvidia"); monkeypatch.setenv("DILIGENCE_LLM", "ollama")
    assert llm_client.diligence_provider() == "ollama"                        # the chat setting does not switch diligence
    monkeypatch.setenv("DILIGENCE_LLM", "nvidia")
    assert llm_client.diligence_provider() == "nvidia"
    seen = wire(lambda n, r: httpx.Response(200, json=OK))

    async def never(*a, **k):
        raise AssertionError("Ollama must not be called")
    monkeypatch.setattr(llm_client, "ollama_generate", never)
    assert await llm_client.diligence_generate("analyse this", temperature=0.1, max_tokens=300) == "hello"
    body = seen[0][1]
    assert body["messages"] == [{"role": "user", "content": "analyse this"}]
    assert body["response_format"] == {"type": "json_object"} and body["max_tokens"] == 300


async def test_diligence_falls_back_to_ollama_when_the_hosted_model_returns_nothing(monkeypatch, wire):
    keys(monkeypatch, "k1"); monkeypatch.setenv("DILIGENCE_LLM", "nvidia")
    wire(lambda n, r: httpx.Response(500))
    got = {}

    async def fake_ollama(prompt, system=None, model=None, temperature=None, max_tokens=None):
        got.update(prompt=prompt, max_tokens=max_tokens)
        return "local answer"
    monkeypatch.setattr(llm_client, "ollama_generate", fake_ollama)
    assert await llm_client.diligence_generate("p", max_tokens=200) == "local answer"
    assert got == {"prompt": "p", "max_tokens": 200}


def test_keys_never_reach_the_logs(monkeypatch, caplog):
    import asyncio
    keys(monkeypatch, "nvapi-SECRET-1,nvapi-SECRET-2")
    monkeypatch.setattr(llm_client, "_nv_next", 0)
    monkeypatch.setattr(llm_client, "_client", httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(429))))
    with caplog.at_level("DEBUG"):
        asyncio.run(llm_client.nvidia_chat([{"role": "user", "content": "x"}]))
    assert "SECRET" not in caplog.text and "NVIDIA key #1" in caplog.text

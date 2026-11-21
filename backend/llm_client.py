"""
llm_client.py — async Ollama client. All model controls live in the project-root `.env`:

    OLLAMA_BASE_URL     default http://localhost:11434
    OLLAMA_MODEL        default gemma3:4b   (any model you've pulled)
    OLLAMA_TEMPERATURE  default 0.3
    OLLAMA_MAX_TOKENS   default 512
    OLLAMA_TIMEOUT      default 120 (seconds)
    OLLAMA_KEEP_ALIVE   default 30m (how long Ollama keeps the model loaded)

Hosted model, switched on per feature (every other agent stays on Ollama):
    RAG_LLM             ollama (default) | nvidia   — knowledge RAG chat; nvidia sends the chat's text to NVIDIA's hosted API
    DILIGENCE_LLM       ollama (default) | nvidia   — due-diligence analysis; nvidia sends the uploaded document's text
    COMPLIANCE_LLM      ollama (default) | nvidia   — compliance checker; nvidia sends the uploaded policy's text
    NVIDIA_API_KEYS     comma-separated keys, tried in turn
    NVIDIA_MODEL        default nvidia/nemotron-3.5-lightning-30b-a3b

Values are read on every call, so editing `.env` + restarting is enough to switch models.
Calls never raise: on failure they return "" so callers fall back to the deterministic NLP result.
Modules should call `llm_client.ollama_generate(...)` (attribute access) so tests can monkeypatch it.
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Dict, List, Optional

import httpx
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
logger = logging.getLogger(__name__)

_client: Optional[httpx.AsyncClient] = None


def settings() -> dict:
    return {
        "base_url": os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        "model": os.getenv("OLLAMA_MODEL", "gemma3:4b"),
        "router_model": os.getenv("ROUTER_MODEL", "").strip() or os.getenv("OLLAMA_MODEL", "gemma3:4b"),
        "temperature": float(os.getenv("OLLAMA_TEMPERATURE", "0.3")),
        "max_tokens": int(os.getenv("OLLAMA_MAX_TOKENS", "512")),
        "timeout": float(os.getenv("OLLAMA_TIMEOUT", "120")),
    }


def get_client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(
            timeout=httpx.Timeout(settings()["timeout"], connect=5.0),
            limits=httpx.Limits(max_connections=10, max_keepalive_connections=5),
        )
    return _client


async def ollama_generate(
    prompt: str,
    system: Optional[str] = None,
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    max_tokens: Optional[int] = None,
) -> str:
    s = settings()
    payload = {
        "model": model or s["model"],
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": s["temperature"] if temperature is None else temperature,
            "num_predict": max_tokens or s["max_tokens"],
        },
    }
    if system:
        payload["system"] = system
    for attempt in range(2):
        try:
            resp = await get_client().post(f"{s['base_url']}/api/generate", json=payload)
            resp.raise_for_status()
            out = (resp.json().get("response") or "").strip()
            if out:
                return out
        except httpx.ConnectError:
            logger.warning("Ollama not reachable at %s", s["base_url"])
            return ""
        except Exception as e:  # timeout, HTTP error, bad JSON
            logger.warning("Ollama generate failed (attempt %d): %s", attempt + 1, e)
    return ""


async def ollama_chat(
    messages: List[Dict],
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    json_mode: bool = False,
    max_tokens: Optional[int] = None,
) -> str:
    s = settings()
    options = {"temperature": s["temperature"] if temperature is None else temperature}
    if max_tokens:
        options["num_predict"] = max_tokens
    payload = {
        "model": model or s["model"],
        "messages": messages,
        "stream": False,
        "keep_alive": os.getenv("OLLAMA_KEEP_ALIVE", "30m"),        # keep the model loaded between messages
        "options": options,
    }
    if json_mode:
        payload["format"] = "json"
    try:
        resp = await get_client().post(f"{s['base_url']}/api/chat", json=payload)
        resp.raise_for_status()
        return (resp.json().get("message", {}).get("content") or "").strip()
    except Exception as e:
        logger.warning("Ollama chat failed: %s", e)
        return ""


_nv_next = 0                                                        # which key to try first (round-robin)


def _nvidia_keys() -> List[str]:
    return [k.strip() for k in os.getenv("NVIDIA_API_KEYS", "").split(",") if k.strip()]


def _provider(setting: str) -> str:
    """'nvidia' only when the setting asks for it AND a key exists; otherwise the local Ollama model."""
    want = os.getenv(setting, "ollama").strip().lower()
    return "nvidia" if want == "nvidia" and _nvidia_keys() else "ollama"


def rag_provider() -> str:
    return _provider("RAG_LLM")


def diligence_provider() -> str:
    return _provider("DILIGENCE_LLM")


async def nvidia_chat(
    messages: List[Dict],
    temperature: Optional[float] = None,
    json_mode: bool = False,
    max_tokens: Optional[int] = None,
) -> str:
    """Hosted chat call (OpenAI-compatible). Thinking is switched off: with it on, the model spends the whole
    token budget on reasoning and returns an empty answer. Tries each key in turn; returns "" if all fail.
    Keys are never logged."""
    global _nv_next
    keys = _nvidia_keys()
    if not keys:
        return ""
    body = {
        "model": os.getenv("NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b"),
        "messages": messages,
        "temperature": settings()["temperature"] if temperature is None else temperature,
        "max_tokens": max_tokens or 1024,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    url = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1").rstrip("/") + "/chat/completions"
    for step in range(len(keys)):
        i = (_nv_next + step) % len(keys)
        try:
            resp = await get_client().post(url, json=body, headers={"Authorization": f"Bearer {keys[i]}"})
            if resp.status_code in (401, 403, 429) or resp.status_code >= 500:
                logger.warning("NVIDIA key #%d returned HTTP %d, trying the next key", i + 1, resp.status_code)
                continue
            resp.raise_for_status()
            out = (resp.json()["choices"][0]["message"].get("content") or "").strip()
            _nv_next = (i + 1) % len(keys)                          # spread load across keys
            return out
        except Exception as e:
            logger.warning("NVIDIA chat failed with key #%d: %s", i + 1, type(e).__name__)
    return ""


async def rag_chat(
    messages: List[Dict],
    model: Optional[str] = None,
    temperature: Optional[float] = None,
    json_mode: bool = False,
    max_tokens: Optional[int] = None,
) -> str:
    """The model behind the knowledge RAG chat. RAG_LLM=nvidia uses the hosted model and falls back to Ollama
    if it returns nothing, so a bad key or no network never breaks the chat. `model` names the Ollama model."""
    if rag_provider() == "nvidia":
        out = await nvidia_chat(messages, temperature=temperature, json_mode=json_mode, max_tokens=max_tokens)
        if out:
            return out
        logger.warning("Hosted model returned nothing; falling back to Ollama")
    return await ollama_chat(messages, model=model, temperature=temperature, json_mode=json_mode, max_tokens=max_tokens)


async def diligence_generate(prompt: str, temperature: Optional[float] = None, max_tokens: Optional[int] = None) -> str:
    """The model behind the due-diligence analysis (the prompt asks for JSON). DILIGENCE_LLM=nvidia uses the hosted
    model and falls back to Ollama if it returns nothing."""
    if diligence_provider() == "nvidia":
        out = await nvidia_chat([{"role": "user", "content": prompt}], temperature=temperature, json_mode=True,
                                max_tokens=max_tokens)
        if out:
            return out
        logger.warning("Hosted model returned nothing for diligence; falling back to Ollama")
    return await ollama_generate(prompt, temperature=temperature, max_tokens=max_tokens)


def compliance_provider() -> str:
    return _provider("COMPLIANCE_LLM")


async def compliance_generate(prompt: str, max_tokens: Optional[int] = None) -> str:
    """The model behind the compliance checker (the prompt asks for JSON; temperature 0). COMPLIANCE_LLM=nvidia uses the
    hosted model and falls back to Ollama if it returns nothing. A 4B local model is far weaker at this task."""
    if compliance_provider() == "nvidia":
        out = await nvidia_chat([{"role": "user", "content": prompt}], temperature=0.0, json_mode=True,
                                max_tokens=max_tokens)
        if out:
            return out
        logger.warning("Hosted model returned nothing for compliance; falling back to Ollama")
    return await ollama_generate(prompt, temperature=0.0, max_tokens=max_tokens)


async def check_ollama_health() -> dict:
    s = settings()
    try:
        resp = await get_client().get(f"{s['base_url']}/api/tags", timeout=3.0)
        resp.raise_for_status()
        models = [m["name"] for m in resp.json().get("models", [])]
        return {"status": "online", "models": models, "current_model": s["model"]}
    except Exception:
        return {"status": "offline", "models": [], "current_model": s["model"]}

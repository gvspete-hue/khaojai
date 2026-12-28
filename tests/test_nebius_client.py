from __future__ import annotations

import asyncio
import json

import httpx
import pytest

from app.nebius_client import (
    MODEL_PRICES,
    NebiusClient,
    NebiusError,
    estimate_cost_usd,
    image_content_part,
    parse_json_object,
)


def run(coro):
    return asyncio.run(coro)


# ------------------------------------------------------------------ parsing


def test_parse_json_object_plain() -> None:
    assert parse_json_object('{"a": 1}') == {"a": 1}


def test_parse_json_object_fenced() -> None:
    text = '```json\n{"doc_type": "electricity_bill", "confidence": 0.9}\n```'
    assert parse_json_object(text) == {"doc_type": "electricity_bill", "confidence": 0.9}


def test_parse_json_object_with_prose_and_braces_in_strings() -> None:
    text = 'Here is the result:\n{"summary": "contains } brace", "n": 2} thanks'
    assert parse_json_object(text) == {"summary": "contains } brace", "n": 2}


def test_parse_json_object_invalid_returns_none() -> None:
    assert parse_json_object("no json here") is None
    assert parse_json_object("{broken: true") is None
    assert parse_json_object("") is None
    assert parse_json_object(None) is None  # type: ignore[arg-type]
    assert parse_json_object("[1, 2, 3]") is None


def test_image_content_part_is_data_url() -> None:
    part = image_content_part(b"\xff\xd8\xff fake", "image/jpeg")
    assert part["type"] == "image_url"
    assert part["image_url"]["url"].startswith("data:image/jpeg;base64,")


def test_estimate_cost() -> None:
    assert estimate_cost_usd("nvidia/Nemotron-3.5-Super-VL", 1_000_000, 0) == 0.30
    assert estimate_cost_usd("nvidia/Nemotron-3.5-Super-VL", 0, 1_000_000) == 0.90
    assert estimate_cost_usd("nvidia/Nemotron-3.5-Super-VL", 1000, 500) == round(
        1000 / 1e6 * 0.30 + 500 / 1e6 * 0.90, 6
    )
    assert estimate_cost_usd("unknown/model", 100, 100) is None
    assert "nvidia/Nemotron-3.5-Super-VL" in MODEL_PRICES


# ------------------------------------------------------------------ chat


def _ok_body(content: str = '{"ok": true}', prompt: int = 120, completion: int = 30) -> dict:
    return {
        "id": "chatcmpl-test",
        "model": "nvidia/Nemotron-3.5-Super-VL",
        "choices": [{"index": 0, "message": {"role": "assistant", "content": content}}],
        "usage": {"prompt_tokens": prompt, "completion_tokens": completion, "total_tokens": prompt + completion},
    }


def test_chat_request_shape_and_result() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=_ok_body())

    transport = httpx.MockTransport(handler)

    async def go():
        client = NebiusClient("nb-test-key", base_url="https://api.tokenfactory.nebius.com/v1", transport=transport)
        try:
            return await client.chat(
                model="nvidia/Nemotron-3.5-Super-VL",
                messages=[{"role": "user", "content": "hi"}],
                json_mode=True,
                max_tokens=512,
            )
        finally:
            await client.aclose()

    result = run(go())
    assert result.text == '{"ok": true}'
    assert result.prompt_tokens == 120
    assert result.completion_tokens == 30

    assert len(seen) == 1
    request = seen[0]
    assert request.method == "POST"
    assert str(request.url) == "https://api.tokenfactory.nebius.com/v1/chat/completions"
    assert request.headers["authorization"] == "Bearer nb-test-key"
    body = json.loads(request.content)
    assert body["model"] == "nvidia/Nemotron-3.5-Super-VL"
    assert body["response_format"] == {"type": "json_object"}
    assert body["max_tokens"] == 512
    assert body["messages"] == [{"role": "user", "content": "hi"}]


def test_chat_retries_transient_errors_then_succeeds() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        if calls["n"] < 3:
            return httpx.Response(503, json={"error": {"message": "overloaded"}})
        return httpx.Response(200, json=_ok_body())

    transport = httpx.MockTransport(handler)

    async def go():
        client = NebiusClient("k", transport=transport, max_retries=2, retry_base_delay=0.0)
        try:
            return await client.chat(model="m", messages=[{"role": "user", "content": "x"}])
        finally:
            await client.aclose()

    result = run(go())
    assert result.text == '{"ok": true}'
    assert calls["n"] == 3


def test_chat_gives_up_after_retries() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(429, json={"error": {"message": "rate limited"}})

    transport = httpx.MockTransport(handler)

    async def go():
        client = NebiusClient("k", transport=transport, max_retries=2, retry_base_delay=0.0)
        try:
            await client.chat(model="m", messages=[{"role": "user", "content": "x"}])
        finally:
            await client.aclose()

    with pytest.raises(NebiusError) as excinfo:
        run(go())
    assert excinfo.value.status_code == 429
    assert calls["n"] == 3


def test_chat_auth_error_is_not_retried() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(401, json={"error": {"message": "invalid api key"}})

    transport = httpx.MockTransport(handler)

    async def go():
        client = NebiusClient("bad", transport=transport, max_retries=3, retry_base_delay=0.0)
        try:
            await client.chat(model="m", messages=[{"role": "user", "content": "x"}])
        finally:
            await client.aclose()

    with pytest.raises(NebiusError) as excinfo:
        run(go())
    assert excinfo.value.status_code == 401
    assert "NEBIUS_API_KEY" in str(excinfo.value)
    assert calls["n"] == 1


def test_chat_drops_response_format_when_model_rejects_it() -> None:
    bodies: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        bodies.append(body)
        if "response_format" in body:
            return httpx.Response(
                400, json={"error": {"message": "response_format is not supported for this model"}}
            )
        return httpx.Response(200, json=_ok_body())

    transport = httpx.MockTransport(handler)

    async def go():
        client = NebiusClient("k", transport=transport, retry_base_delay=0.0)
        try:
            return await client.chat(model="m", messages=[{"role": "user", "content": "x"}])
        finally:
            await client.aclose()

    result = run(go())
    assert result.text == '{"ok": true}'
    assert len(bodies) == 2
    assert "response_format" in bodies[0]
    assert "response_format" not in bodies[1]


def test_chat_400_other_error_raises_immediately() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(400, json={"error": {"message": "bad image payload"}})

    transport = httpx.MockTransport(handler)

    async def go():
        client = NebiusClient("k", transport=transport, retry_base_delay=0.0)
        try:
            await client.chat(model="m", messages=[{"role": "user", "content": "x"}])
        finally:
            await client.aclose()

    with pytest.raises(NebiusError) as excinfo:
        run(go())
    assert "bad image payload" in str(excinfo.value)
    assert calls["n"] == 1


def test_list_models() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert str(request.url).endswith("/models")
        return httpx.Response(200, json={"object": "list", "data": [{"id": "nvidia/Nemotron-3.5-Super-VL"}]})

    async def go():
        client = NebiusClient("k", transport=httpx.MockTransport(handler))
        try:
            return await client.list_models()
        finally:
            await client.aclose()

    assert run(go()) == ["nvidia/Nemotron-3.5-Super-VL"]

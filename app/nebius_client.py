"""Minimal async client for Nebius Token Factory's OpenAI-compatible API.

Token Factory is called directly (``https://api.tokenfactory.nebius.com/v1``
by default) — no third-party router — with ``httpx``. The client handles
retries on transient errors, the one-off ``response_format`` downgrade some
models need, and token-usage accounting for the cost meter.
"""

from __future__ import annotations

import asyncio
import base64
import json
from dataclasses import dataclass, field
from typing import Any

import httpx

# USD per 1M tokens, from the Token Factory model catalog (Dec 2026).
MODEL_PRICES: dict[str, dict[str, float]] = {
    "nvidia/Nemotron-3.5-Super-VL": {"input": 0.30, "output": 0.90},
    "nvidia/Nemotron-3.5-Lightning": {"input": 0.06, "output": 0.24},
    "nvidia/Nemotron-3-Ultra-550b-a55b": {"input": 1.00, "output": 3.00},
}

_RETRYABLE_STATUS = {408, 409, 425, 429, 500, 502, 503, 504}


class NebiusError(RuntimeError):
    """An error from the Token Factory API."""

    def __init__(self, message: str, *, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


@dataclass
class ChatResult:
    text: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    raw: dict[str, Any] = field(default_factory=dict)


def image_content_part(image_bytes: bytes, mime: str) -> dict[str, Any]:
    """An OpenAI-compatible ``image_url`` part carrying a base64 data URL."""
    b64 = base64.b64encode(image_bytes).decode("ascii")
    return {
        "type": "image_url",
        "image_url": {"url": f"data:{mime};base64,{b64}"},
    }


def estimate_cost_usd(model: str, prompt_tokens: int, completion_tokens: int) -> float | None:
    price = MODEL_PRICES.get(model)
    if not price:
        return None
    cost = (
        prompt_tokens / 1_000_000 * price["input"]
        + completion_tokens / 1_000_000 * price["output"]
    )
    return round(cost, 6)


def parse_json_object(text: str) -> dict[str, Any] | None:
    """Pull the first JSON object out of a model reply.

    Tolerates code fences and prose around the object. Returns ``None`` when
    no parseable JSON object is present.
    """
    if not text or not isinstance(text, str):
        return None
    cleaned = text.strip()
    if cleaned.startswith("```"):
        # strip the opening fence line and the closing fence
        cleaned = cleaned.split("\n", 1)[1] if "\n" in cleaned else cleaned
        if cleaned.rstrip().endswith("```"):
            cleaned = cleaned.rstrip()[:-3]
        cleaned = cleaned.strip()
    decoder = json.JSONDecoder()
    for index, char in enumerate(cleaned):
        if char != "{":
            continue
        try:
            obj, _end = decoder.raw_decode(cleaned[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj
    return None


class NebiusClient:
    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = "https://api.tokenfactory.nebius.com/v1",
        timeout: float = 120.0,
        transport: httpx.AsyncBaseTransport | None = None,
        max_retries: int = 2,
        retry_base_delay: float = 1.0,
    ):
        if not api_key:
            raise ValueError("NebiusClient needs an API key")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.max_retries = max_retries
        self.retry_base_delay = retry_base_delay
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=httpx.Timeout(timeout),
            transport=transport,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Accept": "application/json",
            },
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "NebiusClient":
        return self

    async def __aexit__(self, *exc_info: Any) -> None:
        await self.aclose()

    def _body(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        json_mode: bool,
        max_tokens: int,
        temperature: float,
    ) -> dict[str, Any]:
        body: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        return body

    async def chat(
        self,
        *,
        model: str,
        messages: list[dict[str, Any]],
        json_mode: bool = True,
        max_tokens: int = 4096,
        temperature: float = 0.1,
    ) -> ChatResult:
        """POST /chat/completions, with retries and a ``response_format`` fallback."""
        json_mode_now = json_mode
        attempt = 0
        dropped_json_mode = False
        while True:
            body = self._body(
                model=model,
                messages=messages,
                json_mode=json_mode_now,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            try:
                response = await self._client.post("/chat/completions", json=body)
            except httpx.HTTPError as exc:
                if attempt < self.max_retries:
                    attempt += 1
                    await asyncio.sleep(self.retry_base_delay * (2 ** (attempt - 1)))
                    continue
                raise NebiusError(
                    f"Nebius Token Factory request failed: {type(exc).__name__}: {exc}"
                ) from exc

            if response.status_code == 200:
                return self._parse_response(response.json(), model)

            detail = _error_detail(response)

            # Some models reject response_format; retry once without it.
            if (
                response.status_code == 400
                and json_mode_now
                and not dropped_json_mode
                and "response_format" in detail.lower()
            ):
                json_mode_now = False
                dropped_json_mode = True
                continue

            if response.status_code in _RETRYABLE_STATUS and attempt < self.max_retries:
                attempt += 1
                await asyncio.sleep(self.retry_base_delay * (2 ** (attempt - 1)))
                continue

            if response.status_code in {401, 403}:
                raise NebiusError(
                    "Nebius Token Factory rejected the API key "
                    f"(HTTP {response.status_code}). Check NEBIUS_API_KEY.",
                    status_code=response.status_code,
                )
            raise NebiusError(
                f"Nebius Token Factory error (HTTP {response.status_code}): {detail[:400]}",
                status_code=response.status_code,
            )

    @staticmethod
    def _parse_response(data: dict[str, Any], model: str) -> ChatResult:
        try:
            choice = data["choices"][0]
            content = choice["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise NebiusError(f"Unexpected response shape from Token Factory: {str(data)[:300]}") from exc
        if isinstance(content, list):  # some servers return content parts
            content = "".join(
                part.get("text", "") for part in content if isinstance(part, dict)
            )
        usage = data.get("usage") or {}
        return ChatResult(
            text=content or "",
            model=data.get("model") or model,
            prompt_tokens=int(usage.get("prompt_tokens") or 0),
            completion_tokens=int(usage.get("completion_tokens") or 0),
            raw=data,
        )

    async def list_models(self) -> list[str]:
        response = await self._client.get("/models")
        if response.status_code != 200:
            raise NebiusError(
                f"Could not list models (HTTP {response.status_code})",
                status_code=response.status_code,
            )
        payload = response.json()
        return [item.get("id", "") for item in payload.get("data", []) if item.get("id")]


def _error_detail(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        return response.text or f"HTTP {response.status_code}"
    if isinstance(payload, dict):
        err = payload.get("error")
        if isinstance(err, dict):
            return str(err.get("message") or err)
        if err:
            return str(err)
        if payload.get("detail"):
            return str(payload["detail"])
    return json.dumps(payload)[:400]

from __future__ import annotations

import asyncio
import json

import httpx
import pytest

from app.tavily_client import TavilyClient, TavilyError


def run(coro):
    return asyncio.run(coro)


def test_search_request_and_normalisation() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(
            200,
            json={
                "query": "q",
                "results": [
                    {"title": "Immigration Bureau", "url": "https://www.immigration.go.th/en/", "content": "90-day reporting"},
                    {"title": "no url item", "url": "", "content": "drop me"},
                    {"title": "Second", "url": "https://www.immigration.go.th/x", "content": "y" * 3000},
                ],
            },
        )

    async def go():
        client = TavilyClient("tvly-test", transport=httpx.MockTransport(handler))
        try:
            return await client.search(
                "Thailand 90-day reporting",
                include_domains=("immigration.go.th",),
                max_results=4,
            )
        finally:
            await client.aclose()

    results = run(go())
    assert [r["url"] for r in results] == [
        "https://www.immigration.go.th/en/",
        "https://www.immigration.go.th/x",
    ]
    assert len(results[1]["content"]) <= 1500

    request = seen[0]
    assert str(request.url) == "https://api.tavily.com/search"
    assert request.headers["authorization"] == "Bearer tvly-test"
    body = json.loads(request.content)
    assert body["query"] == "Thailand 90-day reporting"
    assert body["include_domains"] == ["immigration.go.th"]
    assert body["max_results"] == 4
    assert body["search_depth"] == "basic"
    assert body["include_answer"] is False


def test_search_raises_on_error() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"detail": {"error": "Unauthorized"}})

    async def go():
        client = TavilyClient("bad", transport=httpx.MockTransport(handler))
        try:
            await client.search("q")
        finally:
            await client.aclose()

    with pytest.raises(TavilyError) as excinfo:
        run(go())
    assert "401" in str(excinfo.value)


def test_client_requires_key() -> None:
    with pytest.raises(ValueError):
        TavilyClient("")

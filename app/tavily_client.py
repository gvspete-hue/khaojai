"""Tiny async client for the Tavily Search API (used for live rule checks)."""

from __future__ import annotations

from typing import Any

import httpx


class TavilyError(RuntimeError):
    pass


class TavilyClient:
    def __init__(
        self,
        api_key: str,
        *,
        base_url: str = "https://api.tavily.com",
        timeout: float = 25.0,
        transport: httpx.AsyncBaseTransport | None = None,
    ):
        if not api_key:
            raise ValueError("TavilyClient needs an API key")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=httpx.Timeout(timeout),
            transport=transport,
            headers={"Authorization": f"Bearer {api_key}"},
        )

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "TavilyClient":
        return self

    async def __aexit__(self, *exc_info: Any) -> None:
        await self.aclose()

    async def search(
        self,
        query: str,
        *,
        include_domains: tuple[str, ...] | list[str] | None = None,
        max_results: int = 4,
        search_depth: str = "basic",
    ) -> list[dict[str, str]]:
        """POST /search → a short list of ``{title, url, content}`` dicts."""
        body: dict[str, Any] = {
            "query": query[:400],
            "search_depth": search_depth,
            "max_results": max(1, min(int(max_results), 20)),
            "topic": "general",
            "include_answer": False,
        }
        if include_domains:
            body["include_domains"] = list(include_domains)

        try:
            response = await self._client.post("/search", json=body)
        except httpx.HTTPError as exc:
            raise TavilyError(f"Tavily request failed: {type(exc).__name__}: {exc}") from exc

        if response.status_code != 200:
            raise TavilyError(
                f"Tavily error (HTTP {response.status_code}): {response.text[:300]}"
            )
        payload = response.json()
        results: list[dict[str, str]] = []
        for item in payload.get("results", []) or []:
            url = (item.get("url") or "").strip()
            if not url:
                continue
            results.append(
                {
                    "title": (item.get("title") or url)[:300],
                    "url": url,
                    "content": (item.get("content") or "").strip()[:1500],
                }
            )
        return results

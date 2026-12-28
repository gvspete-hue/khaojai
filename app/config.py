"""Runtime configuration, read from the environment.

Two providers:

* ``nebius`` — live calls to Nebius Token Factory (and Tavily when a key is set).
* ``mock``   — deterministic offline fixtures, so the app, tests and the
  reviewer demo all work without any API credits.

``KHAOJAI_PROVIDER=auto`` (the default) picks ``nebius`` when
``NEBIUS_API_KEY`` is set and ``mock`` otherwise.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_VISION_MODEL = "nvidia/Nemotron-3.5-Super-VL"
DEFAULT_TEXT_MODEL = "nvidia/Nemotron-3.5-Super-VL"
DEFAULT_BASE_URL = "https://api.tokenfactory.nebius.com/v1"
DEFAULT_TAVILY_BASE_URL = "https://api.tavily.com"


def _flag(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    provider: str = "mock"  # "nebius" | "mock"
    nebius_api_key: str | None = None
    nebius_base_url: str = DEFAULT_BASE_URL
    vision_model: str = DEFAULT_VISION_MODEL
    text_model: str = DEFAULT_TEXT_MODEL
    tavily_api_key: str | None = None
    tavily_base_url: str = DEFAULT_TAVILY_BASE_URL
    verify: bool = True
    rules: bool = True
    max_upload_bytes: int = 8 * 1024 * 1024
    request_timeout: float = 120.0
    rate_limit_per_hour: int = 40

    @classmethod
    def from_env(cls) -> "Settings":
        key = (os.environ.get("NEBIUS_API_KEY") or "").strip() or None
        requested = (os.environ.get("KHAOJAI_PROVIDER") or "auto").strip().lower()
        if requested == "auto":
            provider = "nebius" if key else "mock"
        elif requested in {"nebius", "live"}:
            if not key:
                raise ValueError(
                    "KHAOJAI_PROVIDER=nebius requires NEBIUS_API_KEY to be set"
                )
            provider = "nebius"
        elif requested == "mock":
            provider = "mock"
        else:
            raise ValueError(f"Unknown KHAOJAI_PROVIDER: {requested!r}")

        return cls(
            provider=provider,
            nebius_api_key=key,
            nebius_base_url=(
                os.environ.get("NEBIUS_BASE_URL") or DEFAULT_BASE_URL
            ).rstrip("/"),
            vision_model=os.environ.get("KHAOJAI_VISION_MODEL") or DEFAULT_VISION_MODEL,
            text_model=os.environ.get("KHAOJAI_TEXT_MODEL") or DEFAULT_TEXT_MODEL,
            tavily_api_key=(os.environ.get("TAVILY_API_KEY") or "").strip() or None,
            tavily_base_url=(
                os.environ.get("TAVILY_BASE_URL") or DEFAULT_TAVILY_BASE_URL
            ).rstrip("/"),
            verify=_flag("KHAOJAI_VERIFY", True),
            rules=_flag("KHAOJAI_RULES", True),
            max_upload_bytes=int(
                os.environ.get("KHAOJAI_MAX_UPLOAD_BYTES") or 8 * 1024 * 1024
            ),
            request_timeout=float(os.environ.get("KHAOJAI_TIMEOUT") or 120.0),
            rate_limit_per_hour=int(
                os.environ.get("KHAOJAI_RATE_LIMIT_PER_HOUR") or 40
            ),
        )

    @property
    def is_live(self) -> bool:
        return self.provider == "nebius" and bool(self.nebius_api_key)

    @property
    def tavily_enabled(self) -> bool:
        return bool(self.tavily_api_key)

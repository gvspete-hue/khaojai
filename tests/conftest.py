from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import Settings  # noqa: E402
from app.mock_provider import MockProvider  # noqa: E402
from app.pipeline import Pipeline  # noqa: E402

FIXED_TODAY = date(2026, 12, 29)


@pytest.fixture
def fixed_today() -> date:
    return FIXED_TODAY


@pytest.fixture
def samples_dir() -> Path:
    return ROOT / "samples"


@pytest.fixture
def mock_settings() -> Settings:
    return Settings(provider="mock", verify=True, rules=True, rate_limit_per_hour=1000)


@pytest.fixture
def mock_pipeline(mock_settings: Settings, samples_dir: Path) -> Pipeline:
    return Pipeline(
        mock_settings,
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )

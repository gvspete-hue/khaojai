#!/usr/bin/env python3
"""Build precomputed demo results: web/demo/<sample>_<lang>.json.

These power the offline preview (for example a GitHub Pages copy of web/)
where no backend is reachable. They are produced with the mock provider and
the same pipeline the live server runs.

Usage (from projects/khaojai/):

    python scripts/build_demo.py
"""

from __future__ import annotations

import asyncio
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import Settings  # noqa: E402
from app.mock_provider import MockProvider  # noqa: E402
from app.pipeline import Pipeline  # noqa: E402

DEMO_TODAY = date(2026, 12, 29)
SAMPLES = {
    "90day": "sample_90day_receipt.png",
    "mea": "sample_mea_bill.png",
    "school": "sample_school_invoice.png",
}


async def main() -> None:
    out = ROOT / "web" / "demo"
    out.mkdir(parents=True, exist_ok=True)
    settings = Settings(provider="mock")
    pipeline = Pipeline(
        settings,
        mock=MockProvider(ROOT / "samples"),
        today_provider=lambda: DEMO_TODAY,
    )
    try:
        for key, filename in SAMPLES.items():
            data = (ROOT / "samples" / filename).read_bytes()
            for lang in ("en", "ko"):
                result = await pipeline.analyze(data, "image/png", language=lang)
                target = out / f"{key}_{lang}.json"
                target.write_text(
                    json.dumps(result.model_dump(), ensure_ascii=False, indent=1),
                    encoding="utf-8",
                )
                print("wrote", target.relative_to(ROOT))
    finally:
        await pipeline.aclose()


if __name__ == "__main__":
    asyncio.run(main())

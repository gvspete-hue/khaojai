from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import RateLimiter, create_app
from app.mock_provider import MockProvider
from app.pipeline import Pipeline

FIXED_TODAY = date(2026, 12, 29)


def make_client(samples_dir: Path, **settings_overrides):
    options = {"provider": "mock", "rate_limit_per_hour": 1000}
    options.update(settings_overrides)
    settings = Settings(**options)
    pipeline = Pipeline(
        settings,
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )
    app = create_app(settings, pipeline)
    return TestClient(app)


@pytest.fixture
def client(samples_dir: Path):
    with make_client(samples_dir) as test_client:
        yield test_client


def test_health(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["provider"] == "mock"
    assert body["live"] is False
    assert body["models"] == {"vision": "mock", "text": "mock"}
    assert body["tavily_configured"] is False
    # no secrets in the health payload
    assert "key" not in response.text.lower()


def test_analyze_sample_en(client: TestClient, samples_dir: Path) -> None:
    data = (samples_dir / "sample_mea_bill.png").read_bytes()
    response = client.post(
        "/api/analyze",
        files={"file": ("bill.png", data, "image/png")},
        data={"language": "en"},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["doc_type"] == "electricity_bill"
    assert body["provider"] == "mock"
    assert body["next_due"] == "2027-01-12"
    assert body["next_due_days"] == 14
    assert body["actions"][0]["urgency"] == "action_soon"
    assert body["dates"][2]["corrected"] is True
    assert body["usage"]["calls"] == 0
    assert body["rule_check"]["status"] == "skipped_no_key"


def test_analyze_sample_ko_with_note(client: TestClient, samples_dir: Path) -> None:
    data = (samples_dir / "sample_school_invoice.png").read_bytes()
    response = client.post(
        "/api/analyze",
        files={"file": ("invoice.png", data, "image/png")},
        data={"language": "ko", "note": "아라 2학기 학비야"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["language"] == "ko"
    assert "학비" in body["summary"]
    assert body["fields"]["total_raw"] == "104,500.00 THB"
    assert len(body["verification"]["corrections"]) == 2


def test_analyze_rejects_non_image(client: TestClient) -> None:
    response = client.post(
        "/api/analyze",
        files={"file": ("notes.txt", b"hello world", "text/plain")},
    )
    assert response.status_code == 415


def test_analyze_rejects_empty(client: TestClient) -> None:
    response = client.post(
        "/api/analyze",
        files={"file": ("empty.png", b"", "image/png")},
    )
    assert response.status_code in {400, 422}


def test_analyze_rejects_oversize(samples_dir: Path) -> None:
    with make_client(samples_dir, max_upload_bytes=100) as client:
        data = (samples_dir / "sample_mea_bill.png").read_bytes()
        response = client.post(
            "/api/analyze",
            files={"file": ("bill.png", data, "image/png")},
        )
        assert response.status_code == 413


def test_analyze_rate_limited(samples_dir: Path) -> None:
    with make_client(samples_dir, rate_limit_per_hour=1) as client:
        data = (samples_dir / "sample_90day_receipt.png").read_bytes()
        first = client.post("/api/analyze", files={"file": ("r.png", data, "image/png")})
        second = client.post("/api/analyze", files={"file": ("r.png", data, "image/png")})
        assert first.status_code == 200
        assert second.status_code == 429


def test_rate_limiter_window() -> None:
    limiter = RateLimiter(2)
    assert limiter.allow("ip", now=0.0) is True
    assert limiter.allow("ip", now=1.0) is True
    assert limiter.allow("ip", now=2.0) is False
    assert limiter.allow("other", now=2.0) is True
    assert limiter.allow("ip", now=3601.0) is True  # first hit aged out
    assert RateLimiter(0).allow("ip") is True


def test_ics_endpoint(client: TestClient) -> None:
    response = client.post(
        "/api/ics",
        json={
            "events": [
                {"date": "2027-01-12", "summary": "Pay MEA bill", "description": "1,284.50 THB"},
                {"date": "2027-01-13", "summary": "File TM.47"},
            ]
        },
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/calendar")
    assert "attachment" in response.headers["content-disposition"]
    text = response.text
    assert text.count("BEGIN:VEVENT") == 2
    assert "DTSTART;VALUE=DATE:20270112" in text


def test_index_and_static(client: TestClient) -> None:
    index = client.get("/")
    assert index.status_code == 200
    assert "KhaoJai" in index.text
    styles = client.get("/web/styles.css")
    assert styles.status_code == 200
    sample = client.get("/samples/sample_90day_receipt.png")
    assert sample.status_code == 200
    assert sample.content[:8] == b"\x89PNG\r\n\x1a\n"

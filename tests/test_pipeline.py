from __future__ import annotations

import asyncio
import json
from datetime import date
from pathlib import Path

import pytest

from app.config import Settings
from app.mock_provider import MockProvider
from app.nebius_client import ChatResult, NebiusError
from app.pipeline import ImageValidationError, Pipeline, sniff_image_mime
from app.tavily_client import TavilyError

FIXED_TODAY = date(2026, 12, 29)


def run(coro):
    return asyncio.run(coro)


def sample_bytes(samples_dir: Path, filename: str) -> bytes:
    return (samples_dir / filename).read_bytes()


# ------------------------------------------------------------------ mock provider path


def test_mock_90day_receipt(mock_pipeline: Pipeline, samples_dir: Path) -> None:
    data = sample_bytes(samples_dir, "sample_90day_receipt.png")
    result = run(mock_pipeline.analyze(data, "image/png", language="en"))

    assert result.provider == "mock"
    assert result.doc_type == "immigration_90day_receipt"
    assert "90-day" in result.doc_type_label
    assert result.confidence == pytest.approx(0.93)
    assert result.today == "2026-12-29"

    # dates converted from the Buddhist Era
    assert len(result.dates) == 2
    assert result.dates[0].ce == "2026-10-15" and result.dates[0].is_be is True
    assert result.dates[1].ce == "2027-01-13" and result.dates[1].be_year == 2570
    assert result.dates[1].corrected is False

    # deadline engine
    assert result.next_due == "2027-01-13"
    assert result.next_due_days == 15
    assert result.risk_level == "action_soon"
    assert "2027-01-13" in (result.risk_reason or "")

    # actions
    first = result.actions[0]
    assert first.due_date == "2027-01-13"
    assert first.days_left == 15
    assert first.urgency == "planned"
    assert "Passport" in first.bring
    assert result.actions[1].due_date is None
    assert result.actions[1].urgency == "none"

    # verification (mock) and rule check (no key → static guidance)
    assert result.verification.ran is True and result.verification.agree is True
    assert result.rule_check.status == "skipped_no_key"
    assert len(result.rule_check.static_notes) >= 3
    assert result.rule_check.sources == []
    assert result.usage.calls == 0


def test_mock_mea_bill_corrects_unconverted_be_date(mock_pipeline: Pipeline, samples_dir: Path) -> None:
    data = sample_bytes(samples_dir, "sample_mea_bill.png")
    result = run(mock_pipeline.analyze(data, "image/png", language="en"))

    assert result.doc_type == "electricity_bill"
    issue = [d for d in result.dates if d.meaning == "issue"][0]
    assert issue.raw == "29 ธันวาคม 2569"
    assert issue.ce == "2026-12-29"
    assert issue.corrected is True
    assert issue.original_ce_claim == "2569-12-29"

    # the correction is surfaced as an uncertainty note
    assert any(u.field == "dates.2.ce" for u in result.uncertainty)

    assert result.money[0].amount_thb == pytest.approx(1284.5)
    assert result.next_due == "2027-01-12"
    assert result.next_due_days == 14
    assert result.actions[0].urgency == "action_soon"


def test_mock_school_invoice_applies_verification_corrections(
    mock_pipeline: Pipeline, samples_dir: Path
) -> None:
    data = sample_bytes(samples_dir, "sample_school_invoice.png")
    result = run(mock_pipeline.analyze(data, "image/png", language="en"))

    assert result.doc_type == "school_invoice"
    assert result.verification.ran is True
    assert result.verification.agree is False
    assert len(result.verification.corrections) == 2
    assert all(c["applied"] for c in result.verification.corrections)

    # correction by dotted path: fields.total_raw and money.2.amount_thb
    assert result.fields["total_raw"] == "104,500.00 THB"
    total_line = [m for m in result.money if m.label.lower().startswith("total")][0]
    assert total_line.amount_thb == pytest.approx(104500.0)
    assert total_line.raw == "104,500.00 THB"
    assert "corrections_applied:2" in result.warnings
    assert any("정정" in u.issue for u in result.uncertainty) or any(
        "correction" in u.issue for u in result.uncertainty
    )

    assert result.next_due == "2027-01-08"
    assert result.next_due_days == 10


def test_mock_korean_output(mock_pipeline: Pipeline, samples_dir: Path) -> None:
    data = sample_bytes(samples_dir, "sample_90day_receipt.png")
    result = run(mock_pipeline.analyze(data, "image/png", language="ko"))
    assert result.language == "ko"
    assert "90일" in result.doc_type_label
    assert "이민국" in result.summary
    assert "90일" in result.actions[0].action
    assert "불기" in (result.dates[1].note or "")
    assert "다음 기한" in (result.risk_reason or "")


def test_mock_generic_image(mock_pipeline: Pipeline) -> None:
    # a minimal valid PNG that is not one of the bundled samples
    png = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
        b"\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    result = run(mock_pipeline.analyze(png, "image/png"))
    assert result.doc_type == "other"
    assert result.confidence < 0.6
    assert any(u.field == "confidence" for u in result.uncertainty)
    assert result.next_due is None


def test_validation_rejects_non_image(mock_pipeline: Pipeline) -> None:
    with pytest.raises(ImageValidationError):
        run(mock_pipeline.analyze(b"not an image at all", "image/png"))
    with pytest.raises(ImageValidationError):
        run(mock_pipeline.analyze(b"", "image/png"))


def test_validation_rejects_oversize(samples_dir: Path) -> None:
    settings = Settings(provider="mock", max_upload_bytes=100)
    pipeline = Pipeline(settings, mock=MockProvider(samples_dir), today_provider=lambda: FIXED_TODAY)
    with pytest.raises(ImageValidationError):
        run(pipeline.analyze(sample_bytes(samples_dir, "sample_mea_bill.png"), "image/png"))


def test_sniff_image_mime() -> None:
    assert sniff_image_mime(b"\xff\xd8\xff\xe0abc") == "image/jpeg"
    assert sniff_image_mime(b"\x89PNG\r\n\x1a\nabc") == "image/png"
    assert sniff_image_mime(b"RIFF1234WEBP") == "image/webp"
    assert sniff_image_mime(b"GIF89a") is None


def test_pipeline_accepts_wrong_client_mime_but_sniffs_real_type(
    mock_pipeline: Pipeline, samples_dir: Path
) -> None:
    data = sample_bytes(samples_dir, "sample_mea_bill.png")
    result = run(mock_pipeline.analyze(data, "application/octet-stream"))
    assert result.doc_type == "electricity_bill"


# ------------------------------------------------------------------ live path with fakes


class FakeNebius:
    def __init__(self, replies):
        self.replies = list(replies)
        self.calls: list[dict] = []

    async def chat(self, *, model, messages, json_mode=True, max_tokens=4096, temperature=0.1):
        self.calls.append(
            {
                "model": model,
                "messages": messages,
                "json_mode": json_mode,
                "max_tokens": max_tokens,
                "temperature": temperature,
            }
        )
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return ChatResult(text=reply, model=model, prompt_tokens=100, completion_tokens=50)

    async def aclose(self) -> None:
        pass


class FakeTavily:
    def __init__(self, results=None, error=None):
        self.results = results or []
        self.error = error
        self.calls: list[dict] = []

    async def search(self, query, *, include_domains=None, max_results=4, search_depth="basic"):
        self.calls.append(
            {"query": query, "include_domains": include_domains, "max_results": max_results}
        )
        if self.error is not None:
            raise self.error
        return self.results

    async def aclose(self) -> None:
        pass


EXTRACTION = {
    "doc_type": "electricity_bill",
    "title_th": "ใบแจ้งค่าไฟฟ้า",
    "issuer": "MEA",
    "language_mix": "mixed",
    "confidence": 0.82,
    "transcription": "กำหนดชำระ Due date: 19 มกราคม 2570\nรวมทั้งสิ้น 520.00 บาท",
    "fields": {
        "holder_or_recipient": "MR. YUNG JO",
        "id_number": "0201-556677",
        "reference_number": "6901-2345-6789",
        "address": None,
        "issue_date_raw": "5 มกราคม 2570",
        "due_date_raw": "19 มกราคม 2570",
        "valid_until_raw": None,
        "period_start_raw": None,
        "period_end_raw": None,
        "total_raw": "500.00 บาท",
    },
    "dates": [
        {"raw": "5 มกราคม 2570", "meaning": "issue", "ce": "2570-01-05"},
        {"raw": "19 มกราคม 2570", "meaning": "due", "ce": "2027-01-19"},
    ],
    "money": [{"label": "Total due", "raw": "500.00 บาท", "amount_thb": 500.0}],
    "key_points": ["Electricity bill from MEA"],
    "summary": "An MEA electricity bill due 19 January 2027.",
    "what_to_do": [
        {
            "action": "Pay the electricity bill",
            "due_date_ce": "2027-01-19",
            "where": "MEA app",
            "bring": ["bill"],
            "if_missed": "late fee",
        }
    ],
    "uncertainty": [],
    "risk_level": "action_soon",
}

VERIFY = {
    "agree": False,
    "confidence": 0.85,
    "corrections": [
        {
            "path": "fields.total_raw",
            "extracted": "500.00 บาท",
            "correct": "520.00 บาท",
            "reason": "the total line reads 520.00",
        }
    ],
    "missing": ["late payment fee note"],
    "notes": ["checked"],
}

RULE_NOTES = {
    "notes": [
        {"note": "MEA bills are due on the printed date.", "source_url": "https://www.mea.or.th/a"},
        {"note": "hallucinated", "source_url": "https://evil.example/x"},
    ]
}


def live_settings(**overrides) -> Settings:
    defaults = dict(
        provider="nebius",
        nebius_api_key="nb-test",
        tavily_api_key="tvly-test",
        verify=True,
        rules=True,
        rate_limit_per_hour=1000,
    )
    defaults.update(overrides)
    return Settings(**defaults)


def test_live_pipeline_full_flow(samples_dir: Path) -> None:
    nebius = FakeNebius(
        [
            json.dumps(EXTRACTION, ensure_ascii=False),
            json.dumps(VERIFY),
            json.dumps(RULE_NOTES),
        ]
    )
    tavily = FakeTavily(
        results=[{"title": "MEA official", "url": "https://www.mea.or.th/a", "content": "pay by due date"}]
    )
    pipeline = Pipeline(
        live_settings(),
        nebius=nebius,
        tavily=tavily,
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )
    data = sample_bytes(samples_dir, "sample_mea_bill.png")
    result = run(pipeline.analyze(data, "image/png", language="en", note="my bill"))

    assert result.provider == "nebius"
    assert result.models["vision"] == "nvidia/Nemotron-3.5-Super-VL"
    assert result.usage.calls == 3
    assert result.usage.prompt_tokens == 300
    assert result.usage.completion_tokens == 150
    assert result.usage.estimated_cost_usd is not None and result.usage.estimated_cost_usd > 0

    # 1st call: vision extraction sees the image as a data URL
    first = nebius.calls[0]
    assert first["model"] == "nvidia/Nemotron-3.5-Super-VL"
    assert first["json_mode"] is True
    user_parts = first["messages"][1]["content"]
    assert user_parts[0]["type"] == "text" and "my bill" in user_parts[0]["text"]
    assert user_parts[1]["type"] == "image_url"
    assert user_parts[1]["image_url"]["url"].startswith("data:image/png;base64,")
    assert "2027" in first["messages"][1]["content"][0]["text"] or "2026-12-29" in user_parts[0]["text"]

    # 2nd call: verification sees the image and the extraction
    second = nebius.calls[1]
    assert "verification" in second["messages"][0]["content"].lower()
    assert second["messages"][1]["content"][1]["type"] == "image_url"

    # deterministic date corrections
    issue = result.dates[0]
    assert issue.ce == "2027-01-05" and issue.corrected is True
    assert issue.original_ce_claim == "2570-01-05"
    due = result.dates[1]
    assert due.ce == "2027-01-19" and due.corrected is False

    # verification correction + deterministic total cross-check
    assert result.verification.ran is True and result.verification.agree is False
    assert result.verification.corrections[0]["applied"] is True
    assert result.fields["total_raw"] == "520.00 บาท"
    assert result.money[0].amount_thb == pytest.approx(520.0)
    assert result.verification.missing == ["late payment fee note"]
    assert any(u.field == "money.total" for u in result.uncertainty)

    # rule check used Tavily against MEA's domain and kept only cited notes
    assert tavily.calls[0]["include_domains"] == ["mea.or.th", "pea.co.th"]
    assert result.rule_check.status == "checked"
    assert len(result.rule_check.sources) == 1
    assert len(result.rule_check.notes) == 1
    assert result.rule_check.notes[0].source_url == "https://www.mea.or.th/a"
    assert result.rule_check.notes[0].source_title == "MEA official"
    assert len(result.rule_check.static_notes) >= 2

    # 3rd call: rule-note synthesis (text-only)
    third = nebius.calls[2]
    assert third["messages"][1]["content"].startswith("Document type: electricity_bill")
    assert "https://www.mea.or.th/a" in third["messages"][1]["content"]

    assert result.next_due == "2027-01-19"
    assert result.next_due_days == 21
    # model said action_soon; deterministic says info → keep the higher
    assert result.risk_level == "action_soon"


def test_live_pipeline_repairs_malformed_json(samples_dir: Path) -> None:
    nebius = FakeNebius(
        [
            "Sorry! Here is the JSON: {doc_type: electricity_bill, confidence: 0.7,",  # broken
            json.dumps(EXTRACTION, ensure_ascii=False),
            json.dumps({"agree": True, "confidence": 0.9, "corrections": [], "missing": [], "notes": []}),
        ]
    )
    pipeline = Pipeline(
        live_settings(tavily_api_key=None),
        nebius=nebius,
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )
    result = run(
        pipeline.analyze(sample_bytes(samples_dir, "sample_mea_bill.png"), "image/png", rules_check=False)
    )
    assert "extraction_repaired" in result.warnings
    assert result.doc_type == "electricity_bill"
    assert nebius.calls[1]["messages"][0]["content"].startswith("You repair malformed JSON")


def test_live_pipeline_fails_when_json_cannot_be_repaired(samples_dir: Path) -> None:
    nebius = FakeNebius(["not json", "still not json"])
    pipeline = Pipeline(
        live_settings(tavily_api_key=None),
        nebius=nebius,
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )
    with pytest.raises(NebiusError):
        run(pipeline.analyze(sample_bytes(samples_dir, "sample_mea_bill.png"), "image/png", rules_check=False))


def test_live_pipeline_survives_verification_failure(samples_dir: Path) -> None:
    nebius = FakeNebius(
        [
            json.dumps(EXTRACTION, ensure_ascii=False),
            NebiusError("verification timed out"),
        ]
    )
    pipeline = Pipeline(
        live_settings(tavily_api_key=None),
        nebius=nebius,
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )
    result = run(
        pipeline.analyze(sample_bytes(samples_dir, "sample_mea_bill.png"), "image/png", rules_check=False)
    )
    assert result.verification.ran is False
    assert any(u.field == "verification" for u in result.uncertainty)
    assert result.dates[0].ce == "2027-01-05"  # deterministic normalisation still ran


def test_live_pipeline_without_tavily_key_uses_static_notes(samples_dir: Path) -> None:
    nebius = FakeNebius(
        [
            json.dumps(EXTRACTION, ensure_ascii=False),
            json.dumps({"agree": True, "confidence": 0.9, "corrections": [], "missing": [], "notes": []}),
        ]
    )
    pipeline = Pipeline(
        live_settings(tavily_api_key=None),
        nebius=nebius,
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )
    result = run(pipeline.analyze(sample_bytes(samples_dir, "sample_mea_bill.png"), "image/png"))
    assert result.rule_check.status == "skipped_no_key"
    assert result.rule_check.static_notes
    assert len(nebius.calls) == 2  # no rule-note call


def test_live_pipeline_tavily_error_is_reported(samples_dir: Path) -> None:
    nebius = FakeNebius(
        [
            json.dumps(EXTRACTION, ensure_ascii=False),
            json.dumps({"agree": True, "confidence": 0.9, "corrections": [], "missing": [], "notes": []}),
        ]
    )
    pipeline = Pipeline(
        live_settings(),
        nebius=nebius,
        tavily=FakeTavily(error=TavilyError("Tavily down")),
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )
    result = run(pipeline.analyze(sample_bytes(samples_dir, "sample_mea_bill.png"), "image/png"))
    assert result.rule_check.status == "error"
    assert "Tavily down" in (result.rule_check.error or "")
    assert result.rule_check.static_notes


def test_live_overdue_deadline_beats_model_risk(samples_dir: Path) -> None:
    extraction = json.loads(json.dumps(EXTRACTION))
    extraction["dates"][1] = {"raw": "25 ธันวาคม 2569", "meaning": "due", "ce": "2026-12-25"}
    extraction["what_to_do"][0]["due_date_ce"] = "2026-12-25"
    extraction["risk_level"] = "info"
    nebius = FakeNebius(
        [
            json.dumps(extraction, ensure_ascii=False),
            json.dumps({"agree": True, "confidence": 0.9, "corrections": [], "missing": [], "notes": []}),
        ]
    )
    pipeline = Pipeline(
        live_settings(tavily_api_key=None),
        nebius=nebius,
        mock=MockProvider(samples_dir),
        today_provider=lambda: FIXED_TODAY,
    )
    result = run(
        pipeline.analyze(sample_bytes(samples_dir, "sample_mea_bill.png"), "image/png", rules_check=False)
    )
    assert result.next_due == "2026-12-25"
    assert result.next_due_days == -4
    assert result.risk_level == "urgent"
    assert result.actions[0].urgency == "overdue"
    assert "passed" in (result.risk_reason or "")

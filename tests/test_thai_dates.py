from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from app.thai_dates import (
    be_to_ce,
    ce_to_be,
    days_until,
    format_thai,
    parse_thai_date,
    today_bangkok,
    urgency_for,
)


@pytest.mark.parametrize(
    ("raw", "expected", "is_be"),
    [
        ("15 มกราคม 2569", "2026-01-15", True),
        ("14 มกราคม 2570", "2027-01-14", True),
        ("15 ม.ค. 69", "2026-01-15", True),
        ("15 ม.ค.69", "2026-01-15", True),
        ("15 มค 69", "2026-01-15", True),
        ("๑๕ มกราคม ๒๕๖๙", "2026-01-15", True),
        ("28/01/2570", "2027-01-28", True),
        ("28-01-2570", "2027-01-28", True),
        ("28.01.2570", "2027-01-28", True),
        ("15/1/70", "2027-01-15", True),
        ("วันที่ 15 ธันวาคม พ.ศ. 2569", "2026-12-15", True),
        ("ครบกำหนด 14 เม.ย. 2570", "2027-04-14", True),
        ("29 ธันวาคม 2569", "2026-12-29", True),
        ("2027-01-28", "2027-01-28", False),
        ("28 Jan 2027", "2027-01-28", False),
        ("January 28, 2027", "2027-01-28", False),
        ("Due: 12 January 2027", "2027-01-12", False),
        ("Due on Jan 28, 2027", "2027-01-28", False),
        ("28 พฤศจิกายน 2569 – 27 ธันวาคม 2569", "2026-11-28", True),
        ("received 1 May 2026", "2026-05-01", False),
    ],
)
def test_parse_thai_date(raw: str, expected: str, is_be: bool) -> None:
    parsed = parse_thai_date(raw)
    assert parsed is not None, raw
    assert parsed.iso == expected
    assert parsed.is_be is is_be


@pytest.mark.parametrize(
    "raw",
    [
        None,
        "",
        "   ",
        "31 กุมภาพันธ์ 2569",  # impossible date
        "32/01/2570",
        "Invoice SHIS-2027-0148",  # looks numeric but is not a date
        "เลขที่ 6901-2345-6789",
        "not a date at all",
    ],
)
def test_parse_thai_date_rejects_non_dates(raw: str | None) -> None:
    assert parse_thai_date(raw) is None


def test_be_ce_roundtrip() -> None:
    assert be_to_ce(2569) == 2026
    assert be_to_ce(2570) == 2027
    assert ce_to_be(2026) == 2569
    assert format_thai(date(2027, 1, 13)) == "13 มกราคม 2570"


def test_year_rollover_be_to_ce() -> None:
    dec = parse_thai_date("29 ธันวาคม 2569")
    jan = parse_thai_date("12 มกราคม 2570")
    assert dec is not None and jan is not None
    assert dec.ce == date(2026, 12, 29)
    assert jan.ce == date(2027, 1, 12)


def test_today_bangkok_uses_utc_plus_7() -> None:
    # 18:30 UTC on 28 Dec = 01:30 on 29 Dec in Bangkok
    utc = datetime(2026, 12, 28, 18, 30, tzinfo=timezone.utc)
    assert today_bangkok(utc) == date(2026, 12, 29)
    # 16:59 UTC on 28 Dec = 23:59 on 28 Dec in Bangkok
    utc_late = datetime(2026, 12, 28, 16, 59, tzinfo=timezone.utc)
    assert today_bangkok(utc_late) == date(2026, 12, 28)


def test_days_until_and_urgency() -> None:
    today = date(2026, 12, 29)
    assert days_until("2027-01-12", today) == 14
    assert days_until("2026-12-29", today) == 0
    assert days_until("2026-12-27", today) == -2
    assert days_until("not-a-date", today) is None
    assert days_until(None, today) is None
    assert urgency_for(-1) == "overdue"
    assert urgency_for(0) == "today"
    assert urgency_for(3) == "urgent"
    assert urgency_for(4) == "action_soon"
    assert urgency_for(14) == "action_soon"
    assert urgency_for(15) == "planned"
    assert urgency_for(None) == "none"

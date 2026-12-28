from __future__ import annotations

from datetime import datetime, timezone

from app.ics import build_ics


def test_build_ics_structure() -> None:
    now = datetime(2026, 12, 29, 1, 0, tzinfo=timezone.utc)
    text = build_ics(
        [
            {
                "date": "2027-01-12",
                "summary": "Pay electricity bill, invoice 6901-2345-6789",
                "description": "MEA bill; total 1,284.50 THB.",
            },
            {"date": "2027-01-13", "summary": "File TM.47 90-day report"},
        ],
        calendar_name="KhaoJai reminders",
        now=now,
    )
    assert text.endswith("\r\n")
    assert "BEGIN:VCALENDAR" in text and text.count("BEGIN:VEVENT") == 2
    assert text.count("END:VEVENT") == 2
    assert "VERSION:2.0" in text
    assert "PRODID:-//KhaoJai//Thai Paperwork Desk//EN" in text
    assert "DTSTAMP:20261229T010000Z" in text
    assert "DTSTART;VALUE=DATE:20270112" in text
    assert "DTEND;VALUE=DATE:20270113" in text
    assert "DTSTART;VALUE=DATE:20270113" in text
    assert "DTEND;VALUE=DATE:20270114" in text
    # commas and semicolons are escaped
    assert "SUMMARY:Pay electricity bill\\, invoice 6901-2345-6789" in text
    assert "DESCRIPTION:MEA bill\\; total 1\\,284.50 THB." in text
    assert text.count("BEGIN:VALARM") == 2
    assert "TRIGGER:-P2D" in text


def test_build_ics_uid_is_stable() -> None:
    events = [{"date": "2027-02-01", "summary": "Renew visa"}]
    a = build_ics(events)
    b = build_ics(events)
    uid_a = [line for line in a.split("\r\n") if line.startswith("UID:")][0]
    uid_b = [line for line in b.split("\r\n") if line.startswith("UID:")][0]
    assert uid_a == uid_b
    assert uid_a.endswith("@khaojai")


def test_build_ics_skips_bad_dates_and_handles_empty() -> None:
    text = build_ics([{"date": "not-a-date", "summary": "x"}, {"summary": "no date"}])
    assert "BEGIN:VEVENT" not in text
    assert text.startswith("BEGIN:VCALENDAR")
    assert text.rstrip().endswith("END:VCALENDAR")


def test_build_ics_folds_long_lines_without_breaking_utf8() -> None:
    long_summary = "태국 이민국 90일 체류신고 — " * 12
    text = build_ics([{"date": "2027-01-13", "summary": long_summary, "description": long_summary}])
    for line in text.split("\r\n"):
        assert len(line.encode("utf-8")) <= 75, line
    # unfolding recovers the original summary
    unfolded = text.replace("\r\n ", "")
    assert "SUMMARY:" + long_summary in unfolded

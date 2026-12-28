"""Build an RFC 5545 .ics calendar file from action deadlines."""

from __future__ import annotations

import hashlib
from datetime import date, datetime, timedelta, timezone
from typing import Any, Iterable


def _escape(text: str) -> str:
    return (
        (text or "")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\r\n", "\\n")
        .replace("\n", "\\n")
        .replace("\r", "\\n")
    )


def _fold(line: str, limit: int = 75) -> str:
    """Fold a content line at ``limit`` octets (UTF-8 aware)."""
    encoded = line.encode("utf-8")
    if len(encoded) <= limit:
        return line
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for char in line:
        char_len = len(char.encode("utf-8"))
        budget = limit if not chunks else limit - 1  # continuation lines start with a space
        if current_len + char_len > budget:
            chunks.append("".join(current))
            current = [char]
            current_len = char_len
        else:
            current.append(char)
            current_len += char_len
    if current:
        chunks.append("".join(current))
    return "\r\n ".join(chunks)


def _date_token(iso: str) -> str:
    parsed = date.fromisoformat(iso)
    return parsed.strftime("%Y%m%d")


def _uid_for(event: dict[str, Any]) -> str:
    base = event.get("uid") or hashlib.sha1(
        f"{event.get('date')}|{event.get('summary')}".encode("utf-8")
    ).hexdigest()[:16]
    return f"{base}@khaojai"


def build_ics(
    events: Iterable[dict[str, Any]],
    *,
    calendar_name: str = "KhaoJai reminders",
    now: datetime | None = None,
    alarm_days_before: int = 2,
) -> str:
    """Return an .ics document for events shaped ``{date, summary, description?, uid?}``."""
    if now is None:
        now = datetime.now(tz=timezone.utc)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    dtstamp = now.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    lines: list[str] = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//KhaoJai//Thai Paperwork Desk//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        f"X-WR-CALNAME:{_escape(calendar_name)}",
    ]

    count = 0
    for event in events:
        iso_date = event.get("date")
        if not iso_date:
            continue
        try:
            start = date.fromisoformat(iso_date)
        except (TypeError, ValueError):
            continue
        summary = _escape(str(event.get("summary") or "KhaoJai reminder"))
        description = _escape(str(event.get("description") or ""))
        lines.extend(
            [
                "BEGIN:VEVENT",
                f"UID:{_uid_for(event)}",
                f"DTSTAMP:{dtstamp}",
                f"DTSTART;VALUE=DATE:{_date_token(start.isoformat())}",
                f"DTEND;VALUE=DATE:{_date_token((start + timedelta(days=1)).isoformat())}",
                f"SUMMARY:{summary}",
            ]
        )
        if description:
            lines.append(f"DESCRIPTION:{description}")
        lines.extend(
            [
                "BEGIN:VALARM",
                f"TRIGGER:-P{alarm_days_before}D",
                "ACTION:DISPLAY",
                f"DESCRIPTION:{summary}",
                "END:VALARM",
                "END:VEVENT",
            ]
        )
        count += 1

    if count == 0:
        # A calendar with no events still needs at least one component to open cleanly
        # in some clients; VTODO-free empty calendars are valid in RFC 5545, so keep it empty.
        pass

    lines.append("END:VCALENDAR")
    folded = [_fold(line) for line in lines]
    return "\r\n".join(folded) + "\r\n"

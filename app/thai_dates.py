"""Thai calendar engine — the deterministic half of KhaoJai.

Thai official paperwork is dated in the Buddhist Era (พ.ศ., B.E.), where
B.E. 2569 = 2026 CE (B.E. = CE + 543), often with Thai month names,
Thai digits and a two-digit year. An LLM reading a photo gets this right
most of the time — and silently gets it wrong the rest of the time. Every
date the model reports is re-parsed here, converted to the Gregorian
calendar and compared against what the model claimed; the code, not the
model, decides the final date.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone

BE_OFFSET = 543

# Thailand has no daylight saving time; a fixed UTC+7 zone needs no tzdata.
BANGKOK_TZ = timezone(timedelta(hours=7), name="Asia/Bangkok")

_THAI_DIGITS = str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789")

_THAI_FULL = [
    "มกราคม",
    "กุมภาพันธ์",
    "มีนาคม",
    "เมษายน",
    "พฤษภาคม",
    "มิถุนายน",
    "กรกฎาคม",
    "สิงหาคม",
    "กันยายน",
    "ตุลาคม",
    "พฤศจิกายน",
    "ธันวาคม",
]
_THAI_ABBR = [
    "ม.ค.",
    "ก.พ.",
    "มี.ค.",
    "เม.ย.",
    "พ.ค.",
    "มิ.ย.",
    "ก.ค.",
    "ส.ค.",
    "ก.ย.",
    "ต.ค.",
    "พ.ย.",
    "ธ.ค.",
]
_EN_FULL = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]
_EN_ABBR = [
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
]


def _key(token: str) -> str:
    """Normalise a month token: lowercase, no dots, no spaces."""
    return token.lower().replace(".", "").replace(" ", "").replace("\u00a0", "")


# Lookup table keyed by the normalised token.
MONTH_LOOKUP: dict[str, int] = {}
for _i, (_th, _en) in enumerate(zip(_THAI_FULL, _EN_FULL), start=1):
    MONTH_LOOKUP[_key(_th)] = _i
    MONTH_LOOKUP[_key(_en)] = _i
    MONTH_LOOKUP[_key(_en[:3])] = _i
for _i, _abbr in enumerate(_THAI_ABBR, start=1):
    MONTH_LOOKUP[_key(_abbr)] = _i

# Every surface form the regex may see. Longest first so "มกราคม" beats "ม.ค.".
_SURFACE: set[str] = set()
for _i in range(12):
    _SURFACE.add(_THAI_FULL[_i])
    _SURFACE.add(_THAI_ABBR[_i])
    _SURFACE.add(_THAI_ABBR[_i].rstrip("."))  # "ม.ค"
    _SURFACE.add(_THAI_ABBR[_i].replace(".", ""))  # "มค"
    _SURFACE.add(_EN_FULL[_i])
    _SURFACE.add(_EN_ABBR[_i])
    _SURFACE.add(_EN_FULL[_i].upper())
    _SURFACE.add(_EN_ABBR[_i].upper())
    _SURFACE.add(_EN_FULL[_i].lower())
    _SURFACE.add(_EN_ABBR[_i].lower())

_MONTH_ALT = "|".join(
    re.escape(tok) for tok in sorted(_SURFACE, key=len, reverse=True)
)

# "พ.ศ. 2569", "พ.ศ.2569", "พศ. 2569", "ปี 2569"
_BE_MARK = r"(?:พ\.?\s*ศ\.?\s*|ค\.?\s*ศ\.?\s*|ปี\s*)?"

_RE_DMY_WORD = re.compile(
    rf"(?<!\d)(?P<d>\d{{1,2}})\s*(?:วันที่\s*)?(?P<m>{_MONTH_ALT})\.?\s*{_BE_MARK}(?P<y>\d{{2,4}})(?!\d)"
)
_RE_MDY_WORD = re.compile(
    rf"(?<![A-Za-z])(?P<m>{_MONTH_ALT})\.?\s+(?P<d>\d{{1,2}})(?:st|nd|rd|th)?\s*,?\s*{_BE_MARK}(?P<y>\d{{4}})(?!\d)",
    re.IGNORECASE,
)
_RE_ISO = re.compile(r"(?<!\d)(?P<y>\d{4})-(?P<m>\d{1,2})-(?P<d>\d{1,2})(?!\d)")
_RE_NUMERIC = re.compile(
    r"(?<!\d)(?P<d>\d{1,2})\s*[/.\-]\s*(?P<m>\d{1,2})\s*[/.\-]\s*(?P<y>\d{2,4})(?!\d)"
)


@dataclass(frozen=True)
class ParsedDate:
    """A date parsed from Thai/English text."""

    ce: date
    be_year: int | None
    is_be: bool
    source: str
    raw: str
    month: int = field(default=0)
    day: int = field(default=0)

    @property
    def iso(self) -> str:
        return self.ce.isoformat()


def normalize_digits(text: str) -> str:
    """Convert Thai digits ๐-๙ to ASCII and collapse whitespace."""
    out = (text or "").translate(_THAI_DIGITS)
    out = out.replace("\u00a0", " ").replace("\u200b", "")
    return re.sub(r"\s+", " ", out)


def be_to_ce(be_year: int) -> int:
    return be_year - BE_OFFSET


def ce_to_be(ce_year: int) -> int:
    return ce_year + BE_OFFSET


def _resolve_year(year: int) -> tuple[int, bool] | None:
    """Return (CE year, is_be_year) for a printed year token."""
    if 2400 <= year <= 2599:  # 4-digit Buddhist Era
        return year - BE_OFFSET, True
    if 1850 <= year <= 2199:  # Gregorian
        return year, False
    if 0 <= year <= 99:  # 2-digit year
        # Thai paperwork writes the last two digits of the BE year
        # (69 -> 2569). Values that would not be a plausible recent BE
        # year are read as a Gregorian 20xx year.
        if year >= 43:  # B.E. 2543 (2000 CE) .. B.E. 2599 (2056 CE)
            return 2500 + year - BE_OFFSET, True
        return 2000 + year, False
    return None


def _build(year: int, month: int, day: int, *, raw: str, source: str) -> ParsedDate | None:
    resolved = _resolve_year(year)
    if resolved is None:
        return None
    ce_year, is_be = resolved
    try:
        ce = date(ce_year, month, day)
    except ValueError:
        return None
    return ParsedDate(
        ce=ce,
        be_year=year if is_be else None,
        is_be=is_be,
        source=source,
        raw=raw.strip(),
        month=month,
        day=day,
    )


def parse_thai_date(raw: str | None) -> ParsedDate | None:
    """Parse the first Thai or Gregorian date found in ``raw``.

    Returns ``None`` when no valid date can be found (for example the
    impossible "31 กุมภาพันธ์").
    """
    if not raw:
        return None
    text = normalize_digits(raw)

    m = _RE_ISO.search(text)
    if m:
        parsed = _build(int(m["y"]), int(m["m"]), int(m["d"]), raw=m.group(0), source="iso")
        if parsed:
            return parsed

    m = _RE_DMY_WORD.search(text)
    if m:
        month = MONTH_LOOKUP.get(_key(m["m"]))
        if month:
            parsed = _build(
                int(m["y"]), month, int(m["d"]), raw=m.group(0), source="word_month"
            )
            if parsed:
                return parsed

    m = _RE_MDY_WORD.search(text)
    if m:
        month = MONTH_LOOKUP.get(_key(m["m"]))
        if month:
            parsed = _build(
                int(m["y"]), month, int(m["d"]), raw=m.group(0), source="word_month_mdy"
            )
            if parsed:
                return parsed

    m = _RE_NUMERIC.search(text)
    if m:
        day, month, year = int(m["d"]), int(m["m"]), int(m["y"])
        if 1 <= month <= 12 and 1 <= day <= 31:
            parsed = _build(
                year, month, day, raw=m.group(0), source="numeric_dmy"
            )
            if parsed:
                return parsed

    return None


def today_bangkok(now: datetime | None = None) -> date:
    """Today's date in Bangkok (UTC+7)."""
    if now is None:
        now = datetime.now(tz=BANGKOK_TZ)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=BANGKOK_TZ)
    return now.astimezone(BANGKOK_TZ).date()


def now_bangkok(now: datetime | None = None) -> datetime:
    if now is None:
        return datetime.now(tz=BANGKOK_TZ)
    if now.tzinfo is None:
        return now.replace(tzinfo=BANGKOK_TZ)
    return now.astimezone(BANGKOK_TZ)


def days_until(due: date | str | None, today: date) -> int | None:
    """Whole days from ``today`` to ``due`` (negative = overdue)."""
    if due is None:
        return None
    if isinstance(due, str):
        try:
            due = date.fromisoformat(due)
        except ValueError:
            return None
    return (due - today).days


def urgency_for(days_left: int | None) -> str:
    """Map days remaining to a small, display-friendly urgency bucket."""
    if days_left is None:
        return "none"
    if days_left < 0:
        return "overdue"
    if days_left == 0:
        return "today"
    if days_left <= 3:
        return "urgent"
    if days_left <= 14:
        return "action_soon"
    return "planned"


def format_ce(ce: date | str) -> str:
    if isinstance(ce, str):
        ce = date.fromisoformat(ce)
    return ce.isoformat()


def format_thai(ce: date) -> str:
    """Render a date the Thai way, e.g. '14 มกราคม 2570'."""
    thai_months = [
        "มกราคม",
        "กุมภาพันธ์",
        "มีนาคม",
        "เมษายน",
        "พฤษภาคม",
        "มิถุนายน",
        "กรกฎาคม",
        "สิงหาคม",
        "กันยายน",
        "ตุลาคม",
        "พฤศจิกายน",
        "ธันวาคม",
    ]
    return f"{ce.day} {thai_months[ce.month - 1]} {ce_to_be(ce.year)}"

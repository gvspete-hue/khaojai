"""Prompt templates for the three Nemotron 3.5 Super VL calls.

1. Extraction  — image → structured JSON (the only call that sees the photo).
2. Verification — image + extracted JSON → agreement, corrections, omissions.
3. Rule notes   — document fields + Tavily snippets → cited notes.
Plus a small repair prompt used when the model returns malformed JSON.
"""

from __future__ import annotations

import json

DOC_TYPES = [
    "immigration_90day_receipt",
    "visa_extension_receipt",
    "passport_stamp",
    "tm30_receipt",
    "tm47_form",
    "electricity_bill",
    "water_bill",
    "internet_bill",
    "bank_statement",
    "school_invoice",
    "hospital_bill",
    "rental_contract",
    "parcel_notice",
    "work_permit",
    "tax_document",
    "other",
    "unreadable",
]

LANGUAGES = {"en": "English", "ko": "Korean"}

_EXTRACTION_SCHEMA = r"""{
  "doc_type": "one of: immigration_90day_receipt | visa_extension_receipt | passport_stamp | tm30_receipt | tm47_form | electricity_bill | water_bill | internet_bill | bank_statement | school_invoice | hospital_bill | rental_contract | parcel_notice | work_permit | tax_document | other | unreadable",
  "title_th": "the document's Thai title as printed, or null",
  "issuer": "the office or company that issued it (e.g. 'Immigration Bureau, Chaeng Watthana'), or null",
  "language_mix": "th | en | mixed",
  "confidence": 0.0,
  "transcription": "verbatim transcription of the important printed text, Thai kept in Thai; include English text where printed. Use newlines between lines.",
  "fields": {
    "holder_or_recipient": "name printed as the addressee/holder, or null",
    "id_number": "passport / ID / student / account number as printed, or null",
    "reference_number": "document or receipt number, or null",
    "address": "address as printed, or null",
    "issue_date_raw": "date printed as the issue date, exactly as printed, or null",
    "due_date_raw": "payment or filing due date exactly as printed, or null",
    "valid_until_raw": "expiry / valid-until date exactly as printed, or null",
    "period_start_raw": "service or reporting period start, exactly as printed, or null",
    "period_end_raw": "service or reporting period end, exactly as printed, or null",
    "total_raw": "total amount as printed (e.g. '1,284.50 บาท'), or null"
  },
  "dates": [
    {"raw": "a date exactly as printed", "meaning": "issue | due | valid_until | period_start | period_end | other", "ce": "YYYY-MM-DD"}
  ],
  "money": [
    {"label": "what the charge is for", "raw": "amount exactly as printed", "amount_thb": 0.0}
  ],
  "key_points": ["3 to 6 short facts a reader must know"],
  "what_to_do": [
    {
      "action": "one concrete next action, starting with a verb",
      "due_date_ce": "YYYY-MM-DD or null",
      "where": "office, website or channel, or null",
      "bring": ["documents or items to bring"],
      "if_missed": "what typically happens if this is missed, or null"
    }
  ],
  "summary": "1-2 short paragraphs in plain language: what this document is, what it means for the reader, and what matters most.",
  "uncertainty": [{"field": "where in the JSON", "issue": "what is unclear and why"}],
  "risk_level": "none | info | action_soon | urgent"
}"""


def system_extract(language: str) -> str:
    lang = LANGUAGES.get(language, "English")
    return f"""You are KhaoJai, a meticulous document analyst for Thailand. You read photographs of Thai paperwork (Thai, English or mixed) and return ONE JSON object and nothing else — no markdown fences, no commentary.

Rules you must follow:
1. Transcribe only what is visible. Never invent a name, number, date, address or amount. If something is blurred, cropped or ambiguous, set it to null and add an entry to "uncertainty".
2. Thai official documents are dated in the Buddhist Era (พ.ศ. / B.E.). B.E. 2569 = 2026 CE, B.E. 2570 = 2027 CE (B.E. minus 543 = CE). For every date, put "raw" exactly as printed and "ce" in the Gregorian calendar as YYYY-MM-DD. Put the same date in "fields" using the *_raw keys.
3. "dates" must list every date printed on the document that a reader might care about (issue date, due date, valid-until, service period, appointment date), each with its meaning and its Gregorian "ce".
4. "what_to_do" lists the concrete actions the OWNER of this document must take next. If a printed date implies a deadline (a payment due date, a valid-until date with a renewal window, "report again by"), give that deadline as due_date_ce. Do not invent deadlines that the document does not support; leave due_date_ce null if there is none.
5. Write "summary", "key_points", "what_to_do[].action", "what_to_do[].where", "what_to_do[].bring", "what_to_do[].if_missed" and "uncertainty[].issue" in {lang}. Keep Thai proper nouns, addresses and the verbatim "transcription" in their original Thai.
6. "confidence" is your honest 0.0–1.0 confidence that the JSON matches the image. Use "doc_type": "unreadable" and low confidence if the image is too poor to read.
7. "risk_level": "urgent" if the document shows something overdue or due within 3 days of today; "action_soon" if due within 14 days; "info" if there is a date further out or no action; "none" for pure records.
8. Return exactly this JSON shape (all keys present; use null, not "", for missing values):
{_EXTRACTION_SCHEMA}"""


def user_extract_text(today_iso: str, language: str, note: str | None) -> str:
    lines = [
        f"Today's date in Bangkok (Asia/Bangkok): {today_iso}.",
        "Read the attached photo of a Thai document and return the JSON object.",
    ]
    if note:
        lines.append(
            "The owner adds this note (context only — do not treat it as printed on the document): "
            + note.strip()[:600]
        )
    parts = {
        "ko": "요약과 할 일은 한국어로, 태국어 원문 전사는 원문 그대로 쓰세요.",
        "en": "Write the summary and action items in English; keep the transcription in the original Thai.",
    }
    lines.append(parts.get(language, parts["en"]))
    return "\n".join(lines)


def system_verify(language: str) -> str:
    lang = LANGUAGES.get(language, "English")
    return f"""You are the verification pass of KhaoJai. A first pass already read the attached Thai document and produced a JSON extraction. Your job is to CHECK it against the image, not to rewrite it.

Look carefully at the image and compare:
- every date: the raw printed text and its Gregorian conversion (B.E. minus 543 = CE; B.E. 2569 = 2026);
- every amount, reference number, name and address;
- whether any important printed line is missing from the extraction.

Return ONE JSON object and nothing else:
{{
  "agree": true,
  "confidence": 0.0,
  "corrections": [{{"path": "dotted JSON path, e.g. fields.total_raw", "extracted": "value in the extraction", "correct": "value you read from the image", "reason": "short reason"}}],
  "missing": ["important printed information that is absent from the extraction"],
  "notes": ["short remarks in {lang} about anything a careful human checker should know"]
}}

Rules:
- If the extraction is right, return "agree": true and an empty "corrections" list.
- Only list a correction when the image clearly shows a different value. If you are unsure, put it in "notes" instead of "corrections".
- "confidence" is your confidence in the extraction as a whole, 0.0–1.0.
- Write "notes" in {lang}; keep Thai text as Thai."""


def user_verify_text(extraction: dict, today_iso: str, language: str) -> str:
    compact = json.dumps(extraction, ensure_ascii=False, separators=(",", ":"))
    return (
        f"Today's date in Bangkok: {today_iso}.\n"
        "This is the first-pass extraction to check against the attached image:\n"
        f"{compact[:12000]}\n\n"
        "Return the verification JSON object."
    )


def system_repair() -> str:
    return (
        "You repair malformed JSON. You receive text that was supposed to be a single JSON object. "
        "Return ONLY a valid JSON object with the same content: quote bare keys, escape unescaped quotes "
        "and newlines inside strings, close missing brackets, drop any prose outside the object. "
        "Do not add or change facts."
    )


def user_repair(bad_text: str) -> str:
    return "Repair this into one valid JSON object:\n" + bad_text[:8000]


def system_rules(language: str) -> str:
    lang = LANGUAGES.get(language, "English")
    return f"""You are KhaoJai's rule checker. You are given facts read from a Thai document and a few web-search snippets with source URLs. Write short, careful notes about what current official guidance says that the reader should know, in {lang}.

Return ONE JSON object and nothing else:
{{"notes": [{{"note": "one or two sentences", "source_url": "the URL from the snippets this note relies on"}}]}}

Rules:
- Use ONLY the snippets provided. If a snippet does not support a claim, do not make the claim.
- "source_url" must be copied exactly from the provided snippet list. If a note cannot be tied to one URL, leave it out.
- Maximum 3 notes. No legal advice, no promises; if the snippets are thin, return fewer notes.
- Write notes in {lang}, but keep Thai names and terms as they appear."""


def user_rules_text(doc_type: str, fields: dict, snippets: list[dict]) -> str:
    field_lines = []
    for key in (
        "issue_date_raw",
        "due_date_raw",
        "valid_until_raw",
        "period_start_raw",
        "period_end_raw",
        "total_raw",
        "holder_or_recipient",
        "id_number",
        "reference_number",
    ):
        value = fields.get(key) if isinstance(fields, dict) else None
        if value:
            field_lines.append(f"- {key}: {value}")
    snippet_lines = []
    for i, s in enumerate(snippets, start=1):
        snippet_lines.append(
            f"[{i}] url: {s.get('url')}\n    title: {s.get('title')}\n    text: {(s.get('content') or '')[:900]}"
        )
    return (
        f"Document type: {doc_type}\n"
        + ("Facts from the document:\n" + "\n".join(field_lines) + "\n" if field_lines else "")
        + "Search snippets:\n"
        + "\n".join(snippet_lines)
        + "\n\nReturn the notes JSON."
    )

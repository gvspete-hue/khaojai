"""The KhaoJai analysis pipeline.

    photo ──► Nemotron 3.5 Super VL (extract, JSON)
                     │
                     ├─► deterministic Thai calendar engine (B.E. → C.E.)
                     ├─► Nemotron 3.5 Super VL (verification pass on the same photo)
                     │        └─ corrections applied by dotted path, then re-normalised
                     ├─► Tavily Search (authority-restricted) → Nemotron (rule notes, cited)
                     └─► deadline engine → action card + .ics reminders
"""

from __future__ import annotations

import copy
import uuid
from datetime import date
from pathlib import Path
from typing import Any, Callable

from . import prompts, rules
from .config import Settings
from .mock_provider import MockProvider, sha256_hex
from .models import (
    ActionItem,
    AnalyzeResult,
    DateRef,
    MoneyLine,
    RuleCheck,
    RuleNote,
    RuleSource,
    Uncertainty,
    Usage,
    Verification,
)
from .nebius_client import (
    ChatResult,
    NebiusClient,
    NebiusError,
    estimate_cost_usd,
    image_content_part,
    parse_json_object,
)
from .tavily_client import TavilyClient, TavilyError
from .thai_dates import (
    days_until,
    now_bangkok,
    parse_thai_date,
    today_bangkok,
    urgency_for,
)

ALLOWED_MEANINGS = {"issue", "due", "valid_until", "period_start", "period_end", "other"}
ALLOWED_RISK = {"none", "info", "action_soon", "urgent"}
RISK_ORDER = {"none": 0, "info": 1, "action_soon": 2, "urgent": 3}
DOC_TYPES = set(prompts.DOC_TYPES)
DUE_MEANINGS = {"due", "valid_until"}

ALLOWED_MIME = {"image/jpeg", "image/png", "image/webp"}

_MSG: dict[str, dict[str, str]] = {
    "en": {
        "date_unparsed": "Could not read this date as a calendar date: {raw!r}. Check it by eye on the document.",
        "date_corrected": "The first reading said {claim!r}; after converting the printed Thai date the date is {ce}.",
        "date_from_be": "Printed in the Buddhist Era (B.E. {be}) and converted to {ce}.",
        "low_confidence": "The model is not confident about this reading ({conf:.2f}). Compare the photo with the transcription before relying on it.",
        "verify_disagree": "The verification pass disagreed with the first reading and applied {n} correction(s).",
        "verify_failed": "The verification pass could not be completed: {detail}",
        "action_date_invalid": "An action's due date could not be read as a date and was left blank: {raw!r}",
        "unreadable": "The image could not be read reliably. Try a sharper, well-lit photo without glare.",
        "no_due": "No deadline was found on this document.",
        "risk_overdue": "The earliest deadline ({date}) has already passed — {days} day(s) ago.",
        "risk_today": "Something is due today ({date}).",
        "risk_soon": "The next deadline is {date} — {days} day(s) from today.",
        "risk_none": "No deadline within the next 14 days.",
        "no_summary": "No summary was produced for this image.",
        "mock_doc": "Demo mode: canned sample analysis.",
    },
    "ko": {
        "date_unparsed": "이 날짜를 달력 날짜로 읽지 못했습니다: {raw!r}. 서류에서 직접 확인하세요.",
        "date_corrected": "첫 판독은 {claim!r}이라 했지만, 인쇄된 태국 날짜를 변환하니 {ce}입니다.",
        "date_from_be": "불기(B.E. {be})로 인쇄되어 있어 서기 {ce}로 변환했습니다.",
        "low_confidence": "이 판독에 대한 모델 신뢰도가 높지 않습니다({conf:.2f}). 의존하기 전에 사진과 전사문을 비교해 보세요.",
        "verify_disagree": "검증 단계가 첫 판독과 다른 부분을 찾아 {n}건을 정정했습니다.",
        "verify_failed": "검증 단계를 끝내지 못했습니다: {detail}",
        "action_date_invalid": "할 일의 마감일을 날짜로 읽지 못해 비워 두었습니다: {raw!r}",
        "unreadable": "이미지를 안정적으로 판독하지 못했습니다. 번짐 없이 밝고 선명한 사진으로 다시 시도해 주세요.",
        "no_due": "이 서류에서 마감일을 찾지 못했습니다.",
        "risk_overdue": "가장 빠른 기한({date})이 이미 지났습니다 — {days}일 전.",
        "risk_today": "오늘({date})이 기한인 할 일이 있습니다.",
        "risk_soon": "다음 기한은 {date} — 오늘부터 {days}일 남았습니다.",
        "risk_none": "앞으로 14일 안에 오는 기한은 없습니다.",
        "no_summary": "이 이미지에 대한 요약이 생성되지 않았습니다.",
        "mock_doc": "데모 모드: 미리 준비된 샘플 분석입니다.",
    },
}


class ImageValidationError(ValueError):
    """The uploaded file is not an image KhaoJai can process."""


def default_samples_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "samples"


def sniff_image_mime(data: bytes) -> str | None:
    """Detect the image type from magic bytes (do not trust the client header)."""
    if data[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


# --------------------------------------------------------------------------- helpers


def _as_str(value: Any, *, limit: int = 4000) -> str | None:
    if isinstance(value, str):
        text = value.strip()
        if not text or text.lower() in {"null", "none"}:
            return None
        return text[:limit]
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return str(value)
    return None


def _as_float(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.replace(",", "").replace("฿", "").strip()
        try:
            return float(cleaned)
        except ValueError:
            return None
    return None


def _clamp01(value: float) -> float:
    return max(0.0, min(1.0, value))


def _parse_amount(raw: str | None) -> float | None:
    if not raw:
        return None
    text = raw.translate(str.maketrans("๐๑๒๓๔๕๖๗๘๙", "0123456789"))
    number = ""
    started = False
    for ch in text:
        if ch.isdigit():
            number += ch
            started = True
        elif ch == "," and started:
            continue
        elif ch == "." and started and "." not in number:
            number += ch
        elif started:
            break
    if not number:
        return None
    try:
        return float(number)
    except ValueError:
        return None


def _plausible_ce_claim(claim: str) -> str | None:
    """Canonicalise a model-supplied CE date; reject B.E. years and junk."""
    parts = claim.strip().split("-")
    if len(parts) != 3:
        return None
    try:
        year, month, day = (int(p) for p in parts)
    except ValueError:
        return None
    if not (1850 <= year <= 2199):
        return None
    try:
        return date(year, month, day).isoformat()
    except ValueError:
        return None


def _set_by_path(root: dict, path: str, value: Any) -> bool:
    """Set ``root[a][b] = value`` for a dotted / bracketed path. Returns success."""
    tokens = path.replace("[", ".").replace("]", "").split(".")
    tokens = [t for t in tokens if t != ""]
    if not tokens:
        return False
    cursor: Any = root
    for token in tokens[:-1]:
        if isinstance(cursor, list):
            if not token.isdigit():
                return False
            index = int(token)
            if index >= len(cursor):
                return False
            cursor = cursor[index]
        elif isinstance(cursor, dict):
            if token not in cursor:
                return False
            cursor = cursor[token]
        else:
            return False
    last = tokens[-1]
    if isinstance(cursor, list):
        if not last.isdigit():
            return False
        index = int(last)
        if index >= len(cursor):
            return False
        cursor[index] = value
        return True
    if isinstance(cursor, dict):
        cursor[last] = value
        return True
    return False


def urgency_to_risk(days_left: int | None) -> str:
    if days_left is None:
        return "info"
    if days_left <= 3:
        return "urgent"
    if days_left <= 14:
        return "action_soon"
    return "info"


# --------------------------------------------------------------------------- pipeline


class Pipeline:
    def __init__(
        self,
        settings: Settings,
        *,
        nebius: NebiusClient | None = None,
        tavily: TavilyClient | None = None,
        mock: MockProvider | None = None,
        today_provider: Callable[[], date] | None = None,
    ):
        self.settings = settings
        self.mock = mock or MockProvider(default_samples_dir())
        self.nebius = nebius
        self.tavily = tavily
        self._today = today_provider or today_bangkok
        if settings.is_live and self.nebius is None:
            self.nebius = NebiusClient(
                settings.nebius_api_key or "",
                base_url=settings.nebius_base_url,
                timeout=settings.request_timeout,
            )
        if settings.tavily_enabled and self.tavily is None:
            self.tavily = TavilyClient(
                settings.tavily_api_key or "", base_url=settings.tavily_base_url
            )

    async def aclose(self) -> None:
        if self.nebius is not None:
            await self.nebius.aclose()
        if self.tavily is not None:
            await self.tavily.aclose()

    # ------------------------------------------------------------------ public

    async def analyze(
        self,
        image_bytes: bytes,
        mime: str,
        *,
        language: str = "en",
        note: str | None = None,
        verify: bool | None = None,
        rules_check: bool | None = None,
    ) -> AnalyzeResult:
        language = "ko" if (language or "").lower().startswith("ko") else "en"
        verify_flag = self.settings.verify if verify is None else bool(verify)
        rules_flag = self.settings.rules if rules_check is None else bool(rules_check)
        messages = _MSG[language]

        if not image_bytes:
            raise ImageValidationError("Empty upload")
        if len(image_bytes) > self.settings.max_upload_bytes:
            raise ImageValidationError("Image is larger than the configured limit")
        sniffed = sniff_image_mime(image_bytes)
        if sniffed is None or sniffed not in ALLOWED_MIME:
            raise ImageValidationError("Unsupported image type — upload a JPEG, PNG or WebP photo")
        mime = sniffed

        today = self._today()
        today_iso = today.isoformat()
        live = self.settings.is_live
        usage = Usage(calls=0, prompt_tokens=0, completion_tokens=0, estimated_cost_usd=None)
        warnings: list[str] = []
        uncertainty: list[Uncertainty] = []
        models_used: dict[str, str] = {
            "vision": self.settings.vision_model if live else "mock",
            "text": self.settings.text_model if live else "mock",
        }

        # 1. extraction -------------------------------------------------------
        if live:
            extraction = await self._extract_live(
                image_bytes, mime, language, note, today_iso, usage, warnings
            )
        else:
            extraction = self.mock.extract(image_bytes, language)
            warnings.append("mock_mode")
        if not isinstance(extraction, dict):
            raise NebiusError("The extraction was not a JSON object")

        # 2. verification pass -------------------------------------------------
        correction_log: list[dict[str, Any]] = []
        if verify_flag and live:
            try:
                verify_obj = await self._verify_live(
                    image_bytes, mime, extraction, language, today_iso, usage
                )
                extraction, correction_log = self._apply_corrections(extraction, verify_obj)
                verification = Verification(
                    ran=True,
                    model=self.settings.vision_model,
                    agree=_as_bool(verify_obj.get("agree")),
                    confidence=_opt_float(verify_obj.get("confidence")),
                    corrections=correction_log,
                    missing=[str(m)[:400] for m in (verify_obj.get("missing") or []) if m][:12],
                    notes=[str(n)[:600] for n in (verify_obj.get("notes") or []) if n][:12],
                )
                applied = [c for c in correction_log if c.get("applied")]
                if applied:
                    warnings.append(f"corrections_applied:{len(applied)}")
            except NebiusError as exc:
                verification = Verification(ran=False, model=None)
                uncertainty.append(
                    Uncertainty(
                        field="verification",
                        issue=messages["verify_failed"].format(detail=str(exc)[:200]),
                        severity="warning",
                    )
                )
        elif verify_flag and not live:
            verify_obj = self.mock.verify(image_bytes, language)
            extraction, correction_log = self._apply_corrections(extraction, verify_obj)
            verification = Verification(
                ran=True,
                model="mock-verifier",
                agree=_as_bool(verify_obj.get("agree")),
                confidence=_opt_float(verify_obj.get("confidence")),
                corrections=correction_log,
                missing=[str(m)[:400] for m in (verify_obj.get("missing") or []) if m][:12],
                notes=[str(n)[:600] for n in (verify_obj.get("notes") or []) if n][:12],
            )
            applied = [c for c in correction_log if c.get("applied")]
            if applied:
                warnings.append(f"corrections_applied:{len(applied)}")
        else:
            verification = Verification(ran=False)

        # 3. deterministic normalisation --------------------------------------
        normalized = self._normalize(extraction, language, today, uncertainty)
        doc_type = normalized["doc_type"]
        if verification.corrections:
            applied = [c for c in verification.corrections if c.get("applied")]
            if applied and (verification.agree is False or verification.agree is None):
                uncertainty.append(
                    Uncertainty(
                        field="verification.corrections",
                        issue=messages["verify_disagree"].format(n=len(applied)),
                        severity="info",
                    )
                )

        # 4. rule check (Tavily + cited notes) --------------------------------
        if not rules_flag:
            guide = rules.guide_for(doc_type)
            static = self._static_notes(guide, language)
            rule_check = RuleCheck(status="skipped_disabled", static_notes=static)
        elif not live:
            guide = rules.guide_for(doc_type)
            static = self._static_notes(guide, language)
            rule_check = RuleCheck(
                status="skipped_no_key",
                query=guide.query_en if guide else None,
                static_notes=static,
            )
        else:
            rule_check = await self._rule_check(
                doc_type, normalized["fields"], language, usage
            )

        # 5. deadline engine & risk -------------------------------------------
        next_due, next_due_days, risk_level, risk_reason = self._deadlines(
            normalized["actions"], normalized["dates"], normalized["risk_level"], today, language
        )

        summary = normalized["summary"] or messages["no_summary"]
        if doc_type == "unreadable":
            summary = messages["unreadable"]
            uncertainty.append(
                Uncertainty(field="doc_type", issue=messages["unreadable"], severity="warning")
            )
        elif normalized["confidence"] < 0.6:
            uncertainty.append(
                Uncertainty(
                    field="confidence",
                    issue=messages["low_confidence"].format(conf=normalized["confidence"]),
                    severity="warning",
                )
            )

        result = AnalyzeResult(
            id=uuid.uuid4().hex[:12],
            created_at=now_bangkok().isoformat(timespec="seconds"),
            language=language,
            provider="nebius" if live else "mock",
            models=models_used,
            doc_type=doc_type,
            doc_type_label=rules.label_for(doc_type, language),
            title_th=normalized["title_th"],
            issuer=normalized["issuer"],
            language_mix=normalized["language_mix"],
            confidence=normalized["confidence"],
            summary=summary,
            key_points=normalized["key_points"],
            risk_level=risk_level,
            risk_reason=risk_reason,
            actions=normalized["actions"],
            dates=normalized["dates"],
            money=normalized["money"],
            fields=normalized["fields"],
            transcription=normalized["transcription"],
            uncertainty=uncertainty,
            verification=verification,
            rule_check=rule_check,
            usage=usage,
            next_due=next_due,
            next_due_days=next_due_days,
            warnings=warnings,
            today=today_iso,
            image_sha256=sha256_hex(image_bytes),
        )
        return result

    # ------------------------------------------------------------------ model calls

    async def _extract_live(
        self,
        image_bytes: bytes,
        mime: str,
        language: str,
        note: str | None,
        today_iso: str,
        usage: Usage,
        warnings: list[str],
    ) -> dict:
        assert self.nebius is not None
        messages = [
            {"role": "system", "content": prompts.system_extract(language)},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompts.user_extract_text(today_iso, language, note)},
                    image_content_part(image_bytes, mime),
                ],
            },
        ]
        first = await self.nebius.chat(
            model=self.settings.vision_model,
            messages=messages,
            json_mode=True,
            max_tokens=4096,
            temperature=0.1,
        )
        self._account(usage, self.settings.vision_model, first)
        obj = parse_json_object(first.text)
        if obj is not None:
            return obj

        # One repair attempt: ask the text model to fix the malformed JSON.
        warnings.append("extraction_repaired")
        repair = await self.nebius.chat(
            model=self.settings.text_model,
            messages=[
                {"role": "system", "content": prompts.system_repair()},
                {"role": "user", "content": prompts.user_repair(first.text)},
            ],
            json_mode=True,
            max_tokens=4096,
            temperature=0.0,
        )
        self._account(usage, self.settings.text_model, repair)
        obj = parse_json_object(repair.text)
        if obj is None:
            raise NebiusError("The model did not return a valid JSON extraction")
        return obj

    async def _verify_live(
        self,
        image_bytes: bytes,
        mime: str,
        extraction: dict,
        language: str,
        today_iso: str,
        usage: Usage,
    ) -> dict:
        assert self.nebius is not None
        messages = [
            {"role": "system", "content": prompts.system_verify(language)},
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompts.user_verify_text(extraction, today_iso, language),
                    },
                    image_content_part(image_bytes, mime),
                ],
            },
        ]
        result = await self.nebius.chat(
            model=self.settings.vision_model,
            messages=messages,
            json_mode=True,
            max_tokens=2048,
            temperature=0.0,
        )
        self._account(usage, self.settings.vision_model, result)
        obj = parse_json_object(result.text)
        if obj is None:
            raise NebiusError("The verification pass returned no JSON")
        return obj

    async def _rule_check(
        self, doc_type: str, fields: dict, language: str, usage: Usage
    ) -> RuleCheck:
        guide = rules.guide_for(doc_type)
        static = self._static_notes(guide, language)
        if guide is None:
            return RuleCheck(status="skipped_no_type", static_notes=static)
        if self.tavily is None:
            return RuleCheck(status="skipped_no_key", query=guide.query_en, static_notes=static)
        try:
            snippets = await self.tavily.search(
                guide.query_en,
                include_domains=list(guide.domains) or None,
                max_results=4,
            )
        except TavilyError as exc:
            return RuleCheck(
                status="error", query=guide.query_en, static_notes=static, error=str(exc)[:300]
            )

        sources = [
            RuleSource(
                title=s.get("title") or s.get("url", ""),
                url=s.get("url", ""),
                snippet=(s.get("content") or "")[:400] or None,
            )
            for s in snippets
            if s.get("url")
        ]
        if not snippets or self.nebius is None:
            return RuleCheck(
                status="checked", query=guide.query_en, sources=sources, static_notes=static
            )

        notes: list[RuleNote] = []
        error: str | None = None
        try:
            result = await self.nebius.chat(
                model=self.settings.text_model,
                messages=[
                    {"role": "system", "content": prompts.system_rules(language)},
                    {
                        "role": "user",
                        "content": prompts.user_rules_text(doc_type, fields, snippets),
                    },
                ],
                json_mode=True,
                max_tokens=900,
                temperature=0.0,
            )
            self._account(usage, self.settings.text_model, result)
            obj = parse_json_object(result.text) or {}
            by_url = {s["url"]: s.get("title", s["url"]) for s in snippets if s.get("url")}
            for item in obj.get("notes", []) or []:
                if not isinstance(item, dict):
                    continue
                note = _as_str(item.get("note"), limit=600)
                url = _as_str(item.get("source_url"), limit=500)
                if not note or not url or url not in by_url:
                    continue  # drop uncited / hallucinated citations
                notes.append(RuleNote(note=note, source_url=url, source_title=by_url[url]))
                if len(notes) >= 3:
                    break
        except NebiusError as exc:
            error = f"Rule notes could not be written: {str(exc)[:200]}"

        return RuleCheck(
            status="checked",
            query=guide.query_en,
            sources=sources,
            notes=notes,
            static_notes=static,
            error=error,
        )

    def _account(self, usage: Usage, model: str, result: ChatResult) -> None:
        usage.calls += 1
        usage.prompt_tokens += result.prompt_tokens
        usage.completion_tokens += result.completion_tokens
        cost = estimate_cost_usd(model, result.prompt_tokens, result.completion_tokens)
        if cost is not None:
            usage.estimated_cost_usd = round((usage.estimated_cost_usd or 0.0) + cost, 6)

    # ------------------------------------------------------------------ normalisation

    def _apply_corrections(self, extraction: dict, verify_obj: dict) -> tuple[dict, list[dict]]:
        corrected = copy.deepcopy(extraction)
        applied_log: list[dict[str, Any]] = []
        raw_corrections = verify_obj.get("corrections") if isinstance(verify_obj, dict) else None
        if not isinstance(raw_corrections, list):
            return corrected, applied_log
        for item in raw_corrections[:20]:
            if not isinstance(item, dict):
                continue
            path = _as_str(item.get("path"), limit=200)
            correct = item.get("correct")
            if not path or correct is None:
                continue
            applied = _set_by_path(corrected, path, correct)
            applied_log.append(
                {
                    "path": path,
                    "extracted": item.get("extracted"),
                    "correct": correct,
                    "reason": _as_str(item.get("reason"), limit=400),
                    "applied": applied,
                }
            )
        return corrected, applied_log

    def _normalize(
        self, extraction: dict, language: str, today: date, uncertainty: list[Uncertainty]
    ) -> dict:
        messages = _MSG[language]
        raw_type = (extraction.get("doc_type") or "").strip().lower()
        doc_type = raw_type if raw_type in DOC_TYPES else "other"
        confidence = _clamp01(_as_float(extraction.get("confidence")) or 0.0)

        # dates
        dates: list[DateRef] = []
        raw_dates = extraction.get("dates")
        if isinstance(raw_dates, list):
            for i, item in enumerate(raw_dates[:24]):
                if not isinstance(item, dict):
                    continue
                raw = _as_str(item.get("raw"), limit=200)
                if not raw:
                    continue
                meaning = _as_str(item.get("meaning")) or "other"
                if meaning not in ALLOWED_MEANINGS:
                    meaning = "other"
                claimed = _as_str(item.get("ce"), limit=40)
                parsed = parse_thai_date(raw)
                if parsed is None:
                    note = messages["date_unparsed"].format(raw=raw)
                    dates.append(DateRef(raw=raw, ce=None, meaning=meaning, note=note))
                    uncertainty.append(
                        Uncertainty(field=f"dates.{i}", issue=note, severity="warning")
                    )
                    continue
                ce = parsed.iso
                corrected = False
                note: str | None = None
                if claimed:
                    claim_ce = _plausible_ce_claim(claimed)
                    if claim_ce != ce:
                        corrected = True
                        note = messages["date_corrected"].format(claim=claimed, ce=ce)
                        uncertainty.append(
                            Uncertainty(field=f"dates.{i}.ce", issue=note, severity="info")
                        )
                if note is None and parsed.is_be:
                    note = messages["date_from_be"].format(be=parsed.be_year, ce=ce)
                dates.append(
                    DateRef(
                        raw=raw,
                        ce=ce,
                        meaning=meaning,
                        source=parsed.source,
                        is_be=parsed.is_be,
                        be_year=parsed.be_year,
                        original_ce_claim=claimed if corrected else None,
                        corrected=corrected,
                        note=note,
                    )
                )

        # actions
        actions: list[ActionItem] = []
        raw_actions = extraction.get("what_to_do")
        if isinstance(raw_actions, list):
            for i, item in enumerate(raw_actions[:10]):
                if not isinstance(item, dict):
                    continue
                action = _as_str(item.get("action"), limit=500)
                if not action:
                    continue
                due_raw = _as_str(item.get("due_date_ce"), limit=60) or _as_str(
                    item.get("due_date"), limit=60
                )
                due_iso: str | None = None
                if due_raw:
                    parsed_due = parse_thai_date(due_raw)
                    if parsed_due is not None and not parsed_due.is_be:
                        due_iso = parsed_due.iso
                    elif parsed_due is not None:
                        due_iso = parsed_due.iso
                    else:
                        uncertainty.append(
                            Uncertainty(
                                field=f"what_to_do.{i}.due_date_ce",
                                issue=messages["action_date_invalid"].format(raw=due_raw),
                                severity="warning",
                            )
                        )
                bring_raw = item.get("bring")
                bring: list[str] = []
                if isinstance(bring_raw, list):
                    bring = [
                        str(b).strip()[:200]
                        for b in bring_raw[:12]
                        if isinstance(b, (str, int, float)) and str(b).strip()
                    ]
                days_left = days_until(due_iso, today) if due_iso else None
                actions.append(
                    ActionItem(
                        action=action,
                        due_date=due_iso,
                        days_left=days_left,
                        urgency=urgency_for(days_left) if due_iso else "none",
                        where=_as_str(item.get("where"), limit=300),
                        bring=bring,
                        if_missed=_as_str(item.get("if_missed"), limit=400),
                    )
                )

        # money
        money: list[MoneyLine] = []
        raw_money = extraction.get("money")
        if isinstance(raw_money, list):
            for item in raw_money[:12]:
                if not isinstance(item, dict):
                    continue
                label = _as_str(item.get("label"), limit=200) or "Amount"
                raw_amount = _as_str(item.get("raw"), limit=120)
                amount = _as_float(item.get("amount_thb"))
                if amount is None and raw_amount:
                    amount = _parse_amount(raw_amount)
                money.append(MoneyLine(label=label, amount_thb=amount, raw=raw_amount))

        # fields
        fields: dict[str, Any] = {}
        raw_fields = extraction.get("fields")
        if isinstance(raw_fields, dict):
            for key, value in raw_fields.items():
                if not isinstance(key, str):
                    continue
                if key in prompts_fields_with_dates and isinstance(value, str):
                    parsed_field = parse_thai_date(value)
                    fields[key] = value[:200]
                    if parsed_field is None:
                        uncertainty.append(
                            Uncertainty(
                                field=f"fields.{key}",
                                issue=messages["date_unparsed"].format(raw=value[:100]),
                                severity="warning",
                            )
                        )
                    continue
                if isinstance(value, (str, int, float, bool)) or value is None:
                    fields[key] = value[:400] if isinstance(value, str) else value
                elif isinstance(value, (list, dict)):
                    fields[key] = value

        # money total sanity: if total_raw parses to a number, make sure the
        # "Total ..." money line matches it (a deterministic cross-check).
        total_raw = _as_str(extraction.get("fields", {}).get("total_raw") if isinstance(extraction.get("fields"), dict) else None)
        if total_raw and money:
            total_value = _parse_amount(total_raw)
            if total_value is not None:
                for line in money:
                    if line.label.lower().startswith("total") and line.amount_thb is not None:
                        if abs(line.amount_thb - total_value) > 0.009:
                            old = line.amount_thb
                            line.amount_thb = total_value
                            line.raw = total_raw
                            uncertainty.append(
                                Uncertainty(
                                    field="money.total",
                                    issue=(
                                        f"Total line said {old:,.2f} but total_raw reads '{total_raw}' — "
                                        f"using {total_value:,.2f}."
                                        if language == "en"
                                        else f"합계 줄은 {old:,.2f}였지만 total_raw는 '{total_raw}'입니다 — {total_value:,.2f}으로 맞췄습니다."
                                    ),
                                    severity="info",
                                )
                            )
                        elif line.raw is None or _parse_amount(line.raw) != total_value:
                            line.raw = total_raw
                        break

        key_points = [
            str(k).strip()[:400]
            for k in (extraction.get("key_points") or [])
            if isinstance(k, (str, int, float)) and str(k).strip()
        ][:8]

        summary = _as_str(extraction.get("summary"), limit=2000) or ""
        transcription = _as_str(extraction.get("transcription"), limit=6000) or ""
        uncertainty_items = extraction.get("uncertainty")
        if isinstance(uncertainty_items, list):
            for item in uncertainty_items[:12]:
                if isinstance(item, dict):
                    field = _as_str(item.get("field"), limit=120) or "document"
                    issue = _as_str(item.get("issue"), limit=400)
                    if issue:
                        uncertainty.append(
                            Uncertainty(field=field, issue=issue, severity="warning")
                        )

        risk = (extraction.get("risk_level") or "info").strip().lower()
        if risk not in ALLOWED_RISK:
            risk = "info"

        return {
            "doc_type": doc_type,
            "title_th": _as_str(extraction.get("title_th"), limit=300),
            "issuer": _as_str(extraction.get("issuer"), limit=300),
            "language_mix": _as_str(extraction.get("language_mix"), limit=20),
            "confidence": confidence,
            "summary": summary,
            "key_points": key_points,
            "actions": actions,
            "dates": dates,
            "money": money,
            "fields": fields,
            "transcription": transcription,
            "risk_level": risk,
        }

    def _deadlines(
        self,
        actions: list[ActionItem],
        dates: list[DateRef],
        model_risk: str,
        today: date,
        language: str,
    ) -> tuple[str | None, int | None, str, str]:
        messages = _MSG[language]
        candidates: list[str] = [a.due_date for a in actions if a.due_date]
        candidates += [d.ce for d in dates if d.ce and d.meaning in DUE_MEANINGS]
        next_due = min(candidates) if candidates else None
        next_due_days = days_until(next_due, today) if next_due else None

        risk_level = model_risk if model_risk in ALLOWED_RISK else "info"
        if next_due is not None and next_due_days is not None:
            deterministic = urgency_to_risk(next_due_days)
            if RISK_ORDER[deterministic] > RISK_ORDER[risk_level]:
                risk_level = deterministic

        if next_due is None or next_due_days is None:
            risk_reason = messages["risk_none"] if model_risk in {"none", "info"} else None
            if risk_reason is None:
                risk_reason = messages["no_due"]
        elif next_due_days < 0:
            risk_reason = messages["risk_overdue"].format(date=next_due, days=-next_due_days)
        elif next_due_days == 0:
            risk_reason = messages["risk_today"].format(date=next_due)
        elif next_due_days <= 14:
            risk_reason = messages["risk_soon"].format(date=next_due, days=next_due_days)
        else:
            risk_reason = messages["risk_soon"].format(date=next_due, days=next_due_days)

        return next_due, next_due_days, risk_level, risk_reason

    @staticmethod
    def _static_notes(guide: Any, language: str) -> list[str]:
        if guide is None:
            return []
        return list(guide.static_ko if language == "ko" else guide.static_en)


prompts_fields_with_dates = {
    "issue_date_raw",
    "due_date_raw",
    "valid_until_raw",
    "period_start_raw",
    "period_end_raw",
}


def _as_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    return None


def _opt_float(value: Any) -> float | None:
    number = _as_float(value)
    if number is None:
        return None
    return _clamp01(number)

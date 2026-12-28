"""Response models for an analysis."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class DateRef(BaseModel):
    raw: str
    ce: str | None = None
    meaning: str | None = None
    source: str | None = None  # iso | word_month | word_month_mdy | numeric_dmy
    is_be: bool | None = None
    be_year: int | None = None
    original_ce_claim: str | None = None
    corrected: bool = False
    note: str | None = None


class ActionItem(BaseModel):
    action: str
    due_date: str | None = None
    days_left: int | None = None
    urgency: str = "none"
    where: str | None = None
    bring: list[str] = Field(default_factory=list)
    if_missed: str | None = None


class MoneyLine(BaseModel):
    label: str
    amount_thb: float | None = None
    raw: str | None = None


class Uncertainty(BaseModel):
    field: str
    issue: str
    severity: str = "info"


class RuleSource(BaseModel):
    title: str
    url: str
    snippet: str | None = None


class RuleNote(BaseModel):
    note: str
    source_url: str | None = None
    source_title: str | None = None


class RuleCheck(BaseModel):
    status: str  # checked | skipped_no_key | skipped_no_type | skipped_disabled | error
    query: str | None = None
    sources: list[RuleSource] = Field(default_factory=list)
    notes: list[RuleNote] = Field(default_factory=list)
    static_notes: list[str] = Field(default_factory=list)
    error: str | None = None


class Verification(BaseModel):
    ran: bool = False
    model: str | None = None
    agree: bool | None = None
    confidence: float | None = None
    corrections: list[dict[str, Any]] = Field(default_factory=list)
    missing: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class Usage(BaseModel):
    calls: int = 0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    estimated_cost_usd: float | None = None


class AnalyzeResult(BaseModel):
    id: str
    created_at: str
    language: str
    provider: str  # nebius | mock
    models: dict[str, str]
    doc_type: str
    doc_type_label: str
    title_th: str | None = None
    issuer: str | None = None
    language_mix: str | None = None
    confidence: float = 0.0
    summary: str = ""
    key_points: list[str] = Field(default_factory=list)
    risk_level: str = "info"  # none | info | action_soon | urgent
    risk_reason: str | None = None
    actions: list[ActionItem] = Field(default_factory=list)
    dates: list[DateRef] = Field(default_factory=list)
    money: list[MoneyLine] = Field(default_factory=list)
    fields: dict[str, Any] = Field(default_factory=dict)
    transcription: str = ""
    uncertainty: list[Uncertainty] = Field(default_factory=list)
    verification: Verification = Field(default_factory=Verification)
    rule_check: RuleCheck = Field(default_factory=RuleCheck)
    usage: Usage = Field(default_factory=Usage)
    next_due: str | None = None
    next_due_days: int | None = None
    warnings: list[str] = Field(default_factory=list)
    today: str | None = None
    image_sha256: str | None = None


class IcsEvent(BaseModel):
    date: str  # YYYY-MM-DD
    summary: str
    description: str = ""
    uid: str | None = None


class IcsRequest(BaseModel):
    events: list[IcsEvent]
    calendar_name: str = "KhaoJai reminders"

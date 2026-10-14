"""The API's wire format: what the web app receives and sends. Every field here is redacted or derived."""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from callqa_engine.rubric.results import ItemStatus


class Decision(StrEnum):
    """What a reviewer can decide. Sending an item back to the queue is not a decision, so it is not offered."""

    PASS = ItemStatus.PASS.value
    FAIL = ItemStatus.FAIL.value
    NOT_APPLICABLE = ItemStatus.NOT_APPLICABLE.value


class AgentOut(BaseModel):
    id: str
    name: str
    team: str


class CallSummaryOut(BaseModel):
    id: str
    reference: str
    call_type: str
    direction: str
    agent: AgentOut
    started_at: datetime
    duration_s: float
    score: float | None
    auto_score: float | None
    outcome: str
    auto_outcome: str
    critical_failed: bool
    needs_review: bool
    review_state: str
    layout: str
    failed_items: list[str]
    redaction_count: int


class CallPageOut(BaseModel):
    items: list[CallSummaryOut]
    total: int
    page: int
    page_size: int


class RedactionOut(BaseModel):
    kind: str
    start: int
    end: int
    checksum: bool | None


class LineOut(BaseModel):
    id: str
    speaker: str
    start_s: float
    end_s: float
    text: str
    confidence: float
    redactions: list[RedactionOut]


class EvidenceOut(BaseModel):
    start_s: float
    end_s: float
    note: str
    line_id: str | None
    speaker: str | None
    quote: str
    highlight: list[int] | None


class OverrideOut(BaseModel):
    from_status: str
    to_status: str
    reason: str
    reviewer: str
    created_at: datetime


class ItemOut(BaseModel):
    item_id: str
    title: str
    category: str
    item_type: str
    weight: float
    critical: bool
    status: str
    auto_status: str
    reason: str
    confidence: float
    evidence: list[EvidenceOut]
    measured: dict[str, float]
    problems: list[str]
    override: OverrideOut | None


class SpanOut(BaseModel):
    kind: str
    line_id: str
    start_s: float
    end_s: float


class CallDetailOut(CallSummaryOut):
    layout_confidence: float
    layout_notes: list[str]
    asr_engine: str
    judge_engine: str | None
    rubric_id: str
    rubric_version: int
    pass_score: float
    lines: list[LineOut]
    items: list[ItemOut]
    metrics: dict[str, Any]
    sentiment: dict[str, Any] | None
    redacted_spans: list[SpanOut]


class LaneOut(BaseModel):
    speaker: str
    peaks: list[float]


class WaveformOut(BaseModel):
    duration_s: float
    lanes: list[LaneOut]


class AuditOut(BaseModel):
    id: int
    action: str
    actor: str
    detail: dict[str, Any]
    created_at: datetime


class OverrideIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Decision
    reason: str = Field(min_length=10, max_length=500)


class ReviewIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reopen: bool = False


class PlaybackIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    position_s: float = Field(default=0.0, ge=0)


class HealthOut(BaseModel):
    status: str
    service: str
    version: str
    calls: int
    rubric: str

"""Database rows to wire models."""

from __future__ import annotations

import sqlite3

from .schemas import (
    AgentOut,
    CallDetailOut,
    CallSummaryOut,
    EvidenceOut,
    ItemOut,
    LineOut,
    OverrideOut,
    RedactionOut,
    SpanOut,
)
from .store.serialise import loads


def summary(row: sqlite3.Row, failed: list[str]) -> CallSummaryOut:
    return CallSummaryOut(
        id=row["id"],
        reference=row["reference"],
        call_type=row["call_type"],
        direction=row["direction"],
        agent=AgentOut(id=row["agent_id"], name=row["agent_name"], team=row["team"]),
        started_at=row["started_at"],
        duration_s=row["duration_s"],
        score=row["score"],
        auto_score=row["auto_score"],
        outcome=row["outcome"],
        auto_outcome=row["auto_outcome"],
        critical_failed=bool(row["critical_failed"]),
        needs_review=bool(row["needs_review"]),
        review_state=row["review_state"],
        layout=row["layout"],
        failed_items=failed,
        redaction_count=row["redaction_count"],
    )


def line(row: sqlite3.Row) -> LineOut:
    return LineOut(
        id=row["id"],
        speaker=row["speaker"],
        start_s=row["start_s"],
        end_s=row["end_s"],
        text=row["text"],
        confidence=row["confidence"],
        redactions=[RedactionOut(**mark) for mark in loads(row["redactions"])],
    )


def item(row: sqlite3.Row, last_override: sqlite3.Row | None) -> ItemOut:
    override = None
    if last_override is not None:
        override = OverrideOut(
            from_status=last_override["from_status"],
            to_status=last_override["to_status"],
            reason=last_override["reason"],
            reviewer=last_override["reviewer"],
            created_at=last_override["created_at"],
        )
    return ItemOut(
        item_id=row["item_id"],
        title=row["title"],
        category=row["category"],
        item_type=row["item_type"],
        weight=row["weight"],
        critical=bool(row["critical"]),
        status=row["status"],
        auto_status=row["auto_status"],
        reason=row["reason"],
        confidence=row["confidence"],
        evidence=[EvidenceOut(**evidence) for evidence in loads(row["evidence"])],
        measured=loads(row["measured"]) or {},
        problems=loads(row["problems"]) or [],
        override=override,
    )


def detail(row: sqlite3.Row, parts: dict[str, list[sqlite3.Row]]) -> CallDetailOut:
    latest = {override["item_id"]: override for override in parts["overrides"]}
    failed = [entry["item_id"] for entry in parts["items"] if entry["status"] == "fail"]
    base = summary(row, failed).model_dump()
    return CallDetailOut(
        **base,
        layout_confidence=row["layout_confidence"],
        layout_notes=loads(row["layout_notes"]) or [],
        asr_engine=row["asr_engine"],
        judge_engine=row["judge_engine"],
        rubric_id=row["rubric_id"],
        rubric_version=row["rubric_version"],
        pass_score=row["pass_score"],
        lines=[line(entry) for entry in parts["lines"]],
        items=[item(entry, latest.get(entry["item_id"])) for entry in parts["items"]],
        metrics=loads(row["metrics"]) or {},
        sentiment=loads(row["sentiment"]),
        redacted_spans=[
            SpanOut(kind=span["kind"], line_id=span["line_id"], start_s=span["start_s"], end_s=span["end_s"])
            for span in parts["spans"]
        ],
    )

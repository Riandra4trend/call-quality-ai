"""Storing a processed call. It takes the pipeline's output type, which holds only redacted data.

The masked audio is written as MP3 next to the database; the raw recording and the raw transcript never reach this
module, because :class:`ProcessedCall` has no field that could carry them.
"""

from __future__ import annotations

import sqlite3
from collections import Counter
from pathlib import Path

from callqa_engine.pipeline import ProcessedCall
from callqa_ingest.audio import write_audio

from ..db.connection import now_iso, transaction
from ..domain import ReviewState
from ..messages import SYSTEM_ACTOR, AuditAction
from . import audit
from .serialise import dumps, evidence_json, metrics_json, redaction_json, sentiment_json

AUDIO_SUFFIX = ".mp3"


def audio_name(call_id: str) -> str:
    return f"{call_id}{AUDIO_SUFFIX}"


def _call_row(processed: ProcessedCall, audio_file: str) -> tuple[object, ...]:
    meta, card = processed.meta, processed.scorecard
    review = ReviewState.PENDING if card.needs_review else ReviewState.AUTO
    redactions = sum(len(line.redactions) for line in processed.lines)
    peaks = {speaker.value: values for speaker, values in processed.peaks.items()}
    return (
        meta.call_id,
        meta.reference,
        meta.call_type,
        meta.direction,
        meta.agent_id,
        meta.agent_name,
        meta.team,
        meta.started_at.isoformat(),
        processed.duration,
        processed.layout.layout.value,
        processed.layout.confidence,
        dumps(list(processed.layout.notes)),
        processed.asr_engine,
        processed.judge_engine,
        card.rubric_id,
        card.rubric_version,
        card.pass_score,
        card.score,
        card.score,
        card.outcome.value,
        card.outcome.value,
        int(card.critical_failed),
        int(card.needs_review),
        review.value,
        redactions,
        audio_file,
        dumps(metrics_json(processed.metrics)),
        dumps(sentiment_json(processed.sentiment)) if processed.sentiment else None,
        dumps(peaks),
        now_iso(),
    )


def save_call(connection: sqlite3.Connection, processed: ProcessedCall, audio_dir: Path) -> None:
    call_id = processed.meta.call_id
    name = audio_name(call_id)
    write_audio(processed.audio, audio_dir / name)
    card = processed.scorecard
    with transaction(connection):
        connection.execute(f"INSERT INTO calls VALUES ({', '.join('?' * 30)})", _call_row(processed, name))
        connection.executemany(
            "INSERT INTO lines VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    call_id,
                    line.id,
                    position,
                    line.speaker.value,
                    line.start,
                    line.end,
                    line.text,
                    line.confidence,
                    dumps([redaction_json(mark) for mark in line.redactions]),
                )
                for position, line in enumerate(processed.lines)
            ],
        )
        connection.executemany(
            "INSERT INTO redacted_spans VALUES (?, ?, ?, ?, ?)",
            [(call_id, span.kind.value, span.line_id, span.start, span.end) for span in processed.redacted_spans],
        )
        connection.executemany(
            "INSERT INTO speech_regions VALUES (?, ?, ?, ?)",
            [(call_id, region.speaker.value, region.start, region.end) for region in processed.regions],
        )
        connection.executemany(
            "INSERT INTO item_results VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (
                    call_id,
                    item.item_id,
                    position,
                    item.title,
                    item.category.value,
                    item.item_type.value,
                    item.weight,
                    int(item.critical),
                    item.status.value,
                    item.status.value,
                    item.reason.value,
                    item.confidence,
                    dumps([evidence_json(evidence) for evidence in item.evidence]),
                    dumps(item.measured),
                    dumps(list(item.problems)),
                )
                for position, item in enumerate(card.items)
            ],
        )
        kinds = Counter(span.kind.value for span in processed.redacted_spans)
        detail = {
            "score": card.score,
            "outcome": card.outcome.value,
            "rubric": f"{card.rubric_id} v{card.rubric_version}",
            "asr_engine": processed.asr_engine,
            "judge_engine": processed.judge_engine,
            "redacted": dict(kinds),
        }
        audit.append(connection, call_id, AuditAction.CALL_SCORED, SYSTEM_ACTOR, detail)

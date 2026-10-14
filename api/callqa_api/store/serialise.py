"""Engine results as JSON for SQLite columns, and back. Nothing here can carry a raw transcript."""

from __future__ import annotations

import json
from dataclasses import asdict
from typing import Any

from callqa_engine.calibration import Kappa
from callqa_engine.calibration_report import CalibrationReport
from callqa_engine.metrics import ConversationMetrics
from callqa_engine.rubric.results import Evidence
from callqa_engine.sentiment import Trajectory
from callqa_engine.transcript import RedactionMark


def dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def loads(text: str | None) -> Any:
    return json.loads(text) if text else None


def evidence_json(evidence: Evidence) -> dict[str, Any]:
    return {
        "start_s": evidence.start,
        "end_s": evidence.end,
        "note": evidence.note.value,
        "line_id": evidence.line_id,
        "speaker": evidence.speaker.value if evidence.speaker else None,
        "quote": evidence.quote,
        "highlight": list(evidence.highlight) if evidence.highlight else None,
    }


def redaction_json(mark: RedactionMark) -> dict[str, Any]:
    return {"kind": mark.kind.value, "start": mark.start, "end": mark.end, "checksum": mark.checksum}


def metrics_json(metrics: ConversationMetrics) -> dict[str, Any]:
    return asdict(metrics)


def sentiment_json(path: Trajectory | None) -> dict[str, Any] | None:
    if path is None:
        return None
    return {
        "start": path.start,
        "end": path.end,
        "change": path.change,
        "points": [
            {"line_id": point.line_id, "time_s": point.time, "score": point.score, "smoothed": point.smoothed}
            for point in path.points
        ],
    }


def kappa_json(result: Kappa) -> dict[str, Any]:
    return {
        "kappa": result.kappa,
        "observed": result.observed,
        "expected": result.expected,
        "n": result.n,
        "labels": list(result.labels),
        "matrix": [list(row) for row in result.matrix],
    }


def report_json(report: CalibrationReport) -> dict[str, Any]:
    return {
        "calls": report.calls,
        "outcome": {**kappa_json(report.outcome), "band": report.outcome_band.value},
        "score_bands": {**kappa_json(report.score_bands), "band": report.score_band_band.value},
        "items": [
            {
                "item_id": item.item_id,
                "title": item.title,
                **kappa_json(item.result),
                "band": item.band.value,
                "decision": item.decision.value,
                "engine_fail": item.engine_fail,
                "human_fail": item.human_fail,
                "deferred": item.deferred,
            }
            for item in report.items
        ],
    }

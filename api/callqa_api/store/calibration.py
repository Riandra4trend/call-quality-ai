"""Calibration runs: the latest report is what the calibration screen shows."""

from __future__ import annotations

import sqlite3
from typing import Any

from callqa_engine.calibration_report import CalibrationReport

from ..db.connection import now_iso, transaction
from ..errors import NoCalibrationError
from .serialise import dumps, loads, report_json


def save_report(connection: sqlite3.Connection, report: CalibrationReport, rubric_id: str, version: int) -> None:
    with transaction(connection):
        connection.execute(
            "INSERT INTO calibration_runs (created_at, rubric_id, rubric_version, calls, report) "
            "VALUES (?, ?, ?, ?, ?)",
            (now_iso(), rubric_id, version, report.calls, dumps(report_json(report))),
        )


def latest(connection: sqlite3.Connection) -> dict[str, Any]:
    row = connection.execute("SELECT * FROM calibration_runs ORDER BY id DESC LIMIT 1").fetchone()
    if row is None:
        raise NoCalibrationError
    report: dict[str, Any] = loads(row["report"])
    return {
        **report,
        "created_at": row["created_at"],
        "rubric_id": row["rubric_id"],
        "rubric_version": row["rubric_version"],
    }

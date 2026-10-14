"""Reading calls back: the filtered list, one call's parts, and its waveform."""

from __future__ import annotations

import sqlite3
from typing import Any

from ..domain import SORT_COLUMNS, CallQuery, OutcomeFilter, SortOrder
from ..errors import CallNotFoundError
from .serialise import loads

FAIL = "fail"


def _filters(query: CallQuery) -> tuple[str, list[object]]:
    clauses: list[str] = []
    params: list[object] = []
    if query.q:
        clauses.append("(reference LIKE ? OR agent_name LIKE ? OR id LIKE ?)")
        pattern = f"%{query.q.strip()}%"
        params += [pattern, pattern, pattern]
    if query.outcome is OutcomeFilter.CRITICAL:
        clauses.append("critical_failed = 1")
    elif query.outcome is not None:
        clauses.append("outcome = ?")
        params.append(query.outcome.value)
    for column, value in (
        ("review_state", query.review_state.value if query.review_state else None),
        ("team", query.team),
        ("agent_id", query.agent_id),
        ("call_type", query.call_type),
    ):
        if value:
            clauses.append(f"{column} = ?")
            params.append(value)
    return (f"WHERE {' AND '.join(clauses)}" if clauses else ""), params


def list_calls(connection: sqlite3.Connection, query: CallQuery) -> tuple[list[sqlite3.Row], int, dict[str, list[str]]]:
    where, params = _filters(query)
    total = connection.execute(f"SELECT COUNT(*) FROM calls {where}", params).fetchone()[0]
    direction = "ASC" if query.order is SortOrder.ASC else "DESC"
    column = SORT_COLUMNS[query.sort]
    rows = connection.execute(
        f"SELECT * FROM calls {where} ORDER BY {column} IS NULL, {column} {direction}, started_at DESC "
        "LIMIT ? OFFSET ?",
        [*params, query.page_size, (query.page - 1) * query.page_size],
    ).fetchall()
    return rows, int(total), failed_items(connection, [row["id"] for row in rows])


def failed_items(connection: sqlite3.Connection, call_ids: list[str]) -> dict[str, list[str]]:
    if not call_ids:
        return {}
    marks = ", ".join("?" * len(call_ids))
    rows = connection.execute(
        f"SELECT call_id, item_id FROM item_results WHERE status = ? AND call_id IN ({marks}) "
        "ORDER BY critical DESC, position",
        [FAIL, *call_ids],
    ).fetchall()
    found: dict[str, list[str]] = {}
    for row in rows:
        found.setdefault(row["call_id"], []).append(row["item_id"])
    return found


def call_row(connection: sqlite3.Connection, call_id: str) -> sqlite3.Row:
    row: sqlite3.Row | None = connection.execute("SELECT * FROM calls WHERE id = ?", (call_id,)).fetchone()
    if row is None:
        raise CallNotFoundError({"call_id": call_id})
    return row


def call_parts(connection: sqlite3.Connection, call_id: str) -> dict[str, list[sqlite3.Row]]:
    return {
        "lines": connection.execute("SELECT * FROM lines WHERE call_id = ? ORDER BY position", (call_id,)).fetchall(),
        "items": connection.execute(
            "SELECT * FROM item_results WHERE call_id = ? ORDER BY position", (call_id,)
        ).fetchall(),
        "spans": connection.execute(
            "SELECT * FROM redacted_spans WHERE call_id = ? ORDER BY start_s", (call_id,)
        ).fetchall(),
        "overrides": connection.execute("SELECT * FROM overrides WHERE call_id = ? ORDER BY id", (call_id,)).fetchall(),
    }


def waveform(connection: sqlite3.Connection, call_id: str) -> tuple[float, dict[str, Any]]:
    row = call_row(connection, call_id)
    return float(row["duration_s"]), loads(row["peaks"]) or {}

"""The append-only audit trail: who did what to which call, and when. SQLite triggers refuse edits."""

from __future__ import annotations

import sqlite3
from typing import Any

from ..db.connection import now_iso
from ..messages import AuditAction
from .serialise import dumps, loads


def append(
    connection: sqlite3.Connection, call_id: str | None, action: AuditAction, actor: str, detail: dict[str, Any]
) -> None:
    connection.execute(
        "INSERT INTO audit_log (call_id, action, actor, detail, created_at) VALUES (?, ?, ?, ?, ?)",
        (call_id, action.value, actor, dumps(detail), now_iso()),
    )


def for_call(connection: sqlite3.Connection, call_id: str) -> list[dict[str, Any]]:
    rows = connection.execute(
        "SELECT id, action, actor, detail, created_at FROM audit_log WHERE call_id = ? ORDER BY id", (call_id,)
    ).fetchall()
    return [
        {
            "id": row["id"],
            "action": row["action"],
            "actor": row["actor"],
            "detail": loads(row["detail"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]

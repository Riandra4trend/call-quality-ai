"""Reviewer actions: overriding an item, completing or reopening a review, and recording playback.

An override never edits the engine's result: ``auto_status`` keeps what the engine decided, ``status`` holds the
effective result, the override history row keeps who, when, from, to and why, and the call is rescored with the
same rule the engine uses. Every action lands in the append-only audit log in the same transaction.
"""

from __future__ import annotations

import sqlite3

from callqa_engine.rubric.results import ItemStatus, Outcome, weighted_score

from ..db.connection import now_iso, transaction
from ..domain import ReviewState
from ..errors import AlreadyReviewedError, ItemNotFoundError, ItemsPendingError, NotReviewedError, SameStatusError
from ..messages import AuditAction
from . import audit
from .reader import call_row


def rescore(connection: sqlite3.Connection, call_id: str) -> None:
    pass_score = float(call_row(connection, call_id)["pass_score"])
    rows = connection.execute(
        "SELECT item_id, status, weight, critical FROM item_results WHERE call_id = ?", (call_id,)
    ).fetchall()
    statuses = {row["item_id"]: ItemStatus(row["status"]) for row in rows}
    score = weighted_score(statuses, {row["item_id"]: float(row["weight"]) for row in rows})
    critical = any(row["critical"] and statuses[row["item_id"]] is ItemStatus.FAIL for row in rows)
    passed = not critical and score is not None and score >= pass_score
    pending = any(status is ItemStatus.NEEDS_REVIEW for status in statuses.values())
    connection.execute(
        "UPDATE calls SET score = ?, outcome = ?, critical_failed = ?, needs_review = ? WHERE id = ?",
        (score, (Outcome.PASS if passed else Outcome.FAIL).value, int(critical), int(pending), call_id),
    )


def override_item(
    connection: sqlite3.Connection, call_id: str, item_id: str, status: ItemStatus, reason: str, reviewer: str
) -> None:
    row = call_row(connection, call_id)
    item = connection.execute(
        "SELECT status, auto_status, title FROM item_results WHERE call_id = ? AND item_id = ?", (call_id, item_id)
    ).fetchone()
    if item is None:
        raise ItemNotFoundError({"item_id": item_id})
    if ReviewState(row["review_state"]) is ReviewState.REVIEWED:
        raise AlreadyReviewedError({"call_id": call_id})
    if item["status"] == status.value:
        raise SameStatusError({"status": status.value})
    with transaction(connection):
        connection.execute(
            "INSERT INTO overrides (call_id, item_id, from_status, to_status, reason, reviewer, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (call_id, item_id, item["status"], status.value, reason, reviewer, now_iso()),
        )
        connection.execute(
            "UPDATE item_results SET status = ? WHERE call_id = ? AND item_id = ?", (status.value, call_id, item_id)
        )
        if ReviewState(row["review_state"]) is ReviewState.AUTO:
            connection.execute("UPDATE calls SET review_state = ? WHERE id = ?", (ReviewState.PENDING.value, call_id))
        rescore(connection, call_id)
        after = call_row(connection, call_id)
        detail = {
            "item_id": item_id,
            "item": item["title"],
            "from": item["status"],
            "to": status.value,
            "engine": item["auto_status"],
            "reason": reason,
            "score_before": row["score"],
            "score_after": after["score"],
        }
        audit.append(connection, call_id, AuditAction.ITEM_OVERRIDDEN, reviewer, detail)


def complete_review(connection: sqlite3.Connection, call_id: str, reviewer: str) -> None:
    row = call_row(connection, call_id)
    if ReviewState(row["review_state"]) is ReviewState.REVIEWED:
        raise AlreadyReviewedError({"call_id": call_id})
    pending = connection.execute(
        "SELECT item_id FROM item_results WHERE call_id = ? AND status = ?", (call_id, ItemStatus.NEEDS_REVIEW.value)
    ).fetchall()
    if pending:
        raise ItemsPendingError({"items": [item["item_id"] for item in pending]})
    with transaction(connection):
        connection.execute("UPDATE calls SET review_state = ? WHERE id = ?", (ReviewState.REVIEWED.value, call_id))
        detail = {"score": row["score"], "outcome": row["outcome"]}
        audit.append(connection, call_id, AuditAction.REVIEW_COMPLETED, reviewer, detail)


def reopen_review(connection: sqlite3.Connection, call_id: str, reviewer: str) -> None:
    row = call_row(connection, call_id)
    if ReviewState(row["review_state"]) is not ReviewState.REVIEWED:
        raise NotReviewedError({"call_id": call_id})
    with transaction(connection):
        connection.execute("UPDATE calls SET review_state = ? WHERE id = ?", (ReviewState.PENDING.value, call_id))
        audit.append(connection, call_id, AuditAction.REVIEW_REOPENED, reviewer, {})


def record_playback(connection: sqlite3.Connection, call_id: str, reviewer: str, position_s: float) -> None:
    call_row(connection, call_id)
    with transaction(connection):
        audit.append(connection, call_id, AuditAction.AUDIO_PLAYED, reviewer, {"from_s": round(position_s, 1)})

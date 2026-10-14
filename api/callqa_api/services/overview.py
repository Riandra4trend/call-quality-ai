"""The overview screen's numbers, computed in SQL over stored (redacted) results."""

from __future__ import annotations

import sqlite3
from typing import Any

HISTOGRAM_BINS = 10
ATTENTION_LIMIT = 6


def _totals(connection: sqlite3.Connection) -> dict[str, Any]:
    row = connection.execute(
        """SELECT COUNT(*) AS calls, AVG(score) AS average_score,
                  SUM(outcome = 'pass') AS passed, SUM(critical_failed) AS critical,
                  SUM(review_state = 'pending') AS pending, SUM(review_state = 'reviewed') AS reviewed,
                  SUM(redaction_count) AS redactions, SUM(duration_s) AS seconds,
                  MIN(started_at) AS first_call, MAX(started_at) AS last_call, MAX(pass_score) AS pass_score
           FROM calls"""
    ).fetchone()
    calls = row["calls"] or 0
    return {
        "calls": calls,
        "average_score": round(row["average_score"], 1) if row["average_score"] is not None else None,
        "pass_rate": round((row["passed"] or 0) / calls, 3) if calls else None,
        "critical_calls": row["critical"] or 0,
        "pending_review": row["pending"] or 0,
        "reviewed": row["reviewed"] or 0,
        "redactions": row["redactions"] or 0,
        "audio_hours": round((row["seconds"] or 0) / 3600, 2),
        "first_call": row["first_call"],
        "last_call": row["last_call"],
        "pass_score": row["pass_score"],
    }


def _spread(connection: sqlite3.Connection) -> dict[str, Any]:
    scores = [row[0] for row in connection.execute("SELECT score FROM calls WHERE score IS NOT NULL ORDER BY score")]
    if not scores:
        return {"median": None, "lowest": None, "below_pass": 0}
    middle = len(scores) // 2
    median = scores[middle] if len(scores) % 2 else (scores[middle - 1] + scores[middle]) / 2
    passing = connection.execute("SELECT MAX(pass_score) FROM calls").fetchone()[0] or 0
    below = sum(1 for score in scores if score < passing)
    return {"median": round(median, 1), "lowest": round(scores[0], 1), "below_pass": below}


def _histogram(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    counts = [0] * HISTOGRAM_BINS
    for (score,) in connection.execute("SELECT score FROM calls WHERE score IS NOT NULL"):
        counts[min(int(score // 10), HISTOGRAM_BINS - 1)] += 1
    return [{"from": index * 10, "to": index * 10 + 10, "calls": count} for index, count in enumerate(counts)]


def _items(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = connection.execute(
        """SELECT item_id, MIN(title) AS title, MIN(category) AS category, MAX(critical) AS critical,
                  SUM(status IN ('pass', 'fail')) AS decided, SUM(status = 'fail') AS failed,
                  SUM(status = 'needs_review') AS pending, MIN(position) AS position
           FROM item_results GROUP BY item_id ORDER BY position"""
    ).fetchall()
    return [
        {
            "item_id": row["item_id"],
            "title": row["title"],
            "category": row["category"],
            "critical": bool(row["critical"]),
            "decided": row["decided"] or 0,
            "failed": row["failed"] or 0,
            "pending": row["pending"] or 0,
            "fail_rate": round((row["failed"] or 0) / row["decided"], 3) if row["decided"] else None,
        }
        for row in rows
    ]


def _agents(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = connection.execute(
        """SELECT agent_id, agent_name, team, COUNT(*) AS calls, AVG(score) AS average_score,
                  SUM(outcome = 'pass') AS passed, SUM(critical_failed) AS critical
           FROM calls GROUP BY agent_id ORDER BY average_score DESC"""
    ).fetchall()
    return [
        {
            "agent_id": row["agent_id"],
            "name": row["agent_name"],
            "team": row["team"],
            "calls": row["calls"],
            "average_score": round(row["average_score"], 1) if row["average_score"] is not None else None,
            "pass_rate": round((row["passed"] or 0) / row["calls"], 3),
            "critical_calls": row["critical"] or 0,
        }
        for row in rows
    ]


def _daily(connection: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = connection.execute(
        """SELECT substr(started_at, 1, 10) AS day, COUNT(*) AS calls, AVG(score) AS average_score,
                  SUM(outcome = 'pass') AS passed
           FROM calls GROUP BY day ORDER BY day"""
    ).fetchall()
    return [
        {
            "day": row["day"],
            "calls": row["calls"],
            "average_score": round(row["average_score"], 1) if row["average_score"] is not None else None,
            "pass_rate": round((row["passed"] or 0) / row["calls"], 3),
        }
        for row in rows
    ]


def _redactions(connection: sqlite3.Connection) -> dict[str, int]:
    rows = connection.execute("SELECT kind, COUNT(*) AS count FROM redacted_spans GROUP BY kind ORDER BY count DESC")
    return {row["kind"]: row["count"] for row in rows}


def overview(connection: sqlite3.Connection) -> dict[str, Any]:
    attention = connection.execute(
        """SELECT id FROM calls WHERE review_state = 'pending' OR critical_failed = 1
           ORDER BY critical_failed DESC, started_at DESC LIMIT ?""",
        (ATTENTION_LIMIT,),
    ).fetchall()
    layouts = connection.execute("SELECT layout, COUNT(*) AS count FROM calls GROUP BY layout").fetchall()
    return {
        "totals": _totals(connection),
        "histogram": _histogram(connection),
        "spread": _spread(connection),
        "items": _items(connection),
        "agents": _agents(connection),
        "daily": _daily(connection),
        "redactions": _redactions(connection),
        "layouts": {row["layout"]: row["count"] for row in layouts},
        "attention": [row["id"] for row in attention],
    }

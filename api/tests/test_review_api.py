from __future__ import annotations

import sqlite3

import pytest
from api_support import REVIEWER, client, seeded_settings
from fastapi.testclient import TestClient

from callqa_api.db.connection import connect


@pytest.fixture(scope="module")
def api() -> TestClient:
    return client()


def first_call(api: TestClient, **filters: str) -> dict:
    return api.get("/api/calls", params={"page_size": 100, **filters}).json()["items"][0]


def item_of(detail: dict, item_id: str) -> dict:
    return next(item for item in detail["items"] if item["item_id"] == item_id)


def test_writes_need_a_named_reviewer(api: TestClient) -> None:
    call = first_call(api)
    response = api.post(
        f"/api/calls/{call['id']}/items/greeting/override", json={"status": "pass", "reason": "Long enough reason"}
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "reviewer_required"


def test_override_validation(api: TestClient) -> None:
    call = first_call(api)
    path = f"/api/calls/{call['id']}/items/greeting/override"
    short = api.post(path, json={"status": "pass", "reason": "ok"}, headers=REVIEWER)
    assert short.status_code == 422
    assert short.json()["error"]["details"][0]["loc"] == "body.reason"
    unknown = api.post(
        f"/api/calls/{call['id']}/items/nope/override",
        json={"status": "pass", "reason": "Long enough reason"},
        headers=REVIEWER,
    )
    assert unknown.json()["error"]["code"] == "item_not_found"


def test_an_override_keeps_the_engine_result_rescores_and_is_audited(api: TestClient) -> None:
    call = first_call(api, review_state="auto")
    detail = api.get(f"/api/calls/{call['id']}").json()
    target = next(item for item in detail["items"] if item["status"] == "pass" and item["weight"] >= 6)
    path = f"/api/calls/{call['id']}/items/{target['item_id']}/override"
    reason = "Reviewer heard the phrase cut off; marking it as missed."
    after = api.post(path, json={"status": "fail", "reason": reason}, headers=REVIEWER).json()
    changed = item_of(after, target["item_id"])
    assert (changed["status"], changed["auto_status"]) == ("fail", "pass")
    assert changed["override"]["reviewer"] == "Dewi Lestari"
    assert after["score"] < detail["score"]
    assert after["auto_score"] == detail["auto_score"]
    assert after["review_state"] == "pending"
    again = api.post(path, json={"status": "fail", "reason": reason}, headers=REVIEWER)
    assert again.status_code == 409
    assert again.json()["error"]["code"] == "same_status"
    trail = api.get(f"/api/calls/{call['id']}/audit").json()
    assert [entry["action"] for entry in trail] == ["call.scored", "item.overridden"]
    assert trail[1]["actor"] == "Dewi Lestari"
    assert trail[1]["detail"]["reason"] == reason


def mark_pending(call_id: str, item_id: str) -> None:
    """Puts one item in the state the engine leaves an unverified judgement in, to drive the review flow."""
    connection = connect(seeded_settings().db_path)
    try:
        connection.execute(
            "UPDATE item_results SET status = 'needs_review', auto_status = 'needs_review' "
            "WHERE call_id = ? AND item_id = ?",
            (call_id, item_id),
        )
        connection.execute("UPDATE calls SET review_state = 'pending', needs_review = 1 WHERE id = ?", (call_id,))
        connection.commit()
    finally:
        connection.close()


def test_completing_a_review_needs_every_pending_item_decided(api: TestClient) -> None:
    call = first_call(api, review_state="auto")
    mark_pending(call["id"], "empathy")
    blocked = api.post(f"/api/calls/{call['id']}/review", json={}, headers=REVIEWER)
    assert blocked.status_code == 409
    assert blocked.json()["error"]["details"] == {"items": ["empathy"]}
    path = f"/api/calls/{call['id']}/items/empathy/override"
    back_to_queue = api.post(path, json={"status": "needs_review", "reason": "Second opinion please"}, headers=REVIEWER)
    assert back_to_queue.status_code == 422
    decided = api.post(
        path, json={"status": "pass", "reason": "Checked the audio, the agent said it."}, headers=REVIEWER
    )
    assert decided.json()["needs_review"] is False
    done = api.post(f"/api/calls/{call['id']}/review", json={}, headers=REVIEWER).json()
    assert done["review_state"] == "reviewed"
    again = api.post(f"/api/calls/{call['id']}/review", json={}, headers=REVIEWER)
    assert again.json()["error"]["code"] == "already_reviewed"
    locked = api.post(
        f"/api/calls/{call['id']}/items/greeting/override",
        json={"status": "fail", "reason": "Changing after completion"},
        headers=REVIEWER,
    )
    assert locked.json()["error"]["code"] == "already_reviewed"
    reopened = api.post(f"/api/calls/{call['id']}/review", json={"reopen": True}, headers=REVIEWER).json()
    assert reopened["review_state"] == "pending"


def test_playback_is_audited(api: TestClient) -> None:
    call = first_call(api)
    response = api.post(f"/api/calls/{call['id']}/playback", json={"position_s": 12.34}, headers=REVIEWER)
    assert response.status_code == 204
    last = api.get(f"/api/calls/{call['id']}/audit").json()[-1]
    assert (last["action"], last["detail"]) == ("audio.played", {"from_s": 12.3})


def test_the_audit_log_and_override_history_are_append_only() -> None:
    connection = connect(seeded_settings().db_path)
    try:
        for statement in ("UPDATE audit_log SET actor = 'x'", "DELETE FROM audit_log", "DELETE FROM overrides"):
            with pytest.raises(sqlite3.IntegrityError, match="append-only"):
                connection.execute(statement)
    finally:
        connection.close()


def test_an_unexpected_failure_is_a_500_envelope_with_the_request_id(
    api: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def explode(*_args: object) -> None:
        raise RuntimeError("database exploded with secret details")

    monkeypatch.setattr("callqa_api.routes.calls.reader.call_parts", explode)
    response = api.get(f"/api/calls/{first_call(api)['id']}", headers={"X-Request-ID": "abc123"})
    assert response.status_code == 500
    assert response.json()["error"] == {
        "code": "internal_error",
        "message": "Something went wrong on our side. Quote the request id when you report it.",
        "details": None,
        "request_id": "abc123",
    }
    assert "secret" not in response.text

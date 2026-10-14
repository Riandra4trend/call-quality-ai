from __future__ import annotations

import pytest
from api_support import DEMO_CALLS, client
from fastapi.testclient import TestClient

from callqa_engine.redaction.spoken import digit_runs
from callqa_shared.version import app_version


@pytest.fixture(scope="module")
def api() -> TestClient:
    return client()


def test_health_names_the_version_and_rubric(api: TestClient) -> None:
    body = api.get("/health").json()
    assert body == {
        "status": "ok",
        "service": "api",
        "version": app_version(),
        "calls": DEMO_CALLS,
        "rubric": "layanan-keuangan-id v3",
    }


def test_the_call_list_pages_sorts_and_filters(api: TestClient) -> None:
    page = api.get("/api/calls", params={"page_size": 5}).json()
    assert page["total"] == DEMO_CALLS
    assert len(page["items"]) == 5
    starts = [item["started_at"] for item in page["items"]]
    assert starts == sorted(starts, reverse=True)
    by_score = api.get("/api/calls", params={"sort": "score", "order": "asc", "page_size": 100}).json()["items"]
    scores = [item["score"] for item in by_score if item["score"] is not None]
    assert scores == sorted(scores)
    failed = api.get("/api/calls", params={"outcome": "fail", "page_size": 100}).json()["items"]
    assert all(item["outcome"] == "fail" for item in failed)
    agent = page["items"][0]["agent"]
    mine = api.get("/api/calls", params={"q": agent["name"], "page_size": 100}).json()["items"]
    assert mine and all(item["agent"]["name"] == agent["name"] for item in mine)


def test_invalid_query_parameters_get_the_error_envelope(api: TestClient) -> None:
    response = api.get("/api/calls", params={"page": 0, "sort": "loudness"})
    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert {detail["loc"] for detail in error["details"]} == {"query.page", "query.sort"}
    assert error["request_id"] == response.headers["X-Request-ID"]


def test_an_unknown_call_is_a_typed_404(api: TestClient) -> None:
    response = api.get("/api/calls/cq_missing")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "call_not_found"


def test_call_detail_holds_redacted_lines_and_evidence(api: TestClient) -> None:
    call_id = api.get("/api/calls", params={"page_size": 1}).json()["items"][0]["id"]
    body = api.get(f"/api/calls/{call_id}").json()
    assert body["lines"] and body["items"]
    assert {line["speaker"] for line in body["lines"]} <= {"agent", "customer", "unknown"}
    for line in body["lines"]:
        assert all(run.amount or len(run.digits) < 8 for run in digit_runs(line["text"])[1])
        for mark in line["redactions"]:
            assert line["text"][mark["start"] : mark["end"]] == f"[{mark['kind'].upper()}]"
    evidence = [item for entry in body["items"] for item in entry["evidence"] if item["line_id"]]
    lines = {line["id"]: line for line in body["lines"]}
    assert all(item["quote"] == lines[item["line_id"]]["text"] for item in evidence)


def test_audio_streams_with_range_requests(api: TestClient) -> None:
    call_id = api.get("/api/calls", params={"page_size": 1}).json()["items"][0]["id"]
    full = api.get(f"/api/calls/{call_id}/audio")
    assert full.status_code == 200
    assert full.headers["content-type"] == "audio/mpeg"
    partial = api.get(f"/api/calls/{call_id}/audio", headers={"Range": "bytes=0-99"})
    assert partial.status_code == 206
    assert partial.headers["content-range"].startswith("bytes 0-99/")
    assert len(partial.content) == 100


def test_waveform_has_a_lane_per_known_speaker(api: TestClient) -> None:
    calls = api.get("/api/calls", params={"page_size": 100}).json()["items"]
    stereo = next(item for item in calls if item["layout"] == "stereo")
    lanes = api.get(f"/api/calls/{stereo['id']}/waveform").json()["lanes"]
    assert [lane["speaker"] for lane in lanes] == ["agent", "customer"]
    assert all(len(lane["peaks"]) == 1200 and max(lane["peaks"]) <= 1.0 for lane in lanes)


def test_overview_totals_match_the_calls(api: TestClient) -> None:
    body = api.get("/api/overview").json()
    assert body["totals"]["calls"] == DEMO_CALLS
    assert sum(bucket["calls"] for bucket in body["histogram"]) == DEMO_CALLS
    assert body["spread"]["lowest"] <= body["spread"]["median"] <= 100
    assert body["spread"]["below_pass"] == sum(
        1
        for call in api.get("/api/calls", params={"page_size": 100}).json()["items"]
        if call["score"] is not None and call["score"] < 80
    )
    assert sum(day["calls"] for day in body["daily"]) == DEMO_CALLS
    assert sum(agent["calls"] for agent in body["agents"]) == DEMO_CALLS
    assert sum(body["redactions"].values()) >= 1
    assert all(entry["review_state"] == "pending" or entry["critical_failed"] for entry in body["attention"])


def test_calibration_and_rubric_are_served(api: TestClient) -> None:
    report = api.get("/api/calibration").json()
    assert report["calls"] == 12
    assert report["rubric_id"] == "layanan-keuangan-id"
    assert len(report["items"]) == 15
    assert {"kappa", "observed", "matrix", "decision", "band"} <= report["items"][0].keys()
    rubric = api.get("/api/rubric").json()
    assert rubric["version"] == 3
    assert rubric["items"][0]["id"] == "greeting"

from __future__ import annotations

import io
import json
import logging

import pytest

from callqa_shared.logs import (
    MASK,
    REQUEST_ID,
    JsonLineFormatter,
    RedactFilter,
    is_sensitive_key,
    parse_level,
    scrub_text,
    scrub_value,
)
from callqa_shared.version import app_version


@pytest.mark.parametrize(
    "key",
    ["api_key", "apiKey", "Authorization", "customer_name", "agentName", "phone", "nik", "text", "quote", "otp"],
)
def test_sensitive_keys_are_masked(key: str) -> None:
    assert is_sensitive_key(key)
    assert scrub_value("anything", key) == MASK


@pytest.mark.parametrize("key", ["rubric_name", "item_id", "call_id", "duration_s", "stage", "service"])
def test_operational_keys_are_kept(key: str) -> None:
    assert not is_sensitive_key(key)


def test_free_text_loses_numbers_emails_and_tokens() -> None:
    text = "nik 3299990101900001 card 4111-1111-1111-1111 hp 0812 0000 0001 mail rina@example.test Bearer abc.def"
    scrubbed = scrub_text(text)
    for leaked in ("3299990101900001", "4111", "0812", "rina@example.test", "abc.def"):
        assert leaked not in scrubbed


def test_short_numbers_and_durations_survive() -> None:
    assert scrub_text("stage asr took 12.5 s over 42 segments") == "stage asr took 12.5 s over 42 segments"


def test_identifier_fields_keep_their_digits() -> None:
    assert scrub_value("cq_20261014_0001", "call_id") == "cq_20261014_0001"
    assert scrub_value("cq_20261014_0001", "note") == "cq_***_0001"


def test_nested_values_are_scrubbed() -> None:
    assert scrub_value({"text": "halo", "detail": {"phone": "0812"}, "count": 3}) == {
        "text": MASK,
        "detail": {"phone": MASK},
        "count": 3,
    }


def test_json_line_carries_schema_and_request_id() -> None:
    stream = io.StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JsonLineFormatter("api", "test"))
    handler.addFilter(RedactFilter())
    logger = logging.getLogger("callqa.test.logs")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    token = REQUEST_ID.set("req-1")
    try:
        logger.info("scored call", extra={"call_id": "cq_1", "transcript": "selamat pagi"})
    finally:
        REQUEST_ID.reset(token)
        logger.removeHandler(handler)
    line = json.loads(stream.getvalue())
    assert line["service"] == "api"
    assert line["version"] == app_version()
    assert line["request_id"] == "req-1"
    assert line["call_id"] == "cq_1"
    assert line["transcript"] == MASK
    assert {"ts", "level", "env", "logger", "msg"} <= line.keys()


def test_log_level_parsing() -> None:
    assert parse_level(None, "production") == logging.INFO
    assert parse_level("", "development") == logging.DEBUG
    assert parse_level("warn", "production") == logging.WARNING
    with pytest.raises(ValueError, match="LOG_LEVEL"):
        parse_level("loud", "production")

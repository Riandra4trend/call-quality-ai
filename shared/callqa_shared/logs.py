"""One log line schema for every Python service: one JSON object per line on stdout.

Each line carries ``ts``, ``level``, ``service``, ``version``, ``env``, ``logger``, ``msg``, the request id when one
is bound, then every ``extra=`` field. Before a line is written, :class:`RedactFilter` masks whole values under
secret, personal or transcript keys, and scrubs e-mail addresses, bearer tokens, phone numbers and long digit runs
(national ID, card and account numbers) out of free text. Transcript text never belongs in a log line; the
masking is a safety net for mistakes, not a licence.
"""

from __future__ import annotations

import json
import logging
import re
import sys
from contextvars import ContextVar
from datetime import UTC, datetime
from itertools import pairwise
from typing import Any

from .version import app_version

MASK = "***"
REQUEST_ID: ContextVar[str | None] = ContextVar("request_id", default=None)
SECRET_WORDS = frozenset({"password", "passwd", "secret", "token", "authorization", "cookie", "credential", "apikey"})
PERSONAL_WORDS = frozenset({"email", "phone", "msisdn", "nik", "address", "otp", "pan"})
TEXT_WORDS = frozenset({"text", "transcript", "quote", "utterance", "words", "body"})
PERSON_WORDS = frozenset({"customer", "agent", "person", "full", "user", "reviewer", "nasabah"})
NAME_WORD = "name"
ID_WORD = "id"
API_KEY_PAIR = ("api", "key")
LEVELS = {
    "debug": logging.DEBUG,
    "info": logging.INFO,
    "warn": logging.WARNING,
    "warning": logging.WARNING,
    "error": logging.ERROR,
    "critical": logging.CRITICAL,
}
PRODUCTION_ENV = "production"
NOISY_LOGGERS = ("httpx", "httpcore", "uvicorn.access")

_RECORD_ATTRS = frozenset(logging.LogRecord("", logging.INFO, "", 0, "", None, None).__dict__) | {
    "message",
    "asctime",
    "color_message",
}
_KEY_WORDS = re.compile(r"[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_BEARER = re.compile(r"(?i)bearer\s+[\w.~+/=-]+")
_DIGIT_RUN = re.compile(r"(?<!\d)\+?\d(?:[\s.-]?\d){7,}(?!\d)")


def is_sensitive_key(key: object) -> bool:
    """``api_key``, ``Authorization``, ``customer_name``, ``phone``, ``text``: yes. ``rubric_name``, ``item_id``: no."""
    if not isinstance(key, str):
        return False
    words = [word.lower() for word in _KEY_WORDS.findall(key)]
    if any(word in SECRET_WORDS or word in PERSONAL_WORDS or word in TEXT_WORDS for word in words):
        return True
    pairs = list(pairwise(words))
    if API_KEY_PAIR in pairs:
        return True
    return any(first in PERSON_WORDS and second == NAME_WORD for first, second in pairs)


def is_identifier_key(key: object) -> bool:
    """``call_id``, ``requestId``, ``id``: system identifiers, which keep their digits."""
    if not isinstance(key, str):
        return False
    words = [word.lower() for word in _KEY_WORDS.findall(key)]
    return bool(words) and words[-1] == ID_WORD


def scrub_identifier(text: str) -> str:
    text = _BEARER.sub(f"Bearer {MASK}", text)
    return _EMAIL.sub(MASK, text)


def scrub_text(text: str) -> str:
    return _DIGIT_RUN.sub(MASK, scrub_identifier(text))


def scrub_value(value: Any, key: object = None) -> Any:
    if is_sensitive_key(key) and value is not None:
        return MASK
    if value is None or isinstance(value, bool | int | float):
        return value
    if isinstance(value, str):
        return scrub_identifier(value) if is_identifier_key(key) else scrub_text(value)
    if isinstance(value, dict):
        return {k: scrub_value(v, k) for k, v in value.items()}
    if isinstance(value, list | tuple | set | frozenset):
        return [scrub_value(v) for v in value]
    return scrub_text(str(value))


def record_extras(record: logging.LogRecord) -> dict[str, Any]:
    return {k: v for k, v in record.__dict__.items() if k not in _RECORD_ATTRS and not k.startswith("_")}


class RedactFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        try:
            message = record.getMessage()
        except (TypeError, ValueError):
            message = str(record.msg)
        record.msg = scrub_text(message)
        record.args = None
        for key, value in record_extras(record).items():
            record.__dict__[key] = scrub_value(value, key)
        return True


class JsonLineFormatter(logging.Formatter):
    def __init__(self, service: str, env: str) -> None:
        super().__init__()
        self._fields = {"service": service, "version": app_version(), "env": env}

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, tz=UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname.lower(),
            **self._fields,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        request_id = REQUEST_ID.get()
        if request_id:
            payload["request_id"] = request_id
        for key, value in record_extras(record).items():
            payload.setdefault(key, value)
        if record.exc_info:
            payload["exc"] = scrub_text(self.formatException(record.exc_info))
        return json.dumps(payload, default=str, ensure_ascii=False)


def parse_level(value: str | None, env: str) -> int:
    if value is None or not value.strip():
        return logging.INFO if env == PRODUCTION_ENV else logging.DEBUG
    level = LEVELS.get(value.strip().lower())
    if level is None:
        raise ValueError("LOG_LEVEL must be one of debug, info, warn, error or critical")
    return level


def configure_logging(service: str, env: str = "development", level: str | None = None) -> None:
    """Route the root logger to stdout as JSON lines for ``service``; safe to call more than once."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonLineFormatter(service, env))
    handler.addFilter(RedactFilter())
    root = logging.getLogger()
    for existing in list(root.handlers):
        root.removeHandler(existing)
    root.addHandler(handler)
    root.setLevel(parse_level(level, env))
    for noisy in NOISY_LOGGERS:
        logging.getLogger(noisy).setLevel(logging.WARNING)

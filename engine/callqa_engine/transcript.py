"""Transcript types. Raw recogniser output and redacted lines are different types on purpose.

An :class:`AsrSegment` can hold a national ID or a card number exactly as the customer said it, so it lives only
inside the pipeline. Storage, scoring, the LLM judge and the review screen take :class:`TranscriptLine`, which
only redaction produces.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from callqa_shared.speech import Speaker


@dataclass(frozen=True, slots=True)
class Word:
    text: str
    start: float
    end: float


@dataclass(frozen=True, slots=True)
class AsrSegment:
    speaker: Speaker
    start: float
    end: float
    text: str
    confidence: float
    words: tuple[Word, ...] = ()


class PiiKind(StrEnum):
    NIK = "nik"
    CARD = "card"
    PHONE = "phone"
    ACCOUNT = "account"
    OTP = "otp"
    NUMBER = "number"


PLACEHOLDER = {kind: f"[{kind.value.upper()}]" for kind in PiiKind}


@dataclass(frozen=True, slots=True)
class RedactionMark:
    """Where a placeholder sits in a redacted line, so the review screen can draw it as a labelled chip."""

    kind: PiiKind
    start: int
    end: int
    checksum: bool | None = None


@dataclass(frozen=True, slots=True)
class TranscriptLine:
    id: str
    speaker: Speaker
    start: float
    end: float
    text: str
    confidence: float
    redactions: tuple[RedactionMark, ...] = ()

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)

    def moment_of(self, char_offset: int) -> float:
        """Approximate time of a character, spreading the line's duration evenly over its text."""
        if not self.text:
            return self.start
        share = min(max(char_offset / len(self.text), 0.0), 1.0)
        return round(self.start + share * self.duration, 3)


@dataclass(frozen=True, slots=True)
class RedactedSpan:
    """A stretch of audio that carried personal data and is replaced with a tone. It never holds the value."""

    kind: PiiKind
    line_id: str
    start: float
    end: float

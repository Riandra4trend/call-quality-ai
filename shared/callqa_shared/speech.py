"""Speakers and time spans: the vocabulary every stage of the pipeline shares.

Times are seconds from the start of the recording. A stereo contact-centre recording keeps the agent and the
customer on separate channels, so the channel gives the speaker; a mono recording cannot, so its speech is
``Speaker.UNKNOWN`` and carries a lower confidence.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class Speaker(StrEnum):
    AGENT = "agent"
    CUSTOMER = "customer"
    UNKNOWN = "unknown"


class ChannelLayout(StrEnum):
    STEREO = "stereo"
    DUPLICATED_MONO = "duplicated_mono"
    MONO = "mono"


STEREO_CONFIDENCE = 0.95
MONO_CONFIDENCE = 0.6


@dataclass(frozen=True, slots=True)
class TimeSpan:
    start: float
    end: float

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)

    def overlap(self, other: TimeSpan) -> float:
        return max(0.0, min(self.end, other.end) - max(self.start, other.start))

    def contains(self, moment: float) -> bool:
        return self.start <= moment <= self.end


@dataclass(frozen=True, slots=True)
class SpeechRegion:
    """A stretch of speech found by voice activity detection, before any redaction touched the audio."""

    start: float
    end: float
    speaker: Speaker
    confidence: float

    @property
    def span(self) -> TimeSpan:
        return TimeSpan(self.start, self.end)

    @property
    def duration(self) -> float:
        return max(0.0, self.end - self.start)


def merge_spans(spans: list[TimeSpan], gap: float = 0.0) -> list[TimeSpan]:
    """Sorted, non-overlapping spans; spans closer than ``gap`` seconds are joined."""
    merged: list[TimeSpan] = []
    for span in sorted(spans, key=lambda item: item.start):
        if merged and span.start <= merged[-1].end + gap:
            last = merged[-1]
            merged[-1] = TimeSpan(last.start, max(last.end, span.end))
        else:
            merged.append(span)
    return merged

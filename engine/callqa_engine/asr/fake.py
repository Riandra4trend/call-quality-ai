"""A deterministic recogniser for tests and the demo, fed by a fixture transcript.

It behaves like a real recogniser in the ways the pipeline depends on: it only hears audio inside the speech
regions it is given (an utterance less than half covered by them is lost, as it would be if voice activity
detection missed it), it knows nothing about speakers on a mono file, and it returns word timestamps.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

from callqa_shared.speech import Speaker, SpeechRegion, TimeSpan

from ..transcript import AsrSegment, Word
from .fixture import FixtureTranscript, FixtureUtterance

FAKE_ENGINE = "fixture-fake"
HEARD_SHARE = 0.5


class FixtureAsr:
    def __init__(self, transcript: FixtureTranscript) -> None:
        self._transcript = transcript

    @property
    def name(self) -> str:
        return FAKE_ENGINE

    def _heard(self, utterance: FixtureUtterance, speaker: Speaker, regions: Sequence[SpeechRegion]) -> bool:
        if speaker is not Speaker.UNKNOWN and utterance.speaker is not speaker:
            return False
        span = TimeSpan(utterance.start, utterance.end)
        covered = sum(span.overlap(region.span) for region in regions)
        return covered >= HEARD_SHARE * span.duration

    def transcribe(
        self,
        audio: NDArray[np.float32],
        sample_rate: int,
        regions: Sequence[SpeechRegion],
        speaker: Speaker,
    ) -> list[AsrSegment]:
        del audio, sample_rate
        return [
            AsrSegment(
                speaker=speaker,
                start=utterance.start,
                end=utterance.end,
                text=utterance.text,
                confidence=utterance.confidence,
                words=tuple(Word(word.text, word.start, word.end) for word in utterance.words),
            )
            for utterance in self._transcript.utterances
            if self._heard(utterance, speaker, regions)
        ]

"""The recogniser port. The pipeline hands it one channel's audio and the speech regions found on that channel.

Transcribing only voice-activity regions matters for Whisper-family models, which can produce fluent text over
silence, hold music or line noise; an invented ``terima kasih`` could otherwise pass a closing check.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from callqa_shared.speech import Speaker, SpeechRegion

from ..transcript import AsrSegment

LANGUAGE_ID = "id"


class AsrEngine(Protocol):
    @property
    def name(self) -> str: ...

    def transcribe(
        self,
        audio: NDArray[np.float32],
        sample_rate: int,
        regions: Sequence[SpeechRegion],
        speaker: Speaker,
    ) -> list[AsrSegment]: ...

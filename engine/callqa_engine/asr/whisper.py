"""faster-whisper (CTranslate2) behind the recogniser port, pinned to Indonesian and run on the CPU.

Each channel is resampled to 16 kHz and only its voice-activity regions are transcribed, grouped into chunks of
at most ``MAX_CHUNK_S`` so short turns get enough context. Conditioning on previous text is off, so one
misrecognised chunk cannot steer the next. A segment the model itself marks as probably not speech, with a low
log probability, is dropped rather than trusted. A segment where the model looped on one word or phrase keeps
the first occurrence only and gets a low confidence (see :mod:`.loops`).

faster-whisper is an optional dependency (``uv sync --extra asr``) imported only when a model is first used.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol

import numpy as np
from numpy.typing import NDArray

from callqa_ingest.resample import WHISPER_RATE, resample
from callqa_shared.speech import Speaker, SpeechRegion

from ..transcript import AsrSegment, Word
from .base import LANGUAGE_ID
from .loops import LOOP_CONFIDENCE, collapse_loops

MAX_CHUNK_S = 25.0
MAX_JOIN_GAP_S = 1.0
NO_SPEECH_PROBABILITY = 0.6
LOW_LOG_PROBABILITY = -1.0
ENGINE_PREFIX = "faster-whisper"


class WhisperModelLike(Protocol):
    def transcribe(self, audio: NDArray[np.float32], **options: Any) -> tuple[Iterable[Any], Any]: ...


@dataclass(frozen=True, slots=True)
class Chunk:
    start: float
    end: float


def chunk_regions(regions: Sequence[SpeechRegion]) -> list[Chunk]:
    chunks: list[Chunk] = []
    for region in sorted(regions, key=lambda item: item.start):
        if chunks and region.start - chunks[-1].end <= MAX_JOIN_GAP_S and region.end - chunks[-1].start <= MAX_CHUNK_S:
            chunks[-1] = Chunk(chunks[-1].start, max(chunks[-1].end, region.end))
        else:
            chunks.append(Chunk(region.start, region.end))
    return chunks


def _confidence(average_log_probability: float) -> float:
    return round(min(max(math.exp(average_log_probability), 0.0), 1.0), 3)


class FasterWhisperAsr:
    def __init__(
        self,
        model_path: Path,
        compute_type: str = "int8",
        beam_size: int = 1,
        cpu_threads: int = 2,
        model: WhisperModelLike | None = None,
    ) -> None:
        self._path = model_path
        self._compute_type = compute_type
        self._beam_size = beam_size
        self._cpu_threads = cpu_threads
        self._model = model

    @property
    def name(self) -> str:
        return f"{ENGINE_PREFIX}:{self._path.name}"

    def _loaded(self) -> WhisperModelLike:
        if self._model is None:
            from faster_whisper import WhisperModel

            self._model = WhisperModel(
                str(self._path), device="cpu", compute_type=self._compute_type, cpu_threads=self._cpu_threads
            )
        return self._model

    def _segments(self, piece: NDArray[np.float32], offset: float, speaker: Speaker) -> list[AsrSegment]:
        found, _info = self._loaded().transcribe(
            piece,
            language=LANGUAGE_ID,
            beam_size=self._beam_size,
            temperature=0.0,
            word_timestamps=True,
            condition_on_previous_text=False,
            vad_filter=False,
        )
        segments: list[AsrSegment] = []
        for segment in found:
            text = str(segment.text).strip()
            unlikely = segment.no_speech_prob > NO_SPEECH_PROBABILITY and segment.avg_logprob < LOW_LOG_PROBABILITY
            if not text or unlikely:
                continue
            words, looped = collapse_loops(
                [
                    Word(str(word.word).strip(), round(offset + word.start, 3), round(offset + word.end, 3))
                    for word in (segment.words or [])
                ]
            )
            confidence = _confidence(segment.avg_logprob)
            if looped:
                text = " ".join(word.text for word in words)
                confidence = min(confidence, LOOP_CONFIDENCE)
            segments.append(
                AsrSegment(
                    speaker, round(offset + segment.start, 3), round(offset + segment.end, 3), text, confidence, words
                )
            )
        return segments

    def transcribe(
        self,
        audio: NDArray[np.float32],
        sample_rate: int,
        regions: Sequence[SpeechRegion],
        speaker: Speaker,
    ) -> list[AsrSegment]:
        audio16 = resample(audio, sample_rate, WHISPER_RATE)
        segments: list[AsrSegment] = []
        for chunk in chunk_regions(regions):
            piece = audio16[round(chunk.start * WHISPER_RATE) : round(chunk.end * WHISPER_RATE)]
            if piece.size:
                segments.extend(self._segments(np.ascontiguousarray(piece), chunk.start, speaker))
        return segments

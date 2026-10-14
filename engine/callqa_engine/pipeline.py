"""One recording through every stage: layout, speech, recognition, redaction, audio masking, scoring.

Redaction happens before anything leaves this function. The raw recogniser segments are local to
:meth:`Pipeline.process`; what it returns, and therefore everything storage can write, holds only redacted lines,
the masked audio, the time spans that were masked (never their values) and measures. Speech regions are measured
on the original audio, so talk time and silences are not distorted by the masking tone.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from datetime import datetime

from callqa_ingest.audio import AudioClip
from callqa_ingest.channels import ChannelMap, LayoutDecision, detect_layout, mixdown, split_channels
from callqa_ingest.peaks import DEFAULT_BUCKETS, peak_envelope
from callqa_ingest.tone import mask_with_tone
from callqa_ingest.vad import VadConfig, detect_speech, detect_two_party_speech
from callqa_shared.speech import ChannelLayout, Speaker, SpeechRegion, TimeSpan

from .asr.base import AsrEngine
from .metrics import ConversationMetrics, conversation_metrics
from .redaction.redact import redact
from .rubric.context import CallContext
from .rubric.engine import RubricEngine
from .rubric.results import Scorecard
from .sentiment import Trajectory, load_lexicon, trajectory
from .transcript import AsrSegment, RedactedSpan, TranscriptLine

log = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class CallMeta:
    call_id: str
    reference: str
    call_type: str
    direction: str
    agent_id: str
    agent_name: str
    team: str
    started_at: datetime
    channel_map: ChannelMap = field(default_factory=ChannelMap)


@dataclass(frozen=True, slots=True)
class ProcessedCall:
    meta: CallMeta
    layout: LayoutDecision
    duration: float
    lines: tuple[TranscriptLine, ...]
    regions: tuple[SpeechRegion, ...]
    redacted_spans: tuple[RedactedSpan, ...]
    audio: AudioClip
    peaks: dict[Speaker, list[float]]
    scorecard: Scorecard
    metrics: ConversationMetrics
    sentiment: Trajectory | None
    asr_engine: str
    judge_engine: str | None
    stage_seconds: dict[str, float]


class Pipeline:
    def __init__(
        self,
        asr: AsrEngine,
        engine: RubricEngine,
        vad: VadConfig | None = None,
        peak_buckets: int = DEFAULT_BUCKETS,
    ) -> None:
        self._asr = asr
        self._engine = engine
        self._vad = vad or VadConfig()
        self._buckets = peak_buckets

    @property
    def engine(self) -> RubricEngine:
        return self._engine

    def _recognise(
        self, clip: AudioClip, layout: LayoutDecision, mapping: ChannelMap
    ) -> tuple[list[SpeechRegion], list[AsrSegment]]:
        rate = clip.sample_rate
        if layout.layout is ChannelLayout.STEREO:
            channels = split_channels(clip, mapping)
            found = detect_two_party_speech(channels, rate, layout.confidence, self._vad)
            segments = [
                segment
                for speaker in (Speaker.AGENT, Speaker.CUSTOMER)
                for segment in self._asr.transcribe(channels[speaker], rate, found[speaker], speaker)
            ]
            return found[Speaker.AGENT] + found[Speaker.CUSTOMER], segments
        mono = mixdown(clip)
        regions = detect_speech(mono, rate, Speaker.UNKNOWN, layout.confidence, self._vad)
        return regions, self._asr.transcribe(mono, rate, regions, Speaker.UNKNOWN)

    def _peaks(self, audio: AudioClip, layout: LayoutDecision, mapping: ChannelMap) -> dict[Speaker, list[float]]:
        if layout.layout is ChannelLayout.STEREO:
            return {
                Speaker.AGENT: peak_envelope(audio.channel(mapping.agent_channel), self._buckets),
                Speaker.CUSTOMER: peak_envelope(audio.channel(mapping.customer_channel), self._buckets),
            }
        return {Speaker.UNKNOWN: peak_envelope(mixdown(audio), self._buckets)}

    def process(self, clip: AudioClip, meta: CallMeta) -> ProcessedCall:
        timer = time.perf_counter()
        stages: dict[str, float] = {}

        def lap(stage: str) -> None:
            nonlocal timer
            now = time.perf_counter()
            stages[stage] = round(now - timer, 4)
            timer = now

        layout = detect_layout(clip, meta.channel_map)
        regions, segments = self._recognise(clip, layout, meta.channel_map)
        lap("speech_and_asr")
        redaction = redact(segments)
        del segments
        audio = mask_with_tone(clip, [TimeSpan(span.start, span.end) for span in redaction.spans])
        lap("redaction")
        context = CallContext.build(
            redaction.lines, tuple(regions), clip.duration, layout.layout, layout.confidence, meta.call_type
        )
        scorecard = self._engine.score(context)
        metrics = conversation_metrics(redaction.lines, regions, clip.duration, layout.layout)
        stereo = layout.layout is ChannelLayout.STEREO
        sentiment = trajectory(redaction.lines, Speaker.CUSTOMER, load_lexicon()) if stereo else None
        lap("scoring")
        peaks = self._peaks(audio, layout, meta.channel_map)
        log.info(
            "call processed",
            extra={
                "call_id": meta.call_id,
                "layout": layout.layout.value,
                "lines": len(redaction.lines),
                "redacted_spans": len(redaction.spans),
                "score": scorecard.score,
                "stage_seconds": stages,
            },
        )
        return ProcessedCall(
            meta,
            layout,
            round(clip.duration, 3),
            redaction.lines,
            tuple(regions),
            redaction.spans,
            audio,
            peaks,
            scorecard,
            metrics,
            sentiment,
            self._asr.name,
            self._engine.judge_name,
            stages,
        )

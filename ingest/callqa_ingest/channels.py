"""Channel layout detection and the stereo split that gives speaker separation without a diarisation model.

Contact-centre recorders usually keep the agent leg and the customer leg on separate channels. Some write the
same mix to both channels instead, which looks like stereo but carries no speaker information, so the layout is
measured rather than trusted: two channels that correlate almost perfectly are treated as mono.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from callqa_shared.speech import MONO_CONFIDENCE, STEREO_CONFIDENCE, ChannelLayout, Speaker

from .audio import AudioClip, Samples, rms_dbfs
from .errors import UnsupportedAudioError

DUPLICATE_CORRELATION = 0.98
SILENT_CHANNEL_DBFS = -60.0
SILENT_CHANNEL_CONFIDENCE = 0.7
MAX_CHANNELS = 2


class LayoutNote:
    SILENT_AGENT_CHANNEL = "silent_agent_channel"
    SILENT_CUSTOMER_CHANNEL = "silent_customer_channel"
    DUPLICATED_CHANNELS = "duplicated_channels"


@dataclass(frozen=True, slots=True)
class ChannelMap:
    """Which channel carries the agent. Recorders differ, so it is configured per recorder, not assumed."""

    agent_channel: int = 0

    @property
    def customer_channel(self) -> int:
        return 1 - self.agent_channel


@dataclass(frozen=True, slots=True)
class LayoutDecision:
    layout: ChannelLayout
    confidence: float
    correlation: float | None = None
    notes: tuple[str, ...] = field(default_factory=tuple)


def channel_correlation(left: Samples, right: Samples) -> float:
    left64 = left.astype(np.float64) - float(np.mean(left))
    right64 = right.astype(np.float64) - float(np.mean(right))
    denominator = float(np.sqrt(np.sum(left64 * left64) * np.sum(right64 * right64)))
    if denominator == 0.0:
        return 1.0 if np.array_equal(left, right) else 0.0
    return float(np.sum(left64 * right64) / denominator)


def detect_layout(clip: AudioClip, channel_map: ChannelMap | None = None) -> LayoutDecision:
    if clip.channels > MAX_CHANNELS:
        raise UnsupportedAudioError(f"{clip.channels} channels")
    if clip.channels == 1:
        return LayoutDecision(ChannelLayout.MONO, MONO_CONFIDENCE)
    mapping = channel_map or ChannelMap()
    correlation = channel_correlation(clip.channel(0), clip.channel(1))
    if correlation >= DUPLICATE_CORRELATION:
        return LayoutDecision(
            ChannelLayout.DUPLICATED_MONO, MONO_CONFIDENCE, correlation, (LayoutNote.DUPLICATED_CHANNELS,)
        )
    notes: list[str] = []
    if rms_dbfs(clip.channel(mapping.agent_channel)) < SILENT_CHANNEL_DBFS:
        notes.append(LayoutNote.SILENT_AGENT_CHANNEL)
    if rms_dbfs(clip.channel(mapping.customer_channel)) < SILENT_CHANNEL_DBFS:
        notes.append(LayoutNote.SILENT_CUSTOMER_CHANNEL)
    confidence = SILENT_CHANNEL_CONFIDENCE if notes else STEREO_CONFIDENCE
    return LayoutDecision(ChannelLayout.STEREO, confidence, correlation, tuple(notes))


def split_channels(clip: AudioClip, channel_map: ChannelMap | None = None) -> dict[Speaker, Samples]:
    if clip.channels != MAX_CHANNELS:
        raise UnsupportedAudioError(f"{clip.channels} channels")
    mapping = channel_map or ChannelMap()
    return {
        Speaker.AGENT: clip.channel(mapping.agent_channel),
        Speaker.CUSTOMER: clip.channel(mapping.customer_channel),
    }


def mixdown(clip: AudioClip) -> Samples:
    return np.mean(clip.samples, axis=0, dtype=np.float32)

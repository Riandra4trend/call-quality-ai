"""Energy-based voice activity detection with an adaptive noise floor, hysteresis and bleed suppression.

Each channel is cut into 20 ms frames every 10 ms and measured in dBFS. The noise floor is a low percentile of the
channel's own frame levels, so a noisy line and a clean one both work without tuning. Speech starts when a frame
rises ``onset_db`` above the floor and continues until it falls below ``offset_db`` above the floor (hysteresis
stops a level near one threshold from flickering). Short pauses inside an utterance are bridged, blips shorter
than ``min_speech_s`` are dropped, and regions are padded.

On a stereo recording a headset or echo path often leaks the other speaker onto a channel at a much lower level.
A frame that is ``bleed_margin_db`` quieter than the other channel while the other channel is speaking is treated
as bleed, not speech, so the agent's words are not attributed to the customer as well.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from numpy.typing import NDArray

from callqa_shared.speech import Speaker, SpeechRegion

from .audio import Samples

Levels = NDArray[np.float64]
Mask = NDArray[np.bool_]
SILENCE_DBFS = -100.0


@dataclass(frozen=True, slots=True)
class VadConfig:
    frame_s: float = 0.02
    hop_s: float = 0.01
    onset_db: float = 12.0
    offset_db: float = 7.0
    min_speech_dbfs: float = -50.0
    min_floor_dbfs: float = -80.0
    floor_percentile: float = 10.0
    min_speech_s: float = 0.2
    min_silence_s: float = 0.3
    pad_s: float = 0.05
    bleed_margin_db: float = 20.0


def frame_levels(samples: Samples, sample_rate: int, config: VadConfig) -> Levels:
    frame = max(1, round(config.frame_s * sample_rate))
    hop = max(1, round(config.hop_s * sample_rate))
    if samples.shape[0] < frame:
        samples = np.pad(samples, (0, frame - samples.shape[0]))
    windows = sliding_window_view(samples.astype(np.float64), frame)[::hop]
    rms = np.sqrt(np.mean(np.square(windows), axis=1))
    return 20.0 * np.log10(np.maximum(rms, 10 ** (SILENCE_DBFS / 20)))


def thresholds(levels: Levels, config: VadConfig) -> tuple[float, float]:
    floor = max(float(np.percentile(levels, config.floor_percentile)), config.min_floor_dbfs)
    onset = max(floor + config.onset_db, config.min_speech_dbfs)
    offset = max(floor + config.offset_db, config.min_speech_dbfs - (config.onset_db - config.offset_db))
    return onset, offset


def hysteresis(levels: Levels, onset: float, offset: float, blocked: Mask) -> Mask:
    speech = np.zeros(levels.shape[0], dtype=bool)
    active = False
    for index, level in enumerate(levels):
        if blocked[index]:
            active = False
        elif active:
            active = level >= offset
        else:
            active = level >= onset
        speech[index] = active
    return speech


def bleed_frames(levels: Levels, other: Levels, other_onset: float, config: VadConfig) -> Mask:
    count = min(levels.shape[0], other.shape[0])
    blocked = np.zeros(levels.shape[0], dtype=bool)
    other_part = other[:count]
    blocked[:count] = (other_part >= other_onset) & (other_part - levels[:count] >= config.bleed_margin_db)
    return blocked


def _runs(mask: Mask) -> list[tuple[int, int]]:
    padded = np.concatenate(([False], mask, [False])).astype(np.int8)
    edges = np.flatnonzero(np.diff(padded))
    return [(int(start), int(end)) for start, end in zip(edges[::2], edges[1::2], strict=True)]


def regions_from_mask(
    mask: Mask, duration: float, speaker: Speaker, confidence: float, config: VadConfig
) -> list[SpeechRegion]:
    spans: list[tuple[float, float]] = []
    for start, end in _runs(mask):
        begin, finish = start * config.hop_s, (end - 1) * config.hop_s + config.frame_s
        if spans and begin - spans[-1][1] < config.min_silence_s:
            spans[-1] = (spans[-1][0], finish)
        else:
            spans.append((begin, finish))
    padded: list[tuple[float, float]] = []
    for begin, finish in spans:
        if finish - begin < config.min_speech_s:
            continue
        low, high = max(0.0, begin - config.pad_s), min(duration, finish + config.pad_s)
        if padded and low <= padded[-1][1]:
            padded[-1] = (padded[-1][0], high)
        else:
            padded.append((low, high))
    return [SpeechRegion(round(b, 3), round(f, 3), speaker, confidence) for b, f in padded]


def detect_speech(
    samples: Samples,
    sample_rate: int,
    speaker: Speaker,
    confidence: float,
    config: VadConfig | None = None,
) -> list[SpeechRegion]:
    settings = config or VadConfig()
    levels = frame_levels(samples, sample_rate, settings)
    onset, offset = thresholds(levels, settings)
    mask = hysteresis(levels, onset, offset, np.zeros(levels.shape[0], dtype=bool))
    return regions_from_mask(mask, samples.shape[0] / sample_rate, speaker, confidence, settings)


def detect_two_party_speech(
    channels: dict[Speaker, Samples], sample_rate: int, confidence: float, config: VadConfig | None = None
) -> dict[Speaker, list[SpeechRegion]]:
    """VAD on the agent and customer channels together, so bleed from one leg is not counted on the other."""
    settings = config or VadConfig()
    agent, customer = channels[Speaker.AGENT], channels[Speaker.CUSTOMER]
    levels = {Speaker.AGENT: frame_levels(agent, sample_rate, settings)}
    levels[Speaker.CUSTOMER] = frame_levels(customer, sample_rate, settings)
    limits = {speaker: thresholds(values, settings) for speaker, values in levels.items()}
    others = {Speaker.AGENT: Speaker.CUSTOMER, Speaker.CUSTOMER: Speaker.AGENT}
    regions: dict[Speaker, list[SpeechRegion]] = {}
    for speaker, other in others.items():
        blocked = bleed_frames(levels[speaker], levels[other], limits[other][0], settings)
        mask = hysteresis(levels[speaker], *limits[speaker], blocked)
        duration = channels[speaker].shape[0] / sample_rate
        regions[speaker] = regions_from_mask(mask, duration, speaker, confidence, settings)
    return regions

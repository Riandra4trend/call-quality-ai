"""Builders for engine tests: timed lines, raw segments with even word timings, call contexts and rubrics."""

from __future__ import annotations

from pathlib import Path

from callqa_engine.rubric.context import CallContext
from callqa_engine.rubric.loader import load_rubric, parse_rubric
from callqa_engine.rubric.schema import Rubric
from callqa_engine.transcript import AsrSegment, TranscriptLine, Word
from callqa_shared.speech import STEREO_CONFIDENCE, ChannelLayout, Speaker, SpeechRegion

ROOT = Path(__file__).resolve().parents[2]
RUBRIC_PATH = ROOT / "rubrics" / "financial-services-id.yaml"
AGENT, CUSTOMER, UNKNOWN = Speaker.AGENT, Speaker.CUSTOMER, Speaker.UNKNOWN


def line(index: int, speaker: Speaker, start: float, end: float, text: str) -> TranscriptLine:
    return TranscriptLine(f"L{index:03d}", speaker, start, end, text, 0.9)


def segment(speaker: Speaker, start: float, end: float, text: str, with_words: bool = True) -> AsrSegment:
    tokens = text.split()
    step = (end - start) / max(len(tokens), 1)
    words = tuple(
        Word(token, round(start + position * step, 3), round(start + (position + 1) * step, 3))
        for position, token in enumerate(tokens)
    )
    return AsrSegment(speaker, start, end, text, 0.9, words if with_words else ())


def regions_of(lines: list[TranscriptLine]) -> tuple[SpeechRegion, ...]:
    return tuple(SpeechRegion(item.start, item.end, item.speaker, STEREO_CONFIDENCE) for item in lines)


def context(
    lines: list[TranscriptLine],
    call_type: str = "card_billing",
    layout: ChannelLayout = ChannelLayout.STEREO,
    duration: float | None = None,
    regions: tuple[SpeechRegion, ...] | None = None,
) -> CallContext:
    total = duration if duration is not None else max((item.end for item in lines), default=0.0) + 1.0
    confidence = STEREO_CONFIDENCE if layout is ChannelLayout.STEREO else 0.6
    found = regions if regions is not None else regions_of(lines)
    return CallContext.build(tuple(lines), found, total, layout, confidence, call_type)


def demo_rubric() -> Rubric:
    return load_rubric(RUBRIC_PATH)


def rubric(items_yaml: str, synonyms_yaml: str = "") -> Rubric:
    header = "id: test-rubric\nversion: 1\nname: Test rubric\npass_score: 80\n"
    return parse_rubric(f"{header}{synonyms_yaml}items:\n{items_yaml}", "test")

"""Conversation measures: talk time and share, silences, overlap and interruptions.

Talk time and silences come from the voice-activity regions measured before redaction, so the tone that replaces
a spoken number cannot turn silence into speech. Interruptions come from the recognised lines, because telling an
interruption from a backchannel (``iya``, ``oke``, ``hmm`` while the other person keeps talking) needs the words.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import pairwise

from callqa_shared.speech import ChannelLayout, Speaker, SpeechRegion, TimeSpan, merge_spans

from .text.normalise import tokenize
from .transcript import TranscriptLine

DEFAULT_MIN_OVERLAP_S = 0.6
DEFAULT_BACKCHANNELS = frozenset({"iya", "ya", "oke", "baik", "hmm", "mm", "betul", "benar", "siap", "oh", "sip"})
MIN_START_LAG_S = 0.3
BACKCHANNEL_MAX_WORDS = 3
OTHER = {Speaker.AGENT: Speaker.CUSTOMER, Speaker.CUSTOMER: Speaker.AGENT}


@dataclass(frozen=True, slots=True)
class Interruption:
    by: Speaker
    line_id: str
    over_line_id: str
    start: float
    overlap: float


@dataclass(frozen=True, slots=True)
class ConversationMetrics:
    duration: float
    agent_talk_s: float | None
    customer_talk_s: float | None
    agent_share: float | None
    silence_s: float
    longest_silence_s: float
    overlap_s: float | None
    interruptions_by_agent: int | None
    interruptions_by_customer: int | None


def _spans(regions: Iterable[SpeechRegion]) -> list[TimeSpan]:
    return [region.span for region in regions]


def talk_time(regions: Sequence[SpeechRegion], speaker: Speaker) -> float:
    spans = merge_spans(_spans(region for region in regions if region.speaker is speaker))
    return round(sum(span.duration for span in spans), 3)


def agent_share(regions: Sequence[SpeechRegion]) -> float | None:
    agent, customer = talk_time(regions, Speaker.AGENT), talk_time(regions, Speaker.CUSTOMER)
    total = agent + customer
    return round(agent / total, 3) if total > 0 else None


def silences(regions: Sequence[SpeechRegion]) -> list[TimeSpan]:
    """Gaps where nobody speaks, between the first and the last speech of the call."""
    union = merge_spans(_spans(regions))
    return [TimeSpan(before.end, after.start) for before, after in pairwise(union)]


def overlap_time(regions: Sequence[SpeechRegion]) -> float:
    agent = merge_spans(_spans(region for region in regions if region.speaker is Speaker.AGENT))
    customer = merge_spans(_spans(region for region in regions if region.speaker is Speaker.CUSTOMER))
    return round(sum(a.overlap(c) for a in agent for c in customer), 3)


def is_backchannel(line: TranscriptLine, backchannels: frozenset[str]) -> bool:
    words = [token.text for token in tokenize(line.text)]
    return 0 < len(words) <= BACKCHANNEL_MAX_WORDS and all(word in backchannels for word in words)


def find_interruptions(
    lines: Sequence[TranscriptLine],
    by: Speaker,
    min_overlap: float = DEFAULT_MIN_OVERLAP_S,
    backchannels: frozenset[str] = DEFAULT_BACKCHANNELS,
) -> list[Interruption]:
    """Lines of ``by`` that start while the other speaker is talking and overlap them, backchannels excluded."""
    others = [line for line in lines if line.speaker is OTHER[by]]
    found: list[Interruption] = []
    for line in lines:
        if line.speaker is not by or is_backchannel(line, backchannels):
            continue
        for other in others:
            overlap = min(line.end, other.end) - line.start
            if other.start + MIN_START_LAG_S <= line.start < other.end and overlap >= min_overlap:
                found.append(Interruption(by, line.id, other.id, line.start, round(overlap, 3)))
                break
    return found


def conversation_metrics(
    lines: Sequence[TranscriptLine],
    regions: Sequence[SpeechRegion],
    duration: float,
    layout: ChannelLayout,
) -> ConversationMetrics:
    gaps = silences(regions)
    two_party = layout is ChannelLayout.STEREO
    return ConversationMetrics(
        duration=round(duration, 3),
        agent_talk_s=talk_time(regions, Speaker.AGENT) if two_party else None,
        customer_talk_s=talk_time(regions, Speaker.CUSTOMER) if two_party else None,
        agent_share=agent_share(regions) if two_party else None,
        silence_s=round(sum(gap.duration for gap in gaps), 3),
        longest_silence_s=round(max((gap.duration for gap in gaps), default=0.0), 3),
        overlap_s=overlap_time(regions) if two_party else None,
        interruptions_by_agent=len(find_interruptions(lines, Speaker.AGENT)) if two_party else None,
        interruptions_by_customer=len(find_interruptions(lines, Speaker.CUSTOMER)) if two_party else None,
    )

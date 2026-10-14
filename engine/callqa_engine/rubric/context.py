"""What a rule sees of a call: redacted lines, speech regions measured before redaction, and the layout."""

from __future__ import annotations

from dataclasses import dataclass, field

from callqa_shared.speech import ChannelLayout, Speaker, SpeechRegion

from ..text.normalise import Token, tokenize
from ..transcript import TranscriptLine
from .results import Evidence, EvidenceNote, ItemResult, ItemStatus, Reason
from .schema import AnyItem, Scope


@dataclass(frozen=True, slots=True)
class CallContext:
    lines: tuple[TranscriptLine, ...]
    regions: tuple[SpeechRegion, ...]
    duration: float
    layout: ChannelLayout
    layout_confidence: float
    call_type: str
    tokens: dict[str, list[Token]] = field(default_factory=dict)

    @classmethod
    def build(
        cls,
        lines: tuple[TranscriptLine, ...],
        regions: tuple[SpeechRegion, ...],
        duration: float,
        layout: ChannelLayout,
        layout_confidence: float,
        call_type: str,
    ) -> CallContext:
        tokens = {line.id: tokenize(line.text) for line in lines}
        return cls(lines, regions, duration, layout, layout_confidence, call_type, tokens)

    @property
    def speakers_known(self) -> bool:
        return self.layout is ChannelLayout.STEREO

    def scoped(self, scope: Scope) -> list[TranscriptLine]:
        """Lines of the speaker an item is about; on a mono recording every line, since nobody is known."""
        if scope is Scope.ANY or not self.speakers_known:
            return list(self.lines)
        return [line for line in self.lines if line.speaker is Speaker(scope.value)]


def line_evidence(line: TranscriptLine, note: EvidenceNote, highlight: tuple[int, int] | None = None) -> Evidence:
    return Evidence(line.start, line.end, note, line.id, line.speaker, line.text, highlight)


def result(
    item: AnyItem,
    status: ItemStatus,
    reason: Reason,
    evidence: tuple[Evidence, ...] = (),
    measured: dict[str, float] | None = None,
    confidence: float = 1.0,
    problems: tuple[str, ...] = (),
) -> ItemResult:
    return ItemResult(
        item.id,
        item.title,
        item.category,
        item.type,
        item.weight,
        item.critical,
        status,
        reason,
        evidence,
        measured or {},
        confidence,
        problems,
    )

"""Transcript redaction: raw segments in, numbered redacted lines and the audio spans to mask out.

A number read across two segments of the same speaker (``empat satu satu satu`` then, after a pause, ``satu satu
satu satu``) is joined before it is labelled, so the label sees the whole number. Each piece is replaced with a
typed placeholder such as ``[NIK]``, and its time span comes from the recogniser's word timestamps, padded because
word timestamps are approximate; a segment without word timestamps falls back to its characters spread evenly
over its duration, with a wider pad.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

from callqa_shared.speech import Speaker

from ..transcript import PLACEHOLDER, AsrSegment, PiiKind, RedactedSpan, RedactionMark, TranscriptLine
from .classify import classify, nearest_context
from .spoken import DigitRun, Piece, digit_runs
from .timing import piece_span

JOIN_GAP_S = 2.0
CONTEXT_WORDS = 8
PREVIOUS_LINE_WORDS = 12
LINE_ID_WIDTH = 3


@dataclass(slots=True)
class _Group:
    speaker: Speaker
    context: list[str]
    parts: list[tuple[int, DigitRun]] = field(default_factory=list)

    @property
    def digits(self) -> str:
        return "".join(run.digits for _, run in self.parts)


@dataclass(frozen=True, slots=True)
class Finding:
    kind: PiiKind
    checksum: bool | None
    parts: tuple[tuple[int, int, int], ...]


@dataclass(frozen=True, slots=True)
class RedactionResult:
    lines: tuple[TranscriptLine, ...]
    spans: tuple[RedactedSpan, ...]

    def count(self, kind: PiiKind) -> int:
        return sum(1 for line in self.lines for mark in line.redactions if mark.kind is kind)


def line_id(index: int) -> str:
    return f"L{index + 1:0{LINE_ID_WIDTH}d}"


def _ends_segment(run: DigitRun, words: list[Piece]) -> bool:
    return run.last_piece == len(words) - 1


def find_pii(segments: Sequence[AsrSegment]) -> list[Finding]:
    """Labelled digit runs; ``parts`` are (segment index, first character, end character) in the raw text."""
    groups: list[_Group] = []
    open_groups: dict[Speaker, tuple[_Group, int]] = {}
    previous_words: list[str] = []
    for index, segment in enumerate(segments):
        words, runs = digit_runs(segment.text)
        runs = [run for run in runs if not run.amount]
        continuing = open_groups.pop(segment.speaker, None)
        for position, run in enumerate(runs):
            joins = (
                continuing is not None
                and position == 0
                and run.first_piece == 0
                and segment.start - segments[continuing[1]].end <= JOIN_GAP_S
            )
            if joins and continuing is not None:
                group = continuing[0]
            else:
                before = [piece.text for piece in words[max(0, run.first_piece - CONTEXT_WORDS) : run.first_piece]]
                group = _Group(segment.speaker, previous_words[-PREVIOUS_LINE_WORDS:] + before)
                groups.append(group)
            group.parts.append((index, run))
            if position == len(runs) - 1 and _ends_segment(run, words):
                open_groups[segment.speaker] = (group, index)
        previous_words = [piece.text for piece in words]
    findings: list[Finding] = []
    for group in groups:
        kind, checksum = classify(group.digits, nearest_context(group.context))
        if kind is not None:
            parts = tuple((index, run.start, run.end) for index, run in group.parts)
            findings.append(Finding(kind, checksum, parts))
    return findings


def _redact_text(text: str, marks: list[tuple[int, int, PiiKind, bool | None]]) -> tuple[str, list[RedactionMark]]:
    pieces: list[str] = []
    redactions: list[RedactionMark] = []
    cursor = 0
    length = 0
    for start, end, kind, checksum in sorted(marks):
        prefix = text[cursor:start]
        pieces.append(prefix)
        length += len(prefix)
        placeholder = PLACEHOLDER[kind]
        pieces.append(placeholder)
        redactions.append(RedactionMark(kind, length, length + len(placeholder), checksum))
        length += len(placeholder)
        cursor = end
    pieces.append(text[cursor:])
    return "".join(pieces), redactions


def redact(segments: Sequence[AsrSegment]) -> RedactionResult:
    ordered = sorted(segments, key=lambda segment: (segment.start, segment.end))
    marks: dict[int, list[tuple[int, int, PiiKind, bool | None]]] = {}
    for finding in find_pii(ordered):
        for index, start, end in finding.parts:
            marks.setdefault(index, []).append((start, end, finding.kind, finding.checksum))
    lines: list[TranscriptLine] = []
    spans: list[RedactedSpan] = []
    for index, segment in enumerate(ordered):
        identifier = line_id(index)
        text, redactions = _redact_text(segment.text, marks.get(index, []))
        lines.append(
            TranscriptLine(
                identifier,
                segment.speaker,
                round(segment.start, 3),
                round(segment.end, 3),
                text,
                round(segment.confidence, 3),
                tuple(redactions),
            )
        )
        for start, end, kind, _checksum in marks.get(index, []):
            begin, finish = piece_span(segment, start, end)
            spans.append(RedactedSpan(kind, identifier, begin, finish))
    return RedactionResult(tuple(lines), tuple(spans))

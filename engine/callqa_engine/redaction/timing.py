"""From a character span in a segment to the stretch of audio that carried it."""

from __future__ import annotations

import re

from ..text.normalise import fold
from ..transcript import AsrSegment, Word

WORD_PAD_S = 0.25
SPREAD_PAD_S = 0.6
_EDGE_PUNCTUATION = re.compile(r"^\W+|\W+$")


def word_offsets(text: str, words: tuple[Word, ...]) -> list[tuple[int, int] | None]:
    """Where each recognised word sits in the segment text, found left to right; ``None`` when it cannot be found."""
    folded = fold(text)
    offsets: list[tuple[int, int] | None] = []
    cursor = 0
    for word in words:
        needle = _EDGE_PUNCTUATION.sub("", fold(word.text.strip()))
        position = folded.find(needle, cursor) if needle else -1
        if position < 0:
            offsets.append(None)
            continue
        offsets.append((position, position + len(needle)))
        cursor = position + len(needle)
    return offsets


def _spread(segment: AsrSegment, start: int, end: int) -> tuple[float, float]:
    length = max(len(segment.text), 1)
    duration = segment.end - segment.start
    begin = segment.start + duration * start / length
    finish = segment.start + duration * end / length
    return begin - SPREAD_PAD_S, finish + SPREAD_PAD_S


def piece_span(segment: AsrSegment, start: int, end: int) -> tuple[float, float]:
    """Padded audio span of characters ``start`` to ``end``, never before 0 or far outside the segment."""
    covering = [
        word
        for word, offset in zip(segment.words, word_offsets(segment.text, segment.words), strict=True)
        if offset is not None and offset[0] < end and offset[1] > start
    ]
    if covering:
        begin = min(word.start for word in covering) - WORD_PAD_S
        finish = max(word.end for word in covering) + WORD_PAD_S
    else:
        begin, finish = _spread(segment, start, end)
    begin = max(0.0, begin, segment.start - SPREAD_PAD_S)
    finish = min(finish, segment.end + SPREAD_PAD_S)
    return round(begin, 3), round(finish, 3)

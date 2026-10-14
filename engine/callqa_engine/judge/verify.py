"""Checking an LLM verdict against the transcript before it is allowed to count.

Each quote must cite a line that exists, appear in that line's text (compared on canonical tokens, so case and
punctuation do not matter), come from the speaker the item is about, and carry a timestamp inside that line. A
verdict without the required quotes, or with any quote that fails, goes to a reviewer. A verified quote proves the
evidence exists, not that the judgement is right; that is what calibration measures.
"""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum

from callqa_shared.speech import Speaker

from ..rubric.schema import Scope
from ..text.normalise import canonical_text
from .base import JudgeLine, JudgeVerdict

TIMESTAMP_TOLERANCE_S = 1.0


class Problem(StrEnum):
    TOO_FEW_QUOTES = "too_few_quotes"
    UNKNOWN_LINE = "unknown_line"
    QUOTE_NOT_IN_LINE = "quote_not_in_line"
    WRONG_SPEAKER = "wrong_speaker"
    TIMESTAMP_MISMATCH = "timestamp_mismatch"


def _contains(line_text: str, quote: str) -> bool:
    needle = canonical_text(quote)
    return bool(needle) and f" {needle} " in f" {canonical_text(line_text)} "


def verify_verdict(
    verdict: JudgeVerdict,
    lines: Sequence[JudgeLine],
    evidence_speaker: Scope,
    speakers_known: bool,
    min_quotes: int = 1,
) -> list[Problem]:
    by_id = {line.line_id: line for line in lines}
    problems: list[Problem] = []
    if len(verdict.quotes) < min_quotes:
        problems.append(Problem.TOO_FEW_QUOTES)
    for quote in verdict.quotes:
        line = by_id.get(quote.line_id)
        if line is None:
            problems.append(Problem.UNKNOWN_LINE)
            continue
        if not _contains(line.text, quote.text):
            problems.append(Problem.QUOTE_NOT_IN_LINE)
        wanted = None if evidence_speaker is Scope.ANY else Speaker(evidence_speaker.value)
        if speakers_known and wanted is not None and line.speaker is not wanted:
            problems.append(Problem.WRONG_SPEAKER)
        if not line.start - TIMESTAMP_TOLERANCE_S <= quote.start <= line.end + TIMESTAMP_TOLERANCE_S:
            problems.append(Problem.TIMESTAMP_MISMATCH)
    return problems

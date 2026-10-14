"""A deterministic judge for tests and the demo: marker phrases stand in for a model's reading.

For each item it looks for its markers in the lines of the evidence speaker. A hit is a pass that quotes the
matched words exactly; no hit is a fail that quotes the evidence speaker's first line after the customer's first
line, the moment the behaviour was due. An item without markers is ``unsure``, which sends it to a reviewer.

``misquote_every`` makes the judge reword one quote in that many, chosen by a checksum of the line and its time so
the choice is stable, the way a model sometimes paraphrases instead of copying. The demo turns it on so the quote
check and the review queue have something to catch; tests turn it on to prove the check catches it.
"""

from __future__ import annotations

import zlib
from collections.abc import Mapping, Sequence

from callqa_shared.speech import Speaker

from ..rubric.schema import JudgementItem, Scope
from ..text.normalise import tokenize
from ..text.phrases import compile_phrases, find_matches
from .base import JudgeLine, JudgeVerdict, Quote, Verdict

FAKE_JUDGE = "keyword-fake"
MARKER_GAP = 1
REWORDING = " dengan tulus"


class KeywordJudge:
    def __init__(self, markers: Mapping[str, Sequence[str]], misquote_every: int = 0) -> None:
        self._patterns = {item: compile_phrases(phrases) for item, phrases in markers.items()}
        self._misquote_every = misquote_every

    def _quote(self, item: JudgementItem, line: JudgeLine, text: str) -> Quote:
        checksum = zlib.crc32(f"{item.id}|{line.line_id}|{line.start:.2f}|{line.text}".encode())
        reworded = self._misquote_every > 0 and checksum % self._misquote_every == 0
        return Quote(line.line_id, line.start, text + REWORDING if reworded else text)

    @property
    def name(self) -> str:
        return FAKE_JUDGE

    def _speaks(self, line: JudgeLine, scope: Scope) -> bool:
        return scope is Scope.ANY or line.speaker is Speaker.UNKNOWN or line.speaker.value == scope.value

    def assess(self, item: JudgementItem, lines: Sequence[JudgeLine]) -> JudgeVerdict:
        patterns = self._patterns.get(item.id)
        if not patterns:
            return JudgeVerdict(Verdict.UNSURE, (), "no markers for this item", FAKE_JUDGE)
        candidates = [line for line in lines if self._speaks(line, item.evidence_speaker)]
        for line in candidates:
            matches = find_matches(patterns, tokenize(line.text), max_gap=MARKER_GAP, negation_window=2)
            hit = next((match for match in matches if not match.negated), None)
            if hit is not None:
                quote = self._quote(item, line, line.text[hit.char_start : hit.char_end])
                return JudgeVerdict(Verdict.PASS, (quote,), "marker found", FAKE_JUDGE)
        first_customer = next((line for line in lines if line.speaker is Speaker.CUSTOMER), None)
        due = next(
            (line for line in candidates if first_customer is None or line.start > first_customer.start),
            None,
        )
        if due is None:
            return JudgeVerdict(Verdict.UNSURE, (), "no line to quote", FAKE_JUDGE)
        return JudgeVerdict(Verdict.FAIL, (Quote(due.line_id, due.start, due.text),), "no marker", FAKE_JUDGE)

"""The judgement port: optional rubric items an LLM assesses, always answering with quotes it can be held to.

A judge sees only redacted lines, each with an id, a speaker and a timestamp, and must return a verdict with
quotes that cite those lines. The engine checks every quote before the verdict counts (see ``verify``).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol

from callqa_shared.speech import Speaker

from ..rubric.schema import JudgementItem


class Verdict(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    UNSURE = "unsure"


@dataclass(frozen=True, slots=True)
class JudgeLine:
    line_id: str
    speaker: Speaker
    start: float
    end: float
    text: str


@dataclass(frozen=True, slots=True)
class Quote:
    line_id: str
    start: float
    text: str


@dataclass(frozen=True, slots=True)
class JudgeVerdict:
    verdict: Verdict
    quotes: tuple[Quote, ...]
    rationale: str
    model: str


class Judge(Protocol):
    @property
    def name(self) -> str: ...

    def assess(self, item: JudgementItem, lines: Sequence[JudgeLine]) -> JudgeVerdict: ...

"""A rubric with every phrase compiled once, so scoring a call never parses a pattern."""

from __future__ import annotations

from dataclasses import dataclass

from ..text.normalise import canonical_word
from ..text.phrases import Pattern, compile_phrases
from .schema import DeadAirItem, ForbiddenPhraseItem, InterruptionItem, RequiredPhraseItem, Rubric


@dataclass(frozen=True, slots=True)
class CompiledRubric:
    rubric: Rubric
    phrases: dict[str, list[Pattern]]
    holds: dict[str, list[Pattern]]
    backchannels: dict[str, frozenset[str]]


def compile_rubric(rubric: Rubric) -> CompiledRubric:
    phrases: dict[str, list[Pattern]] = {}
    holds: dict[str, list[Pattern]] = {}
    backchannels: dict[str, frozenset[str]] = {}
    for item in rubric.items:
        if isinstance(item, RequiredPhraseItem | ForbiddenPhraseItem):
            phrases[item.id] = compile_phrases(item.phrases, rubric.synonyms)
        elif isinstance(item, DeadAirItem):
            holds[item.id] = compile_phrases(item.hold_phrases, rubric.synonyms)
        elif isinstance(item, InterruptionItem):
            backchannels[item.id] = frozenset(word for phrase in item.backchannels for word in canonical_word(phrase))
    return CompiledRubric(rubric, phrases, holds, backchannels)

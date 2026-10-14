"""Phrase patterns for rubric items, matched over canonical tokens.

Pattern syntax, one phrase per string:

* ``panggilan ini direkam``: the canonical words in order
* ``selamat pagi|siang|sore|malam``: alternatives for one word
* ``kartu*``: a prefix, so ``kartunya`` matches; stemming is opt-in per word, never global, because a stemmer would
  fold ``dijamin`` (guaranteed) and ``jaminan`` (collateral) into the same root
* ``_``: any one word
* ``@terima_kasih``: every phrase of a synonym group declared in the rubric

Between two pattern words up to ``max_gap`` other words may appear, so ``saya dari`` matches ``saya Rina dari``.
A match is negated when a negator (``tidak``, ``bukan``, ``belum``, ``jangan``) sits within ``negation_window``
words before it, which separates ``dijamin cair`` (a promise) from ``tidak dijamin`` (a risk disclosure).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import product

from .normalise import NEGATORS, Token, canonical_word

ANY_WORD = "_"
ALTERNATION = "|"
PREFIX = "*"
GROUP = "@"


class PhraseError(ValueError):
    """A pattern that cannot be compiled: an unknown synonym group, or an alternative that is not one word."""


@dataclass(frozen=True, slots=True)
class WordPattern:
    alternatives: tuple[str, ...] = ()
    prefixes: tuple[str, ...] = ()
    any_word: bool = False

    def accepts(self, word: str) -> bool:
        if self.any_word:
            return True
        return word in self.alternatives or any(word.startswith(prefix) for prefix in self.prefixes)


@dataclass(frozen=True, slots=True)
class Pattern:
    source: str
    words: tuple[WordPattern, ...]


@dataclass(frozen=True, slots=True)
class PhraseMatch:
    first: int
    last: int
    char_start: int
    char_end: int
    negated: bool
    source: str


def _alternative(word: str, source: str) -> tuple[str, bool]:
    is_prefix = word.endswith(PREFIX)
    canonical = canonical_word(word.rstrip(PREFIX))
    if len(canonical) != 1:
        raise PhraseError(f"'{word}' in '{source}' must stay one word after normalisation")
    return canonical[0], is_prefix


def _word_patterns(part: str, source: str) -> list[WordPattern]:
    if part == ANY_WORD:
        return [WordPattern(any_word=True)]
    if ALTERNATION not in part and not part.endswith(PREFIX):
        return [WordPattern(alternatives=(word,)) for word in canonical_word(part)]
    alternatives: list[str] = []
    prefixes: list[str] = []
    for option in part.split(ALTERNATION):
        word, is_prefix = _alternative(option, source)
        (prefixes if is_prefix else alternatives).append(word)
    return [WordPattern(tuple(alternatives), tuple(prefixes))]


def _expand_groups(phrase: str, synonyms: Mapping[str, Sequence[str]]) -> list[str]:
    options: list[list[str]] = []
    for part in phrase.split():
        if part.startswith(GROUP):
            group = synonyms.get(part[1:])
            if not group:
                raise PhraseError(f"unknown synonym group '{part}' in '{phrase}'")
            options.append(list(group))
        else:
            options.append([part])
    return [" ".join(choice) for choice in product(*options)]


def compile_phrases(phrases: Sequence[str], synonyms: Mapping[str, Sequence[str]] | None = None) -> list[Pattern]:
    patterns: list[Pattern] = []
    for phrase in phrases:
        for expanded in _expand_groups(phrase, synonyms or {}):
            words = [pattern for part in expanded.split() for pattern in _word_patterns(part, phrase)]
            if not words:
                raise PhraseError(f"'{phrase}' has no words")
            patterns.append(Pattern(phrase, tuple(words)))
    return patterns


def _match_from(words: Sequence[WordPattern], tokens: Sequence[Token], start: int, max_gap: int) -> int | None:
    if not words:
        return start - 1
    limit = min(len(tokens), start + max_gap + 1)
    for index in range(start, limit):
        if words[0].accepts(tokens[index].text):
            end = _match_from(words[1:], tokens, index + 1, max_gap)
            if end is not None:
                return end
    return None


def is_negated(tokens: Sequence[Token], first: int, window: int) -> bool:
    return any(token.text in NEGATORS for token in tokens[max(0, first - window) : first])


def find_matches(
    patterns: Sequence[Pattern], tokens: Sequence[Token], max_gap: int = 0, negation_window: int = 2
) -> list[PhraseMatch]:
    """Every non-overlapping match in token order; where matches overlap, the earliest and longest wins."""
    found: list[PhraseMatch] = []
    for pattern in patterns:
        for first, token in enumerate(tokens):
            if not pattern.words[0].accepts(token.text):
                continue
            last = _match_from(pattern.words[1:], tokens, first + 1, max_gap)
            if last is None:
                continue
            negated = negation_window > 0 and is_negated(tokens, first, negation_window)
            found.append(PhraseMatch(first, last, token.start, tokens[last].end, negated, pattern.source))
    found.sort(key=lambda match: (match.first, -match.last))
    kept: list[PhraseMatch] = []
    for match in found:
        if not kept or match.first > kept[-1].last:
            kept.append(match)
    return kept

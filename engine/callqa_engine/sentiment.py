"""Lexicon-based Indonesian sentiment per line and its trajectory over the call.

Each line's canonical tokens are matched against a hand-written lexicon, longest entry first, so ``tidak jelas``
counts as one negative entry rather than a negated ``jelas``. A negator up to two words before an entry flips and
dampens it, an intensifier (``sangat``, ``banget``) scales it, and the sum is squashed into -1 to 1. Text alone
misses tone of voice, so this is a trend for reviewers, not a verdict.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from callqa_shared.speech import Speaker

from .text.normalise import canonical_word, tokenize
from .transcript import TranscriptLine

DEFAULT_LEXICON = Path(__file__).resolve().parent / "data" / "sentiment_id.yaml"
NEGATION_WINDOW = 2
NEGATION_FACTOR = -0.6
SMOOTHING = 0.5
EDGE_POINTS = 2
MIN_POINTS = 2


@dataclass(frozen=True, slots=True)
class Lexicon:
    entries: dict[tuple[str, ...], float]
    negators: frozenset[str]
    intensifiers: dict[str, float]
    longest: int


@dataclass(frozen=True, slots=True)
class SentimentPoint:
    line_id: str
    time: float
    score: float
    smoothed: float


@dataclass(frozen=True, slots=True)
class Trajectory:
    points: tuple[SentimentPoint, ...]
    start: float
    end: float
    lowest: SentimentPoint
    final: SentimentPoint

    @property
    def change(self) -> float:
        return round(self.end - self.start, 3)


def _key(phrase: str) -> tuple[str, ...]:
    return tuple(word for part in phrase.split() for word in canonical_word(part))


@lru_cache(maxsize=4)
def load_lexicon(path: Path = DEFAULT_LEXICON) -> Lexicon:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    entries = {_key(phrase): float(weight) for phrase, weight in {**data["positive"], **data["negative"]}.items()}
    intensifiers = {word: float(factor) for word, factor in data["intensifiers"].items()}
    return Lexicon(entries, frozenset(data["negators"]), intensifiers, max(len(key) for key in entries))


def score_tokens(words: Sequence[str], lexicon: Lexicon) -> tuple[float, int]:
    """Sentiment of one line in -1 to 1, and how many lexicon entries it hit."""
    total, hits, index = 0.0, 0, 0
    while index < len(words):
        for size in range(min(lexicon.longest, len(words) - index), 0, -1):
            key = tuple(words[index : index + size])
            weight = lexicon.entries.get(key)
            if weight is None:
                continue
            before = words[max(0, index - NEGATION_WINDOW) : index]
            if any(word in lexicon.negators for word in before) and key[0] not in lexicon.negators:
                weight *= NEGATION_FACTOR
            neighbours = [*words[max(0, index - 1) : index], *words[index + size : index + size + 1]]
            for word in neighbours:
                weight *= lexicon.intensifiers.get(word, 1.0)
            total, hits, index = total + weight, hits + 1, index + size - 1
            break
        index += 1
    return round(math.tanh(total), 3), hits


def line_sentiment(line: TranscriptLine, lexicon: Lexicon) -> tuple[float, int]:
    return score_tokens([token.text for token in tokenize(line.text)], lexicon)


def trajectory(lines: Sequence[TranscriptLine], speaker: Speaker, lexicon: Lexicon) -> Trajectory | None:
    """The speaker's sentiment over time from lines that hit the lexicon; ``None`` below two such lines."""
    points: list[SentimentPoint] = []
    smoothed: float | None = None
    for line in sorted(lines, key=lambda item: item.start):
        if line.speaker is not speaker:
            continue
        score, hits = line_sentiment(line, lexicon)
        if hits == 0:
            continue
        smoothed = score if smoothed is None else SMOOTHING * score + (1 - SMOOTHING) * smoothed
        points.append(SentimentPoint(line.id, round((line.start + line.end) / 2, 3), score, round(smoothed, 3)))
    if len(points) < MIN_POINTS:
        return None
    edge = max(1, min(EDGE_POINTS, len(points) // 2))
    start = sum(point.score for point in points[:edge]) / edge
    end = sum(point.score for point in points[-edge:]) / edge
    lowest = min(points, key=lambda point: point.score)
    return Trajectory(tuple(points), round(start, 3), round(end, 3), lowest, points[-1])

"""Agreement between automatic scores and human QA labels: Cohen's kappa per rubric item and per call.

Raw agreement flatters an item that almost every call passes: two raters who both say "pass" 95 times out of
100 agree 95 percent of the time by chance alone. Kappa corrects for that chance agreement, which is why each item
earns automatic scoring on its kappa, while raw agreement and the counts are reported beside it so a low kappa on a
rare failure can be read correctly. Graded results (score bands) use weighted kappa, where a near miss costs less
than a distant one.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

import numpy as np


class Weighting(StrEnum):
    NONE = "none"
    LINEAR = "linear"
    QUADRATIC = "quadratic"


class Decision(StrEnum):
    AUTOMATE = "automate"
    SUGGEST = "suggest"
    MANUAL = "manual"
    INSUFFICIENT = "insufficient"


class Band(StrEnum):
    UNDEFINED = "undefined"
    POOR = "poor"
    SLIGHT = "slight"
    FAIR = "fair"
    MODERATE = "moderate"
    SUBSTANTIAL = "substantial"
    ALMOST_PERFECT = "almost_perfect"


AUTOMATE_KAPPA = 0.8
SUGGEST_KAPPA = 0.6
MIN_PAIRS = 10
BAND_LIMITS = (
    (0.2, Band.SLIGHT),
    (0.4, Band.FAIR),
    (0.6, Band.MODERATE),
    (0.8, Band.SUBSTANTIAL),
    (1.0, Band.ALMOST_PERFECT),
)


@dataclass(frozen=True, slots=True)
class Kappa:
    kappa: float | None
    observed: float
    expected: float
    n: int
    labels: tuple[str, ...]
    matrix: tuple[tuple[int, ...], ...]


def _weights(size: int, weighting: Weighting) -> np.ndarray:
    index = np.arange(size)
    distance = np.abs(index[:, None] - index[None, :]) / max(size - 1, 1)
    if weighting is Weighting.LINEAR:
        return distance
    if weighting is Weighting.QUADRATIC:
        return distance**2
    return (distance > 0).astype(float)


def cohen_kappa(
    first: Sequence[str],
    second: Sequence[str],
    labels: Sequence[str] | None = None,
    weighting: Weighting = Weighting.NONE,
) -> Kappa:
    """Kappa between two raters; ``None`` when chance agreement is total (both raters used one same label)."""
    if len(first) != len(second):
        raise ValueError("both raters must label the same items")
    order = tuple(labels) if labels is not None else tuple(sorted(set(first) | set(second)))
    position = {label: index for index, label in enumerate(order)}
    matrix = np.zeros((len(order), len(order)), dtype=float)
    for a, b in zip(first, second, strict=True):
        matrix[position[a], position[b]] += 1
    n = len(first)
    counts = tuple(tuple(int(value) for value in row) for row in matrix)
    if n == 0:
        return Kappa(None, 0.0, 0.0, 0, order, counts)
    observed_share = matrix / n
    expected_share = np.outer(observed_share.sum(axis=1), observed_share.sum(axis=0))
    weights = _weights(len(order), weighting)
    observed_disagreement = float(np.sum(weights * observed_share))
    expected_disagreement = float(np.sum(weights * expected_share))
    observed = round(1 - observed_disagreement, 4)
    expected = round(1 - expected_disagreement, 4)
    if expected_disagreement == 0:
        return Kappa(None, observed, expected, n, order, counts)
    kappa = 1 - observed_disagreement / expected_disagreement
    return Kappa(round(kappa, 4), observed, expected, n, order, counts)


def band(kappa: float | None) -> Band:
    """Landis and Koch's descriptive band for a kappa value."""
    if kappa is None:
        return Band.UNDEFINED
    if kappa < 0:
        return Band.POOR
    return next((name for limit, name in BAND_LIMITS if kappa <= limit), Band.ALMOST_PERFECT)


def decide(result: Kappa) -> Decision:
    if result.n < MIN_PAIRS or result.kappa is None:
        return Decision.INSUFFICIENT
    if result.kappa >= AUTOMATE_KAPPA:
        return Decision.AUTOMATE
    if result.kappa >= SUGGEST_KAPPA:
        return Decision.SUGGEST
    return Decision.MANUAL

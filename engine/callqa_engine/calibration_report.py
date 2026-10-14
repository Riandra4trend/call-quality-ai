"""The calibration report: engine scorecards against human QA labels on the same calls.

Per item, only calls where both sides decided (pass or fail) are compared; calls the engine sent to a reviewer are
counted separately as deferred, because a deferral is neither an agreement nor a disagreement. Per call, the pass
or fail outcome is compared with plain kappa and the score band with quadratic weighted kappa.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from .calibration import Band, Decision, Kappa, Weighting, band, cohen_kappa, decide
from .rubric.results import DECIDED, ItemStatus, Outcome, Scorecard, weighted_score

SCORE_BANDS = ((90.0, "a"), (80.0, "b"), (70.0, "c"), (0.0, "d"))
BAND_LABELS = ("a", "b", "c", "d")
DECISION_LABELS = (ItemStatus.PASS.value, ItemStatus.FAIL.value)
OUTCOME_LABELS = (Outcome.PASS.value, Outcome.FAIL.value)


@dataclass(frozen=True, slots=True)
class LabelledCall:
    call_id: str
    scorecard: Scorecard
    human: Mapping[str, ItemStatus]


@dataclass(frozen=True, slots=True)
class ItemAgreement:
    item_id: str
    title: str
    result: Kappa
    band: Band
    decision: Decision
    engine_fail: int
    human_fail: int
    deferred: int


@dataclass(frozen=True, slots=True)
class CalibrationReport:
    calls: int
    items: tuple[ItemAgreement, ...]
    outcome: Kappa
    outcome_band: Band
    score_bands: Kappa
    score_band_band: Band


def score_band(score: float | None) -> str:
    value = score if score is not None else 0.0
    return next(label for limit, label in SCORE_BANDS if value >= limit)


def human_outcome(call: LabelledCall) -> tuple[Outcome, float | None]:
    items = call.scorecard.items
    statuses = {item.item_id: call.human.get(item.item_id, ItemStatus.NOT_APPLICABLE) for item in items}
    score = weighted_score(statuses, {item.item_id: item.weight for item in items})
    critical = any(item.critical and statuses[item.item_id] is ItemStatus.FAIL for item in items)
    passed = not critical and score is not None and score >= call.scorecard.pass_score
    return (Outcome.PASS if passed else Outcome.FAIL), score


def _item_agreement(item_id: str, title: str, calls: Sequence[LabelledCall]) -> ItemAgreement:
    engine: list[str] = []
    human: list[str] = []
    deferred = 0
    for call in calls:
        automatic = next((item.status for item in call.scorecard.items if item.item_id == item_id), None)
        label = call.human.get(item_id)
        if label not in DECIDED or automatic is None:
            continue
        if automatic is ItemStatus.NEEDS_REVIEW:
            deferred += 1
        elif automatic in DECIDED:
            engine.append(automatic.value)
            human.append(label.value)
    result = cohen_kappa(engine, human, DECISION_LABELS)
    fail = ItemStatus.FAIL.value
    return ItemAgreement(
        item_id, title, result, band(result.kappa), decide(result), engine.count(fail), human.count(fail), deferred
    )


def calibrate(calls: Sequence[LabelledCall]) -> CalibrationReport:
    if not calls:
        raise ValueError("calibration needs at least one labelled call")
    first = calls[0].scorecard.items
    items = tuple(_item_agreement(item.item_id, item.title, calls) for item in first)
    humans = [human_outcome(call) for call in calls]
    outcome = cohen_kappa(
        [call.scorecard.outcome.value for call in calls], [verdict.value for verdict, _ in humans], OUTCOME_LABELS
    )
    bands = cohen_kappa(
        [score_band(call.scorecard.score) for call in calls],
        [score_band(score) for _, score in humans],
        BAND_LABELS,
        Weighting.QUADRATIC,
    )
    return CalibrationReport(len(calls), items, outcome, band(outcome.kappa), bands, band(bands.kappa))

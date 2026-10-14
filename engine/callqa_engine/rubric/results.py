"""What scoring produces: one result per rubric item with its evidence, and the call's scorecard.

The score is the weighted share of passed items among the items that were decided (passed or failed); items
waiting for a reviewer and items that do not apply are left out of both sides. A failed critical item fails the
call whatever the score.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from enum import StrEnum

from callqa_shared.speech import Speaker

from .schema import Category, ItemType


class ItemStatus(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    NEEDS_REVIEW = "needs_review"
    NOT_APPLICABLE = "not_applicable"


class Outcome(StrEnum):
    PASS = "pass"
    FAIL = "fail"


class Reason(StrEnum):
    FOUND = "found"
    MISSING = "missing"
    LATE = "late"
    TOO_EARLY = "too_early"
    OUT_OF_ORDER = "out_of_order"
    NOT_SAID = "not_said"
    SAID = "said"
    SPEAKER_UNKNOWN = "speaker_unknown"
    WITHIN_LIMIT = "within_limit"
    DEAD_AIR = "dead_air"
    BALANCED = "balanced"
    AGENT_DOMINATES = "agent_dominates"
    AGENT_TOO_QUIET = "agent_too_quiet"
    TOO_MANY_INTERRUPTIONS = "too_many_interruptions"
    SENTIMENT_HELD = "sentiment_held"
    SENTIMENT_DROPPED = "sentiment_dropped"
    SENTIMENT_ENDED_LOW = "sentiment_ended_low"
    TOO_FEW_LINES = "too_few_lines"
    JUDGE_PASS = "judge_pass"
    JUDGE_FAIL = "judge_fail"
    JUDGE_UNSURE = "judge_unsure"
    UNVERIFIED_QUOTE = "unverified_quote"
    JUDGE_DISABLED = "judge_disabled"
    MONO_RECORDING = "mono_recording"
    NOT_FOR_CALL_TYPE = "not_for_call_type"


class EvidenceNote(StrEnum):
    MATCH = "match"
    NEGATED = "negated"
    VIOLATION = "violation"
    REFERENCE = "reference"
    SILENCE = "silence"
    HOLD = "hold"
    INTERRUPTION = "interruption"
    LOWEST = "lowest"
    FINAL = "final"
    QUOTE = "quote"
    UNVERIFIED = "unverified"


DECIDED = frozenset({ItemStatus.PASS, ItemStatus.FAIL})


@dataclass(frozen=True, slots=True)
class Evidence:
    start: float
    end: float
    note: EvidenceNote
    line_id: str | None = None
    speaker: Speaker | None = None
    quote: str = ""
    highlight: tuple[int, int] | None = None


@dataclass(frozen=True, slots=True)
class ItemResult:
    item_id: str
    title: str
    category: Category
    item_type: ItemType
    weight: float
    critical: bool
    status: ItemStatus
    reason: Reason
    evidence: tuple[Evidence, ...] = ()
    measured: dict[str, float] = field(default_factory=dict)
    confidence: float = 1.0
    problems: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Scorecard:
    rubric_id: str
    rubric_version: int
    pass_score: float
    items: tuple[ItemResult, ...]
    score: float | None
    outcome: Outcome
    critical_failed: bool
    needs_review: bool


def weighted_score(statuses: Mapping[str, ItemStatus], weights: Mapping[str, float]) -> float | None:
    decided = [item for item, status in statuses.items() if status in DECIDED]
    total = sum(weights[item] for item in decided)
    if total == 0:
        return None
    passed = sum(weights[item] for item in decided if statuses[item] is ItemStatus.PASS)
    return round(100 * passed / total, 1)


def summarise(
    rubric_id: str,
    rubric_version: int,
    pass_score: float,
    items: tuple[ItemResult, ...],
    review_hint: bool = False,
    effective: Mapping[str, ItemStatus] | None = None,
) -> Scorecard:
    """The scorecard for ``items``; ``effective`` replaces automatic statuses, as a reviewer override does."""
    statuses = {item.item_id: (effective or {}).get(item.item_id, item.status) for item in items}
    weights = {item.item_id: item.weight for item in items}
    score = weighted_score(statuses, weights)
    critical_failed = any(item.critical and statuses[item.item_id] is ItemStatus.FAIL for item in items)
    passed = not critical_failed and score is not None and score >= pass_score
    needs_review = review_hint or any(status is ItemStatus.NEEDS_REVIEW for status in statuses.values())
    outcome = Outcome.PASS if passed else Outcome.FAIL
    return Scorecard(rubric_id, rubric_version, pass_score, items, score, outcome, critical_failed, needs_review)


def with_status(result: ItemResult, status: ItemStatus) -> ItemResult:
    return replace(result, status=status)

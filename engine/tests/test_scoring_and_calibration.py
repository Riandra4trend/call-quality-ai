from __future__ import annotations

import pytest

from callqa_engine.calibration import Band, Decision, Weighting, band, cohen_kappa, decide
from callqa_engine.calibration_report import LabelledCall, calibrate, score_band
from callqa_engine.rubric.results import ItemResult, ItemStatus, Outcome, Reason, summarise
from callqa_engine.rubric.schema import Category, ItemType

PASS, FAIL, REVIEW, NA = ItemStatus.PASS, ItemStatus.FAIL, ItemStatus.NEEDS_REVIEW, ItemStatus.NOT_APPLICABLE


def result(item_id: str, status: ItemStatus, weight: float = 10.0, critical: bool = False) -> ItemResult:
    return ItemResult(
        item_id, item_id, Category.SERVICE, ItemType.REQUIRED_PHRASE, weight, critical, status, Reason.FOUND
    )


def test_score_is_the_weighted_share_of_decided_items() -> None:
    card = summarise("r", 1, 80.0, (result("a", PASS, 30), result("b", FAIL, 10), result("c", NA, 50)))
    assert card.score == 75.0
    assert card.outcome is Outcome.FAIL
    assert not card.needs_review


def test_a_critical_failure_fails_a_high_score() -> None:
    items = (*(result(name, PASS) for name in "abcdefghi"), result("z", FAIL, 5, critical=True))
    card = summarise("r", 1, 80.0, items)
    assert card.score is not None
    assert card.score > 90
    assert card.critical_failed
    assert card.outcome is Outcome.FAIL


def test_review_items_leave_the_score_and_flag_the_call() -> None:
    card = summarise("r", 1, 80.0, (result("a", PASS), result("b", REVIEW)))
    assert card.score == 100.0
    assert card.needs_review
    assert summarise("r", 1, 80.0, (result("a", NA),)).score is None


def test_an_override_rescores_the_call() -> None:
    items = (result("a", PASS), result("b", FAIL, critical=True))
    assert summarise("r", 1, 80.0, items).outcome is Outcome.FAIL
    overridden = summarise("r", 1, 80.0, items, effective={"b": PASS})
    assert overridden.outcome is Outcome.PASS
    assert overridden.score == 100.0


def test_kappa_matches_the_textbook_example() -> None:
    first = ["yes"] * 25 + ["no"] * 25
    second = ["yes"] * 20 + ["no"] * 5 + ["yes"] * 10 + ["no"] * 15
    result_ = cohen_kappa(first, second, ["yes", "no"])
    assert result_.kappa == pytest.approx(0.4)
    assert result_.observed == pytest.approx(0.7)
    assert result_.expected == pytest.approx(0.5)
    assert result_.matrix == ((20, 5), (10, 15))


def test_weighted_kappa_charges_less_for_near_misses() -> None:
    first, second = ["0", "1", "2", "2"], ["0", "2", "2", "1"]
    assert cohen_kappa(first, second).kappa == pytest.approx(0.2)
    assert cohen_kappa(first, second, weighting=Weighting.LINEAR).kappa == pytest.approx(0.4286, abs=1e-4)
    assert cohen_kappa(first, second, weighting=Weighting.QUADRATIC).kappa == pytest.approx(0.6364, abs=1e-4)


def test_kappa_edge_cases() -> None:
    assert cohen_kappa(["a", "b", "a"], ["a", "b", "a"]).kappa == 1.0
    all_pass = cohen_kappa(["pass"] * 12, ["pass"] * 12, ["pass", "fail"])
    assert all_pass.kappa is None
    assert all_pass.observed == 1.0
    assert cohen_kappa([], []).n == 0
    with pytest.raises(ValueError, match="same items"):
        cohen_kappa(["a"], [])


def test_bands_and_decisions() -> None:
    assert band(None) is Band.UNDEFINED
    assert band(-0.1) is Band.POOR
    assert band(0.4) is Band.FAIR
    assert band(0.85) is Band.ALMOST_PERFECT
    many = cohen_kappa(["pass"] * 9 + ["fail"] * 3, ["pass"] * 9 + ["fail"] * 3)
    assert decide(many) is Decision.AUTOMATE
    assert decide(cohen_kappa(["pass", "fail"], ["pass", "fail"])) is Decision.INSUFFICIENT


def labelled(index: int, engine: dict[str, ItemStatus], human: dict[str, ItemStatus]) -> LabelledCall:
    items = tuple(result(item_id, status, critical=item_id == "c") for item_id, status in engine.items())
    return LabelledCall(f"call-{index}", summarise("r", 1, 80.0, items), human)


def test_calibration_report_per_item_and_per_call() -> None:
    calls = [labelled(n, {"a": PASS, "c": PASS}, {"a": PASS, "c": PASS}) for n in range(8)]
    calls += [labelled(n, {"a": FAIL, "c": PASS}, {"a": FAIL, "c": PASS}) for n in range(8, 12)]
    calls += [labelled(12, {"a": PASS, "c": FAIL}, {"a": PASS, "c": PASS})]
    calls += [labelled(13, {"a": REVIEW, "c": PASS}, {"a": PASS, "c": PASS})]
    report = calibrate(calls)
    by_id = {item.item_id: item for item in report.items}
    assert report.calls == 14
    assert by_id["a"].result.kappa == 1.0
    assert by_id["a"].deferred == 1
    assert by_id["a"].decision is Decision.AUTOMATE
    assert by_id["c"].engine_fail == 1
    assert by_id["c"].human_fail == 0
    assert by_id["c"].result.kappa == 0.0
    assert report.outcome.n == 14
    assert report.score_bands.n == 14


def test_score_bands() -> None:
    assert [score_band(value) for value in (95.0, 85.0, 75.0, 10.0, None)] == ["a", "b", "c", "d", "d"]

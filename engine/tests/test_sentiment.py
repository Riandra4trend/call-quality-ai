from __future__ import annotations

import pytest
from engine_support import AGENT, CUSTOMER, context, demo_rubric, line

from callqa_engine.rubric.engine import RubricEngine
from callqa_engine.rubric.results import ItemStatus, Reason
from callqa_engine.sentiment import load_lexicon, score_tokens, trajectory
from callqa_engine.text.normalise import tokenize


def score(text: str) -> float:
    return score_tokens([token.text for token in tokenize(text)], load_lexicon())[0]


def test_lexicon_scores_have_the_right_sign() -> None:
    assert score("terima kasih, sangat membantu") > 0.6
    assert score("saya kecewa sekali, sudah lama tidak ada kabar") < -0.8
    assert score("baik, oke") == 0.0


def test_negation_and_multi_word_entries() -> None:
    assert score("saya tidak puas") < 0
    assert score("penjelasannya tidak jelas") == pytest.approx(score("kurang jelas") - 0.1, abs=0.15)
    assert score("saya tidak kecewa kok") > 0


def test_intensifiers_scale() -> None:
    assert score("kecewa banget") < score("kecewa")


def test_trajectory_from_angry_to_relieved() -> None:
    lines = [
        line(1, CUSTOMER, 0.0, 5.0, "Saya kecewa, tagihan saya dobel dan ribet urusnya"),
        line(2, AGENT, 5.0, 9.0, "Mohon maaf atas ketidaknyamanannya"),
        line(3, CUSTOMER, 9.0, 12.0, "Oke"),
        line(4, CUSTOMER, 30.0, 34.0, "Wah sudah beres, terima kasih banyak ya"),
    ]
    path = trajectory(lines, CUSTOMER, load_lexicon())
    assert path is not None
    assert [point.line_id for point in path.points] == ["L001", "L004"]
    assert path.start < 0 < path.end
    assert path.lowest.line_id == "L001"
    assert path.change > 0


def test_one_scored_line_is_not_a_trajectory() -> None:
    assert trajectory([line(1, CUSTOMER, 0.0, 2.0, "terima kasih")], CUSTOMER, load_lexicon()) is None


def sentiment_item(lines: list) -> tuple[ItemStatus, Reason]:
    scorecard = RubricEngine(demo_rubric()).score(context(lines))
    result = next(result for result in scorecard.items if result.item_id == "customer-sentiment")
    return result.status, result.reason


def test_the_sentiment_rule() -> None:
    recovered = [line(1, CUSTOMER, 0.0, 3.0, "Saya kesal"), line(2, CUSTOMER, 9.0, 12.0, "Oke terima kasih, jelas")]
    soured = [line(1, CUSTOMER, 0.0, 3.0, "Terima kasih"), line(2, CUSTOMER, 9.0, 12.0, "Saya kecewa sekali, percuma")]
    neutral = [line(1, CUSTOMER, 0.0, 3.0, "iya"), line(2, AGENT, 3.0, 6.0, "baik")]
    assert sentiment_item(recovered) == (ItemStatus.PASS, Reason.SENTIMENT_HELD)
    assert sentiment_item(soured) == (ItemStatus.FAIL, Reason.SENTIMENT_ENDED_LOW)
    assert sentiment_item(neutral) == (ItemStatus.NOT_APPLICABLE, Reason.TOO_FEW_LINES)

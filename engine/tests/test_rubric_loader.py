from __future__ import annotations

from pathlib import Path

import pytest
from engine_support import demo_rubric, rubric

from callqa_engine.rubric.loader import RubricError, load_rubric, parse_rubric
from callqa_engine.rubric.schema import ItemType, RequiredPhraseItem

GREETING = """  - id: greeting
    title: Greeting
    category: service
    type: required_phrase
    phrases: [selamat pagi]
    weight: 10
"""


def test_the_demo_rubric_loads_with_every_rule_type() -> None:
    loaded = demo_rubric()
    assert loaded.id == "layanan-keuangan-id"
    assert {item.type for item in loaded.items} == set(ItemType)
    closing = loaded.item("recording-disclosure")
    assert isinstance(closing, RequiredPhraseItem)
    assert closing.before == "closing"


def test_invalid_yaml_reports_its_line() -> None:
    with pytest.raises(RubricError, match="line 2"):
        parse_rubric("id: x\n  version: [1\n", "broken.yaml")


def test_schema_problems_name_their_location() -> None:
    with pytest.raises(RubricError) as caught:
        rubric(GREETING.replace("weight: 10", "weight: -1"))
    assert any(problem.startswith("items.0") for problem in caught.value.problems)


def test_duplicate_ids_and_dangling_references_are_refused() -> None:
    with pytest.raises(RubricError, match="duplicate item ids: greeting"):
        rubric(GREETING + GREETING)
    with pytest.raises(RubricError, match="not another required phrase"):
        rubric(GREETING.replace("weight: 10", "weight: 10\n    before: closing"))


def test_unknown_synonym_groups_fail_at_load_time() -> None:
    with pytest.raises(RubricError, match="unknown synonym group"):
        rubric(GREETING.replace("[selamat pagi]", "['@sapaan pagi']"))


def test_talk_ratio_bounds_are_checked() -> None:
    item = """  - id: talk
    title: Talk
    category: conversation
    type: talk_ratio
    min_share: 0.8
    max_share: 0.5
    weight: 5
"""
    with pytest.raises(RubricError, match="min_share"):
        rubric(item)


def test_missing_file_is_a_rubric_error(tmp_path: Path) -> None:
    with pytest.raises(RubricError, match="cannot be read"):
        load_rubric(tmp_path / "missing.yaml")

"""Shared wiring for synth tests: the demo rubric, the stand-in judge and a pipeline per call."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from callqa_engine.asr.fake import FixtureAsr
from callqa_engine.judge.fake import KeywordJudge
from callqa_engine.pipeline import Pipeline, ProcessedCall
from callqa_engine.rubric.engine import RubricEngine
from callqa_engine.rubric.loader import load_rubric
from callqa_engine.rubric.schema import Rubric
from callqa_synth.dataset import SyntheticCall

ROOT = Path(__file__).resolve().parents[2]


@lru_cache(maxsize=1)
def rubric() -> Rubric:
    return load_rubric(ROOT / "rubrics" / "financial-services-id.yaml")


@lru_cache(maxsize=1)
def engine() -> RubricEngine:
    markers = yaml.safe_load((ROOT / "rubrics" / "fake-judge-markers.yaml").read_text(encoding="utf-8"))
    return RubricEngine(rubric(), KeywordJudge(markers))


def process(call: SyntheticCall) -> ProcessedCall:
    return Pipeline(FixtureAsr(call.fixture), engine()).process(call.clip, call.meta)

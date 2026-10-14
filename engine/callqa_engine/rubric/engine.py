"""Scoring a call against a rubric: every item through its rule, then the scorecard."""

from __future__ import annotations

from ..judge.base import Judge
from ..sentiment import Lexicon, load_lexicon
from .compiled import compile_rubric
from .context import CallContext, result
from .results import ItemResult, ItemStatus, Reason, Scorecard, summarise
from .rules.conversation import evaluate_dead_air, evaluate_interruptions, evaluate_talk_ratio
from .rules.judged import evaluate_judgement, evaluate_sentiment
from .rules.phrases import Hit, anchor, evaluate_forbidden, evaluate_required, phrase_hits
from .schema import (
    AnyItem,
    DeadAirItem,
    ForbiddenPhraseItem,
    InterruptionItem,
    RequiredPhraseItem,
    Rubric,
    SentimentItem,
    TalkRatioItem,
)

REVIEW_BELOW_CONFIDENCE = 0.9


class RubricEngine:
    def __init__(self, rubric: Rubric, judge: Judge | None = None, lexicon: Lexicon | None = None) -> None:
        self._compiled = compile_rubric(rubric)
        self._required = {item.id: item for item in rubric.items if isinstance(item, RequiredPhraseItem)}
        self._judge = judge
        self._lexicon = lexicon or load_lexicon()

    @property
    def rubric(self) -> Rubric:
        return self._compiled.rubric

    @property
    def judge_name(self) -> str | None:
        return self._judge.name if self._judge is not None else None

    def _applies(self, item: AnyItem, context: CallContext) -> bool:
        return not item.applies_to or context.call_type in item.applies_to

    def _evaluate(
        self, item: AnyItem, hits: dict[str, list[Hit]], anchors: dict[str, Hit | None], context: CallContext
    ) -> ItemResult:
        compiled = self._compiled
        if isinstance(item, RequiredPhraseItem):
            return evaluate_required(item, anchors, self._required, context)
        if isinstance(item, ForbiddenPhraseItem):
            return evaluate_forbidden(item, hits[item.id], context)
        if isinstance(item, DeadAirItem):
            return evaluate_dead_air(item, compiled.holds[item.id], context)
        if isinstance(item, TalkRatioItem):
            return evaluate_talk_ratio(item, context)
        if isinstance(item, InterruptionItem):
            return evaluate_interruptions(item, compiled.backchannels[item.id], context)
        if isinstance(item, SentimentItem):
            return evaluate_sentiment(item, self._lexicon, context)
        return evaluate_judgement(item, self._judge, context)

    def score(self, context: CallContext) -> Scorecard:
        rubric = self._compiled.rubric
        hits = {
            item.id: phrase_hits(item, self._compiled.phrases[item.id], context)
            for item in rubric.items
            if isinstance(item, RequiredPhraseItem | ForbiddenPhraseItem)
        }
        anchors = {
            item.id: anchor(item, hits[item.id]) for item in rubric.items if isinstance(item, RequiredPhraseItem)
        }
        results = tuple(
            self._evaluate(item, hits, anchors, context)
            if self._applies(item, context)
            else result(item, ItemStatus.NOT_APPLICABLE, Reason.NOT_FOR_CALL_TYPE)
            for item in rubric.items
        )
        review_hint = context.layout_confidence < REVIEW_BELOW_CONFIDENCE
        return summarise(rubric.id, rubric.version, rubric.pass_score, results, review_hint)

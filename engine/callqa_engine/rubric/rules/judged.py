"""Customer sentiment trajectory and LLM-assisted judgement items."""

from __future__ import annotations

from callqa_shared.speech import MONO_CONFIDENCE, Speaker

from ...judge.base import Judge, JudgeLine, Verdict
from ...judge.verify import verify_verdict
from ...sentiment import Lexicon, trajectory
from ..context import CallContext, line_evidence, result
from ..results import Evidence, EvidenceNote, ItemResult, ItemStatus, Reason
from ..schema import JudgementItem, SentimentItem


def evaluate_sentiment(item: SentimentItem, lexicon: Lexicon, context: CallContext) -> ItemResult:
    if not context.speakers_known:
        return result(item, ItemStatus.NOT_APPLICABLE, Reason.MONO_RECORDING)
    path = trajectory(context.lines, Speaker.CUSTOMER, lexicon)
    if path is None:
        return result(item, ItemStatus.NOT_APPLICABLE, Reason.TOO_FEW_LINES)
    by_id = {line.id: line for line in context.lines}
    evidence = (
        line_evidence(by_id[path.lowest.line_id], EvidenceNote.LOWEST),
        line_evidence(by_id[path.final.line_id], EvidenceNote.FINAL),
    )
    measured = {"start": path.start, "end": path.end, "change": path.change, "lowest": path.lowest.score}
    if path.end < item.min_end:
        return result(item, ItemStatus.FAIL, Reason.SENTIMENT_ENDED_LOW, evidence, measured)
    if path.change < -item.max_drop:
        return result(item, ItemStatus.FAIL, Reason.SENTIMENT_DROPPED, evidence, measured)
    return result(item, ItemStatus.PASS, Reason.SENTIMENT_HELD, evidence, measured)


def judge_lines(context: CallContext) -> list[JudgeLine]:
    return [JudgeLine(line.id, line.speaker, line.start, line.end, line.text) for line in context.lines]


def evaluate_judgement(item: JudgementItem, judge: Judge | None, context: CallContext) -> ItemResult:
    if judge is None:
        return result(item, ItemStatus.NOT_APPLICABLE, Reason.JUDGE_DISABLED)
    lines = judge_lines(context)
    verdict = judge.assess(item, lines)
    by_id = {line.id: line for line in context.lines}
    quoted = tuple(
        line_evidence(by_id[quote.line_id], EvidenceNote.QUOTE, _span(by_id[quote.line_id].text, quote.text))
        if quote.line_id in by_id
        else Evidence(quote.start, quote.start, EvidenceNote.UNVERIFIED, quote.line_id, None, quote.text)
        for quote in verdict.quotes
    )
    if verdict.verdict is Verdict.UNSURE:
        return result(item, ItemStatus.NEEDS_REVIEW, Reason.JUDGE_UNSURE, quoted, confidence=0.0)
    problems = verify_verdict(verdict, lines, item.evidence_speaker, context.speakers_known, item.min_quotes)
    if problems:
        codes = tuple(sorted({problem.value for problem in problems}))
        return result(item, ItemStatus.NEEDS_REVIEW, Reason.UNVERIFIED_QUOTE, quoted, confidence=0.0, problems=codes)
    if verdict.verdict is Verdict.FAIL and not context.speakers_known:
        return result(item, ItemStatus.NEEDS_REVIEW, Reason.SPEAKER_UNKNOWN, quoted, confidence=MONO_CONFIDENCE)
    status, reason = (
        (ItemStatus.PASS, Reason.JUDGE_PASS)
        if verdict.verdict is Verdict.PASS
        else (ItemStatus.FAIL, Reason.JUDGE_FAIL)
    )
    confidence = 0.8 if context.speakers_known else MONO_CONFIDENCE
    return result(item, status, reason, quoted, confidence=confidence)


def _span(text: str, quote: str) -> tuple[int, int] | None:
    position = text.lower().find(quote.lower().strip())
    return (position, position + len(quote.strip())) if position >= 0 else None

"""Required and forbidden phrases, with timing and ordering.

A required phrase passes on its earliest match by the right speaker, then must meet its timing (``within_seconds``
of the call start, or inside the last ``in_last_seconds``) and its order (``before`` or ``after`` another required
phrase, judged on first matches). A forbidden phrase fails on any match that is not negated; negated matches are
kept as evidence so a reviewer can see that ``tidak dijamin`` was a disclosure, not a promise. On a mono recording
nobody knows who spoke, and a customer may be quoting what they were told, so a forbidden match goes to a reviewer.
"""

from __future__ import annotations

from dataclasses import dataclass

from callqa_shared.speech import MONO_CONFIDENCE

from ...text.phrases import Pattern, PhraseMatch, find_matches
from ...transcript import TranscriptLine
from ..context import CallContext, line_evidence, result
from ..results import Evidence, EvidenceNote, ItemResult, ItemStatus, Reason
from ..schema import ForbiddenPhraseItem, PhraseItem, RequiredPhraseItem

REQUIRED_NEGATION_WINDOW = 2


@dataclass(frozen=True, slots=True)
class Hit:
    line: TranscriptLine
    match: PhraseMatch

    @property
    def time(self) -> float:
        return self.line.moment_of(self.match.char_start)

    def evidence(self, note: EvidenceNote) -> Evidence:
        return line_evidence(self.line, note, (self.match.char_start, self.match.char_end))


def phrase_hits(item: PhraseItem, patterns: list[Pattern], context: CallContext) -> list[Hit]:
    window = item.negation_window if isinstance(item, ForbiddenPhraseItem) else REQUIRED_NEGATION_WINDOW
    hits: list[Hit] = []
    for line in context.scoped(item.speaker):
        tokens = context.tokens[line.id]
        hits.extend(Hit(line, match) for match in find_matches(patterns, tokens, item.max_gap, window))
    return sorted(hits, key=lambda hit: hit.time)


def _confidence(context: CallContext) -> float:
    return 1.0 if context.speakers_known else MONO_CONFIDENCE


def anchor(item: RequiredPhraseItem, hits: list[Hit]) -> Hit | None:
    """The match an item is judged on: its last match when it belongs at the end of the call, else its first."""
    affirmed = [hit for hit in hits if not hit.match.negated]
    if not affirmed:
        return None
    return affirmed[-1] if item.in_last_seconds is not None else affirmed[0]


def timing_problem(item: RequiredPhraseItem, hit: Hit, duration: float) -> Reason | None:
    if item.within_seconds is not None and hit.time > item.within_seconds:
        return Reason.LATE
    if item.in_last_seconds is not None and hit.time < duration - item.in_last_seconds:
        return Reason.TOO_EARLY
    return None


def evaluate_required(
    item: RequiredPhraseItem,
    anchors: dict[str, Hit | None],
    references: dict[str, RequiredPhraseItem],
    context: CallContext,
) -> ItemResult:
    """``anchors`` holds every required item's anchor match, so ``before: closing`` compares with the closing
    that counts (an inbound opening often thanks the caller for calling, in the same words as a closing). A
    reference that fails its own timing sets no order: the closing then fails on its own, once."""
    found = anchors[item.id]
    confidence = _confidence(context)
    if found is None:
        return result(item, ItemStatus.FAIL, Reason.MISSING, confidence=confidence)
    evidence = found.evidence(EvidenceNote.MATCH)
    measured = {"at_s": found.time}
    problem = timing_problem(item, found, context.duration)
    if problem is not None:
        return result(item, ItemStatus.FAIL, problem, (evidence,), measured, confidence)
    for reference, must_precede in ((item.before, True), (item.after, False)):
        other = anchors.get(reference) if reference else None
        if other is None or reference is None or timing_problem(references[reference], other, context.duration):
            continue
        if (found.time < other.time) != must_precede:
            pair = (evidence, other.evidence(EvidenceNote.REFERENCE))
            return result(item, ItemStatus.FAIL, Reason.OUT_OF_ORDER, pair, measured, confidence)
    return result(item, ItemStatus.PASS, Reason.FOUND, (evidence,), measured, confidence)


def evaluate_forbidden(item: ForbiddenPhraseItem, hits: list[Hit], context: CallContext) -> ItemResult:
    violations = tuple(hit.evidence(EvidenceNote.VIOLATION) for hit in hits if not hit.match.negated)
    negated = tuple(hit.evidence(EvidenceNote.NEGATED) for hit in hits if hit.match.negated)
    measured = {"violations": float(len(violations))}
    if not violations:
        return result(item, ItemStatus.PASS, Reason.NOT_SAID, negated, measured, _confidence(context))
    if not context.speakers_known:
        return result(item, ItemStatus.NEEDS_REVIEW, Reason.SPEAKER_UNKNOWN, violations, measured, MONO_CONFIDENCE)
    return result(item, ItemStatus.FAIL, Reason.SAID, violations + negated, measured)

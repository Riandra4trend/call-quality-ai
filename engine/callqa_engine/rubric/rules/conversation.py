"""Dead air, talk ratio and interruptions.

Dead air is a silence longer than the limit where nobody speaks. A silence that follows an announced hold (the
agent said ``mohon ditunggu`` just before it) is a hold, not dead air, up to ``max_hold_seconds``. Talk ratio and
interruptions need to know who spoke, so on a mono recording they are not scored rather than guessed.
"""

from __future__ import annotations

from callqa_shared.speech import Speaker, TimeSpan

from ...metrics import agent_share, find_interruptions, silences
from ...text.phrases import Pattern, find_matches
from ...transcript import TranscriptLine
from ..context import CallContext, line_evidence, result
from ..results import Evidence, EvidenceNote, ItemResult, ItemStatus, Reason
from ..schema import DeadAirItem, InterruptionItem, Scope, TalkRatioItem

HOLD_ANNOUNCE_WINDOW_S = 6.0
HOLD_PHRASE_GAP = 1


def _gaps(context: CallContext) -> list[TimeSpan]:
    if context.regions:
        return silences(context.regions)
    spans = sorted((TimeSpan(line.start, line.end) for line in context.lines), key=lambda span: span.start)
    gaps: list[TimeSpan] = []
    reach = spans[0].end if spans else 0.0
    for span in spans[1:]:
        if span.start > reach:
            gaps.append(TimeSpan(reach, span.start))
        reach = max(reach, span.end)
    return gaps


def _hold_announcement(gap: TimeSpan, patterns: list[Pattern], context: CallContext) -> TranscriptLine | None:
    for line in reversed(context.scoped(Scope.AGENT)):
        if line.end > gap.start + 0.5 or line.end < gap.start - HOLD_ANNOUNCE_WINDOW_S:
            continue
        if any(not match.negated for match in find_matches(patterns, context.tokens[line.id], HOLD_PHRASE_GAP)):
            return line
    return None


def evaluate_dead_air(item: DeadAirItem, holds: list[Pattern], context: CallContext) -> ItemResult:
    dead: list[Evidence] = []
    held: list[Evidence] = []
    for gap in _gaps(context):
        if gap.duration <= item.max_seconds:
            continue
        announcement = _hold_announcement(gap, holds, context) if holds else None
        if announcement is not None and gap.duration <= item.max_hold_seconds:
            held.append(
                Evidence(
                    gap.start, gap.end, EvidenceNote.HOLD, announcement.id, announcement.speaker, announcement.text
                )
            )
        else:
            dead.append(Evidence(gap.start, gap.end, EvidenceNote.SILENCE))
    longest = max((evidence.end - evidence.start for evidence in dead), default=0.0)
    measured = {"longest_s": round(longest, 2), "dead_air_count": float(len(dead)), "holds": float(len(held))}
    if dead:
        return result(item, ItemStatus.FAIL, Reason.DEAD_AIR, tuple(dead + held), measured)
    return result(item, ItemStatus.PASS, Reason.WITHIN_LIMIT, tuple(held), measured)


def evaluate_talk_ratio(item: TalkRatioItem, context: CallContext) -> ItemResult:
    share = agent_share(context.regions) if context.speakers_known else None
    if share is None:
        return result(item, ItemStatus.NOT_APPLICABLE, Reason.MONO_RECORDING)
    measured = {"agent_share": share}
    if share > item.max_share:
        return result(item, ItemStatus.FAIL, Reason.AGENT_DOMINATES, measured=measured)
    if share < item.min_share:
        return result(item, ItemStatus.FAIL, Reason.AGENT_TOO_QUIET, measured=measured)
    return result(item, ItemStatus.PASS, Reason.BALANCED, measured=measured)


def evaluate_interruptions(item: InterruptionItem, backchannels: frozenset[str], context: CallContext) -> ItemResult:
    if not context.speakers_known:
        return result(item, ItemStatus.NOT_APPLICABLE, Reason.MONO_RECORDING)
    found = find_interruptions(context.lines, Speaker.AGENT, item.min_overlap_seconds, backchannels)
    by_id = {line.id: line for line in context.lines}
    evidence = tuple(line_evidence(by_id[event.line_id], EvidenceNote.INTERRUPTION) for event in found)
    measured = {"count": float(len(found))}
    if len(found) > item.max_count:
        return result(item, ItemStatus.FAIL, Reason.TOO_MANY_INTERRUPTIONS, evidence, measured)
    return result(item, ItemStatus.PASS, Reason.WITHIN_LIMIT, evidence, measured)

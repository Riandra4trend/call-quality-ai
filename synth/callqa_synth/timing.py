"""Timing a script word by word, and the reference labels that depend on timing.

Word durations follow syllable counts (Indonesian spelling is close to its sound, so vowel groups are a fair
syllable count) at a speaking rate drawn per speaker. The same word timings drive the rendered audio and the
fixture transcript, so the fake recogniser's timestamps line up with the sound the voice activity detector hears.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass

from callqa_engine.asr.fixture import FixtureTranscript, FixtureUtterance, FixtureWord
from callqa_engine.rubric.results import ItemStatus
from callqa_engine.rubric.schema import DeadAirItem, InterruptionItem, RequiredPhraseItem, Rubric, TalkRatioItem
from callqa_shared.speech import Speaker, TimeSpan, merge_spans

from .script import Mark, Script

AGENT_RATE = (5.4, 6.2)
CUSTOMER_RATE = (4.8, 5.8)
NATURAL_GAP_S = (0.3, 0.9)
HOLD_S = (16.0, 38.0)
LEADING_S = 0.4
TRAILING_S = (0.8, 1.6)
COMMA_PAUSE_S = 0.16
SENTENCE_PAUSE_S = 0.24
WORD_GAP_S = 0.04
MIN_OVERLAP_START_S = 0.5
DIGIT_SYLLABLES = 1.8
HUMMED_SYLLABLES = 2
GREETING_WORDS = re.compile(r"^(selamat|pagi|siang|sore|malam)\b", re.IGNORECASE)
_VOWEL_GROUP = re.compile(r"ai|au|oi|[aiueo]")


@dataclass(frozen=True, slots=True)
class Timing:
    fixture: FixtureTranscript
    duration: float


def syllables(word: str) -> int:
    digits = sum(character.isdigit() for character in word)
    if digits:
        return max(1, round(digits * DIGIT_SYLLABLES))
    return len(_VOWEL_GROUP.findall(word.lower())) or HUMMED_SYLLABLES


def _words(text: str, start: float, rate: float, rng: random.Random) -> list[FixtureWord]:
    words: list[FixtureWord] = []
    cursor = start
    for token in text.split():
        length = syllables(token) / rate * rng.uniform(0.9, 1.1)
        words.append(FixtureWord(text=token, start=round(cursor, 3), end=round(cursor + length, 3)))
        cursor += length
        if token.endswith((",", ";")):
            cursor += COMMA_PAUSE_S
        elif token.endswith((".", "?", "!")):
            cursor += SENTENCE_PAUSE_S
        else:
            cursor += WORD_GAP_S
    return words


def time_script(script: Script, call_id: str, rng: random.Random) -> Timing:
    rates = {Speaker.AGENT: rng.uniform(*AGENT_RATE), Speaker.CUSTOMER: rng.uniform(*CUSTOMER_RATE)}
    utterances: list[FixtureUtterance] = []
    speech_end, previous_start, hold_pending = LEADING_S, 0.0, False
    for turn in script.turns:
        if turn.overlap > 0:
            start = max(previous_start + MIN_OVERLAP_START_S, speech_end - turn.overlap)
        else:
            gap = turn.gap if turn.gap is not None else rng.uniform(*(HOLD_S if hold_pending else NATURAL_GAP_S))
            start = speech_end + gap
        hold_pending = turn.hold
        words = _words(turn.text, start, rates[turn.speaker], rng)
        utterances.append(
            FixtureUtterance(
                speaker=turn.speaker,
                start=words[0].start,
                end=words[-1].end,
                text=turn.text,
                confidence=round(rng.uniform(0.86, 0.97), 3),
                words=tuple(words),
            )
        )
        speech_end, previous_start = max(speech_end, words[-1].end), start
    duration = round(speech_end + rng.uniform(*TRAILING_S), 3)
    return Timing(FixtureTranscript(call_id=call_id, utterances=tuple(utterances)), duration)


def _required(rubric: Rubric, item_id: str) -> RequiredPhraseItem:
    item = rubric.item(item_id)
    if not isinstance(item, RequiredPhraseItem):
        raise TypeError(f"{item_id} is not a required phrase item")
    return item


def _greeting_time(utterance: FixtureUtterance) -> float:
    return next((word.start for word in utterance.words if GREETING_WORDS.match(word.text)), utterance.start)


def _talk(utterances: tuple[FixtureUtterance, ...], speaker: Speaker) -> float:
    spans = merge_spans([TimeSpan(item.start, item.end) for item in utterances if item.speaker is speaker])
    return sum(span.duration for span in spans)


def _dead_air(script: Script, timing: Timing, limit: float) -> bool:
    utterances = timing.fixture.utterances
    reach = utterances[0].end
    for index in range(1, len(utterances)):
        utterance = utterances[index]
        announced = any(turn.hold for turn in script.turns[max(0, index - 1) : index])
        if utterance.start - reach > limit and not announced:
            return True
        reach = max(reach, utterance.end)
    return False


def timed_labels(script: Script, timing: Timing, rubric: Rubric) -> dict[str, ItemStatus]:
    """Labels a human would give after listening: on time or late, dead air, balance, interruptions."""
    utterances = timing.fixture.utterances
    labels: dict[str, ItemStatus] = {}

    def settle(item_id: str, mark: Mark, on_time: bool) -> None:
        if script.labels.get(item_id) is ItemStatus.PASS:
            labels[item_id] = ItemStatus.PASS if mark in script.marks and on_time else ItemStatus.FAIL

    greeting, introduction = _required(rubric, "greeting"), _required(rubric, "introduction")
    verification, closing = _required(rubric, "identity-verification"), _required(rubric, "closing")
    marks = script.marks
    if Mark.GREETING in marks:
        settle(
            "greeting",
            Mark.GREETING,
            _greeting_time(utterances[marks[Mark.GREETING]]) <= (greeting.within_seconds or 0),
        )
    if Mark.INTRODUCTION in marks:
        settle(
            "introduction",
            Mark.INTRODUCTION,
            utterances[marks[Mark.INTRODUCTION]].start <= (introduction.within_seconds or 0),
        )
    if Mark.VERIFICATION in marks:
        settle(
            "identity-verification",
            Mark.VERIFICATION,
            utterances[marks[Mark.VERIFICATION]].start <= (verification.within_seconds or 0),
        )
    if Mark.CLOSING in marks:
        settle(
            "closing",
            Mark.CLOSING,
            utterances[marks[Mark.CLOSING]].start >= timing.duration - (closing.in_last_seconds or 0),
        )
    dead_air, talk_ratio, interruptions = (
        rubric.item("dead-air"),
        rubric.item("talk-ratio"),
        rubric.item("interruptions"),
    )
    if isinstance(dead_air, DeadAirItem):
        labels["dead-air"] = ItemStatus.FAIL if _dead_air(script, timing, dead_air.max_seconds) else ItemStatus.PASS
    if isinstance(talk_ratio, TalkRatioItem):
        agent, customer = _talk(utterances, Speaker.AGENT), _talk(utterances, Speaker.CUSTOMER)
        share = agent / (agent + customer)
        balanced = talk_ratio.min_share <= share <= talk_ratio.max_share
        labels["talk-ratio"] = ItemStatus.PASS if balanced else ItemStatus.FAIL
    if isinstance(interruptions, InterruptionItem):
        count = sum(1 for turn in script.turns if turn.interruption)
        labels["interruptions"] = ItemStatus.PASS if count <= interruptions.max_count else ItemStatus.FAIL
    return labels

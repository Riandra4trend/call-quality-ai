from __future__ import annotations

import random

import pytest
from synth_support import rubric

from callqa_engine.redaction.classify import is_mobile_number, luhn_valid, nik_structure_valid
from callqa_engine.redaction.spoken import digit_runs
from callqa_engine.rubric.results import ItemStatus
from callqa_shared.speech import Speaker
from callqa_synth.cast import make_cast, time_of_day
from callqa_synth.defects import CALIBRATION_RATES, DefectRates, Flags, draw_flags
from callqa_synth.people import AGENTS
from callqa_synth.pii import fictional_card, fictional_nik, fictional_phone, spoken_digits
from callqa_synth.scenario import build_script
from callqa_synth.script import CallType, Mark
from callqa_synth.timing import syllables, time_script, timed_labels


def test_fictional_numbers_have_the_structure_they_claim() -> None:
    rng = random.Random(1)
    for _ in range(50):
        card, nik, phone = fictional_card(rng), fictional_nik(rng, female=True), fictional_phone(rng)
        assert card.startswith("400000") and luhn_valid(card)
        assert nik.startswith("329999") and nik_structure_valid(nik) and int(nik[6:8]) > 40
        assert phone.startswith("081200000") and is_mobile_number(phone)


def test_spoken_digits_read_back_to_the_same_number() -> None:
    rng = random.Random(2)
    nik = fictional_nik(rng, female=False)
    assert [run.digits for run in digit_runs(spoken_digits(nik, rng))[1]] == [nik]


def cast_for(call_type: CallType, seed: int = 3):
    rng = random.Random(seed)
    return make_cast(AGENTS[0], call_type, 9, rng)


@pytest.mark.parametrize("call_type", list(CallType))
def test_every_call_type_labels_every_rubric_item(call_type: CallType) -> None:
    script = build_script(call_type, cast_for(call_type), Flags())
    timing = time_script(script, "cq_test", random.Random(4))
    labels = {**script.labels, **timed_labels(script, timing, rubric())}
    assert set(labels) == {item.id for item in rubric().items}
    assert script.turns[0].speaker is Speaker.AGENT
    assert Mark.CLOSING in script.marks


def test_a_clean_inbound_call_passes_every_applicable_label() -> None:
    script = build_script(CallType.CARD_BILLING, cast_for(CallType.CARD_BILLING), Flags())
    timing = time_script(script, "cq_test", random.Random(5))
    labels = {**script.labels, **timed_labels(script, timing, rubric())}
    assert set(labels.values()) == {ItemStatus.PASS, ItemStatus.NOT_APPLICABLE}


def test_defect_flags_change_the_labels() -> None:
    flags = Flags(otp_request=True, no_closing=True, interruptions=True)
    script = build_script(CallType.MOBILE_BANKING, cast_for(CallType.MOBILE_BANKING), flags)
    timing = time_script(script, "cq_test", random.Random(6))
    labels = {**script.labels, **timed_labels(script, timing, rubric())}
    assert labels["no-otp-request"] is ItemStatus.FAIL
    assert labels["closing"] is ItemStatus.FAIL
    assert labels["interruptions"] is ItemStatus.FAIL
    assert sum(turn.interruption for turn in script.turns) == 2


def test_a_late_greeting_is_late_by_its_timing() -> None:
    script = build_script(CallType.CARD_BLOCK, cast_for(CallType.CARD_BLOCK), Flags(late_greeting=True))
    timing = time_script(script, "cq_test", random.Random(7))
    greeting = timing.fixture.utterances[script.marks[Mark.GREETING]]
    expected = ItemStatus.PASS if greeting.words[3].start <= 15 else ItemStatus.FAIL
    assert timed_labels(script, timing, rubric())["greeting"] is expected


def test_flags_respect_call_types_and_exclusive_groups() -> None:
    rng = random.Random(8)
    always = DefectRates(**dict.fromkeys(DefectRates.__dataclass_fields__, 1.0))
    flags = draw_flags(always, CallType.CARD_BILLING, rng)
    assert not flags.otp_request and not flags.threat and not flags.promise
    assert sum([flags.late_greeting, flags.informal_greeting, flags.no_greeting]) == 1
    assert draw_flags(always, CallType.MOBILE_BANKING, rng).otp_request
    assert draw_flags(CALIBRATION_RATES, CallType.COLLECTION, random.Random(9)) == draw_flags(
        CALIBRATION_RATES, CallType.COLLECTION, random.Random(9)
    )


def test_timing_follows_syllables_and_holds() -> None:
    assert syllables("selamat") == 3
    assert syllables("dua") == 2
    assert syllables("Hmm.") == 2
    assert syllables("0812") == 7
    script = build_script(CallType.CLAIM_STATUS, cast_for(CallType.CLAIM_STATUS), Flags())
    timing = time_script(script, "cq_test", random.Random(10))
    utterances = timing.fixture.utterances
    for utterance in utterances:
        assert all(a.end <= b.start for a, b in zip(utterance.words, utterance.words[1:], strict=False))
    hold = next(index for index, turn in enumerate(script.turns) if turn.hold)
    assert utterances[hold + 1].start - utterances[hold].end >= 16.0
    assert timing.duration > utterances[-1].end


def test_time_of_day_greeting() -> None:
    assert [time_of_day(hour) for hour in (8, 12, 16, 19)] == ["pagi", "siang", "sore", "malam"]

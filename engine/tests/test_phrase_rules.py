from __future__ import annotations

from engine_support import AGENT, CUSTOMER, context, demo_rubric, line

from callqa_engine.rubric.engine import RubricEngine
from callqa_engine.rubric.results import EvidenceNote, ItemResult, ItemStatus, Reason
from callqa_shared.speech import ChannelLayout

OPENING = line(1, AGENT, 1.0, 6.0, "Selamat pagi, dengan saya Rina dari Bank Kenari, ada yang bisa dibantu?")
DISCLOSURE = line(2, AGENT, 7.0, 10.0, "Mohon maaf Pak, panggilan ini direkam untuk peningkatan layanan.")
CUSTOMER_ASK = line(3, CUSTOMER, 11.0, 15.0, "Saya mau tanya tagihan kartu kredit saya.")
VERIFY = line(4, AGENT, 16.0, 20.0, "Baik, boleh saya verifikasi tanggal lahir Bapak?")
CLOSING = line(9, AGENT, 112.0, 117.0, "Terima kasih telah menghubungi Bank Kenari, selamat pagi.")


def item(lines: list, item_id: str, **options: object) -> ItemResult:
    scorecard = RubricEngine(demo_rubric()).score(context(lines, duration=120.0, **options))
    return next(result for result in scorecard.items if result.item_id == item_id)


def test_greeting_inside_fifteen_seconds_passes_with_its_words_highlighted() -> None:
    result = item([OPENING, CLOSING], "greeting")
    assert (result.status, result.reason) == (ItemStatus.PASS, Reason.FOUND)
    evidence = result.evidence[0]
    assert evidence.line_id == "L001"
    assert evidence.highlight is not None
    assert evidence.quote[evidence.highlight[0] : evidence.highlight[1]] == "Selamat pagi"


def test_a_late_greeting_fails_with_its_time() -> None:
    late = line(1, AGENT, 18.0, 22.0, "Selamat pagi, dengan saya Rina.")
    result = item([CUSTOMER_ASK, late, CLOSING], "greeting")
    assert (result.status, result.reason) == (ItemStatus.FAIL, Reason.LATE)
    assert result.measured["at_s"] == 18.0


def test_a_greeting_by_the_customer_does_not_count() -> None:
    caller = line(1, CUSTOMER, 0.5, 2.0, "Selamat pagi Mbak.")
    result = item([caller, line(9, AGENT, 112.0, 117.0, "Terima kasih telah menghubungi Bank Kenari.")], "greeting")
    assert (result.status, result.reason) == (ItemStatus.FAIL, Reason.MISSING)


def test_disclosure_after_the_closing_is_out_of_order() -> None:
    late_disclosure = line(10, AGENT, 118.0, 119.0, "Oh ya, panggilan ini direkam.")
    result = item([OPENING, CLOSING, late_disclosure], "recording-disclosure")
    assert (result.status, result.reason) == (ItemStatus.FAIL, Reason.OUT_OF_ORDER)
    assert [evidence.note for evidence in result.evidence] == [EvidenceNote.MATCH, EvidenceNote.REFERENCE]


def test_disclosure_before_closing_passes() -> None:
    assert item([OPENING, DISCLOSURE, CLOSING], "recording-disclosure").status is ItemStatus.PASS


def test_a_closing_in_the_middle_of_the_call_is_too_early() -> None:
    early = line(5, AGENT, 40.0, 44.0, "Terima kasih telah menghubungi kami.")
    result = item([OPENING, early, line(6, CUSTOMER, 100.0, 110.0, "Oke.")], "closing")
    assert (result.status, result.reason) == (ItemStatus.FAIL, Reason.TOO_EARLY)


def test_a_promise_fails_and_a_disclosure_does_not() -> None:
    promise = line(5, AGENT, 30.0, 35.0, "Tenang Pak, pinjamannya pasti cair minggu ini.")
    disclosure = line(6, AGENT, 40.0, 45.0, "Perlu diingat dana ini tidak dijamin cair sebelum verifikasi.")
    failed = item([OPENING, promise, disclosure, CLOSING], "no-misleading-promise", call_type="loan_offer")
    assert (failed.status, failed.reason) == (ItemStatus.FAIL, Reason.SAID)
    assert [evidence.note for evidence in failed.evidence] == [EvidenceNote.VIOLATION, EvidenceNote.NEGATED]
    passed = item([OPENING, disclosure, CLOSING], "no-misleading-promise", call_type="loan_offer")
    assert (passed.status, passed.reason) == (ItemStatus.PASS, Reason.NOT_SAID)


def test_asking_for_an_otp_fails_a_critical_item() -> None:
    ask = line(5, AGENT, 30.0, 35.0, "Boleh Bapak sebutkan kode OTP yang masuk?")
    scorecard = RubricEngine(demo_rubric()).score(context([OPENING, DISCLOSURE, ask, CLOSING], duration=120.0))
    result = next(result for result in scorecard.items if result.item_id == "no-otp-request")
    assert result.status is ItemStatus.FAIL
    assert scorecard.critical_failed


def test_on_mono_a_forbidden_phrase_goes_to_a_reviewer() -> None:
    quoted = line(5, CUSTOMER, 30.0, 35.0, "Kata sales kemarin pasti disetujui.")
    result = item([OPENING, quoted, CLOSING], "no-misleading-promise", layout=ChannelLayout.MONO)
    assert (result.status, result.reason) == (ItemStatus.NEEDS_REVIEW, Reason.SPEAKER_UNKNOWN)
    assert result.confidence < 1.0


def test_items_for_other_call_types_do_not_apply() -> None:
    result = item([OPENING, CLOSING], "investment-risk-disclosure", call_type="card_billing")
    assert (result.status, result.reason) == (ItemStatus.NOT_APPLICABLE, Reason.NOT_FOR_CALL_TYPE)


def test_identity_verification_is_found_in_the_agent_line() -> None:
    assert item([OPENING, VERIFY, CLOSING], "identity-verification").status is ItemStatus.PASS


def test_an_opening_that_thanks_the_caller_is_not_the_closing() -> None:
    opening = line(1, AGENT, 1.0, 6.0, "Selamat pagi, terima kasih telah menghubungi Kenari Care, dengan saya Rina.")
    assert item([opening, DISCLOSURE, CLOSING], "recording-disclosure").status is ItemStatus.PASS
    assert item([opening, DISCLOSURE, CLOSING], "closing").evidence[0].line_id == "L009"


def test_the_usual_indonesian_introduction_counts() -> None:
    opening = line(1, AGENT, 1.0, 5.0, "Kenari Care, dengan Rina, ada yang bisa dibantu?")
    assert item([opening, CLOSING], "introduction").status is ItemStatus.PASS


def test_a_closing_that_fails_its_own_timing_sets_no_order() -> None:
    opening = line(1, AGENT, 1.0, 6.0, "Selamat pagi, terima kasih telah menghubungi Kenari Care, dengan saya Rina.")
    ending = line(9, AGENT, 112.0, 117.0, "Baik Pak, kalau begitu sampai di sini dulu.")
    lines = [opening, DISCLOSURE, ending]
    assert item(lines, "recording-disclosure").status is ItemStatus.PASS
    assert item(lines, "closing").reason is Reason.TOO_EARLY


def test_asking_who_is_calling_is_not_an_introduction() -> None:
    lines = [line(1, AGENT, 1.0, 5.0, "Selamat pagi, Kenari Care. Dengan Bapak siapa saya berbicara?"), CLOSING]
    assert item(lines, "introduction").status is ItemStatus.FAIL

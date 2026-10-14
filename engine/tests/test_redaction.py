from __future__ import annotations

import pytest
from engine_support import AGENT, CUSTOMER, segment

from callqa_engine.redaction.classify import Context, classify, is_mobile_number, luhn_valid, nik_structure_valid
from callqa_engine.redaction.classify import nearest_context as context_of
from callqa_engine.redaction.redact import redact
from callqa_engine.redaction.timing import SPREAD_PAD_S, WORD_PAD_S
from callqa_engine.transcript import PLACEHOLDER, PiiKind

TEST_CARD = "4111111111111111"
FICTIONAL_NIK = "3299995501900001"


def test_luhn_checksum() -> None:
    assert luhn_valid(TEST_CARD)
    assert luhn_valid("5555555555554444")
    assert not luhn_valid("4111111111111112")
    assert not luhn_valid("41a1")


def test_nik_structure_accepts_the_female_day_offset() -> None:
    assert nik_structure_valid(FICTIONAL_NIK)
    assert nik_structure_valid("3299991501900001")
    assert not nik_structure_valid("9999991501900001")
    assert not nik_structure_valid("3299993501900001")
    assert not nik_structure_valid("3299991513900001")
    assert not nik_structure_valid("3299991501900000")


def test_mobile_numbers() -> None:
    assert is_mobile_number("081200000001")
    assert is_mobile_number("6281200000001")
    assert not is_mobile_number("0212345678")


@pytest.mark.parametrize(
    ("digits", "context", "kind", "checksum"),
    [
        ("482913", Context.OTP, PiiKind.OTP, None),
        (FICTIONAL_NIK, Context.NIK, PiiKind.NIK, None),
        ("4111111111111112", Context.CARD, PiiKind.CARD, False),
        (TEST_CARD, None, PiiKind.CARD, True),
        ("02150000001", Context.PHONE, PiiKind.PHONE, None),
        ("081200000001", None, PiiKind.PHONE, None),
        ("7000123456", Context.ACCOUNT, PiiKind.ACCOUNT, None),
        (FICTIONAL_NIK, None, PiiKind.NIK, None),
        ("12345678", None, PiiKind.NUMBER, None),
        ("123456", None, None, None),
        ("2026", Context.CARD, None, None),
    ],
)
def test_labels(digits: str, context: Context | None, kind: PiiKind | None, checksum: bool | None) -> None:
    assert classify(digits, context) == (kind, checksum)


def test_nearest_keyword_wins_and_ktp_spelled_out_is_an_id() -> None:
    assert context_of(["nomor", "rekening", "atau", "kartu"]) is Context.CARD
    assert context_of(["nomor", "kartu", "tanda", "penduduk"]) is Context.NIK
    assert context_of(["boleh", "disebutkan"]) is None


def test_redacted_lines_hold_placeholders_and_no_digits() -> None:
    result = redact([segment(CUSTOMER, 10.0, 16.0, f"NIK saya {FICTIONAL_NIK} Pak")])
    line = result.lines[0]
    assert line.text == "NIK saya [NIK] Pak"
    mark = line.redactions[0]
    assert line.text[mark.start : mark.end] == PLACEHOLDER[PiiKind.NIK]
    assert FICTIONAL_NIK not in line.text
    assert result.count(PiiKind.NIK) == 1


def test_a_misheard_card_number_is_still_redacted() -> None:
    result = redact([segment(CUSTOMER, 0.0, 6.0, "nomor kartunya 4111 1111 1111 1112")])
    assert result.lines[0].text == "nomor kartunya [CARD]"
    assert result.lines[0].redactions[0].checksum is False


def test_the_agents_question_gives_the_customers_number_its_label() -> None:
    result = redact(
        [
            segment(AGENT, 0.0, 3.0, "Boleh disebutkan kode OTP yang masuk?"),
            segment(CUSTOMER, 3.5, 6.0, "empat delapan dua sembilan satu tiga"),
        ]
    )
    assert result.lines[1].text == "[OTP]"
    assert result.lines[1].redactions[0].kind is PiiKind.OTP


def test_a_number_read_across_two_segments_is_joined() -> None:
    result = redact(
        [
            segment(CUSTOMER, 0.0, 4.0, "nomor kartu saya 4111 1111"),
            segment(CUSTOMER, 5.0, 8.0, "1111 1111"),
        ]
    )
    assert result.lines[0].text == "nomor kartu saya [CARD]"
    assert result.lines[1].text == "[CARD]"
    assert all(line.redactions[0].checksum is True for line in result.lines)


def test_amounts_dates_and_short_numbers_stay() -> None:
    text = "tagihan Rp 2.500.000 jatuh tempo tanggal 25, cicilan dua juta"
    assert redact([segment(AGENT, 0.0, 5.0, text)]).lines[0].text == text


def test_spoken_digits_are_redacted() -> None:
    text = "nomor HP saya nol delapan satu dua nol nol nol nol nol nol nol satu"
    result = redact([segment(CUSTOMER, 0.0, 6.0, text)])
    assert result.lines[0].text == "nomor HP saya [PHONE]"


def test_audio_spans_follow_word_timestamps_with_padding() -> None:
    raw = segment(CUSTOMER, 10.0, 14.0, f"NIK saya {FICTIONAL_NIK} Pak")
    span = redact([raw]).spans[0]
    number = raw.words[2]
    assert span.kind is PiiKind.NIK
    assert span.start == pytest.approx(number.start - WORD_PAD_S)
    assert span.end == pytest.approx(number.end + WORD_PAD_S)
    assert span.line_id == "L001"


def test_without_word_timestamps_the_span_is_spread_and_wider() -> None:
    raw = segment(CUSTOMER, 10.0, 14.0, f"NIK saya {FICTIONAL_NIK} Pak", with_words=False)
    span = redact([raw]).spans[0]
    share_start = raw.text.index(FICTIONAL_NIK) / len(raw.text)
    assert span.start == pytest.approx(10.0 + 4.0 * share_start - SPREAD_PAD_S, abs=0.01)
    assert span.end <= 14.0 + SPREAD_PAD_S


def test_lines_are_ordered_and_numbered() -> None:
    result = redact([segment(CUSTOMER, 5.0, 6.0, "iya"), segment(AGENT, 1.0, 3.0, "selamat pagi")])
    assert [(line.id, line.speaker) for line in result.lines] == [("L001", AGENT), ("L002", CUSTOMER)]


def test_keywords_with_the_nya_suffix_still_label() -> None:
    assert context_of(["nomor", "polisnya"]) is Context.ACCOUNT
    assert context_of(["nomor", "kartunya"]) is Context.CARD

from __future__ import annotations

import pytest

from callqa_engine.redaction.spoken import digit_runs


def runs(text: str) -> list[tuple[str, bool]]:
    return [(run.digits, run.amount) for run in digit_runs(text)[1]]


@pytest.mark.parametrize(
    ("text", "digits"),
    [
        ("nol delapan satu dua", "0812"),
        ("kosong delapan satu tiga", "0813"),
        ("dua puluh tiga", "23"),
        ("sebelas", "11"),
        ("dua belas", "12"),
        ("sepuluh", "10"),
        ("seratus dua puluh lima", "125"),
        ("tiga ratus", "300"),
        ("0812 tiga empat", "081234"),
        ("4111-1111-1111-1111", "4111111111111111"),
    ],
)
def test_spoken_and_written_numbers_become_digits(text: str, digits: str) -> None:
    assert runs(text) == [(digits, False)]


def test_fillers_and_separators_do_not_break_a_number() -> None:
    assert runs("empat satu satu satu, eh, satu satu satu satu strip dua dua") == [("4111111122", False)]


def test_ordinary_words_break_a_number() -> None:
    assert runs("tiga hari kerja lalu nomor 0812 0000 0001 dan 0813") == [
        ("3", False),
        ("081200000001", False),
        ("0813", False),
    ]


def test_amounts_are_marked() -> None:
    assert runs("tagihan Rp 2.500.000") == [("2500000", True)]
    assert runs("sekitar dua juta lima ratus ribu") == [("2", True), ("500", True)]
    assert runs("cicilan 150 ribu per bulan") == [("150", True)]


def test_offsets_cover_the_spoken_words() -> None:
    text = "NIK saya tiga dua sembilan sembilan ya"
    run = digit_runs(text)[1][0]
    assert text[run.start : run.end] == "tiga dua sembilan sembilan"


def test_text_without_numbers_has_no_runs() -> None:
    assert runs("selamat pagi, ada yang bisa saya bantu?") == []

from __future__ import annotations

from callqa_engine.asr.loops import collapse_loops
from callqa_engine.transcript import Word


def words(text: str, step: float = 0.3) -> list[Word]:
    return [
        Word(token, round(index * step, 3), round((index + 1) * step, 3)) for index, token in enumerate(text.split())
    ]


def joined(found: tuple[Word, ...]) -> str:
    return " ".join(word.text for word in found)


def test_a_word_repeated_until_the_window_ends_keeps_one_occurrence() -> None:
    found, looped = collapse_loops(words("Nomor kartunya empat " + "adis " * 200))
    assert looped
    assert joined(found) == "Nomor kartunya empat adis"


def test_digits_read_one_by_one_are_not_a_loop() -> None:
    card = "empat satu satu satu, satu satu satu satu, satu satu satu satu, satu satu satu satu."
    found, looped = collapse_loops(words(card))
    assert not looped
    assert joined(found) == card


def test_a_phrase_loop_is_cut_but_ordinary_repetition_is_kept() -> None:
    found, looped = collapse_loops(words("Terima kasih " * 9 + "selamat siang"))
    assert looped
    assert joined(found) == "Terima kasih selamat siang"
    assert collapse_loops(words("iya iya iya, terima kasih terima kasih"))[1] is False


def test_the_words_kept_keep_their_own_times() -> None:
    found, _ = collapse_loops(words("halo " + "tes satu dua " * 8 + "selesai"))
    assert [(word.text, word.start) for word in found] == [
        ("halo", 0.0),
        ("tes", 0.3),
        ("satu", 0.6),
        ("dua", 0.9),
        ("selesai", 7.5),
    ]

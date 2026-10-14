from __future__ import annotations

import pytest

from callqa_engine.text.normalise import canonical_text, canonical_word, tokenize
from callqa_engine.text.phrases import PhraseError, compile_phrases, find_matches


def words(text: str) -> list[str]:
    return [token.text for token in tokenize(text)]


def test_informal_forms_and_fillers_are_normalised() -> None:
    assert canonical_text("Eh, makasih ya Pak, udah gak ada lagi") == "terima kasih ya bapak sudah tidak ada lagi"
    assert canonical_text("Slamat pagi, terimakasih") == "selamat pagi terima kasih"


def test_tokens_keep_their_place_in_the_original_text() -> None:
    text = "Baik, makasih Bu Rina."
    tokens = tokenize(text)
    assert [token.text for token in tokens] == ["baik", "terima", "kasih", "ibu", "rina"]
    assert text[tokens[1].start : tokens[1].end] == "makasih"
    assert tokens[1].start == tokens[2].start


def test_placeholders_become_one_marked_token() -> None:
    assert words("NIK saya [NIK] ya") == ["nik", "saya", "#nik", "ya"]


def test_hyphenated_words() -> None:
    assert canonical_word("KTP-nya") == ("ktpnya",)
    assert canonical_word("masing-masing") == ("masing-masing",)
    assert canonical_word("e-mail") == ("e", "mail")


def match_texts(
    phrases: list[str], text: str, max_gap: int = 0, synonyms: dict[str, list[str]] | None = None
) -> list[str]:
    patterns = compile_phrases(phrases, synonyms)
    return [text[match.char_start : match.char_end] for match in find_matches(patterns, tokenize(text), max_gap)]


def test_alternatives_prefixes_and_any_word() -> None:
    assert match_texts(["selamat pagi|siang|sore"], "Halo, selamat siang Pak") == ["selamat siang"]
    assert match_texts(["nomor kartu*"], "boleh nomor kartunya") == ["nomor kartunya"]
    assert match_texts(["saya _ dari"], "saya Rina dari Bank Kenari") == ["saya Rina dari"]


def test_gaps_allow_names_between_words() -> None:
    assert match_texts(["saya dari"], "saya Rina Kartika dari", max_gap=2) == ["saya Rina Kartika dari"]
    assert match_texts(["saya dari"], "saya Rina Kartika dari", max_gap=1) == []


def test_synonym_groups_expand() -> None:
    synonyms = {"terima_kasih": ["terima kasih", "terima kasih banyak"]}
    found = match_texts(["@terima_kasih telah menghubungi"], "Makasih banyak telah menghubungi kami", 0, synonyms)
    assert found == ["Makasih banyak telah menghubungi"]


def test_negation_separates_a_promise_from_a_disclosure() -> None:
    patterns = compile_phrases(["dijamin"])
    promise = find_matches(patterns, tokenize("pinjamannya pasti dijamin cair besok"))
    disclosure = find_matches(patterns, tokenize("hasil investasi tidak dijamin ya Pak"))
    assert [match.negated for match in promise] == [False]
    assert [match.negated for match in disclosure] == [True]


def test_exact_words_tell_dijamin_from_jaminan() -> None:
    assert match_texts(["dijamin"], "dengan jaminan BPKB motor Bapak") == []


def test_overlapping_matches_keep_the_earliest() -> None:
    assert match_texts(["terima kasih", "kasih telah"], "terima kasih telah menelepon") == ["terima kasih"]


def test_bad_patterns_are_refused() -> None:
    with pytest.raises(PhraseError, match="unknown synonym group"):
        compile_phrases(["@missing kata"])
    with pytest.raises(PhraseError, match="one word"):
        compile_phrases(["makasih|halo"])

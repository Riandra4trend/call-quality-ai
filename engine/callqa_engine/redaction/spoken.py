"""Digit runs in Indonesian speech: numerals and spoken numbers joined into one digit string with its span.

Customers read numbers digit by digit (``nol delapan satu dua``), in groups (``dua puluh tiga``), mixed with
numerals from the recogniser (``0812 tiga empat``), and with fillers and separators between groups (``eh``,
``strip``). A run stops at any other word. Amounts are not personal data, so a run next to ``ribu``, ``juta`` or
``rupiah`` is marked as an amount and left alone.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from ..text.normalise import fold

UNITS = {
    "nol": 0,
    "kosong": 0,
    "satu": 1,
    "dua": 2,
    "tiga": 3,
    "empat": 4,
    "lima": 5,
    "enam": 6,
    "tujuh": 7,
    "delapan": 8,
    "sembilan": 9,
}
TEN = "sepuluh"
ELEVEN = "sebelas"
HUNDRED_ONE = "seratus"
TEENS = "belas"
TENS = "puluh"
HUNDREDS = "ratus"
AMOUNT_WORDS = frozenset({"ribu", "seribu", "juta", "miliar", "triliun", "rupiah", "rp", "rb", "jt", "perak"})
RUN_FILLERS = frozenset({"eh", "ehm", "em", "hmm", "ya", "strip", "setrip", "spasi", "lalu", "terus", "koma"})
_PIECE = re.compile(r"\+?\d+(?:[.\-]\d+)*|[^\W\d_]+")
_THOUSANDS = re.compile(r"^\d{1,3}(?:\.\d{3})+$")


@dataclass(frozen=True, slots=True)
class Piece:
    text: str
    start: int
    end: int


@dataclass(frozen=True, slots=True)
class DigitRun:
    digits: str
    start: int
    end: int
    first_piece: int
    last_piece: int
    amount: bool


def pieces(text: str) -> list[Piece]:
    return [Piece(fold(match.group(0)), match.start(), match.end()) for match in _PIECE.finditer(text)]


def _below_hundred(words: list[Piece], index: int) -> tuple[int, int] | None:
    """(value, next index) for a spoken number below 100 starting at ``index``."""
    if index >= len(words):
        return None
    word = words[index].text
    if word == TEN:
        return 10, index + 1
    if word == ELEVEN:
        return 11, index + 1
    unit = UNITS.get(word)
    if unit is None:
        return None
    following = words[index + 1].text if index + 1 < len(words) else ""
    if unit > 0 and following == TEENS:
        return 10 + unit, index + 2
    if unit > 0 and following == TENS:
        after = words[index + 2].text if index + 2 < len(words) else ""
        ones = UNITS.get(after)
        if ones is not None and ones > 0:
            return 10 * unit + ones, index + 3
        return 10 * unit, index + 2
    return unit, index + 1


def spoken_number(words: list[Piece], index: int) -> tuple[str, int] | None:
    """Digits and the next index for the spoken number at ``index``: a single digit keeps a leading zero."""
    hundreds = 0
    cursor = index
    if words[cursor].text == HUNDRED_ONE:
        hundreds, cursor = 100, cursor + 1
    elif cursor + 1 < len(words) and words[cursor + 1].text == HUNDREDS and UNITS.get(words[cursor].text, 0) > 0:
        hundreds, cursor = 100 * UNITS[words[cursor].text], cursor + 2
    rest = _below_hundred(words, cursor)
    if hundreds:
        return (str(hundreds + rest[0]), rest[1]) if rest and rest[0] > 0 else (str(hundreds), cursor)
    if rest is None:
        return None
    return str(rest[0]), rest[1]


def _numeral_digits(text: str) -> str:
    return re.sub(r"\D", "", text)


def digit_runs(text: str) -> tuple[list[Piece], list[DigitRun]]:
    words = pieces(text)
    runs: list[DigitRun] = []
    index = 0
    while index < len(words):
        start_index, digits, amount = index, "", False
        last_digit_piece = -1
        cursor = index
        while cursor < len(words):
            piece = words[cursor]
            if piece.text[0].isdigit() or piece.text.startswith("+"):
                digits += _numeral_digits(piece.text)
                amount = amount or bool(_THOUSANDS.match(piece.text))
                last_digit_piece, cursor = cursor, cursor + 1
                continue
            spoken = spoken_number(words, cursor)
            if spoken is not None:
                digits += spoken[0]
                last_digit_piece, cursor = spoken[1] - 1, spoken[1]
                continue
            if digits and piece.text in RUN_FILLERS:
                cursor += 1
                continue
            break
        if not digits:
            index += 1
            continue
        before = words[start_index - 1].text if start_index > 0 else ""
        after = words[last_digit_piece + 1].text if last_digit_piece + 1 < len(words) else ""
        amount = amount or before in AMOUNT_WORDS or after in AMOUNT_WORDS
        first, last = words[start_index], words[last_digit_piece]
        runs.append(DigitRun(digits, first.start, last.end, start_index, last_digit_piece, amount))
        index = last_digit_piece + 1
    return words, runs

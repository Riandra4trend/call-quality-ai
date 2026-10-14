"""Decoding loops: Whisper-family models sometimes repeat one word or phrase until the audio window ends.

A loop is a run of the same word or phrase repeated more often than speech plausibly does. Digits read one by one
repeat for real (a card number can hold fifteen ``satu`` in a row), so a single word gets a long allowance and a
phrase a short one, and a phrase that is itself one word repeated is left to the single-word rule. A loop keeps
its first occurrence and drops the rest; the caller caps the segment's confidence, because whatever was said while
the model looped was not transcribed.
"""

from __future__ import annotations

from collections.abc import Sequence

from ..transcript import Word

MAX_REPEATS = {1: 20, 2: 6, 3: 5, 4: 4}
LOOP_CONFIDENCE = 0.3


def _key(word: Word) -> str:
    return "".join(character for character in word.text.casefold() if character.isalnum())


def _primitive(pattern: Sequence[str]) -> bool:
    size = len(pattern)
    return not any(
        size % unit == 0 and list(pattern) == list(pattern[:unit]) * (size // unit) for unit in range(1, size)
    )


def _repeats(keys: Sequence[str], start: int, size: int) -> int:
    pattern = keys[start : start + size]
    count = 1
    while keys[start + count * size : start + (count + 1) * size] == pattern:
        count += 1
    return count


def _loop_at(keys: Sequence[str], start: int) -> tuple[int, int] | None:
    for size, limit in MAX_REPEATS.items():
        if start + size > len(keys) or not _primitive(keys[start : start + size]):
            continue
        count = _repeats(keys, start, size)
        if count > limit:
            return size, count
    return None


def collapse_loops(words: Sequence[Word]) -> tuple[tuple[Word, ...], bool]:
    """The words with every loop cut to its first occurrence, and whether any loop was found."""
    keys = [_key(word) for word in words]
    kept: list[Word] = []
    looped = False
    index = 0
    while index < len(words):
        loop = _loop_at(keys, index)
        if loop is None:
            kept.append(words[index])
            index += 1
            continue
        size, count = loop
        kept.extend(words[index : index + size])
        index += size * count
        looped = True
    return tuple(kept), looped

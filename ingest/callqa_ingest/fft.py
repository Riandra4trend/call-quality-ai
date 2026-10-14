"""FFT sizes: a length with large prime factors can make an FFT many times slower, so signals are padded."""

from __future__ import annotations

SMOOTH_FACTORS = (2, 3, 5)


def is_smooth(value: int) -> bool:
    for factor in SMOOTH_FACTORS:
        while value % factor == 0:
            value //= factor
    return value == 1


def fast_length(minimum: int) -> int:
    """The smallest length of at least ``minimum`` whose only prime factors are 2, 3 and 5."""
    length = max(1, minimum)
    while not is_smooth(length):
        length += 1
    return length

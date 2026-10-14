from __future__ import annotations

import pytest

from callqa_ingest.fft import fast_length, is_smooth


@pytest.mark.parametrize(("minimum", "expected"), [(1, 1), (7, 8), (1_169_603, 1_171_875), (8000, 8000)])
def test_fast_length_is_the_next_smooth_number(minimum: int, expected: int) -> None:
    assert fast_length(minimum) == expected
    assert is_smooth(expected)


def test_primes_above_five_are_not_smooth() -> None:
    assert not is_smooth(7)
    assert not is_smooth(1_169_603)

"""Waveform peaks for the review screen: the loudest sample in each of a fixed number of buckets per channel.

They are computed from the redacted audio, so the tone over a redacted number is what the reviewer sees.
"""

from __future__ import annotations

import math

import numpy as np

from .audio import Samples

DEFAULT_BUCKETS = 1200
DECIMALS = 4


def peak_envelope(samples: Samples, buckets: int = DEFAULT_BUCKETS) -> list[float]:
    if buckets <= 0:
        raise ValueError("buckets must be positive")
    if samples.size == 0:
        return [0.0] * buckets
    size = math.ceil(samples.shape[0] / buckets)
    padded = np.zeros(size * buckets, dtype=np.float32)
    padded[: samples.shape[0]] = np.abs(samples)
    peaks = padded.reshape(buckets, size).max(axis=1)
    return [round(float(value), DECIMALS) for value in np.clip(peaks, 0.0, 1.0)]

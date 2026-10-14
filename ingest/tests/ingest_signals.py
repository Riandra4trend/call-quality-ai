"""Deterministic test signals: harmonic bursts that stand in for speech, on top of a chosen noise floor."""

from __future__ import annotations

import numpy as np

RATE = 8000


def tone(seconds: float, frequency: float, level_dbfs: float, rate: int = RATE) -> np.ndarray:
    count = round(seconds * rate)
    amplitude = 10 ** (level_dbfs / 20) * np.sqrt(2)
    return (amplitude * np.sin(2 * np.pi * frequency * np.arange(count) / rate)).astype(np.float32)


def noise(seconds: float, level_dbfs: float, seed: int = 7, rate: int = RATE) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return (rng.standard_normal(round(seconds * rate)) * 10 ** (level_dbfs / 20)).astype(np.float32)


def voiced(seconds: float, level_dbfs: float, f0: float = 140.0, rate: int = RATE) -> np.ndarray:
    count = round(seconds * rate)
    t = np.arange(count) / rate
    wave = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in range(1, 12))
    wave = wave / np.sqrt(np.mean(np.square(wave)))
    fade = min(round(0.01 * rate), count // 2)
    envelope = np.ones(count)
    envelope[:fade] = np.linspace(0, 1, fade)
    envelope[count - fade :] = np.linspace(1, 0, fade)
    return (wave * envelope * 10 ** (level_dbfs / 20)).astype(np.float32)


def channel_with_bursts(
    seconds: float,
    bursts: list[tuple[float, float]],
    level_dbfs: float = -20.0,
    floor_dbfs: float = -62.0,
    seed: int = 7,
    f0: float = 140.0,
) -> np.ndarray:
    signal = noise(seconds, floor_dbfs, seed)
    for start, end in bursts:
        begin = round(start * RATE)
        piece = voiced(end - start, level_dbfs, f0)
        signal[begin : begin + piece.shape[0]] += piece
    return signal

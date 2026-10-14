from __future__ import annotations

import numpy as np
import pytest
from ingest_signals import RATE, tone

from callqa_ingest.audio import AudioClip
from callqa_ingest.peaks import peak_envelope
from callqa_ingest.resample import WHISPER_RATE, resample, resample_clip


def band_energy(samples: np.ndarray, rate: int, low: float, high: float) -> float:
    spectrum = np.abs(np.fft.rfft(samples)) ** 2
    freqs = np.fft.rfftfreq(samples.shape[0], 1 / rate)
    return float(np.sum(spectrum[(freqs >= low) & (freqs <= high)]))


def test_upsampling_telephone_audio_keeps_pitch_and_level() -> None:
    signal = tone(2.0, 440.0, -12.0)
    upsampled = resample(signal, RATE, WHISPER_RATE)
    assert upsampled.shape[0] == 2 * signal.shape[0]
    spectrum = np.abs(np.fft.rfft(upsampled))
    assert np.argmax(spectrum) * WHISPER_RATE / upsampled.shape[0] == pytest.approx(440.0, abs=1.0)
    assert np.sqrt(np.mean(upsampled**2)) == pytest.approx(np.sqrt(np.mean(signal**2)), rel=0.02)


def test_downsampling_removes_content_above_the_new_nyquist_without_aliasing() -> None:
    signal = tone(1.0, 1000.0, -12.0, WHISPER_RATE) + tone(1.0, 5000.0, -12.0, WHISPER_RATE)
    downsampled = resample(signal, WHISPER_RATE, RATE)
    kept = band_energy(downsampled, RATE, 990.0, 1010.0)
    alias = band_energy(downsampled, RATE, 2990.0, 3010.0)
    assert alias < kept * 1e-6


def test_resample_clip_keeps_channels() -> None:
    clip = AudioClip(np.stack([tone(0.5, 300.0, -10.0), tone(0.5, 600.0, -10.0)]), RATE)
    resampled = resample_clip(clip, WHISPER_RATE)
    assert resampled.channels == 2
    assert resampled.sample_rate == WHISPER_RATE
    assert resampled.duration == pytest.approx(0.5)


def test_same_rate_is_a_copy_and_bad_rates_are_refused() -> None:
    signal = tone(0.1, 300.0, -10.0)
    copy = resample(signal, RATE, RATE)
    assert np.array_equal(copy, signal)
    assert copy is not signal
    with pytest.raises(ValueError, match="positive"):
        resample(signal, 0, RATE)


def test_peak_envelope_has_one_value_per_bucket() -> None:
    signal = np.zeros(1000, dtype=np.float32)
    signal[10] = 0.5
    signal[990] = -0.75
    peaks = peak_envelope(signal, buckets=10)
    assert len(peaks) == 10
    assert peaks[0] == 0.5
    assert peaks[-1] == 0.75
    assert peaks[5] == 0.0
    assert peak_envelope(np.zeros(0, dtype=np.float32), buckets=3) == [0.0, 0.0, 0.0]
    with pytest.raises(ValueError, match="positive"):
        peak_envelope(signal, buckets=0)


def test_any_rate_pair_and_odd_lengths_resample_to_the_right_length() -> None:
    signal = tone(1.0, 440.0, -12.0, 44_100)[:44_099]
    resampled = resample(signal, 44_100, WHISPER_RATE)
    assert resampled.shape[0] == round(44_099 * WHISPER_RATE / 44_100)
    spectrum = np.abs(np.fft.rfft(resampled))
    assert np.argmax(spectrum) * WHISPER_RATE / resampled.shape[0] == pytest.approx(440.0, abs=2.0)

"""Band-limited resampling in the frequency domain, so telephone audio at 8 kHz can feed a 16 kHz recogniser.

Zero-padding (or truncating) the spectrum is exact for the band both rates share: nothing above the lower
Nyquist frequency survives, so downsampling cannot alias and upsampling adds no images. The signal is padded with
silence to a length with only small prime factors, which keeps one FFT per channel cheap for a call of any length.
"""

from __future__ import annotations

import math

import numpy as np

from .audio import AudioClip, Samples
from .fft import fast_length

WHISPER_RATE = 16_000


def resample(samples: Samples, source_rate: int, target_rate: int) -> Samples:
    if source_rate <= 0 or target_rate <= 0:
        raise ValueError("sample rates must be positive")
    if source_rate == target_rate or samples.shape[-1] == 0:
        return samples.astype(np.float32, copy=True)
    frames = samples.shape[-1]
    target_frames = round(frames * target_rate / source_rate)
    step = source_rate // math.gcd(source_rate, target_rate)
    padded = step * fast_length(math.ceil(frames / step))
    padded_target = padded * target_rate // source_rate
    spectrum = np.fft.rfft(samples.astype(np.float64), n=padded, axis=-1)
    bins = padded_target // 2 + 1
    target_spectrum = np.zeros((*samples.shape[:-1], bins), dtype=np.complex128)
    keep = min(bins, spectrum.shape[-1])
    target_spectrum[..., :keep] = spectrum[..., :keep]
    resampled = np.fft.irfft(target_spectrum, n=padded_target, axis=-1) * (padded_target / padded)
    return resampled[..., :target_frames].astype(np.float32)


def resample_clip(clip: AudioClip, target_rate: int) -> AudioClip:
    return AudioClip(resample(clip.samples, clip.sample_rate, target_rate), target_rate)

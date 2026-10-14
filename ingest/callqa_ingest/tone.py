"""Audio redaction: the time spans of spoken personal data are replaced with a tone on every channel.

The tone covers both legs, so a number the customer reads cannot survive as echo or bleed on the agent channel.
Inside a span nothing of the original remains; the tone fades in and out over a few milliseconds so playback has
no clicks, and every sample outside the spans is left exactly as it was.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from callqa_shared.speech import TimeSpan, merge_spans

from .audio import AudioClip

TONE_HZ = 1000.0
TONE_DBFS = -20.0
FADE_S = 0.005


def tone_samples(count: int, sample_rate: int, frequency: float, level_dbfs: float, fade_s: float) -> np.ndarray:
    amplitude = 10 ** (level_dbfs / 20)
    tone = amplitude * np.sin(2 * np.pi * frequency * np.arange(count) / sample_rate)
    fade = min(round(fade_s * sample_rate), count // 2)
    if fade > 0:
        ramp = 0.5 - 0.5 * np.cos(np.pi * np.arange(fade) / fade)
        tone[:fade] *= ramp
        tone[count - fade :] *= ramp[::-1]
    return tone.astype(np.float32)


def mask_with_tone(
    clip: AudioClip,
    spans: Sequence[TimeSpan],
    frequency: float = TONE_HZ,
    level_dbfs: float = TONE_DBFS,
    fade_s: float = FADE_S,
) -> AudioClip:
    masked = clip.samples.copy()
    for span in merge_spans(list(spans)):
        start = min(max(round(span.start * clip.sample_rate), 0), clip.frames)
        end = min(max(round(span.end * clip.sample_rate), 0), clip.frames)
        if end > start:
            masked[:, start:end] = tone_samples(end - start, clip.sample_rate, frequency, level_dbfs, fade_s)
    return AudioClip(masked, clip.sample_rate)

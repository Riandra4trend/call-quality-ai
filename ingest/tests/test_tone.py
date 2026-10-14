from __future__ import annotations

import numpy as np
import pytest
from ingest_signals import RATE, channel_with_bursts

from callqa_ingest.audio import AudioClip
from callqa_ingest.tone import TONE_HZ, mask_with_tone
from callqa_shared.speech import TimeSpan


def call_clip() -> AudioClip:
    agent = channel_with_bursts(6.0, [(0.5, 2.5)], seed=1)
    customer = channel_with_bursts(6.0, [(2.0, 5.0)], seed=2, f0=220.0)
    return AudioClip(np.stack([agent, customer]), RATE)


def test_samples_outside_the_spans_are_untouched() -> None:
    clip = call_clip()
    masked = mask_with_tone(clip, [TimeSpan(3.0, 4.0)])
    outside = np.ones(clip.frames, dtype=bool)
    outside[3 * RATE : 4 * RATE] = False
    assert np.array_equal(masked.samples[:, outside], clip.samples[:, outside])


def test_the_span_holds_only_the_tone_on_both_channels() -> None:
    clip = call_clip()
    masked = mask_with_tone(clip, [TimeSpan(3.0, 4.0)])
    for channel in range(2):
        inside = masked.samples[channel, 3 * RATE : 4 * RATE]
        original = clip.samples[channel, 3 * RATE : 4 * RATE]
        spectrum = np.abs(np.fft.rfft(inside))
        assert np.argmax(spectrum) * RATE / inside.shape[0] == pytest.approx(TONE_HZ, abs=2.0)
        assert abs(np.corrcoef(inside, original)[0, 1]) < 0.05
        assert np.array_equal(masked.samples[0, 3 * RATE : 4 * RATE], masked.samples[1, 3 * RATE : 4 * RATE])


def test_the_tone_fades_in_without_a_click() -> None:
    masked = mask_with_tone(call_clip(), [TimeSpan(3.0, 4.0)])
    assert abs(float(masked.samples[0, 3 * RATE])) < 1e-6
    assert abs(float(masked.samples[0, 4 * RATE - 1])) < 0.01


def test_overlapping_and_out_of_range_spans_are_handled() -> None:
    clip = call_clip()
    masked = mask_with_tone(clip, [TimeSpan(1.0, 1.6), TimeSpan(1.4, 2.0), TimeSpan(5.5, 9.0), TimeSpan(-1.0, 0.1)])
    assert np.array_equal(masked.samples[:, round(2.0 * RATE) :][:, :RATE], clip.samples[:, 2 * RATE : 3 * RATE])
    assert not np.array_equal(masked.samples[:, 5 * RATE + RATE // 2 :], clip.samples[:, 5 * RATE + RATE // 2 :])
    assert masked.frames == clip.frames

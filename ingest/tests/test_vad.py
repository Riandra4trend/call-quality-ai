from __future__ import annotations

import numpy as np
import pytest
from ingest_signals import RATE, channel_with_bursts, noise, voiced

from callqa_ingest.vad import VadConfig, detect_speech, detect_two_party_speech, frame_levels, hysteresis
from callqa_shared.speech import Speaker, SpeechRegion

TOLERANCE_S = 0.08


def spans(regions: list[SpeechRegion]) -> list[tuple[float, float]]:
    return [(region.start, region.end) for region in regions]


def assert_close(found: list[tuple[float, float]], expected: list[tuple[float, float]]) -> None:
    assert len(found) == len(expected), found
    for (start, end), (want_start, want_end) in zip(found, expected, strict=True):
        assert start == pytest.approx(want_start, abs=TOLERANCE_S)
        assert end == pytest.approx(want_end, abs=TOLERANCE_S)


def test_regions_follow_the_speech_on_a_quiet_line() -> None:
    signal = channel_with_bursts(8.0, [(0.5, 2.0), (3.0, 4.2), (6.0, 7.5)])
    regions = detect_speech(signal, RATE, Speaker.AGENT, 0.95)
    assert_close(spans(regions), [(0.5, 2.0), (3.0, 4.2), (6.0, 7.5)])
    assert all(region.speaker is Speaker.AGENT and region.confidence == 0.95 for region in regions)


def test_the_noise_floor_adapts_to_a_noisy_line() -> None:
    signal = channel_with_bursts(8.0, [(1.0, 2.5), (5.0, 6.0)], level_dbfs=-18.0, floor_dbfs=-42.0)
    assert_close(spans(detect_speech(signal, RATE, Speaker.CUSTOMER, 0.95)), [(1.0, 2.5), (5.0, 6.0)])


def test_noise_and_digital_silence_have_no_speech() -> None:
    assert detect_speech(noise(5.0, -45.0), RATE, Speaker.AGENT, 0.95) == []
    assert detect_speech(np.zeros(RATE * 2, dtype=np.float32), RATE, Speaker.AGENT, 0.95) == []


def test_short_pauses_are_bridged_and_blips_dropped() -> None:
    signal = channel_with_bursts(6.0, [(0.5, 1.4), (1.55, 2.4), (4.0, 4.08)])
    assert_close(spans(detect_speech(signal, RATE, Speaker.AGENT, 0.95)), [(0.5, 2.4)])


def test_a_long_pause_splits_the_utterance() -> None:
    signal = channel_with_bursts(6.0, [(0.5, 1.4), (2.2, 3.0)])
    assert len(detect_speech(signal, RATE, Speaker.AGENT, 0.95)) == 2


def test_hysteresis_needs_the_onset_to_start_and_holds_until_the_offset() -> None:
    levels = np.array([-60, -45, -45, -35, -45, -45, -55, -45], dtype=np.float64)
    speech = hysteresis(levels, onset=-40.0, offset=-50.0, blocked=np.zeros(levels.shape[0], dtype=bool))
    assert speech.tolist() == [False, False, False, True, True, True, False, False]


def test_frame_levels_measure_dbfs() -> None:
    levels = frame_levels(voiced(1.0, -20.0), RATE, VadConfig())
    assert float(np.median(levels)) == pytest.approx(-20.0, abs=0.5)


def test_bleed_from_the_other_leg_is_not_counted_as_speech() -> None:
    agent = channel_with_bursts(8.0, [(0.5, 3.0), (5.0, 7.0)], seed=1)
    customer = channel_with_bursts(8.0, [(3.4, 4.6)], seed=2, f0=220.0)
    customer = customer + 10 ** (-30 / 20) * agent
    channels = {Speaker.AGENT: agent, Speaker.CUSTOMER: customer}
    without_suppression = detect_speech(customer, RATE, Speaker.CUSTOMER, 0.95)
    assert len(without_suppression) == 3
    regions = detect_two_party_speech(channels, RATE, 0.95)
    assert_close(spans(regions[Speaker.CUSTOMER]), [(3.4, 4.6)])
    assert_close(spans(regions[Speaker.AGENT]), [(0.5, 3.0), (5.0, 7.0)])


def test_real_overlap_is_kept_on_both_legs() -> None:
    agent = channel_with_bursts(6.0, [(0.5, 3.0)], seed=1)
    customer = channel_with_bursts(6.0, [(2.0, 4.0)], seed=2, level_dbfs=-24.0, f0=220.0)
    regions = detect_two_party_speech({Speaker.AGENT: agent, Speaker.CUSTOMER: customer}, RATE, 0.95)
    assert_close(spans(regions[Speaker.AGENT]), [(0.5, 3.0)])
    assert_close(spans(regions[Speaker.CUSTOMER]), [(2.0, 4.0)])

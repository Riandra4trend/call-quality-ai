from __future__ import annotations

import numpy as np
import pytest
from ingest_signals import RATE, channel_with_bursts, noise

from callqa_ingest.audio import AudioClip
from callqa_ingest.channels import ChannelMap, LayoutNote, detect_layout, mixdown, split_channels
from callqa_ingest.errors import UnsupportedAudioError
from callqa_shared.speech import MONO_CONFIDENCE, STEREO_CONFIDENCE, ChannelLayout, Speaker


def two_legs() -> AudioClip:
    agent = channel_with_bursts(6.0, [(0.5, 2.0), (4.0, 5.0)], seed=1)
    customer = channel_with_bursts(6.0, [(2.4, 3.6)], seed=2, f0=220.0)
    return AudioClip(np.stack([agent, customer]), RATE)


def test_independent_legs_are_stereo() -> None:
    decision = detect_layout(two_legs())
    assert decision.layout is ChannelLayout.STEREO
    assert decision.confidence == STEREO_CONFIDENCE
    assert decision.correlation is not None
    assert abs(decision.correlation) < 0.3
    assert decision.notes == ()


def test_the_same_mix_on_both_channels_is_mono_in_disguise() -> None:
    mix = channel_with_bursts(4.0, [(0.5, 2.0)], seed=3)
    decision = detect_layout(AudioClip(np.stack([mix, mix * 0.999]), RATE))
    assert decision.layout is ChannelLayout.DUPLICATED_MONO
    assert decision.confidence == MONO_CONFIDENCE
    assert LayoutNote.DUPLICATED_CHANNELS in decision.notes


def test_one_channel_is_mono() -> None:
    decision = detect_layout(AudioClip(channel_with_bursts(2.0, [(0.2, 1.0)])[np.newaxis, :], RATE))
    assert decision.layout is ChannelLayout.MONO
    assert decision.correlation is None


def test_a_silent_customer_leg_lowers_confidence() -> None:
    agent = channel_with_bursts(3.0, [(0.5, 2.0)], seed=4)
    silent = noise(3.0, -90.0, seed=5)
    decision = detect_layout(AudioClip(np.stack([agent, silent]), RATE))
    assert decision.layout is ChannelLayout.STEREO
    assert decision.confidence < STEREO_CONFIDENCE
    assert decision.notes == (LayoutNote.SILENT_CUSTOMER_CHANNEL,)


def test_more_than_two_channels_is_refused() -> None:
    with pytest.raises(UnsupportedAudioError):
        detect_layout(AudioClip(np.zeros((3, 100), dtype=np.float32), RATE))


def test_channel_map_decides_which_leg_is_the_agent() -> None:
    clip = two_legs()
    default = split_channels(clip)
    swapped = split_channels(clip, ChannelMap(agent_channel=1))
    assert np.array_equal(default[Speaker.AGENT], clip.channel(0))
    assert np.array_equal(swapped[Speaker.AGENT], clip.channel(1))
    assert np.array_equal(swapped[Speaker.CUSTOMER], clip.channel(0))


def test_mixdown_averages_the_channels() -> None:
    clip = AudioClip(np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32), RATE)
    assert mixdown(clip).tolist() == [0.5, 0.5]

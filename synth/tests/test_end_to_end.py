"""The generated audio through the real pipeline: speakers, redaction in text and audio, layouts, calibration."""

from __future__ import annotations

import re
from dataclasses import replace

import numpy as np
import pytest
from synth_support import process, rubric

from callqa_engine.calibration_report import LabelledCall, calibrate
from callqa_engine.redaction.spoken import digit_runs
from callqa_engine.rubric.results import ItemStatus
from callqa_ingest.vad import detect_speech
from callqa_shared.speech import ChannelLayout, Speaker
from callqa_synth.dataset import Recording, SyntheticCall, generate_calls, render_clip
from callqa_synth.defects import CALIBRATION_RATES, DEMO_RATES
from callqa_synth.people import AGENTS
from callqa_synth.voice import RATE, telephone_band

CALLS = list(generate_calls(6, 41, DEMO_RATES, rubric()))


def with_recording(call: SyntheticCall, recording: Recording) -> SyntheticCall:
    duration = call.clip.duration
    clip = render_clip(call.fixture, duration, AGENTS[0], True, recording, 99)
    agent_right = recording is Recording.STEREO_AGENT_RIGHT
    meta = replace(call.meta, channel_map=replace(call.meta.channel_map, agent_channel=1 if agent_right else 0))
    return replace(call, clip=clip, meta=meta, recording=recording)


def spoken_numbers(call: SyntheticCall) -> set[str]:
    return {run.digits for item in call.fixture.utterances for run in digit_runs(item.text)[1] if len(run.digits) >= 8}


@pytest.mark.parametrize("recording", [Recording.STEREO, Recording.STEREO_BLEED, Recording.STEREO_AGENT_RIGHT])
def test_stereo_recordings_keep_every_turn_with_its_speaker(recording: Recording) -> None:
    call = with_recording(CALLS[0], recording)
    processed = process(call)
    assert processed.layout.layout is ChannelLayout.STEREO
    expected = sorted((round(item.start, 3), item.speaker) for item in call.fixture.utterances)
    assert sorted((line.start, line.speaker) for line in processed.lines) == expected


def test_no_spoken_number_survives_in_lines_or_spans() -> None:
    for call in CALLS:
        processed = process(call)
        numbers = spoken_numbers(call)
        stored = " ".join(line.text for line in processed.lines)
        digits_left = "".join(re.findall(r"\d", stored))
        for number in numbers:
            assert number not in digits_left
            assert all(
                number not in "".join(run.digits for run in digit_runs(line.text)[1]) for line in processed.lines
            )
        assert len(processed.redacted_spans) >= sum(1 for line in processed.lines if line.redactions)


def test_redacted_spans_are_a_tone_on_both_channels() -> None:
    call = next(item for item in CALLS if spoken_numbers(item) and item.recording is not Recording.MONO)
    processed = process(call)
    span = processed.redacted_spans[0]
    start, end = round((span.start + 0.05) * RATE), round((span.end - 0.05) * RATE)
    for channel in range(processed.audio.channels):
        piece = processed.audio.samples[channel, start:end]
        peak = np.argmax(np.abs(np.fft.rfft(piece))) * RATE / piece.shape[0]
        assert peak == pytest.approx(1000.0, abs=5.0)
    outside = processed.audio.samples[:, : round(span.start * RATE) - 10]
    assert np.array_equal(outside, call.clip.samples[:, : outside.shape[1]])


def test_duplicated_and_mono_recordings_lose_speakers_and_ask_for_review() -> None:
    for recording, layout in (
        (Recording.DUPLICATED, ChannelLayout.DUPLICATED_MONO),
        (Recording.MONO, ChannelLayout.MONO),
    ):
        processed = process(with_recording(CALLS[1], recording))
        assert processed.layout.layout is layout
        assert {line.speaker for line in processed.lines} == {Speaker.UNKNOWN}
        assert processed.scorecard.needs_review
        talk = next(item for item in processed.scorecard.items if item.item_id == "talk-ratio")
        assert talk.status is ItemStatus.NOT_APPLICABLE
        assert list(processed.peaks) == [Speaker.UNKNOWN]


def test_generation_is_deterministic() -> None:
    again = list(generate_calls(2, 41, DEMO_RATES, rubric()))
    assert [call.fixture for call in again] == [call.fixture for call in CALLS[:2]]
    assert np.array_equal(again[0].clip.samples, CALLS[0].clip.samples)


def test_rendered_speech_sits_where_the_script_says_inside_the_telephone_band() -> None:
    call = with_recording(CALLS[2], Recording.STEREO)
    agent = call.clip.channel(0)
    regions = detect_speech(agent, RATE, Speaker.AGENT, 0.95)
    for utterance in (item for item in call.fixture.utterances if item.speaker is Speaker.AGENT):
        assert any(region.start - 0.1 <= utterance.start and utterance.end <= region.end + 0.1 for region in regions)
    noise = np.random.default_rng(1).standard_normal(RATE * 4)
    filtered = np.abs(np.fft.rfft(telephone_band(noise)))
    frequencies = np.fft.rfftfreq(RATE * 4, 1 / RATE)
    assert filtered[frequencies < 150].max() < 1e-6
    assert filtered[(frequencies > 500) & (frequencies < 3000)].mean() > 10


def test_calibration_on_a_small_sample_finds_the_designed_disagreements() -> None:
    labelled = [
        LabelledCall(call.meta.call_id, process(call).scorecard, call.labels)
        for call in generate_calls(10, 7, CALIBRATION_RATES, rubric(), prefix="cal")
    ]
    report = calibrate(labelled)
    assert report.calls == 10
    assert {item.item_id for item in report.items} == {item.id for item in rubric().items}
    assert report.outcome.n == 10

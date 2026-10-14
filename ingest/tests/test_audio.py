from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from ingest_signals import RATE, tone

from callqa_ingest.audio import AudioClip, AudioFormat, decode_audio, encode_audio, load_audio, rms_dbfs, write_audio
from callqa_ingest.errors import AudioDecodeError, UnsupportedAudioError


def dominant_frequency(samples: np.ndarray, rate: int) -> float:
    spectrum = np.abs(np.fft.rfft(samples))
    return float(np.argmax(spectrum) * rate / samples.shape[0])


def stereo_clip() -> AudioClip:
    return AudioClip(np.stack([tone(1.0, 440.0, -12.0), tone(1.0, 880.0, -18.0)]), RATE)


def test_wav_round_trip_keeps_channels_rate_and_samples(tmp_path: Path) -> None:
    path = tmp_path / "call.wav"
    clip = stereo_clip()
    write_audio(clip, path)
    loaded = load_audio(path)
    assert loaded.sample_rate == RATE
    assert loaded.samples.shape == clip.samples.shape
    assert np.max(np.abs(loaded.samples - clip.samples)) < 1 / 16384


def test_mp3_round_trip_keeps_rate_length_and_pitch(tmp_path: Path) -> None:
    path = tmp_path / "call.mp3"
    write_audio(stereo_clip(), path)
    loaded = load_audio(path)
    assert loaded.sample_rate == RATE
    assert loaded.channels == 2
    assert abs(loaded.duration - 1.0) < 0.05
    assert abs(dominant_frequency(loaded.channel(0), RATE) - 440.0) < 5.0
    assert abs(dominant_frequency(loaded.channel(1), RATE) - 880.0) < 5.0


def test_decode_from_bytes_matches_the_file_path() -> None:
    content = encode_audio(stereo_clip(), AudioFormat.WAV)
    decoded = decode_audio(content, AudioFormat.WAV)
    assert decoded.channels == 2
    assert decoded.frames == RATE


def test_other_formats_are_refused(tmp_path: Path) -> None:
    with pytest.raises(UnsupportedAudioError):
        load_audio(tmp_path / "call.ogg")


def test_corrupt_file_is_a_decode_error(tmp_path: Path) -> None:
    path = tmp_path / "broken.wav"
    path.write_bytes(b"RIFF\x00\x00\x00\x00WAVEnot really")
    with pytest.raises(AudioDecodeError):
        load_audio(path)
    with pytest.raises(AudioDecodeError):
        decode_audio(b"\x00" * 64, AudioFormat.MP3)


def test_rms_dbfs_of_a_full_scale_sine_is_about_minus_three() -> None:
    assert rms_dbfs(tone(1.0, 440.0, -3.0)) == pytest.approx(-3.0, abs=0.05)
    assert rms_dbfs(np.zeros(0, dtype=np.float32)) == float("-inf")

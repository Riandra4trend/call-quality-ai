"""Decoding and encoding of call recordings: WAV and MP3 through libsndfile, no FFmpeg needed.

An :class:`AudioClip` always holds float32 samples shaped ``(channels, frames)`` in the range -1 to 1, whatever
the file stored (8-bit, 16-bit or 24-bit PCM, or MP3).
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

import numpy as np
import soundfile as sf
from numpy.typing import NDArray

from .errors import AudioDecodeError, UnsupportedAudioError

Samples = NDArray[np.float32]
PCM_16 = "PCM_16"
MP3_COMPRESSION = 0.9


class AudioFormat(StrEnum):
    WAV = "WAV"
    MP3 = "MP3"


SUFFIX_FORMAT = {".wav": AudioFormat.WAV, ".mp3": AudioFormat.MP3}
MEDIA_TYPE = {AudioFormat.WAV: "audio/wav", AudioFormat.MP3: "audio/mpeg"}


@dataclass(frozen=True, slots=True)
class AudioClip:
    samples: Samples
    sample_rate: int

    @property
    def channels(self) -> int:
        return int(self.samples.shape[0])

    @property
    def frames(self) -> int:
        return int(self.samples.shape[1])

    @property
    def duration(self) -> float:
        return self.frames / self.sample_rate

    def channel(self, index: int) -> Samples:
        return np.asarray(self.samples[index], dtype=np.float32)


def format_for(path: Path) -> AudioFormat:
    audio_format = SUFFIX_FORMAT.get(path.suffix.lower())
    if audio_format is None:
        raise UnsupportedAudioError(path.suffix.lower() or path.name)
    return audio_format


def _to_clip(data: NDArray[np.float32], sample_rate: int) -> AudioClip:
    if data.size == 0:
        raise AudioDecodeError("empty")
    return AudioClip(np.ascontiguousarray(data.T, dtype=np.float32), int(sample_rate))


def load_audio(path: Path) -> AudioClip:
    format_for(path)
    try:
        data, sample_rate = sf.read(str(path), dtype="float32", always_2d=True)
    except (sf.LibsndfileError, RuntimeError, OSError) as error:
        raise AudioDecodeError(path.name) from error
    return _to_clip(data, sample_rate)


def decode_audio(content: bytes, audio_format: AudioFormat) -> AudioClip:
    """Decode an upload; libsndfile reads the container from the bytes, ``audio_format`` names it in errors."""
    try:
        data, sample_rate = sf.read(io.BytesIO(content), dtype="float32", always_2d=True)
    except (sf.LibsndfileError, RuntimeError) as error:
        raise AudioDecodeError(audio_format.value) from error
    return _to_clip(data, sample_rate)


def encode_audio(clip: AudioClip, audio_format: AudioFormat) -> bytes:
    buffer = io.BytesIO()
    samples = np.clip(clip.samples.T, -1.0, 1.0)
    if audio_format is AudioFormat.WAV:
        sf.write(buffer, samples, clip.sample_rate, format=audio_format.value, subtype=PCM_16)
    else:
        sf.write(buffer, samples, clip.sample_rate, format=audio_format.value, compression_level=MP3_COMPRESSION)
    return buffer.getvalue()


def write_audio(clip: AudioClip, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode_audio(clip, format_for(path)))


def rms_dbfs(samples: Samples) -> float:
    if samples.size == 0:
        return float("-inf")
    rms = float(np.sqrt(np.mean(np.square(samples, dtype=np.float64))))
    return 20.0 * float(np.log10(max(rms, 1e-10)))

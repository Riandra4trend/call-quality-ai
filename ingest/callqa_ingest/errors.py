"""Typed ingest failures. Each carries a stable ``code`` that the API maps to its error envelope."""

from __future__ import annotations


class IngestError(Exception):
    code = "ingest_failed"

    def __init__(self, detail: str = "") -> None:
        super().__init__(self.code)
        self.detail = detail


class UnsupportedAudioError(IngestError):
    """The file is not WAV or MP3, or it has more channels than a two-leg call recording."""

    code = "unsupported_audio"


class AudioDecodeError(IngestError):
    """The file claims a supported format but cannot be decoded, or decodes to no samples."""

    code = "audio_decode_failed"

"""Fixture transcripts: the timed script of a synthetic call, which the fake recogniser plays back.

The synthetic generator writes one per call, aligned word by word with the audio it renders, so the fake
recogniser returns exactly what a perfect recogniser would hear in each speech region.
"""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, model_validator

from callqa_shared.speech import Speaker


class FixtureWord(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    text: str
    start: float = Field(ge=0)
    end: float = Field(ge=0)


class FixtureUtterance(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    speaker: Speaker
    start: float = Field(ge=0)
    end: float = Field(ge=0)
    text: str
    confidence: float = Field(default=0.92, ge=0, le=1)
    words: tuple[FixtureWord, ...] = ()

    @model_validator(mode="after")
    def _ordered(self) -> FixtureUtterance:
        if self.end <= self.start:
            raise ValueError("an utterance must end after it starts")
        return self

    @property
    def midpoint(self) -> float:
        return (self.start + self.end) / 2


class FixtureTranscript(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    call_id: str
    language: str = "id"
    utterances: tuple[FixtureUtterance, ...]


def load_fixture(path: Path) -> FixtureTranscript:
    return FixtureTranscript.model_validate_json(path.read_text(encoding="utf-8"))


def save_fixture(fixture: FixtureTranscript, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(fixture.model_dump_json(indent=2), encoding="utf-8", newline="\n")

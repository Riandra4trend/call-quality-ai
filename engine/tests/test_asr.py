from __future__ import annotations

import importlib.util
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from engine_support import AGENT, CUSTOMER, ROOT, UNKNOWN

from callqa_engine.asr.fake import FixtureAsr
from callqa_engine.asr.fixture import FixtureTranscript, FixtureUtterance, FixtureWord, load_fixture, save_fixture
from callqa_engine.asr.loops import LOOP_CONFIDENCE
from callqa_engine.asr.whisper import FasterWhisperAsr, chunk_regions
from callqa_shared.speech import Speaker, SpeechRegion

FIXTURE = FixtureTranscript(
    call_id="cq_test",
    utterances=(
        FixtureUtterance(
            speaker=AGENT,
            start=1.0,
            end=3.0,
            text="Selamat pagi",
            words=(FixtureWord(text="Selamat", start=1.0, end=1.8), FixtureWord(text="pagi", start=1.9, end=3.0)),
        ),
        FixtureUtterance(speaker=CUSTOMER, start=3.5, end=5.0, text="Pagi Mbak"),
        FixtureUtterance(speaker=AGENT, start=20.0, end=22.0, text="Tidak terdengar"),
    ),
)
SILENT = np.zeros(8000, dtype=np.float32)


def region(start: float, end: float, speaker: Speaker) -> SpeechRegion:
    return SpeechRegion(start, end, speaker, 0.95)


def test_fake_asr_only_hears_speech_regions_of_its_channel() -> None:
    asr = FixtureAsr(FIXTURE)
    agent = asr.transcribe(SILENT, 8000, [region(0.8, 3.2, AGENT)], AGENT)
    assert [segment.text for segment in agent] == ["Selamat pagi"]
    assert agent[0].words[1].start == 1.9
    assert asr.transcribe(SILENT, 8000, [region(3.4, 5.2, CUSTOMER)], CUSTOMER)[0].text == "Pagi Mbak"


def test_fake_asr_on_mono_hears_everyone_as_unknown() -> None:
    segments = FixtureAsr(FIXTURE).transcribe(SILENT, 8000, [region(0.5, 6.0, UNKNOWN)], UNKNOWN)
    assert [(segment.speaker, segment.text) for segment in segments] == [
        (UNKNOWN, "Selamat pagi"),
        (UNKNOWN, "Pagi Mbak"),
    ]


def test_fixture_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "call.json"
    save_fixture(FIXTURE, path)
    assert load_fixture(path) == FIXTURE


def test_an_utterance_must_end_after_it_starts() -> None:
    with pytest.raises(ValueError, match="end after"):
        FixtureUtterance(speaker=AGENT, start=2.0, end=2.0, text="x")


@dataclass
class StubWord:
    word: str
    start: float
    end: float


@dataclass
class StubSegment:
    start: float
    end: float
    text: str
    avg_logprob: float
    no_speech_prob: float
    words: list[StubWord] = field(default_factory=list)


class StubModel:
    def __init__(self) -> None:
        self.calls: list[tuple[int, dict[str, Any]]] = []

    def transcribe(self, audio: np.ndarray, **options: Any) -> tuple[list[StubSegment], None]:
        self.calls.append((audio.shape[0], options))
        return [
            StubSegment(
                0.1, 1.2, " Selamat pagi.", -0.2, 0.01, [StubWord(" Selamat", 0.1, 0.6), StubWord(" pagi.", 0.6, 1.2)]
            ),
            StubSegment(1.3, 1.9, " Terima kasih.", -1.6, 0.9),
        ], None


def test_whisper_adapter_offsets_filters_and_configures_the_model() -> None:
    model = StubModel()
    asr = FasterWhisperAsr(Path("models/faster-whisper-tiny"), model=model)
    audio = np.zeros(8000 * 12, dtype=np.float32)
    segments = asr.transcribe(audio, 8000, [region(2.0, 4.0, AGENT), region(10.0, 11.5, AGENT)], AGENT)
    assert asr.name == "faster-whisper:faster-whisper-tiny"
    assert [(segment.start, segment.text) for segment in segments] == [(2.1, "Selamat pagi."), (10.1, "Selamat pagi.")]
    assert segments[0].words[1].start == 2.6
    assert segments[0].confidence == pytest.approx(0.819, abs=1e-3)
    size, options = model.calls[0]
    assert size == 2 * 16000
    assert options["language"] == "id"
    assert options["condition_on_previous_text"] is False
    assert options["word_timestamps"] is True


class LoopingModel:
    def transcribe(self, audio: np.ndarray, **options: Any) -> tuple[list[StubSegment], None]:
        tokens = [" Nomor", " kartunya", *([" adis"] * 120)]
        loop = [
            StubWord(token, round(0.1 + index * 0.07, 3), round(0.15 + index * 0.07, 3))
            for index, token in enumerate(tokens)
        ]
        return [StubSegment(0.1, 8.8, "".join(tokens), -0.1, 0.01, loop)], None


def test_whisper_adapter_cuts_a_decoding_loop_and_lowers_its_confidence() -> None:
    asr = FasterWhisperAsr(Path("models/faster-whisper-tiny"), model=LoopingModel())
    audio = np.zeros(8000 * 10, dtype=np.float32)
    [segment] = asr.transcribe(audio, 8000, [region(0.0, 9.0, CUSTOMER)], CUSTOMER)
    assert segment.text == "Nomor kartunya adis"
    assert segment.confidence == LOOP_CONFIDENCE
    assert [word.text for word in segment.words] == ["Nomor", "kartunya", "adis"]
    assert segment.end == 8.8


def test_regions_are_grouped_into_bounded_chunks() -> None:
    regions = [region(0.0, 2.0, AGENT), region(2.5, 4.0, AGENT), region(9.0, 30.0, AGENT), region(30.5, 36.0, AGENT)]
    chunks = chunk_regions(regions)
    assert [(chunk.start, chunk.end) for chunk in chunks] == [(0.0, 4.0), (9.0, 30.0), (30.5, 36.0)]


MODEL_DIR = ROOT / "models" / "faster-whisper-tiny"
HAS_MODEL = importlib.util.find_spec("faster_whisper") is not None and (MODEL_DIR / "model.bin").exists()


@pytest.mark.asr_model
@pytest.mark.skipif(not HAS_MODEL, reason="faster-whisper or models/faster-whisper-tiny is not installed")
def test_real_model_transcribes_a_tone_as_nothing_meaningful() -> None:
    asr = FasterWhisperAsr(MODEL_DIR)
    rate = 16000
    t = np.arange(rate * 2) / rate
    tone = (0.1 * np.sin(2 * np.pi * 440 * t)).astype(np.float32)
    segments = asr.transcribe(tone, rate, [region(0.0, 2.0, AGENT)], AGENT)
    assert all(segment.speaker is AGENT and 0.0 <= segment.start <= 2.5 for segment in segments)

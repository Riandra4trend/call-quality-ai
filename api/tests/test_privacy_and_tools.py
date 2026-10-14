from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from api_support import DEMO_CALLS, seeded_settings

from callqa_api.__main__ import main
from callqa_api.services.wiring import ConfigurationError, build_asr, build_judge
from callqa_api.settings import AsrChoice, JudgeChoice, Settings, load_settings
from callqa_engine.asr.fixture import save_fixture
from callqa_engine.redaction.spoken import digit_runs
from callqa_engine.rubric.loader import load_rubric
from callqa_ingest.audio import write_audio
from callqa_synth.dataset import generate_calls
from callqa_synth.defects import DEMO_RATES


def spoken_numbers() -> set[str]:
    settings = seeded_settings()
    rubric = load_rubric(settings.rubric_path)
    numbers: set[str] = set()
    for call in generate_calls(DEMO_CALLS, settings.seed, DEMO_RATES, rubric):
        for utterance in call.fixture.utterances:
            numbers |= {run.digits for run in digit_runs(utterance.text)[1] if not run.amount and len(run.digits) >= 6}
    return numbers


def test_no_spoken_number_reaches_the_database_files() -> None:
    settings = seeded_settings()
    numbers = spoken_numbers()
    assert numbers, "the demo set should contain spoken personal numbers"
    stored = b"".join(path.read_bytes() for path in settings.data_dir.glob("callqa.db*"))
    for number in numbers:
        assert number.encode() not in stored
    assert not list(settings.data_dir.rglob("*.json"))
    assert {path.suffix for path in settings.audio_dir.iterdir()} == {".mp3"}


def test_settings_come_from_the_environment() -> None:
    settings = load_settings(
        {"ASR_ENGINE": "faster-whisper", "LLM_JUDGE": "off", "CORS_ORIGINS": "http://a, http://b", "API_PORT": "9000"}
    )
    assert settings.asr_engine is AsrChoice.FASTER_WHISPER
    assert settings.llm_judge is JudgeChoice.OFF
    assert settings.cors_origins == ("http://a", "http://b")
    assert settings.port == 9000
    assert load_settings({}).asr_engine is AsrChoice.FAKE


def test_wiring_refuses_impossible_settings(tmp_path: Path) -> None:
    with pytest.raises(ConfigurationError, match="LLM_BASE_URL"):
        build_judge(Settings(llm_judge=JudgeChoice.OPENAI))
    with pytest.raises(ConfigurationError, match="--transcript"):
        build_asr(Settings(), None)
    with pytest.raises(ConfigurationError, match="asr:model"):
        build_asr(Settings(asr_engine=AsrChoice.FASTER_WHISPER, whisper_model_dir=tmp_path), None)
    assert build_judge(Settings(llm_judge=JudgeChoice.OFF)) is None


def test_the_ingest_command_stores_one_recording(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    rubric = load_rubric(seeded_settings().rubric_path)
    call = next(generate_calls(1, 5, DEMO_RATES, rubric))
    audio, transcript = tmp_path / "upload.wav", tmp_path / "upload.json"
    write_audio(call.clip, audio)
    save_fixture(call.fixture, transcript)
    data = tmp_path / "data"
    monkeypatch.setenv("DATA_DIR", str(data))
    assert main(["ingest", str(audio), "--transcript", str(transcript), "--call-id", "cq_upload"]) == 0
    assert (data / "audio" / "cq_upload.mp3").exists()
    out = tmp_path / "openapi.json"
    assert main(["export-openapi", str(out)]) == 0
    assert "/api/calls/{call_id}/items/{item_id}/override" in json.loads(out.read_text(encoding="utf-8"))["paths"]
    shutil.rmtree(data, ignore_errors=True)

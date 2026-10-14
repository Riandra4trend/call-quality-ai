"""Choosing the recogniser and the judge from settings. Providers sit behind adapters; tests use the fakes."""

from __future__ import annotations

from pathlib import Path

import yaml

from callqa_engine.asr.base import AsrEngine
from callqa_engine.asr.fake import FixtureAsr
from callqa_engine.asr.fixture import FixtureTranscript
from callqa_engine.asr.whisper import FasterWhisperAsr
from callqa_engine.judge.base import Judge
from callqa_engine.judge.fake import KeywordJudge
from callqa_engine.judge.openai_compat import OpenAICompatibleJudge
from callqa_engine.rubric.engine import RubricEngine
from callqa_engine.rubric.loader import load_rubric

from ..settings import AsrChoice, JudgeChoice, Settings


class ConfigurationError(Exception):
    """A setting combination that cannot work, reported at start-up rather than on the first call."""


def load_markers(path: Path) -> dict[str, list[str]]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {str(item): [str(phrase) for phrase in phrases] for item, phrases in data.items()}


def build_judge(settings: Settings) -> Judge | None:
    if settings.llm_judge is JudgeChoice.OFF:
        return None
    if settings.llm_judge is JudgeChoice.FAKE:
        return KeywordJudge(load_markers(settings.judge_markers_path), settings.fake_judge_misquote_every)
    key = settings.llm_api_key.get_secret_value()
    if not settings.llm_base_url or not settings.llm_model or not key:
        raise ConfigurationError("LLM_JUDGE=openai needs LLM_BASE_URL, LLM_MODEL and LLM_API_KEY")
    return OpenAICompatibleJudge(settings.llm_base_url, key, settings.llm_model)


def build_engine(settings: Settings) -> RubricEngine:
    return RubricEngine(load_rubric(settings.rubric_path), build_judge(settings))


def build_asr(settings: Settings, fixture: FixtureTranscript | None) -> AsrEngine:
    if settings.asr_engine is AsrChoice.FASTER_WHISPER:
        if not (settings.whisper_model_dir / "model.bin").exists():
            raise ConfigurationError("ASR_ENGINE=faster-whisper needs a model; run npm run asr:model")
        return FasterWhisperAsr(settings.whisper_model_dir)
    if fixture is None:
        raise ConfigurationError("ASR_ENGINE=fake plays back a fixture transcript; pass --transcript")
    return FixtureAsr(fixture)

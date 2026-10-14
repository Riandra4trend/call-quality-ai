"""Settings from the environment, validated once at start-up. Secrets are ``SecretStr`` and never logged."""

from __future__ import annotations

import os
from collections.abc import Mapping
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, SecretStr

ROOT = Path(__file__).resolve().parents[2]


class AsrChoice(StrEnum):
    FAKE = "fake"
    FASTER_WHISPER = "faster-whisper"


class JudgeChoice(StrEnum):
    FAKE = "fake"
    OPENAI = "openai"
    OFF = "off"


class Env:
    APP_ENV = "APP_ENV"
    LOG_LEVEL = "LOG_LEVEL"
    DATA_DIR = "DATA_DIR"
    RUBRIC_PATH = "RUBRIC_PATH"
    ASR_ENGINE = "ASR_ENGINE"
    WHISPER_MODEL_DIR = "WHISPER_MODEL_DIR"
    LLM_JUDGE = "LLM_JUDGE"
    LLM_BASE_URL = "LLM_BASE_URL"
    LLM_API_KEY = "LLM_API_KEY"
    LLM_MODEL = "LLM_MODEL"
    FAKE_JUDGE_MISQUOTE_EVERY = "FAKE_JUDGE_MISQUOTE_EVERY"
    CORS_ORIGINS = "CORS_ORIGINS"
    API_HOST = "API_HOST"
    API_PORT = "API_PORT"
    DEMO_CALLS = "DEMO_CALLS"
    CALIBRATION_CALLS = "CALIBRATION_CALLS"


class Settings(BaseModel):
    model_config = ConfigDict(frozen=True)

    env: str = "development"
    log_level: str | None = None
    data_dir: Path = ROOT / "data"
    rubric_path: Path = ROOT / "rubrics" / "financial-services-id.yaml"
    judge_markers_path: Path = ROOT / "rubrics" / "fake-judge-markers.yaml"
    asr_engine: AsrChoice = AsrChoice.FAKE
    whisper_model_dir: Path = ROOT / "models" / "faster-whisper-tiny"
    llm_judge: JudgeChoice = JudgeChoice.FAKE
    llm_base_url: str = ""
    llm_api_key: SecretStr = SecretStr("")
    llm_model: str = ""
    fake_judge_misquote_every: int = Field(default=0, ge=0)
    cors_origins: tuple[str, ...] = ("http://localhost:5173", "http://localhost:4173")
    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=1, le=65535)
    demo_calls: int = Field(default=160, ge=1, le=2000)
    calibration_calls: int = Field(default=120, ge=10, le=2000)
    seed: int = 2026

    @property
    def db_path(self) -> Path:
        return self.data_dir / "callqa.db"

    @property
    def audio_dir(self) -> Path:
        return self.data_dir / "audio"


def load_settings(environ: Mapping[str, str] | None = None) -> Settings:
    source = os.environ if environ is None else environ
    values: dict[str, object] = {}
    mapping = {
        Env.APP_ENV: "env",
        Env.LOG_LEVEL: "log_level",
        Env.DATA_DIR: "data_dir",
        Env.RUBRIC_PATH: "rubric_path",
        Env.ASR_ENGINE: "asr_engine",
        Env.WHISPER_MODEL_DIR: "whisper_model_dir",
        Env.LLM_JUDGE: "llm_judge",
        Env.LLM_BASE_URL: "llm_base_url",
        Env.LLM_API_KEY: "llm_api_key",
        Env.LLM_MODEL: "llm_model",
        Env.FAKE_JUDGE_MISQUOTE_EVERY: "fake_judge_misquote_every",
        Env.API_HOST: "host",
        Env.API_PORT: "port",
        Env.DEMO_CALLS: "demo_calls",
        Env.CALIBRATION_CALLS: "calibration_calls",
    }
    for variable, field in mapping.items():
        value = source.get(variable, "").strip()
        if value:
            values[field] = value
    origins = source.get(Env.CORS_ORIGINS, "").strip()
    if origins:
        values["cors_origins"] = tuple(origin.strip() for origin in origins.split(",") if origin.strip())
    return Settings.model_validate(values)

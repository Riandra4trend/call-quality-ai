"""A small seeded data folder shared by the API tests, and a client for it."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from tempfile import mkdtemp

from fastapi.testclient import TestClient

from callqa_api.app import create_app
from callqa_api.services.seeding import seed_demo
from callqa_api.settings import Settings

DEMO_CALLS = 14
CALIBRATION_CALLS = 12
REVIEWER = {"X-Reviewer": "Dewi Lestari"}


@lru_cache(maxsize=1)
def seeded_settings() -> Settings:
    settings = Settings(
        data_dir=Path(mkdtemp(prefix="callqa-test-")), demo_calls=DEMO_CALLS, calibration_calls=CALIBRATION_CALLS
    )
    seed_demo(settings)
    return settings


def client() -> TestClient:
    return TestClient(create_app(seeded_settings()), raise_server_exceptions=False)

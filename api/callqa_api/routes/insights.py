"""Overview numbers, the calibration report, the active rubric and the health check."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Request

from callqa_engine.rubric.schema import Rubric
from callqa_shared.version import app_version

from ..messages import HEALTH_OK, SERVICE_NAME
from ..schemas import HealthOut
from ..services.overview import overview
from ..store import calibration, reader
from ..views import summary
from .deps import Db

router = APIRouter(tags=["insights"])


@router.get("/health", response_model=HealthOut)
def health(request: Request, db: Db) -> HealthOut:
    rubric: Rubric = request.app.state.rubric
    calls = int(db.execute("SELECT COUNT(*) FROM calls").fetchone()[0])
    return HealthOut(
        status=HEALTH_OK,
        service=SERVICE_NAME,
        version=app_version(),
        calls=calls,
        rubric=f"{rubric.id} v{rubric.version}",
    )


@router.get("/api/overview")
def get_overview(db: Db) -> dict[str, Any]:
    numbers = overview(db)
    ids: list[str] = numbers.pop("attention")
    failed = reader.failed_items(db, ids)
    numbers["attention"] = [
        summary(reader.call_row(db, call_id), failed.get(call_id, [])).model_dump(mode="json") for call_id in ids
    ]
    return numbers


@router.get("/api/calibration")
def get_calibration(db: Db) -> dict[str, Any]:
    return calibration.latest(db)


@router.get("/api/rubric")
def get_rubric(request: Request) -> dict[str, Any]:
    rubric: Rubric = request.app.state.rubric
    return rubric.model_dump(mode="json")

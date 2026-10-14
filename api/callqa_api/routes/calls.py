"""Calls: the scored list, one call's review view, its redacted audio, waveform and audit trail."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Query
from fastapi.responses import FileResponse

from ..domain import CallQuery, OutcomeFilter, ReviewState, SortKey, SortOrder
from ..errors import AudioMissingError
from ..schemas import AuditOut, CallDetailOut, CallPageOut, LaneOut, WaveformOut
from ..store import audit, reader
from ..store.writer import audio_name
from ..views import detail, summary
from .deps import AppSettings, Db

router = APIRouter(prefix="/api/calls", tags=["calls"])
MPEG = "audio/mpeg"


@router.get("", response_model=CallPageOut)
def list_calls(
    db: Db,
    q: Annotated[str | None, Query(max_length=80)] = None,
    outcome: OutcomeFilter | None = None,
    review_state: ReviewState | None = None,
    team: Annotated[str | None, Query(max_length=40)] = None,
    agent_id: Annotated[str | None, Query(max_length=20)] = None,
    call_type: Annotated[str | None, Query(max_length=40)] = None,
    sort: SortKey = SortKey.STARTED_AT,
    order: SortOrder = SortOrder.DESC,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 25,
) -> CallPageOut:
    query = CallQuery(
        q=q,
        outcome=outcome,
        review_state=review_state,
        team=team,
        agent_id=agent_id,
        call_type=call_type,
        sort=sort,
        order=order,
        page=page,
        page_size=page_size,
    )
    rows, total, failed = reader.list_calls(db, query)
    items = [summary(row, failed.get(row["id"], [])) for row in rows]
    return CallPageOut(items=items, total=total, page=page, page_size=page_size)


@router.get("/{call_id}", response_model=CallDetailOut)
def get_call(call_id: str, db: Db) -> CallDetailOut:
    return detail(reader.call_row(db, call_id), reader.call_parts(db, call_id))


@router.get("/{call_id}/audio", response_class=FileResponse)
def get_audio(call_id: str, db: Db, settings: AppSettings) -> FileResponse:
    reader.call_row(db, call_id)
    path = settings.audio_dir / audio_name(call_id)
    if not path.exists():
        raise AudioMissingError({"call_id": call_id})
    return FileResponse(path, media_type=MPEG)


@router.get("/{call_id}/waveform", response_model=WaveformOut)
def get_waveform(call_id: str, db: Db) -> WaveformOut:
    duration, peaks = reader.waveform(db, call_id)
    return WaveformOut(
        duration_s=duration, lanes=[LaneOut(speaker=speaker, peaks=values) for speaker, values in peaks.items()]
    )


@router.get("/{call_id}/audit", response_model=list[AuditOut])
def get_audit(call_id: str, db: Db) -> list[AuditOut]:
    reader.call_row(db, call_id)
    return [AuditOut(**entry) for entry in audit.for_call(db, call_id)]

"""Reviewer actions. Each needs a named reviewer and lands in the audit log."""

from __future__ import annotations

from fastapi import APIRouter, Response, status

from callqa_engine.rubric.results import ItemStatus

from ..schemas import CallDetailOut, OverrideIn, PlaybackIn, ReviewIn
from ..store import reader, review
from ..views import detail
from .deps import Db, Reviewer

router = APIRouter(prefix="/api/calls", tags=["review"])


@router.post("/{call_id}/items/{item_id}/override", response_model=CallDetailOut)
def override(call_id: str, item_id: str, body: OverrideIn, db: Db, reviewer: Reviewer) -> CallDetailOut:
    review.override_item(db, call_id, item_id, ItemStatus(body.status.value), body.reason.strip(), reviewer)
    return detail(reader.call_row(db, call_id), reader.call_parts(db, call_id))


@router.post("/{call_id}/review", response_model=CallDetailOut)
def complete(call_id: str, body: ReviewIn, db: Db, reviewer: Reviewer) -> CallDetailOut:
    if body.reopen:
        review.reopen_review(db, call_id, reviewer)
    else:
        review.complete_review(db, call_id, reviewer)
    return detail(reader.call_row(db, call_id), reader.call_parts(db, call_id))


@router.post("/{call_id}/playback", status_code=status.HTTP_204_NO_CONTENT)
def playback(call_id: str, body: PlaybackIn, db: Db, reviewer: Reviewer) -> Response:
    review.record_playback(db, call_id, reviewer, body.position_s)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

"""API vocabulary: review states, list filters and sort keys."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class ReviewState(StrEnum):
    AUTO = "auto"
    PENDING = "pending"
    REVIEWED = "reviewed"


class SortKey(StrEnum):
    STARTED_AT = "started_at"
    SCORE = "score"
    DURATION = "duration"


class SortOrder(StrEnum):
    ASC = "asc"
    DESC = "desc"


class OutcomeFilter(StrEnum):
    PASS = "pass"
    FAIL = "fail"
    CRITICAL = "critical"


SORT_COLUMNS = {SortKey.STARTED_AT: "started_at", SortKey.SCORE: "score", SortKey.DURATION: "duration_s"}
MAX_PAGE_SIZE = 100


class CallQuery(BaseModel):
    model_config = ConfigDict(frozen=True)

    q: str | None = Field(default=None, max_length=80)
    outcome: OutcomeFilter | None = None
    review_state: ReviewState | None = None
    team: str | None = Field(default=None, max_length=40)
    agent_id: str | None = Field(default=None, max_length=20)
    call_type: str | None = Field(default=None, max_length=40)
    sort: SortKey = SortKey.STARTED_AT
    order: SortOrder = SortOrder.DESC
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=25, ge=1, le=MAX_PAGE_SIZE)

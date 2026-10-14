"""Request dependencies: a database connection per request and the reviewer behind a write."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Header, Request

from ..db.connection import connect
from ..errors import ReviewerRequiredError
from ..settings import Settings

REVIEWER_HEADER = "X-Reviewer"
MAX_REVIEWER = 60


def settings_of(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


def database(request: Request) -> Iterator[sqlite3.Connection]:
    connection = connect(settings_of(request).db_path)
    try:
        yield connection
    finally:
        connection.close()


def reviewer(x_reviewer: Annotated[str | None, Header(alias=REVIEWER_HEADER)] = None) -> str:
    """The prototype names its reviewer in a header; production would take it from the identity provider."""
    name = (x_reviewer or "").strip()
    if not name or len(name) > MAX_REVIEWER:
        raise ReviewerRequiredError
    return name


Db = Annotated[sqlite3.Connection, Depends(database)]
Reviewer = Annotated[str, Depends(reviewer)]
AppSettings = Annotated[Settings, Depends(settings_of)]

"""Request ids and one access log line per request, with the path template rather than raw ids or queries.

An exception nobody expected becomes the 500 envelope here, while the request id is still bound, so the client
can quote the same id the log line carries.
"""

from __future__ import annotations

import logging
import time
import uuid
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from callqa_shared.logs import REQUEST_ID

from .errors import envelope
from .messages import ErrorCode

log = logging.getLogger("callqa_api.access")

REQUEST_ID_HEADER = "X-Request-ID"
MAX_REQUEST_ID = 64


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        incoming = request.headers.get(REQUEST_ID_HEADER, "")
        request_id = incoming if incoming.isalnum() and len(incoming) <= MAX_REQUEST_ID else uuid.uuid4().hex
        token = REQUEST_ID.set(request_id)
        started = time.perf_counter()
        try:
            try:
                response = await call_next(request)
            except Exception as error:
                log.error("unhandled error", exc_info=error)
                response = envelope(500, ErrorCode.INTERNAL_ERROR)
            route = request.scope.get("route")
            log.info(
                "request",
                extra={
                    "method": request.method,
                    "route": getattr(route, "path", "unmatched"),
                    "status": response.status_code,
                    "duration_ms": round((time.perf_counter() - started) * 1000, 1),
                },
            )
            response.headers[REQUEST_ID_HEADER] = request_id
            return response
        finally:
            REQUEST_ID.reset(token)

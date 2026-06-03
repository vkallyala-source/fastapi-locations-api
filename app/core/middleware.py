from __future__ import annotations

import logging
import uuid
from typing import Callable

from fastapi import Request, Response

from app.core.logger import request_id_var

logger = logging.getLogger(__name__)


def _generate_request_id() -> str:
    return uuid.uuid4().hex


def request_id_middleware_factory():
    async def middleware(request: Request, call_next: Callable) -> Response:
        request_id = request.headers.get("X-Request-ID") or _generate_request_id()
        request.state.request_id = request_id

        # set the contextvar for this request, keep token to reset later
        token = request_id_var.set(request_id)

        logger.info("Incoming request %s %s [id=%s]", request.method, request.url.path, request_id)

        try:
            response = await call_next(request)
        finally:
            # ensure contextvar is reset to previous value after handling
            request_id_var.reset(token)

        response.headers["X-Request-ID"] = request_id
        logger.info("Outgoing response %s %s [id=%s] status=%s", request.method, request.url.path, request_id, response.status_code)
        return response

    return middleware

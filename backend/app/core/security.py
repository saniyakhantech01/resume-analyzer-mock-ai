import json
import logging
import os
import time
from collections import OrderedDict, deque
from uuid import uuid4

import anyio
from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteError

log = logging.getLogger("uvicorn.error")


def error(status, message):
    return JSONResponse(
        {"error": {"status": status, "message": message}}, status_code=status
    )


def install(app):
    buckets = OrderedDict()
    slots = anyio.CapacityLimiter(4)

    @app.exception_handler(StarletteError)
    async def http_error(request, exc):
        return error(
            exc.status_code,
            exc.detail
            if isinstance(exc, HTTPException)
            else "Invalid request or route.",
        )

    @app.exception_handler(RequestValidationError)
    async def validation(request, exc):
        return error(
            422,
            "Check the file and required fields. Enter 10–12,000 characters for the job description.",
        )

    @app.middleware("http")
    async def guard(request: Request, call_next):
        rid = str(uuid4())
        now = time.monotonic()

        async def process():
            if request.method != "POST":
                return await call_next(request)
            host = request.client.host if request.client else "unknown"
            recent = buckets.setdefault(host, deque())
            buckets.move_to_end(host)
            if len(buckets) > 4096:
                buckets.popitem(last=False)
            while recent and now - recent[0] >= 60:
                recent.popleft()
            if len(recent) >= int(os.getenv("RATE_LIMIT", "30")):
                return error(429, "Too many requests. Wait one minute.")
            recent.append(now)
            if not slots.available_tokens:
                return error(503, "Server busy. Retry shortly.")
            async with slots:
                limit = (
                    5600000
                    if request.url.path.endswith(("/resume/parse", "/v1/analyze"))
                    else 400000
                )
                total = 0
                parts = []
                with anyio.fail_after(20):
                    async for chunk in request.stream():
                        total += len(chunk)
                        if total > limit:
                            return error(413, "Request too large.")
                        parts.append(chunk)
                request._body = b"".join(parts)
                return await call_next(request)

        try:
            response = await process()
        except Exception:  # noqa: BLE001 - withhold parser diagnostics from responses
            response = error(500, "Processing failed. Check your input and retry.")
        response.headers.update(
            {
                "X-Request-ID": rid,
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
            }
        )
        log.info(
            json.dumps(
                {
                    "requestId": rid,
                    "status": response.status_code,
                    "ms": int((time.monotonic() - now) * 1000),
                }
            )
        )
        return response

    app.add_middleware(
        CORSMiddleware,
        allow_origins=os.getenv("ORIGINS", "http://localhost:5173").split(","),
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        expose_headers=["X-Request-ID"],
    )

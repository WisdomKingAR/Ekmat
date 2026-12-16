"""Response envelope and the five error codes of the API contract."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

log = logging.getLogger("ekmat")

STATUS = {"VALIDATION_ERROR": 400, "NOT_FOUND": 404, "RATE_LIMITED": 429, "UPSTREAM_FAILED": 502, "SERVER_ERROR": 500}


class AppError(Exception):
    def __init__(self, code: str, message: str, details: dict | None = None):
        super().__init__(message)
        self.code, self.message, self.details = code, message, details or {}


class UpstreamError(AppError):
    def __init__(self, message: str = "The search service did not respond correctly"):
        super().__init__("UPSTREAM_FAILED", message)


def ok(data) -> dict:
    return {"success": True, "message": "OK", "data": data}


def error_response(code: str, message: str, details: dict | None = None, headers: dict | None = None) -> JSONResponse:
    body = {"success": False, "error": {"code": code, "message": message, "details": details or {}}}
    return JSONResponse(body, status_code=STATUS[code], headers=headers)


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def _app_error(_: Request, exc: AppError):
        headers = None
        if "retryAfterSeconds" in exc.details:
            headers = {"Retry-After": str(exc.details["retryAfterSeconds"])}
        return error_response(exc.code, exc.message, exc.details, headers)

    @app.exception_handler(RequestValidationError)
    async def _invalid(_: Request, exc: RequestValidationError):
        # Field names only. The farmer's text is never echoed back or logged.
        fields = sorted({".".join(str(p) for p in e["loc"][1:]) or "body" for e in exc.errors()})
        return error_response("VALIDATION_ERROR", "Invalid request", {"fields": fields})

    @app.exception_handler(HTTPException)
    async def _http(_: Request, exc: HTTPException):
        if exc.status_code in (404, 405):
            return error_response("NOT_FOUND", "Not found")
        if exc.status_code < 500:
            return error_response("VALIDATION_ERROR", "Invalid request")
        return error_response("SERVER_ERROR", "Something went wrong")

    @app.exception_handler(Exception)
    async def _unexpected(_: Request, exc: Exception):
        log.error("unhandled %s", type(exc).__name__)  # type only: messages can carry query text
        return error_response("SERVER_ERROR", "Something went wrong")

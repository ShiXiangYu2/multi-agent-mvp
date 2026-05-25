"""Unified platform error handling."""

from __future__ import annotations

from enum import Enum
from typing import Any

from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class ErrorCode(str, Enum):
    """Standard platform error codes."""

    AUTH_INVALID_TOKEN = "AUTH_INVALID_TOKEN"
    AGENT_NOT_FOUND = "AGENT_NOT_FOUND"
    KNOWLEDGE_NOT_FOUND = "KNOWLEDGE_NOT_FOUND"
    MODEL_UNAVAILABLE = "MODEL_UNAVAILABLE"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    RATE_LIMITED = "RATE_LIMITED"
    SAFETY_BLOCKED = "SAFETY_BLOCKED"
    WORKFLOW_TIMEOUT = "WORKFLOW_TIMEOUT"
    AGENT_BUSY = "AGENT_BUSY"
    CONFIDENCE_TOO_LOW = "CONFIDENCE_TOO_LOW"
    CUSTOMER_COMPANY_NOT_FOUND = "CUSTOMER_COMPANY_NOT_FOUND"
    CONTACT_NOT_FOUND = "CONTACT_NOT_FOUND"
    SERVICE_CATALOG_NOT_FOUND = "SERVICE_CATALOG_NOT_FOUND"
    SERVICE_PACKAGE_NOT_FOUND = "SERVICE_PACKAGE_NOT_FOUND"
    SERVICE_ORDER_NOT_FOUND = "SERVICE_ORDER_NOT_FOUND"
    SERVICE_TASK_NOT_FOUND = "SERVICE_TASK_NOT_FOUND"
    MATERIAL_REQUIREMENT_NOT_FOUND = "MATERIAL_REQUIREMENT_NOT_FOUND"
    MATERIAL_SUBMISSION_NOT_FOUND = "MATERIAL_SUBMISSION_NOT_FOUND"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class PlatformException(Exception):
    """Exception converted to the platform-wide error response schema."""

    def __init__(
        self,
        code: str | ErrorCode,
        message: str,
        status_code: int = 400,
        detail: str | dict[str, Any] | None = "",
    ) -> None:
        self.code = code.value if isinstance(code, ErrorCode) else code
        self.message = message
        self.status_code = status_code
        self.detail = detail if detail is not None else ""
        super().__init__(message)


async def platform_exception_handler(
    request: Request,
    exc: PlatformException,
) -> JSONResponse:
    """Convert PlatformException into the unified JSON error format."""

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "detail": exc.detail,
            }
        },
    )


async def request_validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Convert request validation errors into the unified JSON error format."""

    return JSONResponse(
        status_code=400,
        content={
            "error": {
                "code": ErrorCode.VALIDATION_ERROR.value,
                "message": "Request validation failed",
                "detail": jsonable_encoder(exc.errors()),
            }
        },
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Convert uncaught exceptions into the unified JSON error format."""

    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": ErrorCode.INTERNAL_ERROR,
                "message": "Internal server error",
                "detail": "",
            }
        },
    )

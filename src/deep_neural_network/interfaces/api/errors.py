"""HTTP error types and global exception-to-JSON-envelope handlers."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from deep_neural_network.domain.errors import (
    ArtifactIntegrityError,
    DatasetError,
    DomainError,
    ModelNotTrainedError,
    ProtocolSamplingError,
    TaskNotActiveError,
    ValidationError,
)
from deep_neural_network.interfaces.api.schemas import ErrorDetailDto, ErrorResponseDto


class ApiError(Exception):
    """Base HTTP protocol-level exception mapped to ErrorResponseDto."""

    def __init__(self, *, status_code: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


class ApiNotFoundError(ApiError):
    def __init__(self, message: str) -> None:
        super().__init__(status_code=404, code="RESOURCE_NOT_FOUND", message=message)


class UploadTooLargeError(ApiError):
    def __init__(self, max_bytes: int) -> None:
        super().__init__(
            status_code=413,
            code="PAYLOAD_TOO_LARGE",
            message=f"Uploaded file exceeds maximum allowed size of {max_bytes} bytes.",
        )


class UnsupportedMediaError(ApiError):
    def __init__(self, content_type: str) -> None:
        super().__init__(
            status_code=415,
            code="UNSUPPORTED_MEDIA_TYPE",
            message=f"Unsupported upload content_type '{content_type}'; expected image/*.",
        )


def _json_error_response(
    *,
    status_code: int,
    code: str,
    message: str,
    details: list[dict[str, Any]] | None = None,
) -> JSONResponse:
    payload = ErrorResponseDto(error=ErrorDetailDto(code=code, message=message, details=details))
    return JSONResponse(status_code=status_code, content=payload.model_dump())


def _map_domain_error(exc: DomainError) -> tuple[int, str]:
    if isinstance(exc, (ArtifactIntegrityError, ModelNotTrainedError, TaskNotActiveError)):
        if isinstance(exc, TaskNotActiveError):
            return 409, "TASK_NOT_ACTIVE"
        if isinstance(exc, ModelNotTrainedError):
            return 409, "MODEL_NOT_TRAINED"
        return 409, "ARTIFACT_INTEGRITY_ERROR"
    if isinstance(exc, DatasetError):
        return 400, "INVALID_IMAGE_DATA"
    if isinstance(exc, ProtocolSamplingError):
        return 400, "PROTOCOL_SAMPLING_ERROR"
    if isinstance(exc, ValidationError):
        return 422, "DOMAIN_VALIDATION_ERROR"
    return 400, "DOMAIN_ERROR"


def register_exception_handlers(app: FastAPI) -> None:
    """Attach uniform JSON error envelope handlers without leaking internal stack traces."""

    @app.exception_handler(ApiError)
    async def handle_api_error(_request: Request, exc: ApiError) -> JSONResponse:
        return _json_error_response(
            status_code=exc.status_code,
            code=exc.code,
            message=exc.message,
        )

    @app.exception_handler(DomainError)
    async def handle_domain_error(_request: Request, exc: DomainError) -> JSONResponse:
        status_code, code = _map_domain_error(exc)
        return _json_error_response(
            status_code=status_code,
            code=code,
            message=str(exc),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_request_validation(
        _request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        sanitized: list[dict[str, Any]] = [
            {
                "loc": [str(part) for part in err.get("loc", ())],
                "msg": str(err.get("msg", "Invalid input")),
                "type": str(err.get("type", "value_error")),
            }
            for err in exc.errors()
        ]
        return _json_error_response(
            status_code=422,
            code="REQUEST_VALIDATION_ERROR",
            message="Request parameters or form payload failed schema validation.",
            details=sanitized,
        )

    @app.exception_handler(HTTPException)
    async def handle_http_exception(_request: Request, exc: HTTPException) -> JSONResponse:
        return _json_error_response(
            status_code=exc.status_code,
            code=f"HTTP_{exc.status_code}",
            message=str(exc.detail),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, _exc: Exception) -> JSONResponse:
        return _json_error_response(
            status_code=500,
            code="INTERNAL_SERVER_ERROR",
            message="An unexpected internal server error occurred.",
        )

"""Enveloppe d'erreur publique (API V1.2 §5.5 et §7)."""

from __future__ import annotations

from typing import Literal

from .metadata import BaseResponse, StrictModel, StrictStr

PublicErrorCode = Literal[
    "INVALID_MULTIPART",
    "FILE_MISSING",
    "FILE_EMPTY",
    "INVALID_FORM_FIELD",
    "UNSUPPORTED_MEDIA_TYPE",
    "UPLOAD_FORBIDDEN",
    "INPUT_TOO_LARGE",
    "INPUT_FORMAT",
    "INPUT_DECODE",
    "INPUT_DOMAIN",
    "INPUT_PREPROCESS",
    "TOO_MANY_REQUESTS",
    "MODEL_UNAVAILABLE",
    "SERVICE_UNAVAILABLE",
    "INTERNAL_ERROR",
    "GATEWAY_TIMEOUT",
    "METHOD_NOT_ALLOWED",
    "ROUTE_NOT_FOUND",
]


class PublicError(StrictModel):
    code: PublicErrorCode
    message: StrictStr
    retryable: bool


class ErrorResponse(BaseResponse):
    error: PublicError

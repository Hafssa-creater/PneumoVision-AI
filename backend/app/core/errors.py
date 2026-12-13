"""Erreurs publiques, matrice IA -> HTTP et gestionnaires normalises (API V1.2 §7).

Regles appliquees :
- jamais de champ ``detail`` FastAPI, de trace, de chemin ni de message IA brut ;
- meme ``request_id`` dans l'en-tete ``X-Request-ID`` et dans le corps ;
- ``Cache-Control: no-store`` sur toutes les reponses du service.
"""

from __future__ import annotations

import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import Response
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from ..schemas.errors import ErrorResponse, PublicError
from ..schemas.metadata import API_VERSION

logger = logging.getLogger("pneumovision.api")

# Messages de facade maitrises (API §7.2). Aucun detail technique.
PUBLIC_MESSAGES: dict[str, str] = {
    "INVALID_MULTIPART": "Requête invalide.",
    "FILE_MISSING": "Choisir un fichier autorisé non vide.",
    "FILE_EMPTY": "Choisir un fichier autorisé non vide.",
    "INVALID_FORM_FIELD": "Option Grad-CAM invalide.",
    "UNSUPPORTED_MEDIA_TYPE": "Format non pris en charge.",
    "UPLOAD_FORBIDDEN": "Seuls les fichiers autorisés sont acceptés.",
    "INPUT_TOO_LARGE": "Fichier au-delà des limites du service.",
    "INPUT_FORMAT": "Format d'image non pris en charge.",
    "INPUT_DECODE": "Image illisible ou non admissible.",
    "INPUT_DOMAIN": "Image hors du domaine admis par le service.",
    "INPUT_PREPROCESS": "Image non préparable selon la recette du modèle.",
    "TOO_MANY_REQUESTS": "Service occupé, réessayer ultérieurement.",
    "MODEL_UNAVAILABLE": "Modèle indisponible dans ce périmètre.",
    "SERVICE_UNAVAILABLE": "Service temporairement indisponible.",
    "INTERNAL_ERROR": "Une erreur interne empêche l'analyse.",
    "GATEWAY_TIMEOUT": "Délai de réponse dépassé.",
    "ROUTE_NOT_FOUND": "Ressource introuvable.",
    "METHOD_NOT_ALLOWED": "Méthode non autorisée pour cette ressource.",
}

RETRYABLE = {"TOO_MANY_REQUESTS", "SERVICE_UNAVAILABLE", "GATEWAY_TIMEOUT"}

COMMON_HEADERS = {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"}


class ApiError(Exception):
    """Echec entier d'une requete, projete en ErrorResponse."""

    def __init__(self, status_code: int, code: str, *, retryable: bool | None = None,
                 retry_after: int | None = None, internal: str | None = None) -> None:
        super().__init__(code)
        if code not in PUBLIC_MESSAGES:
            raise ValueError(f"code public inconnu : {code}")
        self.status_code = status_code
        self.code = code
        self.retryable = code in RETRYABLE if retryable is None else retryable
        self.retry_after = retry_after
        self.internal = internal  # journal interne nettoye, jamais renvoye


# ---------------------------------------------------------------------------
# Matrice exhaustive des 21 codes IA (API §7.1)
# ---------------------------------------------------------------------------

IA_CODES = frozenset({
    "MODEL_UNAVAILABLE", "ARTIFACT_INTEGRITY", "ARTIFACT_UNTRUSTED", "CONFIG_UNSUPPORTED",
    "INPUT_TOO_LARGE", "INPUT_FORMAT", "INPUT_DECODE", "INPUT_DOMAIN", "INPUT_PREPROCESS",
    "CONTEXT_MISMATCH", "CLASS_INDEX_INVALID", "MODEL_OUTPUT_INVALID",
    "CAM_CONSTANT", "CAM_GRADIENT", "CAM_GEOMETRY", "CAM_FAILED", "RESOURCE_EXHAUSTED",
    "DATA_CONTRACT_VIOLATION", "EVALUATION_FORBIDDEN", "EXPORT_FORBIDDEN", "INTERNAL_ERROR",
})


class EngineError(Exception):
    """Equivalent cote M3 de ``IAError`` (IA §9) : code, message, retryable, stage."""

    def __init__(self, code: str, message: str = "", *, retryable: bool = False,
                 stage: str = "predict") -> None:
        if code not in IA_CODES:
            raise ValueError(f"code IA inconnu : {code}")
        super().__init__(code)
        self.code = code
        self.message = message  # interne : jamais renvoye au client
        self.retryable = retryable
        self.stage = stage


def ia_error_to_api(error: EngineError) -> ApiError:
    """Projeter une IAError qui fait echouer TOUTE la requete (pas la branche XAI partielle)."""
    code, stage = error.code, error.stage
    if code in ("MODEL_UNAVAILABLE", "ARTIFACT_INTEGRITY", "ARTIFACT_UNTRUSTED", "CONFIG_UNSUPPORTED"):
        return ApiError(503, "MODEL_UNAVAILABLE", internal=f"{stage}:{code}")
    if code == "INPUT_TOO_LARGE":
        return ApiError(413, "INPUT_TOO_LARGE", internal=f"{stage}:{code}")
    if code == "INPUT_FORMAT":
        return ApiError(415, "INPUT_FORMAT", internal=f"{stage}:{code}")
    if code == "INPUT_DECODE":
        # Cause non etablie par un champ dedie : rejet sur d'un contenu reconnu (422).
        return ApiError(422, "INPUT_DECODE", internal=f"{stage}:{code}")
    if code == "INPUT_DOMAIN":
        return ApiError(422, "INPUT_DOMAIN", internal=f"{stage}:{code}")
    if code == "INPUT_PREPROCESS":
        if stage in ("decode", "prepare"):
            return ApiError(422, "INPUT_PREPROCESS", internal=f"{stage}:{code}")
        return ApiError(500, "INTERNAL_ERROR", internal=f"{stage}:{code}")
    if code == "RESOURCE_EXHAUSTED":
        return ApiError(503, "SERVICE_UNAVAILABLE", retryable=True, internal=f"{stage}:{code}")
    if code == "EXPORT_FORBIDDEN" and stage == "load":
        return ApiError(503, "MODEL_UNAVAILABLE", internal=f"{stage}:{code}")
    # CONTEXT_MISMATCH, CLASS_INDEX_INVALID, MODEL_OUTPUT_INVALID, CAM_* hors branche
    # XAI isolee, DATA_CONTRACT_VIOLATION, EVALUATION_FORBIDDEN, EXPORT_FORBIDDEN,
    # INTERNAL_ERROR : echec entier, aucun resultat partiel.
    return ApiError(500, "INTERNAL_ERROR", internal=f"{stage}:{code}")


# ---------------------------------------------------------------------------
# Identifiant de requete et en-tetes communs (middleware ASGI pur)
# ---------------------------------------------------------------------------


def get_request_id(request: Request) -> str:
    rid = getattr(request.state, "request_id", None)
    if not rid:
        rid = str(uuid.uuid4())
        request.state.request_id = rid
    return rid


class RequestContextMiddleware:
    """Genere un request_id opaque serveur et pose les en-tetes communs.

    L'eventuel X-Request-ID envoye par le client est ignore (non fiable).
    """

    def __init__(self, app: ASGIApp, extra_headers: dict[str, str] | None = None) -> None:
        self.app = app
        self.extra = [(k.lower().encode("ascii"), v.encode("ascii"))
                      for k, v in (extra_headers or {}).items()]

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request_id = str(uuid.uuid4())
        scope.setdefault("state", {})["request_id"] = request_id

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = [(k, v) for k, v in message.get("headers", [])
                           if k.lower() not in (b"x-request-id", b"cache-control")]
                headers.append((b"x-request-id", request_id.encode("ascii")))
                headers.append((b"cache-control", b"no-store"))
                headers.append((b"x-content-type-options", b"nosniff"))
                headers.extend(h for h in self.extra if h not in headers)
                message["headers"] = headers
            await send(message)

        await self.app(scope, receive, send_with_headers)


def error_response(request: Request, error: ApiError, extra_headers: dict | None = None) -> Response:
    request_id = get_request_id(request)
    body = ErrorResponse(
        request_id=request_id,
        api_version=API_VERSION,
        error=PublicError(code=error.code, message=PUBLIC_MESSAGES[error.code], retryable=error.retryable),
    )
    headers = {"X-Request-ID": request_id, **COMMON_HEADERS}
    if error.retry_after is not None:
        headers["Retry-After"] = str(error.retry_after)
    if extra_headers:
        headers.update(extra_headers)
    logger.info("request_id=%s status=%s code=%s internal=%s", request_id,
                error.status_code, error.code, error.internal or "-")
    return Response(content=body.model_dump_json(), status_code=error.status_code,
                    media_type="application/json", headers=headers)


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def _api_error(request: Request, exc: ApiError) -> Response:
        return error_response(request, exc, getattr(request.app.state, "mode_headers", None))

    @app.exception_handler(EngineError)
    async def _engine_error(request: Request, exc: EngineError) -> Response:
        return error_response(request, ia_error_to_api(exc), getattr(request.app.state, "mode_headers", None))

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(request: Request, exc: StarletteHTTPException) -> Response:
        if exc.status_code == 404:
            error = ApiError(404, "ROUTE_NOT_FOUND")
        elif exc.status_code == 405:
            error = ApiError(405, "METHOD_NOT_ALLOWED")
        elif exc.status_code == 413:
            error = ApiError(413, "INPUT_TOO_LARGE")
        elif exc.status_code == 415:
            error = ApiError(415, "UNSUPPORTED_MEDIA_TYPE")
        elif 400 <= exc.status_code < 500:
            error = ApiError(400, "INVALID_MULTIPART")
        else:
            error = ApiError(500, "INTERNAL_ERROR")
        return error_response(request, error, getattr(request.app.state, "mode_headers", None))

    @app.exception_handler(RequestValidationError)
    async def _validation_error(request: Request, exc: RequestValidationError) -> Response:
        # Jamais le 422 automatique de FastAPI : il recopierait l'entree.
        return error_response(request, ApiError(400, "INVALID_MULTIPART"),
                              getattr(request.app.state, "mode_headers", None))

    @app.exception_handler(Exception)
    async def _unexpected(request: Request, exc: Exception) -> Response:
        logger.error("request_id=%s erreur inattendue type=%s", get_request_id(request), type(exc).__name__)
        return error_response(request, ApiError(500, "INTERNAL_ERROR"),
                              getattr(request.app.state, "mode_headers", None))

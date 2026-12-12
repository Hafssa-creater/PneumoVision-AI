"""Les six operations exclusives du contrat API V1.2 (§3) — aucune route metier de plus."""

from __future__ import annotations

from fastapi import APIRouter, Request
from fastapi.responses import Response
from starlette.concurrency import run_in_threadpool

from ..core.errors import ApiError, get_request_id
from ..schemas.errors import ErrorResponse
from ..schemas.metadata import (
    API_VERSION,
    ExamplesResponse,
    HealthResponse,
    MetricsResponse,
    ModelInfoResponse,
    ReadyResponse,
)
from ..schemas.prediction import PredictResponse
from ..services.inference import run_prediction
from ..services.public_metadata import (
    examples_response,
    metrics_response,
    model_info_response,
    ready_response,
)
from ..services.upload_validation import parse_predict_request, reject_query_and_body_on_get

router = APIRouter()

JSON = "application/json"


def _json(model, status_code: int = 200) -> Response:
    return Response(content=model.model_dump_json(), status_code=status_code, media_type=JSON)


def _errors(*codes: int) -> dict:
    return {code: {"model": ErrorResponse} for code in codes}


@router.get("/health", operation_id="getHealth", tags=["service"],
            responses={200: {"model": HealthResponse}, **_errors(500, 503)})
async def get_health(request: Request) -> Response:
    """Le processus HTTP repond. Ne prouve PAS qu'un modele est pret."""
    reject_query_and_body_on_get(request)
    return _json(HealthResponse(request_id=get_request_id(request), api_version=API_VERSION,
                                service="pneumovision-api", status="ok"))


@router.get("/ready", operation_id="getReady", tags=["service"],
            responses={200: {"model": ReadyResponse}, 503: {"model": ReadyResponse},
                       **_errors(500)})
async def get_ready(request: Request) -> Response:
    """Capacite autorisee reelle ; 503 avec le meme schema si non pret."""
    reject_query_and_body_on_get(request)
    body = ready_response(request.app.state.registry, get_request_id(request))
    return _json(body, 200 if body.status == "ok" else 503)


@router.get("/api/v1/model-info", operation_id="getModelInfo", tags=["modele"],
            responses={200: {"model": ModelInfoResponse}, **_errors(500, 503)})
async def get_model_info(request: Request) -> Response:
    reject_query_and_body_on_get(request)
    settings = request.app.state.settings
    limits = {
        "max_multipart_bytes": settings.max_multipart_bytes,
        "max_response_bytes": settings.max_response_bytes,
        "max_examples": settings.max_examples,
        "max_examples_response_bytes": settings.max_examples_response_bytes,
    }
    return _json(model_info_response(request.app.state.registry, get_request_id(request), limits))


@router.get("/api/v1/metrics", operation_id="getMetrics", tags=["modele"],
            responses={200: {"model": MetricsResponse}, **_errors(500, 503)})
async def get_metrics(request: Request) -> Response:
    reject_query_and_body_on_get(request)
    return _json(metrics_response(request.app.state.registry, get_request_id(request)))


@router.get("/api/v1/examples", operation_id="getExamples", tags=["modele"],
            responses={200: {"model": ExamplesResponse}, **_errors(500, 503)})
async def get_examples(request: Request) -> Response:
    reject_query_and_body_on_get(request)
    settings = request.app.state.settings
    return _json(examples_response(request.app.state.registry, get_request_id(request),
                                   max_examples=settings.max_examples,
                                   max_bytes=settings.max_examples_response_bytes))


PREDICT_BODY = {
    "requestBody": {
        "required": True,
        "content": {
            "multipart/form-data": {
                "schema": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["file"],
                    "properties": {
                        "file": {"type": "string", "format": "binary"},
                        "include_gradcam": {"type": "boolean", "default": True},
                    },
                },
                "encoding": {
                    "file": {"contentType": "image/png, image/jpeg, application/octet-stream"},
                    "include_gradcam": {"contentType": "text/plain"},
                },
            }
        },
    }
}


@router.post("/api/v1/predict", operation_id="predict", tags=["prediction"],
             openapi_extra=PREDICT_BODY,
             responses={200: {"model": PredictResponse},
                        **_errors(400, 403, 413, 415, 422, 429, 500, 503, 504)})
async def predict(request: Request) -> Response:
    """Une image PNG/JPEG -> scores + image canonique + Grad-CAM eventuelle."""
    registry = request.app.state.registry
    settings = request.app.state.settings
    if not registry.prediction_allowed:
        raise ApiError(503, "MODEL_UNAVAILABLE", internal="predict: service non pret")
    # Instantane fige pour toute la requete : pas de melange de versions.
    snapshot, engine = registry.snapshot, registry.engine
    if not registry.admission.acquire(blocking=False):
        raise ApiError(429, "TOO_MANY_REQUESTS", internal="admission saturee")
    try:
        upload = await parse_predict_request(
            request, max_multipart_bytes=settings.max_multipart_bytes,
            web_limits=snapshot.web_limits)
        body = await run_in_threadpool(
            run_prediction, snapshot=snapshot, engine=engine, gate=registry.gate,
            content=upload.content, fmt=upload.format,
            include_gradcam=upload.include_gradcam, request_id=get_request_id(request),
            max_response_bytes=settings.max_response_bytes)
    finally:
        registry.admission.release()
    # Recontrole avant emission : release non retiree, meme instantane.
    if not registry.accepting or registry.snapshot is not snapshot:
        raise ApiError(503, "MODEL_UNAVAILABLE", internal="predict: release retiree pendant la requete")
    return Response(content=body, media_type=JSON)

"""Projections publiques : ready, model-info, metrics, examples (API V1.2 §§3.2-3.5).

Projection allowlist uniquement : jamais de chemin, de hash prive, de run_id
ni de valeur reconstruite. Une absence connue n'est jamais remplacee par une
valeur fictive.
"""

from __future__ import annotations

import base64

from ..core.errors import ApiError
from ..schemas.metadata import (
    API_VERSION,
    ExamplesResponse,
    MetricsResponse,
    ModelInfoResponse,
    ReadyResponse,
)
from .model_registry import Registry


def ready_response(registry: Registry, request_id: str) -> ReadyResponse:
    state = registry.ready
    return ReadyResponse(
        request_id=request_id, api_version=API_VERSION, research_only=True,
        status=state.status, model_loaded=state.model_loaded,
        release_verified=state.release_verified,
        prediction_available=state.prediction_available,
        gradcam_available=state.gradcam_available,
        examples_available=state.examples_available,
        model_version=state.model_version, promotion_level=state.promotion_level,
        reason_code=state.reason_code,
    )


def model_info_response(registry: Registry, request_id: str, transport_limits: dict) -> ModelInfoResponse:
    """200 uniquement pour une release promue et communicable ; sinon 503 generique."""
    if registry.ready.status != "ok" or registry.public_model_info is None:
        raise ApiError(503, "MODEL_UNAVAILABLE", internal="model-info: aucune release promue")
    return ModelInfoResponse(
        request_id=request_id, api_version=API_VERSION, research_only=True,
        prediction_available=registry.ready.prediction_available,
        gradcam_available=registry.ready.gradcam_available,
        transport_limits=transport_limits,
        **registry.public_model_info,
    )


def metrics_response(registry: Registry, request_id: str) -> MetricsResponse:
    """Lire uniquement les metriques autorisees de la release ; aucune metrique inventee."""
    if registry.ready.status == "ok" and registry.public_metrics is not None:
        return MetricsResponse(request_id=request_id, api_version=API_VERSION,
                               research_only=True, **registry.public_metrics)
    reasons = {
        "dev_mock": "Mode MOCK/FIXTURE : aucune métrique réelle n'est disponible ni simulée.",
        "local_draft": ("Brouillon local : la diffusion des métriques n'est pas autorisée "
                        "(droit « metrics_disclosure » non vérifié)."),
    }
    reason = reasons.get(registry.mode, "Aucune release promue : aucune métrique communicable.")
    return MetricsResponse(
        request_id=request_id, api_version=API_VERSION, research_only=True,
        status="not_available", promotion_level=None, plan=None, deferred_experiments=[],
        metrics=None, reason=reason, warnings=[],
    )


def examples_response(registry: Registry, request_id: str, *, max_examples: int,
                      max_bytes: int) -> ExamplesResponse:
    warnings: list[str] = []
    if not registry.examples:
        return ExamplesResponse(
            request_id=request_id, api_version=API_VERSION, research_only=True,
            status="not_available", count=0, items=[],
            reason="Aucun catalogue d'exemples autorisé n'est configuré.", warnings=[],
        )
    items, total = [], 0
    for example in registry.examples[:max_examples]:
        content: bytes = example["content"]
        encoded = base64.b64encode(content).decode("ascii")
        if total + len(encoded) > max_bytes:
            warnings.append("Catalogue tronqué pour respecter la taille de réponse autorisée.")
            break
        total += len(encoded)
        items.append({
            "example_id": example["example_id"],
            "title": example["title"],
            "format": example["format"],
            "media_type": "image/png" if example["format"] == "png" else "image/jpeg",
            "byte_length": len(content),
            "data_base64": encoded,
            "license_note": "Image synthétique non médicale générée par le projet ; aucune donnée patient.",
            "redistribution_verified": True,
            "is_synthetic": True,
            "research_only": True,
        })
    if registry.mode == "dev_mock":
        warnings.append("MOCK/FIXTURE : exemples techniques synthétiques, sans valeur médicale.")
    elif registry.mode == "local_draft":
        warnings.append("Exemples synthétiques non médicaux : le résultat du modèle sur ces motifs n'a aucun sens clinique.")
    return ExamplesResponse(
        request_id=request_id, api_version=API_VERSION, research_only=True,
        status="available", count=len(items), items=items, reason=None, warnings=warnings,
    )

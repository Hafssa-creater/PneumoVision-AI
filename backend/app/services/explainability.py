"""Projection HTTP du resultat Grad-CAM (API V1.2 §§4.2, 4.5) — aucun calcul de carte.

La carte float32 et le masque booleen du moteur sont transportes SANS PERTE :
- carte : IEEE 754 binary32 petit-boutiste, ordre C (ligne par ligne) ;
- masque : un octet par booleen, 0 = faux, 1 = vrai.
"""

from __future__ import annotations

import base64
import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

import numpy as np

from ..core.errors import ApiError, EngineError
from ..schemas.prediction import GradCAMWire, HeatmapPayload, ValidMaskPayload

if TYPE_CHECKING:  # pragma: no cover
    from .inference import GradCAMResult, PredictionResult, PreparedImage

CAM_WARNING = (
    "Grad-CAM : visualisation explicative, pas une localisation pathologique "
    "validée ni une segmentation."
)
XAI_ISOLATED_CODES = {"CAM_CONSTANT", "CAM_GRADIENT", "CAM_GEOMETRY", "CAM_FAILED"}
# Tolerances de parite entre les deux passes, reprises du predicteur M2
# (predictor.py : rtol=1e-5, atol=1e-6) ; a confirmer dans le contrat approuve.
PARITY_RTOL = 1e-5
PARITY_ATOL = 1e-6


@dataclass(frozen=True)
class XaiOutcome:
    wire: GradCAMWire


def _internal(reason: str) -> ApiError:
    return ApiError(500, "INTERNAL_ERROR", internal=reason)


def _unavailable(result: "PredictionResult", reason: str, error_code: str | None,
                 warning: str = CAM_WARNING) -> XaiOutcome:
    return XaiOutcome(GradCAMWire(
        status="unavailable", class_index=result.predicted_index,
        class_label=result.predicted_class, heatmap=None, valid_mask=None,
        error_code=error_code, reason=reason, warning=warning,
    ))


def _close(a: float, b: float) -> bool:
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= PARITY_ATOL + PARITY_RTOL * abs(b)


def encode_heatmap(heatmap: np.ndarray) -> HeatmapPayload:
    little = np.ascontiguousarray(heatmap, dtype="<f4")
    raw = little.tobytes(order="C")
    return HeatmapPayload(
        encoding="base64", dtype="float32", byte_order="little", order="C",
        shape=tuple(int(d) for d in little.shape), byte_length=len(raw),
        data_base64=base64.b64encode(raw).decode("ascii"),
    )


def encode_mask(mask: np.ndarray) -> ValidMaskPayload:
    raw = np.ascontiguousarray(mask, dtype=np.uint8).tobytes(order="C")
    return ValidMaskPayload(
        encoding="base64", dtype="uint8", logical_dtype="bool", order="C",
        shape=tuple(int(d) for d in mask.shape), byte_length=len(raw),
        data_base64=base64.b64encode(raw).decode("ascii"),
    )


def project_gradcam(cam: "GradCAMResult | None", prepared: "PreparedImage",
                    result: "PredictionResult", *, error: EngineError | None = None) -> XaiOutcome:
    """Classer l'issue XAI : ok, indisponible isolee (partial) ou echec entier (500)."""
    if error is not None:
        if error.code in XAI_ISOLATED_CODES:
            return _unavailable(result, "IA_XAI_UNAVAILABLE", error.code)
        if error.code == "RESOURCE_EXHAUSTED":
            return _unavailable(result, "XAI_RESOURCE_LIMIT", "RESOURCE_EXHAUSTED")
        # CONTEXT_MISMATCH, CLASS_INDEX_INVALID, INTERNAL_ERROR... : echec entier.
        raise error

    # 1. Identite : meme contexte, memes versions, meme cible, meme geometrie.
    if (cam.context_id != prepared.context_id
            or (cam.model_version, cam.mapping_version, cam.preprocess_version)
            != (result.model_version, result.mapping_version, result.preprocess_version)
            or cam.class_index != result.predicted_index
            or cam.class_label != result.predicted_class
            or cam.geometry != prepared.geometry):
        raise _internal("CONTEXT_MISMATCH: gradcam")
    if not isinstance(cam.warning, str) or not cam.warning:
        raise _internal("gradcam: avertissement absent")
    warning = cam.warning  # avertissement IA recopie fidelement (API §4.5)

    if cam.status == "unavailable":
        if cam.error_code in XAI_ISOLATED_CODES:
            return _unavailable(result, "IA_XAI_UNAVAILABLE", cam.error_code, warning)
        if cam.error_code == "RESOURCE_EXHAUSTED":
            return _unavailable(result, "XAI_RESOURCE_LIMIT", "RESOURCE_EXHAUSTED", warning)
        raise _internal("gradcam: code d'indisponibilite inconnu")
    if cam.status != "ok":
        raise _internal("gradcam: statut inconnu")

    # 2. Parite des logits des deux passes (identite deja sure) : sinon CAM_FAILED isole.
    pass_logits = cam.pass_logits
    if (pass_logits is None or len(pass_logits) != len(result.logits)
            or not all(_close(a, b) for a, b in zip(pass_logits, result.logits))):
        return _unavailable(result, "IA_XAI_UNAVAILABLE", "CAM_FAILED", warning)

    # 3. Carte et masque : formes, types et valeurs exactes, sans correction.
    hw = tuple(prepared.geometry["canonical_hw"])
    heatmap, mask = cam.heatmap, cam.valid_mask
    if (not isinstance(heatmap, np.ndarray) or not isinstance(mask, np.ndarray)
            or heatmap.dtype != np.float32 or mask.dtype != np.bool_
            or heatmap.shape != hw or mask.shape != hw):
        raise _internal("gradcam: carte ou masque de type/forme invalide")
    if not np.isfinite(heatmap).all() or heatmap.min() < 0.0 or heatmap.max() > 1.0:
        raise _internal("gradcam: valeurs de carte hors [0, 1]")
    if not mask.any() or np.any(heatmap[~mask] != 0.0):
        raise _internal("gradcam: masque vide ou carte non nulle hors couverture")

    return XaiOutcome(GradCAMWire(
        status="ok", class_index=result.predicted_index, class_label=result.predicted_class,
        heatmap=encode_heatmap(heatmap), valid_mask=encode_mask(mask),
        error_code=None, reason=None, warning=warning,
    ))

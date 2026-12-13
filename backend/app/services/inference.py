"""Orchestration HTTP du moteur IA, sans dupliquer la science (G11 §9.6, API §3.6).

Ce module :
- definit l'interface moteur attendue par M3 (IA V1.2 §7 : decode_image,
  prepare_image, predict, generate_gradcam) et ses objets internes ;
- controle l'identite, les versions, la geometrie et le rendu canonique ;
- protege TOUS les forwards par un verrou exclusif par instance de modele ;
- projette le resultat en ``PredictResponse`` (aucun softmax, aucun resize,
  aucun calcul Grad-CAM cote backend).
"""

from __future__ import annotations

import base64
import math
import struct
import threading
from dataclasses import dataclass
from typing import Any, Protocol

from pydantic import ValidationError

from ..core.errors import ApiError, EngineError
from ..schemas.metadata import API_VERSION
from ..schemas.prediction import (
    CanonicalImage,
    GeometryWire,
    GradCAMWire,
    PredictResponse,
    b64_length,
)
from .explainability import CAM_WARNING, XaiOutcome, project_gradcam

PREDICTION_WARNING = (
    "Prototype de recherche uniquement — pas de diagnostic médical. "
    "Scores du modèle non validés pour un usage clinique."
)
# Tolerance PROVISOIRE de somme des scores, a remplacer par la valeur approuvee M2.
SCORE_SUM_TOLERANCE = 1e-4
# Marge majoree pour le JSON hors payloads Base64 (scores, geometrie, enveloppe).
JSON_OVERHEAD_BYTES = 64 * 1024

# ---------------------------------------------------------------------------
# Objets internes du moteur (IA V1.2 §7) — jamais exposes tels quels en HTTP
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CanonicalDisplay:
    png_bytes: bytes
    channels: int
    bit_depth: int


@dataclass(frozen=True)
class DecodedImage:
    pixels: Any
    format: str
    decode_context: dict


@dataclass(frozen=True)
class PreparedImage:
    tensor: Any
    geometry: dict
    model_version: str
    preprocess_version: str
    context_id: str
    canonical_display: CanonicalDisplay


@dataclass(frozen=True)
class ClassScoreIA:
    class_index: int
    class_label: str
    score: float


@dataclass(frozen=True)
class PredictionResult:
    status: str
    logits: tuple[float, ...]
    scores: tuple[ClassScoreIA, ...]
    predicted_class: str | None
    predicted_index: int | None
    model_version: str
    mapping_version: str
    preprocess_version: str
    context_id: str
    score_method: str
    abstention_reason: str | None
    warning: str


@dataclass(frozen=True)
class GradCAMResult:
    status: str
    class_index: int
    class_label: str
    model_version: str
    mapping_version: str
    preprocess_version: str
    context_id: str
    pass_logits: tuple[float, ...] | None
    heatmap: Any  # numpy float32 [Hc, Wc] ou None
    valid_mask: Any  # numpy bool [Hc, Wc] ou None
    geometry: dict
    error_code: str | None
    warning: str


class Engine(Protocol):
    def decode_image(self, content: bytes, format: str) -> DecodedImage: ...
    def prepare_image(self, image: DecodedImage) -> PreparedImage: ...
    def predict(self, image: PreparedImage) -> PredictionResult: ...
    def generate_gradcam(self, image: PreparedImage, class_index: int) -> GradCAMResult: ...


@dataclass(frozen=True)
class ReleaseSnapshot:
    """Instantane immuable fixe au debut de chaque requete (API §6.4)."""

    model_version: str
    mapping_version: str
    preprocess_version: str
    class_order: tuple[str, ...]
    score_method: str
    promotion_level: str | None
    plan: str | None
    deferred_experiments: tuple[str, ...]
    web_limits: dict
    is_dev_mock: bool = False


# ---------------------------------------------------------------------------
# Controles de coherence (aucun recalcul scientifique)
# ---------------------------------------------------------------------------

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_ALLOWED_PNG_CHUNKS = {b"IHDR", b"IDAT", b"IEND"}


def _internal(reason: str) -> ApiError:
    return ApiError(500, "INTERNAL_ERROR", internal=reason)


def check_canonical_png(display: CanonicalDisplay, canonical_hw: tuple[int, int]) -> None:
    """Verifier le PNG d'affichage du moteur : signature, IHDR exact, aucun chunk annexe."""
    data = display.png_bytes
    if not isinstance(data, bytes) or len(data) < 57 or not data.startswith(_PNG_SIGNATURE):
        raise _internal("canonical: signature PNG absente")
    if display.channels not in (1, 3) or display.bit_depth != 8:
        raise _internal("canonical: canaux ou profondeur invalides")
    offset = len(_PNG_SIGNATURE)
    chunks: list[bytes] = []
    ihdr = None
    while offset < len(data):
        if offset + 8 > len(data):
            raise _internal("canonical: chunk tronque")
        (length,) = struct.unpack(">I", data[offset:offset + 4])
        ctype = data[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(data):
            raise _internal("canonical: chunk hors limites")
        if ctype not in _ALLOWED_PNG_CHUNKS:
            raise _internal("canonical: chunk PNG non autorise")
        if ctype == b"IHDR":
            ihdr = data[offset + 8:offset + 8 + length]
        chunks.append(ctype)
        offset = end
        if ctype == b"IEND":
            break
    if offset != len(data) or not chunks or chunks[0] != b"IHDR" or chunks[-1] != b"IEND" or ihdr is None:
        raise _internal("canonical: structure PNG invalide")
    width, height, bit_depth, color_type = struct.unpack(">IIBB", ihdr[:10])
    expected_color = 0 if display.channels == 1 else 2
    if (height, width) != tuple(canonical_hw) or bit_depth != 8 or color_type != expected_color:
        raise _internal("canonical: IHDR incoherent avec la geometrie")


def _geometry_wire(geometry: dict) -> GeometryWire:
    try:
        return GeometryWire.model_validate(geometry)
    except ValidationError as exc:
        raise _internal(f"geometry: {exc.error_count()} erreur(s)") from None


def check_prepared(prepared: PreparedImage, snapshot: ReleaseSnapshot) -> GeometryWire:
    if (prepared.model_version != snapshot.model_version
            or prepared.preprocess_version != snapshot.preprocess_version):
        raise _internal("CONTEXT_MISMATCH: versions PreparedImage")
    if not isinstance(prepared.context_id, str) or not prepared.context_id:
        raise _internal("CONTEXT_MISMATCH: context_id absent")
    wire = _geometry_wire(prepared.geometry)
    check_canonical_png(prepared.canonical_display, wire.canonical_hw)
    return wire


def _finite(values) -> bool:
    return all(isinstance(v, float) and math.isfinite(v) for v in values)


def check_prediction(result: PredictionResult, prepared: PreparedImage, snapshot: ReleaseSnapshot) -> None:
    """Valider le PredictionResult sans le recalculer (API §4.4)."""
    if result.context_id != prepared.context_id:
        raise _internal("CONTEXT_MISMATCH: prediction")
    if (result.model_version, result.mapping_version, result.preprocess_version) != (
        snapshot.model_version, snapshot.mapping_version, snapshot.preprocess_version
    ):
        raise _internal("CONTEXT_MISMATCH: versions prediction")
    k = len(snapshot.class_order)
    if result.status not in ("ok", "abstained") or result.score_method != snapshot.score_method:
        raise _internal("MODEL_OUTPUT_INVALID: statut ou methode")
    if len(result.logits) != k or not _finite(result.logits) or len(result.scores) != k:
        raise _internal("MODEL_OUTPUT_INVALID: logits")
    raw = []
    for position, item in enumerate(result.scores):
        if (item.class_index != position or item.class_label != snapshot.class_order[position]
                or not isinstance(item.score, float) or not math.isfinite(item.score)
                or not 0.0 <= item.score <= 1.0):
            raise _internal("MODEL_OUTPUT_INVALID: score")
        raw.append(item.score)
    if abs(sum(raw) - 1.0) > SCORE_SUM_TOLERANCE:
        raise _internal("MODEL_OUTPUT_INVALID: somme des scores")
    if not isinstance(result.warning, str) or not result.warning:
        raise _internal("MODEL_OUTPUT_INVALID: avertissement absent")
    if result.status == "ok":
        first_max = raw.index(max(raw))  # departage : premier indice (IA §4)
        if (result.predicted_index != first_max
                or result.predicted_class != snapshot.class_order[first_max]
                or result.abstention_reason is not None):
            raise _internal("MODEL_OUTPUT_INVALID: argmax incoherent")
    elif (result.predicted_index is not None or result.predicted_class is not None
          or not result.abstention_reason):
        raise _internal("MODEL_OUTPUT_INVALID: abstention incoherente")


def encode_canonical(prepared: PreparedImage, hw: tuple[int, int]) -> CanonicalImage:
    png = prepared.canonical_display.png_bytes
    return CanonicalImage(
        media_type="image/png", encoding="base64", hw=hw,
        channels=prepared.canonical_display.channels, bit_depth=8,
        byte_length=len(png), data_base64=base64.b64encode(png).decode("ascii"),
    )


def xai_transport_bytes(hw: tuple[int, int]) -> int:
    """Taille Base64 de la carte float32 et du masque uint8 (API §6.3)."""
    n = hw[0] * hw[1]
    return b64_length(4 * n) + b64_length(n)


# ---------------------------------------------------------------------------
# Orchestration d'une requete
# ---------------------------------------------------------------------------


def _not_called(status: str, reason: str) -> GradCAMWire:
    return GradCAMWire(status=status, class_index=None, class_label=None, heatmap=None,
                       valid_mask=None, error_code=None, reason=reason, warning=CAM_WARNING)


def run_prediction(*, snapshot: ReleaseSnapshot, engine: Engine, gate: threading.Lock,
                   content: bytes, fmt: str, include_gradcam: bool, request_id: str,
                   max_response_bytes: int) -> str:
    """Executer decode -> prepare -> predict -> XAI eventuelle et renvoyer le JSON valide."""
    decoded = engine.decode_image(content, fmt)
    prepared = engine.prepare_image(decoded)
    geometry = check_prepared(prepared, snapshot)
    canonical = encode_canonical(prepared, geometry.canonical_hw)

    base_budget = len(canonical.data_base64) + JSON_OVERHEAD_BYTES
    if base_budget > max_response_bytes:
        # Reponse de base impossible dans le budget : aucune 200 sans image canonique.
        raise ApiError(503, "SERVICE_UNAVAILABLE", internal="budget: reponse de base")
    xai_fits = base_budget + xai_transport_bytes(geometry.canonical_hw) <= max_response_bytes

    # Verrou exclusif par instance : acquis avant le forward de prediction,
    # conserve pendant toute la sequence prediction -> XAI -> nettoyage.
    with gate:
        result = engine.predict(prepared)
        check_prediction(result, prepared, snapshot)
        if not include_gradcam:
            outcome = XaiOutcome(_not_called("not_requested", "CLIENT_DISABLED"))
        elif result.status == "abstained":
            outcome = XaiOutcome(_not_called("not_applicable", "PREDICTION_ABSTAINED"))
        elif not xai_fits:
            outcome = XaiOutcome(GradCAMWire(
                status="unavailable", class_index=result.predicted_index,
                class_label=result.predicted_class, heatmap=None, valid_mask=None,
                error_code=None, reason="RESPONSE_LIMIT", warning=CAM_WARNING))
        else:
            try:
                cam = engine.generate_gradcam(prepared, result.predicted_index)
            except EngineError as exc:
                outcome = project_gradcam(None, prepared, result, error=exc)
            else:
                outcome = project_gradcam(cam, prepared, result)

    payload = {
        "request_id": request_id,
        "api_version": API_VERSION,
        "research_only": True,
        "status": "partial" if outcome.wire.status == "unavailable" else "ok",
        "prediction_status": result.status,
        "model_version": result.model_version,
        "mapping_version": result.mapping_version,
        "preprocess_version": result.preprocess_version,
        "promotion_level": snapshot.promotion_level,
        "plan": snapshot.plan,
        "deferred_experiments": list(snapshot.deferred_experiments),
        "scores": [
            {"class_index": s.class_index, "class_label": s.class_label, "score": s.score}
            for s in result.scores
        ],
        "predicted_class": result.predicted_class,
        "predicted_index": result.predicted_index,
        "score_method": result.score_method,
        "abstention_reason": result.abstention_reason,
        "warning": result.warning,
        "coordinate_convention": "xy_pixel_edges",
        "reference_frame": "canonical_display",
        "geometry": geometry,
        "canonical_image": canonical,
        "gradcam": outcome.wire,
    }
    try:
        body = PredictResponse.model_validate(payload).model_dump_json()
    except ValidationError as exc:
        raise _internal(f"response: {exc.error_count()} erreur(s) de schema") from None

    if len(body.encode("utf-8")) > max_response_bytes:
        if outcome.wire.status != "ok":
            raise ApiError(503, "SERVICE_UNAVAILABLE", internal="budget: reponse finale")
        payload["status"] = "partial"
        payload["gradcam"] = GradCAMWire(
            status="unavailable", class_index=result.predicted_index,
            class_label=result.predicted_class, heatmap=None, valid_mask=None,
            error_code=None, reason="RESPONSE_LIMIT", warning=CAM_WARNING)
        body = PredictResponse.model_validate(payload).model_dump_json()
    return body

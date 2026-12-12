"""Adaptateur M3 du brouillon local R02 (DenseNet121), approuve par l'equipe pour un usage LOCAL.

Le modele, le decodage, le pretraitement, le softmax et Grad-CAM restent ceux
de M2 (``pneumovision.inference`` / ``pneumovision.explainability``) : cet
adaptateur ne fait que :
- classer les refus d'entree en codes IA (IA §9) par des controles types ;
- presenter les sorties M2 selon l'interface IA V1.2 attendue par l'API ;
- produire l'image canonique d'affichage (IA §7.1.2) a partir des MEMES pixels
  decodes par M2 : min-max puis q = floor(255 * v + 0.5), PNG 8 bits sans perte.
  A relire et reprendre par M2 dans son moteur (interface canonique).

Aucun acces aux donnees, aucun telechargement, CPU uniquement. Non clinique.
"""

from __future__ import annotations

import io
import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
from PIL import Image

from ..core.errors import EngineError
from .inference import (
    CanonicalDisplay,
    ClassScoreIA,
    DecodedImage,
    GradCAMResult,
    PredictionResult,
    PreparedImage,
    PREDICTION_WARNING,
    ReleaseSnapshot,
)
from .explainability import CAM_WARNING

MIB = 1024 * 1024
# Politique du decodeur local M2 (preprocess.json "local_decoder", verifiee par le chargeur M2).
LOCAL_WEB_LIMITS = {
    "formats": ["png", "jpeg"],
    "max_bytes": 16 * MIB,
    "max_pixels": 4096 * 4096,
    "max_height": 4096,
    "max_width": 4096,
    "max_decoded_bytes": 64 * MIB,
    "dicom_transfer_syntaxes": [],
}
SUPPORTED_MODES = {"L", "RGB", "I;16", "I;16B", "I;16L", "I"}
BYTES_PER_PIXEL = {"L": 1, "RGB": 3, "I;16": 2, "I;16B": 2, "I;16L": 2, "I": 4}
# Codes d'indisponibilite du prototype M2 -> codes IA §9 (aucun code invente).
M2_CAM_CODES = {
    "CAM_CONSTANT": "CAM_CONSTANT",
    "CAM_GEOMETRY": "CAM_GEOMETRY",
    "CAM_GRADIENT": "CAM_GRADIENT",
    "CAM_PARITY": "CAM_FAILED",
    "CAM_COMPUTATION": "CAM_FAILED",
}


@dataclass(frozen=True)
class LocalPreparedImage(PreparedImage):
    """PreparedImage + pixels decodes par M2, reutilises par les deux passes."""

    pixels: Any = None


def canonical_png(pixels: np.ndarray) -> bytes:
    """Raster canonique d'affichage (IA §7.1.2) : min-max puis quantification 8 bits."""
    raster = pixels[:, :, 0] if pixels.ndim == 3 else pixels
    values = raster.astype(np.float64)
    low, high = float(values.min()), float(values.max())
    if high <= low:
        raise EngineError("INPUT_DOMAIN", "image constante", stage="prepare")
    unit = (values - low) / (high - low)
    quantized = np.floor(255.0 * unit + 0.5).astype(np.uint8)
    buffer = io.BytesIO()
    Image.fromarray(quantized, mode="L").save(buffer, format="PNG")
    return buffer.getvalue()


def _to_numpy(value: Any) -> np.ndarray:
    if hasattr(value, "detach"):
        value = value.detach().cpu().numpy()
    return np.asarray(value)


def _plain(value: Any) -> Any:
    """Normaliser tuples/listes et nombres pour comparer deux geometries."""
    return json.loads(json.dumps(value))


class LocalDraftEngine:
    """Interface IA V1.2 (decode, prepare, predict, gradcam) au-dessus du LocalPredictor M2."""

    def __init__(self, predictor: Any, *, decode_fn: Callable, prepare_fn: Callable,
                 class_order: tuple[str, ...], model_version: str, mapping_version: str,
                 preprocess_version: str) -> None:
        self._predictor = predictor
        self._decode = decode_fn
        self._prepare = prepare_fn
        self.class_order = tuple(class_order)
        self.model_version = model_version
        self.mapping_version = mapping_version
        self.preprocess_version = preprocess_version

    # -- decode_image : controles types puis decodeur M2 ------------------------
    def decode_image(self, content: bytes, format: str) -> DecodedImage:
        limits = LOCAL_WEB_LIMITS
        if format not in limits["formats"]:
            raise EngineError("INPUT_FORMAT", stage="decode")
        if len(content) > limits["max_bytes"]:
            raise EngineError("INPUT_TOO_LARGE", stage="decode")
        try:
            with Image.open(io.BytesIO(content)) as image:
                if image.format != {"png": "PNG", "jpeg": "JPEG"}[format]:
                    raise EngineError("INPUT_FORMAT", stage="decode")
                if getattr(image, "n_frames", 1) != 1:
                    raise EngineError("INPUT_DOMAIN", "multiframe", stage="decode")
                width, height = image.size
                if height > limits["max_height"] or width > limits["max_width"]:
                    raise EngineError("INPUT_TOO_LARGE", stage="decode")
                if image.mode not in SUPPORTED_MODES:
                    raise EngineError("INPUT_DOMAIN", "mode", stage="decode")
                if width * height * BYTES_PER_PIXEL[image.mode] > limits["max_decoded_bytes"]:
                    raise EngineError("INPUT_TOO_LARGE", stage="decode")
                if (image.getexif().get(274, 1) != 1 or "icc_profile" in image.info
                        or "A" in image.getbands() or "transparency" in image.info):
                    raise EngineError("INPUT_DOMAIN", "orientation/ICC/alpha", stage="decode")
        except EngineError:
            raise
        except (OSError, SyntaxError, ValueError):
            raise EngineError("INPUT_DECODE", stage="decode") from None
        try:
            pixels = self._decode(content)  # decodeur M2, recette inchangee
        except (OSError, SyntaxError):
            raise EngineError("INPUT_DECODE", stage="decode") from None
        except ValueError:
            # Apres les controles ci-dessus : RGB inegal, pixels constants... (politique M2).
            raise EngineError("INPUT_DOMAIN", "refus du decodeur M2", stage="decode") from None
        return DecodedImage(pixels=pixels, format=format, decode_context={"raw_hw": pixels.shape[:2]})

    # -- prepare_image : geometrie M2 + rendu canonique ---------------------------
    def prepare_image(self, image: DecodedImage) -> LocalPreparedImage:
        pixels = image.pixels
        png = canonical_png(pixels)
        try:
            prepared = self._prepare(pixels)
        except ValueError:
            raise EngineError("INPUT_PREPROCESS", stage="prepare") from None
        geometry = _plain(prepared["geometry"])
        return LocalPreparedImage(
            tensor=None, geometry=geometry, model_version=self.model_version,
            preprocess_version=self.preprocess_version, context_id=uuid.uuid4().hex,
            canonical_display=CanonicalDisplay(png_bytes=png, channels=1, bit_depth=8),
            pixels=pixels,
        )

    def _run(self, image: LocalPreparedImage, include_gradcam: bool) -> dict:
        try:
            output = self._predictor.predict_pixels(image.pixels, include_gradcam=include_gradcam)
        except ValueError:
            raise EngineError("INPUT_PREPROCESS", stage="prepare") from None
        except RuntimeError:
            raise EngineError("MODEL_OUTPUT_INVALID", stage="predict") from None
        prediction = output["prediction"]
        versions = (prediction["model_version"], prediction["mapping_version"], prediction["preprocess_version"])
        if versions != (self.model_version, self.mapping_version, self.preprocess_version):
            raise EngineError("CONTEXT_MISMATCH", stage="predict")
        return output

    # -- predict : passe sans gradients du predicteur M2 --------------------------
    def predict(self, image: LocalPreparedImage) -> PredictionResult:
        p = self._run(image, include_gradcam=False)["prediction"]
        return PredictionResult(
            status=p["status"],
            logits=tuple(float(v) for v in p["logits"]),
            scores=tuple(ClassScoreIA(int(s["class_index"]), s["class_label"], float(s["score"]))
                         for s in p["scores"]),
            predicted_class=p["predicted_class"], predicted_index=p["predicted_index"],
            model_version=self.model_version, mapping_version=self.mapping_version,
            preprocess_version=self.preprocess_version, context_id=image.context_id,
            score_method=p["score_method"], abstention_reason=p["abstention_reason"],
            warning=f"{PREDICTION_WARNING} {p['warning']}",
        )

    # -- generate_gradcam : seconde passe M2 avec autograd ------------------------
    def generate_gradcam(self, image: LocalPreparedImage, class_index: int) -> GradCAMResult:
        if type(class_index) is not int or not 0 <= class_index < len(self.class_order):
            raise EngineError("CLASS_INDEX_INVALID", stage="gradcam")
        output = self._run(image, include_gradcam=True)
        prediction, cam = output["prediction"], output["gradcam"]
        if (cam is None or prediction["predicted_index"] != class_index
                or cam.get("class_index") != class_index
                or _plain(cam.get("geometry")) != image.geometry):
            raise EngineError("CONTEXT_MISMATCH", stage="gradcam")
        common = dict(
            class_index=class_index, class_label=self.class_order[class_index],
            model_version=self.model_version, mapping_version=self.mapping_version,
            preprocess_version=self.preprocess_version, context_id=image.context_id,
            geometry=image.geometry, warning=f"{CAM_WARNING} {cam.get('warning', '')}".strip(),
        )
        if cam["status"] != "ok":
            code = M2_CAM_CODES.get(cam.get("error_code"), "CAM_FAILED")
            return GradCAMResult(status="unavailable", pass_logits=None, heatmap=None,
                                 valid_mask=None, error_code=code, **common)
        heatmap = _to_numpy(cam["heatmap"]).astype(np.float32, copy=False)
        mask = _to_numpy(cam["valid_mask"]).astype(np.bool_, copy=False)
        return GradCAMResult(status="ok", pass_logits=tuple(float(v) for v in cam["pass_logits"]),
                             heatmap=heatmap, valid_mask=mask, error_code=None, **common)


@dataclass(frozen=True)
class DraftApproval:
    plan: str
    deferred_experiments: tuple[str, ...]
    approval_ref: str


def load_local_draft_engine(directory: Path, manifest_sha256: str) -> tuple[LocalDraftEngine, dict]:
    """Charger le brouillon via le chargeur M2 (six fichiers, empreintes, strict load)."""
    from pneumovision.inference.loader import load_local_draft, read_bundle, validate_metadata
    from pneumovision.inference.preprocessing import decode_local_image_bytes, prepare_local_pixels

    raw, checks = read_bundle(directory, manifest_sha256)
    config = validate_metadata(raw, checks)
    predictor = load_local_draft(directory, expected_manifest_sha256=manifest_sha256,
                                 confirm_private_local=True)
    engine = LocalDraftEngine(
        predictor, decode_fn=decode_local_image_bytes, prepare_fn=prepare_local_pixels,
        class_order=tuple(config["local_class_labels"]), model_version=config["model_version"],
        mapping_version=config["mapping_version"], preprocess_version=config["preprocess_version"],
    )
    return engine, config


def draft_snapshot(engine: LocalDraftEngine, approval: DraftApproval) -> ReleaseSnapshot:
    return ReleaseSnapshot(
        model_version=engine.model_version, mapping_version=engine.mapping_version,
        preprocess_version=engine.preprocess_version, class_order=engine.class_order,
        score_method="softmax", promotion_level="limited_demo", plan=approval.plan,
        deferred_experiments=approval.deferred_experiments, web_limits=LOCAL_WEB_LIMITS,
    )

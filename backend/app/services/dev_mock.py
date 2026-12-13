"""STUB DE DEVELOPPEMENT LOCAL — MOCK/FIXTURE, PAS DE PREDICTION REELLE.

Ce module n'est PAS le moteur IA de PneumoVision. Il implemente seulement
l'interface attendue par M3 (decode_image, prepare_image, predict,
generate_gradcam) pour developper et demontrer l'API et le viewer pendant
que la release reelle n'est pas promue (API V1.2 §9.3, G13 §9.6).

- Les scores sont FACTICES : derives d'une empreinte SHA-256 des octets,
  ils ne dependent pas du contenu medical de l'image.
- La "carte" est une gaussienne synthetique positionnee par la meme empreinte.
- Les identites commencent par ``toy-`` : elles sont refusees comme release
  et n'annoncent aucun niveau de promotion.
- Interdit lorsque APP_ENV=release (refus de demarrage, core/config.py).
"""

from __future__ import annotations

import hashlib
import io
import math
import uuid

import numpy as np
from PIL import Image, ImageDraw

from ..core.errors import EngineError
from .inference import (
    CanonicalDisplay,
    ClassScoreIA,
    DecodedImage,
    GradCAMResult,
    PredictionResult,
    PreparedImage,
    ReleaseSnapshot,
)

MOCK_WARNING = (
    "MOCK/FIXTURE — pas de prédiction réelle : scores factices dérivés d'une empreinte "
    "des octets, aucun modèle IA exécuté. Prototype de recherche uniquement — pas de "
    "diagnostic médical."
)
CAM_MOCK_WARNING = (
    "MOCK/FIXTURE — carte synthétique, aucune explication du modèle. Grad-CAM : "
    "visualisation explicative, pas une localisation pathologique validée ni une segmentation."
)

MIB = 1024 * 1024
MOCK_WEB_LIMITS = {
    "formats": ["png", "jpeg"],
    "max_bytes": 16 * MIB,
    "max_pixels": 4096 * 4096,
    "max_height": 4096,
    "max_width": 4096,
    "max_decoded_bytes": 64 * MIB,
    "dicom_transfer_syntaxes": [],
}
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)[:, None, None]
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)[:, None, None]


def _png_bytes(array: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    Image.fromarray(array, mode="L").save(buffer, format="PNG")
    return buffer.getvalue()


def _jpeg_bytes(array: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    Image.fromarray(array, mode="L").save(buffer, format="JPEG", quality=92)
    return buffer.getvalue()


def _synthetic_pattern(height: int, width: int, variant: int) -> np.ndarray:
    """Motif non medical asymetrique : degrade + reperes distincts aux coins."""
    y = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]
    base = 0.25 + 0.35 * x + 0.15 * np.sin((3 + variant) * math.pi * y)
    image = Image.fromarray(np.clip(base * 255, 0, 255).astype(np.uint8), mode="L")
    draw = ImageDraw.Draw(image)
    draw.ellipse([width * 0.08, height * 0.08, width * 0.42, height * 0.36], fill=235)
    draw.rectangle([width * 0.78, height * 0.82, width * 0.94, height * 0.95], fill=20)
    draw.line([0, height - 1, width - 1, 0], fill=180, width=max(2, width // 80))
    return np.asarray(image)


def synthetic_examples(*, include_xai_fixture: bool) -> list[dict]:
    """Catalogue d'images synthetiques non medicales generees par le projet."""
    items = [
        {
            "example_id": "fixture-portrait-png",
            "title": "Motif synthétique portrait (PNG)",
            "format": "png",
            "content": _png_bytes(_synthetic_pattern(320, 256, 0)),
        },
        {
            "example_id": "fixture-paysage-jpeg",
            "title": "Motif synthétique paysage (JPEG)",
            "format": "jpeg",
            "content": _jpeg_bytes(_synthetic_pattern(240, 360, 1)),
        },
    ]
    if include_xai_fixture:
        # Declencheur du stub uniquement : avec un vrai modele il n'aurait pas de sens.
        items.append({
            "example_id": "fixture-xai-indisponible",
            "title": "Fixture « Grad-CAM indisponible » (CAM_CONSTANT simulé)",
            "format": "png",
            "content": _png_bytes(_synthetic_pattern(256, 256, 2)),
        })
    return items


class SyntheticDevEngine:
    """Faux moteur technique : meme interface que IA V1.2 §7, aucune science."""

    model_version = "toy-dev-mock-0"
    mapping_version = "toy-mapping-0"
    preprocess_version = "toy-preprocess-0"
    class_order = (
        "Absence d'anomalie annotée (mock)",
        "Opacité pulmonaire cible (mock)",
        "Autres anomalies annotées (mock)",
    )

    def __init__(self) -> None:
        self.examples = synthetic_examples(include_xai_fixture=True)
        self._cam_unavailable_digest = hashlib.sha256(self.examples[2]["content"]).hexdigest()

    # -- identite et instantane -------------------------------------------------
    def snapshot(self) -> ReleaseSnapshot:
        return ReleaseSnapshot(
            model_version=self.model_version,
            mapping_version=self.mapping_version,
            preprocess_version=self.preprocess_version,
            class_order=self.class_order,
            score_method="softmax",
            promotion_level=None,
            plan=None,
            deferred_experiments=(),
            web_limits=MOCK_WEB_LIMITS,
            is_dev_mock=True,
        )

    # -- IA V1.2 §7 : decode_image ---------------------------------------------
    def decode_image(self, content: bytes, format: str) -> DecodedImage:
        if format not in ("png", "jpeg"):
            raise EngineError("INPUT_FORMAT", stage="decode")
        limits = MOCK_WEB_LIMITS
        try:
            with Image.open(io.BytesIO(content)) as image:
                if image.format != {"png": "PNG", "jpeg": "JPEG"}[format]:
                    raise EngineError("INPUT_FORMAT", stage="decode")
                if getattr(image, "n_frames", 1) != 1:
                    raise EngineError("INPUT_DOMAIN", "multiframe", stage="decode")
                width, height = image.size
                if (height > limits["max_height"] or width > limits["max_width"]
                        or width * height > limits["max_pixels"]):
                    raise EngineError("INPUT_TOO_LARGE", stage="decode")
                if image.getexif().get(274, 1) != 1 or "icc_profile" in image.info:
                    raise EngineError("INPUT_DOMAIN", "orientation/ICC", stage="decode")
                if "A" in image.getbands() or "transparency" in image.info:
                    raise EngineError("INPUT_DOMAIN", "transparence", stage="decode")
                if image.mode not in ("L", "RGB"):
                    raise EngineError("INPUT_DOMAIN", "mode", stage="decode")
                image.load()
                pixels = np.asarray(image)
        except EngineError:
            raise
        except Image.DecompressionBombError:
            raise EngineError("INPUT_TOO_LARGE", stage="decode") from None
        except (OSError, ValueError, SyntaxError):
            raise EngineError("INPUT_DECODE", stage="decode") from None
        if pixels.ndim == 3:
            if not (np.array_equal(pixels[:, :, 0], pixels[:, :, 1])
                    and np.array_equal(pixels[:, :, 0], pixels[:, :, 2])):
                raise EngineError("INPUT_DOMAIN", "couleur", stage="decode")
            pixels = pixels[:, :, 0]
        if pixels.nbytes > limits["max_decoded_bytes"]:
            raise EngineError("INPUT_TOO_LARGE", stage="decode")
        digest = hashlib.sha256(content).hexdigest()
        return DecodedImage(pixels=pixels, format=format,
                            decode_context={"raw_hw": pixels.shape, "digest": digest})

    # -- IA V1.2 §7 : prepare_image (letterbox type M2, sans torch) -------------
    def prepare_image(self, image: DecodedImage) -> PreparedImage:
        pixels = image.pixels.astype(np.float32)
        low, high = float(pixels.min()), float(pixels.max())
        if high <= low:
            raise EngineError("INPUT_DOMAIN", "image constante", stage="prepare")
        unit = (pixels - low) / (high - low)
        display = np.floor(255.0 * unit + 0.5).astype(np.uint8)  # IA §7.1.2
        h, w = display.shape
        scale = min(224 / h, 224 / w)
        nh, nw = max(1, round(h * scale)), max(1, round(w * scale))
        top, left = (224 - nh) // 2, (224 - nw) // 2
        sx, sy = nw / w, nh / h
        resized = np.asarray(Image.fromarray(display, mode="L").resize((nw, nh), Image.BILINEAR),
                             dtype=np.float32) / 255.0
        canvas = np.zeros((224, 224), dtype=np.float32)
        canvas[top:top + nh, left:left + nw] = resized
        tensor = ((np.repeat(canvas[None], 3, axis=0) - IMAGENET_MEAN) / IMAGENET_STD)[None]
        geometry = {
            "raw_hw": (h, w),
            "canonical_hw": (h, w),
            "model_hw": (224, 224),
            "raw_to_canonical": ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)),
            "canonical_to_model": ((sx, 0.0, float(left)), (0.0, sy, float(top)), (0.0, 0.0, 1.0)),
            "model_valid_rect": (float(left), float(top), float(left + nw), float(top + nh)),
            "canonical_valid_rect": (0.0, 0.0, float(w), float(h)),
            "operations": (
                {"kind": "resize", "input_hw": (h, w), "output_hw": (nh, nw),
                 "matrix": ((sx, 0.0, 0.0), (0.0, sy, 0.0), (0.0, 0.0, 1.0)), "rect_xyxy": None},
                {"kind": "pad", "input_hw": (nh, nw), "output_hw": (224, 224),
                 "matrix": ((1.0, 0.0, float(left)), (0.0, 1.0, float(top)), (0.0, 0.0, 1.0)),
                 "rect_xyxy": (float(left), float(top), float(left + nw), float(top + nh))},
            ),
            "interpolation": "bilinear",
            "align_corners": False,
        }
        return PreparedImage(
            tensor=tensor.astype(np.float32), geometry=geometry,
            model_version=self.model_version, preprocess_version=self.preprocess_version,
            context_id=f"{uuid.uuid4().hex}:{image.decode_context['digest']}",
            canonical_display=CanonicalDisplay(png_bytes=_png_bytes(display), channels=1, bit_depth=8),
        )

    # -- IA V1.2 §7 : predict (scores FACTICES) ---------------------------------
    @staticmethod
    def _digest(image: PreparedImage) -> bytes:
        return bytes.fromhex(image.context_id.split(":", 1)[1])

    def _toy_logits(self, image: PreparedImage) -> tuple[float, ...]:
        digest = self._digest(image)
        return tuple(float(np.float32(digest[i] / 255.0 * 4.0 - 2.0)) for i in range(len(self.class_order)))

    def predict(self, image: PreparedImage) -> PredictionResult:
        logits = self._toy_logits(image)
        exps = [math.exp(v - max(logits)) for v in logits]
        total = sum(exps)
        scores = [e / total for e in exps]
        index = scores.index(max(scores))
        return PredictionResult(
            status="ok", logits=logits,
            scores=tuple(ClassScoreIA(i, self.class_order[i], scores[i]) for i in range(len(scores))),
            predicted_class=self.class_order[index], predicted_index=index,
            model_version=self.model_version, mapping_version=self.mapping_version,
            preprocess_version=self.preprocess_version, context_id=image.context_id,
            score_method="softmax", abstention_reason=None, warning=MOCK_WARNING,
        )

    # -- IA V1.2 §7 : generate_gradcam (carte SYNTHETIQUE) ----------------------
    def generate_gradcam(self, image: PreparedImage, class_index: int) -> GradCAMResult:
        if type(class_index) is not int or not 0 <= class_index < len(self.class_order):
            raise EngineError("CLASS_INDEX_INVALID", stage="gradcam")
        common = dict(
            class_index=class_index, class_label=self.class_order[class_index],
            model_version=self.model_version, mapping_version=self.mapping_version,
            preprocess_version=self.preprocess_version, context_id=image.context_id,
            geometry=image.geometry, warning=CAM_MOCK_WARNING,
        )
        digest = self._digest(image)
        if digest.hex() == self._cam_unavailable_digest:
            return GradCAMResult(status="unavailable", pass_logits=None, heatmap=None,
                                 valid_mask=None, error_code="CAM_CONSTANT", **common)
        h, w = image.geometry["canonical_hw"]
        cy = (0.25 + 0.5 * digest[8] / 255.0) * h
        cx = (0.25 + 0.5 * digest[9] / 255.0) * w
        sigma = 0.18 * min(h, w)
        ys = (np.arange(h, dtype=np.float32) + 0.5)[:, None]
        xs = (np.arange(w, dtype=np.float32) + 0.5)[None, :]
        heat = np.exp(-(((xs - cx) ** 2) + ((ys - cy) ** 2)) / np.float32(2 * sigma * sigma))
        heat = (heat / heat.max()).astype(np.float32)
        mask = np.ones((h, w), dtype=np.bool_)
        return GradCAMResult(status="ok", pass_logits=self._toy_logits(image), heatmap=heat,
                             valid_mask=mask, error_code=None, **common)

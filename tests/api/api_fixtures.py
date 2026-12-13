"""Doubles et donnees synthetiques des tests API (G11 §13, G13 §3.3).

Toutes les fixtures sont TECHNIQUES et synthetiques : aucune donnee patient,
aucun poids reel, aucun reseau. ``fixture-test-release`` est un registre de
test isole qui imite la FORME d'une release prete pour verifier la projection
HTTP ; ce n'est ni une release ni une promotion (API §9.3).
"""

from __future__ import annotations

import io
import threading

import numpy as np
from PIL import Image

from backend.app.core.errors import EngineError
from backend.app.services.dev_mock import SyntheticDevEngine
from backend.app.services.inference import GradCAMResult, PredictionResult, ReleaseSnapshot
from backend.app.services.model_registry import ReadyState, Registry

TEST_VERSION = "fixture-test-release-0"


def png_bytes(array: np.ndarray, mode: str | None = None) -> bytes:
    buffer = io.BytesIO()
    Image.fromarray(array, mode=mode).save(buffer, format="PNG")
    return buffer.getvalue()


def asymmetric_png(height: int = 30, width: int = 50) -> bytes:
    """Raster non medical asymetrique (G13 §9.3) : reperes distincts aux coins."""
    array = np.tile(np.linspace(10, 200, width, dtype=np.uint8), (height, 1))
    array[:3, :5] = 255
    array[-3:, -5:] = 0
    return png_bytes(array, "L")


class SpyEngine(SyntheticDevEngine):
    """Double de moteur : enregistre les appels et injecte des pannes controlees."""

    model_version = TEST_VERSION
    mapping_version = "fixture-mapping-0"
    preprocess_version = "fixture-preprocess-0"
    class_order = ("classe_A", "classe_B", "classe_C")

    def __init__(self) -> None:
        super().__init__()
        self.calls: list[str] = []
        self.cam_mode: str | None = None  # raise_gradient, unavailable_geometry, parity, mismatch, resource
        self.predict_mode: str | None = None  # abstain, bad_sum, crash, mismatch
        self.last_heatmap: np.ndarray | None = None
        self.last_png: bytes | None = None
        self.on_predict = None

    def decode_image(self, content, format):
        self.calls.append("decode")
        return super().decode_image(content, format)

    def prepare_image(self, image):
        self.calls.append("prepare")
        prepared = super().prepare_image(image)
        self.last_png = prepared.canonical_display.png_bytes
        return prepared

    def predict(self, image):
        self.calls.append("predict")
        if self.on_predict:
            self.on_predict()
        result = super().predict(image)
        if self.predict_mode == "crash":
            raise RuntimeError("panne inattendue avec /chemin/prive")
        if self.predict_mode == "mismatch":
            return PredictionResult(**{**result.__dict__, "context_id": "autre-contexte"})
        if self.predict_mode == "bad_sum":
            bad = tuple(type(s)(s.class_index, s.class_label, 0.9) for s in result.scores)
            return PredictionResult(**{**result.__dict__, "scores": bad})
        if self.predict_mode == "abstain":
            return PredictionResult(**{**result.__dict__, "status": "abstained", "predicted_class": None,
                                       "predicted_index": None, "abstention_reason": "Score maximal sous le seuil."})
        return PredictionResult(**{**result.__dict__, "warning": "Avertissement de test non clinique."})

    def generate_gradcam(self, image, class_index):
        self.calls.append(f"gradcam:{class_index}")
        if self.cam_mode == "raise_gradient":
            raise EngineError("CAM_GRADIENT", stage="gradcam")
        if self.cam_mode == "resource":
            raise EngineError("RESOURCE_EXHAUSTED", stage="gradcam")
        if self.cam_mode == "raise_mismatch":
            raise EngineError("CONTEXT_MISMATCH", stage="gradcam")
        cam = super().generate_gradcam(image, class_index)
        if self.cam_mode == "unavailable_geometry":
            return GradCAMResult(**{**cam.__dict__, "status": "unavailable", "heatmap": None,
                                    "valid_mask": None, "pass_logits": None, "error_code": "CAM_GEOMETRY"})
        if self.cam_mode == "parity":
            shifted = tuple(v + 0.5 for v in cam.pass_logits)
            return GradCAMResult(**{**cam.__dict__, "pass_logits": shifted})
        if self.cam_mode == "mismatch":
            return GradCAMResult(**{**cam.__dict__, "context_id": "autre-contexte"})
        if cam.heatmap is not None:
            # Masque troue : bord gauche non couvert, carte nulle a cet endroit.
            heat, mask = cam.heatmap.copy(), cam.valid_mask.copy()
            mask[:, 0] = False
            heat[:, 0] = 0.0
            cam = GradCAMResult(**{**cam.__dict__, "heatmap": heat, "valid_mask": mask})
            self.last_heatmap = heat
        return cam

    def snapshot(self) -> ReleaseSnapshot:
        base = super().snapshot()
        return ReleaseSnapshot(**{**base.__dict__, "promotion_level": "limited_demo", "plan": "C",
                                  "deferred_experiments": ("E4", "E5"), "is_dev_mock": False})


def make_release_registry(engine: SpyEngine, max_inflight: int = 2) -> Registry:
    snapshot = engine.snapshot()
    return Registry(
        mode="release",
        ready=ReadyState(status="ok", model_loaded=True, release_verified=True,
                         prediction_available=True, gradcam_available=True,
                         examples_available=False, model_version=snapshot.model_version,
                         promotion_level="limited_demo", reason_code=None),
        snapshot=snapshot,
        engine=engine,
        public_model_info={
            "artifact_schema_version": "1.1", "model_contract_version": "1.2",
            "model_version": snapshot.model_version, "architecture": "densenet121",
            "architecture_version": "fixture", "training_stage": "finetuning",
            "task": "exclusive_multiclass", "input_shape": [None, 3, 224, 224],
            "input_dtype": "float32", "output_dtype": "float32", "output_type": "logits",
            "num_classes": 3, "class_order": list(snapshot.class_order),
            "mapping_version": snapshot.mapping_version,
            "preprocess_version": snapshot.preprocess_version,
            "scoring": {"method": "softmax", "temperature": None, "calibration_ref": None,
                        "abstention_enabled": False, "abstention_threshold": None, "abstention_ref": None},
            "allowed_formats": ["png", "jpeg"], "web_limits": snapshot.web_limits,
            "plan": "C", "experiment_id": "E3", "promotion_level": "limited_demo",
            "deferred_experiments": ["E4", "E5"], "limitations": ["Fixture de test, non clinique."],
            "admission_mode": "authorized_upload", "warning": "Fixture de test non clinique.",
        },
        admission=threading.BoundedSemaphore(max_inflight),
    )

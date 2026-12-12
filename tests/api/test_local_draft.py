"""Tests de l'adaptateur du brouillon local R02 (sans torch ni poids reels).

Un faux predicteur reproduit la FORME des sorties du LocalPredictor M2
(dictionnaires prediction/gradcam, codes CAM_PARITY, CAM_CONSTANT...). Le
chargement des vrais poids est verifie a part, sur le poste autorise.
"""

from __future__ import annotations

import io
import threading

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from api_fixtures import asymmetric_png
from backend.app.core.config import ConfigError, Settings
from backend.app.main import create_app
from backend.app.services.local_engine import DraftApproval, LocalDraftEngine, canonical_png
from backend.app.services.model_registry import local_draft_registry

LABELS = ("Absence d'anomalie annotee", "Opacite pulmonaire cible", "Autres anomalies annotees")
VERSIONS = {"model_version": "densenet121-finetuned-local-draft-01",
            "mapping_version": "plan-a-scientific-local-v1", "preprocess_version": "candidate_transform_v1"}
M2_WARNING = "Prototype academique non valide cliniquement."


def fake_decode(content: bytes) -> np.ndarray:
    """Imite decode_chexpert_bytes : RGB inegal ou pixels constants refuses."""
    with Image.open(io.BytesIO(content)) as image:
        pixels = np.array(image)
    if pixels.ndim == 3 and not (np.array_equal(pixels[..., 0], pixels[..., 1])
                                 and np.array_equal(pixels[..., 0], pixels[..., 2])):
        raise ValueError("Unequal RGB")
    if pixels.min() == pixels.max():
        raise ValueError("Unsupported or constant pixels")
    return pixels


def fake_prepare(pixels: np.ndarray) -> dict:
    """Meme structure de geometrie que prepare_local_pixels (letterbox)."""
    h, w = pixels.shape[:2]
    scale = min(224 / h, 224 / w)
    nh, nw = max(1, round(h * scale)), max(1, round(w * scale))
    top, left = (224 - nh) // 2, (224 - nw) // 2
    sx, sy = nw / w, nh / h
    return {"tensor": None, "geometry": {
        "raw_hw": (h, w), "canonical_hw": (h, w), "model_hw": (224, 224),
        "raw_to_canonical": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
        "canonical_to_model": [[sx, 0.0, float(left)], [0.0, sy, float(top)], [0.0, 0.0, 1.0]],
        "model_valid_rect": (left, top, left + nw, top + nh),
        "canonical_valid_rect": (0, 0, w, h),
        "operations": [
            {"kind": "resize", "input_hw": (h, w), "output_hw": (nh, nw),
             "matrix": [[sx, 0.0, 0.0], [0.0, sy, 0.0], [0.0, 0.0, 1.0]], "rect_xyxy": None},
            {"kind": "pad", "input_hw": (nh, nw), "output_hw": (224, 224),
             "matrix": [[1.0, 0.0, float(left)], [0.0, 1.0, float(top)], [0.0, 0.0, 1.0]],
             "rect_xyxy": (left, top, left + nw, top + nh)},
        ],
        "interpolation": "bilinear", "align_corners": False}}


class FakeM2Predictor:
    def __init__(self) -> None:
        self.calls: list[bool] = []
        self.cam_code: str | None = None
        self.shift_geometry = False

    def predict_pixels(self, pixels, *, include_gradcam=False, class_index=None):
        self.calls.append(include_gradcam)
        logits = [0.2, 1.4, -0.3]
        exps = np.exp(np.array(logits) - max(logits))
        scores = exps / exps.sum()
        prediction = {"status": "ok", "logits": logits,
                      "scores": [{"class_index": i, "class_label": LABELS[i], "score": float(scores[i])} for i in range(3)],
                      "predicted_class": LABELS[1], "predicted_index": 1, **VERSIONS, "context_id": "m2-ctx",
                      "score_method": "softmax", "abstention_reason": None, "warning": M2_WARNING}
        gradcam = None
        if include_gradcam:
            geometry = fake_prepare(pixels)["geometry"]
            if self.shift_geometry:
                geometry["canonical_valid_rect"] = (1, 0, geometry["raw_hw"][1], geometry["raw_hw"][0])
            h, w = pixels.shape[:2]
            common = {"class_index": 1, "class_label": LABELS[1], **VERSIONS, "context_id": "m2-ctx",
                      "geometry": geometry, "warning": M2_WARNING}
            if self.cam_code:
                gradcam = {**common, "status": "unavailable", "error_code": self.cam_code,
                           "pass_logits": None, "heatmap": None, "valid_mask": None}
            else:
                heat = np.linspace(0, 1, h * w, dtype=np.float32).reshape(h, w)
                gradcam = {**common, "status": "ok", "pass_logits": logits, "heatmap": heat,
                           "valid_mask": np.ones((h, w), dtype=bool), "error_code": None}
        return {"prediction": prediction, "gradcam": gradcam}


@pytest.fixture
def predictor():
    return FakeM2Predictor()


@pytest.fixture
def draft_client(predictor):
    engine = LocalDraftEngine(predictor, decode_fn=fake_decode, prepare_fn=fake_prepare,
                              class_order=LABELS, **VERSIONS)
    approval = DraftApproval(plan="A", deferred_experiments=("E4", "E5"), approval_ref="accord test")
    registry = local_draft_registry(engine, approval, threading.BoundedSemaphore(2), [])
    app = create_app(Settings(log_level="WARNING"), registry_factory=lambda s: registry)
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


def post(client, content=None, include_gradcam="true"):
    return client.post("/api/v1/predict", files={"file": ("radio.png", content or asymmetric_png(), "image/png"),
                                                 "include_gradcam": (None, include_gradcam)})


def test_ready_and_metadata(draft_client):
    ready = draft_client.get("/ready")
    assert ready.status_code == 200
    body = ready.json()
    assert body["status"] == "ok" and body["promotion_level"] == "limited_demo"
    assert body["model_version"] == VERSIONS["model_version"]
    # Schema du brouillon different de la release 1.1 : pas de projection inventee.
    assert draft_client.get("/api/v1/model-info").status_code == 503
    metrics = draft_client.get("/api/v1/metrics").json()
    assert metrics["status"] == "not_available" and "metrics_disclosure" in metrics["reason"]


def test_predict_with_m2_outputs(draft_client, predictor):
    response = post(draft_client)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "ok" and body["predicted_class"] == LABELS[1]
    assert body["plan"] == "A" and body["deferred_experiments"] == ["E4", "E5"]
    assert body["warning"].startswith("Prototype de recherche uniquement") and M2_WARNING in body["warning"]
    assert body["gradcam"]["status"] == "ok" and body["gradcam"]["warning"].startswith("Grad-CAM")
    assert predictor.calls == [False, True]


def test_no_xai_pass_when_not_requested(draft_client, predictor):
    assert post(draft_client, include_gradcam="false").json()["gradcam"]["status"] == "not_requested"
    assert predictor.calls == [False]


@pytest.mark.parametrize("m2_code, ia_code", [("CAM_PARITY", "CAM_FAILED"), ("CAM_COMPUTATION", "CAM_FAILED"),
                                              ("CAM_CONSTANT", "CAM_CONSTANT"), ("CAM_GEOMETRY", "CAM_GEOMETRY")])
def test_m2_cam_codes_are_mapped(draft_client, predictor, m2_code, ia_code):
    predictor.cam_code = m2_code
    body = post(draft_client).json()
    assert body["status"] == "partial"
    assert (body["gradcam"]["error_code"], body["gradcam"]["reason"]) == (ia_code, "IA_XAI_UNAVAILABLE")


def test_geometry_change_between_passes_is_500(draft_client, predictor):
    predictor.shift_geometry = True
    response = post(draft_client)
    assert response.status_code == 500 and response.json()["error"]["code"] == "INTERNAL_ERROR"


def test_canonical_display_is_minmax_quantized_16_bit(draft_client):
    pixels = np.tile(np.linspace(1000, 40000, 40, dtype=np.uint16), (24, 1))
    buffer = io.BytesIO()
    Image.fromarray(pixels).save(buffer, format="PNG")
    body = post(draft_client, buffer.getvalue()).json()
    import base64
    png = base64.b64decode(body["canonical_image"]["data_base64"])
    shown = np.asarray(Image.open(io.BytesIO(png)))
    unit = (pixels.astype(np.float64) - 1000) / (40000 - 1000)
    assert np.array_equal(shown, np.floor(255 * unit + 0.5).astype(np.uint8))
    assert png == canonical_png(pixels)


def test_decoder_refusals_are_classified(draft_client):
    rgb = np.dstack([np.full((20, 20), v, np.uint8) for v in (10, 120, 250)])
    buffer = io.BytesIO()
    Image.fromarray(rgb).save(buffer, format="PNG")
    response = post(draft_client, buffer.getvalue())
    assert (response.status_code, response.json()["error"]["code"]) == (422, "INPUT_DOMAIN")
    corrupt = asymmetric_png()[:45] + b"tronque"
    response = post(draft_client, corrupt)
    assert (response.status_code, response.json()["error"]["code"]) == (422, "INPUT_DECODE")


def test_draft_configuration_is_checked(tmp_path):
    with pytest.raises(ConfigError):
        Settings(model_draft_dir=tmp_path, model_team_approval_ref="ok")  # empreinte absente
    with pytest.raises(ConfigError):
        Settings(model_draft_dir=tmp_path, model_draft_manifest_sha256="a" * 64)  # accord absent
    with pytest.raises(ConfigError):
        Settings(model_draft_dir=tmp_path, model_draft_manifest_sha256="a" * 64,
                 model_team_approval_ref="ok", dev_mock=True)


def test_bad_bundle_is_not_ready(tmp_path):
    settings = Settings(log_level="WARNING", model_draft_dir=tmp_path / "densenet121-finetuned-local-draft-01",
                        model_draft_manifest_sha256="a" * 64, model_team_approval_ref="ok")
    with TestClient(create_app(settings), raise_server_exceptions=False) as client:
        ready = client.get("/ready")
        assert ready.status_code == 503 and ready.json()["reason_code"] == "MODEL_UNAVAILABLE"

"""Tests des six routes, de la readiness et de l'orchestration (G11-T01 a T40).

Chaque test utilise une fixture technique ; aucun ne prouve une performance
scientifique ni ne vaut promotion d'une release.
"""

from __future__ import annotations

import base64
import json
import struct
import threading
import time

import numpy as np
import pytest
from fastapi.testclient import TestClient

from backend.app.core.config import ConfigError, Settings
from backend.app.main import create_app
from backend.app.services import inference
from backend.app.services.inference import run_prediction
from backend.app.services.model_registry import RELEASE_FILES

from api_fixtures import TEST_VERSION, asymmetric_png, make_release_registry, png_bytes, SpyEngine

BUSINESS_PATHS = {"/health", "/ready", "/api/v1/model-info", "/api/v1/metrics",
                  "/api/v1/examples", "/api/v1/predict"}


def post_png(client, content=None, include_gradcam: str | None = "true", **kwargs):
    data = {} if include_gradcam is None else {"include_gradcam": include_gradcam}
    return client.post("/api/v1/predict", files={"file": ("image.png", content or asymmetric_png(), "image/png")},
                       data=data, **kwargs)


def assert_error(response, status: int, code: str):
    assert response.status_code == status, response.text
    body = response.json()
    assert set(body) == {"request_id", "api_version", "error"}
    assert body["error"]["code"] == code
    assert set(body["error"]) == {"code", "message", "retryable"}
    assert "detail" not in response.text and "Traceback" not in response.text
    assert response.headers["X-Request-ID"] == body["request_id"]
    assert response.headers["Cache-Control"] == "no-store"
    return body


# --- Service, readiness, en-tetes ------------------------------------------------

def test_health_schema_and_headers(none_client):  # G11-T01, T07, T08
    response = none_client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body == {"request_id": body["request_id"], "api_version": "1.2",
                    "service": "pneumovision-api", "status": "ok"}
    assert response.headers["X-Request-ID"] == body["request_id"]
    assert response.headers["Cache-Control"] == "no-store"


def test_request_id_is_server_generated(none_client):  # G11-T07
    first = none_client.get("/health", headers={"X-Request-ID": "client-id"})
    second = none_client.get("/health")
    assert first.json()["request_id"] != "client-id"
    assert first.headers["X-Request-ID"] != "client-id"
    assert first.json()["request_id"] != second.json()["request_id"]


def test_ready_without_release_is_503_same_schema(none_client):  # G11-T02
    response = none_client.get("/ready")
    assert response.status_code == 503
    body = response.json()
    assert body["status"] == "not_ready" and body["reason_code"] == "MODEL_UNAVAILABLE"
    assert body["prediction_available"] is False and body["gradcam_available"] is False
    assert body["model_version"] is None and body["promotion_level"] is None
    assert body["research_only"] is True


@pytest.mark.parametrize("provenance, extra_file, expected", [
    ({"release_approved": False, "serving_allowed": False}, False, "MODEL_UNAVAILABLE"),
    ({"release_approved": True, "serving_allowed": True}, True, "MODEL_UNAVAILABLE"),
    ({"release_approved": True, "serving_allowed": True}, False, "CANONICAL_INTERFACE_PENDING"),
])
def test_release_dir_never_ready_without_gates(tmp_path, provenance, extra_file, expected):  # G11-T03
    for name in RELEASE_FILES:
        (tmp_path / name).write_text("{}", encoding="utf-8")
    (tmp_path / "provenance.json").write_text(json.dumps(provenance), encoding="utf-8")
    if extra_file:
        (tmp_path / "notes.txt").write_text("x", encoding="utf-8")
    app = create_app(Settings(model_release_dir=tmp_path, log_level="WARNING"))
    with TestClient(app, raise_server_exceptions=False) as client:
        ready = client.get("/ready")
        assert ready.status_code == 503 and ready.json()["reason_code"] == expected
        assert_error(post_png(client), 503, "MODEL_UNAVAILABLE")


def test_registry_loaded_once_per_process(spy_engine):  # G11-T04
    calls = []

    def factory(settings):
        calls.append(1)
        return make_release_registry(spy_engine)

    with TestClient(create_app(Settings(log_level="WARNING"), registry_factory=factory)) as client:
        client.get("/ready")
        client.get("/ready")
    assert calls == [1]


def test_only_six_business_routes_and_normalized_404_405(none_client):  # G11-T05, T06
    openapi = none_client.get("/openapi.json").json()
    assert set(openapi["paths"]) == BUSINESS_PATHS
    assert "503" in openapi["paths"]["/ready"]["get"]["responses"]
    body = openapi["paths"]["/api/v1/predict"]["post"]["requestBody"]["content"]["multipart/form-data"]
    assert body["schema"]["required"] == ["file"]
    assert_error(none_client.get("/api/v1/inconnu"), 404, "ROUTE_NOT_FOUND")
    assert_error(none_client.post("/health"), 405, "METHOD_NOT_ALLOWED")
    assert_error(none_client.get("/api/v1/predict"), 405, "METHOD_NOT_ALLOWED")


def test_get_with_query_is_rejected(none_client):
    assert_error(none_client.get("/health?x=1"), 400, "INVALID_MULTIPART")


def test_docs_disabled_in_release():
    app = create_app(Settings(app_env="release", log_level="WARNING"))
    with TestClient(app, raise_server_exceptions=False) as client:
        assert client.get("/openapi.json").status_code == 404


def test_release_refuses_dev_mock():  # API §9.3
    with pytest.raises(ConfigError):
        Settings(app_env="release", dev_mock=True)


# --- Metadonnees ------------------------------------------------------------------

def test_metadata_without_release(none_client):  # G11-T30, T31, T33
    assert_error(none_client.get("/api/v1/model-info"), 503, "MODEL_UNAVAILABLE")
    metrics = none_client.get("/api/v1/metrics").json()
    assert metrics["status"] == "not_available" and metrics["metrics"] is None
    assert metrics["promotion_level"] is None and metrics["plan"] is None and metrics["reason"]
    examples = none_client.get("/api/v1/examples").json()
    assert examples["status"] == "not_available" and examples["count"] == 0 and examples["items"] == []


def test_model_info_allowlist_for_test_release(release_client):  # G11-T30
    response = release_client.get("/api/v1/model-info")
    assert response.status_code == 200
    body = response.json()
    assert body["model_version"] == TEST_VERSION and body["num_classes"] == len(body["class_order"])
    assert body["allowed_formats"] == body["web_limits"]["formats"]
    text = response.text.lower()
    for forbidden in ("model.pth", "checkpoint", "run_id", "/home", "c:\\"):
        assert forbidden not in text


# --- Mode stub local ----------------------------------------------------------------

def test_dev_mock_is_marked_and_never_ready(mock_client):
    ready = mock_client.get("/ready")
    assert ready.status_code == 503 and ready.json()["promotion_level"] is None
    assert ready.headers["X-PneumoVision-Dev-Mock"] == "true"
    examples = mock_client.get("/api/v1/examples").json()
    assert examples["status"] == "available" and examples["count"] == 3
    assert all(item["is_synthetic"] for item in examples["items"])
    response = post_png(mock_client)
    assert response.status_code == 200
    body = response.json()
    assert body["model_version"].startswith("toy-")
    assert body["promotion_level"] is None and body["plan"] is None
    assert body["warning"].startswith("MOCK/FIXTURE")
    assert response.headers["X-PneumoVision-Dev-Mock"] == "true"


def test_dev_mock_partial_fixture(mock_client):
    item = mock_client.get("/api/v1/examples").json()["items"][2]
    content = base64.b64decode(item["data_base64"])
    body = post_png(mock_client, content).json()
    assert body["status"] == "partial" and body["prediction_status"] == "ok"
    cam = body["gradcam"]
    assert cam["status"] == "unavailable" and cam["reason"] == "IA_XAI_UNAVAILABLE"
    assert cam["error_code"] == "CAM_CONSTANT" and cam["heatmap"] is None and cam["valid_mask"] is None
    assert cam["class_index"] == body["predicted_index"]


# --- Orchestration et projection ----------------------------------------------------

def test_predict_ok_is_lossless_and_single_preparation(release_client, spy_engine):  # T19, T22, T23
    response = post_png(release_client)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["status"] == "ok" and body["prediction_status"] == "ok"
    assert spy_engine.calls.count("decode") == 1 and spy_engine.calls.count("prepare") == 1
    assert spy_engine.calls[-1] == f"gradcam:{body['predicted_index']}"
    assert "logits" not in body and "context_id" not in response.text
    # Image canonique : octets PNG exacts du moteur, dimensions = geometrie.
    canonical = body["canonical_image"]
    assert base64.b64decode(canonical["data_base64"]) == spy_engine.last_png
    assert canonical["hw"] == body["geometry"]["canonical_hw"] == [30, 50]
    width, height = struct.unpack(">II", spy_engine.last_png[16:24])
    assert [height, width] == canonical["hw"]
    # Carte float32 LE et masque 0/1 : aller-retour bit a bit.
    cam = body["gradcam"]
    raw = base64.b64decode(cam["heatmap"]["data_base64"])
    assert raw == spy_engine.last_heatmap.astype("<f4").tobytes()
    decoded = np.frombuffer(raw, dtype="<f4").reshape(cam["heatmap"]["shape"])
    assert np.array_equal(decoded, spy_engine.last_heatmap)
    mask = np.frombuffer(base64.b64decode(cam["valid_mask"]["data_base64"]), dtype=np.uint8)
    assert set(np.unique(mask).tolist()) == {0, 1}
    assert mask.reshape(cam["valid_mask"]["shape"])[:, 0].sum() == 0
    assert body["warning"] == "Avertissement de test non clinique."
    assert body["promotion_level"] == "limited_demo" and body["plan"] == "C"


def test_include_gradcam_false_skips_xai(release_client, spy_engine):  # G11-T20
    body = post_png(release_client, include_gradcam="false").json()
    assert body["status"] == "ok"
    assert body["gradcam"] == {"status": "not_requested", "class_index": None, "class_label": None,
                               "heatmap": None, "valid_mask": None, "error_code": None,
                               "reason": "CLIENT_DISABLED", "warning": body["gradcam"]["warning"]}
    assert not any(call.startswith("gradcam") for call in spy_engine.calls)


def test_default_include_gradcam_is_true(release_client, spy_engine):  # G11-T11
    assert post_png(release_client, include_gradcam=None).json()["gradcam"]["status"] == "ok"


def test_abstention_not_applicable(release_client, spy_engine):  # G11-T21
    spy_engine.predict_mode = "abstain"
    body = post_png(release_client).json()
    assert body["prediction_status"] == "abstained" and body["status"] == "ok"
    assert body["predicted_class"] is None and body["predicted_index"] is None
    assert body["abstention_reason"] and len(body["scores"]) == 3
    assert body["gradcam"]["status"] == "not_applicable"
    assert body["gradcam"]["reason"] == "PREDICTION_ABSTAINED"
    assert not any(call.startswith("gradcam") for call in spy_engine.calls)


@pytest.mark.parametrize("mode, code, reason", [
    ("raise_gradient", "CAM_GRADIENT", "IA_XAI_UNAVAILABLE"),
    ("unavailable_geometry", "CAM_GEOMETRY", "IA_XAI_UNAVAILABLE"),
    ("parity", "CAM_FAILED", "IA_XAI_UNAVAILABLE"),
    ("resource", "RESOURCE_EXHAUSTED", "XAI_RESOURCE_LIMIT"),
])
def test_isolated_xai_failure_is_partial(release_client, spy_engine, mode, code, reason):  # G11-T25
    spy_engine.cam_mode = mode
    response = post_png(release_client)
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "partial" and body["prediction_status"] == "ok"
    cam = body["gradcam"]
    assert (cam["status"], cam["error_code"], cam["reason"]) == ("unavailable", code, reason)
    assert cam["heatmap"] is None and cam["valid_mask"] is None
    assert cam["class_index"] == body["predicted_index"]


@pytest.mark.parametrize("mode", ["mismatch", "raise_mismatch"])
def test_context_mismatch_is_full_500(release_client, spy_engine, mode):  # G11-T26
    spy_engine.cam_mode = mode
    response = post_png(release_client)
    assert_error(response, 500, "INTERNAL_ERROR")
    assert "scores" not in response.text and "canonical_image" not in response.text


@pytest.mark.parametrize("mode", ["bad_sum", "mismatch", "crash"])
def test_invalid_prediction_is_full_500(release_client, spy_engine, mode):  # G11-T28, T29
    spy_engine.predict_mode = mode
    response = post_png(release_client)
    assert_error(response, 500, "INTERNAL_ERROR")
    assert "chemin" not in response.text and "RuntimeError" not in response.text


def test_response_budget(spy_engine):  # G11-T27
    content = asymmetric_png(200, 300)
    xai = inference.xai_transport_bytes((200, 300))
    settings = Settings(log_level="WARNING", max_response_bytes=inference.JSON_OVERHEAD_BYTES + xai // 2)
    app = create_app(settings, registry_factory=lambda s: make_release_registry(spy_engine))
    with TestClient(app, raise_server_exceptions=False) as client:
        body = post_png(client, content).json()
        assert body["status"] == "partial"
        assert body["gradcam"]["reason"] == "RESPONSE_LIMIT" and body["gradcam"]["error_code"] is None
    tiny = Settings(log_level="WARNING", max_response_bytes=1024)
    app = create_app(tiny, registry_factory=lambda s: make_release_registry(SpyEngine()))
    with TestClient(app, raise_server_exceptions=False) as client:
        assert_error(post_png(client, content), 503, "SERVICE_UNAVAILABLE")


def test_admission_saturated_returns_429(spy_engine):  # G11-T34
    registry = make_release_registry(spy_engine, max_inflight=1)
    app = create_app(Settings(log_level="WARNING"), registry_factory=lambda s: registry)
    with TestClient(app, raise_server_exceptions=False) as client:
        registry.admission.acquire()
        try:
            body = assert_error(post_png(client), 429, "TOO_MANY_REQUESTS")
            assert body["error"]["retryable"] is True
        finally:
            registry.admission.release()
        assert post_png(client).status_code == 200
    assert "decode" in spy_engine.calls


def test_model_gate_serializes_all_forwards(spy_engine):  # G11-T35
    """Deux requetes concurrentes : jamais deux forwards simultanes sur l'instance."""
    registry = make_release_registry(spy_engine)
    snapshot, active, overlaps = registry.snapshot, [0], []
    lock = threading.Lock()

    def slow_forward():
        with lock:
            active[0] += 1
            overlaps.append(active[0])
        time.sleep(0.05)
        with lock:
            active[0] -= 1

    spy_engine.on_predict = slow_forward
    results = []

    def worker(include_gradcam):
        results.append(run_prediction(
            snapshot=snapshot, engine=spy_engine, gate=registry.gate, content=asymmetric_png(),
            fmt="png", include_gradcam=include_gradcam, request_id="r", max_response_bytes=10**8))

    threads = [threading.Thread(target=worker, args=(flag,)) for flag in (True, False, True)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(results) == 3 and max(overlaps) == 1


def test_canonical_png_with_metadata_chunk_is_rejected(release_client, spy_engine, monkeypatch):
    original = SpyEngine.prepare_image

    def with_text_chunk(self, image):
        prepared = original(self, image)
        data = prepared.canonical_display.png_bytes
        text = b"tEXt" + b"Comment\x00patient"
        import zlib
        chunk = struct.pack(">I", len(text) - 4) + text + struct.pack(">I", zlib.crc32(text) & 0xFFFFFFFF)
        patched = data[:33] + chunk + data[33:]
        display = type(prepared.canonical_display)(patched, 1, 8)
        return type(prepared)(**{**prepared.__dict__, "canonical_display": display})

    monkeypatch.setattr(SpyEngine, "prepare_image", with_text_chunk)
    assert_error(post_png(release_client), 500, "INTERNAL_ERROR")

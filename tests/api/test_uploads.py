"""Tests de validation multipart et d'admission (G11-T09 a T18, API §§3.6, 6, 7.2)."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from api_fixtures import asymmetric_png, png_bytes

URL = "/api/v1/predict"


def code_of(response):
    return response.status_code, response.json()["error"]["code"]


def test_missing_file(release_client, spy_engine):  # G11-T09
    response = release_client.post(URL, files={"include_gradcam": (None, "true")})
    assert code_of(response) == (400, "FILE_MISSING")
    assert spy_engine.calls == []


def test_empty_file(release_client):
    response = release_client.post(URL, files={"file": ("a.png", b"", "image/png")})
    assert code_of(response) == (400, "FILE_EMPTY")


@pytest.mark.parametrize("files", [
    [("file", ("a.png", asymmetric_png(), "image/png")), ("autre", (None, "x"))],
    [("file", ("a.png", asymmetric_png(), "image/png")), ("file", ("b.png", asymmetric_png(), "image/png"))],
    [("file", ("a.png", asymmetric_png(), "image/png")), ("include_gradcam", (None, "true")),
     ("include_gradcam", (None, "false"))],
    [("image", ("a.png", asymmetric_png(), "image/png"))],
])
def test_unknown_or_duplicated_parts(release_client, spy_engine, files):  # G11-T10
    assert code_of(release_client.post(URL, files=files)) == (400, "INVALID_MULTIPART")
    assert spy_engine.calls == []


@pytest.mark.parametrize("value", ["TRUE", "1", "yes", "", "true "])
def test_include_gradcam_strict_enum(release_client, value):  # G11-T11
    response = release_client.post(URL, files={"file": ("a.png", asymmetric_png(), "image/png"),
                                               "include_gradcam": (None, value)})
    assert code_of(response) == (422, "INVALID_FORM_FIELD")


def test_not_multipart_is_415(release_client):  # G11-T12
    response = release_client.post(URL, json={"file": "abc"})
    assert code_of(response) == (415, "UNSUPPORTED_MEDIA_TYPE")


def test_missing_boundary_is_400(release_client):  # G11-T12
    response = release_client.post(URL, content=b"x", headers={"Content-Type": "multipart/form-data"})
    assert code_of(response) == (400, "INVALID_MULTIPART")


def test_compressed_body_is_415(release_client):
    response = release_client.post(URL, files={"file": ("a.png", asymmetric_png(), "image/png")},
                                   headers={"Content-Encoding": "gzip"})
    assert code_of(response) == (415, "UNSUPPORTED_MEDIA_TYPE")


def test_query_string_is_400(release_client):
    response = release_client.post(URL + "?class_index=1", files={"file": ("a.png", asymmetric_png(), "image/png")})
    assert code_of(response) == (400, "INVALID_MULTIPART")


def test_body_over_transport_limit_is_413(release_client, spy_engine):  # G11-T13
    big = b"\x89PNG\r\n\x1a\n" + b"0" * (17 * 1024 * 1024)
    response = release_client.post(URL, files={"file": ("a.png", big, "image/png")})
    assert code_of(response) == (413, "INPUT_TOO_LARGE")
    assert spy_engine.calls == []


def test_dimensions_over_profile_are_413(release_client):  # G11-T14
    content = png_bytes(np.tile(np.arange(5000, dtype=np.uint8), (2, 1)), "L")
    assert code_of(release_client.post(URL, files={"file": ("a.png", content, "image/png")})) == (413, "INPUT_TOO_LARGE")


@pytest.mark.parametrize("name, mime", [
    ("a.png", "image/jpeg"),   # MIME discordant
    ("a.jpg", "image/png"),    # extension discordante
    ("a.gif", "image/png"),    # extension hors profil
    ("a.png", "image/gif"),    # MIME hors profil
])
def test_declared_type_must_match_content(release_client, name, mime):  # G11-T15
    response = release_client.post(URL, files={"file": (name, asymmetric_png(), mime)})
    assert code_of(response) == (415, "UNSUPPORTED_MEDIA_TYPE")


def test_octet_stream_accepted_when_signature_detected(release_client):
    response = release_client.post(URL, files={"file": ("sans_extension", asymmetric_png(), "application/octet-stream")})
    assert response.status_code == 200


@pytest.mark.parametrize("content", [
    b"GIF89a" + b"\x00" * 64,
    b"\x00" * 128 + b"DICM" + b"\x00" * 64,   # DICOM desactive (P1) : refuse
    b"%PDF-1.7 fichier",
])
def test_unsupported_signatures_are_415(release_client, content):  # G11-T15, T16
    response = release_client.post(URL, files={"file": ("x", content, "application/octet-stream")})
    assert code_of(response) == (415, "UNSUPPORTED_MEDIA_TYPE")


def test_corrupt_png_is_rejected_without_result(release_client):  # G11-T15
    corrupt = asymmetric_png()[:40] + b"donnees tronquees"
    response = release_client.post(URL, files={"file": ("a.png", corrupt, "image/png")})
    assert code_of(response) == (422, "INPUT_DECODE")


def _encode(image: Image.Image, fmt: str = "PNG") -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format=fmt)
    return buffer.getvalue()


@pytest.mark.parametrize("image", [
    Image.fromarray(np.dstack([np.full((20, 20), v, np.uint8) for v in (10, 120, 250)]), "RGB"),
    Image.fromarray(np.full((20, 20), 128, np.uint8), "L"),
    Image.new("RGBA", (20, 20), (10, 20, 30, 128)),
])
def test_out_of_domain_images_are_422(release_client, image):
    response = release_client.post(URL, files={"file": ("a.png", _encode(image), "image/png")})
    assert code_of(response) == (422, "INPUT_DOMAIN")


def test_grayscale_jpeg_is_accepted(release_client):
    gradient = np.tile(np.linspace(0, 255, 64, dtype=np.uint8), (48, 1))
    content = _encode(Image.fromarray(gradient, "L"), "JPEG")
    response = release_client.post(URL, files={"file": ("a.jpg", content, "image/jpeg")})
    assert response.status_code == 200
    assert response.json()["canonical_image"]["hw"] == [48, 64]


def test_service_not_ready_rejects_before_reading(none_client):
    response = none_client.post(URL, files={"file": ("a.png", asymmetric_png(), "image/png")})
    assert code_of(response) == (503, "MODEL_UNAVAILABLE")

"""Validation transport du POST multipart (API V1.2 §§3.6, 6.1, 6.2, 7.2).

M3 controle le transport et l'admission de premier niveau ; le moteur IA
reste seul responsable du decodage scientifique et de la politique de pixels.
Le nom de fichier n'est jamais conserve ni utilise comme chemin.
"""

from __future__ import annotations

from dataclasses import dataclass

from fastapi import Request
from python_multipart.multipart import parse_options_header
from starlette.datastructures import UploadFile
from starlette.formparsers import MultiPartException, MultiPartParser

from ..core.errors import ApiError

ALLOWED_FIELDS = {"file", "include_gradcam"}
SIGNATURES = {"png": b"\x89PNG\r\n\x1a\n", "jpeg": b"\xff\xd8\xff"}
MIME_TO_FORMAT = {"image/png": "png", "image/jpeg": "jpeg"}
EXTENSION_TO_FORMAT = {"png": "png", "jpg": "jpeg", "jpeg": "jpeg"}
CHUNK = 64 * 1024


@dataclass(frozen=True)
class ValidatedUpload:
    content: bytes
    format: str
    include_gradcam: bool


def reject_query_and_body_on_get(request: Request) -> None:
    """GET sans corps ni query metier (API §2)."""
    if request.url.query:
        raise ApiError(400, "INVALID_MULTIPART", internal="query inattendue")
    length = request.headers.get("content-length")
    if (length not in (None, "0")) or request.headers.get("transfer-encoding"):
        raise ApiError(400, "INVALID_MULTIPART", internal="corps GET inattendu")


def detect_format(content: bytes) -> str | None:
    for fmt, signature in SIGNATURES.items():
        if content.startswith(signature):
            return fmt
    return None


async def _read_bounded_body(request: Request, max_bytes: int) -> bytes:
    declared = request.headers.get("content-length")
    if declared is not None:
        if not declared.isdigit():
            raise ApiError(400, "INVALID_MULTIPART", internal="content-length invalide")
        if int(declared) > max_bytes:
            raise ApiError(413, "INPUT_TOO_LARGE", internal="content-length > plafond")
    chunks: list[bytes] = []
    total = 0
    async for chunk in request.stream():
        total += len(chunk)
        if total > max_bytes:
            # Compter les octets reels : Content-Length peut etre absent ou faux.
            raise ApiError(413, "INPUT_TOO_LARGE", internal="corps > plafond")
        chunks.append(chunk)
    return b"".join(chunks)


async def parse_predict_request(request: Request, *, max_multipart_bytes: int,
                                web_limits: dict) -> ValidatedUpload:
    """Lire et valider strictement le multipart ``file`` + ``include_gradcam``."""
    if request.url.query:
        raise ApiError(400, "INVALID_MULTIPART", internal="query inattendue")
    encoding = request.headers.get("content-encoding", "identity").lower()
    if encoding != "identity":
        raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", internal="corps compresse refuse")
    content_type = request.headers.get("content-type")
    if not content_type:
        raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", internal="content-type absent")
    mime, params = parse_options_header(content_type)
    if mime != b"multipart/form-data":
        raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", internal="type global non multipart")
    if not params.get(b"boundary"):
        raise ApiError(400, "INVALID_MULTIPART", internal="boundary absente")

    body = await _read_bounded_body(request, max_multipart_bytes)

    async def replay():
        yield body

    parser = MultiPartParser(request.headers, replay(), max_files=1, max_fields=1, max_part_size=64)
    try:
        form = await parser.parse()
    except MultiPartException:
        raise ApiError(400, "INVALID_MULTIPART", internal="multipart invalide ou parts en trop") from None
    except Exception:  # corps malforme detecte par le parseur bas niveau
        raise ApiError(400, "INVALID_MULTIPART", internal="multipart illisible") from None

    try:
        items = form.multi_items()
        names = [name for name, _ in items]
        if any(name not in ALLOWED_FIELDS for name in names) or len(names) != len(set(names)):
            raise ApiError(400, "INVALID_MULTIPART", internal="champ inconnu ou duplique")

        include_gradcam = True
        if "include_gradcam" in names:
            raw = form.get("include_gradcam")
            if not isinstance(raw, str) or raw not in ("true", "false"):
                raise ApiError(422, "INVALID_FORM_FIELD", internal="include_gradcam hors enum")
            include_gradcam = raw == "true"

        upload = form.get("file")
        if not isinstance(upload, UploadFile):
            raise ApiError(400, "FILE_MISSING", internal="part fichier absente")
        content = await upload.read(web_limits["max_bytes"] + 1)
        if not content:
            raise ApiError(400, "FILE_EMPTY", internal="fichier vide")
        if len(content) > web_limits["max_bytes"]:
            raise ApiError(413, "INPUT_TOO_LARGE", internal="fichier > max_bytes")

        detected = detect_format(content)
        if detected is None:
            raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", internal="signature inconnue")
        declared_mime = (upload.content_type or "").split(";")[0].strip().lower()
        if declared_mime not in ("", "application/octet-stream"):
            if MIME_TO_FORMAT.get(declared_mime) != detected:
                raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", internal="MIME discordant")
        filename = upload.filename or ""
        if "." in filename:
            extension = filename.rsplit(".", 1)[1].lower()
            if EXTENSION_TO_FORMAT.get(extension) != detected:
                raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", internal="extension discordante")
        if detected not in web_limits["formats"]:
            raise ApiError(415, "UNSUPPORTED_MEDIA_TYPE", internal="format non autorise")
        return ValidatedUpload(content=content, format=detected, include_gradcam=include_gradcam)
    finally:
        await form.close()

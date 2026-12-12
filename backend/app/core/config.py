"""Parametres de confiance du service, lus uniquement depuis l'environnement serveur.

Aucune valeur ne vient du client. Les bornes numeriques ci-dessous sont des
valeurs PROVISOIRES de developpement local : elles restent a mesurer puis a
approuver par M1/M2/M3 avant toute promotion (API V1.2 §6.1 et §6.3).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

MIB = 1024 * 1024


class ConfigError(RuntimeError):
    """Configuration serveur invalide : le service refuse de demarrer."""


def _parse_bool(name: str, raw: str | None, default: bool) -> bool:
    if raw is None or raw == "":
        return default
    if raw not in ("true", "false"):
        raise ConfigError(f"{name} doit valoir exactement 'true' ou 'false'")
    return raw == "true"


def _parse_int(name: str, raw: str | None, default: int) -> int:
    if raw is None or raw == "":
        return default
    if not raw.isdigit() or int(raw) <= 0:
        raise ConfigError(f"{name} doit etre un entier positif")
    return int(raw)


@dataclass(frozen=True)
class Settings:
    """Configuration immuable d'une instance du service."""

    app_env: str = "development"
    dev_mock: bool = False
    model_release_dir: Path | None = None
    # Brouillon local R02 approuve par l'equipe (usage local uniquement).
    model_draft_dir: Path | None = None
    model_draft_manifest_sha256: str | None = None
    model_team_approval_ref: str | None = None
    model_plan: str = "A"
    model_deferred_experiments: tuple[str, ...] = ("E4", "E5")
    enable_docs: bool | None = None  # None : actif seulement en developpement
    cors_allow_origins: tuple[str, ...] = ()
    # Transport HTTP (API §6.1) — provisoire, a approuver.
    max_multipart_bytes: int = 16 * MIB + 64 * 1024
    max_response_bytes: int = 40 * MIB
    max_examples: int = 8
    max_examples_response_bytes: int = 8 * MIB
    # Admission (API §6.4) : requetes de prediction simultanees admises.
    max_inflight_predictions: int = 2
    log_level: str = "INFO"

    def __post_init__(self) -> None:
        if self.app_env not in ("development", "release"):
            raise ConfigError("APP_ENV doit valoir 'development' ou 'release'")
        if self.app_env == "release" and self.dev_mock:
            # API §9.3 : refus de demarrage d'une release avec le stub actif.
            raise ConfigError("PNEUMOVISION_DEV_MOCK=true est interdit lorsque APP_ENV=release")
        if self.model_draft_dir is not None:
            if self.dev_mock:
                raise ConfigError("Le stub et le modele reel ne peuvent pas etre actifs ensemble")
            sha = self.model_draft_manifest_sha256 or ""
            if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
                raise ConfigError("MODEL_DRAFT_MANIFEST_SHA256 : empreinte SHA-256 (64 hex) requise")
            if not (self.model_team_approval_ref or "").strip():
                raise ConfigError("MODEL_TEAM_APPROVAL_REF : reference de l'accord d'equipe requise")
            if self.model_plan not in ("A", "B", "C"):
                raise ConfigError("MODEL_PLAN doit valoir A, B ou C")
            if any(e not in ("E1", "E2", "E3", "E4", "E5") for e in self.model_deferred_experiments):
                raise ConfigError("MODEL_DEFERRED_EXPERIMENTS : valeurs E1 a E5")
        for origin in self.cors_allow_origins:
            if origin == "*" or not origin.startswith(("http://", "https://")):
                raise ConfigError("CORS : origines exactes uniquement, jamais '*'")

    @property
    def is_release(self) -> bool:
        return self.app_env == "release"

    @property
    def docs_enabled(self) -> bool:
        return self.app_env == "development" if self.enable_docs is None else self.enable_docs


def load_settings(environ: dict[str, str] | None = None) -> Settings:
    """Construire la configuration a partir de l'environnement du processus."""
    env = os.environ if environ is None else environ
    app_env = env.get("APP_ENV", "development") or "development"
    release_dir = env.get("MODEL_RELEASE_DIR") or None
    origins = tuple(o.strip() for o in env.get("CORS_ALLOW_ORIGINS", "").split(",") if o.strip())
    draft_dir = env.get("MODEL_DRAFT_DIR") or None
    deferred = tuple(e.strip() for e in env.get("MODEL_DEFERRED_EXPERIMENTS", "E4,E5").split(",") if e.strip())
    return Settings(
        app_env=app_env,
        dev_mock=_parse_bool("PNEUMOVISION_DEV_MOCK", env.get("PNEUMOVISION_DEV_MOCK"), False),
        model_release_dir=Path(release_dir) if release_dir else None,
        model_draft_dir=Path(draft_dir) if draft_dir else None,
        model_draft_manifest_sha256=(env.get("MODEL_DRAFT_MANIFEST_SHA256") or "").strip().lower() or None,
        model_team_approval_ref=env.get("MODEL_TEAM_APPROVAL_REF") or None,
        model_plan=env.get("MODEL_PLAN", "A") or "A",
        model_deferred_experiments=deferred,
        enable_docs=(_parse_bool("ENABLE_API_DOCS", env["ENABLE_API_DOCS"], False)
                     if env.get("ENABLE_API_DOCS") else None),
        cors_allow_origins=origins,
        max_multipart_bytes=_parse_int("MAX_MULTIPART_BYTES", env.get("MAX_MULTIPART_BYTES"), 16 * MIB + 64 * 1024),
        max_response_bytes=_parse_int("MAX_RESPONSE_BYTES", env.get("MAX_RESPONSE_BYTES"), 40 * MIB),
        max_inflight_predictions=_parse_int("MAX_INFLIGHT_PREDICTIONS", env.get("MAX_INFLIGHT_PREDICTIONS"), 2),
        log_level=env.get("LOG_LEVEL", "INFO") or "INFO",
    )

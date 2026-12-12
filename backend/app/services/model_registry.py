"""Cycle de vie de la release servie et etat de disponibilite (G11 §9.2, API §§3.2, 9).

Trois modes, decides UNE fois au demarrage par la configuration serveur :
- ``release`` : chemin de release configure ; le service ne devient pret que si
  les six fichiers, l'approbation, les droits et l'interface canonique IA V1.2
  sont etablis. Aujourd'hui aucune release n'est promue : non pret, honnetement.
- ``dev_mock`` : stub synthetique local explicitement marque (jamais en release).
- ``none`` : aucun modele configure -> /ready 503, /predict 503.

Aucun mode ne transforme un brouillon, une fixture ou un mock en release prete.
"""

from __future__ import annotations

import json
import logging
import threading
from dataclasses import dataclass, field
from pathlib import Path

from ..core.config import Settings
from .inference import Engine, ReleaseSnapshot

logger = logging.getLogger("pneumovision.registry")

RELEASE_FILES = frozenset({
    "model.pth", "model_config.json", "preprocess.json",
    "metrics.json", "provenance.json", "checksums.sha256",
})


@dataclass(frozen=True)
class ReadyState:
    status: str
    model_loaded: bool
    release_verified: bool
    prediction_available: bool
    gradcam_available: bool
    examples_available: bool
    model_version: str | None
    promotion_level: str | None
    reason_code: str | None


@dataclass
class Registry:
    """Etat autorise d'une instance : engine, instantane, verrou et admission."""

    mode: str
    ready: ReadyState
    snapshot: ReleaseSnapshot | None = None
    engine: Engine | None = None
    examples: list[dict] = field(default_factory=list)
    public_model_info: dict | None = None
    public_metrics: dict | None = None
    gate: threading.Lock = field(default_factory=threading.Lock)
    admission: threading.BoundedSemaphore | None = None
    accepting: bool = True

    @property
    def prediction_allowed(self) -> bool:
        """Une requete de prediction peut-elle etre servie (release prete ou stub local) ?"""
        if not self.accepting or self.engine is None or self.snapshot is None:
            return False
        return self.ready.status == "ok" or self.mode == "dev_mock"

    def close(self) -> None:
        """Fermer l'admission puis attendre la fin du travail en cours (drain)."""
        self.accepting = False
        with self.gate:
            self.engine = None


def _not_ready(reason: str, *, examples: bool = False, model_loaded: bool = False,
               release_verified: bool = False) -> ReadyState:
    return ReadyState(
        status="not_ready", model_loaded=model_loaded, release_verified=release_verified,
        prediction_available=False, gradcam_available=False, examples_available=examples,
        model_version=None, promotion_level=None, reason_code=reason,
    )


def _inspect_release_dir(release_dir: Path) -> ReadyState:
    """Controle prudent d'un dossier de release, sans charger de poids.

    Un dossier est refuse s'il n'a pas EXACTEMENT les six fichiers, s'il est un
    lien, ou si sa provenance n'atteste pas une release approuvee et servable.
    Meme approuvee, la release reste non prete tant que le moteur M2 n'expose
    pas l'interface canonique IA V1.2 (load_engine + CanonicalDisplay).
    """
    try:
        if release_dir.is_symlink() or not release_dir.is_dir():
            return _not_ready("MODEL_UNAVAILABLE")
        names = {p.name for p in release_dir.iterdir()}
        if names != RELEASE_FILES or any((release_dir / n).is_symlink() for n in names):
            return _not_ready("MODEL_UNAVAILABLE")
        provenance = json.loads((release_dir / "provenance.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return _not_ready("MODEL_UNAVAILABLE")
    approved = provenance.get("release_approved") is True and provenance.get("serving_allowed") is True
    if not approved:
        # Cas du brouillon local-draft-1 : release_approved=false, serving_allowed=false.
        return _not_ready("MODEL_UNAVAILABLE")
    return _not_ready("CANONICAL_INTERFACE_PENDING")


def local_draft_registry(engine, approval, admission: threading.BoundedSemaphore,
                         examples: list[dict] | None = None) -> Registry:
    """Brouillon R02 verifie par le chargeur M2 et approuve par l'equipe pour un usage local."""
    from .local_engine import draft_snapshot

    snapshot = draft_snapshot(engine, approval)
    return Registry(
        mode="local_draft",
        ready=ReadyState(
            status="ok", model_loaded=True, release_verified=True,
            prediction_available=True, gradcam_available=True,
            examples_available=bool(examples), model_version=snapshot.model_version,
            promotion_level=snapshot.promotion_level, reason_code=None,
        ),
        snapshot=snapshot,
        engine=engine,
        examples=examples or [],
        admission=admission,
    )


def build_registry(settings: Settings) -> Registry:
    """Initialiser le registre autorise (appele une seule fois par processus)."""
    admission = threading.BoundedSemaphore(settings.max_inflight_predictions)
    if settings.model_draft_dir is not None:
        from .dev_mock import synthetic_examples
        from .local_engine import DraftApproval, load_local_draft_engine

        try:
            engine, _ = load_local_draft_engine(settings.model_draft_dir,
                                                settings.model_draft_manifest_sha256)
        except Exception as exc:  # chargeur M2 : refus = service non pret, jamais de repli
            logger.error("brouillon refuse par le chargeur M2 : %s", type(exc).__name__)
            return Registry(mode="local_draft", ready=_not_ready("MODEL_UNAVAILABLE"),
                            admission=admission)
        approval = DraftApproval(plan=settings.model_plan,
                                 deferred_experiments=settings.model_deferred_experiments,
                                 approval_ref=settings.model_team_approval_ref or "")
        logger.warning("MODELE REEL ACTIF : brouillon local %s, accord d'equipe : %s",
                       engine.model_version, approval.approval_ref)
        return local_draft_registry(engine, approval, admission, synthetic_examples(include_xai_fixture=False))
    if settings.dev_mock:
        from .dev_mock import SyntheticDevEngine  # import local : absent du chemin release

        engine = SyntheticDevEngine()
        logger.warning("STUB DE DEVELOPPEMENT ACTIF : MOCK/FIXTURE, aucune prediction reelle")
        return Registry(
            mode="dev_mock",
            # Le stub n'est jamais presente comme moteur pret (API §9.3).
            ready=_not_ready("MODEL_UNAVAILABLE", examples=True),
            snapshot=engine.snapshot(),
            engine=engine,
            examples=engine.examples,
            admission=admission,
        )
    if settings.model_release_dir is not None:
        return Registry(mode="release", ready=_inspect_release_dir(settings.model_release_dir),
                        admission=admission)
    return Registry(mode="none", ready=_not_ready("MODEL_UNAVAILABLE"), admission=admission)

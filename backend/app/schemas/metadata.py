"""Schemas HTTP partages et reponses de metadonnees (API V1.2 §§5.1, 5.2, 5.4).

Les modeles sont stricts : champs inconnus interdits, entiers sans
coercition depuis bool, nombres finis. Un champ ``X | None`` sans valeur
par defaut reste REQUIS : ``null`` exprime une absence prevue par le type.
Ces schemas decrivent le transport ; ils ne recalculent aucune valeur IA.
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

# ---------------------------------------------------------------------------
# Types de base (API §5 : int sans bool, float fini, chaines non vides)
# ---------------------------------------------------------------------------

StrictStr = Annotated[str, Field(strict=True, min_length=1, max_length=4096)]
PosInt = Annotated[int, Field(strict=True, gt=0)]
NonNegInt = Annotated[int, Field(strict=True, ge=0)]
FiniteFloat = Annotated[float, Field(allow_inf_nan=False)]
Proba = Annotated[float, Field(allow_inf_nan=False, ge=0.0, le=1.0)]
PosFloat = Annotated[float, Field(allow_inf_nan=False, gt=0.0)]
NonNegFloat = Annotated[float, Field(allow_inf_nan=False, ge=0.0)]
B64 = Annotated[str, Field(strict=True, min_length=4, pattern=r"^[A-Za-z0-9+/]+={0,2}$")]

ApiVersion = Literal["1.2"]
PromotionLevel = Literal["limited_demo", "complete_mvp"]
Plan = Literal["A", "B", "C"]
Experiment = Literal["E1", "E2", "E3", "E4", "E5"]
TrainingExperiment = Literal["E1", "E2", "E3", "E4"]
ScoreMethod = Literal["softmax", "temperature_softmax"]
Format = Literal["png", "jpeg", "dicom"]
AdmissionMode = Literal["authorized_upload", "approved_examples_only"]

API_VERSION: ApiVersion = "1.2"


class StrictModel(BaseModel):
    """Base commune : aucun champ inconnu, pas d'alias, pas de defaut cache."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class BaseResponse(StrictModel):
    request_id: StrictStr
    api_version: ApiVersion


class ResearchResponse(BaseResponse):
    research_only: Literal[True]


class ClassScore(StrictModel):
    class_index: NonNegInt
    class_label: StrictStr
    score: Proba


class ScoringConfig(StrictModel):
    method: ScoreMethod
    temperature: PosFloat | None
    calibration_ref: StrictStr | None
    abstention_enabled: bool
    abstention_threshold: Proba | None
    abstention_ref: StrictStr | None

    @model_validator(mode="after")
    def _coherence(self) -> "ScoringConfig":
        if self.method == "softmax" and (
            self.temperature is not None or self.calibration_ref is not None
        ):
            raise ValueError("softmax brut : temperature et calibration_ref doivent etre null")
        if self.method == "temperature_softmax" and (
            self.temperature is None or self.calibration_ref is None
        ):
            raise ValueError("temperature_softmax : temperature et reference requises")
        if not self.abstention_enabled and (
            self.abstention_threshold is not None or self.abstention_ref is not None
        ):
            raise ValueError("abstention desactivee : seuil et reference doivent etre null")
        if self.abstention_enabled and (
            self.abstention_threshold is None or self.abstention_ref is None
        ):
            raise ValueError("abstention activee : seuil et reference requis")
        return self


class DecodeLimits(StrictModel):
    formats: list[Format] = Field(min_length=1)
    max_bytes: PosInt
    max_pixels: PosInt
    max_height: PosInt
    max_width: PosInt
    max_decoded_bytes: PosInt
    dicom_transfer_syntaxes: list[StrictStr]

    @model_validator(mode="after")
    def _formats(self) -> "DecodeLimits":
        if len(set(self.formats)) != len(self.formats):
            raise ValueError("formats dupliques")
        if ("dicom" in self.formats) != bool(self.dicom_transfer_syntaxes):
            raise ValueError("syntaxes DICOM incoherentes avec les formats")
        return self


class TransportLimits(StrictModel):
    max_multipart_bytes: PosInt
    max_response_bytes: PosInt
    max_examples: PosInt
    max_examples_response_bytes: PosInt


# ---------------------------------------------------------------------------
# Sante, disponibilite, informations et exemples (API §5.2)
# ---------------------------------------------------------------------------

ReadyReason = Literal[
    "MODEL_UNAVAILABLE",
    "SERVICE_UNAVAILABLE",
    "POLICY_UNAVAILABLE",
    "CANONICAL_INTERFACE_PENDING",
    "EXAMPLES_UNAVAILABLE",
]


class HealthResponse(BaseResponse):
    service: Literal["pneumovision-api"]
    status: Literal["ok"]


class ReadyResponse(ResearchResponse):
    status: Literal["ok", "not_ready"]
    model_loaded: bool
    release_verified: bool
    prediction_available: bool
    gradcam_available: bool
    examples_available: bool
    model_version: StrictStr | None
    promotion_level: PromotionLevel | None
    reason_code: ReadyReason | None

    @model_validator(mode="after")
    def _coherence(self) -> "ReadyResponse":
        if self.status == "ok":
            if self.reason_code is not None:
                raise ValueError("ready ok : reason_code doit etre null")
            if not (self.model_loaded and self.release_verified
                    and self.prediction_available and self.gradcam_available):
                raise ValueError("ready ok : capacites incompletes")
            if self.model_version is None or self.promotion_level is None:
                raise ValueError("ready ok : identite et promotion requises")
        else:
            if self.reason_code is None:
                raise ValueError("not_ready : reason_code requis")
            if self.prediction_available or self.gradcam_available:
                raise ValueError("not_ready : aucune capacite annoncee")
        return self


class ModelInfoResponse(ResearchResponse):
    artifact_schema_version: Literal["1.1"]
    model_contract_version: Literal["1.2"]
    model_version: StrictStr
    architecture: Literal["cnn_baseline", "densenet121"]
    architecture_version: StrictStr
    training_stage: Literal["baseline", "feature_extraction", "finetuning", "multisource"]
    task: Literal["exclusive_multiclass"]
    input_shape: tuple[None, Literal[3], Literal[224], Literal[224]]
    input_dtype: Literal["float32"]
    output_dtype: Literal["float32"]
    output_type: Literal["logits"]
    num_classes: PosInt
    class_order: list[StrictStr]
    mapping_version: StrictStr
    preprocess_version: StrictStr
    scoring: ScoringConfig
    allowed_formats: list[Format]
    web_limits: DecodeLimits
    plan: Plan
    experiment_id: TrainingExperiment
    promotion_level: PromotionLevel
    deferred_experiments: list[Experiment]
    limitations: list[StrictStr]
    prediction_available: bool
    gradcam_available: bool
    admission_mode: AdmissionMode
    transport_limits: TransportLimits
    warning: StrictStr

    @model_validator(mode="after")
    def _coherence(self) -> "ModelInfoResponse":
        if len(self.class_order) != self.num_classes or len(set(self.class_order)) != self.num_classes:
            raise ValueError("class_order incoherent avec num_classes")
        if self.allowed_formats != self.web_limits.formats:
            raise ValueError("allowed_formats doit egaler web_limits.formats")
        if self.model_version.startswith("toy-"):
            raise ValueError("une identite toy-* ne peut pas etre une release")
        return self


class ExamplePublic(StrictModel):
    example_id: StrictStr
    title: StrictStr
    format: Literal["png", "jpeg"]
    media_type: Literal["image/png", "image/jpeg"]
    byte_length: PosInt
    data_base64: B64
    license_note: StrictStr
    redistribution_verified: Literal[True]
    is_synthetic: bool
    research_only: Literal[True]

    @model_validator(mode="after")
    def _coherence(self) -> "ExamplePublic":
        expected = {"png": "image/png", "jpeg": "image/jpeg"}[self.format]
        if self.media_type != expected:
            raise ValueError("media_type incoherent avec format")
        if len(self.data_base64) != 4 * ((self.byte_length + 2) // 3):
            raise ValueError("longueur Base64 incoherente avec byte_length")
        return self


class ExamplesResponse(ResearchResponse):
    status: Literal["available", "not_available"]
    count: NonNegInt
    items: list[ExamplePublic]
    reason: StrictStr | None
    warnings: list[StrictStr]

    @model_validator(mode="after")
    def _coherence(self) -> "ExamplesResponse":
        if self.count != len(self.items):
            raise ValueError("count doit egaler la longueur de items")
        if len({item.example_id for item in self.items}) != len(self.items):
            raise ValueError("example_id dupliques")
        if self.status == "available" and (self.reason is not None or not self.items):
            raise ValueError("available : reason null et au moins un item")
        if self.status == "not_available" and (self.reason is None or self.items):
            raise ValueError("not_available : raison requise et liste vide")
        return self


# ---------------------------------------------------------------------------
# Metriques (API §5.4) — projection sans recalcul
# ---------------------------------------------------------------------------

Split = Literal["train", "val", "test_internal", "test_external"]
EvalSplit = Literal["val", "test_internal", "test_external"]
Scope = Literal["aggregate", "source"]
MetricStatus = Literal[
    "measured", "not_evaluated", "deferred", "not_applicable", "withheld", "invalidated"
]


class EvaluationScoring(StrictModel):
    method: ScoreMethod
    temperature: PosFloat | None
    calibration_ref: StrictStr | None


class PerClassMetric(StrictModel):
    class_label: StrictStr
    support: NonNegInt
    precision: Proba | None
    recall: Proba | None
    specificity: Proba | None
    f1: Proba | None
    roc_auc_ovr: Proba | None


class LatencyMetric(StrictModel):
    device: StrictStr
    batch_size: PosInt
    n_trials: PosInt
    warmup_trials: NonNegInt
    mean_ms: NonNegFloat
    p95_ms: NonNegFloat
    scope: StrictStr
    environment_ref: StrictStr


class MetricEntry(StrictModel):
    split: Split
    scope: Scope
    source: StrictStr | None
    scoring: EvaluationScoring
    status: MetricStatus
    evaluated_at: StrictStr | None
    n_examples: PosInt | None
    n_patients: PosInt | None
    confusion_matrix: list[list[NonNegInt]] | None
    accuracy: Proba | None
    macro_f1: Proba | None
    roc_auc_ovr_macro: Proba | None
    per_class: list[PerClassMetric] | None
    latency: LatencyMetric | None
    reason: StrictStr | None

    @model_validator(mode="after")
    def _coherence(self) -> "MetricEntry":
        if (self.scope == "aggregate") != (self.source is None):
            raise ValueError("scope aggregate <=> source null")
        if self.status != "measured":
            measures = (self.evaluated_at, self.n_examples, self.n_patients,
                        self.confusion_matrix, self.accuracy, self.macro_f1,
                        self.roc_auc_ovr_macro, self.per_class, self.latency)
            if any(value is not None for value in measures) or self.reason is None:
                raise ValueError("statut non mesure : valeurs null et raison requise")
        return self


class CalibrationEvaluation(StrictModel):
    split: EvalSplit
    scope: Scope
    source: StrictStr | None
    scoring: EvaluationScoring
    status: MetricStatus
    ece: Proba | None
    brier: NonNegFloat | None
    reason: StrictStr | None


class CalibrationReport(StrictModel):
    method: Literal["temperature_softmax"]
    calibration_ref: StrictStr
    fit_split: Literal["val"]
    temperature: PosFloat
    protocol_ref: StrictStr
    evaluations: list[CalibrationEvaluation]


class AbstentionEvaluation(StrictModel):
    split: EvalSplit
    scope: Scope
    source: StrictStr | None
    status: MetricStatus
    coverage: Proba | None
    reason: StrictStr | None


class AbstentionReport(StrictModel):
    scoring: EvaluationScoring
    threshold: Proba
    abstention_ref: StrictStr
    fit_split: Literal["val"]
    evaluations: list[AbstentionEvaluation]


class PublicMetrics(StrictModel):
    artifact_schema_version: Literal["1.1"]
    model_version: StrictStr
    dataset_release_id: StrictStr
    mapping_version: StrictStr
    split_version: StrictStr
    preprocess_version: StrictStr
    class_order: list[StrictStr]
    evaluation_protocol_ref: StrictStr
    evaluation_protocol_sha256: Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")] | None
    entries: list[MetricEntry]
    calibration: CalibrationReport | None
    abstention: AbstentionReport | None
    limitations: list[StrictStr]


class MetricsResponse(ResearchResponse):
    status: Literal["available", "not_available"]
    promotion_level: PromotionLevel | None
    plan: Plan | None
    deferred_experiments: list[Experiment]
    metrics: PublicMetrics | None
    reason: StrictStr | None
    warnings: list[StrictStr]

    @model_validator(mode="after")
    def _coherence(self) -> "MetricsResponse":
        if self.status == "available":
            if self.metrics is None or self.reason is not None:
                raise ValueError("available : metriques non null et raison null")
            if self.promotion_level is None or self.plan is None:
                raise ValueError("available : niveau et plan requis")
            if not any(e.status == "measured" for e in self.metrics.entries):
                raise ValueError("available : au moins une entree mesuree")
        else:
            if self.reason is None:
                raise ValueError("not_available : raison requise")
            if self.metrics is None and (
                self.promotion_level is not None or self.plan is not None
                or self.deferred_experiments
            ):
                raise ValueError("sans projection : niveau, plan et reports vides")
        return self

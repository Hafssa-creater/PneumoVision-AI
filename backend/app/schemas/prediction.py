"""Schemas de prediction, geometrie et XAI (API V1.2 §§4.2-4.5, 5.3).

Les validateurs controlent la coherence du transport (nullabilite, formes,
longueurs Base64, statuts). Ils ne recalculent ni scores, ni carte, ni
geometrie : les valeurs scientifiques viennent du moteur IA (M2).
"""

from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from .metadata import (
    B64,
    ClassScore,
    Experiment,
    FiniteFloat,
    NonNegInt,
    Plan,
    PosInt,
    PromotionLevel,
    ResearchResponse,
    ScoreMethod,
    StrictModel,
    StrictStr,
)

HW = tuple[PosInt, PosInt]
Rect = tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat]
Row3 = tuple[FiniteFloat, FiniteFloat, FiniteFloat]
Mat3 = tuple[Row3, Row3, Row3]

DEV_MOCK_PREFIX = "toy-"


def b64_length(byte_length: int) -> int:
    """Longueur Base64 standard avec padding : 4 * ceil(n / 3)."""
    return 4 * ((byte_length + 2) // 3)


class GeometryOp(StrictModel):
    kind: Literal["orientation", "resize", "crop", "pad"]
    input_hw: HW
    output_hw: HW
    matrix: Mat3
    rect_xyxy: Rect | None


class GeometryWire(StrictModel):
    raw_hw: HW
    canonical_hw: HW
    model_hw: HW
    raw_to_canonical: Mat3
    canonical_to_model: Mat3
    model_valid_rect: Rect
    canonical_valid_rect: Rect
    operations: list[GeometryOp]
    interpolation: StrictStr
    align_corners: bool

    @model_validator(mode="after")
    def _coherence(self) -> "GeometryWire":
        if self.model_hw != (224, 224):
            raise ValueError("model_hw doit valoir [224, 224]")
        for matrix in [self.raw_to_canonical, self.canonical_to_model] + [
            op.matrix for op in self.operations
        ]:
            if matrix[2] != (0.0, 0.0, 1.0):
                raise ValueError("matrice homogene : derniere ligne [0, 0, 1] attendue")
            det = matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]
            if det == 0.0:
                raise ValueError("matrice affine non inversible")
        for rect, (height, width) in (
            (self.model_valid_rect, self.model_hw),
            (self.canonical_valid_rect, self.canonical_hw),
        ):
            x0, y0, x1, y1 = rect
            if not (0.0 <= x0 < x1 <= width and 0.0 <= y0 < y1 <= height):
                raise ValueError("rectangle valide hors bornes")
        previous = None
        for op in self.operations:
            if previous is not None and op.input_hw != previous:
                raise ValueError("operations geometriques non chainees")
            previous = op.output_hw
        if self.operations and previous != self.model_hw:
            raise ValueError("la chaine d'operations doit aboutir a model_hw")
        return self


class CanonicalImage(StrictModel):
    media_type: Literal["image/png"]
    encoding: Literal["base64"]
    hw: HW
    channels: Literal[1, 3]
    bit_depth: Literal[8]
    byte_length: PosInt
    data_base64: B64

    @model_validator(mode="after")
    def _length(self) -> "CanonicalImage":
        if len(self.data_base64) != b64_length(self.byte_length):
            raise ValueError("longueur Base64 incoherente")
        return self


class HeatmapPayload(StrictModel):
    encoding: Literal["base64"]
    dtype: Literal["float32"]
    byte_order: Literal["little"]
    order: Literal["C"]
    shape: HW
    byte_length: PosInt
    data_base64: B64

    @model_validator(mode="after")
    def _length(self) -> "HeatmapPayload":
        if self.byte_length != 4 * self.shape[0] * self.shape[1]:
            raise ValueError("byte_length doit valoir 4*H*W")
        if len(self.data_base64) != b64_length(self.byte_length):
            raise ValueError("longueur Base64 incoherente")
        return self


class ValidMaskPayload(StrictModel):
    encoding: Literal["base64"]
    dtype: Literal["uint8"]
    logical_dtype: Literal["bool"]
    order: Literal["C"]
    shape: HW
    byte_length: PosInt
    data_base64: B64

    @model_validator(mode="after")
    def _length(self) -> "ValidMaskPayload":
        if self.byte_length != self.shape[0] * self.shape[1]:
            raise ValueError("byte_length doit valoir H*W")
        if len(self.data_base64) != b64_length(self.byte_length):
            raise ValueError("longueur Base64 incoherente")
        return self


CamError = Literal["CAM_CONSTANT", "CAM_GRADIENT", "CAM_GEOMETRY", "CAM_FAILED", "RESOURCE_EXHAUSTED"]
CamReason = Literal[
    "IA_XAI_UNAVAILABLE",
    "RESPONSE_LIMIT",
    "XAI_RESOURCE_LIMIT",
    "CLIENT_DISABLED",
    "PREDICTION_ABSTAINED",
]


class GradCAMWire(StrictModel):
    status: Literal["ok", "unavailable", "not_requested", "not_applicable"]
    class_index: NonNegInt | None
    class_label: StrictStr | None
    heatmap: HeatmapPayload | None
    valid_mask: ValidMaskPayload | None
    error_code: CamError | None
    reason: CamReason | None
    warning: StrictStr

    @model_validator(mode="after")
    def _nullability(self) -> "GradCAMWire":
        target_set = self.class_index is not None and self.class_label is not None
        target_null = self.class_index is None and self.class_label is None
        payloads = self.heatmap is not None and self.valid_mask is not None
        no_payload = self.heatmap is None and self.valid_mask is None
        if self.status == "ok":
            if not (target_set and payloads and self.error_code is None and self.reason is None):
                raise ValueError("gradcam ok : cible, carte et masque requis ; code et raison null")
            if self.heatmap.shape != self.valid_mask.shape:
                raise ValueError("carte et masque de formes differentes")
        elif self.status == "unavailable":
            if not (target_set and no_payload and self.reason is not None):
                raise ValueError("gradcam unavailable : cible et raison requises, aucun payload")
            if self.reason in ("CLIENT_DISABLED", "PREDICTION_ABSTAINED"):
                raise ValueError("raison incompatible avec unavailable")
            if self.reason == "IA_XAI_UNAVAILABLE" and self.error_code is None:
                raise ValueError("IA_XAI_UNAVAILABLE exige un code CAM_* reel")
            if self.reason == "RESPONSE_LIMIT" and self.error_code is not None:
                raise ValueError("RESPONSE_LIMIT : aucun code IA")
        else:
            expected = "CLIENT_DISABLED" if self.status == "not_requested" else "PREDICTION_ABSTAINED"
            if not (target_null and no_payload and self.error_code is None and self.reason == expected):
                raise ValueError(f"gradcam {self.status} : tout null et raison {expected}")
        return self


class PredictResponse(ResearchResponse):
    status: Literal["ok", "partial"]
    prediction_status: Literal["ok", "abstained"]
    model_version: StrictStr
    mapping_version: StrictStr
    preprocess_version: StrictStr
    # Contrat : PromotionLevel/Plan non null pour une release reelle.
    # null est reserve au stub de developpement local (identites "toy-*"),
    # qui ne doit jamais annoncer de promotion (API §9.3).
    promotion_level: PromotionLevel | None
    plan: Plan | None
    deferred_experiments: list[Experiment]
    scores: list[ClassScore] = Field(min_length=1)
    predicted_class: StrictStr | None
    predicted_index: NonNegInt | None
    score_method: ScoreMethod
    abstention_reason: StrictStr | None
    warning: StrictStr
    coordinate_convention: Literal["xy_pixel_edges"]
    reference_frame: Literal["canonical_display"]
    geometry: GeometryWire
    canonical_image: CanonicalImage
    gradcam: GradCAMWire

    @model_validator(mode="after")
    def _coherence(self) -> "PredictResponse":
        is_mock = self.model_version.startswith(DEV_MOCK_PREFIX)
        if is_mock:
            if self.promotion_level is not None or self.plan is not None:
                raise ValueError("un stub toy-* n'annonce ni promotion ni plan")
        elif self.promotion_level is None or self.plan is None:
            raise ValueError("release reelle : promotion_level et plan requis")
        for position, score in enumerate(self.scores):
            if score.class_index != position:
                raise ValueError("scores hors de l'ordre class_order")
        if len({s.class_label for s in self.scores}) != len(self.scores):
            raise ValueError("labels de classes dupliques")
        if self.prediction_status == "ok":
            if self.predicted_index is None or self.predicted_class is None:
                raise ValueError("prediction ok : classe et indice requis")
            if self.predicted_index >= len(self.scores):
                raise ValueError("predicted_index hors bornes")
            if self.scores[self.predicted_index].class_label != self.predicted_class:
                raise ValueError("predicted_class incoherente avec predicted_index")
            if self.abstention_reason is not None:
                raise ValueError("prediction ok : abstention_reason doit etre null")
        else:
            if self.predicted_index is not None or self.predicted_class is not None:
                raise ValueError("abstention : classe et indice null")
            if self.abstention_reason is None:
                raise ValueError("abstention : raison requise")
        if self.canonical_image.hw != self.geometry.canonical_hw:
            raise ValueError("image canonique et geometrie de tailles differentes")
        cam = self.gradcam
        if cam.status == "ok":
            if self.status != "ok" or self.prediction_status != "ok":
                raise ValueError("gradcam ok exige status ok et prediction ok")
            if cam.heatmap.shape != self.geometry.canonical_hw:
                raise ValueError("carte et geometrie canonique de tailles differentes")
        if cam.status == "unavailable" and (self.status != "partial" or self.prediction_status != "ok"):
            raise ValueError("gradcam unavailable exige status partial et prediction ok")
        if cam.status in ("not_requested", "not_applicable") and self.status != "ok":
            raise ValueError("XAI non appelee : status enveloppe ok")
        if cam.status == "not_applicable" and self.prediction_status != "abstained":
            raise ValueError("not_applicable reserve a une abstention")
        if cam.status in ("ok", "unavailable") and cam.class_index != self.predicted_index:
            raise ValueError("la cible XAI doit etre la classe predite")
        if self.status == "partial" and cam.status != "unavailable":
            raise ValueError("partial reserve a une XAI indisponible")
        return self


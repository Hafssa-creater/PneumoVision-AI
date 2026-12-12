// Types de transport du contrat API V1.2 (§5). Transcription des schemas,
// verifiee a l'execution par api/client.ts : un `as` ne remplace jamais la validation.

export type ApiVersion = "1.2";
export type PromotionLevel = "limited_demo" | "complete_mvp";
export type Plan = "A" | "B" | "C";
export type Experiment = "E1" | "E2" | "E3" | "E4" | "E5";
export type ScoreMethod = "softmax" | "temperature_softmax";
export type Format = "png" | "jpeg" | "dicom";
export type HW = [number, number];
export type Rect = [number, number, number, number];
export type Mat3 = [[number, number, number], [number, number, number], [number, number, number]];

export interface BaseResponse {
  request_id: string;
  api_version: ApiVersion;
}

export interface HealthResponse extends BaseResponse {
  service: "pneumovision-api";
  status: "ok";
}

export type ReadyReason =
  | "MODEL_UNAVAILABLE"
  | "SERVICE_UNAVAILABLE"
  | "POLICY_UNAVAILABLE"
  | "CANONICAL_INTERFACE_PENDING"
  | "EXAMPLES_UNAVAILABLE";

export interface ReadyResponse extends BaseResponse {
  research_only: true;
  status: "ok" | "not_ready";
  model_loaded: boolean;
  release_verified: boolean;
  prediction_available: boolean;
  gradcam_available: boolean;
  examples_available: boolean;
  model_version: string | null;
  promotion_level: PromotionLevel | null;
  reason_code: ReadyReason | null;
}

export interface ScoringConfig {
  method: ScoreMethod;
  temperature: number | null;
  calibration_ref: string | null;
  abstention_enabled: boolean;
  abstention_threshold: number | null;
  abstention_ref: string | null;
}

export interface DecodeLimits {
  formats: Format[];
  max_bytes: number;
  max_pixels: number;
  max_height: number;
  max_width: number;
  max_decoded_bytes: number;
  dicom_transfer_syntaxes: string[];
}

export interface ModelInfoResponse extends BaseResponse {
  research_only: true;
  model_version: string;
  architecture: "cnn_baseline" | "densenet121";
  training_stage: "baseline" | "feature_extraction" | "finetuning" | "multisource";
  num_classes: number;
  class_order: string[];
  mapping_version: string;
  preprocess_version: string;
  scoring: ScoringConfig;
  allowed_formats: Format[];
  web_limits: DecodeLimits;
  plan: Plan;
  experiment_id: "E1" | "E2" | "E3" | "E4";
  promotion_level: PromotionLevel;
  deferred_experiments: Experiment[];
  limitations: string[];
  prediction_available: boolean;
  gradcam_available: boolean;
  warning: string;
  [key: string]: unknown;
}

export interface ExamplePublic {
  example_id: string;
  title: string;
  format: "png" | "jpeg";
  media_type: "image/png" | "image/jpeg";
  byte_length: number;
  data_base64: string;
  license_note: string;
  redistribution_verified: true;
  is_synthetic: boolean;
  research_only: true;
}

export interface ExamplesResponse extends BaseResponse {
  research_only: true;
  status: "available" | "not_available";
  count: number;
  items: ExamplePublic[];
  reason: string | null;
  warnings: string[];
}

export type MetricStatus =
  | "measured"
  | "not_evaluated"
  | "deferred"
  | "not_applicable"
  | "withheld"
  | "invalidated";

export interface MetricEntry {
  split: "train" | "val" | "test_internal" | "test_external";
  scope: "aggregate" | "source";
  source: string | null;
  scoring: { method: ScoreMethod; temperature: number | null; calibration_ref: string | null };
  status: MetricStatus;
  evaluated_at: string | null;
  n_examples: number | null;
  n_patients: number | null;
  confusion_matrix: number[][] | null;
  accuracy: number | null;
  macro_f1: number | null;
  roc_auc_ovr_macro: number | null;
  per_class: unknown[] | null;
  latency: unknown | null;
  reason: string | null;
}

export interface PublicMetrics {
  model_version: string;
  class_order: string[];
  entries: MetricEntry[];
  limitations: string[];
  [key: string]: unknown;
}

export interface MetricsResponse extends BaseResponse {
  research_only: true;
  status: "available" | "not_available";
  promotion_level: PromotionLevel | null;
  plan: Plan | null;
  deferred_experiments: Experiment[];
  metrics: PublicMetrics | null;
  reason: string | null;
  warnings: string[];
}

export interface ClassScore {
  class_index: number;
  class_label: string;
  score: number;
}

export interface GeometryOp {
  kind: "orientation" | "resize" | "crop" | "pad";
  input_hw: HW;
  output_hw: HW;
  matrix: Mat3;
  rect_xyxy: Rect | null;
}

export interface GeometryWire {
  raw_hw: HW;
  canonical_hw: HW;
  model_hw: HW;
  raw_to_canonical: Mat3;
  canonical_to_model: Mat3;
  model_valid_rect: Rect;
  canonical_valid_rect: Rect;
  operations: GeometryOp[];
  interpolation: string;
  align_corners: boolean;
}

export interface CanonicalImage {
  media_type: "image/png";
  encoding: "base64";
  hw: HW;
  channels: 1 | 3;
  bit_depth: 8;
  byte_length: number;
  data_base64: string;
}

export interface HeatmapPayload {
  encoding: "base64";
  dtype: "float32";
  byte_order: "little";
  order: "C";
  shape: HW;
  byte_length: number;
  data_base64: string;
}

export interface ValidMaskPayload {
  encoding: "base64";
  dtype: "uint8";
  logical_dtype: "bool";
  order: "C";
  shape: HW;
  byte_length: number;
  data_base64: string;
}

export type CamError = "CAM_CONSTANT" | "CAM_GRADIENT" | "CAM_GEOMETRY" | "CAM_FAILED" | "RESOURCE_EXHAUSTED";
export type CamReason =
  | "IA_XAI_UNAVAILABLE"
  | "RESPONSE_LIMIT"
  | "XAI_RESOURCE_LIMIT"
  | "CLIENT_DISABLED"
  | "PREDICTION_ABSTAINED";

export interface GradCAMWire {
  status: "ok" | "unavailable" | "not_requested" | "not_applicable";
  class_index: number | null;
  class_label: string | null;
  heatmap: HeatmapPayload | null;
  valid_mask: ValidMaskPayload | null;
  error_code: CamError | null;
  reason: CamReason | null;
  warning: string;
}

export interface PredictResponse extends BaseResponse {
  research_only: true;
  status: "ok" | "partial";
  prediction_status: "ok" | "abstained";
  model_version: string;
  mapping_version: string;
  preprocess_version: string;
  promotion_level: PromotionLevel | null; // null seulement pour le stub local toy-*
  plan: Plan | null;
  deferred_experiments: Experiment[];
  scores: ClassScore[];
  predicted_class: string | null;
  predicted_index: number | null;
  score_method: ScoreMethod;
  abstention_reason: string | null;
  warning: string;
  coordinate_convention: "xy_pixel_edges";
  reference_frame: "canonical_display";
  geometry: GeometryWire;
  canonical_image: CanonicalImage;
  gradcam: GradCAMWire;
}

export type PublicErrorCode =
  | "INVALID_MULTIPART"
  | "FILE_MISSING"
  | "FILE_EMPTY"
  | "INVALID_FORM_FIELD"
  | "UNSUPPORTED_MEDIA_TYPE"
  | "UPLOAD_FORBIDDEN"
  | "INPUT_TOO_LARGE"
  | "INPUT_FORMAT"
  | "INPUT_DECODE"
  | "INPUT_DOMAIN"
  | "INPUT_PREPROCESS"
  | "TOO_MANY_REQUESTS"
  | "MODEL_UNAVAILABLE"
  | "SERVICE_UNAVAILABLE"
  | "INTERNAL_ERROR"
  | "GATEWAY_TIMEOUT"
  | "METHOD_NOT_ALLOWED"
  | "ROUTE_NOT_FOUND";

export interface ErrorResponse extends BaseResponse {
  error: { code: PublicErrorCode; message: string; retryable: boolean };
}

/** Carte et masque decodes, prets pour l'affichage (aucune valeur recalculee). */
export interface DecodedXai {
  height: number;
  width: number;
  heatmap: Float32Array;
  mask: Uint8Array;
}

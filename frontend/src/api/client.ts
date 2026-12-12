// Seul point d'acces HTTP du frontend (G12 §8) : fetch borne, validation stricte
// des six reponses du contrat API V1.2, decodage sans perte des payloads.
// Le client controle la coherence et le rendu ; il ne recalcule aucun score.

import type {
  CanonicalImage,
  DecodedXai,
  ExamplesResponse,
  GeometryWire,
  GradCAMWire,
  HealthResponse,
  HeatmapPayload,
  MetricsResponse,
  ModelInfoResponse,
  PredictResponse,
  PublicErrorCode,
  ReadyResponse,
  ValidMaskPayload,
} from "../types/api";

export const DEV_MOCK_HEADER = "x-pneumovision-dev-mock";
const KIB = 1024;
const MIB = 1024 * KIB;
// Plafonds de lecture cote client : PROVISOIRES, a aligner sur les limites approuvees.
const GET_BODY_LIMIT = 2 * MIB;
const EXAMPLES_BODY_LIMIT = 12 * MIB;
const PREDICT_BODY_LIMIT = 48 * MIB;

// ---------------------------------------------------------------------------
// Erreurs typees
// ---------------------------------------------------------------------------

export type ApiFailure =
  | { kind: "http"; status: number; code: PublicErrorCode; message: string; retryable: boolean; requestId: string }
  | { kind: "transport"; message: string }
  | { kind: "contract"; message: string }
  | { kind: "aborted" };

export class ApiError extends Error {
  readonly failure: ApiFailure;
  constructor(failure: ApiFailure) {
    super(failure.kind === "aborted" ? "aborted" : failure.kind === "http" ? failure.code : failure.message);
    this.failure = failure;
  }
}

class ContractError extends Error {}

export interface ApiResult<T> {
  data: T;
  status: number;
  requestId: string;
  devMock: boolean;
}

// ---------------------------------------------------------------------------
// Validateurs elementaires (cles exactes, types stricts, nullabilite explicite)
// ---------------------------------------------------------------------------

type Json = Record<string, unknown>;

function fail(path: string, message: string): never {
  throw new ContractError(`${path} : ${message}`);
}

export function exactObject(value: unknown, path: string, keys: readonly string[]): Json {
  if (typeof value !== "object" || value === null || Array.isArray(value)) fail(path, "objet attendu");
  const record = value as Json;
  const actual = Object.keys(record);
  for (const key of actual) if (!keys.includes(key)) fail(path, `champ inattendu « ${key} »`);
  for (const key of keys) if (!(key in record)) fail(path, `champ requis « ${key} » absent`);
  return record;
}

const str = (v: unknown, p: string): string => (typeof v === "string" && v.length > 0 ? v : fail(p, "chaîne non vide attendue"));
const bool = (v: unknown, p: string): boolean => (typeof v === "boolean" ? v : fail(p, "booléen attendu"));
function int(v: unknown, p: string, min = 0): number {
  if (typeof v !== "number" || !Number.isSafeInteger(v) || v < min) fail(p, `entier ≥ ${min} attendu`);
  return v;
}
function num(v: unknown, p: string, lo = -Infinity, hi = Infinity): number {
  if (typeof v !== "number" || !Number.isFinite(v) || v < lo || v > hi) fail(p, "nombre fini attendu");
  return v;
}
function lit<T extends string | number | boolean>(v: unknown, p: string, values: readonly T[]): T {
  if (!values.includes(v as T)) fail(p, `valeur hors énumération`);
  return v as T;
}
function nullable<T>(v: unknown, p: string, check: (v: unknown, p: string) => T): T | null {
  return v === null ? null : check(v, p);
}
function list<T>(v: unknown, p: string, check: (v: unknown, p: string) => T, max = 10_000): T[] {
  if (!Array.isArray(v) || v.length > max) fail(p, "liste bornée attendue");
  return v.map((item, i) => check(item, `${p}[${i}]`));
}
function hw(v: unknown, p: string): [number, number] {
  const values = list(v, p, (x, q) => int(x, q, 1), 2);
  if (values.length !== 2) fail(p, "[H, W] attendu");
  return [values[0]!, values[1]!];
}
function rect(v: unknown, p: string): [number, number, number, number] {
  const values = list(v, p, num, 4);
  if (values.length !== 4) fail(p, "rectangle [x0, y0, x1, y1] attendu");
  return values as [number, number, number, number];
}
function mat3(v: unknown, p: string) {
  const rows = list(v, p, (row, q) => {
    const r = list(row, q, num, 3);
    if (r.length !== 3) fail(q, "ligne de 3 nombres attendue");
    return r;
  }, 3);
  if (rows.length !== 3) fail(p, "matrice 3×3 attendue");
  if (rows[2]![0] !== 0 || rows[2]![1] !== 0 || rows[2]![2] !== 1) fail(p, "dernière ligne [0, 0, 1] attendue");
  return rows as GeometryWire["raw_to_canonical"];
}

const PROMOTION = ["limited_demo", "complete_mvp"] as const;
const PLANS = ["A", "B", "C"] as const;
const EXPERIMENTS = ["E1", "E2", "E3", "E4", "E5"] as const;
const B64_RE = /^[A-Za-z0-9+/]*={0,2}$/;

export function b64Length(byteLength: number): number {
  return 4 * Math.ceil(byteLength / 3);
}

// ---------------------------------------------------------------------------
// Base64, PNG, carte float32 LE et masque uint8 — decodage sans perte
// ---------------------------------------------------------------------------

/** Decoder un Base64 standard strict (padding, alphabet, longueur exacte). */
export function decodeBase64Strict(data: string, byteLength: number): Uint8Array<ArrayBuffer> {
  if (!Number.isSafeInteger(byteLength) || byteLength <= 0) throw new ContractError("byte_length invalide");
  if (data.length !== b64Length(byteLength) || !B64_RE.test(data)) throw new ContractError("Base64 non canonique");
  const binary = atob(data);
  if (binary.length !== byteLength) throw new ContractError("longueur décodée incohérente");
  const bytes = new Uint8Array(byteLength);
  for (let i = 0; i < byteLength; i += 1) bytes[i] = binary.charCodeAt(i);
  // Bits de remplissage nuls : re-encoder le dernier quantum et comparer.
  const tailStart = Math.floor((byteLength - 1) / 3) * 3;
  let tail = "";
  for (let i = tailStart; i < byteLength; i += 1) tail += String.fromCharCode(bytes[i]!);
  if (btoa(tail) !== data.slice(data.length - 4)) throw new ContractError("Base64 non canonique (bits de remplissage)");
  return bytes;
}

const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

/** Verifier signature et IHDR du PNG canonique : dimensions exactes, 8 bits, L ou RGB. */
export function verifyCanonicalPng(bytes: Uint8Array, image: CanonicalImage): void {
  if (bytes.length < 33 || PNG_SIGNATURE.some((b, i) => bytes[i] !== b)) throw new ContractError("signature PNG absente");
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const type = String.fromCharCode(bytes[12]!, bytes[13]!, bytes[14]!, bytes[15]!);
  if (type !== "IHDR") throw new ContractError("IHDR absent");
  const width = view.getUint32(16, false);
  const height = view.getUint32(20, false);
  const bitDepth = bytes[24];
  const colorType = bytes[25];
  if (height !== image.hw[0] || width !== image.hw[1]) throw new ContractError("dimensions PNG ≠ hw");
  if (bitDepth !== 8 || colorType !== (image.channels === 1 ? 0 : 2)) throw new ContractError("PNG : profondeur ou canaux inattendus");
}

/** Decoder carte (float32 petit-boutiste, ordre C) et masque (octets 0/1). */
export function decodeXai(heatmap: HeatmapPayload, mask: ValidMaskPayload, expected: [number, number]): DecodedXai {
  const [height, width] = expected;
  const n = height * width;
  if (!Number.isSafeInteger(n) || n <= 0) throw new ContractError("taille de carte invalide");
  if (heatmap.shape[0] !== height || heatmap.shape[1] !== width || mask.shape[0] !== height || mask.shape[1] !== width) {
    throw new ContractError("formes carte/masque ≠ image canonique");
  }
  if (heatmap.byte_length !== 4 * n || mask.byte_length !== n) throw new ContractError("byte_length incohérent");
  const heatBytes = decodeBase64Strict(heatmap.data_base64, heatmap.byte_length);
  const maskBytes = decodeBase64Strict(mask.data_base64, mask.byte_length);
  const view = new DataView(heatBytes.buffer, heatBytes.byteOffset, heatBytes.byteLength);
  const values = new Float32Array(n);
  let covered = 0;
  for (let i = 0; i < n; i += 1) {
    const value = view.getFloat32(4 * i, true); // petit-boutiste explicite, independant de l'hote
    const m = maskBytes[i]!;
    if (!Number.isFinite(value) || value < 0 || value > 1) throw new ContractError("carte hors [0, 1]");
    if (m !== 0 && m !== 1) throw new ContractError("masque : octet ≠ 0/1");
    if (m === 0 && value !== 0) throw new ContractError("carte non nulle hors couverture");
    covered += m;
    values[i] = value;
  }
  if (covered === 0) throw new ContractError("masque vide");
  return { height, width, heatmap: values, mask: maskBytes };
}

// ---------------------------------------------------------------------------
// Validation des six reponses
// ---------------------------------------------------------------------------

function base(record: Json, p: string) {
  str(record.request_id, `${p}.request_id`);
  lit(record.api_version, `${p}.api_version`, ["1.2"] as const);
}

export function validateHealth(value: unknown): HealthResponse {
  const r = exactObject(value, "health", ["request_id", "api_version", "service", "status"]);
  base(r, "health");
  lit(r.service, "health.service", ["pneumovision-api"] as const);
  lit(r.status, "health.status", ["ok"] as const);
  return r as unknown as HealthResponse;
}

export function validateReady(value: unknown, httpStatus: number): ReadyResponse {
  const r = exactObject(value, "ready", [
    "request_id", "api_version", "research_only", "status", "model_loaded", "release_verified",
    "prediction_available", "gradcam_available", "examples_available", "model_version",
    "promotion_level", "reason_code",
  ]);
  base(r, "ready");
  lit(r.research_only, "ready.research_only", [true] as const);
  const status = lit(r.status, "ready.status", ["ok", "not_ready"] as const);
  for (const key of ["model_loaded", "release_verified", "prediction_available", "gradcam_available", "examples_available"]) {
    bool(r[key], `ready.${key}`);
  }
  nullable(r.model_version, "ready.model_version", str);
  nullable(r.promotion_level, "ready.promotion_level", (v, p) => lit(v, p, PROMOTION));
  const reason = nullable(r.reason_code, "ready.reason_code", (v, p) =>
    lit(v, p, ["MODEL_UNAVAILABLE", "SERVICE_UNAVAILABLE", "POLICY_UNAVAILABLE", "CANONICAL_INTERFACE_PENDING", "EXAMPLES_UNAVAILABLE"] as const));
  if (status === "ok" && (httpStatus !== 200 || reason !== null || r.model_version === null || r.promotion_level === null)) {
    fail("ready", "état prêt incohérent");
  }
  if (status === "not_ready" && (httpStatus !== 503 || reason === null || r.prediction_available || r.gradcam_available)) {
    fail("ready", "état non prêt incohérent");
  }
  return r as unknown as ReadyResponse;
}

const MODEL_INFO_KEYS = [
  "request_id", "api_version", "research_only", "artifact_schema_version", "model_contract_version",
  "model_version", "architecture", "architecture_version", "training_stage", "task", "input_shape",
  "input_dtype", "output_dtype", "output_type", "num_classes", "class_order", "mapping_version",
  "preprocess_version", "scoring", "allowed_formats", "web_limits", "plan", "experiment_id",
  "promotion_level", "deferred_experiments", "limitations", "prediction_available", "gradcam_available",
  "admission_mode", "transport_limits", "warning",
] as const;

export function validateModelInfo(value: unknown): ModelInfoResponse {
  const r = exactObject(value, "model-info", MODEL_INFO_KEYS);
  base(r, "model-info");
  str(r.model_version, "model-info.model_version");
  if ((r.model_version as string).startsWith("toy-")) fail("model-info", "identité toy-* refusée");
  const k = int(r.num_classes, "model-info.num_classes", 1);
  const order = list(r.class_order, "model-info.class_order", str, 64);
  if (order.length !== k || new Set(order).size !== k) fail("model-info.class_order", "ordre de classes incohérent");
  lit(r.plan, "model-info.plan", PLANS);
  lit(r.promotion_level, "model-info.promotion_level", PROMOTION);
  list(r.deferred_experiments, "model-info.deferred_experiments", (v, p) => lit(v, p, EXPERIMENTS), 5);
  list(r.limitations, "model-info.limitations", str, 100);
  str(r.warning, "model-info.warning");
  return r as unknown as ModelInfoResponse;
}

export function validateExamples(value: unknown): ExamplesResponse {
  const r = exactObject(value, "examples", ["request_id", "api_version", "research_only", "status", "count", "items", "reason", "warnings"]);
  base(r, "examples");
  const status = lit(r.status, "examples.status", ["available", "not_available"] as const);
  const count = int(r.count, "examples.count");
  const items = list(r.items, "examples.items", (v, p) => {
    const it = exactObject(v, p, [
      "example_id", "title", "format", "media_type", "byte_length", "data_base64", "license_note",
      "redistribution_verified", "is_synthetic", "research_only",
    ]);
    str(it.example_id, `${p}.example_id`);
    str(it.title, `${p}.title`);
    const format = lit(it.format, `${p}.format`, ["png", "jpeg"] as const);
    lit(it.media_type, `${p}.media_type`, [format === "png" ? "image/png" : "image/jpeg"] as const);
    const length = int(it.byte_length, `${p}.byte_length`, 1);
    if (typeof it.data_base64 !== "string" || it.data_base64.length !== b64Length(length)) fail(p, "Base64 incohérent");
    str(it.license_note, `${p}.license_note`);
    lit(it.redistribution_verified, `${p}.redistribution_verified`, [true] as const);
    bool(it.is_synthetic, `${p}.is_synthetic`);
    return it;
  }, 64);
  if (count !== items.length) fail("examples", "count ≠ nombre d'éléments");
  const reason = nullable(r.reason, "examples.reason", str);
  if (status === "available" && (reason !== null || count === 0)) fail("examples", "disponibilité incohérente");
  if (status === "not_available" && (reason === null || count !== 0)) fail("examples", "absence incohérente");
  list(r.warnings, "examples.warnings", str, 20);
  return r as unknown as ExamplesResponse;
}

const METRIC_ENTRY_KEYS = [
  "split", "scope", "source", "scoring", "status", "evaluated_at", "n_examples", "n_patients",
  "confusion_matrix", "accuracy", "macro_f1", "roc_auc_ovr_macro", "per_class", "latency", "reason",
] as const;

export function validateMetrics(value: unknown): MetricsResponse {
  const r = exactObject(value, "metrics", [
    "request_id", "api_version", "research_only", "status", "promotion_level", "plan",
    "deferred_experiments", "metrics", "reason", "warnings",
  ]);
  base(r, "metrics");
  const status = lit(r.status, "metrics.status", ["available", "not_available"] as const);
  nullable(r.promotion_level, "metrics.promotion_level", (v, p) => lit(v, p, PROMOTION));
  nullable(r.plan, "metrics.plan", (v, p) => lit(v, p, PLANS));
  list(r.deferred_experiments, "metrics.deferred_experiments", (v, p) => lit(v, p, EXPERIMENTS), 5);
  const reason = nullable(r.reason, "metrics.reason", str);
  list(r.warnings, "metrics.warnings", str, 50);
  const metrics = nullable(r.metrics, "metrics.metrics", (v, p) => {
    const m = exactObject(v, p, [
      "artifact_schema_version", "model_version", "dataset_release_id", "mapping_version", "split_version",
      "preprocess_version", "class_order", "evaluation_protocol_ref", "evaluation_protocol_sha256", "entries",
      "calibration", "abstention", "limitations",
    ]);
    list(m.entries, `${p}.entries`, (e, q) => {
      const entry = exactObject(e, q, METRIC_ENTRY_KEYS);
      const st = lit(entry.status, `${q}.status`, ["measured", "not_evaluated", "deferred", "not_applicable", "withheld", "invalidated"] as const);
      if (st !== "measured") {
        for (const key of ["accuracy", "macro_f1", "roc_auc_ovr_macro", "n_examples", "confusion_matrix"]) {
          if (entry[key] !== null) fail(q, "valeur présente pour une entrée non mesurée");
        }
        str(entry.reason, `${q}.reason`);
      } else {
        for (const key of ["accuracy", "macro_f1", "roc_auc_ovr_macro"]) nullable(entry[key], `${q}.${key}`, (x, y) => num(x, y, 0, 1));
      }
      return entry;
    }, 200);
    return m;
  });
  if (status === "available" && (metrics === null || reason !== null)) fail("metrics", "disponibilité incohérente");
  if (status === "not_available" && reason === null) fail("metrics", "raison absente");
  return r as unknown as MetricsResponse;
}

function validateGeometry(value: unknown): GeometryWire {
  const g = exactObject(value, "geometry", [
    "raw_hw", "canonical_hw", "model_hw", "raw_to_canonical", "canonical_to_model", "model_valid_rect",
    "canonical_valid_rect", "operations", "interpolation", "align_corners",
  ]);
  hw(g.raw_hw, "geometry.raw_hw");
  const canonical = hw(g.canonical_hw, "geometry.canonical_hw");
  const model = hw(g.model_hw, "geometry.model_hw");
  if (model[0] !== 224 || model[1] !== 224) fail("geometry.model_hw", "[224, 224] attendu");
  mat3(g.raw_to_canonical, "geometry.raw_to_canonical");
  mat3(g.canonical_to_model, "geometry.canonical_to_model");
  const [x0, y0, x1, y1] = rect(g.canonical_valid_rect, "geometry.canonical_valid_rect");
  if (!(0 <= x0 && x0 < x1 && x1 <= canonical[1] && 0 <= y0 && y0 < y1 && y1 <= canonical[0])) {
    fail("geometry.canonical_valid_rect", "hors bornes");
  }
  rect(g.model_valid_rect, "geometry.model_valid_rect");
  list(g.operations, "geometry.operations", (v, p) => {
    const op = exactObject(v, p, ["kind", "input_hw", "output_hw", "matrix", "rect_xyxy"]);
    lit(op.kind, `${p}.kind`, ["orientation", "resize", "crop", "pad"] as const);
    hw(op.input_hw, `${p}.input_hw`);
    hw(op.output_hw, `${p}.output_hw`);
    mat3(op.matrix, `${p}.matrix`);
    nullable(op.rect_xyxy, `${p}.rect_xyxy`, rect);
    return op;
  }, 16);
  str(g.interpolation, "geometry.interpolation");
  bool(g.align_corners, "geometry.align_corners");
  return g as unknown as GeometryWire;
}

function validatePayload(value: unknown, p: string, kind: "heatmap" | "mask") {
  const keys = kind === "heatmap"
    ? ["encoding", "dtype", "byte_order", "order", "shape", "byte_length", "data_base64"]
    : ["encoding", "dtype", "logical_dtype", "order", "shape", "byte_length", "data_base64"];
  const o = exactObject(value, p, keys);
  lit(o.encoding, `${p}.encoding`, ["base64"] as const);
  lit(o.order, `${p}.order`, ["C"] as const);
  const shape = hw(o.shape, `${p}.shape`);
  const length = int(o.byte_length, `${p}.byte_length`, 1);
  if (kind === "heatmap") {
    lit(o.dtype, `${p}.dtype`, ["float32"] as const);
    lit(o.byte_order, `${p}.byte_order`, ["little"] as const);
    if (length !== 4 * shape[0] * shape[1]) fail(p, "byte_length ≠ 4·H·W");
  } else {
    lit(o.dtype, `${p}.dtype`, ["uint8"] as const);
    lit(o.logical_dtype, `${p}.logical_dtype`, ["bool"] as const);
    if (length !== shape[0] * shape[1]) fail(p, "byte_length ≠ H·W");
  }
  if (typeof o.data_base64 !== "string" || o.data_base64.length !== b64Length(length)) fail(p, "Base64 incohérent");
  return o;
}

function validateGradcam(value: unknown): GradCAMWire {
  const g = exactObject(value, "gradcam", ["status", "class_index", "class_label", "heatmap", "valid_mask", "error_code", "reason", "warning"]);
  const status = lit(g.status, "gradcam.status", ["ok", "unavailable", "not_requested", "not_applicable"] as const);
  nullable(g.class_index, "gradcam.class_index", int);
  nullable(g.class_label, "gradcam.class_label", str);
  nullable(g.heatmap, "gradcam.heatmap", (v, p) => validatePayload(v, p, "heatmap"));
  nullable(g.valid_mask, "gradcam.valid_mask", (v, p) => validatePayload(v, p, "mask"));
  const code = nullable(g.error_code, "gradcam.error_code", (v, p) =>
    lit(v, p, ["CAM_CONSTANT", "CAM_GRADIENT", "CAM_GEOMETRY", "CAM_FAILED", "RESOURCE_EXHAUSTED"] as const));
  const reason = nullable(g.reason, "gradcam.reason", (v, p) =>
    lit(v, p, ["IA_XAI_UNAVAILABLE", "RESPONSE_LIMIT", "XAI_RESOURCE_LIMIT", "CLIENT_DISABLED", "PREDICTION_ABSTAINED"] as const));
  str(g.warning, "gradcam.warning");
  const target = g.class_index !== null && g.class_label !== null;
  const noTarget = g.class_index === null && g.class_label === null;
  const payloads = g.heatmap !== null && g.valid_mask !== null;
  const none = g.heatmap === null && g.valid_mask === null;
  if (status === "ok" && !(target && payloads && code === null && reason === null)) fail("gradcam", "état ok incohérent");
  if (status === "unavailable" && !(target && none && reason !== null && reason !== "CLIENT_DISABLED" && reason !== "PREDICTION_ABSTAINED")) {
    fail("gradcam", "état indisponible incohérent");
  }
  if (status === "not_requested" && !(noTarget && none && code === null && reason === "CLIENT_DISABLED")) fail("gradcam", "not_requested incohérent");
  if (status === "not_applicable" && !(noTarget && none && code === null && reason === "PREDICTION_ABSTAINED")) fail("gradcam", "not_applicable incohérent");
  return g as unknown as GradCAMWire;
}

export function validatePredict(value: unknown): PredictResponse {
  const r = exactObject(value, "predict", [
    "request_id", "api_version", "research_only", "status", "prediction_status", "model_version",
    "mapping_version", "preprocess_version", "promotion_level", "plan", "deferred_experiments", "scores",
    "predicted_class", "predicted_index", "score_method", "abstention_reason", "warning",
    "coordinate_convention", "reference_frame", "geometry", "canonical_image", "gradcam",
  ]);
  base(r, "predict");
  lit(r.research_only, "predict.research_only", [true] as const);
  const status = lit(r.status, "predict.status", ["ok", "partial"] as const);
  const predictionStatus = lit(r.prediction_status, "predict.prediction_status", ["ok", "abstained"] as const);
  const version = str(r.model_version, "predict.model_version");
  str(r.mapping_version, "predict.mapping_version");
  str(r.preprocess_version, "predict.preprocess_version");
  const promotion = nullable(r.promotion_level, "predict.promotion_level", (v, p) => lit(v, p, PROMOTION));
  const plan = nullable(r.plan, "predict.plan", (v, p) => lit(v, p, PLANS));
  const isMock = version.startsWith("toy-");
  if (isMock !== (promotion === null) || isMock !== (plan === null)) fail("predict", "promotion incohérente avec l'identité");
  list(r.deferred_experiments, "predict.deferred_experiments", (v, p) => lit(v, p, EXPERIMENTS), 5);
  const scores = list(r.scores, "predict.scores", (v, p) => {
    const s = exactObject(v, p, ["class_index", "class_label", "score"]);
    return { index: int(s.class_index, `${p}.class_index`), label: str(s.class_label, `${p}.class_label`), score: num(s.score, `${p}.score`, 0, 1) };
  }, 64);
  if (scores.length === 0 || scores.some((s, i) => s.index !== i)) fail("predict.scores", "ordre des classes invalide");
  if (new Set(scores.map((s) => s.label)).size !== scores.length) fail("predict.scores", "labels dupliqués");
  const index = nullable(r.predicted_index, "predict.predicted_index", int);
  const label = nullable(r.predicted_class, "predict.predicted_class", str);
  const abstention = nullable(r.abstention_reason, "predict.abstention_reason", str);
  if (predictionStatus === "ok") {
    if (index === null || label === null || abstention !== null) fail("predict", "prédiction ok incohérente");
    const max = Math.max(...scores.map((s) => s.score));
    const first = scores.findIndex((s) => s.score === max);
    // Verification de l'indice fourni (premier maximum), jamais remplacement de la decision.
    if (index !== first || scores[index]!.label !== label) fail("predict", "classe prédite incohérente avec les scores");
  } else if (index !== null || label !== null || abstention === null) {
    fail("predict", "abstention incohérente");
  }
  lit(r.score_method, "predict.score_method", ["softmax", "temperature_softmax"] as const);
  str(r.warning, "predict.warning");
  lit(r.coordinate_convention, "predict.coordinate_convention", ["xy_pixel_edges"] as const);
  lit(r.reference_frame, "predict.reference_frame", ["canonical_display"] as const);
  const geometry = validateGeometry(r.geometry);
  const c = exactObject(r.canonical_image, "canonical_image", ["media_type", "encoding", "hw", "channels", "bit_depth", "byte_length", "data_base64"]);
  lit(c.media_type, "canonical_image.media_type", ["image/png"] as const);
  lit(c.encoding, "canonical_image.encoding", ["base64"] as const);
  const chw = hw(c.hw, "canonical_image.hw");
  lit(c.channels, "canonical_image.channels", [1, 3] as const);
  lit(c.bit_depth, "canonical_image.bit_depth", [8] as const);
  const clen = int(c.byte_length, "canonical_image.byte_length", 1);
  if (typeof c.data_base64 !== "string" || c.data_base64.length !== b64Length(clen)) fail("canonical_image", "Base64 incohérent");
  if (chw[0] !== geometry.canonical_hw[0] || chw[1] !== geometry.canonical_hw[1]) fail("predict", "image canonique ≠ géométrie");
  const cam = validateGradcam(r.gradcam);
  if (cam.status === "ok") {
    if (status !== "ok" || predictionStatus !== "ok" || cam.class_index !== index) fail("predict", "Grad-CAM ok incohérente");
    if (cam.heatmap!.shape[0] !== chw[0] || cam.heatmap!.shape[1] !== chw[1]) fail("predict", "carte ≠ image canonique");
  }
  if (cam.status === "unavailable" && (status !== "partial" || predictionStatus !== "ok" || cam.class_index !== index)) {
    fail("predict", "résultat partiel incohérent");
  }
  if ((cam.status === "not_requested" || cam.status === "not_applicable") && status !== "ok") fail("predict", "statut enveloppe incohérent");
  if (cam.status === "not_applicable" && predictionStatus !== "abstained") fail("predict", "not_applicable sans abstention");
  if (status === "partial" && cam.status !== "unavailable") fail("predict", "partial sans XAI indisponible");
  return r as unknown as PredictResponse;
}

function validateErrorBody(value: unknown): { code: PublicErrorCode; message: string; retryable: boolean; request_id: string } {
  const r = exactObject(value, "error", ["request_id", "api_version", "error"]);
  base(r, "error");
  const e = exactObject(r.error, "error.error", ["code", "message", "retryable"]);
  return {
    code: str(e.code, "error.code") as PublicErrorCode,
    message: str(e.message, "error.message"),
    retryable: bool(e.retryable, "error.retryable"),
    request_id: r.request_id as string,
  };
}

// ---------------------------------------------------------------------------
// Transport : lecture bornee et appel generique
// ---------------------------------------------------------------------------

async function readBounded(response: Response, limit: number): Promise<string> {
  const reader = response.body?.getReader();
  if (!reader) return "";
  const chunks: Uint8Array[] = [];
  let total = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    total += value.byteLength;
    if (total > limit) {
      await reader.cancel();
      throw new ApiError({ kind: "transport", message: "Réponse au-delà de la taille autorisée." });
    }
    chunks.push(value);
  }
  const all = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) {
    all.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return new TextDecoder("utf-8", { fatal: true }).decode(all);
}

async function call<T>(
  path: string,
  init: RequestInit,
  limit: number,
  validate: (body: unknown, status: number) => T,
  okStatuses: number[] = [200],
): Promise<ApiResult<T>> {
  let response: Response;
  try {
    response = await fetch(path, { ...init, headers: { Accept: "application/json" }, cache: "no-store", credentials: "same-origin" });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw new ApiError({ kind: "aborted" });
    throw new ApiError({ kind: "transport", message: "Service injoignable. Vérifier que l'API est démarrée." });
  }
  const devMock = response.headers.get(DEV_MOCK_HEADER) === "true";
  const contentType = response.headers.get("content-type") ?? "";
  let text: string;
  try {
    text = await readBounded(response, limit);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (error instanceof DOMException && error.name === "AbortError") throw new ApiError({ kind: "aborted" });
    throw new ApiError({ kind: "transport", message: "Lecture de la réponse interrompue." });
  }
  if (!contentType.startsWith("application/json")) {
    // Erreur de proxy (HTML, vide) : indisponibilite de transport, jamais un resultat.
    throw new ApiError({ kind: "transport", message: `Réponse non JSON (HTTP ${response.status}).` });
  }
  let body: unknown;
  try {
    body = JSON.parse(text);
  } catch {
    throw new ApiError({ kind: "contract", message: "JSON illisible." });
  }
  const headerId = response.headers.get("x-request-id") ?? "";
  try {
    if (!okStatuses.includes(response.status)) {
      const err = validateErrorBody(body);
      if (headerId && headerId !== err.request_id) fail("error", "X-Request-ID ≠ corps");
      throw new ApiError({ kind: "http", status: response.status, code: err.code, message: err.message, retryable: err.retryable, requestId: err.request_id });
    }
    const data = validate(body, response.status);
    const requestId = (data as { request_id: string }).request_id;
    if (headerId && headerId !== requestId) fail("réponse", "X-Request-ID ≠ corps");
    return { data, status: response.status, requestId, devMock };
  } catch (error) {
    if (error instanceof ApiError) throw error;
    const message = error instanceof Error ? error.message : "réponse non conforme";
    throw new ApiError({ kind: "contract", message: `Réponse non conforme au contrat (${message}).` });
  }
}

// ---------------------------------------------------------------------------
// Les six operations
// ---------------------------------------------------------------------------

export const api = {
  health: (signal?: AbortSignal) =>
    call("/health", { method: "GET", signal }, GET_BODY_LIMIT, validateHealth),
  ready: (signal?: AbortSignal) =>
    call("/ready", { method: "GET", signal }, GET_BODY_LIMIT, validateReady, [200, 503]),
  modelInfo: (signal?: AbortSignal) =>
    call("/api/v1/model-info", { method: "GET", signal }, GET_BODY_LIMIT, validateModelInfo),
  metrics: (signal?: AbortSignal) =>
    call("/api/v1/metrics", { method: "GET", signal }, GET_BODY_LIMIT, validateMetrics),
  examples: (signal?: AbortSignal) =>
    call("/api/v1/examples", { method: "GET", signal }, EXAMPLES_BODY_LIMIT, validateExamples),
  predict: (file: Blob, filename: string, includeGradcam: boolean, signal?: AbortSignal) => {
    const form = new FormData();
    form.append("file", file, filename);
    form.append("include_gradcam", includeGradcam ? "true" : "false");
    return call("/api/v1/predict", { method: "POST", body: form, signal }, PREDICT_BODY_LIMIT, validatePredict);
  },
};

/** Octets d'un exemple du catalogue -> File envoye tel quel (aucune recompression). */
export function exampleToFile(item: ExamplesResponse["items"][number]): File {
  const bytes = decodeBase64Strict(item.data_base64, item.byte_length);
  const extension = item.format === "png" ? "png" : "jpg";
  return new File([bytes], `${item.example_id}.${extension}`, { type: item.media_type });
}

export { ContractError };

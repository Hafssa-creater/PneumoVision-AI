// Tests des helpers de transport (G12 §13) : producteur reel (fixtures emises
// par l'API en mode stub, images synthetiques) et oracle independant.
import { describe, expect, it } from "vitest";
import {
  b64Length,
  decodeBase64Strict,
  decodeXai,
  validatePredict,
  validateReady,
  verifyCanonicalPng,
} from "../api/client";
import type { HeatmapPayload, ValidMaskPayload } from "../types/api";
import fixtures from "./fixtures/responses.json";

const clone = <T,>(value: T): T => JSON.parse(JSON.stringify(value)) as T;

function encode(bytes: Uint8Array): string {
  let binary = "";
  bytes.forEach((b) => (binary += String.fromCharCode(b)));
  return btoa(binary);
}

describe("Base64 strict", () => {
  it("decode les octets exacts", () => {
    const bytes = new Uint8Array([0, 1, 2, 250, 255]);
    expect(Array.from(decodeBase64Strict(encode(bytes), 5))).toEqual([0, 1, 2, 250, 255]);
  });

  it("refuse longueur, alphabet URL-safe, data URI et bits de remplissage non nuls", () => {
    expect(() => decodeBase64Strict("AAEC", 4)).toThrow();
    expect(() => decodeBase64Strict("-_8=", 2)).toThrow();
    expect(() => decodeBase64Strict("data:image/png;base64,AAEC", 3)).toThrow();
    expect(() => decodeBase64Strict("AB==", 1)).toThrow(); // "AA==" est la seule forme canonique
  });

  it("calcule 4·ceil(n/3)", () => {
    expect([1, 2, 3, 4, 6].map(b64Length)).toEqual([4, 4, 4, 8, 8]);
  });
});

describe("carte float32 petit-boutiste et masque", () => {
  const shape: [number, number] = [2, 3];
  const values = [0, 0.25, 0.5, 0.75, 1, 0.125];
  const raw = new Uint8Array(24);
  const view = new DataView(raw.buffer);
  values.forEach((v, i) => view.setFloat32(4 * i, v, true));
  const heatmap: HeatmapPayload = {
    encoding: "base64", dtype: "float32", byte_order: "little", order: "C", shape,
    byte_length: 24, data_base64: encode(raw),
  };
  const mask: ValidMaskPayload = {
    encoding: "base64", dtype: "uint8", logical_dtype: "bool", order: "C", shape,
    byte_length: 6, data_base64: encode(new Uint8Array([0, 1, 1, 1, 1, 1])),
  };

  it("restitue chaque valeur a sa position [i, j] (ordre C)", () => {
    const xai = decodeXai(heatmap, mask, shape);
    expect(Array.from(xai.heatmap)).toEqual(values);
    expect(xai.height).toBe(2);
    expect(xai.width).toBe(3);
  });

  it("refuse une carte non nulle hors couverture, un octet de masque != 0/1 ou une forme transposee", () => {
    const covered = { ...mask, data_base64: encode(new Uint8Array([1, 1, 1, 1, 1, 0])) };
    expect(() => decodeXai(heatmap, covered, shape)).toThrow();
    const badByte = { ...mask, data_base64: encode(new Uint8Array([0, 2, 1, 1, 1, 1])) };
    expect(() => decodeXai(heatmap, badByte, shape)).toThrow();
    expect(() => decodeXai(heatmap, mask, [3, 2])).toThrow();
  });
});

describe("reponses du contrat", () => {
  it("accepte la prediction ok et son PNG canonique", () => {
    const result = validatePredict(clone(fixtures.predict_ok));
    expect(result.gradcam.status).toBe("ok");
    const png = decodeBase64Strict(result.canonical_image.data_base64, result.canonical_image.byte_length);
    expect(() => verifyCanonicalPng(png, result.canonical_image)).not.toThrow();
    const xai = decodeXai(result.gradcam.heatmap!, result.gradcam.valid_mask!, result.canonical_image.hw);
    expect(xai.heatmap.length).toBe(30 * 50);
  });

  it("accepte les etats partial et not_requested", () => {
    expect(validatePredict(clone(fixtures.predict_partial)).gradcam.reason).toBe("IA_XAI_UNAVAILABLE");
    expect(validatePredict(clone(fixtures.predict_not_requested)).gradcam.status).toBe("not_requested");
  });

  it("refuse un champ inconnu, un indice predit incoherent ou une promotion sur un stub", () => {
    const extra = clone(fixtures.predict_ok) as Record<string, unknown>;
    extra.logits = [1, 2, 3];
    expect(() => validatePredict(extra)).toThrow();
    const wrong = clone(fixtures.predict_ok);
    wrong.predicted_index = (wrong.predicted_index! + 1) % wrong.scores.length;
    expect(() => validatePredict(wrong)).toThrow();
    const promoted = clone(fixtures.predict_ok) as Record<string, unknown>;
    promoted.promotion_level = "limited_demo";
    expect(() => validatePredict(promoted)).toThrow();
  });

  it("refuse une carte presente dans un resultat partiel", () => {
    const partial = clone(fixtures.predict_partial) as { gradcam: Record<string, unknown> };
    partial.gradcam.heatmap = (fixtures.predict_ok as { gradcam: { heatmap: unknown } }).gradcam.heatmap;
    expect(() => validatePredict(partial)).toThrow();
  });

  it("valide /ready 503 et refuse un etat pret incoherent", () => {
    expect(validateReady(clone(fixtures.ready_not_ready), 503).status).toBe("not_ready");
    expect(() => validateReady(clone(fixtures.ready_not_ready), 200)).toThrow();
  });
});

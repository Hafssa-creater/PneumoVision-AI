import { useCallback, useEffect, useRef, useState } from "react";
import {
  api,
  ApiError,
  decodeBase64Strict,
  decodeXai,
  exampleToFile,
  verifyCanonicalPng,
  type ApiFailure,
} from "../api/client";
import { Scores } from "../components/Scores";
import { Upload } from "../components/Upload";
import { Viewer } from "../components/Viewer";
import { Warning } from "../components/Warning";
import { CAM_REASONS, ERROR_HELP, READY_REASONS, dims } from "../lib/format";
import { useService } from "../state/service";
import type { DecodedXai, ExamplesResponse, PredictResponse } from "../types/api";

type Phase = "idle" | "processing" | "success" | "partial" | "abstention" | "error";

interface Outcome {
  result: PredictResponse;
  imageUrl: string;
  xai: DecodedXai | null;
  xaiMessage: string | null;
  versionChanged: boolean;
}

function failureText(failure: ApiFailure): { title: string; help: string } {
  switch (failure.kind) {
    case "http":
      return { title: failure.message, help: ERROR_HELP[failure.code] ?? "Réessayer plus tard." };
    case "contract":
      return { title: "Réponse rejetée par le contrôle du client.", help: failure.message };
    case "transport":
      return { title: "Service injoignable.", help: failure.message };
    default:
      return { title: "Analyse annulée.", help: "" };
  }
}

export function AnalyzePage() {
  const service = useService();
  const [file, setFile] = useState<File | null>(null);
  const [includeGradcam, setIncludeGradcam] = useState(true);
  const [phase, setPhase] = useState<Phase>("idle");
  const [outcome, setOutcome] = useState<Outcome | null>(null);
  const [failure, setFailure] = useState<ApiFailure | null>(null);
  const [examples, setExamples] = useState<ExamplesResponse | null>(null);
  const [thumbs, setThumbs] = useState<Record<string, string>>({});
  const controller = useRef<AbortController | null>(null);
  const sequence = useRef(0);

  const canAnalyze = service.ready?.status === "ok" || service.devMock;

  // Catalogue d'exemples autorises (octets exacts, convertis en File sans recompression).
  useEffect(() => {
    const abort = new AbortController();
    api.examples(abort.signal)
      .then((r) => {
        setExamples(r.data);
        service.markDevMock(r.devMock);
      })
      .catch(() => setExamples(null));
    return () => abort.abort();
  }, [service.markDevMock]);

  useEffect(() => {
    if (!examples || examples.status !== "available") return;
    const urls: Record<string, string> = {};
    for (const item of examples.items) {
      const blob = new Blob([decodeBase64Strict(item.data_base64, item.byte_length)], { type: item.media_type });
      urls[item.example_id] = URL.createObjectURL(blob);
    }
    setThumbs(urls);
    return () => Object.values(urls).forEach((url) => URL.revokeObjectURL(url));
  }, [examples]);

  // Liberer l'image canonique precedente des qu'elle est remplacee.
  useEffect(() => {
    const url = outcome?.imageUrl;
    return () => {
      if (url) URL.revokeObjectURL(url);
    };
  }, [outcome]);

  useEffect(() => () => controller.current?.abort(), []);

  const reset = useCallback(() => {
    controller.current?.abort();
    sequence.current += 1;
    setOutcome(null);
    setFailure(null);
    setPhase("idle");
  }, []);

  const chooseFile = (next: File | null) => {
    reset(); // un nouveau fichier invalide toute reponse en cours ou precedente
    setFile(next);
  };

  const analyze = async () => {
    if (!file) return;
    controller.current?.abort();
    const current = new AbortController();
    controller.current = current;
    const id = ++sequence.current;
    setPhase("processing");
    setFailure(null);
    setOutcome(null);
    try {
      const response = await api.predict(file, file.name, includeGradcam, current.signal);
      if (id !== sequence.current) return; // reponse perimee : ignoree
      service.markDevMock(response.devMock);
      const result = response.data;
      const png = decodeBase64Strict(result.canonical_image.data_base64, result.canonical_image.byte_length);
      verifyCanonicalPng(png, result.canonical_image);
      let xai: DecodedXai | null = null;
      let xaiMessage: string | null = result.gradcam.reason ? CAM_REASONS[result.gradcam.reason] ?? null : null;
      if (result.gradcam.status === "ok") {
        try {
          xai = decodeXai(result.gradcam.heatmap!, result.gradcam.valid_mask!, result.canonical_image.hw);
        } catch {
          // Incoherence de transport : pas d'overlay, le statut recu n'est pas modifie.
          xaiMessage = "Carte reçue incohérente : superposition désactivée par le client.";
        }
      }
      const snapshot = service.modelInfo;
      const versionChanged =
        snapshot !== null &&
        (snapshot.model_version !== result.model_version ||
          snapshot.mapping_version !== result.mapping_version ||
          snapshot.preprocess_version !== result.preprocess_version);
      if (versionChanged) service.refresh();
      setOutcome({
        result,
        imageUrl: URL.createObjectURL(new Blob([png], { type: "image/png" })),
        xai,
        xaiMessage,
        versionChanged,
      });
      setPhase(result.prediction_status === "abstained" ? "abstention" : result.status === "partial" ? "partial" : "success");
    } catch (error) {
      if (id !== sequence.current) return;
      const f: ApiFailure = error instanceof ApiError ? error.failure : { kind: "contract", message: String(error) };
      if (f.kind === "aborted") return;
      setFailure(f);
      setPhase("error");
    }
  };

  const result = outcome?.result ?? null;
  const notReadyReason = service.ready?.reason_code ? READY_REASONS[service.ready.reason_code] : null;

  return (
    <div className="mx-auto grid max-w-7xl gap-8 px-5 py-8 lg:grid-cols-[18rem_minmax(0,1fr)_19rem]">
      {/* Colonne gauche : choix de l'image et options */}
      <section aria-labelledby="choose-title" className="space-y-6">
        <h2 id="choose-title" className="text-lg font-semibold text-silver">Choisir une image</h2>
        <Upload file={file} onFile={chooseFile} disabled={phase === "processing"}
          maxBytes={service.modelInfo?.web_limits.max_bytes ?? null} />

        {examples?.status === "available" ? (
          <div className="space-y-2">
            <p className="text-sm text-silver-dim">Ou utiliser un exemple synthétique autorisé :</p>
            <ul className="grid grid-cols-3 gap-2">
              {examples.items.map((item) => (
                <li key={item.example_id}>
                  <button
                    type="button"
                    onClick={() => chooseFile(exampleToFile(item))}
                    disabled={phase === "processing"}
                    title={`${item.title}. ${item.license_note}`}
                    className="group block w-full overflow-hidden rounded-sm border border-edge hover:border-lumen disabled:opacity-50"
                  >
                    {thumbs[item.example_id] ? (
                      <img src={thumbs[item.example_id]} alt={item.title} className="aspect-square w-full object-cover" />
                    ) : null}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        ) : null}

        <label className="flex cursor-pointer items-start gap-3 text-sm">
          <input type="checkbox" checked={includeGradcam} onChange={(e) => setIncludeGradcam(e.target.checked)}
            disabled={phase === "processing"} className="mt-0.5 size-4 accent-lumen" />
          <span>
            <span className="text-silver">Calculer la carte Grad-CAM</span>
            <span className="block text-silver-dim">Seconde passe du modèle, sur la classe prédite.</span>
          </span>
        </label>

        <div className="space-y-2">
          {phase === "processing" ? (
            <button type="button" onClick={reset}
              className="w-full rounded-md border border-edge-strong px-4 py-2.5 font-semibold text-silver hover:border-silver-dim">
              Annuler l'analyse
            </button>
          ) : (
            <button type="button" onClick={analyze} disabled={!file || !canAnalyze}
              className="w-full rounded-md bg-lumen px-4 py-2.5 font-semibold text-film hover:bg-lumen/90 disabled:cursor-not-allowed disabled:bg-edge disabled:text-silver-dim">
              Analyser l'image
            </button>
          )}
          {!canAnalyze && service.ready ? (
            <p className="text-sm text-silver-dim">Analyse indisponible : {notReadyReason}</p>
          ) : null}
        </div>
      </section>

      {/* Colonne centrale : le negatoscope */}
      <section aria-label="Visualisation" aria-busy={phase === "processing"} className="min-w-0">
        {outcome && result ? (
          <Viewer imageUrl={outcome.imageUrl} hw={result.canonical_image.hw} xai={outcome.xai}
            xaiMessage={outcome.xaiMessage} />
        ) : (
          <div className="lightbox grid min-h-[28rem] place-items-center rounded-md p-8 text-center">
            {phase === "processing" ? (
              <p className="text-silver" role="status">
                <span className="mr-2 inline-block size-2 animate-pulse rounded-full bg-lumen align-middle" />
                Envoi et analyse en cours…
              </p>
            ) : phase === "error" && failure ? (
              <div className="max-w-md space-y-2" role="alert">
                <p className="font-semibold text-alert">{failureText(failure).title}</p>
                <p className="text-sm text-silver-dim">{failureText(failure).help}</p>
                {failure.kind === "http" ? (
                  <p className="text-xs text-silver-dim">Référence de requête : {failure.requestId}</p>
                ) : null}
              </div>
            ) : (
              <div className="max-w-sm space-y-2">
                <p className="text-silver">Aucune image analysée</p>
                <p className="text-sm text-silver-dim">
                  Après l'analyse, l'image canonique du moteur s'affiche ici, avec la carte Grad-CAM superposable.
                </p>
              </div>
            )}
          </div>
        )}
      </section>

      {/* Colonne droite : lecture du resultat */}
      <aside aria-label="Lecture du résultat" className="space-y-6">
        {result ? (
          <>
            {outcome?.versionChanged ? (
              <Warning tone="caution" title="Version du modèle modifiée">
                Les métadonnées ont été rechargées ; ce résultat reste attaché à sa propre version.
              </Warning>
            ) : null}
            <Scores result={result} />
            <div className="space-y-1 text-sm">
              <p className="text-silver-dim">Grad-CAM</p>
              <p className="text-silver">
                {result.gradcam.status === "ok"
                  ? `Carte calculée pour « ${result.gradcam.class_label} ».`
                  : CAM_REASONS[result.gradcam.reason ?? ""]}
              </p>
              {result.gradcam.error_code ? (
                <p className="text-xs text-silver-dim">Code moteur : {result.gradcam.error_code}</p>
              ) : null}
            </div>
            <Warning tone="caution">{result.warning}</Warning>
            <Warning>{result.gradcam.warning}</Warning>
            <details className="text-xs text-silver-dim">
              <summary className="cursor-pointer text-sm text-silver">Détails techniques</summary>
              <dl className="mt-2 grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 break-all">
                <dt>Requête</dt><dd className="tabular">{result.request_id}</dd>
                <dt>Modèle</dt><dd>{result.model_version}</dd>
                <dt>Mapping</dt><dd>{result.mapping_version}</dd>
                <dt>Prétraitement</dt><dd>{result.preprocess_version}</dd>
                <dt>Promotion</dt><dd>{result.promotion_level ?? "aucune (stub local)"}</dd>
                <dt>Source</dt><dd className="tabular">{dims(result.geometry.raw_hw)}</dd>
                <dt>Zone modèle</dt><dd className="tabular">{result.geometry.model_valid_rect.map((v) => v.toFixed(0)).join(", ")} dans 224 × 224</dd>
                <dt>Opérations</dt><dd>{result.geometry.operations.map((op) => op.kind).join(" puis ")}</dd>
              </dl>
            </details>
          </>
        ) : (
          <div className="space-y-4 text-sm text-silver-dim">
            <p className="text-silver">Lecture du résultat</p>
            <p>Les scores s'affichent dans l'ordre des catégories du modèle, sans tri ni arrondi caché.</p>
            <Warning tone="caution">
              Prototype de recherche uniquement : pas de diagnostic médical. N'utiliser que des images autorisées,
              jamais l'examen d'un patient.
            </Warning>
          </div>
        )}
      </aside>
    </div>
  );
}

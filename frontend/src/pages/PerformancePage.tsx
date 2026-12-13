import { useEffect, useState } from "react";
import { api, ApiError, type ApiFailure } from "../api/client";
import { Warning } from "../components/Warning";
import { percent } from "../lib/format";
import { useService } from "../state/service";
import type { MetricEntry, MetricsResponse } from "../types/api";

const SPLITS: Record<MetricEntry["split"], string> = {
  train: "Entraînement",
  val: "Validation",
  test_internal: "Test interne",
  test_external: "Test externe",
};
const STATUS: Record<MetricEntry["status"], string> = {
  measured: "mesuré",
  not_evaluated: "non évalué",
  deferred: "reporté",
  not_applicable: "non applicable",
  withheld: "non communicable",
  invalidated: "invalidé",
};

const value = (v: number | null) => (v === null ? "non défini" : percent(v));

/** Metriques lues dans metrics.json de la release servie, sans recalcul ni valeur inventee. */
export function PerformancePage() {
  const { markDevMock } = useService();
  const [metrics, setMetrics] = useState<MetricsResponse | null>(null);
  const [failure, setFailure] = useState<ApiFailure | null>(null);

  useEffect(() => {
    const abort = new AbortController();
    api.metrics(abort.signal)
      .then((r) => { setMetrics(r.data); markDevMock(r.devMock); })
      .catch((e: unknown) => {
        if (e instanceof ApiError && e.failure.kind !== "aborted") setFailure(e.failure);
      });
    return () => abort.abort();
  }, [markDevMock]);

  return (
    <div className="mx-auto max-w-4xl space-y-8 px-5 py-12">
      <header className="space-y-3">
        <h1 className="text-3xl font-semibold text-silver">Performances du modèle servi</h1>
        <p className="text-silver-dim">
          Cette page affiche uniquement les métriques de la release réellement servie, telles qu'elles figurent dans
          son fichier metrics.json. Elle ne recalcule rien et ne complète jamais une valeur absente.
        </p>
      </header>

      {failure ? (
        <Warning tone="caution" title="Métriques illisibles">
          {failure.kind === "http" ? failure.message : "Le service n'a pas pu fournir de métriques valides."}
        </Warning>
      ) : null}

      {metrics?.status === "not_available" ? (
        <div className="lightbox space-y-2 rounded-md p-8">
          <p className="font-semibold text-silver">Aucune métrique communicable</p>
          <p className="text-silver-dim">{metrics.reason}</p>
          <p className="text-sm text-silver-dim">
            Les résultats R02 restent privés tant que la release n'est pas approuvée et que leur diffusion n'est pas
            autorisée. Ils apparaîtront ici, avec leur protocole et leurs limites, après promotion.
          </p>
        </div>
      ) : null}

      {metrics?.status === "available" && metrics.metrics ? (
        <section className="space-y-4">
          <p className="text-sm text-silver-dim">
            Release {metrics.metrics.model_version}, plan {metrics.plan}, niveau {metrics.promotion_level}.
          </p>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-silver-dim">
                <tr className="border-b border-edge">
                  <th className="py-2 pr-4 font-normal">Ensemble</th>
                  <th className="py-2 pr-4 font-normal">Statut</th>
                  <th className="py-2 pr-4 font-normal">Exactitude</th>
                  <th className="py-2 pr-4 font-normal">Macro-F1</th>
                  <th className="py-2 pr-4 font-normal">ROC-AUC macro</th>
                  <th className="py-2 font-normal">Images</th>
                </tr>
              </thead>
              <tbody className="tabular">
                {metrics.metrics.entries.map((entry, index) => (
                  <tr key={index} className="border-b border-edge/60">
                    <td className="py-2 pr-4 text-silver">{SPLITS[entry.split]}{entry.source ? ` (${entry.source})` : ""}</td>
                    <td className="py-2 pr-4">{STATUS[entry.status]}</td>
                    <td className="py-2 pr-4">{entry.status === "measured" ? value(entry.accuracy) : entry.reason}</td>
                    <td className="py-2 pr-4">{entry.status === "measured" ? value(entry.macro_f1) : ""}</td>
                    <td className="py-2 pr-4">{entry.status === "measured" ? value(entry.roc_auc_ovr_macro) : ""}</td>
                    <td className="py-2">{entry.n_examples ?? ""}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <ul className="list-disc space-y-1 pl-5 text-sm text-silver-dim">
            {metrics.metrics.limitations.map((item) => <li key={item}>{item}</li>)}
          </ul>
        </section>
      ) : null}

      <Warning tone="caution">
        Des métriques de recherche ne valident aucun usage clinique, et un test interne élevé ne garantit pas la
        généralisation à d'autres hôpitaux ou appareils.
      </Warning>
    </div>
  );
}

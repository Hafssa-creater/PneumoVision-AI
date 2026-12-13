import type { PredictResponse } from "../types/api";
import { percent } from "../lib/format";

/** Scores dans l'ordre class_order recu (aucun tri, aucun recalcul). */
export function Scores({ result }: { result: PredictResponse }) {
  const abstained = result.prediction_status === "abstained";
  return (
    <section aria-labelledby="scores-title" className="space-y-4">
      <div>
        <h3 id="scores-title" className="text-sm text-silver-dim">
          {abstained ? "Résultat du modèle" : "Catégorie au score le plus élevé"}
        </h3>
        <p className="mt-1 text-xl font-semibold leading-snug text-silver">
          {abstained ? "Abstention du modèle" : result.predicted_class}
        </p>
        {abstained ? <p className="mt-1 text-sm text-silver-dim">{result.abstention_reason}</p> : null}
      </div>

      <ol className="space-y-3">
        {result.scores.map((item) => {
          const chosen = !abstained && item.class_index === result.predicted_index;
          return (
            <li key={item.class_index}>
              <div className="flex items-baseline justify-between gap-3 text-sm">
                <span className={chosen ? "font-semibold text-silver" : "text-silver-dim"}>{item.class_label}</span>
                <span className="tabular text-silver">{percent(item.score)}</span>
              </div>
              <div className="mt-1 h-1.5 rounded-full bg-edge" aria-hidden>
                <div
                  className={`h-full rounded-full ${chosen ? "bg-lumen" : "bg-silver-dim/50"}`}
                  style={{ width: `${item.score * 100}%` }}
                />
              </div>
            </li>
          );
        })}
      </ol>
      <p className="text-xs text-silver-dim">
        Méthode : {result.score_method === "softmax" ? "softmax brut, non calibré" : "softmax avec température"}.
        Un score n'est pas une probabilité clinique.
      </p>
    </section>
  );
}

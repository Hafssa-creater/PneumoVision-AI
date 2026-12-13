import { READY_REASONS } from "../lib/format";
import { useService } from "../state/service";

function Lamp({ on, label, detail }: { on: boolean | null; label: string; detail: string }) {
  const color = on === null ? "bg-edge-strong" : on ? "bg-lumen shadow-[0_0_10px] shadow-lumen/60" : "bg-caution";
  const state = on === null ? "vérification…" : on ? "disponible" : "indisponible";
  return (
    <li className="flex gap-3">
      <span aria-hidden className={`mt-1.5 size-2.5 shrink-0 rounded-full ${color}`} />
      <div>
        <p className="text-silver">
          {label} <span className="text-silver-dim">: {state}</span>
        </p>
        <p className="text-sm text-silver-dim">{detail}</p>
      </div>
    </li>
  );
}

const PATH = [
  ["Admission", "L'API vérifie le transport : un seul fichier PNG ou JPEG, type réel cohérent, taille bornée."],
  ["Préparation et scores", "Le moteur IA décode l'image, la ramène en 224 × 224 sans la déformer, puis calcule un score par catégorie."],
  ["Explication", "Une seconde passe Grad-CAM produit une carte projetée sur l'image canonique, hors zone de remplissage."],
  ["Lecture", "Le viewer superpose la carte pixel à pixel ; chaque échec partiel est affiché tel quel, sans carte de remplacement."],
] as const;

export function HomePage() {
  const { healthOk, ready, readyFailure, devMock } = useService();
  const modelDetail = ready
    ? ready.status === "ok"
      ? `Release ${ready.model_version} (${ready.promotion_level}).`
      : READY_REASONS[ready.reason_code ?? ""] ?? "Non prêt."
    : readyFailure
      ? "Disponibilité inconnue : le service ne répond pas."
      : "Lecture de /ready…";

  return (
    <div className="mx-auto max-w-7xl px-5">
      <section className="grid gap-12 py-14 lg:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)] lg:py-20">
        <div className="max-w-2xl">
          <h1 className="text-4xl font-semibold leading-[1.08] tracking-tight text-silver sm:text-6xl">
            De la radiographie à une carte d'explication
          </h1>
          <p className="mt-6 max-w-xl text-lg text-silver-dim">
            PneumoVision AI transmet une radiographie thoracique au moteur IA de l'équipe, affiche le score de chaque
            catégorie annotée et superpose la carte Grad-CAM sur l'image analysée. C'est un prototype de recherche :
            il ne pose aucun diagnostic.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-4">
            <a href="#/analyser"
              className="rounded-md bg-lumen px-5 py-3 font-semibold text-film hover:bg-lumen/90">
              Analyser une image
            </a>
            <a href="#/a-propos" className="px-2 py-3 text-silver-dim underline-offset-4 hover:text-silver hover:underline">
              Lire les limites du prototype
            </a>
          </div>
        </div>

        <div className="self-end border-l border-edge pl-6">
          <h2 className="text-sm text-silver-dim">État du service, lu à l'instant</h2>
          <ul className="mt-4 space-y-4">
            <Lamp on={healthOk} label="API HTTP" detail="Le processus répond sur /health." />
            <Lamp on={ready ? ready.status === "ok" : readyFailure ? false : null} label="Modèle servi" detail={modelDetail} />
            <Lamp on={ready ? ready.examples_available : null} label="Exemples autorisés"
              detail="Images synthétiques non médicales, envoyées octet pour octet." />
          </ul>
          {devMock ? (
            <p className="mt-5 text-sm text-caution">
              Le stub de développement est actif : l'analyse fonctionne avec des scores factices.
            </p>
          ) : null}
        </div>
      </section>

      <section aria-labelledby="path-title" className="border-t border-edge py-12">
        <h2 id="path-title" className="text-2xl font-semibold text-silver">Le trajet d'une image</h2>
        <ol className="mt-8 grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
          {PATH.map(([title, text], index) => (
            <li key={title} className="space-y-2">
              <p className="tabular text-3xl font-semibold text-lumen/80">{index + 1}</p>
              <p className="font-semibold text-silver">{title}</p>
              <p className="text-sm text-silver-dim">{text}</p>
            </li>
          ))}
        </ol>
      </section>
    </div>
  );
}

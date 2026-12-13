const ROUTES = [
  ["GET /health", "Le processus HTTP répond. Ne dit rien du modèle."],
  ["GET /ready", "Le modèle servi est-il réellement promu et utilisable ? 503 sinon, avec la raison."],
  ["GET /api/v1/model-info", "Identité, catégories et limites de la release servie."],
  ["GET /api/v1/metrics", "Métriques autorisées de cette release, sans recalcul."],
  ["GET /api/v1/examples", "Images synthétiques autorisées, octets exacts."],
  ["POST /api/v1/predict", "Une image, ses scores, l'image canonique et la carte Grad-CAM."],
] as const;

const NEVER = [
  "poser un diagnostic, trier des patients ou remplacer un radiologue ;",
  "recalculer un score, un softmax, un redimensionnement ou une carte dans le navigateur ;",
  "conserver les images envoyées, ni les écrire dans les journaux ;",
  "présenter le stub de développement comme un modèle prêt ;",
  "afficher une carte de remplacement quand Grad-CAM est indisponible.",
];

export function AboutPage() {
  return (
    <div className="mx-auto max-w-3xl space-y-12 px-5 py-12">
      <header className="space-y-3">
        <h1 className="text-3xl font-semibold text-silver">À propos du prototype</h1>
        <p className="text-silver-dim">
          Projet académique de l'ENSA Béni Mellal, cycle ingénieur IA &amp; Cybersécurité. Trois rôles se succèdent :
          les données (R01) préparent les radiographies annotées, le modèle (R02) apprend à les classer et produit
          Grad-CAM, l'application (R03) expose le moteur par une API et ce viewer.
        </p>
      </header>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold text-silver">Les six opérations de l'API</h2>
        <dl className="divide-y divide-edge border-y border-edge">
          {ROUTES.map(([route, text]) => (
            <div key={route} className="grid gap-1 py-3 sm:grid-cols-[14rem_1fr]">
              <dt className="text-silver">{route}</dt>
              <dd className="text-silver-dim">{text}</dd>
            </div>
          ))}
        </dl>
        <p className="text-sm text-silver-dim">
          Aucune autre route métier n'existe. Les erreurs suivent une enveloppe unique avec un identifiant de requête,
          et une analyse partielle garde la prédiction même si la carte manque.
        </p>
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold text-silver">Ce que le service ne fait jamais</h2>
        <ul className="list-disc space-y-1.5 pl-5 text-silver-dim">
          {NEVER.map((item) => <li key={item}>{item}</li>)}
        </ul>
      </section>

      <section className="space-y-3">
        <h2 className="text-xl font-semibold text-silver">Lire une carte Grad-CAM</h2>
        <p className="text-silver-dim">
          La carte montre les zones qui ont le plus contribué au score de la catégorie prédite, même quand la prédiction
          est fausse. Ce n'est ni une segmentation, ni la preuve d'une lésion. Les couleurs vont du violet (faible
          contribution relative) au jaune (forte contribution relative).
        </p>
      </section>
    </div>
  );
}

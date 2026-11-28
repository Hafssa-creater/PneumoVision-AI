# 08 — Programme d'apprentissage et de réalisation | v1.0 (proposition)
**Préparation uniquement — 28/11/2026.** Déclenchement des **14 jours de réalisation après étapes 10–11 et validation de C01/conditions de démarrage** ; ce programme ne signifie pas que les journées ont commencé. Responsables : M1 données, M2 IA + coordination, M3 application. Revue d'équipe quotidienne de 15 min et preuve de test en fin de journée.

## Hypothèses et maîtrise de charge
**Hypothèse adaptable : 3–4 h effectives/personne/jour** (~126–168 h-personnes maximum sur 14 jours, réunions incluses). P0 seulement en cas de disponibilité plus faible. Si disponibilité réelle <3 h/j/membre : arbitrage immédiat avant de promettre la recette, conservation du prototype reproductible mono-source et documentation des écarts. Budget **0 DH**, plafond **100 Go de stockage local au total**, pas d'hébergement payant. Réserver environ 15–25 Go de marge pour caches, images Docker et artefacts ; ajuster volumes **après mesure**, jamais supposer que 100 Go libres sont acquis. Pas de deuxième extraction intégrale inutile. Priorité à un sous-ensemble autorisé et dimensionné, avec manifestes séparés.

**P0 :** données réelles autorisées (si accès), pipeline minimal reproductible + labels audités, splits sans fuite identifiable, CNN baseline, DenseNet121 avec phase gelée et fine-tuning selon ressources, évaluation honnête, Grad-CAM indicatif, endpoint API et UI réelle avec exemples autorisés, tests sécurité, Docker local, README et soutenance. **P1 :** deuxième source et test externe (si accès/licences/compatibilité), calibration et abstention, DICOM UI enrichi, statistiques supplémentaires. **P2 :** détection/localisation supervisée, multilabel, MLOps avancé, PACS. Multisource et test externe sont des objectifs scientifiques **conditionnels** ; aucune conclusion de généralisation si impossibles.

## Plan A/B/C (arbitrage explicite, ne pas modifier les contrats silencieusement)
- **A (conditions OK)** : RSNA principal ; complément autorisé/compatible ; source hospitalière indépendante tenue hors sélection ; tester une seule fois après gel du modèle.
- **B (accès / annotations limités)** : RSNA seul, 3 classes uniquement si mapping confirmé ; entraînement et évaluation interne sans revendication multisource ; validation externe reportée.
- **C (GPU/accès/storage bloqués)** : échantillon réel licite minimal si possible, CNN/DenseNet à effort réduit ou démonstrateur d'intégration avec artefact explicitement fictif ; pas de métriques présentées comme modèle réel ; tracer la réduction P0 et critère non satisfait. Si aucun fichier réel autorisé, **ne pas déclarer MVP scientifique validé**.

## Calendrier de 14 jours (tâches parallèles, preuves et dépendances)
| Jour | M1 — Data | M2 — IA & coordination | M3 — Full Stack | Sortie / validation du soir |
|---|---|---|---|---|
| J1 | Contrôler accès/licences, sources et capacité ; audit C01 | Revoir les 3 contrats, label mapping, forme tenseur ; mini-question 3 classes | Définir mock **contractuel** et parcours UX ; dessiner schémas | **Jalon K1 :** contrats exacts relus, droits/risques consignés ; sans validation C01 pas d'entraînement |
| J2 | Mini-manifeste avec données réelles autorisées si accès ; champs qualité | Exercice entrée `[B,C,H,W]`, logits `[B,K]`, test sur données synthétiques non médicales | UI import/états et client mock | Contrat de schéma et exemples synthétiques conformes ; preuve d'accès ou blocage A→B/C |
| J3 | Ingestion/lecture pixels, filtres AP/PA, contrôle duplicats | `Dataset/DataLoader` et tests dimensions sans entraînement réel prématuré | API squelette upload/erreurs, tests faux fichiers | Tests de lecture/shape, upload négatif ; aucun patient en dépôt |
| J4 | Mapping annoté et cas incertains, split patient/source ; figer règles | Baseline CNN sur train approuvé si labels valides | UI preview + affichage mock marqué | **K2 :** manifeste validé, audit leakage ; baseline possible uniquement après K2 |
| J5 | Gold V0.2, Dataset Card, stats par classe | CNN baseline E1, métriques *validation* + sauvegarde config | Mock contrat : scores, version, erreurs, message non clinique | Train/val distincts ; pas de test final utilisé pour ajuster |
| J6 | Revue de conformité et stockage ; source 2 éventuelle | DenseNet gelé E2, exercice `requires_grad` + tête | Endpoint modèle simulé, `TestClient`, upload limits | **K3 :** mock UI↔API + tests ; état dataset et licences consignés |
| J7 | Fixer jeu de données et éventuel test externe isolé | Fine-tuning E3 si ressources, checkpoint sélectionné sur validation | Brancher premier checkpoint en environnement local si interface compatible | Première intégration sans dépendance P1 ; fallback baseline explicite |
| J8 | Audit final split, contrôles doublons intersource si A | Validation E1/E2/E3, confusion/F1 macro, analyse erreurs | Tests interface → API → moteur ; loader sécurisé | **K4 :** prédiction réelle si possible, compatibilité preprocessing/version documentée |
| J9 | Gardien de provenance, vérifier source externe intacte | Comparaison train/val, sélectionner et geler modèle ; E4 si A et temps | Affichage résultat, carte placeholder distincte de vraie heatmap | Décision de gel signée ; aucune optimisation sur test externe |
| J10 | Fournir statistiques et dataset card finale | Évaluation finale interne ; test externe unique si prêt et admissible | Exposer métriques réelles/sources et erreurs | **K5 :** `metrics.json` traçable ; statut « non évalué » si test absent |
| J11 | Vérifier exemples autorisés pour la démo | Grad-CAM même modèle/image ; contrôle alignement | Superposition, contrôle opacité, états erreur | Preuve de correspondance image ↔ heatmap, sans prétention de localisation |
| J12 | Contrôle sécurité/provenance des artefacts | Tests inférence CPU, versions et reproductibilité | Docker Compose local, tests E2E/erreurs | **K6 :** stack locale, mock retiré du flux réel, tests et latence mesurée (non présumée) |
| J13 | Texte données et limites | Rapport scientifique, tableaux, figures *réels* | README de lancement, captures *réelles*, slides | Recette croisée, corrections bloquantes, répétition courte |
| J14 | Audit final licences, splits, Dataset Card | Conclusion proportionnée aux preuves, validation technique | Démo locale de secours, slides, archivage des preuves | **K7 :** démonstration reproductible, rapport, limites, STATUS et décision Go/No-Go |

**Apprendre juste avant d'utiliser :** R01–R03 J1–3 ; R04 J3 ; R05–R06 J5–7 ; R07 J8–10 ; R08 J10–11 ; R09 J3–6 ; R10–R11 J3–5 ; R12 J11–12. Toutes ces durées sont **incluses** dans les créneaux 3–4 h et non ajoutées au travail.

## Dépendances et chemin critique
`C01 + droits/ressources + contrats validés → audit labels & données → split fiable → baseline/DenseNet → sélection validation & gel → export inférence → API réelle → UI/Grad-CAM → tests Docker → démonstration`. Frontend et mock démarrent parallèlement ; Grad-CAM dépend d'un modèle valide ; l'évaluation externe, si disponible, vient **après** gel sans retour d'optimisation. L'intégration commence J6, et J12–14 sont protégés pour recette, documentation et soutenance.

## Tests minimaux et seuils de décision (pas de métriques de performance inventées)
- **Data :** labels légitimes, formats/corruptions, projection, doublons, patient disjoint, séparation source externe, compte d'images et provenance ; absence d'identifiant patient = risque explicitement documenté.
- **IA :** shapes, mapping de classes, apprentissage train seulement, métriques sur validation, contrôle checkpoint/preprocessing, reproductibilité et erreurs ; comparer expériences sur mêmes partitions. Ne pas définir d'accuracy clinique « satisfaisante » arbitraire.
- **API/UI :** fichier valide/invalide/surdimensionné, absence de modèle, erreurs typées et affichées, pas de logs sensibles, test de non-persistance, banner non clinique, heatmap même image/version, fermeture de mock.
- **Go J14 :** critères P0 prouvés par chemins/commandes/logs et exemples autorisés ; sinon **No-Go scientifique** ou démonstrateur technique clairement qualifié.

## Gestion des blocages, sans surcharge
J1–2 droits indisponibles → B (RSNA licite) ou C ; J3–4 labels incompatibles → mapping RSNA seul, exclusion cas ambigus ; J5–8 GPU/temps limité → sous-ensemble, moins d'epochs, modèle sauvegardé, fine-tuning conditionnel et lacune documentée ; J9–11 intégration rompue → vérifier contrats avant changer code, ne pas inventer de prédiction ; J12 hébergement limité → Docker local, démo vidéo/captures réellement obtenues seulement. Chaque changement de périmètre est une **proposition de décision** à consigner dans DECISIONS.md avec impact sur contrats, calendrier et critères d'acceptation, sans modifier les décisions déjà validées.

## Gouvernance / compréhension de M2
15 min debout en début de séance : faits, preuves, blocages ; 20 min de revue croisée J2, J5, J8, J11 pour expliquer respectivement ingestion, réseaux et dimensions, validation, API ; 15 min à la fin pour `STATUS.md` et liens PR. Répartition des rôles stable ; aucun code rédigé par la coordinatrice à la place de M1/M3 sans accord.

**Critères d'acceptation du planning :** 14 jours, 3 responsabilités, dépendances, tests, livrables par jour, revues, trois plans, 0 DH, 100 Go, P0/P1/P2 ; charges et risques explicites. Les jours restent des objectifs, non des réalisations attestées.

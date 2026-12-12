# Registre des décisions
Les lignes historiques D01–D10 ci-dessous sont conservées telles qu'importées (copie potentiellement antérieure aux validations). Leurs anciens états décrivent **l'historique de cette copie**, pas l'état actuel des validations. Historique Git non disponible : fusionner prudemment avec la version du dépôt si différente.
| ID | Décision | État |
|---|---|---|
| D01 | PneumoVision AI, prototype de recherche CXR | Retenu en discussion |
| D02 | MVP 14 jours, équipe de 3, extensions après livraison | Retenu en discussion |
| D03 | RSNA principal, VinDr/CheXpert candidats, test externe indépendant | Accès et compatibilité à vérifier |
| D04 | Trois classes radiologiques provisoires | À valider après audit des labels |
| D05 | Bronze/Silver/Gold léger, manifestes et provenance | Retenu en discussion |
| D06 | CNN + DenseNet121 + fine-tuning + Grad-CAM | Retenu en discussion |
| D07 | React/TypeScript/Vite/Tailwind + FastAPI + Docker | Retenu en discussion |
| D08 | DVC, MLflow, Cornerstone3D facultatifs | Retenu en discussion |
| D09 | Data / AI / Full Stack, livraisons progressives et mocks | Retenu en discussion |
| D10 | Pas de données privées ni diffusion non autorisée ; non clinique | Contrainte |

Pour toute modification : ID, date, motif, alternatives, impact sur contrats et planning, validation équipe.


## Journal de validation — 27 novembre 2026

- **Étape 1 :** Conception fonctionnelle V1.1 finale validée par déclaration explicite de la responsable. Le fichier Git final exact n'est pas disponible dans les pièces inspectées.
- **Étape 2 :** Architecture technique V1.1 finale validée par déclaration explicite de la responsable ; décisions A02-01 à A02-07 approuvées.
- **Précisions ratifiées :** architecture monolithe modulaire ; séparation offline de Data/entraînement/évaluation ; objectif multisource avec source indépendante réservée ; repli mono-source ; déploiement en ligne objectif principal conditionnel et Docker local en secours ; budget local cible **100 Go provisoire** ; Silver/Gold majoritairement logiques sans duplication systématique ; optimisation des ressources ; PNG/JPEG P0, zoom simple P0, DICOM interface P1, réglages avancés P1 ; ingestion DICOM par Data Engineering maintenue.
- **Portée de la validation :** validation d'architecture, **pas** preuve d'accès, de labels compatibles, de performance, de faisabilité matérielle ou de conformité de l'hébergement.

### Décisions A02 ratifiées (ne pas réutiliser leurs identifiants)

| ID | Décision | Statut | Date et source |
|---|---|---|---|
| A02-01 | Monolithe modulaire API/inférence ; Data, entraînement et évaluation hors ligne | Validée | 2026-11-27, validation explicite étape 2 |
| A02-02 | Runtime minimal : frontend statique/proxy + FastAPI/PyTorch ; API d'inférence synchrone bornée ; sans queue ni DB MVP | Validée | 2026-11-27, validation explicite étape 2 |
| A02-03 | Artefact IA immuable et contrôlé : poids, configuration, prétraitement, métriques réelles, provenance et hashes | Validée | 2026-11-27, validation explicite étape 2 |
| A02-04 | Mise en ligne prioritaire **conditionnelle** (droits, sûreté, capacités) ; Docker local reproductible en secours obligatoire | Validée | 2026-11-27, validation explicite étape 2 |
| A02-05 | Test externe indépendant gelé et exclu de toute sélection/optimisation | Validée | 2026-11-27, validation explicite étape 2 |
| A02-06 | Mocks explicitement signalés, interdits en release ; mesures publiées seulement si réellement obtenues | Validée | 2026-11-27, validation explicite étape 2 |
| A02-07 | Contrats provisoires Data/IA/API ; schémas définitifs validés aux étapes prévues | Validée | 2026-11-27, validation explicite étape 2 |

### État consolidé des décisions historiques (sans altérer les lignes d'origine)

| IDs | État courant confirmé | Réserve |
|---|---|---|
| D01–D02 | Cadrage et périmètre approuvés dans la conception | Réalisation non commencée |
| D03 | Objectif multisource et source indépendante approuvés | Accès, licences, harmonisation et choix final des sources non validés |
| D04 | Hypothèse des trois classes conservée | **Mapping non validé** avant audit des annotations |
| D05–D07 | Orientations de conception/technologies conservées | Exécutions et versions exactes non vérifiées |
| D08 | Outils avancés facultatifs, inchangés | Extensions possibles seulement |
| D09 | Répartition des responsabilités et mocks conservés | Attribution effective des personnes à confirmer |
| D10 | Contrainte de confidentialité et usage non clinique maintenue | Respect à vérifier tout au long du projet |

**Règle d'historique :** ce fichier est construit à partir de la copie fournie et des validations explicites. Si un `DECISIONS.md` Git plus récent contient d'autres entrées ou événements, **ne pas l'écraser** : réaliser une fusion de ses ajouts avec les entrées ci-dessus.

## Journal de validation — étapes 3 et 4 (27 novembre 2026)

Les étapes 3 et 4 V1.1 finales sont validées explicitement par la responsable sur le plan documentaire. Les gates d'accès, de droits, de qualité scientifique et de compatibilité technique restent à lever. L'accord individuel des autres membres n'est pas attesté. Les entrées D01–D10 et A02-01 à A02-07 ci-dessus sont conservées sans modification.

### Étape 3 — Orientations P3 validées documentairement

Source : `docs/preparation/03_catalogue_datasets.md` V1.1 finale, section 6. Date : 2026-11-27 pour chaque ligne. Identifiants et libellés repris sans réattribution.

| ID | Décision | État / réserve |
|---|---|---|
| P3-1 | RSNA principal/ CheXpert candidat d'apprentissage | Validée documentairement ; accès et compatibilité à vérifier |
| P3-2 | VinDr intégralement hors développement (test officiel consensus réservé) | Validée documentairement ; indépendance, droits et labels à vérifier |
| P3-3 | PadChest externe de remplacement si accès et volume autorisés | Validée documentairement ; admissibilité conditionnelle |
| P3-4 | `unknown` juridique = interdit pour diffusion | Validée ; droits à documenter par source et version |
| P3-5 | sélection sous budget sur tailles réelles, sans duplication | Validée documentairement ; aucune mesure réelle |
| P3-6 | mapping non verrouillé, repli RSNA si incompatible | Validée documentairement ; audit des annotations indispensable |

#### Ordre des plans validé (catalogue §5)

| Plan | Développement | Évaluation | Conclusion autorisée |
|---|---|---|---|
| A (prioritaire) | RSNA + CheXpert ou complément compatible approuvé | Test interne + source externe réservée (VinDr de préférence) | Comparaison mono/multisource à protocole comparable, si réellement mesurée |
| B | RSNA seul | Test interne + source externe indépendante compatible | Transfert externe du modèle mono-source seulement ; E4 reportée |
| C | RSNA seul | Test interne RSNA groupé | Performance interne uniquement ; E4/E5 reportées |

A vers B si complément indisponible, incompatible ou trop coûteux en ressources mais externe admissible ; A/B vers C uniquement si aucune source externe admissible à temps. C vers arrêt expérimental si RSNA non admissible (mock technique synthétique uniquement). Aucun plan actuellement Go pour exécution. NIH n'est pas externe à RSNA. Aucun réglage ni sélection sur le test externe ; bascule après gel soumise à nouvelle version et nouveau test vierge si nécessaire. Les seuils numériques, quotas, mapping et plan opérationnel restent à ratifier avant exécution. Les démarches administratives préliminaires sont autorisées sans acquisition ni installation.

### Étape 4 — Décisions T04 ratifiées

Source : `docs/preparation/04_solutions_techniques.md` V1.1 finale, §13. Date : 2026-11-27. Toutes les lignes sont validées documentairement sous réserve des vérifications techniques prévues ; les versions sont des références proposées, pas des environnements testés.

| ID ratifié | Décision | Condition et motif |
|---|---|---|
| **T04-01** | Python **3.12** comme référence commune ; Node **24 LTS** frontend | Compatibilité wheels et plugins ; stabilité avant nouveauté |
| **T04-02** | Couple principal 2.14/0.29 ; secours CPU sur la même paire, puis 2.13/0.28 si incompatibilité de version démontrée ; figer après résolution et revue sécurité | Vérification Windows/Linux/CUDA, correctifs de sécurité |
| **T04-03** | Data minimal Python/NumPy/Pandas/PyArrow/pydicom/Pillow + codecs ciblés ; OpenCV si justifié | Budget et déterminisme des pixels |
| **T04-04** | Dataset logique sous Parquet + fichiers originaux uniques, SHA-256, cache contrôlé ; pas de DVC au MVP | Application de D05/A02, 100 Go |
| **T04-05** | PyTorch/CNN/DenseNet/Grad-CAM avec CE seulement si labels exclusifs ; scikit-learn pour évaluation ; artefacts immuables | Aucun label ni score figé avant audit |
| **T04-06** | FastAPI/Pydantic v2/Uvicorn process initial unique, upload contrôlé, React/Vite/TS/Tailwind + viewer léger | Conforme architecture, CPU/mémoire à mesurer ; Cornerstone3D différé |
| **T04-07** | pytest/Vitest/CI sans données privées, Docker Compose `web`+`api` local et hébergement conditionnel | Sécurité, coût et droit sur poids préalables |
| **T04-08** | Priorité calcul : GPU local admissible, puis Colab/Kaggle **si autorisé**, sinon CPU et réduction raisonnée en respectant A → B → C ; budget cible zéro, aucune dépense sans accord | Quotas/Droits non garantis |

#### Alternatives et impacts sur contrats / planning

| Décisions | Alternatives / repli | Impact |
|---|---|---|
| P3-1 à P3-6 | Plans A/B/C, PadChest conditionnel ; cible alternative uniquement sur avenant | Data schema, mapping, E4/E5 et Dataset Card ; gates avant gel |
| T04-01–02 | Python 3.11 si nécessaire, Node 22 LTS, paire CPU ou paire de secours documentée | Lockfiles et environnement à vérifier à l'étape 10 ; compatibilité des artefacts |
| T04-03–04 | Codecs selon syntaxe réelle ; OpenCV seulement si justifié ; cache borné ; DVC différé | Pipeline Data, manifeste et empreinte locale |
| T04-05 | CNN léger, transfert puis fine-tuning ; changement de cible sur avenant | Model contract, évaluation et reproductibilité |
| T04-06 | Viewer léger ; Cornerstone3D différé | API contract, tests uploads et mémoire, intégration M2/M3 |
| T04-07–08 | Docker local, VM académique ou cloud conditionnel ; CPU et réduction raisonnée | Recette, budget, planning et droits ; pas de publication non autorisée |

### Contraintes consolidées après étape 4

- Budget financier cible **0 DH**, aucune dépense sans accord ; gratuité cloud non garantie.
- Budget stockage cible **100 Go** : Bronze/archives 65, manifestes 3, cache 7, checkpoints/sorties 7, Python 8, Docker 7, réserve 3 Go. Alertes 80/90/100 Go ; mesures futures, pas de duplication systématique.
- Optimisation CPU/RAM/GPU, prétraitement à la demande, environnements partagés logiquement Windows/Colab/Kaggle/Docker sans duplication inutile ; cloud uniquement si droits et quotas établis.
- Artefacts de livraison : `model.pth`, `model_config.json`, `preprocess.json`, `metrics.json`, `provenance.json`, `checksums.sha256`.
- Endpoints provisoires de référence : `GET /health`, `GET /ready`, `GET /api/v1/model-info`, `POST /api/v1/predict`, `GET /api/v1/metrics`, `GET /api/v1/examples`. Contrats définitifs à formaliser ultérieurement conformément à A02-07.
- Mise en ligne prioritaire conditionnelle ; Docker local obligatoire ; pas de base de données, queue ou microservices inutiles au MVP. Recherche uniquement, aucun diagnostic.

### Synchronisation et suite

La présente consolidation reprend les registres fournis jusqu'à l'étape 2 et les décisions des documents V1.1 étapes 3 et 4. Elle ne modifie pas les documents de conception. Réimporter la conception fonctionnelle Git V1.1 exacte (ancienne copie encore présente dans ChatGPT) ; comparer les versions Git architecture/datasets/solutions avec leurs références validées. Les priorités F01/F02 anciennes restent à réconcilier par avenant si nécessaire. Aucun test ni installation réalisé. Étape 5 uniquement sur instruction explicite dans une nouvelle discussion.


## Journal de validation — étape 5 (27 novembre 2026)

La responsable valide explicitement `docs/preparation/05_structure_repository.md` V1.1, le monorepository, son arborescence et les choix organisationnels ci-dessous. Les 31 décisions antérieures sont conservées intégralement. Les identifiants S05 sont nouveaux, attribués pour la traçabilité de cette validation, sans réattribution. Statut de chaque ligne : validée documentairement le 27/11/2026 ; accord individuel des autres membres non attesté.

| ID | Décision | Justification / alternative | Impact / responsable |
|---|---|---|---|
| S05-01 | Monorepository et arborescence modulaire V1.1 ; package commun, scripts fins, notebooks pédagogiques | Évite synchronisation inter-dépôts et duplication du moteur ; alternative dépôts séparés écartée pour le MVP | Tous ; chemins et interfaces des guides |
| S05-02 | pyproject.toml pour packaging src et configuration pytest, sans second catalogue de dépendances | Imports reproductibles ; alternative PYTHONPATH manuel moins robuste | M2/M3 ; environnement étape 10 |
| S05-03 | Séparation training et evaluation hors ligne dans src/pneumovision/ | Protège le test final de la sélection ; alternative module unique écartée | M2/M1 ; model/data contracts, E1–E5 |
| S05-04 | requirements/core.in, research.in, serve.in, constraints.in et locks par combinaison OS/profil réellement utilisée ; CPU obligatoire, CUDA conditionnel | Réduit duplication et divergence ; pas de venv par notebook ni de locks incompatibles | M2/M3/M1 ; résolution et vérification étape 10, 8 Go Python |
| S05-05 | Deux .dockerignore : racine pour API, frontend pour web | Filtrage des deux contextes sans recopier src ; alternative contexte backend autonome écartée | M3 ; recette Docker, 7 Go et confidentialité |
| S05-06 | Registres canoniques docs/management/DECISIONS.md et STATUS.md ; PROJECT_INSTRUCTIONS.md et PROMPTS.md à la racine, docs/references/ pour références | Évite copies concurrentes ; migration Git revue, historique conservé | Tous ; mettre à jour liens et réimporter copies |
| S05-07 | Rédaction intégrale des trois contrats pendant étape 6, validation documentaire commune avant clôture ; contrôle étape 10, audit 11, confirmation J1 | Intégration parallèle et réduction des divergences ; ne pas figer les labels avant audit | M1 Data, M2 IA, M3 API ; dépendances et planning |

**Total : 38 décisions (31 historiques + 7 nouvelles).** Les conditions scientifiques, juridiques et techniques précédentes restent inchangées. Les ports 8080/8000 restent indicatifs ; les locks ne sont pas résolus ; le choix final des labels, du plan A/B/C et de l’hébergeur reste conditionnel. La V1.1 de conception fonctionnelle reçue confirme F01/F02/F11/F12 : la divergence historique est résolue dans les copies disponibles. Le commit Git courant n’a pas été inspecté. Les mentions anciennes de synchronisation et de prochaine action ci-dessus sont historiques ; la section présente prévaut.

Chemins canoniques désormais approuvés : `docs/management/DECISIONS.md`, `docs/management/STATUS.md`. Migration effective et mise à jour des liens à effectuer par l’équipe après comparaison, sans écrasement. Étape 6 non commencée ; lancement dans une nouvelle discussion sur instruction explicite.


## Journal de validation — étape 6, index V1.1 (27 novembre 2026)

La porteuse du projet a validé définitivement `docs/preparation/06_index_guides.md` V1.1 et autorisé la rédaction de G01. Cette validation est documentaire et organisationnelle ; elle ne crée pas de nouvel identifiant de décision technique. Les 38 décisions existantes (D01–D10, A02-01–A02-07, P3-1–P3-6, T04-01–T04-08, S05-01–S05-07) sont intégralement conservées.

### Précisions d'application de décisions existantes

| Référence | Application dans l'index approuvé |
|---|---|
| S05-01, S05-07 | 15 guides, 20 rubriques chacun, pédagogie progressive, pratique et sans répétitions ; mathématiques et dimensions renforcées pour G05–G10. |
| A02-07, S05-07 | Ordre documentaire : G01 → G02 → contrat Data → G03 → G04 → G05 → G06 → contrat IA → G07 → G08 → G09 → G10 → contrat API → G11 → G12 → G13 → G14 → G15. Chaque guide et contrat exige une validation explicite ; revue commune avant clôture de l'étape 6. |
| T04-05, S05-07 | G05/G06 utilisent les conventions validées et alimentent le contrat IA sans attendre son approbation. G09 définit Grad-CAM et sa géométrie ; G10 les intègre sans dépendance circulaire. |
| S05-05 | `backend/Dockerfile` et `frontend/Dockerfile` uniquement ; les deux `.dockerignore` (racine et frontend) sont maintenus. |
| D04, P3-6, T04-05 | Aucun mapping final, seuil, recette canonique ou résultat scientifique fixé par l'index ou G01 ; audit et preuves nécessaires. |

G01 `docs/guides/G01_imagerie_dicom.md` V1.0 est rédigé et **en attente de validation explicite**. Son contenu pédagogique ne ratifie ni une nouvelle technologie ni un contrat. G02 et les contrats ne sont pas commencés. Les conditions de S05-07 (contrôle étape 10, audit étape 11, confirmation J1), les plans A/B/C, les six artefacts, les six endpoints, les priorités et les enveloppes budgétaires restent inchangés.

**Total actuel : 38 décisions ; aucune ajoutée, modifiée ou supprimée.** Les mentions antérieures « étape 6 non commencée » sont historiques. Le statut actuel figure dans `docs/management/STATUS.md`. Accord individuel des autres membres et synchronisation Git non attestés. Aucune installation, collecte, expérimentation ou validation technique réalisée.
## Journal R00.1 — 29 novembre 2026

Les 38 décisions historiques restent conservées. Les validations documentaires ultérieures des étapes 6–11 sont rapportées dans STATUS ; elles ne constituent pas de preuves scientifiques.

- T04-01 : dérogation locale Python 3.13.15 explicitement choisie par la porteuse, en conservant Python 3.12 comme référence documentaire commune tant que l'équipe n'a pas ratifié une modification globale. Node 24.22.3 LTS. Alternative Python 3.11 écartée pour ce poste afin de conserver le venv testé. Impact : lock Windows spécifique ; Linux/CPU et autres postes à tester.
- T04-02 : torch 2.14.0+cu126 et torchvision 0.29.0+cu126 installés dans le venv ; SHA-256 comparés aux index officiels avec succès, imports et calcul GPU réussis. CPU de secours et réinstallation complète non validés. Aucun changement de famille.
- P3-1 à P3-6 : RSNA stage_2 acquis et extrait localement ; droits effectifs par usage à confirmer explicitement. CheXpert complet affiché à 471,17 Go, hors budget ; version Small officielle non retrouvée. Report de CheXpert proposé. VinDr réservé au test externe, accès en attente ; PadChest reste à examiner. Démarrage pédagogique mono-source proposé, sans ratifier définitivement B/C ni autoriser entraînement avant les gates. Aucun test final utilisé.
- S05-04 : inventaire Windows combiné research/serve CUDA figé, liens directs officiels torch/vision et hashes ; réinstallation et revue des dépendances transitives non réalisées.
- S05-05/06 : arborescence locale créée ; exclusions /artifacts/, /backend/demo/ et /reports/private/ ajoutées et vérifiées. Les fichiers privés restent hors Git ; aucun droit de diffusion déduit.
- Budget 0 DH / 100 Go et enveloppes historiques maintenus ; attribution du cache et de Docker à vérifier. Ne pas purger globalement.

Aucune nouvelle décision numérotée ratifiée. Accord individuel de l'équipe, plan scientifique final, droits RSNA et promotion de release restent à établir.


<!-- academic_local_real_v1_success -->
### AV-DATA-IA-LOCAL-02 — Profil réel académique local
Profil approuvé explicitement par la porteuse. Pour le périmètre local uniquement : déclaration de droits par opérateur et machine, revue des dépendances, intégrité SHA-256, recette et allocation existantes conservées. Pas de signature indépendante pour ce profil. Les gardes canoniques restent inchangées ; séparation logique des tests. Voir `docs/contracts/AV_DATA_IA_LOCAL_02.md`. Aucune autorisation de diffusion ou promotion clinique.

## R02-LOCAL-BASELINE-01 — Protocole d'entraînement local

La responsable confirme, après vérification avec l'équipe :

- L'approbation de la stratégie multisource RSNA + CheXpert.
- La vérification des droits d'entraînement local.
- La protection effective des partitions de test pendant le développement.

Le profil `academic_local_real_v1` est retenu pour les premières expériences.

Le CNN baseline sera entraîné pendant cinq époques avec AdamW et CrossEntropy non pondérée. La sélection du meilleur checkpoint repose sur la Validation Loss minimale.

La comparaison mono-source/multisource est reportée. Les partitions de test restent réservées à l'évaluation finale après gel des modèles.

Les justificatifs d'autorisation et de contrôle d'accès sont conservés séparément dans l'espace privé autorisé.

## R02-LOCAL-DENSENET-E2-01 — Transfer Learning

- Architecture : DenseNet121.
- Initialisation : IMAGENET1K_V1.
- Backbone et Batch Normalization gelés.
- Classificateur Linear(1024, 3) entraînable.
- Profil : academic_local_real_v1.
- Prétraitement identique à celui du CNN baseline.
- Entraînement classique sans Feature Caching.
- Nombre d'époques : 5.
- Batch size : 4.
- Optimiseur : AdamW.
- Learning rate : 0.001.
- Sélection : Validation Loss minimale.
- SHA-256 des poids ImageNet : `a639ec97d7c33b07ae66f0b5fb7d0192f95a3b11b7576c66c0126c2a727c4395`.

L'utilisation académique des poids ImageNet et le prétraitement du profil local ont été vérifiés et approuvés.

Les partitions de test restent isolées pendant le développement.

## R02-LOCAL-DENSENET-E3-01 — Fine-tuning

- Architecture : DenseNet121.
- Initialisation : meilleur checkpoint du Transfer Learning, époque 4.
- Profil : academic_local_real_v1.
- Dégel des convolutions du Dense Block 4.
- Batch Normalization et norm5 maintenues gelées.
- Paramètres entraînables : 2 132 995.
- Nombre d'époques : 3, selon le budget de calcul disponible.
- Batch size : 4.
- Learning rate du dernier bloc : 0.0001.
- Learning rate du classificateur : 0.0003.
- Weight decay : 0.0001.
- Optimiseur : AdamW.
- Loss : CrossEntropy non pondérée.
- Sélection : Validation Loss minimale.
- Prétraitement et partitions identiques aux expériences précédentes.

Les partitions de test restent isolées. La sélection du modèle final repose uniquement sur les résultats de Validation.

## R02-MODEL-FREEZE-01 — Gel des modèles

Date : 12 décembre 2026.

Les trois expériences d'entraînement sont terminées. Les checkpoints sont sélectionnés selon la Validation Loss minimale.

### E1 — CNN baseline

- Époque retenue : 5.
- Validation Loss : 0.811286.
- Accuracy : 62.05 %.
- Macro-F1 : 57.83 %.
- SHA-256 : `2b009f0502b8a5ae5057b3703336457649bf82ec4cda294199f2db13ed2014ca`.

### E2 — DenseNet121 Transfer Learning

- Époque retenue : 4.
- Validation Loss : 0.736757.
- Accuracy : 66.54 %.
- Macro-F1 : 66.00 %.
- SHA-256 : `a36c9536fc904326fd940442c02b62d08410fb9ac63fc9bc9f9f6e8f1985d822`.

### E3 — DenseNet121 Fine-tuning

- Époque retenue : 2.
- Validation Loss : 0.664766.
- Accuracy : 69.28 %.
- Macro-F1 : 67.92 %.
- SHA-256 : `a87418059a05cd2a7206d0c2112b2bb21869282b6a3c50f7e70366744b63f517`.

### Décision

DenseNet121 Fine-tuned est retenu comme candidat principal selon le critère de Validation Loss minimale.

Le Recall de la classe 1 est toutefois inférieur à celui du Transfer Learning (53.25 % contre 61.63 %). Cette limite devra être documentée.

Les trois checkpoints sont gelés pour l'évaluation comparative finale. Aucun ajustement des poids ou des hyperparamètres ne sera effectué à partir des résultats de Test.

Les checkpoints restent stockés dans l'espace privé local. L'accès aux partitions de Test reste conditionné à la validation du protocole d'évaluation.

## R02-FINAL-EVAL-01 — Approbation de l'évaluation finale locale

Date : 12 décembre 2026.

Référence de l'exception locale : R01-R02-LOCAL-EVAL-01.

Selon la confirmation de la responsable Medical AI Engineering, l'équipe et le responsable Data Engineering approuvent l'évaluation finale locale et confirment les droits nécessaires à son exécution.

- Profil de développement : academic_local_real_v1.
- Test interne : RSNA et CheXpert.
- Test externe : sous-ensemble réservé de VinBigData.
- Modèles évalués : CNN baseline, DenseNet121 Transfer Learning et DenseNet121 Fine-tuned.
- Modèle principal : DenseNet121 Fine-tuned, époque 2.
- Méthode de scoring : Softmax sans calibration.
- Aucun réentraînement ni ajustement après consultation des résultats de Test.
- Aucune nouvelle sélection sur les partitions de Test.
- Conservation privée des résultats.

Cette approbation concerne uniquement le protocole académique local. Elle ne constitue ni une validation du protocole canonique ni une validation clinique.


## R02-EXPORT-COMPATIBILITY-01

- Date : 2026-12-12
- Modele : DenseNet121 Fine-tuned
- Epoque selectionnee : 2
- Commit entrainement : a62ae34552b48e48c05fac7864310349053e69e8
- Commit de verification : 008129f

### Verifications techniques

- Architecture du modele inchangee.
- Transformation candidate des images inchangee.
- Configuration du pretraitement inchangee.
- Extraction du state_dict validee.
- Reconstruction stricte du modele validee.
- Parite exacte des logits sur le test synthetique.
- Poids et buffers inchanges.
- Taille du modele exportable : 27.05 Mio.
- Checkpoint source intact.

### Decision

Compatibilite technique locale verifiee sur le perimetre
controle. Aucun nouvel entrainement necessaire.

La promotion definitive reste conditionnee par
l'approbation du pretraitement, la revue du bundle
et les droits de transmission.

Aucune release publiee.
Aucun nouvel acces aux partitions Test.

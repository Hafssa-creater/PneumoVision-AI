# 06 — Index des guides techniques et calendrier des contrats | PneumoVision AI

**Version :** V1.1 — finale validée explicitement  
**Date :** 27 novembre 2026  
**Chemin canonique :** `docs/preparation/06_index_guides.md`  
**Statut :** organisation générale V0.1 approuvée ; V1.1 validée explicitement par la porteuse du projet ; état au moment de la validation : **0/15 guides et 0/3 contrats**. Aucune installation, acquisition, exécution, expérimentation ou mise en ligne. La validation de l'index autorise la rédaction progressive ; elle ne vaut pas validation des contrats.

## 1. Objectif et limites de la présente sous-étape

Construire une feuille de route de rédaction de **15 guides pédagogiques** et de **3 contrats d'intégration**, pour un MVP de recherche non clinique en 14 jours, conçu et réalisé par trois étudiants. Chaque guide sera utilisable pour apprendre les trois domaines, même hors responsabilité directe. **Ne pas confondre le calendrier de rédaction documentaire de l'étape 6 avec les jours J1–J14 de la future réalisation.** Les échéances de rédaction ci-dessous sont des *séquences*, pas des dates promises ni des activités exécutées.

### 1.1 Sources et hiérarchie de référence

- `PROJECT_INSTRUCTIONS.md`, `PROMPTS.md`, `docs/preparation/00_roadmap.md` ; `PneumoVision_AI_Dossier_de_conception_V3.pdf` (référence historique, non dernière spécification lorsqu'un arbitrage ultérieur est validé).
- `docs/preparation/01_conception_fonctionnelle.md` **V1.1 finale validée et reçue**, `02_architecture_technique.md` **V1.1**, `03_catalogue_datasets.md` **V1.1**, `04_solutions_techniques.md` **V1.1**, `05_structure_repository.md` **V1.1** : la version 05 reconnaît les 31 décisions précédentes et approuve S05-01 à S05-07, soit **38 décisions consolidées**, sans nouvel arbitrage dans cet index.
- `docs/management/DECISIONS.md` et `docs/management/STATUS.md` : copies consolidées après étape 5 reçues respectivement sous `DECISIONS(8).md` et `STATUS(8).md`. La conception finale est reçue sous `01_conception_fonctionnelle(2).md`. Les dernières sections des registres prévalent sur leurs historiques. Les 38 identifiants distincts ont été contrôlés ; les étapes 1–5 sont validées documentairement. Les anciennes copies ne sont plus des références courantes. La comparaison avec le commit Git réel reste à faire ; aucun déplacement ni écrasement des registres n'est effectué.

#### Contrôle de cohérence avec les trois nouvelles pièces

| Référence | Constat et application dans cet index |
|---|---|
| DECISIONS(8), journal étape 5 | D01–D10 (10), A02-01–07 (7), P3-1–6 (6), T04-01–08 (8), S05-01–07 (7) = 38 ; aucun ID réattribué. |
| STATUS(8), dernière section | 5/11 étapes validées (45,5 %) ; le statut « étape 6 non commencée » décrit la situation antérieure à cette session ; index désormais préparé, guides et contrats non rédigés. |
| Conception 01 V1.1, §§6, 8, 10 | F01–F10 P0 (F04 conditionnel), F11–F15 P1, F16 P2, F17 objectif nominal conditionnel ; AC01–AC12 et AC13/AC14 conditionnels ; latence CPU chaude < 5 s indicative uniquement. |
| Conception 01, §§7, 9, 14 vs décisions ultérieures | Les anciens renvois aux étapes 2/5 pour les contrats sont historiques : S05-07 fixe rédaction intégrale à l'étape 6. Les plans de données A/B/C du registre précisent le repli général A/B de 01 ; le repli hébergement est indépendant. |

**Application de S05-01 à S05-07 :** monorepository/package commun et scripts fins ; `pyproject.toml` pour packaging et pytest ; séparation training/evaluation ; profils `requirements/core.in`, `research.in`, `serve.in`, `constraints.in` et `requirements/locks/` à résoudre à l'étape 10 ; deux `.dockerignore` (racine et frontend) ; registres canoniques et références ; trois contrats complets à l'étape 6, vérification 10, audit 11 et reconfirmation J1.
- Les **noms de fichiers G01–G15 ci-après sont approuvés avec cet index** : le répertoire `docs/guides/` était validé en 05, mais les noms détaillés de fichiers restent l'objet de cet index.

### 1.2 Règles gelées et questions encore conditionnelles

**Invariants documentairement validés :** monorepository V1.1 ; Python 3.12, Node 24 LTS ; paire candidate torch/torchvision 2.14.x/0.29.x (repli contrôlé 2.13.x/0.28.x), versions exactes non installées/non testées ; PyTorch, CNN, DenseNet121, Grad-CAM ; FastAPI + Pydantic v2, React/Vite/TypeScript/Tailwind, Docker Compose web+api ; Parquet comme manifeste canonique ; une seule copie d'originaux Bronze, Silver/Gold logiques ; pytest, Vitest, React Testing Library ; budget financier cible **0 DH** ; budget local cible **100 Go** ; six endpoints API et six fichiers de release ; P0 PNG/JPEG, prévisualisation/zoom simple ; P1 DICOM dans l'interface et réglages avancés, mais décodage DICOM côté Data si la source l'exige ; Docker local reproductible obligatoire, mise en ligne seulement si droits, sécurité et ressources permettent.

**Sous condition :** accès et droits RSNA/CheXpert/VinDr/PadChest ; mapping exclusif des trois catégories (absence d'anomalie annotée, opacité cible, autres anomalies) ; règles d'exclusion, splits, seuils et calibration ; caractéristiques des codecs et GPU ; performances, hébergement et métriques. Ne jamais renommer « opacité » en diagnostic confirmé ni considérer Grad-CAM comme localisation validée.

**Plans de l'étape 3 :** **A** RSNA + complément CheXpert compatible avec VinDr totalement réservé au test externe ; **B** RSNA seul pour le développement avec source externe indépendante admissible (VinDr de préférence), sans revendication multisource ; **C** RSNA seul avec test interne groupé uniquement si aucune source externe admissible à temps, validation externe différée et écart explicité. PadChest est un remplacement externe conditionnel, jamais substitué sans approbation ; NIH/RSNA ne forment pas deux sources indépendantes. Le protocole final est soumis aux droits et audits. A → B si complément indisponible/incompatible/hors budget mais externe admissible ; A/B → C uniquement si externe indisponible ou non admissible à temps. Si RSNA non admissible : arrêt expérimental, fixtures synthétiques pour tests techniques uniquement, pas de MVP IA fonctionnel revendiqué.

### 1.3 Budget local à respecter sans réallocation implicite

| Poste | Enveloppe cible | Garde-fou |
|---|---:|---|
| Bronze et archives | 65 Go | Images originales autorisées uniques ; compter archives et extraction simultanées |
| Manifestes et audits | 3 Go | Parquet, références et statistiques, pas d'images binaires dans Parquet |
| Cache | 7 Go | Reconstruction déterministe, bornage et invalidation |
| Artefacts IA | 7 Go | Runs limités, release contrôlée, pas de copies inutiles |
| Environnements Python | 8 Go | Profils research/serve, pas de résolution redondante |
| Docker | 7 Go | Images et volumes projet uniquement, aucune purge globale |
| Réserve | 3 Go | Non consommée sans arbitrage |
| **Total** | **100 Go** | **Plafond de planification, non mesuré** |

Contrôle futur au moyen de `data/metadata/storage_budget.csv` ; vigilance à 80 Go, révision stricte à 90 Go, arrêt des nouvelles acquisitions/copies à 100 Go. Le stockage de données sous accord et le cache ne doivent pas migrer silencieusement vers un cloud non autorisé.

## 2. Index détaillé des 15 guides — objectifs, dépendances et chemins

**Légende :** M1 = données ; M2 = IA et coordination technique légère ; M3 = application et déploiement ; « revue » = vérification par l'autre domaine. **Tous** doivent pouvoir étudier chaque guide. Les chemins de modules ci-dessous sont des cibles **déjà décrites en 05**, non des fichiers effectivement créés ou testés. Les guides seront enregistrés uniquement dans `docs/guides/`.

### Bloc A — Medical Data Engineering

| Guide et chemin exact | Objectifs d'apprentissage et contenu distinctif | Dépendances / contrats / responsabilité | Priorité |
|---|---|---|---|
| **G01** `docs/guides/G01_imagerie_dicom.md` | Comprendre CXR AP/PA, pixels médicaux, photométrie, bits, DICOM et métadonnées ; calculer la mémoire décodée ; distinguer rendu visuel du signal IA. | Bases communes ; prépare G02/G03, Data contract. M1 pilote ; M2 révise prétraitement. `src/pneumovision/data/ingest.py`, `tests/data/test_pixels.py`. | P0 DICOM Data ; P1 viewer DICOM |
| **G02** `docs/guides/G02_acces_licences_datasets.md` | Vérifier provenance, modalités d'accès, droits de stockage/partage/cloud/poids, inventaires et plans A/B/C ; séparer documentation juridique et accès réel. | G01 + étape 3 ; prépare G03/G04. M1 pilote, tous approuvent les droits ; `data/metadata/access_register.parquet`, `data/bronze/`, `src/pneumovision/data/ingest.py`. | P0 |
| **G03** `docs/guides/G03_qualite_preprocessing_annotations.md` | Auditer formats/doublons/âge/vues ; décodage, contrôle photométrique, qualité et labels sources ; examiner incertitudes/conflits ; **proposer, sans figer**, la concordance des trois catégories. | G01–G02 + contrat Data **validé documentairement** ; prépare G04/G07/G10. M1 pilote, M2 révise ; `src/pneumovision/data/validate.py`, `src/pneumovision/data/harmonize.py`, `configs/labels.yaml`, `configs/preprocess.yaml`, `tests/data/test_manifest.py`. | P0 |
| **G04** `docs/guides/G04_splits_dataset_builder.md` | Créer conceptuellement Gold patient-groupé, vérifier doublons/fuites, isoler VinDr, définir versions et `Dataset.__getitem__`, formes de tenseurs, accès paresseux et Dataset Card. | G02–G03 + contrat Data ; prépare G05/G07/G08. M1 pilote, M2 co-revue ; `src/pneumovision/data/split.py`, `src/pneumovision/data/dataset.py`, `scripts/prepare_data.py`, `scripts/freeze_splits.py`, `data/gold/<dataset_release_id>/`, `tests/data/test_splits.py`. | P0 |

### Bloc B — Medical AI Engineering

| Guide et chemin exact | Objectifs d'apprentissage et contenu distinctif | Dépendances / contrats / responsabilité | Priorité |
|---|---|---|---|
| **G05** `docs/guides/G05_pytorch_cnn_baseline.md` | PyTorch Dataset/DataLoader/tensors ; convolution, padding, stride, pooling, dimensions et nombre de paramètres ; architecture de référence et entraînement de compréhension, sans exécution ici. | G04 + contrat Data validé + conventions IA de 02–05 **non encore formalisées** ; produit les éléments de forme du futur contrat IA, prépare G06. M2 pilote, M1 vérifie forme Dataset ; `src/pneumovision/models/baseline.py`, `src/pneumovision/training/train.py`, `configs/train_baseline.yaml`, `tests/models/test_shapes.py`. | P0 |
| **G06** `docs/guides/G06_densenet121_transfer_learning.md` | Connexions denses, architecture 121, caractéristiques 1024, extraction gelée, remplacement de tête, paramètres trainables, normalisation et poids ImageNet explicitement nommés. | G05 + contrat Data validé + conventions IA de 02–05 ; produit les spécifications de DenseNet pour le futur contrat IA, prépare G07 après validation du contrat. M2 pilote ; `src/pneumovision/models/densenet.py`, `configs/train_densenet.yaml`, `notebooks/04_densenet_transfer.ipynb`. | P0 |
| **G07** `docs/guides/G07_finetuning_entrainement_multisource.md` | CrossEntropy **uniquement si classes exclusives**, AdamW, batch, taux d'apprentissage, reproductibilité, gel/dégel, comparaison E1–E4, équité mono/multisource et contraintes VRAM. | G03–G06 + contrat Data/IA ; prépare G08/G10. M2 pilote, M1 audite splits ; `src/pneumovision/training/train.py`, `scripts/train_model.py`, `configs/train_*.yaml`, `artifacts/runs/<run_id>/`. | P0 mono-source ; multisource conditionnel |
| **G08** `docs/guides/G08_metriques_calibration_validation_externe.md` | Calculer accuracy, macro-F1, rappels, spécificité, ROC-AUC OVR si définissable, confusion ; calibration éventuelle, effectifs, IC/biais, sélection sur validation et test externe final gelé. | G04/G07 + contrats Data/IA ; prépare G10/G15. M2 pilote, M1 surveille indépendance ; `src/pneumovision/evaluation/metrics.py`, `src/pneumovision/evaluation/evaluate.py`, `scripts/evaluate_model.py`, `tests/models/test_metrics.py`. | P0 métriques/test interne ; externe conditionnel, calibration P1 |
| **G09** `docs/guides/G09_gradcam_explicabilite.md` | Dériver conceptuellement la pondération par gradients, saisir cartes d'activation, géométrie et transformations ; expliquer limites et absence de preuve clinique. | G05–G08 + contrat IA validé ; aucun prérequis G10. Fournit le calcul et la géométrie Grad-CAM à G10 ; intégration UI vérifiée plus tard en G12/G13. M2 pilote, M3 révise alignement UI ; `src/pneumovision/explainability/gradcam.py`, `tests/models/test_gradcam.py`, `frontend/src/components/Heatmap.tsx`. | P0 |
| **G10** `docs/guides/G10_inference_export_artefacts.md` | Définir prétraitement commun train/serve, logits/scores, traitement erreurs et abstention P1, contrôle hashes, bundle six fichiers et prédiction/Grad-CAM sans réentraînement. | G05–G09 + contrat IA ; prépare G11/G13/G14. M2 pilote, M3 co-valide ; `src/pneumovision/inference/{preprocessing,loader,predictor}.py`, `scripts/export_model.py`, `artifacts/releases/<model_version>/`, `tests/models/{test_artifact,test_preprocessing}.py`. | P0 |

### Bloc C — Full Stack Engineering et déploiement

| Guide et chemin exact | Objectifs d'apprentissage et contenu distinctif | Dépendances / contrats / responsabilité | Priorité |
|---|---|---|---|
| **G11** `docs/guides/G11_fastapi_backend_inference.md` | Pydantic v2, FastAPI multipart `file`, six routes, validation serveur, erreurs non sensibles, readiness, modèle chargé une fois et limite de concurrence. | Contrats IA + API, G10 (intégration réelle) ; peut se préparer en mock avant G10. M3 pilote, M2 révise ; `backend/app/{main.py,api/routes.py,schemas/,services/,core/}`, `tests/api/`. | P0 |
| **G12** `docs/guides/G12_react_typescript_viewer.md` | Composants React, TypeScript, Vite, Tailwind, fetch typé, états utilisateur ; PNG/JPEG + preview/zoom simples et Heatmap P0, DICOM UI/contraste avancé P1. | Contrat API + G11 pour connexion réelle, G09 pour carte ; mock clairement marqué en apprentissage. M3 pilote, M2 révise l'affichage ; `frontend/src/{pages/,components/,api/client.ts,types/api.ts,styles/index.css}`. | P0 + P1 explicités |
| **G13** `docs/guides/G13_tests_integration_securite.md` | Pyramide de tests pytest/Vitest/RTL, fixtures synthétiques, contrats, multipart, formats invalides, sécurité, confidentialité, non-régression, absence de mock en release. | Contrats Data/IA/API + G04/G10/G11/G12 ; prépare G14/G15. M3 pilote intégration, M1/M2 assurent leurs tests ; `tests/`, `frontend/src/test/`, `.github/workflows/ci.yml`. | P0 |
| **G14** `docs/guides/G14_docker_compose_deploiement.md` | Dockerfiles/contexts, locks, API CPU, web/Nginx proxy, health/readiness, artefacts lecture seule, ressources et politique de publication ; secours local reproductible. | G10–G13 + contrats IA/API. M3 pilote, tous valident droits ; `backend/Dockerfile`, `frontend/Dockerfile`, `.dockerignore`, `frontend/.dockerignore`, `docker-compose.yml`, `frontend/nginx.conf`, `docs/deployment.md`. | Docker local P0 ; public conditionnel |
| **G15** `docs/guides/G15_documentation_demo_soutenance.md` | Dataset Card/Model Card, traçabilité des chiffres, limites, scénario démo autorisé, rapport, revue des objectifs et soutenance en trois voix ; aucune capture/résultat fictif. | Tous les guides, surtout G08/G13/G14 et 3 contrats. Tous co-rédigent, M2 coordonne légère ; `README.md`, `docs/dataset_card.md`, `docs/model_card.md`, `reports/results_summary.md`, `reports/presentation/`. | P0 |

**Éviter les redondances :** G01 explique le DICOM, G03 sa qualité opérationnelle, G04 la livraison Dataset ; G05 décrit les calculs CNN, G06 l'architecture préentraînée, G07 l'entraînement, G08 l'évaluation, G09 la carte, G10 la livraison runtime ; G11 définit le serveur, G12 son consommateur, G13 les vérifications croisées, G14 l'exploitation, G15 les preuves. Les trois **contrats** sont les seules sources normatives des champs/types : les guides les **référencent**, sans inventer leurs variantes.

## 3. Ordre de préparation documentaire et gates

La préparation doit faciliter le parallélisme futur sans sacrifier les interfaces. Les contrats sont **rédigés pendant l'étape 6**, puis validés explicitement par l'équipe ; J1 de réalisation n'est qu'une **reconfirmation** de leur compatibilité et des versions effectivement installées.

| Séquence documentaire (pas J1–J14) | Fichier(s) produit(s) | Dépendances et gate de validation |
|---|---|---|
| **S6.0 — maintenant** | `docs/preparation/06_index_guides.md` | Validation explicite de l'index avant tout G01 ou contrat. |
| **S6.1** | `docs/guides/G01_imagerie_dicom.md` | Revue M1/M2, validation explicite G01. |
| **S6.2** | `docs/guides/G02_acces_licences_datasets.md` | Revue M1 et équipe ; validation G02. |
| **S6.3 — contrat Data** | `docs/contracts/data_schema.md` | À partir de 02–05, G01–G02 ; rédaction intégrale Bronze/Silver/Gold et mapping conditionnel. Revue M1 producteur, M2 consommateur, M3 sécurité ; **validation explicite distincte du contrat Data** avant G03/G04. |
| **S6.4–S6.5** | `docs/guides/G03_qualite_preprocessing_annotations.md`, puis `G04_splits_dataset_builder.md` | Validation de chaque guide. Si un guide identifie un défaut de contrat, soumettre **avenant formel** avant révision, pas de changement implicite. |
| **S6.6–S6.7** | `docs/guides/G05_pytorch_cnn_baseline.md`, puis `G06_densenet121_transfer_learning.md` | Contrat Data validé ; conventions IA existantes (formes, prétraitement, architecture) utilisées sans exiger le contrat IA final. G05 puis G06 alimentent sa rédaction. Validation documentaire de chaque guide ; revue de conformité après S6.8. |
| **S6.8 — contrat IA** | `docs/contracts/model_contract.md` | Dépend de Data + G04–G06 et de l'arborescence 05 ; revue M2 producteur, M1 formes/labels, M3 consommateur ; **validation explicite distincte du contrat IA**. Après validation, vérifier la conformité de G05/G06 et des points d’interface de G04 ; si divergence, correction ciblée des guides soumise à validation avant G07, ou avenant si une décision est affectée. Aucune promotion de modèle sans mapping audité ultérieurement. |
| **S6.9–S6.12** | `G07_finetuning_entrainement_multisource.md` → `G08_metriques_calibration_validation_externe.md` → `G09_gradcam_explicabilite.md` → `G10_inference_export_artefacts.md` | Validation après chaque fichier ; tout changement dans IA ou Data exige analyse d'impact et approbation. |
| **S6.13 — contrat API** | `docs/contracts/api_contract.md` | Les 6 routes et 6 artefacts ont déjà une référence ; après validation IA et avant les guides G11/G12. M3 producteur, M2 consommateur IA, M1 contrôle restrictions d'exemples ; **validation explicite distincte du contrat API**. |
| **S6.14–S6.18** | `G11_fastapi_backend_inference.md` → `G12_react_typescript_viewer.md` → `G13_tests_integration_securite.md` → `G14_docker_compose_deploiement.md` → `G15_documentation_demo_soutenance.md` | Validation explicite de chacun ; aucune installation ni code applicatif. |
| **S6.19 — clôture documentaire** | Matrice de conformité 15 guides + 3 contrats + index, propositions de mise à jour des registres | Contrats revus transversalement et **tous validés explicitement** ; incohérences résolues ou bloquants documentés ; approbation explicite de l'**étape 6** avant étape 7. |

### 3.1 Dépendances de rédaction sans cycle

```text
G01 → G02 → contrat Data → G03 → G04 → G05 → G06
→ contrat IA → G07 → G08 → G09 → G10
→ contrat API → G11 → G12 → G13 → G14 → G15
```

Les flèches horizontales indiquent la séquence de rédaction ; après G06, lire la suite depuis le contrat IA vers G07, puis depuis le contrat API vers G11. Chaque fichier est soumis à validation avant le suivant. Les références aux guides ultérieurs sont des renvois d'intégration, pas des prérequis de rédaction. G04 décrit le tenseur du Dataset selon les conventions de 02–05 ; G05/G06 expliquent et dimensionnent les architectures avant le contrat IA complet. Ils ne nécessitent aucun modèle entraîné ni contrat IA déjà signé. **En réalisation**, le contrat IA validé et reconfirmé est obligatoire avant toute implémentation G05/G06 ; le mapping scientifique est gelé seulement après audit. G09 produit l'algorithme et la géométrie, G10 les consomme : aucune dépendance inverse. Le prétraitement partagé est spécifié par le contrat IA et étudié dès G03/G04, non inventé à G10 ; son intégration runtime appartient à G10. Les tests de G09 pourront employer un modèle et des tenseurs synthétiques, sans attendre une release.

**Précision :** l'ordre ci-dessus fixe le moment de *validation finale* des contrats. Des brouillons de questions d'interfaces peuvent être préparés en amont pour M3 ; ils ne valent ni un quatrième contrat ni une interface approuvée. Le contrat Data ne doit pas figer le mapping avant l'audit. Le contrat IA ne doit pas simuler une release existante. Le contrat API ne doit pas simuler une réponse de succès calculée. Les interactions M1/M2/M3 peuvent être étudiées en parallèle en phase réalisation, mais les fichiers seront préparés ici **séquentiellement** sur validation explicite.

## 4. Périmètre obligatoire des trois contrats — anticipé, non rédigé

### 4.1 Data — `docs/contracts/data_schema.md` (M1 → M2)

Définira : schémas **Parquet typés** des inventaires Bronze, manifestes Silver et Gold interne/externe ; noms canoniques de champs, types, nullabilité et enums ; `image_id`, `source`, `source_release`, `patient_group_id` et degré de certitude, `image_path` **relatif privé**, `source_sha256`/hash pixels si applicable, licence et politique d'usage, labels originaux pluriels/candidats/harmonisés, statut des incertitudes/conflits/exclusions, AP/PA et format de pixels ; géométrie de boîtes facultative ; unicité, groupement, anti-fuite et **contrôle d'accès réel** au test externe ; versions dataset/mapping/split/preprocessing, manifest hashes et vérification des invariants ; entrée/sortie `Dataset` PyTorch ; exemples fictifs et tests de contrat. **Réconciliation explicite** des anciens noms (notamment `checksum` vs `source_sha256`, `patient_id` vs `patient_group_id`, `harmonized_label_candidate` vs `harmonized_label`, labels simples/pluriels) avec règles de migration, **sans dupliquer des colonnes synonymes**. Aucun mapping 0/1/2 final n'est affirmé avant l'audit scientifique.

### 4.2 IA — `docs/contracts/model_contract.md` (M2 → M3)

Définira : image décodée, dimensions `[B,3,224,224]`, logits `[B,3]` **conditionnels à la classification exclusive**, dtype/layout, versions de prétraitement et géométrie, CNN/DenseNet121 et signatures `predict`/`generate_gradcam`, scores ordonnés et statut/erreurs, classes après audit, rôle des gradients, cartes et coordonnées, reproductibilité, checksums, chargement sûr (`state_dict`, `weights_only=True` lorsque compatible), relations train/val/test externe, tests de forme/intégrité/alignement. **Bundle immuable et exactement six fichiers** dans `artifacts/releases/<model_version>/` : `model.pth`, `model_config.json`, `preprocess.json`, `metrics.json`, `provenance.json`, `checksums.sha256`. Pas de `best_model.pth` de livraison ni de septième fichier imposé.

### 4.3 API — `docs/contracts/api_contract.md` (M3 → Frontend)

Définira exactement : `GET /health`, `GET /ready`, `GET /api/v1/model-info`, `POST /api/v1/predict`, `GET /api/v1/metrics`, `GET /api/v1/examples`. POST en `multipart/form-data`, champ **`file`** et option Grad-CAM (nom/type/défaut à trancher), limite upload et pixels, validation de formats, concurrence et timeout après test capacité ; JSON succès/partiel/échec, `request_id`, `predicted_class`, scores ordonnés, versions modèle/mapping/preprocessing, warning et heatmap **facultative + géométrie** ; enveloppe commune d'erreurs avec codes HTTP (incluant 400, 413, 415, 422, 429, 500, 503 lorsque pertinents), modèle absent et métriques indisponibles ; schémas Pydantic/OpenAPI/TypeScript et tests inter-équipe. **Pas de nombre de Mo, de latence ou de simultanéité présenté comme mesuré** ; les valeurs de sécurité initiales seront définies comme *propositions à tester*. Exemples synthétiques signalés et jamais présentés comme véritables résultats.

### 4.4 Acceptation explicite des contrats

Un contrat n'est validé qu'après lecture par son producteur, son consommateur et un relecteur croisé ; vérification de la compatibilité avec la version approuvée de `05_structure_repository.md` et les deux autres contrats ; marquage clair des champs fixes, optionnels, nullables, conditionnels et des valeurs limites non mesurées ; exemples fictifs ; tests contractuels décrits (non exécutés) ; décision datée inscrite dans le registre canonique après comparaison Git et accord. **Tout changement ultérieur** : justification, diff des champs/API, impact sur tests et guides, compatibilité/versions, validation explicite des trois membres. Un contrat signé documentairement ne démontre ni compatibilité réelle ni aptitude clinique.

## 5. Structure obligatoire appliquée à chaque G01–G15

**Trame commune de 20 sections** (adaptée à la pertinence, sans sections supprimées silencieusement) :

1. Objectifs et acquis mesurables ; 2. Prérequis/dépendances ; 3. Concepts théoriques progressifs ; 4. Mathématiques utiles (ou « non pertinent » motivé) ; 5. Dimensions et paramètres (ou « non pertinent » motivé) ; 6. Technologies **déjà sélectionnées**, versions P/S et statut vérifié/non testé ; 7. Entrées/sorties et liens aux contrats ; 8. Chemins V1.1 exacts ; 9. Réalisation future **en petites sous-étapes** ; 10. Exemples fictifs et exercices ; 11. Questions de maîtrise ; 12. Commandes futures Windows CMD / Colab / Kaggle / Docker selon utilité, **jamais exécutées à l'étape 6** ; 13. Tests unitaires/intégration, assertions attendues et preuve future ; 14. Erreurs, causes et correctifs ; 15. Optimisation stockage/RAM/CPU/GPU ; 16. Sécurité, droits, biais et limites scientifiques ; 17. Livrables et critères d'acceptation ; 18. Replis A/B/C, distinction P0/P1/P2 ; 19. Ressources officielles vérifiées (titre, URL directe, date de vérification et portée) ; 20. Prompt exact pour la **future** session d'apprentissage et de réalisation.

Chaque guide indiquera aussi : **statut documentaire**, absence d'exécution, propriétaire/relecteurs, dépendances contractuelles, décisions ouvertes, version et petit bilan de session. Éviter des prérequis technologiques non approuvés. Les ressources transversales seront indexées à l'étape 7, sans recopier 15 fois les mêmes cours. Maths/dimensions : priorité aux calculs concrets dans G01/G04/G05/G06/G07/G08/G09/G10, sans inventer de performances ou de pixels patients.

### 5.1 Méthode pédagogique et pratique (sans répétitions)

Chaque guide suivra la progression « comprendre → calculer → prévoir les formes et sorties → exercice → correction/auto-évaluation → implémentation future par petits blocs → tests et intégration ». Les notions sont expliquées une fois dans leur guide propriétaire ; ailleurs, un rappel de deux ou trois lignes et un renvoi précis suffisent. Les exemples emploient des tenseurs ou images synthétiques, sans résultat clinique ni exécution prétendue. Pour chaque commande future : indiquer dossier courant, environnement, entrée, sortie attendue, raison et erreur probable ; ne pas demander d'installation pendant l'étape 6. Pour chaque guide, prévoir un parcours essentiel P0 (exercices de maîtrise + livrable minimal) puis approfondissement P1/P2 séparé, non imposé au MVP. Les durées seront dimensionnées à l'étape 8 avec la disponibilité réelle des membres.

| Notion propriétaire | Guide | Réutilisation sans redémonstration |
|---|---|---|
| Pixels DICOM, photométrie et mémoire décodée | G01 | G03 applique le contrôle, G10 réutilise le contrat de décodage |
| Droits, provenance et accès | G02 | Tous appliquent les règles ; G14 décide de publier ou non |
| Qualité, labels et recette de pixels | G03 | G04 assemble, G10 applique strictement la recette |
| Dataset, groupement, splits et DataLoader côté Data | G04 | G05 lit les batches, G07 consomme le split |
| Convolution, pooling, gradients et CE de base | G05 | G06 réutilise les dimensions, G07 approfondit optimisation |
| DenseNet, concaténation, tête et transfert | G06 | G07 traite dégel et entraînement |
| Optimisation, expérience et sélection sur validation | G07 | G08 mesure sans modifier le modèle |
| Métriques, calibration et protocole final | G08 | G10 exporte les mesures ; G12 les affiche ; G15 les cite |
| Grad-CAM et transformation de coordonnées | G09 | G10 orchestre, G12 affiche sans recalculer |
| Chargement et export du bundle | G10 | G11 délègue au moteur, G14 monte le bundle en lecture seule |
| Schémas, routes et erreurs serveur | G11 | G12 consomme ; G13 teste les contrats |
| Interface et états | G12 | G13 teste, G15 démontre |
| Tests transverses et sécurité | G13 | G14 vérifie l'exploitation, G15 rapporte les preuves |
| Images Docker, proxy, déploiement | G14 | G15 documente la procédure éprouvée |

### 5.2 Programme mathématique renforcé pour G05–G10

Les calculs suivants sont des **objectifs de contenu à développer dans les guides**, avec valeurs illustratives, non des choix supplémentaires d'architecture ni des résultats expérimentaux. Pour chaque notion : définir les symboles, établir la relation étape par étape, vérifier les dimensions et donner un exercice numérique corrigé distinct de la question d'auto-évaluation. Les dimensions de sortie à trois classes sont conditionnelles à l'audit d'exclusivité. Aucun canal, hyperparamètre ou couche cible non validé n'est imposé par ces exemples.

| Guide | Théorie et démonstrations exigées | Calcul/exercice de maîtrise attendu |
|---|---|---|
| G05 CNN/PyTorch | Tenseurs NCHW, dtype, indexation, batch ; convolution (produit scalaire et biais), taille `floor((H+2P−D(K−1)−1)/S+1)`, largeur analogue ; paramètres `Cout × (Cin/groups × Kh × Kw + 1)` avec biais ; ReLU, pooling et gradient max/avg, global average pooling, Linear ; logits, softmax stable, cross-entropy à partir des logits, chaîne de dérivation et gradient `(p−y)/B` pour CE moyenne non pondérée ; formes des gradients et paramètres. | Exemple fictif `[16,3,224,224]` → Conv 3×3, 16 filtres, stride 1 padding 1 → `[16,16,224,224]`, 448 paramètres ; MaxPool 2/2 → `[16,16,112,112]`, zéro paramètre. Tracer toutes les couches du CNN réel retenu et compter paramètres totaux/entraînables ; exercice forward/backward simple à la main, sans prétendre exécuter le modèle. |
| G06 DenseNet121 | Connexions denses par concaténation sur les canaux (pas addition), croissance `C_l=C_0+l×k`, bottleneck, transition, pooling et réduction ; expliquer architecture torchvision retenue, dimensions de chaque bloc et paramètres en distinguant trainable/frozen ; normalisation ImageNet et tête Linear. | Parcours théorique standard 224→112→56→28→14→7→1, canaux stem 64, blocs 256/512/1024/1024, transitions 128/256/512 ; GAP `[B,1024,7,7]` → `[B,1024]` ; tête conditionnelle 1024→3 = 3075 paramètres. Montrer effets de gel et dégel, distinguer buffers BatchNorm et paramètres ; vérifier les comptes exacts ultérieurement dans la version installée. |
| G07 Entraînement/fine-tuning | Moyenne de loss par batch/époque, CE pondérée et dénominateur selon réduction, déséquilibre et calcul de poids sur train seulement ; dérivations SGD pédagogique puis AdamW (moments, corrections de biais, weight decay découplé), learning rate, gradients, gel/dégel, mode train/eval et BatchNorm, early stopping et sélection sur validation. | Calculer un pas AdamW scalaire fictif ; nombre de batches `ceil(N/B)` si drop_last=False ; dimensions `[B,3]` et cibles `[B]` long ; budget mémoire entrée float32 `B×3×224×224×4` octets, distinguer activations/gradients/états optimiseur, mesurer plus tard. Comparer E1–E4 à protocole comparable sans accès au test. |
| G08 Évaluation/calibration | Matrice de confusion (vrai en ligne, prédit en colonne explicitement), TP/FP/FN/TN one-vs-rest, précision/rappel/spécificité/F1, macro vs micro vs weighted, ROC/AUC, dénominateurs nuls ; calibration (diagramme fiabilité, ECE, Brier multiclasse et température si pertinent), couverture/abstention P1, biais et incertitudes. | À partir d'une matrice 3×3 fictive, calculer les métriques par classe et macro-F1, contrôler somme des effectifs ; exercice scores/probabilités calibrées sur validation uniquement ; distinguer ROC-AUC non définie et zéro ; prévoir IC groupés patient si données et méthode admissibles. |
| G09 Grad-CAM | Activations `A∈R^(B×K×h×w)`, gradient du logit cible de même forme ; `α_k^c = (1/(h×w)) Σ_iΣ_j ∂z_c/∂A^k_ij` ; `L^c=ReLU(Σ_k α_k^c A^k)` ; normalisation bornée avec cas carte constante ; interpolation et inverse des transformations spatiales (resize/crop/pad/orientation). | Calculer à la main une carte 2×2 avec deux canaux fictifs, puis suivre `[1,K,h,w]` → `[1,h,w]` → géométrie image ; expliquer limites si crop irréversible et échec sûr d'alignement. Vérifier gradients non désactivés pendant la passe XAI, sans réentraînement. |
| G10 Inférence/export | Chaîne image décodée H×W → RGB → CHW → NCHW, normalisation `(x−μ)/σ` par canal selon snapshot canonique ; softmax stable et ordre des scores ; géométrie et sortie XAI de G09 ; taille des poids `nombre_paramètres × octets` hors métadonnées ; distinction mémoire disque/RAM et inférence batch unitaire. | Exemple `[1,3,224,224]` float32 = 602112 octets (588 KiB) → logits `[1,3]` → scores `[1,3]` ; vérifier somme proche de 1 et correspondance classe/version ; prédiction `eval` sans gradients, passe Grad-CAM séparée avec gradients ; test de rejet hash/config incompatible, aucune carte ou score inventé. |

**Critère de maîtrise IA :** savoir justifier chaque formule, calculer à la main au moins un exemple de chaque famille, annoter dimensions entrées/sorties et poids/gradients, expliquer le lien avec le code futur et interpréter une erreur de forme. Les guides ne fixeront pas de seuil de performance clinique ; les formules de coût mémoire ne remplacent pas les mesures. Les ressources officielles et passages précis seront vérifiés lors de la rédaction de chaque guide, puis indexés à l'étape 7.

### 5.3 Couverture des fonctionnalités et recette (conception 01 V1.1)

| Exigences | Guides pilotes | Recette future |
|---|---|---|
| F01/F02/F03 : PNG/JPEG, zoom, validation upload | G11–G13 | AC02/AC03, NF02/NF12 |
| F04 conditionnel/F05 : vrai modèle, Grad-CAM | G05–G10, G11/G12 | AC02/AC04/AC05 |
| F06/F08 : performances, données et limites | G04/G08/G12/G15 | AC06/AC07/AC08/AC11 |
| F07/F09 : exemples autorisés, parcours réel | G02/G10–G13 | AC01/AC02/AC09 |
| F10 : Docker local | G14 | AC10 |
| F11/F12 : DICOM UI/réglages P1 | G01/G11/G12/G13 | Tests spécifiques avant activation ; DICOM Data reste requis si source DICOM |
| F13/F14/F15 : abstention/PDF/statistiques P1 | G08/G10/G12/G15 | Seuil sur validation, export non clinique, mesures réelles |
| F16 : extensions P2 | Renvois uniquement | Hors recette MVP |
| F17 : mise en ligne conditionnelle | G14/G15 | AC14, HTTPS/droits/capacité ; repli local indépendant |
| Clôture et externe conditionnel | G08/G13/G15 | AC12/AC13 ; pas de revendication sans mesure indépendante |

G14 : contexte API à la racine du dépôt avec `backend/Dockerfile` et `.dockerignore` racine ; contexte web `frontend/` avec `frontend/Dockerfile` et `frontend/.dockerignore`. Aucun Dockerfile supplémentaire à la racine. G11/G12 ne chargent jamais les manifestes privés ; G13 contrôle aussi les erreurs partielles et l'absence de mock en release.

## 6. Répartition de travail, coordination et contrôle d'intégration

| Responsable | Guides principalement pris en charge | Contrat piloté | Validation croisée |
|---|---|---|---|
| **M1 — Medical Data Engineering** | G01–G04 | `data_schema.md` | M2 vérifie Dataset/tenseurs, M3 vérifie restrictions d'accès et exemple public |
| **M2 — Medical AI Engineering** | G05–G10 ; coordination légère des revues | `model_contract.md` | M1 vérifie labels/splits et M3 le chargement/inférence/API ; rôle nominal à confirmer par l'équipe |
| **M3 — Full Stack Engineering & déploiement** | G11–G14 | `api_contract.md` | M2 vérifie scores/Grad-CAM et M1 la sûreté des exemples et métadonnées |
| **Tous, collégialement** | G15, relecture des 15 guides et contrôle de clôture | Approbation des 3 contrats | Chacun peut étudier les 3 domaines ; aucune partie ignorée |

**Responsabilité partagée sans blocage de progression documentaire :** les producteurs écrivent des interfaces stables ; les consommateurs relisent les schemas avant de programmer ; les tests futurs commenceront sur fixtures synthétiques et mock identifié, puis seront rejoués avec données/poids permis. En réalisation, zéro mock de prédiction dans la release. En cas de désaccord, enregistrer un point ouvert avec décision impactée et ne pas modifier la source de vérité.

## 7. Critères de validation de l'index puis de l'étape 6

### 7.1 Pour valider **uniquement cet index**

- [x] Les 15 guides ont des noms, objectifs, dépendances, pilotes/relecteurs, priorités et chemins V1.1 explicites.
- [x] Les contrats Data → IA → API ont chacun une cible, une portée, un ordre de rédaction et une **validation indépendante**.
- [x] Plans A/B/C, externe isolé, labels provisoires et droits conditionnels sont fidèles aux choix antérieurs.
- [x] Budget 0 DH/100 Go = **65 + 3 + 7 + 7 + 8 + 7 + 3 Go**, Parquet et stockage sans duplication systématique conservés.
- [x] P0/P1/P2, six routes, six artefacts, Docker local et qualité/tests sont couverts.
- [x] Trois copies finales reçues et cohérence des 38 IDs contrôlée ; comparaison Git restante signalée, sans réécriture ni ratification nouvelle.
- [x] Dépendances G05/G06 → contrat IA → G07 explicites, G09 → G10 sans cycle, chemins Docker conformes.
- [x] Programme de mathématiques, dimensions et exercices IA détaillé et pédagogie sans répétition approuvés.
- [x] Aucune commande de réalisation exécutée, aucun code applicatif ni contrat complet généré prématurément.
- [x] **Approbation explicite** de `06_index_guides.md` recueillie avant G01.

### 7.2 Pour clôturer **plus tard** l'étape 6

- [ ] **15/15 guides** complets avec les 20 rubriques, ressources officielles vérifiées, exercices, commandes futures, tests non exécutés et prompts ; approbations individuelles consignées.
- [ ] **3/3 contrats** complètement spécifiés, cohérents et approuvés séparément par producteurs/consommateurs, avec conditions d'audit préservées.
- [ ] Index, modèles de noms et chemins, mapping conditionnel, géométrie Grad-CAM, formats des erreurs et gestion des versions reconciliés transversalement.
- [ ] Vérification des 38 décisions et de l'arborescence V1.1 à partir des **versions canoniques** ; divergences Git signalées et résolues ou classées bloquantes.
- [ ] Aucune métrique, licence, taille, exécution, compatibilité, image ou accès n'est présenté comme prouvé sans preuve.
- [ ] `docs/management/DECISIONS.md` et `docs/management/STATUS.md` mis à jour **dans le dépôt après contrôle/synchronisation et validation**, pas par écrasement de copies obsolètes ; documents de référence réimportés si nécessaire.
- [ ] **Validation explicite finale de l'étape 6** ; étape 7 non démarrée sans accord. Les vrais tests de compatibilité restent à l'étape 10, audit à l'étape 11, reconfirmation J1.

## 8. Questions ouvertes et risques de cohérence

1. **Synchronisation documentaire (priorité avant clôture) :** copies consolidées reçues et contrôlées ; l’ancien blocage de réception est levé. Comparer encore la version Git réelle avant déplacement/édition ; ne pas écraser les historiques.
2. **Définitions des labels :** la classe d'« absence d'anomalie annotée » ne signifie pas santé confirmée ; compatibilité RSNA/CheXpert/VinDr et co-occurrences non vérifiées, mapping final différé.
3. **Test externe :** VinDr entier écarté du développement, partition officielle consensus candidate pour évaluation finale ; accès, groupes, labels et droits à confirmer. PadChest requiert décision et accès propres.
4. **Paramètres techniques :** patch versions, CUDA, codecs, plafond upload/temps/concurrence, latence et déploiement public sont hypothèses/propositions, à éprouver étape 10 sans consommation ni installation à ce stade.
5. **Fichiers/noms :** G01–G15 approuvés ici comme noms canoniques ; si un guide homonyme est déjà présent dans le Git réel, comparer avant création pour éviter tout écrasement.

## 9. Progression et bilan de cette session

**Étapes 0–5 :** validées *documentairement selon la confirmation utilisateur*, synchronisation Git non vérifiée.  
**Étape 6 :** index **1/1 V1.1 validé définitivement** ; guides **0/15** ; contrats **0/3** ; clôture **non validée**.  
**Fichier révisé dans cette session :** `docs/preparation/06_index_guides.md` uniquement (copie de livraison dans `/mnt/data/docs/preparation/06_index_guides.md`).  
**Décisions modifiées :** aucune. **Tests effectués :** aucun test technique du projet. Contrôles de cohérence du document uniquement. **Vérifications documentaires :** comparaison de V0.1 avec les trois pièces reçues, contrôle des 38 IDs, priorités, plans, dépendances, chemins et exemples mathématiques ; références 02–05 et V3 conservées de la préparation précédente. Vérification Git/accès réels non effectuée.  
**Blocage documentaire restant :** commit Git et accords individuels non attestés ; copies consolidées reçues, réception n’est plus bloquante. Aucun registre modifié ; proposition de mise à jour STATUS : étape 6 en cours, index V1.1 validé, 0/15 guides, 0/3 contrats, 5/11 étapes validées. DECISIONS : conserver 38 décisions sans ajout ni modification. Appliquer ces mises à jour localement après comparaison et validation.  
**Prochaine action :** validation explicite de la porteuse reçue ; production de G01 seulement. Accord individuel des autres membres non attesté.

## 10. Prompt pour la prochaine sous-étape (à envoyer après validation)

> Je valide explicitement `docs/preparation/06_index_guides.md` V1.1 comme index de l'étape 6. Consulte les décisions consolidées et l'arborescence V1.1 ainsi que cet index ; utilise les trois copies consolidées reçues et signale toute divergence avec Git. Prépare **uniquement G01 — Imagerie médicale, radiographies thoraciques et DICOM**, dans `docs/guides/G01_imagerie_dicom.md`, en respectant les 20 rubriques, la pédagogie progressive, les calculs de dimensions et mémoire, le traitement DICOM du pipeline Data, la protection des données et le statut non clinique. Utilise des ressources officielles vérifiées et des exemples fictifs, sans installer, télécharger, coder, tester ni développer. Fournis le Markdown complet téléchargeable, les limites, la progression et le prompt G02 ; attends ma validation de G01.


## Validation finale consignée

Validation explicite de la porteuse du projet reçue après révision V1.1 : index approuvé. Aucun changement de fond ni nouvelle décision ; les 38 décisions restent inchangées. Les cases de §7.1 attestent la validation documentaire, pas les tests techniques ni l’accord individuel des autres membres. Les compteurs §9 sont ceux du jalon index, non ceux des sessions ultérieures. G01 est autorisé ; G02 attend sa validation.

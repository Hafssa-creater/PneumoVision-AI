# 05 — Structure du repository | PneumoVision AI

**Version : V1.1 finale — validée explicitement par la responsable le 27 novembre 2026**  
**Date : 27 novembre 2026**  
**Chemin Git cible :** `docs/preparation/05_structure_repository.md`  
**Phase :** préparation 5/11. Aucun code applicatif, aucune installation, commande CMD de projet, acquisition, entraînement ou test technique exécuté.

## 1. Référentiel et périmètre

Les six pièces réimportées ont été lues : conception fonctionnelle V1.1 finale (01), architecture V1.1 finale (02), catalogue V1.1 final (03), solutions V1.1 finales (04), DECISIONS et STATUS consolidés après l'étape 4. Le document 05 V0.9 est remplacé par la présente proposition, sans écraser sa copie historique. Les instructions, prompts, roadmap et dossier V3 restent les références de cadrage. Les mentions anciennes de documents manquants dans 02–04 et les registres sont historiques : la copie 01 désormais reçue confirme F01/F02/F11/F12. La correspondance avec le commit Git effectivement courant reste à vérifier, sans prétendre à une synchronisation automatique.

Objectif : monorepository pour trois membres et 14 jours, architecture monolithe modulaire, travail hors ligne Data/entraînement/évaluation et runtime web + API/inférence. Budget 0 DH, stockage cible 100 Go, aucune dépense sans accord. Prototype de recherche uniquement ; aucun diagnostic, aucune donnée clinique privée en démo publique. Les classes, accès, licences, compatibilités et mesures restent conditionnels.

Les nouveaux choix de structure ci-dessous sont validés documentairement à l’étape 5 (S05-01 à S05-07), sans modifier les 31 décisions antérieures. Un package Python commun évite de réécrire le moteur dans FastAPI ; un monorepository facilite les PR contractuelles atomiques. Des dépôts séparés ou microservices ajouteraient synchronisation, versions et exploitation sans bénéfice MVP démontré.

## 2. Arborescence finale validée

Légende : M = indispensable au MVP ou à sa préparation ; C = conditionnel ; P1 = amélioration ; G = généré/privé hors Git. Les propriétaires M1/M2/M3 s'appliquent par héritage aux descendants sauf précision ; T = équipe. Les chemins sont des cibles futures, pas des fichiers créés. Les fichiers 06–11 et guides ne seront rédigés qu'aux étapes correspondantes. Les répertoires générés peuvent être absents jusqu'à leur usage.

```text
PneumoVision-AI/
  README.md                         M T  index, démarrage et limites
  PROJECT_INSTRUCTIONS.md           M T  méthode de travail
  PROMPTS.md                        M T  prompts de session
  CONTRIBUTING.md                   M T  collaboration
  LICENSE                           C T  licence du code après revue
  .gitignore                        M T  exclusions
  .dockerignore                     M M3 filtre contexte API racine
  .env.example                      M M3 variables non sensibles
  pyproject.toml                    M M2 package et réglages pytest
  docker-compose.yml                M M3 services web et api
  docs/
    management/                     M T
      DECISIONS.md                  registre canonique
      STATUS.md                     état, preuves et blocages
    references/                     M T
      PneumoVision_AI_Dossier_de_conception_V3.pdf
      README.md                     index des références et liens officiels
    preparation/                    M T
      00_roadmap.md
      01_conception_fonctionnelle.md
      02_architecture_technique.md
      03_catalogue_datasets.md
      04_solutions_techniques.md
      05_structure_repository.md
      06_index_guides.md
      07_ressources.md
      08_programme.md
      09_accompagnement_chatgpt.md
      10_environnement.md
      11_audit_preparation.md
    contracts/                      M T
      data_schema.md               M1 pilote, M2 consommateur
      model_contract.md            M2 pilote, M3 consommateur
      api_contract.md              M3 pilote, M2 relecteur
    guides/                         M T G01–G15 (index à l'étape 6)
    dataset_card.md                 M M1 synthèse diffusable
    model_card.md                   M M2 synthèse diffusable
    deployment.md                   M M3 local et distant conditionnel
  requirements/                     M M2/M3
    core.in                         NumPy, Pillow, dépendances communes
    research.in                     core + Data, IA, évaluation, notebooks
    serve.in                        core + runtime API/inférence
    constraints.in                  familles et contraintes communes
    locks/                          résolutions OS/profil à l'étape 10
  configs/
    data.yaml                       M M1 paramètres de sélection
    labels.yaml                     M M1 mapping candidat versionné
    train_baseline.yaml             M M2 E1
    train_densenet.yaml             M M2 E2/E3/E4
    evaluation.yaml                 M M2 protocole et métriques
    preprocess.yaml                 M M1/M2 recette canonique de recherche
  data/                             G M1 stockage privé
    bronze/
      rsna/<source_release>/        originaux et annotations
      chexpert/<source_release>/    C complément
      vindr_cxr/<source_release>/   C externe uniquement
      padchest/<source_release>/     C alternative approuvée
      archives/                     archives nécessaires / transit
    metadata/
      bronze_inventory.parquet
      access_register.parquet
      storage_budget.csv
      audits/                       preuves privées, droits et contrôles
    silver/
      manifests/<revision>/manifest.parquet
    gold/
      <dataset_release_id>/
        manifest.parquet            partition interne + colonne split
        external_manifest.parquet   C accès évaluateur séparé
        release.json                versions, hashes et plan
        checksums.sha256
    cache/                          dérivés bornés
    tmp/                            transit temporaire
  notebooks/
    01_data_eda.ipynb               M M1
    02_data_quality.ipynb           M M1
    03_cnn_baseline.ipynb            M M2
    04_densenet_transfer.ipynb       M M2
    05_evaluation_gradcam.ipynb      M M2 développement uniquement
  src/
    pneumovision/                   M package commun
      __init__.py
      data/                         M M1
        __init__.py
        ingest.py                   inventaire et provenance
        validate.py                 qualité, groupes et doublons
        harmonize.py                Silver, exclusions et labels
        split.py                    Gold et gel des partitions
        dataset.py                  lecture paresseuse PyTorch (M1/M2)
      models/                       M M2
        __init__.py
        baseline.py                 CNN
        densenet.py                 transfert et fine-tuning
      training/                     M M2
        __init__.py
        train.py                    train + validation, checkpoint
      evaluation/                   M M2
        __init__.py
        evaluate.py                 test interne/externe après gel
        metrics.py                  calculs partagés avec validation
      inference/                    M M2
        __init__.py
        preprocessing.py            décodage/transforms partagés
        loader.py                   vérification et chargement bundle
        predictor.py                logits/scores et statuts
      explainability/               M M2
        __init__.py
        gradcam.py                  carte et géométrie
  scripts/                          M interfaces CLI fines
    prepare_data.py                 M1
    freeze_splits.py                M1
    train_model.py                  M2
    evaluate_model.py               M2
    export_model.py                 M2
  artifacts/                        G M2
    runs/<run_id>/                  checkpoints de travail, historique,
                                    configuration, métriques et figures
    releases/<model_version>/
      model.pth
      model_config.json
      preprocess.json
      metrics.json
      provenance.json
      checksums.sha256
  backend/                          M M3
    Dockerfile
    app/
      __init__.py
      main.py
      core/
        __init__.py
        config.py                   paramètres, limites, CORS
        errors.py                   erreurs et logs non sensibles
      api/
        __init__.py
        routes.py                   six endpoints
      schemas/
        __init__.py
        prediction.py               requêtes/réponses
        metadata.py                 disponibilité, exemples, métriques
        errors.py                   enveloppe commune
      services/
        __init__.py
        upload_validation.py
        inference.py
        explainability.py
        model_registry.py
        public_metadata.py
    demo/                           G exemples autorisés et index privé
  frontend/                         M M3
    Dockerfile
    .dockerignore
    nginx.conf                      fichiers statiques et proxy
    package.json
    package-lock.json
    index.html
    tsconfig.json
    vite.config.ts
    public/                         assets génériques seulement
    src/
      main.tsx
      App.tsx
      pages/
        HomePage.tsx
        AnalyzePage.tsx
        PerformancePage.tsx
        AboutPage.tsx
      components/
        Upload.tsx
        Viewer.tsx
        Scores.tsx
        Heatmap.tsx
        Warning.tsx
      api/client.ts
      types/api.ts
      styles/index.css
      test/
        setup.ts
        AnalyzePage.test.tsx
        Viewer.test.tsx
        api.test.ts
  tests/                            M T pytest
    conftest.py
    fixtures/                       synthétiques non médicales
    data/                           M1
      test_manifest.py
      test_splits.py
      test_pixels.py
    models/                         M2
      test_shapes.py
      test_preprocessing.py
      test_artifact.py
      test_gradcam.py
      test_metrics.py
    api/                            M3
      test_routes.py
      test_uploads.py
    integration/                    T
      test_pipeline.py
      test_release.py
  reports/                          M T synthèses approuvées
    results_summary.md
    figures/                        C figures diffusables seulement
    presentation/                   C soutenance
  .github/
    pull_request_template.md        M T
    workflows/ci.yml                M M3 CPU, sans données privées
```

### 2.1 Arbitrages et absence de doublons

- `docs/management/` devient l'unique emplacement canonique validé pour DECISIONS et STATUS. Déplacer avec Git après revue, conserver historique et corriger tous les liens (README, PROMPTS, instructions et roadmap) via une PR approuvée ; ne pas maintenir deux registres concurrents. Les références aux anciens chemins dans les documents historiques restent des références historiques. Le déplacement n'est pas effectué ici.
- `docs/references/` contient le PDF V3 historique et un index de liens, pas une copie des quatre documents validés ni de données sous DUA. Si le PDF est déjà présent ailleurs, déplacer après accord plutôt que dupliquer ; vérifier droits avant versionnement.
- `pyproject.toml` est retenu pour déclarer le package `pneumovision` sous `src/`, sa configuration de build et pytest ; pas de second catalogue de versions Python. Les fichiers `.in` et locks sont la source de dépendances ; installation du package sans résolution redondante après installation du profil. Pas de Poetry/Conda imposé. Alternative sans packaging : PYTHONPATH explicite, moins fiable entre notebooks et Docker ; non préférée.
- `src/pneumovision/evaluation/` séparé de training, sans nouveau service ni environnement. La validation d'époque peut appeler `metrics.py` mais jamais le lecteur externe. Le script d'évaluation finale n'est pas appelé par train.
- Deux `.dockerignore` nécessaires car deux contextes distincts (racine et frontend). Pas de troisième contexte backend autonome qui obligerait à recopier `src`.
- `configs/preprocess.yaml` décrit la recette de recherche ; `preprocess.json` est le snapshot immuable exporté de cette recette. Pas de second fichier `inference.yaml` redéfinissant les mêmes transformations. `metrics.json` est la référence de la release ; les rapports ne reproduisent que des agrégats approuvés, pas les fichiers bruts.
- Pas de `requirements.txt` backend indépendant ; pas de dossier `exports`, `best_model.pth` de livraison, dossiers physiques `train/val/test` d'images, DB, broker, microservice IA, DVC ou MLflow obligatoires.

## 3. Responsabilités, entrées, sorties et dépendances

| Bloc / chemins | Entrée | Sortie | Producteur → consommateur / revue |
|---|---|---|---|
| docs/management, preparation, contracts, references | décisions, références, preuves | documentation versionnée | T ; revue croisée |
| configs/data, labels ; src/data/ingest, validate | fichiers et annotations autorisés, droits | inventaire Bronze, QC, groupes | M1 → M1/M2 |
| harmonize, split, prepare_data, freeze_splits | QC et mapping audité | Silver puis Gold figé et Dataset Card | M1 → M2 |
| dataset, preprocessing | chemins privés et recette | tenseurs, cibles, géométrie | M1/M2 → training/inference ; aucun code dupliqué |
| models, training, train_model, configs/train* | Gold train/val, paramètres | runs, checkpoints, métriques validation | M2 ; M1 vérifie splits |
| evaluation, evaluate_model, configs/evaluation | modèle/protocole gelés + tests autorisés | métriques, effectifs et limites | M2 évaluateur, M1 contrôle accès ; M3 reçoit agrégats |
| explainability, inference, export_model | même recette, poids retenus, droits | bundle six fichiers, scores et carte | M2 → M3 |
| backend core, api, schemas, services | multipart admissible, bundle read-only | JSON et erreurs, métadonnées publiques | M3 → UI ; M2 révise |
| frontend pages/components/api/types/styles | API et aperçu local autorisé | interface, états et avertissements | M3 ; M2 vérifie scores/carte |
| requirements, pyproject, notebooks | références 04, package | environnements résolus et démonstrations pédagogiques | M2/M3, M1 vérifie codecs |
| tests et CI | fixtures synthétiques, contrats | preuves reproductibles de tests | propriétaire du module + revue tierce |
| Dockerfiles, Compose, nginx | sources runtime, locks, artefact approuvé | web + api local ; distant conditionnel | M3 ; T valide sécurité |
| reports | agrégats vérifiés, docs et résultats autorisés | rapport et soutenance | T ; M2 vérifie chiffres |

Les rôles sont ceux de D09 : M1 Data, M2 IA et coordination légère proposée (affectation individuelle non attestée), M3 Full Stack/déploiement. Tous participent aux contrats et à la recette. Aucun navigateur ni backend ne lit Bronze/Gold. Le backend délègue le calcul à `pneumovision.inference` et `pneumovision.explainability` ; pas de boucle d'entraînement HTTP. M1 remet les manifestes via stockage autorisé, jamais par GitHub ou ChatGPT. M2 remet le bundle par canal approuvé. M3 démarre avec mock explicitement identifié, interdit en release. Les dates sont jalons cibles, non exécutions : J1 contrats approuvés, J2 échantillon autorisé ou fixtures, J4 première source, J6–8 plan et gel, J9–12 bundle et intégration, J13–14 recette/soutenance. Date de départ des 14 jours à fixer étape 8.

## 4. Données : Parquet, stockage et plans

Bronze conserve une copie des originaux admissibles (source/version, SHA-256, licence) ; l'inventaire et les audits de métadonnées résident dans `data/metadata/`. Silver enrichit les références avec projection, dimensions, qualité, photométrie, labels originaux, candidats harmonisés et raisons d'exclusion. Gold fige des références Bronze et le protocole : manifeste interne Parquet avec `split`, manifeste externe séparé si admissible, release et hashes. Aucun pixel binaire dans Parquet ; pas de copie d'images Silver/Gold. Le manifeste externe est sous contrôle d'accès distinct : répertoire logique seul ne garantit pas l'isolation ; le compte d'entraînement ne doit pas y accéder. Les chemins indiqués sont relatifs à une racine privée configurable. Le cache, si utile, est reconstruit à partir de hash source + version/paramètres de prétraitement, borné à 7 Go avec purge contrôlée (LRU/TTL). Les originaux sont immuables ; ne pas effacer un original requis.

**Parquet est le format principal obligatoire** des inventaires, Silver et Gold, y compris partitions logiques. CSV uniquement pour annotations originales fournies par les sources, inspection/export complémentaire explicitement autorisé et tableau de budget ; jamais un deuxième manifeste canonique. Les registres sensibles restent privés même s'ils sont tabulaires.

| Poste | Enveloppe cible | Emplacement / règle |
|---|---:|---|
| Bronze et archives | 65 Go | `data/bronze/`, archives et extraction simultanées comptées |
| Manifestes et audits | 3 Go | `data/metadata`, Silver et Gold |
| Cache | 7 Go | `data/cache`, temporaires de décodage imputés ici |
| Artefacts IA | 7 Go | `artifacts/runs`, releases et sorties expérimentales |
| Python | 8 Go | venv, caches packages attribuables |
| Docker | 7 Go | couches, images, volumes et part WSL attribuable |
| Réserve | 3 Go | non consommée sans approbation |
| **Total** | **100 Go** | plafonds validés, aucune mesure réelle |

Comptabiliser aussi les autres petits fichiers du projet et l'empreinte Node/build, sans créer une enveloppe supplémentaire : mesurer à l'étape 10 et soumettre un arbitrage si les postes ne permettent pas de tenir le plafond global (ne pas consommer la réserve sans accord). Les temporaires d'acquisition comptent dans Bronze, y compris archive en transit. Relever poste, limite, mesure, date, preuve, responsable, action dans `storage_budget.csv`. Alertes 80 Go revue, 90 Go blocage copies non essentielles, 100 Go arrêt des ajouts ; respecter aussi chaque plafond. Mesurer pics, espace libre global, couches partagées sans double comptage. Réduire sous-ensemble train, cache, runs avant de sacrifier externe. Ne pas lancer de prune Docker global. Aucun abonnement ni GPU payant sans accord ; quotas gratuits non garantis.

### 4.1 Plans validés (03 §5 ; P3-1 à P3-6)

| Plan | Développement | Test | Expériences et conclusion |
|---|---|---|---|
| A prioritaire | RSNA + CheXpert ou complément compatible approuvé | interne + externe réservé, VinDr de préférence | E1–E5 si admissibles ; comparaison mono/multi à protocole comparable |
| B | RSNA seul | interne + externe indépendant compatible | E1–E3 + E5 ; E4 reportée ; transfert mono-source seulement |
| C | RSNA seul | interne groupé | E1–E3 ; E4/E5 reportées ; aucune généralisation externe démontrée |

VinDr entièrement exclu du développement, y compris train officiel ; seul test officiel consensus envisagé (3000 maximum avant critères préspécifiés). PadChest externe alternatif si autorisé et compatible, jamais les deux rôles ; NIH non indépendant de RSNA. A→B si complément inaccessible/incompatible/coûteux mais externe admissible ; A/B→C seulement si aucun externe admissible à temps après alternatives. RSNA non admissible → arrêt expérimental, mock synthétique technique uniquement, MVP IA incomplet. Vérifier droits, fichiers/labels, groupes, indépendance, pic disque, sécurité (gates de 03). Décision d'équipe datée avant gel, preuve et impact E1–E5 ; après gel nouvelle version et nouveau test vierge si nécessaire. Jamais de bascule sur performances du test.

Mapping C0 absence d'anomalie annotée, C1 opacité cible, C2 autres anomalies : provisoire, pas d'équivalence automatique RSNA/CheXpert/VinDr ; incertains/non mentionnés/conflits exclus du premier entraînement. Audit population adulte AP/PA, labels, cooccurrences, groupes patient, hashes exacts et proches ; incertitude patient documentée. Le mapping externe est appliqué par évaluateur selon protocole préfigé, sans retour pour ajuster modèle ou seuil. Respecter splits officiels requis. Les quotas et seuils numériques de 03 restent des propositions, non figés.

## 5. Dépendances et environnements (04 §§7–8)

Python 3.12 et Node 24 LTS sont références validées documentairement. Couple torch/torchvision 2.14.x/0.29.x ; CUDA 12.6 candidate si pilote/wheel compatibles ; CPU obligatoire sur même paire ; 2.13.x/0.28.x seulement si incompatibilité démontrée, revue sécurité et test de rechargement. Python 3.11 ou Node 22 LTS uniquement en secours documenté. Aucun patch ni lock réel inventé.

| Fichier/profil | Contenu / règle |
|---|---|
| core.in | NumPy, Pillow, torch/torchvision (paire commune, binaire résolu par profil) |
| research.in | core + pandas, PyArrow, pydicom, codecs ciblés, scikit-learn/SciPy, matplotlib et outil notebook minimal ; pytest/httpx si tests API locaux |
| serve.in | core + FastAPI, Pydantic v2, Uvicorn, python-multipart ; pydicom/codecs uniquement si DICOM UI P1 activée |
| constraints.in | contraintes communes issues de 04, pas de versions contradictoires ; Starlette résolue par FastAPI |
| locks/ | futurs `windows-research-cpu.txt`, `linux-serve-cpu.txt`, profil research CUDA par OS seulement si nécessaire ; un lock par combinaison réellement utilisée, avec versions et provenance des wheels, hashes lorsque réalisables |
| package.json/lock | React, React DOM, Vite, TS, Tailwind et plugin alignés ; Vitest et RTL en devDependencies ; Recharts seulement si justifié |
| pyproject.toml | package et pytest, sans recopier les contraintes ; installer package sans redéclencher résolution |

M3 peut utiliser localement le même venv research avec les dépendances serve ajoutées par un lock de combinaison résolu (pas de mélange de locks incompatibles), ou un seul profil serve s'il ne fait pas de recherche. Pas de venv par notebook, ni d'environnement global modifié. Un venv CPU/CUDA à la fois sur poste si possible ; changement de profil contrôlé. Docker runtime CPU ne contient ni pandas/PyArrow/scikit-learn ni outils d'entraînement si non requis par inference ; métriques lues en JSON, pas recalculées par API. Si code partagé importe Data hors ligne, séparer les imports pour préserver le runtime minimal. OpenCV headless seulement si justifié, codecs d'après inventaire de syntaxes. Les familles exactes de 04 restent la référence, résolution et contrôle sécurité à l'étape 10.

| Milieu | Usage | Anti-duplication et sécurité |
|---|---|---|
| Windows | IDE, QA et développement, GPU local admissible en priorité | un venv commun par poste, chemins relatifs, CPU si GPU absent, Node uniquement si nécessaire |
| Colab | GPU conditionnel | notebook mince, commit Git identifié, comparer runtime installé au lock, transférer uniquement sous-ensemble autorisé et nécessaire |
| Kaggle | alternative conditionnelle | données autorisées attachées read-only, notebook/sorties privés, compte individuel, pas de copie inutile |
| Docker | web statique et API CPU | deux services, aucun Bronze/Gold monté, bundle et démo autorisés read-only |

Un seul lieu d'entraînement par expérience ; noter OS, versions, device, seed, commit, durée et droits. Le cloud ne doit jamais recevoir des données non autorisées ; accès, quotas, politique région et coûts à vérifier, unknown = interdit pour diffusion. Copies cloud temporaires uniquement sur autorisation et selon rétention, pas de synchronisation automatique Drive/GitHub. Externe évalué dans environnement séparé autorisé. Ordre calcul : GPU local admissible → Colab/Kaggle autorisés → CPU + réduction raisonnée selon A/B/C. Les notebooks servent à explorer et comprendre, importent package et scripts, pas de logique canonique ou de secrets ; nettoyer sorties sensibles avant commit. Les notebooks de développement n'ouvrent pas le test final. Ne pas copier venv entre OS. Étape 10 : résoudre locks et vérifier wheels, CUDA, codecs, RAM/VRAM, disque, Node et Docker ; aucun test effectué ici.

## 6. Contrats d'intégration et calendrier

A02-07 : conventions ci-dessous sont les références provisoires approuvées, non des schémas exécutables définitifs. Les trois fichiers seront **rédigés intégralement à l'étape 6**, avec les guides correspondants (G01–G04 Data, G05–G10 IA, G11–G13 API/UI), puis soumis à validation explicite commune avant clôture de l'étape 6. Calendrier validé de cette V1.1, conforme à 04 §11 (étapes 5/6) et roadmap (contrats approuvés J1). Étape 10 vérifie compatibilité environnement, étape 11 audite les contrats, J1 confirme versions et signatures avant intégration réelle. Les règles de mapping, seuils et valeurs dépendant d'audit restent marquées conditionnelles, puis gelées après preuves avant entraînement/test selon leurs gates. Ne pas créer les trois fichiers aujourd'hui. Tout changement de schéma après validation nécessite avenant, version, impact, tests contractuels et accord des producteurs/consommateurs.

### 6.1 Data → IA : data_schema.md

Parquet typé, une ligne par image admissible ou auditée selon zone ; image_id pseudonyme stable, source et release, dimensions entières, patient_group_id nullable et niveau de confiance, identifiants d'étude/source seulement si permis, chemin relatif privé, original_label(s), label_provenance, harmonized_label_candidate nullable avant audit, harmonized_label nullable, label_status explicite, projection AP/PA/autre/inconnu, age_status, source_sha256/checksum, pixel_hash si autorisé, mapping_version, preprocess_version, split_version, dataset_release_id, license_ref, usage_policy, exclusion_reason, external_test_locked, boxes/boxes_uri optionnels si droits et référentiel de coordonnées documenté.

Les variantes de noms `image_path`/`image_uri_private`, `original_label`/`original_labels`, `checksum_sha256`/`source_sha256` et les statuts de 02 §8.1 et 03 §2.2 doivent être réconciliés dans le contrat de l'étape 6, sans maintenir deux colonnes synonymes. États proposés de référence : confirmed, uncertain, conflict, excluded, pending ; unknown et non_comparable à expliciter sans rabattement sur C0. `split` = train, val, test_internal, test_external, excluded. Pas de traversée de chemin, doublon connu entre splits, groupe connu partagé ou source externe dans train/val. Parquet et hashes contrôlés ; droits vérifiés ; tests nullabilité, types, unicité, groupes, source, intégrité, résolution de chemin et détection fuite. Dataset PyTorch produit image [3,224,224], cible entière si admissible et métadonnées minimales non identifiantes ; batch [B,3,224,224] float32. Pas de cible opérationnelle avant audit.

### 6.2 IA → Backend : model_contract.md

Emplacement canonique **`artifacts/releases/<model_version>/`** (02 §4.3, 04 §9.1). Six fichiers obligatoires de livraison :

| Fichier | Contenu |
|---|---|
| model.pth | state_dict approuvé, sans optimiseur ni objet arbitraire |
| model_config.json | architecture, model_version, num_classes, ordre des classes, mapping_version, poids initiaux et couche Grad-CAM |
| preprocess.json | version, photométrie/décodage, resize/interpolation, normalisation, géométrie |
| metrics.json | mesures réelles, source/split/protocole/date/effectifs ou statut non évalué |
| provenance.json | commit, dataset release, split/mapping, seed, versions et droits |
| checksums.sha256 | SHA-256 des cinq autres fichiers (pas d'auto-hash) |

M2 exporte le meilleur checkpoint sélectionné sur validation sous `model.pth` ; conserver meilleur et dernier de reprise seulement si utiles. Le bundle est immuable une fois publié, pas de modification de métrique en place : nouvelle version si mise à jour nécessaire. Vérifier provenance, droits, hashes, versions, ordre labels, dimensions et config ; hash seul ne prouve pas origine. Charger une seule fois, mode sûr `weights_only=True` si compatible ; aucun poids utilisateur. Backend lecture seule, pas de données de recherche. `predict(image)` → logits/scores/status ; `generate_gradcam(image,class_index)` → carte + geometry. Entrée [1,3,224,224] → [1,3] logits, softmax et CrossEntropyLoss seulement si exclusivité validée. DenseNet121 tête Linear(1024,3), CNN baseline, E2 gel puis E3 dernier bloc fine-tuning ; poids ImageNet nommés explicitement (IMAGENET1K_V1). Prétraitement identique validation et inférence, augmentation train seulement, affichage isolé. Prédiction sans gradients ; Grad-CAM passe avec gradients nécessaires, même image/modèle/classe et géométrie alignée. Tests dimensions, mauvais hash, ordre labels, mode eval, équivalence preprocessing, carte et échec sûr. Abstention P1 sur validation uniquement. Scores non cliniques et Grad-CAM non localisation validée.

### 6.3 Backend → Frontend : api_contract.md

| Route | Requête | Réponse de référence |
|---|---|---|
| GET /health | aucune | status processus sans secrets |
| GET /ready | aucune | readiness incluant modèle réellement disponible ; 503 si non prêt (détail à geler) |
| GET /api/v1/model-info | aucune | modèle, version, classes, limites, disponibilité |
| POST /api/v1/predict | multipart/form-data, champ **file**, option Grad-CAM | request_id, status, predicted_class, scores ordonnés, model_version, mapping_version, preprocess_version, heatmap facultative, warning |
| GET /api/v1/metrics | aucune | métriques réelles et provenance ou not_available |
| GET /api/v1/examples | aucune | liste d'exemples explicitement autorisés |

Option Grad-CAM : nom, type, valeur par défaut, format heatmap et géométrie à fixer au contrat ; préférer représentation encodée bornée plutôt que stockage persistant, sans imposer un format nouveau. Exemple non calculé : `{"request_id":"example-only","status":"ok","predicted_class":null,"scores":null,"model_version":"example-only","mapping_version":"pending-label-audit","preprocess_version":"pending","heatmap":null,"warning":"Prototype de recherche — pas de diagnostic"}`. Cet exemple n'est jamais une réponse réelle de succès. En production absence modèle/erreur → réponse d'erreur, absence carte → statut partiel explicite, pas de score arbitraire. L'absence de heatmap ne signifie pas absence de maladie.

| HTTP | Convention de 02 §6.2 / 04 |
|---|---|
| 400 | demande mal formée/fichier invalide |
| 413 | taille au-delà de la limite |
| 415 | média non supporté |
| 422 | contenu/projection/dimensions non pris en charge |
| 429 | quota/concurrence dépassé selon contrat |
| 503 | modèle/service indisponible |
| 500 | erreur interne masquée |

Enveloppe commune `{"error":{"code":"...","message":"..."},"request_id":"..."}` ; les conventions 415/422, 429, 500 sont les propositions de référence à formaliser, pas un nouveau contrat définitif. Définir également validation FastAPI par défaut, timeout, erreurs proxy, statut partiel, champs nullables, bornes taille/octets/pixels/concurrence. OpenAPI aligné Pydantic/TypeScript, pas de route d'entraînement ni de stockage. ID requête aléatoire non dérivé du patient. Tests des six routes, champ file, format, codes/enveloppe, modèle indisponible, absence métriques, exemples filtrés, alignement UI, erreurs partielles et refus mock en release.

## 7. Frontend, sécurité et déploiement

F01 PNG/JPEG autorisés P0 ; F02 aperçu et zoom simple P0 ; F03 validation serveur P0 ; F04 classification réelle conditionnelle ; F05 Grad-CAM P0 ; F06 performances P0 ; F07 exemples/avertissements P0 ; F08 données/à propos P0 ; F09 intégration P0 ; F10 Docker P0. F11 DICOM UI P1 et F12 contraste/luminosité avancés P1 ; décodage DICOM côté Data obligatoire si sources DICOM, avec codecs et photométrie vérifiés. F13 abstention, F14 PDF recherche, F15 statistiques/comparaison interactive P1 ; F16 localisation/multilabel/multimodal/PACS P2 ; F17 mise en ligne objectif nominal conditionnel. Les fichiers P1 seront ajoutés aux modules existants seulement après P0 stable (pas de dossiers vides pour extensions).

Frontend : états idle → validating → uploading → processing → success/partial/error ; fetch natif, abort/timeout, pas de retry automatique d'upload sensible. Viewer léger image/CSS/canvas, zoom et alpha alignés, pas de transformation silencieuse du tenseur. Les pages affichent modèle, source/split, date, effectifs, limites ; aucun chiffre inventé. Vitest + React Testing Library obligatoires ; setup et tests dans frontend/src/test, configuration via vite.config.ts si compatible. Playwright conditionnel, sinon recette manuelle documentée. pytest + httpx pour Python ; tests de pixels synthétiques, splits, artefacts, shapes, métriques, API, intégration et release. CI CPU sans dataset, poids restreint, secrets ni sorties privées ; quotas gratuits à vérifier, arrêt des jobs payants. Les tests ne prouvent pas validation clinique.

Docker Compose `web` (build Vite multi-stage et proxy Nginx) + `api` (FastAPI/PyTorch CPU, un worker initial, inférence synchrone bornée). Contexte API racine, Dockerfile backend ; copie explicite uniquement package runtime, backend/app, lock serve et pyproject nécessaires. Contexte web frontend, build npm lock, runtime statique sans node_modules de développement. Artefact approuvé et exemples autorisés montés read-only ; aucune donnée Bronze/Gold, aucun checkpoint expérimental. Proxy même origine, API non exposée directement si possible ; port local proposé 8080 et API interne 8000 à valider étape 10, sans conflit avec autres projets. Health/readiness, utilisateur non root, limites RAM/CPU, temps, concurrence et uploads ; pas de DB/queue, pas de volumes persistants d'uploads. HTTPS obligatoire si public. Objectif indicatif CPU chaud <5 s à mesurer, pas garanti.

Objectif principal : déploiement en ligne uniquement après vérification droits des poids/exemples/cloud, capacité réelle, sécurité HTTPS, limites, coût 0 DH et recette distante. Étudier VM académique autorisée puis options de 04, sans choisir un fournisseur ni engager un coût ici. Docker local reproductible est obligatoire dans tous les plans, indépendant de A/B/C. Si public, exemples explicitement autorisés uniquement si contrôle robuste d'upload impossible ; aucun examen réel patient. Validation MIME/signature/décodage, limites pixels et octets, noms générés, protection traversal/bombes, purge temporaires même en erreur, aucun log image/EXIF/DICOM, pas de réinjection train. Aucun secret dans bundle client. Grad-CAM n'est pas une segmentation.

## 8. Git, conventions et protection

GitHub privé par défaut, code/docs autorisés uniquement. Branches `main` stable, `develop` intégration, `feature/data-*`, `feature/ai-*`, `feature/app-*`, `docs/*`, `fix/*`. PR courtes vers develop, revue par autre membre, tests et preuves, changement de contrat approuvé par parties concernées, promotion vers main aux jalons. Protection branches si disponible gratuitement ; sinon règle d'équipe sans push direct ni force sur branches communes. Réunion courte quotidienne. PR : objectif, chemins, contrat/version, tests exécutés/non exécutés, données/secrets, stockage, droits et relecteur. Git privé n'est pas une autorisation de partage de données sous DUA. CI et GitHub Releases ne publient pas d'images/poids sans droits. Si fuite : couper accès/rotation des secrets, signaler responsable et traiter historique avec procédure approuvée ; gitignore seul ne retire pas un fichier déjà suivi.

Python snake_case, classes PascalCase, TSX composants PascalCase, chemins ASCII sans espaces, noms docs NN_nom et GNN_nom. Versions Git semver (v1.0.0 cible), dataset_release_id (pneumovision_cxr_v1.0.0 exemple), source_release, mapping_version, split_version, preprocess_version, manifest_sha256, model_version et run_id (E01–E05 + identifiant unique). API /api/v1 ; version de contrat et compatibilité notées. Mapping/prétraitement changés → nouvel artefact et tests, sans réutiliser test final pour tuning. `.env.example` : DATA_ROOT, MODEL_DIR, DEMO_ROOT, API_BASE_URL, FRONTEND_ORIGIN, MAX_UPLOAD_MB, MAX_IMAGE_PIXELS, ENABLE_DEV_MOCK=false, limites de concurrence/timeout ; valeurs fictives, chemins locaux configurables, pas de secret ni données nominatives. Les paramètres de sécurité serveur ne sont pas confiés au frontend.

### 8.1 .gitignore proposé (à intégrer après revue, pas à écraser)

```gitignore
/data/
/artifacts/
/backend/demo/
*.dcm
*.dicom
*.nii
*.nii.gz
*.parquet
*.pth
*.pt
*.ckpt
*.onnx
*.safetensors
*.h5
*.zip
*.tar
*.tar.gz
.env
.env.*
!.env.example
*.pem
*.key
*.p12
*.pfx
*credentials*.json
*secret*.json
kaggle.json
.venv/
venv/
__pycache__/
*.py[cod]
*.egg-info/
.pytest_cache/
.mypy_cache/
.ruff_cache/
.ipynb_checkpoints/
.coverage
htmlcov/
node_modules/
dist/
build/
coverage/
*.log
/reports/private/
.DS_Store
Thumbs.db
```

PNG/JPEG et CSV ne sont pas globalement ignorés afin de permettre fixtures synthétiques, assets et agrégats expressément approuvés. **Interdiction de committer des radiographies ou annotations privées hors data**, même si extension non bloquée ; revue du diff et des sorties notebooks obligatoire. Les fichiers Parquet synthétiques de test sont générés à l'exécution plutôt que commités. `docs/references` ne reçoit pas les DUA signés, identifiants ni justificatifs sensibles ; ceux-ci restent en stockage privé contrôlé. Les poids, métriques détaillées, manifestes et données restent hors Git ; seules synthèses autorisées dans reports/docs. Ne pas utiliser git add . sans inspection. Pas de git add -f pour contourner les exclusions. Gitignore ne constitue pas un contrôle d'accès.

### 8.2 .dockerignore racine (contexte API)

```dockerignore
.git
.github
**/.env
**/.env.*
**/*.pem
**/*.key
**/*credentials*.json
**/*secret*.json
**/kaggle.json
data
artifacts
backend/demo
notebooks
reports
docs
frontend
tests
scripts
configs
**/.venv
**/venv
**/__pycache__
**/.pytest_cache
**/node_modules
**/*.pth
**/*.pt
**/*.dcm
**/*.dicom
**/*.parquet
**/*.ipynb
**/*.zip
```

Le Dockerfile copie uniquement les fichiers runtime nécessaires ; aucun `COPY . .` global. Les modules hors ligne exclus de la copie runtime si possible sans casser les imports. Les configs d'inférence sont lues depuis le bundle monté ; pas besoin de copier configs de recherche.

### 8.3 frontend/.dockerignore (contexte frontend)

```dockerignore
.git
node_modules
dist
coverage
.env
.env.*
**/*.pem
**/*.key
**/*credentials*.json
**/*secret*.json
**/*.dcm
**/*.dicom
**/*.pth
**/*.parquet
**/*.zip
**/*.ipynb
```

Le build n'utilise que les assets publics contrôlés, sources et lock npm. Les exclusions sont une défense supplémentaire, pas une preuve d'absence de secrets. Vérifier contexte et couches à la recette. Ne pas copier des fichiers médicaux dans frontend/public. L'exemple .env n'est pas nécessaire au build. Aucun nettoyage destructif global.

## 9. Commandes Windows CMD futures (repository existant)

**Ne pas exécuter maintenant.** Ces exemples ne créent que des dossiers manquants, après validation complète de la préparation. Ouvrir CMD à la racine réelle du dépôt existant ; vérifier `git rev-parse --show-toplevel`, `git status --short`, `dir /a` et comparer l'arborescence existante. Si mauvais dossier ou conflit fichier/répertoire, arrêter. Ne pas refaire `git init`, `git clone`, créer un second PneumoVision-AI ou écraser un document. Les commandes `for` ci-dessous sont pour CMD interactif (`%%D` dans un .bat). Les dossiers vides ne sont pas suivis par Git ; pas de .gitkeep dans data/artifacts. Aucun `type nul >` pour les sources, locks, contrats ou documents.

```bat
cd /d "C:\chemin\vers\PneumoVision-AI"
git rev-parse --show-toplevel
git status --short
dir /a
```

Vérifier visuellement les sorties avant de poursuivre. Créer uniquement les dossiers absents :

```bat
for %D in ("docs\management" "docs\references" "docs\preparation" "docs\contracts") do @if not exist "%~D\." mkdir "%~D"
for %D in ("docs\guides" "requirements\locks" "configs" "notebooks") do @if not exist "%~D\." mkdir "%~D"
for %D in ("src\pneumovision\data" "src\pneumovision\models" "src\pneumovision\training" "src\pneumovision\evaluation") do @if not exist "%~D\." mkdir "%~D"
for %D in ("src\pneumovision\inference" "src\pneumovision\explainability" "scripts" "backend\app\core") do @if not exist "%~D\." mkdir "%~D"
for %D in ("backend\app\api" "backend\app\schemas" "backend\app\services" "frontend\public") do @if not exist "%~D\." mkdir "%~D"
for %D in ("frontend\src\pages" "frontend\src\components" "frontend\src\api" "frontend\src\types") do @if not exist "%~D\." mkdir "%~D"
for %D in ("frontend\src\styles" "frontend\src\test" "tests\fixtures" "tests\data") do @if not exist "%~D\." mkdir "%~D"
for %D in ("tests\models" "tests\api" "tests\integration" "reports\figures") do @if not exist "%~D\." mkdir "%~D"
for %D in ("reports\presentation" ".github\workflows") do @if not exist "%~D\." mkdir "%~D"
```

Après validation des exclusions Git et des droits de stockage, seulement quand nécessaires :

```bat
for %D in ("data\bronze\rsna" "data\bronze\archives" "data\metadata\audits" "data\silver\manifests" "data\gold" "data\cache" "data\tmp") do @if not exist "%~D\." mkdir "%~D"
for %D in ("artifacts\runs" "artifacts\releases" "backend\demo") do @if not exist "%~D\." mkdir "%~D"
```

Les dossiers CheXpert/VinDr/PadChest et releases sont créés uniquement après choix autorisé ; aucun téléchargement. Si DATA_ROOT externe autorisé, utiliser cette racine plutôt qu'une deuxième copie locale. Déplacement des registres : après sauvegarde Git et comparaison, si source suivie et destination inexistante, utiliser (une ligne à la fois, après revue) :

```bat
if exist "DECISIONS.md" if not exist "docs\management\DECISIONS.md" git mv "DECISIONS.md" "docs\management\DECISIONS.md"
if exist "STATUS.md" if not exist "docs\management\STATUS.md" git mv "STATUS.md" "docs\management\STATUS.md"
```

Si destination existe, comparer (par exemple `git diff --no-index` sur les deux copies) et fusionner manuellement avec historique ; ne pas écraser. Si source non suivie, déplacer manuellement après revue. Même procédure pour le PDF V3 et la roadmap s'ils sont ailleurs ; ne pas déplacer les documents déjà au bon endroit. Mettre à jour les liens dans une PR de migration. Créer les fichiers applicatifs uniquement pendant les sous-étapes autorisées, avec contenu réel ; pas de placeholders qui masquent des fichiers existants. Vérification future `git status --short`, `tree docs /f`, `git check-ignore data/bronze/example.dcm artifacts/releases/example/model.pth backend/demo/example.png .env` (chemins fictifs, aucun fichier nécessaire). Ne pas lancer git add/commit automatiquement.

## 10. Traçabilité : audit des 31 décisions consolidées

Chaque ligne indique le maintien dans V1.1 et non une nouvelle ratification. Référence : DECISIONS(6), journal du 27/11/2026.

| ID | Application dans le dépôt |
|---|---|
| D01 | Recherche CXR, non clinique, avertissements |
| D02 | Monorepository 3 personnes, 14 jours, extensions différées |
| D03 | RSNA principal, complément conditionnel, externe réservé |
| D04 | Mapping provisoire dans configs/labels, audit préalable |
| D05 | Bronze unique, Silver/Gold logiques, provenance |
| D06 | CNN, DenseNet121, fine-tuning, Grad-CAM |
| D07 | React/Vite/TS/Tailwind, FastAPI, Docker |
| D08 | DVC/MLflow/Cornerstone3D facultatifs |
| D09 | M1/M2/M3, contrats, mock développement |
| D10 | Données/secrets privés, droits et non-clinique |
| A02-01 | Monolithe modulaire, data/train/evaluation hors ligne |
| A02-02 | web statique/proxy + API synchrone bornée, sans DB/queue |
| A02-03 | six artefacts immuables dans releases |
| A02-04 | en ligne conditionnel, Docker local obligatoire |
| A02-05 | test externe isolé, gel avant évaluation |
| A02-06 | mock interdit release, mesures réelles |
| A02-07 | contrats provisoires, formalisation validée étape 6 |
| P3-1 | RSNA + CheXpert candidat |
| P3-2 | VinDr entier hors développement, test officiel consensus |
| P3-3 | PadChest externe alternatif conditionnel |
| P3-4 | unknown juridique interdit diffusion |
| P3-5 | sélection sur tailles réelles, budget sans duplication |
| P3-6 | mapping non verrouillé, repli RSNA |
| T04-01 | Python 3.12 / Node 24 LTS |
| T04-02 | torch/vision 2.14/0.29 ; CPU même paire, secours 2.13/0.28 contrôlé |
| T04-03 | NumPy/Pandas/PyArrow/pydicom/Pillow, codecs ciblés, OpenCV conditionnel |
| T04-04 | Parquet + originaux uniques SHA-256, cache borné, DVC différé |
| T04-05 | CNN/DenseNet/Grad-CAM, CE conditionnelle, scikit-learn, artefacts immuables |
| T04-06 | FastAPI/Pydantic v2/Uvicorn worker initial unique, viewer léger |
| T04-07 | pytest/Vitest/RTL, CI sans privé, web+api Docker et en ligne conditionnel |
| T04-08 | GPU local puis cloud autorisé puis CPU, plans A/B/C, 0 DH |

Aucune réattribution d'ID. Les anciennes priorités F01/F02 sont résolues par 01 V1.1 reçue, pas par modification de cette référence. Les plans plus détaillés de 03 et 04 précisent le secours général de 01. Les six endpoints restent des conventions de référence à formaliser. Les nouveaux choix de structure sont ratifiés sous S05-01 à S05-07 ; les ports restent indicatifs à vérifier à l’étape 10. Le format de quelques champs et l'option Grad-CAM restent ouverts au contrat, non des contradictions à masquer.

## 11. Critères d'acceptation de l'étape 5

- [x] Arborescence et responsabilités documentaires approuvées ; migration planifiée sans doublons.
- [ ] Comparaison des chemins avec le dépôt Git réel (non effectuée).
- [x] Les 31 décisions et F01–F17 respectées ; aucun changement non autorisé.
- [x] Budget 65/3/7/7/8/7/3 et alertes, Parquet, plans A/B/C, externe isolé approuvés.
- [x] Six artefacts, emplacement, six routes, multipart file, erreurs et calendrier des trois contrats approuvés.
- [x] Dépendances uniques, CPU/CUDA, notebooks et milieux validés documentairement ; tests pytest/Vitest/RTL prévus.
- [x] Sécurité Git/Docker, contexte et commandes non destructives approuvés.
- [x] Docker local obligatoire et en ligne conditionnel ; P0/P1 correctement séparés.
- [x] Aucune installation, acquisition, code applicatif ni test technique exécuté.
- [x] Validation explicite de la responsable.
- [ ] Accords individuels des autres membres à consigner.

Les tests AC01–AC14 de 01 restent les critères de recette réelle ultérieure ; aucun n'est déclaré réussi. Blocages : accès/licences/DUA, mapping et indépendance, tailles et pics disque, GPU/CPU/RAM, wheels et codecs, quotas et hébergement, droits poids/démo, disponibilité équipe, date de départ 14 jours et comparaison Git effective. Pas de métrique, benchmark, accès ou environnement testé.

## 12. Bilan et suite

Fichiers produits lors de la consolidation finale : `docs/preparation/05_structure_repository.md` V1.1 finale et les deux registres actualisés dans `docs/management/`. Aucun code, dossier applicatif, configuration exécutable ou contrat séparé créé ; aucune commande CMD du projet lancée. Les six documents reçus et la V0.9 sont conservés. Vérification réalisée : lecture documentaire, rapprochement des 31 IDs, des priorités, des six routes, des six artefacts, des enveloppes et plans. Tests non exécutés : tous les tests techniques, installations, acquisitions, Docker, inférence, entraînement, déploiement. Progression : 5/11 validées (45,5 %), étape 5 validée documentairement ; réalisation non commencée. Aucun accord individuel autre que la déclaration de la responsable n'est attesté.

Les copies DECISIONS et STATUS sont consolidées avec date, motif, alternatives et impacts ; migrer les registres via PR revue après comparaison avec Git. Réimporter les versions de référence, pas de synchronisation présumée. Le prompt suivant est préparé sans démarrer l'étape 6 :

> Je valide explicitement 05_structure_repository.md V1.1. Consulte les versions validées 01 à 05 et les registres consolidés. Lance uniquement l'étape 6 — guides techniques G01 à G15, index 06_index_guides.md, et formalisation intégrale des trois contrats Data, IA et API selon le calendrier approuvé. Respecte les 38 décisions consolidées (31 antérieures et S05-01 à S05-07), les plans A/B/C, les six artefacts et endpoints, les enveloppes 100 Go et 0 DH, les priorités P0/P1 et les chemins canoniques. Distingue les champs et labels conditionnels des invariants. Soumets les contrats à validation explicite, sans code applicatif, installation, acquisition, entraînement ni test technique. Attends ma validation avant l'étape suivante.

**Fin de l’étape 5 — V1.1 finale validée.**

## Annexe — Validation enregistrée

Validation explicite reçue le 27 novembre 2026 : arborescence et sept décisions S05-01 à S05-07 approuvées. Aucune modification des choix de fond de la V1.1 corrigée. Les exemples de configurations et commandes restent documentaires. Les critères cochés attestent uniquement l’accord documentaire, pas une exécution.

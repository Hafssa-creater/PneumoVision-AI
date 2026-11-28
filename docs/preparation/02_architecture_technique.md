# 02 — Architecture technique | PneumoVision AI

**Version :** V1.1 finale — validée explicitement le 27 novembre 2026 (historique V1.0/V1.1 à conserver dans Git si disponible)  
**Date :** 27 novembre 2026  
**Phase :** préparation, étape 2/11 (après l'étape 0)  
**Chemin cible Git :** `docs/preparation/02_architecture_technique.md`  
**Statut :** architecture validée, préparation documentaire uniquement ; **aucune installation, collecte, exécution, expérimentation ou mise en ligne réalisée**.

> **Principe de sûreté :** prototype de recherche uniquement. Aucune fonction ne fournit un diagnostic, un triage ni un avis thérapeutique. Une prédiction d'« opacité » n'est pas une pneumonie confirmée ; Grad-CAM n'est pas une segmentation ou une localisation médicalement validée.

## 0. Fondements, arbitrages et traçabilité

### 0.1 Sources consultées

- `PROJECT_INSTRUCTIONS.md` : méthode en étapes, frontière préparation/réalisation, protection des données et statut non clinique.
- `PneumoVision_AI_Dossier_de_conception_V3.pdf` : pages 2–3 vision et priorités ; 4–5 stratégie des sources et Bronze/Silver/Gold ; 6–8 architecture IA, application et Grad-CAM ; 9–11 rôles, contrats et jalons ; 12–13 risques et références.
- `DECISIONS.md` : D01 à D10, états à conserver.
- `STATUS.md` : aucune collecte ou exécution démontrée.
- `00_roadmap.md` : étape 2 dédiée aux flux, contrats, sécurité et déploiement ; contrats à formaliser ultérieurement dans `docs/contracts/`.
- `01_conception_fonctionnelle.md` : fonctions F01–F10 et critères, tel que fourni dans ce contexte.
- **Validations explicites de la responsable (27 novembre 2026) :** étape 1 « Conception fonctionnelle V1.1 finale » ; étape 2 « Architecture technique V1.1 » et décisions A02-01 à A02-07 ; budget local cible provisoire de 100 Go et optimisation des ressources ; priorités P0/P1 ; objectif multisource et déploiement en ligne conditionnels, secours mono-source et Docker local.

### 0.2 Écarts de synchronisation et contradictions repérés — pas de changement silencieux

1. **Versions consultables** : les fichiers effectivement présents dans cette session sont `01_conception_fonctionnelle.md` (en-tête « proposition à valider », avec F01 et F02 P0), `DECISIONS.md` (D01–D10 « retenu en discussion » ou conditionnels) et `STATUS.md` (« étape 1 brouillon disponible, non validé »). **Ils ne prouvent pas être les versions Git V1.1 validées**. La validation de l'étape 1 a été explicitement annoncée dans la conversation. **À réimporter pour audit exact :** (a) `docs/preparation/01_conception_fonctionnelle.md` **V1.1 finale validée**, (b) `DECISIONS.md` actualisé, (c) `STATUS.md` actualisé, tous trois depuis le dépôt Git. `PROJECT_INSTRUCTIONS.md`, `00_roadmap.md` et le dossier PDF V3 sont disponibles ; les réimporter uniquement s'ils ont changé depuis les copies consultées. Ne jamais écraser les fichiers validés avec les copies anciennes.
2. **Priorités F01/F02 clarifiées explicitement le 27/11/2026 (présente demande, approbation de cadrage ; synchronisation de la V1.1 source en attente)** : **import PNG/JPEG P0 ; import DICOM dans l'interface P1 ; prévisualisation et zoom simple P0 ; contraste/luminosité et outils avancés P1**. Le traitement des DICOM d'origine **reste requis pour le pipeline Data Engineering lorsque les sources en contiennent** ; son décodage et ses codecs doivent être évalués. Ceci suit le dossier V3 page 3 et constitue une **proposition de mise en cohérence documentaire de la conception V1.1**, pas une affirmation de modification de la version Git. Après réimport, si la V1.1 validée comporte encore F01/F02 intégralement P0, enregistrer l'avenant de priorité et le soumettre à validation formelle avant d'y modifier le texte.
3. **Déploiement** : le dossier V3 envisage l'hébergement si possible ; l'instruction explicite actuelle le confirme comme **objectif principal conditionnel**, avec Docker local comme **secours obligatoire**. Ce n'est pas une promesse de mise en ligne.
4. **Trois classes** : elles sont provisoires et ne doivent pas être figées avant l'audit des annotations ; ne pas prétendre que l'harmonisation RSNA/CheXpert/VinDr est acquise.
5. **Chronologie** : la roadmap parle de 14 jours de réalisation, possiblement préparation comprise si délai total strict ; l'échéance exacte et la disponibilité de l'équipe restent à préciser à l'étape 8. Aucun jalon ci-dessous ne représente une activité réalisée.

### 0.3 Légende de décision

- **[V] Validé** : choix explicitement confirmé le 27/11/2026 ou contrainte existante ; ne signifie ni faisabilité prouvée ni réalisation exécutée.
- **[P] Proposé** : détail d’implémentation ou contrat encore provisoire ; ne s’applique plus aux décisions A02-01 à A02-07 validées.
- **[C] Conditionnel** : dépend d'une licence, d'un matériel, d'une vérification ou de l'audit des labels.
- **[D] Différé** : hors MVP ou à approfondir à une étape ultérieure.

| ID | Choix | État | Motif et condition |
|---|---|---|---|
| D01–D02 | Prototype CXR de recherche, MVP 14 j, équipe de 3 | [V] | Contraintes fondatrices |
| D03 | PneumoVision-CXR multisource ; source indépendante réservée | [V] objectif / [C] faisabilité | Accès et compatibilité à auditer à l'étape 3 |
| D04 | Trois catégories radiologiques | [C] | Exclusivité et mapping à vérifier avant entraînement |
| D05 | Bronze/Silver/Gold léger + provenance | [V] orientation | Implémentation sans infrastructure lourde [P] |
| D06 | CNN, DenseNet121, fine-tuning, Grad-CAM | [V] orientation | Validation expérimentale future |
| D07 | React/Vite/TS/Tailwind, FastAPI, Docker | [V] | Technologies déjà retenues |
| D08 | DVC, MLflow, Cornerstone3D | [D] facultatifs | Réduction du risque de délai |
| D09 | Data / IA / Full Stack avec mocks | [V] | Travail parallèle |
| D10 | Sécurité, pas de données privées, non clinique | [V] obligatoire | Aucune diffusion non autorisée |
| A02-01 | Monolithe modulaire API/inférence ; Data, entraînement et évaluation hors ligne | [V] | Un runtime simple, responsabilités séparées |
| A02-02 | Runtime minimal : frontend statique/proxy + FastAPI/PyTorch ; API d'inférence synchrone bornée ; sans queue ni DB MVP | [V] | Coût d'intégration et de mémoire limité |
| A02-03 | Artefact IA immuable et contrôlé : poids, configuration, prétraitement, métriques réelles, provenance et hashes | [V] | Reproductibilité et compatibilité |
| A02-04 | Mise en ligne prioritaire **conditionnelle** (droits, sûreté, capacités) ; Docker local reproductible en secours obligatoire | [V] | Respect de la priorité de déploiement |
| A02-05 | Test externe indépendant gelé et exclu de toute sélection/optimisation | [V] | Pas de généralisation revendiquée sans test |
| A02-06 | Mocks explicitement signalés, interdits en release ; mesures publiées seulement si réellement obtenues | [V] | Pas de faux résultats |
| A02-07 | Contrats provisoires Data/IA/API ; schémas définitifs validés aux étapes prévues | [V] | Intégration parallèle contrôlée |

## 1. Comparaison des architectures logicielles

| Option | Avantages | Limites pour 3 personnes / 14 j | Verdict |
|---|---|---|---|
| Notebook unique / application monolithique non structurée | Démarrage rapide | Couplage fort, reproductibilité et tests difficiles, UI limitée | Rejetée |
| **Monolithe modulaire + pipeline hors ligne** | Contrats internes nets, tests simples, une API, un déploiement abordable | Nécessite discipline d'interfaces et gestion de ressources | **[V] retenue** |
| Microservices séparés Data/Training/Inference/API | Scalabilité et autonomie de déploiement | Auth, réseau, observabilité, files d'attente, surcoût | [D] futur |
| Serverless pour l'inférence | Paiement à l'usage possible | Cold starts, poids du modèle, mémoire, fichiers et coût variables | [C] seulement après mesure |
| Plateforme MLOps complète avec registre et orchestrateur | Traçabilité avancée | Trop de dépendances et d'exploitation | [D] extensions |

**Justification :** une architecture professionnelle résulte de frontières et de preuves de qualité, pas du nombre de services. Le pipeline Data et les jobs d'entraînement ne sont pas exécutés par le serveur web.

## 2. Vue d'ensemble bout en bout

```mermaid
flowchart TB
  S[Sources CXR autorisées] --> B[Bronze : originaux, annotations, provenance]
  B --> QC[Contrôles : droits, intégrité, DICOM, doublons]
  QC --> SI[Silver : images et labels harmonisés, statuts]
  SI --> DB[Dataset Builder : groupes, splits, audit]
  DB --> G[Gold : manifests versionnés, Dataset Card]
  G --> TR[Entraînement PyTorch hors ligne]
  G --> EV[Évaluation séparée hors ligne]
  TR --> VA[Validation et sélection]
  VA --> AR[Artefact IA autorisé et figé]
  AR --> INF[Service d'inférence et Grad-CAM]
  U[Exemple public autorisé ou import admissible] --> FE[Frontend React]
  FE --> API[FastAPI : contrôle et réponses]
  API --> INF
  INF --> API
  API --> FE
  EV --> MET[metrics.json + provenance des expériences]
  MET --> API
  EXT[Source indépendante, gelée] --> EV
```

**Frontières de confiance** : (1) sources et licences → stockage privé ; (2) dataset versionné → expérimentation ; (3) artefacts approuvés → service en lecture seule ; (4) entrées externes non fiables → validation serveur. Le navigateur ne contacte jamais un dépôt de données hospitalières ni un service d'entraînement.

### 2.1 Vue runtime

```mermaid
flowchart LR
  Browser[Navigateur] --> HTTPS[HTTPS / reverse proxy]
  HTTPS --> UI[Static React build]
  HTTPS --> API[FastAPI unique]
  API --> V[Validation images / schémas]
  V --> ENG[PyTorch inference + Grad-CAM]
  ENG --> ART[(Checkpoint et config en lecture seule)]
  API --> PUB[(Métriques publiques validées et exemples autorisés)]
  OFF[Pipeline / train / éval hors ligne] -. publication manuelle contrôlée .-> ART
```

**Déploiement logique minimal :** frontend statique + backend FastAPI contenant le moteur d'inférence. Pas de base de données opérationnelle, queue, Redis, Kubernetes ou PACS dans le MVP [P]. Les artefacts de recherche ne sont pas accessibles directement depuis le navigateur.

## 3. Pipeline PneumoVision-CXR Bronze / Silver / Gold

### 3.1 Concept et schéma

```mermaid
flowchart LR
  SRC[RSNA / CheXpert / autres] --> BR[BRONZE : originaux uniques, références immuables]
  BR --> ING[Ingestion et contrôles sans copies image inutiles]
  ING --> SI[SILVER : manifestes et règles d’interprétation]
  SI --> SPL[Audit patients/doublons/sources et split]
  SPL --> GO[GOLD : manifeste + recettes, sans copies systématiques]
  GO --> DL[Dataset PyTorch]
```

| Zone | Nature | Livrables attendus | Garde-fous |
|---|---|---|---|
| **Bronze** | **Une seule copie d’origine** des fichiers autorisés, conservés inchangés, accès restreint | Inventaire Parquet/CSV, URI internes, source/version, licence/usage, SHA-256, date d'obtention, métadonnées admises | Hors Git ; aucune redistribution tacite ; minimiser identifiants et champs DICOM |
| **Silver** | **Manifestes enrichis** avec références vers Bronze, sans copie physique systématique des pixels | Projection AP/PA, qualité, décodage virtuel, label original, label harmonisé proposé, raisons d'exclusion, résolution | Pas de « No finding » imputé à partir d'un label absent ; conserver original ; flags incertains |
| **Gold** | Jeu logique, figé pour une expérience : **manifestes, splits et recettes de transformation**, prétraitement à la demande | Parquet/CSV, URI vers originaux, version des transformations, hashes de release, Dataset Card et statistiques agrégées ; dérivés seulement si justifiés | Split au niveau patient quand identifiable, source externe réservée, mapping versionné, aucun réglage sur test final |

### 3.2 Stockage économe — cible de travail de 100 Go maximum [P/C]

**Contexte fourni :** 722 Go libres sur un disque d’une capacité de 952 Go ; ce volume libre appartient à plusieurs projets et **ne constitue pas l’autorisation d’allouer 722 Go à PneumoVision AI**. **Plafond cible de l’empreinte locale du MVP : 100 Go**, y compris archives sources, images, manifestes, caches, artefacts, environnements dédiés et parts Docker attribuables au projet. Valeur **provisoire**, à confirmer après audit des formats, tailles et droits à l’étape 3 puis mesures à l’étape 10. Les valeurs ci-dessous sont des **enveloppes de planification et non des consommations mesurées**.

| Poste local (enveloppe indicative) | Maximum planifié | Politique |
|---|---:|---|
| Sources Bronze, archives éventuellement conservées | 65 Go | Sélection autorisée raisonnée ; ne pas garder simultanément ZIP et extraction sauf besoin de preuve/intégrité ; pas de suppression d'un original obligatoire |
| Manifestes Bronze/Silver/Gold, audits et métadonnées | 3 Go | Parquet columnar, pas de stockage binaire des images dans Parquet |
| Cache local de décodage/transformations | 7 Go | LRU ou TTL, reconstruction déterministe, suppression contrôlée |
| Checkpoints et sorties expérimentales | 7 Go | Top-k/dernier/rapport requis ; archivage ou purge après vérification des droits et de l'intégrité |
| Python / packages / environnements dédiés | 8 Go | Environnements séparés du système, versions verrouillées, éviter doublons non nécessaires |
| Docker images/couches/volumes propres au projet | 7 Go | Multi-stage, `.dockerignore`, pas de dataset dans l'image, nettoyage sélectif |
| Réserve de manœuvre | 3 Go | Ne pas consommer sans approbation et replanification |
| **Total plafond cible** | **100 Go** | **Ne pas dépasser sans arbitrage explicite** |

**Méthode de mesure future :** relever taille logique et physique des sources, archives et extractions, métadonnées, caches, expériences, répertoires virtuels Python, volumes et images Docker (attention aux données Docker Desktop/WSL et aux couches partagées). Tenir `storage_budget.csv` ou tableau équivalent avec `poste`, `limite_Go`, `mesure_Go`, `date`, `preuve`, `responsable`, `action`. Alertes proposées à 80 Go (réviser la sélection), 90 Go (bloquer les nouvelles duplications non essentielles) et 100 Go (pas de nouvelle ingestion sans validation). Vérifier la marge disque globale pour les autres projets **indépendamment** de l'enveloppe PneumoVision.

**Zéro copie systématique des pixels :** Bronze garde les originaux autorisés ; Silver et Gold contiennent des références relatives normalisées, métadonnées et recettes de décodage/redimensionnement/normalisation ; `Dataset.__getitem__` réalise le prétraitement à la demande. Tout cache matérialisé est **optionnel, borné et invalidé** si `source_sha256`, `preprocess_version` ou paramètres changent. Les chemins restent locaux et contrôlés, jamais des liens publics vers des sources privées. Parquet sert aux **tables de métadonnées** et n'implique ni copie des images ni gain garanti sur le volume de pixels. Compression **sans perte** seulement si elle conserve l'interprétation des pixels et si son coût, la compatibilité codec et les droits sont établis ; conserver les originaux et leurs hashes tant que la politique de conservation impose leur intégrité. Ne jamais convertir silencieusement une image médicale avec un algorithme avec perte ou perdre la profondeur de bits, la photométrie et les tags nécessaires.

**Arbitrage si la sélection de données dépasse 65 Go ou le total 100 Go :** réduire le sous-ensemble de manière traçable, limiter le cache, traiter par lots ou utiliser un stockage externe/à distance **autorisé** ; ne pas sacrifier l'indépendance du test externe ni effacer les preuves essentielles. L'objectif multisource reste prioritaire mais **conditionné** aux volumes et accès ; si impossible, activer le repli mono-source documenté. Ne pas dimensionner un hébergement public à partir des 100 Go locaux : il n'héberge que les artefacts et exemples expressément autorisés.

**Règle d'indépendance :** la source choisie pour le test externe n'alimente ni l'entraînement, ni la validation, ni la sélection du modèle, des seuils ou du prétraitement. L'usage et la composition de cette source sont gelés *avant* l'évaluation ; si elle est finalement utilisée pour entraîner, une autre source réellement indépendante devient nécessaire. Attention : RSNA est dérivé de NIH, donc NIH ne constitue pas un test externe indépendant de RSNA. Vérification des chevauchements intersources par hash et similarité, avec incertitude documentée si identifiants patients impossibles à rapprocher.

**Réserves incontournables :** le mapping 0/1/2 n'est ni démontré ni figé. Les cooccurrences, annotations incertaines, âge, projections, conflits et différences de politique de labeling seront audités à l'étape 3. Les DICOM peuvent nécessiter décodage compressé, interprétation des pixels et affichage cohérent ; pydicom seul ne garantit pas toutes les syntaxes de transfert. Le contrôle des métadonnées personnelles est distinct de la transformation des pixels.

**Proposition de versionnement léger :** `dataset_release_id`, `source_release`, `mapping_version`, `split_version`, `manifest_sha256`, `preprocess_version`. Les images restent sous stockage autorisé ; le dépôt Git contient documentation, configurations et manifestes uniquement si leurs droits et leur confidentialité le permettent. DVC [D] si stockage/provenance deviennent complexes.

## 4. Deep Learning : entraînement, validation, test

### 4.1 Chemin expérimental

```mermaid
flowchart TD
  G[Gold vX figé] --> T[Train patient-groupé]
  G --> V[Validation séparée]
  G --> I[Test interne retenu]
  X[Source externe indépendante figée] --> F[Test externe final]
  T --> C[CNN baseline]
  T --> D[DenseNet121 tête gelée puis fine-tuning]
  C --> SEL[Sélection via validation]
  D --> SEL
  V --> SEL
  SEL --> LOCK[Gel modèle + config + seuils + mapping]
  LOCK --> I
  LOCK --> F
  I --> REP[Rapport expérimental]
  F --> REP
  LOCK --> PUB[Artefact validé pour démo]
```

**Expériences proposées et conditionnelles :** E1 CNN/RSNA ; E2 DenseNet121 backbone gelé/RSNA ; E3 fine-tuning/RSNA ; E4 entraînement multisource ; E5 évaluation externe strictement tenue à part. E4/E5 seulement après vérification d'accès et de labels. La comparaison mono vs multisource nécessite même définition cible, mêmes critères d'évaluation et explicitation des tailles, mélanges et sources ; on ne revendique aucune amélioration avant mesure.

### 4.2 Dimensions, prétraitement et calculs

| Étape | Convention proposée | Remarque |
|---|---|---|
| Image décodée | 1 canal image CXR (dimensions source variables) | Politique DICOM photométrie, inversion et fenêtres à documenter |
| Prétraitement IA | `[B, 3, 224, 224]`, float32, normalisation définie par `preprocess_version` | Répéter canal gris vers 3 canaux si pertinent ; ne pas confondre réglage d'affichage et entrée du modèle |
| CNN baseline | 3 blocs convolution/ReLU/pooling, pooling global, tête 3 logits | Architecture précise, paramètres et dimensions par couche à spécifier au guide G05 |
| DenseNet121 | Remplacer classifier par `Linear(1024, 3)` | Dimension 1024 à vérifier contre l'implémentation/version épinglée ; poids et transforms documentés |
| Sortie modèle | `[B, 3]` logits | Softmax pour les scores si tâche monoclasse exclusive validée |
| Perte | `CrossEntropyLoss` si 3 classes exclusives | Si labels non exclusifs, changer le protocole **après accord**, ne pas forcer le mapping |
| Fine-tuning | Tête puis dernier bloc éventuellement dégelé | LR, batch, seed, patience et époques sont des hyperparamètres initiaux, pas des résultats |

Pour un dernier classifieur `Linear(1024,3)` : paramètres théoriques = `1024 × 3 + 3 = 3 075`, biais inclus. La matrice d'entrée attendue par la tête est `[B,1024]` et la sortie `[B,3]`. Le coût mémoire/CPU réel reste à mesurer.

**Critères de comparaison :** F1 macro, rappel/précision par classe, matrice de confusion, accuracy, ROC-AUC OvR et spécificité si calculables, intervalles d'incertitude si réalisables ; calibration, seuils, performance par source et analyses des erreurs selon disponibilités. Documenter si classes manquantes rendent certaines métriques impossibles. N'utiliser ni le test interne ni la source externe pour la sélection d'hyperparamètres ou le choix de seuil.

### 4.3 Artefact immuable (proposition)

```
artifacts/releases/<model_version>/
  model.pth             # state_dict, pas objet Python arbitraire
  model_config.json     # architecture, num_classes, mapping_version
  preprocess.json       # pixels, resize, normalisation, version
  metrics.json          # valeurs réelles OU statut non évalué
  provenance.json       # dataset release, split, code commit, seed
  checksums.sha256      # intégrité des fichiers
```

**Règles :** checkpoint chargé uniquement depuis provenance approuvée, sans upload de poids par utilisateur ; contrôler hash, config et dimensions. Ne pas utiliser `torch.load` sur des poids externes non fiables ; préférer chargement de `state_dict` et modes de sécurité appropriés selon version PyTorch. Le serveur bloque si modèle ou prétraitement ne correspondent pas. Le fichier `metrics.json` n'est publié qu'avec des métriques réellement produites et vérifiées.

### 4.4 Plan d'optimisation CPU, RAM, GPU et checkpoints [P/C]

| Ressource | Stratégie de conception, à tester en réalisation | Limite / garde-fou |
|---|---|---|
| RAM | Lecture paresseuse depuis les chemins des manifestes ; éviter un tableau de pixels complet en mémoire ; réglage prudent de `DataLoader(num_workers)` et du préfetch ; relâcher objets inutilisés | Les workers multiplient parfois les copies de métadonnées ; mesurer RSS/pic, ne pas promettre un gain |
| CPU et I/O | Décodage à la demande, cache borné, parallélisme mesuré, résolution d'entrée fixe selon protocole, éviter conversion répétée au sein d'un même batch | Trop de workers peuvent saturer disque/RAM ; fixer un plafond threads pour l'API |
| GPU VRAM | Batch ajustable après vérification, transfert contrôlé, précision mixte **seulement si disponible et validée**, gel initial du backbone, accumulation de gradients si nécessaire | Mesurer VRAM, vérifier stabilité numérique ; ne pas supposer la présence d'un GPU |
| Validation / inférence | `model.eval()` et désactivation des gradients lorsque non nécessaires ; pour Grad-CAM, activer **uniquement** les gradients indispensables à la carte | `inference_mode` ne couvre pas directement la passe Grad-CAM avec gradients |
| Checkpoints | Enregistrer `state_dict` et configuration, garder le meilleur sur validation + le dernier si nécessaire, ne pas conserver chaque époque, checksums et traçabilité | Ne jamais supprimer le seul artefact qui permet la reproduction sans politique de conservation |
| Évaluation externe | Opérer par lots, extraire uniquement les agrégats et les erreurs autorisées ; aucune cache de test utilisée pour optimiser | Source externe toujours hors sélection |

**Environnements Python :** séparer logiquement `research` (PyTorch, Data/évaluation) et `serve` (inférence et API), sans duplication obligatoire de tous les packages ; lockfiles et versions compatibles à figer à l'étape 4, chemins exacts à l'étape 5. Ne pas installer les dépendances d'entraînement dans le conteneur public si non nécessaires. La suppression de caches ou d'environnements requiert vérification qu'ils ne sont pas partagés avec d'autres projets.

**Conteneurs Docker :** build frontend multi-stage statique ; backend runtime minimal compatible PyTorch CPU, sauf validation contraire ; exclure données, notebooks, `.venv`, caches et modèles non nécessaires du contexte Docker ; poids approuvés montés en lecture seule ou copiés explicitement selon stratégie de release et droits ; limites CPU/RAM/concurrence configurables ; ne pas multiplier les workers qui dupliquent le modèle. Pas de commande de nettoyage globale destructive (`docker system prune`, suppression de volumes) susceptible d'effacer d'autres projets : nettoyage **ciblé** après inventaire et accord.

**Indicateurs à vérifier ultérieurement :** pic RAM/VRAM, mémoire par processus, CPU, débit de lecture, temps de décodage, latence inférence froide/chaude, taille image Docker, volumes Docker, poids et cache par expérience. Aucun benchmark ni quota machine n'est présenté comme mesuré.

## 5. Inférence et explicabilité

```mermaid
sequenceDiagram
  participant U as Navigateur
  participant A as FastAPI
  participant P as Prétraitement
  participant M as Modèle gelé
  participant G as Grad-CAM
  U->>A: POST /api/v1/predict + image
  A->>A: sécurité, droits d'usage, format, taille
  A->>P: décodage sûr + contrôle des pixels
  P->>M: tenseur [1,3,224,224]
  M-->>A: 3 logits / scores non cliniques
  A->>G: même image, modèle, classe cible
  G-->>A: heatmap alignée + métadonnées
  A-->>U: JSON versionné / résultat / avertissement
```

- **Prétraitement unique** : bibliothèque partagée entre validation hors ligne et inférence ; transformations visuelles (zoom, contraste écran) **n'affectent jamais silencieusement** les pixels envoyés au modèle.
- **Grad-CAM** : hook sur couche convolutionnelle compatible, gradient de la classe cible, agrégation pondérée, interpolation et enregistrement de la transformation spatiale pour une superposition alignée. Pour les visualisations, fournir la taille et la géométrie d'image, `heatmap` contrôlée (par exemple image encodée opaque si taille limitée, ou URL éphémère protégée), opacité réglable côté frontend. **Aucune validation de localisation médicale implicite.**
- **Concurrence et ressources** : une inférence par requête, limite configurable sur nombre de traitements simultanés, charge modèle au démarrage (non à chaque requête) ; sur CPU, un seul worker initialement [P] pour ne pas dupliquer les poids en RAM. Temps de réponse et mémoire **à mesurer** à l'étape d'environnement/réalisation ; cible indicative du dossier V3 `< 5 s` chaud sur CPU, non garantie.
- **Échec contrôlé** : image illisible, codec absent, projection hors domaine, modèle indisponible, temps dépassé et Grad-CAM échoué produisent des statuts d'erreur ou de résultat partiel clairement définis. Ne jamais fabriquer une carte ou un score « par défaut ».
- **Abstention** : P1 ; activée uniquement après choix du seuil sur validation et mesure de couverture/performance.

## 6. Backend FastAPI

### 6.1 Modules logiques (structure détaillée figée à l'étape 5)

| Module | Responsabilité | Ne fait pas |
|---|---|---|
| `api/routes` | Endpoints v1, sérialisation, codes HTTP | Entraîner les modèles |
| `schemas` | Contrats Pydantic, erreurs, versions | Modifier les labels |
| `services/upload_validation` | Bornes octets, signature, décodage, dimension, domaine | Garantir l'anonymisation d'une image clinique |
| `services/inference` | Charger modèle approuvé, prédire | Changer poids en réponse utilisateur |
| `services/explainability` | Heatmap Grad-CAM alignée | Affirmer une localisation clinique |
| `services/model_registry` | Configuration, hash, version | Catalogue MLOps complet |
| `services/public_metadata` | Métriques vérifiées et exemples autorisés | Exposer fichiers hospitaliers privés |
| `core` | Configuration, CORS, logging non sensible, limites, exceptions | Stocker les uploads durablement |

### 6.2 Endpoints provisoires

| Méthode / route | Entrée | Sortie | Statut |
|---|---|---|---|
| `GET /health` | aucune | `status` de processus, sans divulgation de secrets | [P] P0 |
| `GET /api/v1/model-info` | aucune | modèle, version, classes provisoires, limitation, disponibilité | [P] P0 |
| `POST /api/v1/predict` | `multipart/form-data`, champ `file`, option Grad-CAM | prédiction, scores ordonnés, version, `heatmap` facultative, avertissement, `request_id` | [P] P0 |
| `GET /api/v1/metrics` | aucune | métadonnées + valeurs expérimentales réelles ou `not_available` | [P] P0 |
| `GET /api/v1/examples` | aucune | liste d'exemples publics explicitement autorisés | [P] P0 |
| `GET /ready` | aucune | readiness incluant présence du modèle | [P] utile au déploiement |

**Contrat JSON indicatif (schéma non final, contenu strictement illustratif)** :

```json
{
  "request_id": "example-only",
  "status": "ok",
  "predicted_class": null,
  "scores": null,
  "model_version": "example-only",
  "mapping_version": "pending-label-audit",
  "heatmap": null,
  "warning": "Research prototype — not for clinical diagnosis"
}
```

**Attention** : `null` est ici un emplacement de contrat non calculé, pas une prédiction. Tant que le mapping réel n'est pas validé, ne pas présenter les catégories comme opérationnelles. Les propriétés et endpoints exacts seront fixés dans `docs/contracts/api_contract.md`.

**Erreurs suggérées** : 400 demande mal formée ; 413 taille > limite ; 415 type de média non supporté ; 422 fichier décodé mais contenu/projection/dimensions non pris en charge ; 429 dépassement de quota ; 503 modèle non chargé ; 500 erreur interne masquée. Le dossier V3 propose `422` pour entrée non supportée ; préciser plus finement 415/422 est une **proposition**, pas une modification d'une décision déjà entérinée. Toutes les erreurs renvoient `{error:{code,message}, request_id}` sans trace Python visible.

## 7. Frontend React / Vite / TypeScript / Tailwind

| Zone | Vue / composant logique | Contrat / détail |
|---|---|---|
| Accueil | Présentation recherche, avertissements et entrée démo | Pas d'ambiguïté clinique |
| Analyse | Import ou exemples autorisés, visualiseur, contrôles | Contrôle ergonomique client **et** validation serveur |
| Résultat | Classe et scores, version, statut, limites | Pas de sémantique de diagnostic ni de recommandation médicale |
| Grad-CAM | Superposition avec réglage d'opacité | Affichage aligné ; colorimétrie non seule porteuse d'information |
| Performances | Tables/courbes uniquement à partir de métriques vérifiées | Dataset, split, date, protocole et modèle affichés ; état « indisponible » sinon |
| Données / À propos | Origines, droits, Dataset Card, limites, équipe | Aucun lien vers données privées |
| Erreurs | Formats invalides, service indisponible, dépassement | Messages en français compréhensibles, sans fuite de données |

**Comportement frontend :** état explicite `idle → validating → uploading → processing → success | partial | error`. Pas d'inférence ou de Grad-CAM dans le navigateur MVP ; cache côté navigateur évité pour fichiers sensibles ; effacement de l'aperçu en sortie de session recommandé. Une interface responsive et accessible distingue origine, score algorithmique et incertitude. **Cornerstone3D** facultatif : ne pas présumer son intégration pour un viewer DICOM. **P0 :** import PNG/JPEG, prévisualisation et zoom simple ; **P1 :** import DICOM côté interface et réglages avancés. Le moteur de données continue de traiter les DICOM des sources selon le protocole audité.

## 8. Contrats inter-membres (provisoires, destinés à `docs/contracts/`)

### 8.1 Data → IA (`data_schema.md`)

Un enregistrement de manifeste comprend au minimum :

| Champ | Type logique | Règle |
|---|---|---|
| `image_id` | chaîne pseudonyme unique | Stable dans une release ; ne pas exposer ID patient réel |
| `source`, `source_release` | chaîne | Provenance obligatoire |
| `patient_group_id` | chaîne ou null | Pour split groupé ; null annoté avec niveau de risque |
| `image_path` | URI relative interne | Résolution contrôlée dans stockage autorisé, sans traversal |
| `original_label` | liste/chaîne | Conserver les annotations originales |
| `harmonized_label` | entier 0/1/2 ou null | **Null** tant que mapping non validé |
| `label_status` | enum | `confirmed`, `uncertain`, `conflict`, `excluded`, `pending` |
| `projection` | enum | AP, PA, autre, inconnu |
| `width`, `height`, `checksum_sha256` | entiers/chaîne | Intégrité et dimensions |
| `split` | enum | train, val, test_internal, test_external, excluded |
| `boxes` | optionnel | Coordonnées et référentiel explicités |
| `mapping_version`, `preprocess_version`, `license_ref` | chaînes | Reproductibilité et droits |

**Invariant** : une même unité de groupement connue ne peut apparaître dans deux splits ; aucune source désignée `test_external` dans `train` ou `val` ; vérification des doublons inter-splits ; catégories exclusives uniquement après audit.

### 8.2 IA → Backend (`model_contract.md`)

- Fournir `model.pth` (state_dict approuvé), `model_config.json`, `preprocess.json`, `metrics.json`, `provenance.json`, `checksums.sha256`.
- Charger le modèle à partir de `model_version` immuable ; vérifier `model_config.num_classes`, l'ordre des labels, `mapping_version`, la compatibilité des versions et `preprocess_version`.
- Fonction logique `predict(image) → logits/scores + status`; fonction `generate_gradcam(image, class_index) → carte + geometry`; dimensions convenues `[1,3,224,224] → [1,3]` tant que la tâche monoclasse est maintenue.
- Le backend n'accède à aucun dossier Gold/Bronze ni checkpoint expérimental brut en écriture.

### 8.3 Backend → Frontend (`api_contract.md`)

- Version `/api/v1`, OpenAPI exportable, schémas TypeScript alignés sur Pydantic à l'étape de réalisation.
- `POST /api/v1/predict` multipart avec image ; réponse structurée prévisible ; absence de heatmap ≠ absence de maladie.
- Métadonnées des mesures publiées uniquement après contrôle ; champs de statut pour service non prêt, classe non définie, absence de métriques.
- Identité de la requête (`request_id`) aléatoire non dérivée des métadonnées DICOM ; nettoyage de fichiers temporaires.

### 8.4 Convention des changements de contrats

Chaque changement significatif se fait par proposition écrite : champ ajouté/supprimé, impact sur M1/M2/M3, version, test contractuel et accord avant fusion. Pas d'ajustement unilatéral de l'ordre des classes, des transformations ou des schémas API.

## 9. Flux, échanges, séparations

| Flux | Sens | Moment | Autorisé ? |
|---|---|---|---|
| Données source → Bronze → Gold | Pipeline hors ligne | Construction dataset | Oui, uniquement dans les droits vérifiés |
| Gold train/val → PyTorch | Hors ligne | Apprentissage/sélection | Oui |
| Gold test interne/externe → évaluateur | Hors ligne | Évaluation figée | Oui, sans optimisation dessus |
| Modèle approuvé → backend | Publication contrôlée | Déploiement | Oui, si licence et intégrité validées |
| Navigateur → API → modèle | En ligne/local | Inférence | Oui, seulement images admises |
| Upload utilisateur → dataset d'entraînement | Automatique | Jamais | **Interdit** |
| Backend → hébergement public des CXR restreintes | Public | Jamais sans droits | **Interdit** |
| Résultat Grad-CAM → localisation médicale prouvée | Interprétation | Jamais | **Interdit** |

## 10. Sécurité, confidentialité, erreurs et disponibilité

### 10.1 Périmètre de sécurité minimal

1. **Conformité/droits** : liste blanche d'exemples de démonstration publics et autorisés ; aucun upload clinique réel sur site public ; vérifier la politique de l'hébergeur et les licences de données/poids.
2. **Uploads** : limiter taille brute, résolution décodée, temps et concurrence ; vérifier extension **et** signature **et** décodage effectif ; ne pas se fier au MIME déclaré ; chemins générés côté serveur ; bloquer traversal, fichiers incomplets et bombes de décompression.
3. **DICOM** : refuser métadonnées identifiantes pour démo publique et avertir de l'impossibilité de garantir la désidentification des pixels ; choisir la politique explicite **« exemples autorisés uniquement »** si contrôle robuste inaccessible. Les annotations brûlées dans l'image nécessitent une revue séparée.
4. **Données éphémères** : traiter en mémoire ou temporaire dédié avec purge et limite stricte ; pas de sauvegarde automatique, ni données image/EXIF/entêtes DICOM dans les logs, traces, métriques applicatives ou analytics.
5. **Réponses** : exceptions normalisées, message utilisateur sobre ; détail technique uniquement journalisé sans données sensibles ; request ID non identifiant.
6. **Réseau** : HTTPS public via proxy, backend non exposé directement si possible ; CORS sur origines autorisées ; en-têtes de sécurité ; rate limit externe, quotas de requêtes et taille ; aucun secret côté bundle frontend.
7. **Conteneurs** : utilisateur non root, versions épinglées, images minimales, volumes lecture seule quand possible, secrets hors Git, pas de montage de sources privées dans services publics.
8. **Modèles** : validation hash, provenance, chargement de poids sûrs ; verrouiller route de changement de modèle ; ne pas exposer d'interface d'administration publique non sécurisée.
9. **Vie privée/observabilité** : compteurs agrégés seulement (latence, code HTTP, disponibilité), sans conservation d'image, score patient ou métadonnées identifiantes ; durée de rétention à définir.
10. **Échec sûr** : erreur ou refus si prétraitement, config, projection, codec ou modèle sont invalides. Pas de fallback silencieux vers scores arbitraires, autre modèle ou mapping inconnu.

**Le contrôle automatique des pixels ne prouve pas que le fichier est anonymisé ou approprié pour une démo publique.** La politique d'admission est donc une restriction produit et non une simple détection informatique.

### 10.2 Matrice de risques

| Risque | Impact | Prévention / secours | Responsable |
|---|---|---|---|
| Accès/licence insuffisants | Multisource impossible | Repli RSNA mono-source autorisé, rapport honnête | M1 |
| Labels incompatibles | Comparaison scientifiquement trompeuse | Audit mapping ; réduire cible sur accord ; pas d'union forcée | M1 + M2 |
| Fuite patient ou chevauchement NIH/RSNA | Évaluation biaisée | Groupes, hash, similarité, provenance ; déclarer incertitudes | M1 + M2 |
| Pas de GPU, RAM faible | Entraînement/inférence trop lents | Sous-ensemble, CPU benchmark, batch ajustable, streaming et réduction expériences ; Docker local | M2 + M3 |
| Dépassement du budget local 100 Go | Saturation stockage et gêne aux autres projets | Budget par poste, cache limité, absence de duplication Bronze/Silver/Gold ; échantillon ou stockage autorisé | M1 + M2 + M3 |
| Serveur public non conforme | Confidentialité/licence | Ne pas publier ; démo locale avec exemples autorisés | M3 |
| DICOM non décodable | Pipeline Data bloqué et import web P1 à risque | Tester codec/photométrie dans le pipeline ; import DICOM UI seulement P1 | M1 + M3 |
| Latence Grad-CAM | UX dégradée / timeout | Limiter résolution/concurrence ; erreurs partielles explicites | M2 + M3 |
| Contrats divergents / mocks visibles | Démo trompeuse | Tests contractuels ; fail build en mode release si mock | Tous |
| Absence de test externe | Généralisation non démontrée | Reporter le résultat scientifique ; nommer évaluation interne uniquement | M2 |

## 11. Déploiement : local et en ligne

### 11.1 Comparaison

| Option | Bénéfices | Contraintes | Décision |
|---|---|---|---|
| **Docker Compose local** | Reproductibilité, fonctionne sans cloud, contrôle des exemples | Dépend CPU/RAM de l'équipe ; accès réseau local | **[V] secours et socle** |
| **VM/cloud à conteneurs** | Contrôle des ressources, une URL, proxy HTTPS | Coût, quotas, droits images et poids, hardening, supervision | **[P/C] objectif en ligne privilégié si faisable** |
| Frontend statique hébergé + API Docker séparée | Hébergement UI simple | CORS, deux domaines, politiques réseau, latence, coûts | [P/C] alternative |
| PaaS avec service web conteneurisé | Déploiement simplifié | Idle/sleep, cold start, limites RAM/CPU/poids, conditions fournisseur | [P/C] tester seulement après vérification |
| Serverless | Éventuellement économique | Temps de démarrage, limites upload/compute, poids | [D] non recommandé MVP |
| Kubernetes + GPU | Évolutif | Administration excessive | [D] rejeté MVP |

Aucun fournisseur ni prix n'est retenu avant l'étape 4 (comparaison versions, coûts) et l'étape 10 (capacité). Il faut vérifier si un hébergement public des poids issus d'une source donnée est permis, **même si les images ne sont pas stockées dans le cloud**.

### 11.2 Vue Docker locale proposée

```mermaid
flowchart LR
  Browser[Browser localhost] --> Proxy[Frontend statique + reverse proxy]
  Proxy --> API[Backend FastAPI + PyTorch]
  API --> A[(Artefacts approuvés read-only)]
  API --> E[(Exemples de démonstration autorisés)]
  R[Pipeline d'entraînement hors Compose runtime] -. export contrôlé .-> A
```

**Services initiaux** : `web` (fichiers Vite build + reverse proxy) et `api` (FastAPI + PyTorch). Artefacts montés en lecture seule, environnements de développement distincts, aucun dataset brut monté dans `api`. `GET /health` et readiness. Les détails d'images, Dockerfiles, ports et secrets sont réservés aux étapes 4/5/10. **Empreinte Docker imputable au projet : enveloppe proposée 7 Go**, à mesurer ; builds multi-stage, contexte filtré et nettoyage non destructif des autres projets.

**Décision de publication [C]** : publier uniquement si (i) autorisation licences/poids et démonstrations ; (ii) CPU/RAM, latence et limites d'upload mesurés ; (iii) HTTPS, sécurité, quota et erreurs testés ; (iv) pas de données privées ; (v) avertissements non cliniques présents. Sinon Docker local + vidéo/captures de démo **réelles et autorisées** pour soutenance.

## 12. Intégration progressive et mocks

| Jalon indicatif *de réalisation* | M1 Data | M2 IA | M3 Full Stack | Critère de convergence |
|---|---|---|---|---|
| J1 | Manifeste schématique | Spécification tenseur/artifact | OpenAPI draft + mock | Contrats approuvés |
| J2–4 | V0.1 échantillon ou données synthétiques techniques si accès absent | Smoke tests sur tenseurs synthétiques | UI avec mock marqué | Pipeline contractuel sans prétendre à une prédiction clinique |
| J4–7 | Première source propre et traçable | Baseline et transfert si possible | API mock → vrai chargement | Test d'intégration sur données admissibles |
| J6–10 | Gold figé, split et provenance | Validation, checkpoint sélectionné | Prétraitement/inférence end-to-end | Versions et mapping identiques |
| J10–12 | Audit dataset / Dataset Card | Grad-CAM, métriques, test final selon disponibilité | UI vraie, Docker, tests | Zéro mock en mode démonstration finale |
| J13–14 | Vérification de la provenance | Résultats et limites | Livraison en ligne conditionnelle et repli local | Recette, documentation, répétition |

**Mock autorisé exclusivement pour développement et tests techniques** : utiliser un drapeau de build/de configuration explicite `MOCK_MODE`; watermark « Données fictives / réponse simulée » ; aucune métrique simulée sur le dashboard de livraison. Test de CI ou recette qui refuse `MOCK_MODE=true` dans la release finale. Données synthétiques de forme contrôlée, jamais présentées comme radiographies réelles.

## 13. Équipe, livrables et dépendances

| Membre | Responsable principal | Livrables et acceptation | Dépendances sortantes |
|---|---|---|---|
| **M1 — Medical Data** | Sources, droits, EDA, DICOM, Bronze/Silver/Gold, mapping et splits, Dataset Card | `manifest`, statistiques de qualité, splits traçables et risques documentés | M2 dépend de Gold ; M3 des exemples autorisés |
| **M2 — Medical AI + coordination** | CNN, DenseNet, expériences, évaluation, Grad-CAM, export | Artefact immuable, API logique predict/Grad-CAM, métriques prouvées | M3 dépend du contrat IA |
| **M3 — Full Stack / MLOps léger** | FastAPI, React, mocks, Docker, sécurité UI/API, déploiement | Parcours complet, erreurs, readiness, démo locale et éventuellement en ligne | Consomme les contrats M1/M2 |
| **Tous** | Revues de schémas, tests, décisions, documentation et recette | Accord sur modifications majeures | Synchronisation continue |

**Cadence proposée** : PR courtes, revue croisée quotidienne, tableau blocages/risques, livraisons de stubs indépendantes, un point d'intégration chaque jour. Le dépôt Git local de l'équipe est la source de vérité ; un fichier généré ici n'y est **pas automatiquement copié**.

## 14. Stratégie de tests et critères de reproductibilité

| Famille | Cas à vérifier en réalisation | Preuve future |
|---|---|---|
| Données | intégrité hash, champs obligatoires, droits, projection, codecs, doublons, **absence de copies physiques inutiles** | Rapport QA et erreurs d'ingestion |
| Splits | zéro fuite patient connue ; absence de duplicats train/val/test ; source externe isolée | Audit versionné, limites en cas d'ID absent |
| Mapping | cas normal/opacity/other/incertain ; conflit et cooccurrences | Table d'audit annotateur/source |
| Prétraitement | tailles et `[B,3,224,224]`, normalisation identique, direction images | Tests unitaires avec entrées artificielles |
| Modèle | `[B,3]`, gradients pour Grad-CAM, load state_dict/config/hash | Logs de tests non sensibles |
| API | 400/413/415/422/429/503, tests de charge-limit, schéma JSON, CORS | Tests HTTP automatisés |
| UI | import, preview, erreurs, superposition, version/avertissement, accessibilité | Tests composant/E2E |
| Sécurité | fichiers malveillants simulés, payloads volumineux, purge, non-logs sensibles | Audit OWASP ciblé |
| Deploy | démarrage à froid, readiness, CPU/RAM, taille Docker, HTTPS en ligne, stop/restart | Captures et journaux réellement obtenus |
| Métriques | modèle/split/source/date, impossibilité des métriques notée | Rapport d'évaluation reproductible |
| Mocks | rejet mock release et absence de chiffres simulés | Test de configuration |

**Tests ressources planifiés :** inventaire taille disque par poste (incluant caches et Docker), limite à 100 Go, invalidation cache, absence de duplication Silver/Gold, mesure batch/num_workers et latence mémoire CPU/GPU, conservation des checkpoints justifiée ; aucun de ces tests n’a été exécuté à cette étape.

**Reproductibilité minimale :** commit SHA, lockfiles, images/versions, seed, paramètres, dataset_release, mapping, splits, preprocessing, machine/runtime, checkpoint checksum, config, scripts et rapports. Déterminisme total **non garanti** selon GPU et opérateurs ; mesurer ou documenter les écarts. Les seuils de performance/latence sont mesurés, jamais inventés.

### Critères de validation documentaire de l'étape 2

- [ ] Architecture approuvée par les trois membres : pipeline hors ligne + runtime web modulaire.
- [ ] Tous les P0 de la version Git V1.1 ont un composant et un flux assignés.
- [ ] Priorités clarifiées (PNG/JPEG et zoom simple P0 ; DICOM UI et réglages avancés P1), avenant éventuel sur la vraie V1.1 traçable ; DICOM pipeline Data conservé.
- [ ] Bronze/Silver/Gold **sans duplications systématiques**, provenance, groupement, doublons et gel de source externe clairement spécifiés.
- [ ] Budget cible **100 Go total**, enveloppes, cache et mesures futures définis ; stratégie CPU/RAM/GPU, checkpoints, Python et Docker revue.
- [ ] Entraînement, sélection, tests interne/externe et inférence sont isolés.
- [ ] Contrats Data/IA/API suffisants pour permettre trois travaux parallèles, mais explicitement provisoires.
- [ ] Validation d'uploads, confidentialité, erreurs, droits et non-clinique couvertes.
- [ ] Déploiement en ligne sous conditions ; repli Docker local toujours disponible.
- [ ] Stratégie mocks + interdiction de faux résultats en release approuvée.
- [ ] Risques, responsabilités, dépendances, tests et alternatives explicités.
- [ ] Aucun dataset téléchargé, code implémenté, expérience ou mesure prétendue à cette étape.

## 15. Décisions ratifiées et mise à jour documentaire

**Validation explicite le 27 novembre 2026 : A02-01 à A02-07.** Les identifiants et les libellés ci-dessous sont **strictement identiques à la section 0.3** ; les annexes ne réaffectent aucun identifiant.

| ID | Choix ratifié | État |
|---|---|---|
| A02-01 | Monolithe modulaire API/inférence ; Data, entraînement et évaluation hors ligne | Validée le 27/11/2026 |
| A02-02 | Runtime minimal : frontend statique/proxy + FastAPI/PyTorch ; API d'inférence synchrone bornée ; sans queue ni DB MVP | Validée le 27/11/2026 |
| A02-03 | Artefact IA immuable et contrôlé : poids, configuration, prétraitement, métriques réelles, provenance et hashes | Validée le 27/11/2026 |
| A02-04 | Mise en ligne prioritaire **conditionnelle** (droits, sûreté, capacités) ; Docker local reproductible en secours obligatoire | Validée le 27/11/2026 |
| A02-05 | Test externe indépendant gelé et exclu de toute sélection/optimisation | Validée le 27/11/2026 |
| A02-06 | Mocks explicitement signalés, interdits en release ; mesures publiées seulement si réellement obtenues | Validée le 27/11/2026 |
| A02-07 | Contrats provisoires Data/IA/API ; schémas définitifs validés aux étapes prévues | Validée le 27/11/2026 |

**Précisions approuvées et rattachées aux décisions sans nouveaux identifiants** : plafond cible **100 Go provisoire**, Bronze/Silver/Gold par références et métadonnées sans duplication systématique, caches bornés, optimisation RAM/CPU/GPU/checkpoints/environnements/Docker ; PNG/JPEG P0, zoom simple P0, import DICOM interface P1, réglages avancés P1 ; la lecture DICOM côté Data Engineering reste prévue. Le multisource et le déploiement en ligne sont les objectifs principaux **sous conditions** ; aucun accès ou déploiement n’est réputé confirmé.

**Synchronisation du registre** : `DECISIONS.md` actualisé séparément conserve D01–D10 et ajoute les sept décisions ratifiées ; les versions Git non fournies doivent être comparées avant fusion pour éviter d’effacer un historique inconnu. **Synchronisation d’état** : `STATUS.md` actualisé séparément indique les étapes 1 et 2 validées et l’étape 3 non commencée. **Conception fonctionnelle** : avenant de cohérence fourni à part, faute de copie certaine de la V1.1 finale validée dans Git.

## 16. Ce qui reste délibérément à vérifier

| Prochaine étape | Question à résoudre |
|---|---|
| **3 — Datasets** | Sources exactes, licences, labels, accès, projections, identifiants de patients, indépendance, source externe réservée, **tailles sources et faisabilité du plafond 100 Go**, repli mono-source |
| **4 — Solutions techniques** | Versions compatibilité PyTorch/torchvision, codecs DICOM, bibliothèques, options cloud, prix et limites |
| **5 — Structure** | Arborescence finale, conventions et fichiers concrets, pas uniquement modules logiques |
| **6 — Guides** | Théorie, calculs de dimensions, commandes et procédures par composant |
| **7 — Ressources** | Liste de formations et docs officielles ordonnées |
| **8 — Programme** | Charge réelle et planning en 14 jours, disponibilité, jalons |
| **9 — Accompagnement ChatGPT** | Discussion par rôle, transferts de contexte et statut |
| **10 — Environnement** | Capacité locale/cloud et **mesures disque/RAM/CPU/GPU/Docker**, accès, politique secrets et plan de smoke tests ; exécution attestée séparément |
| **11 — Audit** | Gate Go/Conditional/No-go avant réalisation |

## 17. Progression du projet — état au 27 novembre 2026

- **Étape 0 — Organisation initiale :** kit créé selon les documents fournis.
- **Étape 1 — Conception fonctionnelle V1.1 : validée explicitement**, mais la copie Git exacte doit être réimportée pour une fusion documentaire sûre.
- **Étape 2 — Architecture technique V1.1 : validée explicitement** le 27 novembre 2026 ; A02-01 à A02-07 ratifiées. Le présent fichier constitue la version finale de l’étape 2.
- **Étape 3 — Recherche et sélection des datasets : non commencée**, à ouvrir uniquement dans une discussion distincte à la demande expresse de la responsable.
- **Étapes 4–11 : non commencées** ; réalisation, installation, acquisition, entraînement et déploiement non exécutés.

## 18. Prompt pour lancer l’étape 3 — **à utiliser dans une autre discussion, sur demande explicite**

> Nous lançons uniquement l'étape 3 — Recherche et sélection des datasets pour PneumoVision AI. Les étapes 1 (conception fonctionnelle V1.1) et 2 (architecture technique V1.1 finale) sont validées. Consulte `PROJECT_INSTRUCTIONS.md`, `PneumoVision_AI_Dossier_de_conception_V3.pdf`, `DECISIONS.md`, `STATUS.md`, `00_roadmap.md`, `docs/preparation/01_conception_fonctionnelle.md` et `docs/preparation/02_architecture_technique.md`, en signalant toute version manquante ou divergente avant arbitrage. Respecte les décisions D01–D10 et A02-01 à A02-07, sans les réaffecter ou modifier. Procède à une comparaison **sourcée officiellement et datée** de RSNA, CheXpert, VinDr-CXR et d'alternatives pertinentes (dont PadChest si justifié) : provenance, population, projections, formats, volumes et empreinte disque estimée, accès effectif distinct des conditions publiées, licences et droits d'usage, redistribution, hébergement et diffusion des poids, annotations, incertitudes, définition des classes, chevauchements/doublons, séparation des patients et indépendance des sources. Distingue le nombre total annoncé par une source des fichiers réellement utilisables et accessibles. Propose le plan principal de construction de PneumoVision-CXR **multisource** avec une source entièrement réservée au test externe, et un scénario mono-source documenté si les conditions bloquent. Audite la faisabilité du **budget cible local 100 Go**, sans duplications Bronze/Silver/Gold, avec manifestes Parquet et prétraitement à la demande ; fournis des hypothèses de taille traçables sans les présenter comme mesures. Établis une matrice provisoire des labels et une grille de décision Go/Conditionnel/No-Go sans figer les trois classes avant examen des annotations. Indique précisément les démarches d'accès à réaliser plus tard, mais **ne télécharge rien**, n'installe rien, ne lance aucun code, entraînement ou développement. Livrable : `docs/preparation/03_catalogue_datasets.md`, avec comparaisons, liens officiels, décisions proposées, critères d'acceptation, risques, limites, état du projet et prompt de l'étape 4. Reste dans l'étape 3 jusqu'à ma validation explicite.

## 19. Références techniques officielles (consultées pour la conception, non tests)

1. PyTorch / Torchvision, modèles et poids préentraînés : https://docs.pytorch.org/vision/stable/models.html
2. Torchvision, DenseNet121 : https://docs.pytorch.org/vision/main/models/generated/torchvision.models.densenet121.html
3. PyTorch, transfert d'apprentissage : https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html
4. FastAPI, UploadFile : https://fastapi.tiangolo.com/tutorial/request-files/
5. FastAPI, déploiement derrière proxy : https://fastapi.tiangolo.com/advanced/behind-a-proxy/
6. React, création d'application : https://react.dev/learn/build-a-react-app-from-scratch
7. Vite, build de production : https://vite.dev/guide/build
8. Docker Compose, modèle applicatif : https://docs.docker.com/compose/intro/compose-application-model/
9. Docker Compose, gestion de secrets : https://docs.docker.com/compose/how-tos/use-secrets/
10. pydicom, pixel data : https://pydicom.github.io/pydicom/stable/tutorials/pixel_data/introduction.html
11. OWASP, File Upload Cheat Sheet : https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html
12. Grad-CAM, Selvaraju et al. (article scientifique, non documentation d'implémentation) : https://arxiv.org/abs/1610.02391
13. RSNA, challenge officiel : https://www.rsna.org/artificial-intelligence/ai-image-challenge/rsna-pneumonia-detection-challenge-2018
14. VinDr-CXR, PhysioNet : https://physionet.org/content/vindr-cxr/1.0.0/
15. CheXpert, Stanford AIMI : https://aimi.stanford.edu/datasets/chexpert-chest-x-rays
16. Apache Parquet, format columnar/encodage : https://parquet.apache.org/docs/overview/
17. PyTorch, DataLoader, workers et `pin_memory` : https://docs.pytorch.org/docs/stable/data.html
18. PyTorch, guide de performance : https://docs.pytorch.org/tutorials/recipes/recipes/tuning_guide.html
19. Docker, builds multi-stage : https://docs.docker.com/build/building/multi-stage/
20. Docker, optimisation du contexte : https://docs.docker.com/build-cloud/optimization/

**Portée des références :** elles justifient les capacités et précautions de conception ; aucune version exacte de dépendance, licence de dataset, ressource matérielle ni disponibilité cloud n'a été vérifiée expérimentalement à cette étape. La vérification détaillée des datasets appartient exclusivement à l'étape 3.

---

### Bilan de session — clôture de l’étape 2

- **Fichier finalisé :** `docs/preparation/02_architecture_technique.md` V1.1 finale validée.
- **Registres préparés :** `DECISIONS.md` (D01–D10 préservées, A02-01 à A02-07 ratifiées), `STATUS.md` (étapes 1 et 2 validées).
- **Cohérence fonctionnelle :** avenant séparé proposé pour F01/F02 et le statut, à appliquer uniquement après comparaison avec le véritable fichier Git V1.1.
- **Tests exécutés :** aucune installation, collecte, modèle, benchmark, API, contrôle GPU ou déploiement. Vérification effectuée : cohérence documentaire des identifiants, dates, priorités et statut.
- **Points non vérifiés :** versions Git actuelles, droits datasets, compatibilité des labels, GPU, tailles réelles, budget 100 Go mesuré et admissibilité de l’hébergement.
- **Action suivante :** synchroniser prudemment les fichiers Git puis lancer l’étape 3 **uniquement sur demande explicite dans une autre discussion**.

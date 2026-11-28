# PneumoVision AI — Contrat API V1.2

**ID :** S6.13 · **Date :** 28 novembre 2026 · **Version documentaire :** V1.2 — finale validée explicitement sur le plan documentaire ; AV-API-01 intégré.  
**Chemin canonique :** `docs/contracts/api_contract.md` · **Producteur :** M3 Full Stack Engineering ; consommateurs/relecteurs : M2 IA, M3 frontend, M1 Data (droits et diffusion).  
**Portée :** spécification documentaire des six routes validées, sans installation, acquisition, implémentation, exécution technique, entraînement, inférence, mesure ou déploiement. Prototype de recherche, non clinique.

**Historique.** V1.0 : organisation approuvée ; V1.1 : confrontation textuelle, conventions HTTP corrigées et proposées. La porteuse a explicitement approuvé ces corrections, les encodages Base64 float32 LE / masque 0–1 et AV-API-01. V1.2 : intégration de l’interface canonique IA V1.2 et correction ciblée G10 V1.1 ; aucune nouvelle convention scientifique, route ou artefact. Validation conjointe de la rédaction reçue ; valeurs opérationnelles conditionnelles.

## 0. Référentiel, provenance et statut des preuves

Abréviations utilisées dans les références : **IA** = `docs/contracts/model_contract.md` V1.2 ; **Data** = `docs/contracts/data_schema.md` V1.1 ; **01–05** = documents validés dans `docs/preparation/` ; **Index** = `06_index_guides.md` V1.1 ; **Gnn** = guide canonique correspondant dans `docs/guides/`. Les numéros de sections ci-dessous sont ceux des documents originaux, non des résumés. Les mentions historiques « proposé » des contrats IA/Data se lisent à la lumière de leurs journaux de validation finale ; les paramètres explicitement conditionnels restent conditionnels.

| Référence retrouvée (nom de copie consultée) | Version / passages exploités | Rôle |
|---|---|---|
| `model_contract (2).md` | IA V1.1 finale (source historique), révisée V1.2 par AV-API-01 ; §§1–4, 6.1–6.3, 7.1–7.4, 8–10, 12.1–12.3, 13–15, journal final | Types internes, géométrie, erreurs, promotion et invariants |
| `data_schema(3).md` | Data V1.1 finale ; §§5, 5.2, 7, 8.1–8.3, 9, 11–13 | Droits par action, isolation, Dataset, provenance |
| `DECISIONS(20261127-235947).md` | 38 décisions D01–D10, A02-01–07, P3-1–6, T04-01–08, S05-01–07 | Périmètre, choix de pile et contraintes |
| `STATUS (7).md` | historique intégral textuel jusqu'à la clôture S6.12 ; 533 lignes référencées | 13/19 validés ; G01–G10, contrats Data/IA validés |
| `01_conception_fonctionnelle(2).md` et `01_conception_fonctionnelle_avenant_coherence(1).md` | 01 V1.1, §§6, 10, 13 et avenant approuvé sur priorités | Recherche, F01–F17, périmètre et acceptation |
| `02_architecture_technique(2).md` | 02 V1.1, §§6.1–6.2, 8.3–8.4, 9–11, 14 | Monolithe, six routes, enveloppe, sécurité, Docker |
| `03_catalogue_datasets.md` | 03 V1.1, §§3, 5–6 | 100 Go, plans A/B/C, indépendance et conditions de bascule |
| `04_solutions_techniques.md` | 04 V1.1, §§4–7, 9.1, 11, 13 | T04, ressources, viewer léger, formats, concurrence |
| `05_structure_repository.md` | 05 V1.1, §§2, 4, 6.2–6.3, 7–8 | Chemins, interfaces, mêmes six fichiers/endpoint, erreurs |
| `06_index_guides.md` | Index V1.1, §§2, 4.3–4.4, 5, 7 | Ordre, exigences de contrat, validation croisée |
| G01 `G01_imagerie_dicom(2).md` ; G02 `G02_acces_licences_datasets (1).md` ; G03 `G03_qualite_preprocessing_annotations(3).md` | guides validés, principes d'admission, décodage/photométrie, droits et preprocessing | Pas de deuxième recette, pas d'anonymisation supposée |
| G04 `G04_splits_dataset_builder(2).md` ; `C01_G04_correction_approuvee(1).md` | G04 §7, §15 ; fiche C01 | Sept métadonnées privées ; texte §15 non corrigé dans cette copie, suivi C01 ouvert |
| G05 `G05_pytorch_cnn_baseline (2).md`, G06 `G06_densenet121_transfer_learning (2).md`, G07 `G07_finetuning_entrainement_multisource (1).md` | guides validés, architecture, shape, entraînement et gel | Aucun entraînement en runtime, choix sur val seulement |
| G08 `G08_metriques_calibration_validation_externe(2).md` | §§3.6–3.8, 4, 7.2, 9.2, 9.7, 13, 16–17 | Statuts, métriques, méthode et rapports P1 |
| G09 `G09_gradcam_explicabilite (1).md` | §§3.7, 4.6–4.9, 7.1–7.4, 9.4–9.6, 13, 16 | Repères, parité, couverture, aucune carte fictive |
| G10 `G10_inference_export_artefacts (1).md` (source V1.0 ; révision ciblée V1.1) | §§3.5, 7.1–7.5, 9.3–9.6, 13, 18 et bilan | Moteur, contrôle tous forwards, six fichiers et gates |

**Modalité de consultation.** Les fichiers visibles initialement dans le projet (DECISIONS 10 IDs et ancien STATUS) n'étaient pas les bonnes versions. Les références ci-dessus ont été retrouvées par identité et version dans la bibliothèque du même projet et extraites textuellement. Pour IA et G10, la récupération des sections au-delà de la limite initiale de 1000 lignes a été faite séparément ; la fin de G10 et le journal final IA sont disponibles. L'export brut des copies Library/Project était refusé : pas de certification SHA-256 des octets originaux, pas de prétention à un audit Git. La confrontation porte sur les textes effectivement extraits et les sections normatives pertinentes, non sur une installation. Le dossier PDF V3 et la copie initiale 01 ne prévalent pas sur les versions validées. Lors de V1.1 aucun contrat/guide source n’avait été réécrit ; V1.2 intègre uniquement AV-API-01 au contrat IA et la correction ciblée G10. Les autres références demeurent inchangées. Les ressources officielles déjà référencées par 02, 04, G08–G10 restent valables comme lectures documentaires ; aucune vérification de version installée n'est revendiquée.

**Règle de priorité.** Décisions ratifiées + contrats Data/IA validés > schémas indicatifs historiques de 01–06 et V1.0 API. En cas de contradiction réelle avec une décision ou un contrat, suspendre la modification et soumettre un avenant. Les conventions HTTP V1.1 conservées ci-dessous ont été approuvées par la porteuse ; cette rédaction V1.2 est validée par la porteuse ; revue individuelle M1/M2/M3 reste à attester (Index §4.4) ; elles ne créent aucun 39e ID. Aucun changement de la cible scientifique, des splits, des droits ou de la procédure de promotion.

## 1. Objet, frontières et architecture conservée

### 1.1 Flux de confiance et responsabilités

```
M1 / M2 / évaluateur habilité (hors ligne, zone privée)
  → bundle immuable autorisé + agrégats/exemples autorisés
  → M3 API : vérification des droits et du bundle, moteur IA local
Navigateur React / Viewer
  → HTTP multipart (un fichier autorisé, option Grad-CAM)
  → FastAPI : admission transport, limites, politique de diffusion
  → Engine.decode_image → Engine.prepare_image → Engine.predict
                                └ image canonique affichable : PreparedImage.canonical_display §4.1
  → si admissible : Engine.generate_gradcam(même PreparedImage, predicted_index)
  → vérification interne des identités, parité et géométrie
  → projection HTTP autorisée, sans scoring ni preprocessing supplémentaires
  → JSON : prédiction + image canonique + géométrie + XAI éventuelle
```

M1 contrôle provenance, accès, droits et version des données (Data §§5, 8), pas de données brutes dans le runtime M3. M2 possède l'implémentation partagée du décodage, des transformations, des scores, de l'abstention, de Grad-CAM, de la couverture et des métriques ; le backend appelle cette implémentation sans la reproduire. L'évaluateur habilité garde les tests réservés, remet des agrégats autorisés après gel. M3 transporte, vérifie la conformité des objets, limite les ressources, filtre les métadonnées et sérialise. Le frontend affiche et contrôle l'ergonomie (zoom/alpha) ; aucune décision IA, aucune normalisation du tenseur, aucun nouveau score, aucun calcul Grad-CAM, aucune reconstruction de géométrie scientifique.

Monolithe modulaire synchrone (A02-01/02), FastAPI/Pydantic v2, Uvicorn initialement un processus, React/Vite/TS/Tailwind et viewer léger (T04-06). Docker Compose `web` + `api` local, image modèle approuvée ou montage lecture seule ; pas de DB, queue externe, stockage d'uploads, microservice IA supplémentaire, PACS, authentification clinique ou route d'administration. Pas de lecture réseau implicite, de téléchargement de poids ni de sélection de modèle par le client. Pas de train/evaluate/export dans runtime. Aucune septième route métier ni septième fichier de release. P0 : PNG/JPEG, upload admissible, aperçu/zoom simple, classification réelle conditionnelle, Grad-CAM, métriques et exemples autorisés ; P1 : DICOM web, réglages avancés, abstention/calibration validées et extensions déjà décidées. DICOM source Data peut être indispensable indépendamment de l'UI. F17 mise en ligne conditionnelle ; local reproductible obligatoire pour A/B/C.

### 1.2 Interface interne exacte (IA §§6.2.1, 7.1–7.3)

Signatures conceptuelles déjà validées, **non redéfinies** :

```text
load_engine(release_dir: AuthorizedLocalPath, device: ApprovedDevice) -> Engine
engine.decode_image(content: BoundedBytes, format: ValidatedFormat) -> DecodedImage
engine.prepare_image(image: DecodedImage) -> PreparedImage
engine.predict(image: PreparedImage) -> PredictionResult
engine.generate_gradcam(image: PreparedImage, class_index: int) -> GradCAMResult
```

- `Engine` : état chargé, six fichiers vérifiés, identité de release et droits, device approuvé ; serveur seul choisit chemin et device.
- `DecodedImage` : `pixels` CPU H×W mono ou H×W×3 RGB, dtype initial réel ; `format: png|jpeg|dicom`, `decode_context: DecodeContext`. Ce contexte (§7.1.1 IA) est construit par décodeur de confiance : `format`, `raw_hw`, `frame_count`, `decoded_dtype`, `decoded_channels`, `pixel_representation_stage`, `decoder_ref`, `rendered`, `dicom`, avec règles par format. `RenderedDecodeContext` et `DicomDecodeContext`, LUT/masques et tags restent privés. Aucun de ces objets n'est un champ multipart ou un objet HTTP. Ne pas injecter de contexte, orientation, window, normalisation, classe ou prétraitement à partir du client.
- `PreparedImage` : `tensor` float32 CPU [1,3,224,224] fini, `geometry`, `model_version`, `preprocess_version`, `context_id` opaque éphémère ; `canonical_hw` dérivé de `geometry`, pas indépendant. Mêmes tenseur et géométrie immuables pour les deux passes. `canonical_display: CanonicalDisplay` obligatoire selon IA V1.2 §7.1.2 ; mêmes contexte, géométrie et durée de vie (§4.1).
- `PredictionResult` : statut interne `ok|abstained`, erreurs levées via `IAError` ; `GradCAMResult` : `ok|unavailable`, mêmes versions/contexte et géométrie, `pass_logits` privés. IA §9 est l'unique catalogue d'erreurs métier internes, voir §7.
- `BoundedBytes` n'est pas une garantie d'admissibilité : l'API vérifie transport et admission de premier niveau, le moteur valide le profil web et réalise le décodage scientifique, y compris recontrôles après décodage. Même recette déterministe que Data sur domaine commun ; le triplet Dataset `(image,target,metadata)` et ses sept clés restent strictement inchangés (Data §9 ; IA §3.2). Aucun montage de Gold/manifestes privés, ACL ou tests dans `serve`.

Les sorties de modèle sont logits [B,K], frontière runtime float32 ; prédiction unitaire B=1, K issu du mapping audité. Le backend ne fixe ni K=3 ni indices médicaux avant audit (D04). Les scores dans l'ordre `class_order`, règle argmax/égalité et éventuelle abstention sont des **résultats IA**, pas un calcul API. Vérifications d'intégrité (finitude, forme, égalité, cohérence) ne remplacent pas les calculs scientifiques. Un échec ne devient pas un score nul ni une autre release.

## 2. Conventions globales de transport et versions

- URI `/api/v1` inchangée (major v1). `api_version: "1.2"` désigne la révision du contrat de transport, distincte de `artifact_schema_version: "1.1"`, `model_contract_version: "1.2"`, `data_contract_version: "1.1"`, `model_version`, `mapping_version`, `preprocess_version`, `split_version`, `dataset_release_id`. **Pas de champ `release_id` inventé** : le dossier et l'identité de release IA sont `model_version`. Les versions de Data ne sont pas des versions API. Une API v1.2 ne change aucune recette ni classe. V1.0 n'était pas définitivement validée ni implémentée ; aucun client déployé présumé. Les champs V1.0 incompatibles sont remplacés (pas de doubles alias).
- JSON UTF-8, valeurs finies uniquement ; aucun NaN, Infinity, clé dupliquée, coercition bool→int, champ inconnu ou valeur par défaut scientifique. Toutes les clés définies sont requises sauf option multipart explicitement facultative. `null` = absence prévue par le type, distincte de chaîne vide, zéro ou tableau vide. Tableaux dans l'ordre canonique ; entiers JSON stricts pour indices, dimensions, effectifs. Les nombres float IA exposés en JSON conservent assez de chiffres pour round-trip float32 (scores) ou précision double de la source (matrices, métriques) ; l'UI arrondit **uniquement** à la présentation. Aucun recalcul de score à la réception.
- `request_id` string aléatoire opaque produit par le serveur pour chaque requête (y compris erreurs ; exemple UUID v4), jamais nom de fichier, hash patient, ID DICOM ou `context_id`. Même valeur dans `X-Request-ID` de réponse et corps. L'ID client éventuel n'est pas l'ID de confiance. Horodatages de métriques/provenance UTC RFC 3339 ; pas d'heure inventée pour une mesure absente.
- GET sans corps, ni query/path métier. POST exclusivement `multipart/form-data` avec boundary valide ; pas de JSON d'image, ni de URL, ni de batch. `Accept: application/json`. Erreurs structurées (§7) et `Cache-Control: no-store` sur réponses de prédiction, catalogue contenant pixels, métriques, erreurs et état modèle. Les couches proxy peuvent échouer avant FastAPI : normaliser si possible, sinon frontend traite HTTP non-JSON/réseau comme indisponibilité sans tenter de lire un score. Ne pas mettre de contenu sensible dans l'en-tête ou l'URL.
- Pas de 206 pour résultat XAI partiel, ni de 202/job asynchrone. HEAD/OPTIONS d'infrastructure, OpenAPI généré localement (documentation non métier, désactivable en public), ne sont pas des endpoints métier supplémentaires. Pas de webhook, pagination obligatoire, GET de résultat ou téléchargement temporaire. Aucune persistance par `request_id`.

### 2.1 Modèle de décision des statuts

| Niveau | Valeurs exactes / origine | Interprétation |
|---|---|---|
| `PredictionResult.status` (IA) → `prediction_status` (HTTP) | `ok`, `abstained` | Jamais `partial`, `error`, `unavailable` dans un PredictionResult ; échec lève IAError |
| `PredictResponse.status` (HTTP) | `ok`, `partial` | Prédiction IA valable ; `partial` uniquement XAI demandée pour classe prédite, mais indisponible ou transport XAI impossible, image canonique toujours fiable |
| `gradcam.status` (HTTP) | `ok`, `unavailable`, `not_requested`, `not_applicable` | Les deux premiers correspondent à IA §7.3 (ou échec transport explicitement marqué) ; les deux derniers sont états **de l'orchestrateur HTTP**, pas de nouveaux GradCAMResult |
| `MetricEntry.status` | `measured`, `not_evaluated`, `deferred`, `not_applicable`, `withheld`, `invalidated` | Statuts normatifs IA §10.4 ; aucune assimilation à status HTTP |
| `MetricsResponse.status`, `ExamplesResponse.status` | `available`, `not_available` | Disponibilité du contenu autorisé, pas une mesure clinique |
| `ReadyResponse.status` | `ok`, `not_ready` | Autorisation et capacité réelles du périmètre, non simple chargement de poids |
| `promotion_level` | `limited_demo`, `complete_mvp` | Projection de `provenance.promotion.level` **seulement après** gates et preuve d'approbation ; `null` lorsque aucune release promue n'est disponible/communicable dans l'enveloppe qui le permet |

## 3. Catalogue exclusif des six routes

Toutes renvoient un objet JSON (hors erreur proxy non contrôlable). Les colonnes indiquent les statuts métier ; le tableau OpenAPI §5 liste aussi les erreurs transversales. Les exemples complets du §10 sont hypothétiques, aucun serveur exécuté.

| Méthode et route | Entrée | 200 | Autres réponses métier |
|---|---|---|---|
| GET `/health` | aucune | `HealthResponse` | 500/503 si infrastructure indisponible ; processus vivant ne prouve pas modèle prêt |
| GET `/ready` | aucune | `ReadyResponse` status=ok | 503 même schéma status=not_ready ; erreur inattendue normalisée |
| GET `/api/v1/model-info` | aucune | `ModelInfoResponse` | 503 si absence, intégrité/droits ou métadonnées indispensables non établis |
| GET `/api/v1/metrics` | aucune | `MetricsResponse` available/not_available | 503 si registre/bundle illisible ou invalide ; 500 si défaut interne |
| GET `/api/v1/examples` | aucune | `ExamplesResponse` available/not_available | 503 si catalogue/contrôle de droits indisponible ; 500 si défaut interne |
| POST `/api/v1/predict` | multipart `file` obligatoire, `include_gradcam` facultatif | `PredictResponse` ok/partial, y compris abstention valide | 400/403/413/415/422/429/500/503 (504 passerelle) ; aucune prédiction factice |

### 3.1 GET /health

`HealthResponse` = `request_id`, `api_version`, `service="pneumovision-api"`, `status="ok"`. 200 signifie que le processus HTTP répond ; pas de lecture Data, pas de forward, pas de vérification complète à chaque ping, pas de détails système/stack/OS. Même si aucun modèle n'est disponible ou si droit révoqué, health peut être 200. `/ready` est le contrôle de capacité autorisée distinct.

### 3.2 GET /ready

`ReadyResponse` = `request_id`, `api_version`, `status:ok|not_ready`, `model_loaded:bool`, `release_verified:bool`, `prediction_available:bool`, `gradcam_available:bool`, `examples_available:bool`, `model_version:string|null`, `promotion_level:PromotionLevel|null`, `reason_code:ReadyReason|null`, `research_only:true`.

`ReadyReason` (façade publique) = `MODEL_UNAVAILABLE|SERVICE_UNAVAILABLE|POLICY_UNAVAILABLE|CANONICAL_INTERFACE_PENDING|EXAMPLES_UNAVAILABLE`. Les détails d'intégrité/droits sont masqués en raison publique générique, audit interne autorisé. 200 exige modèle chargé et droits actuels, bundle réellement approuvé et vérifié, capability de prédiction ET capacité XAI P0 éprouvée dans le périmètre, politique d'admission et limites effectives approuvées, interface canonique approuvée et utilisable. Si mode exemples seulement, catalogue autorisé non vide et au moins un exemple admissible pour le périmètre. `reason_code=null`, `model_version` et `promotion_level` non null et communicables. Un incident XAI **sur une image** peut être partiel sans invalider readiness ; incapacité XAI systémique, absence de validation de la fonction P0, mismatch structurel, droits expirés ou perte d'intégrité → non ready, pas de promotion par simple chargement. Une saturation ponctuelle d'admission ne fait pas automatiquement perdre une release valide ; indisponibilité durable/capacité non sûre => 503 readiness.

503 : status=not_ready, `reason_code` non null, les booléens reflètent les contrôles réellement satisfaits et communicables, prediction_available=false, gradcam_available=false (aucune requête réelle acceptée tant que non ready). `model_loaded` peut être vrai alors que l'usage est interdit. Si identité/promotion absente, invalide ou non diffusable, champs null (ne jamais exposer le niveau demandé d'un brouillon ni celui d'un mock). Si release toujours valide mais runtime momentanément indisponible, identité/niveau peuvent rester connus si autorisés, sans certifier readiness. Aucun appel au test final, aucune mesure clinique au ping. La réponse 503 de readiness reste ce schéma (exception explicite à ErrorResponse), sauf panne inattendue avant construction. Le backend vérifie de nouveau les droits et l'instantané de release à l'admission et avant émission des résultats.

### 3.3 GET /api/v1/model-info

200 : projection **allowlist** d'un même bundle authentifié, pas un dump du registre ni des poids. Les champs sont définis §5, leurs sources :

| Champ public | Source et invariant |
|---|---|
| `model_version`, `artifact_schema_version`, `architecture`, `architecture_version`, `training_stage`, `task`, `input_shape`, `input_dtype`, `output_dtype`, `output_type`, `num_classes`, `class_order`, `mapping_version`, `preprocess_version`, `scoring` | `model_config.json` IA §10.2 ; identités exactes ; `scoring` reprend `ScoringConfig` sans renommer les méthodes |
| `allowed_formats`, `web_limits` | `preprocess.json` IA §10.3 : equality `allowed_formats = decode.web_limits.formats` ; jamais `data_limits` pour upload |
| `plan`, `experiment_id`, `promotion_level`, `deferred_experiments`, `limitations` | `provenance.json` IA §§10.5, 12.1 : projection approuvée des champs correspondants ; `promotion_level` ← promotion.level ; limitations autorisées du bundle et de la promotion, pas de divulgation des preuves privées |
| `prediction_available`, `gradcam_available` | capacité runtime dans ce périmètre, non un score ; disponibilité constatée, pas une promesse pour toute image |
| `admission_mode`, `transport_limits` | politique Web M3 approuvée et cohérente avec profil du bundle ; bornes effectives (§6), jamais des chiffres de démo |
| `request_id`, `api_version`, `model_contract_version`, `research_only`, `warning` | HTTP/identité documentaire et avertissement non clinique |

`architecture` = `cnn_baseline|densenet121`, `training_stage` = `baseline|feature_extraction|finetuning|multisource`, `task=exclusive_multiclass`, `input_shape=[null,3,224,224]`, `input_dtype=output_dtype=float32`, `output_type=logits` ; K>0 audité, `class_order` K uniques et exactes. `scoring` : method `softmax|temperature_softmax`, temperature positive finie ou null, calibration_ref string/null, abstention_enabled bool, abstention_threshold [0,1]/null, abstention_ref string/null. Brut : temperature/ref null ; calibré : preuve val/T valides ; disabled : seuil/réf null ; enabled : seuil/réf approuvés ; modèle et rapports concordants. Les références opaques ne sont publiques que si explicitement autorisées comme telles. Aucun alias/réf inventé : si un champ nécessaire ne peut être divulgué, la projection est refusée pour ce destinataire (503 générique), plutôt qu'un `ScoringConfig` trompeur.

Peut être 200 lors d'une indisponibilité **runtime temporaire** si l'instantané promu, les droits et les métadonnées sont toujours valides ; les flags de capacité reflètent `/ready` au moment de la lecture. Ne pas répondre 200 pour modèle non promu/fixture, version inconnue, autorisation manquante ou bundle altéré. Aucun `run_id`, chemin de checkpoint, hash privé, digest manifestes/tests, noms de patients ou tags. Les états peuvent évoluer entre appels ; le frontend compare `model_version` des réponses, ne mélange pas deux versions et recharge les métadonnées en cas de différence.

### 3.4 GET /api/v1/metrics

Ne lit **que** `metrics.json` de la release vérifiée et une projection de ses métadonnées autorisées ; jamais Data privée ni évaluation live. `MetricsResponse` = `request_id`, `api_version`, `status:available|not_available`, `promotion_level:PromotionLevel|null`, `plan:A|B|C|null`, `deferred_experiments:list[Experiment]`, `metrics:PublicMetrics|null`, `reason:string|null`, `warnings:list[string]`, `research_only:true`.

`PublicMetrics` conserve les **noms, types, unités et statuts** IA §10.4 : `artifact_schema_version`, `model_version`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `class_order`, `evaluation_protocol_ref`, `evaluation_protocol_sha256` (nullable), `entries`, `calibration`, `abstention`, `limitations`. Aucun alias `sample_count`, `evaluation_sets`, `accuracy_percent`, `score_kind` ou table parallèle. `entries` contient `MetricEntry` tel que défini §5.4, incluant `EvaluationScoring` pour chaque ligne, `PerClassMetric`, `LatencyMetric`, `CalibrationReport`, `AbstentionReport` et leurs évaluations. Les valeurs HTTP sont fractions [0,1] si ce sont des métriques de proportion ; latence en ms, effectifs entiers, matrices ligne vrai/colonne prédit. Pas d'arrondi ni recomposition des mesures par M3.

**Disponibilité et absence.** `available` si au moins une entrée mesurée réellement communicable et projection cohérente ; `metrics` non null, `reason=null`. `not_available` : registre fonctionnel mais aucune release/métrique autorisée pour le destinataire, ou aucune projection communicable ; `reason` explicite et `metrics=null` si aucune projection licite. Si un snapshot approuvé et communicable contient uniquement des états non measured pour le sous-périmètre, il peut exposer ces états (`metrics` non null) sans chiffres ; **ce sous-périmètre n'autorise pas une promotion ready** si val communicable obligatoire manquante. Les statuts non mesurés d'une release valide restent visibles dans un payload `available` si val est mesurée. En absence d'identité autorisée, `promotion_level=plan=null`, `deferred_experiments=[]`. Un `not_available` HTTP n'est ni une entrée `not_evaluated` fictive, ni une preuve d'échec scientifique ; ne pas fabriquer les trois lignes de split sans source. 503 si un registre attendu est illisible/incohérent/invalide ou si le contrôle de diffusion ne peut être établi sûrement ; pas d'ancien résultat ou d'autre release de secours. Une indisponibilité connue (pas de release active configurée et aucun registre à lire) peut donner 200 `not_available` sans métrique ; `/ready` reste 503. En cas de révocation, bloquer l'usage et la diffusion concernés.

**Projection des droits, sans modification d'artefact** (Data §5.2, IA §§10.4, 10.5, 12.1.1 ; G08 §7.2) : vérifier `metrics_disclosure`, l'audience, les droits des données de développement et des tests, les références et agrégats. Toutes les identités obligatoires et références de protocole/calibration/abstention doivent être communicables ; sinon refuser la projection, pas de fausse référence ni `calibration=null` pour cacher un rapport existant. `evaluation_protocol_sha256` reste null si non autorisé, jamais digest de manifeste. Pas de données brutes, logits individuels, courbes/IC non autorisés, effectifs réservés avant gel ou preuve privée. Une ligne `scope=source` dont le nom n'est pas diffusable est omise avec note générique et les rapports liés omis en même temps ; ne pas la transformer en agrégat. Ne pas recomposer un agrégat à partir de lignes autorisées. Si la ligne est communicable comme existence mais ses mesures interdites, projeter `status=withheld`, toutes valeurs/date/effectifs/matrice/per_class/latency null, raison publique sobre ; le fichier privé n'est pas modifié. Conserver `invalidated`/`deferred`/`not_evaluated`/`not_applicable` si ces états sont autorisés ; ne jamais transformer `withheld` en `not_evaluated` ou en 0. Plan C conserve `test_external=deferred` sans chiffres, y compris P1 ; si l'existence même du report n'est pas communicable, aucune projection ne peut être publiée. Pour une entrée measured, n_patients peut être null si non attesté ou non autorisé avec motif, conformément à IA ; si un ensemble de mesures ou les effectifs/matrice/per_class obligatoires ne sont pas diffusable, toute la ligne est withheld. `latency` n'est publiée que si mesure et contexte autorisés ; sinon null et motif, sans déclarer une mesure non réalisée. Si rapport calibration/abstention lié à ligne withheld, son état et chiffres sont également withheld/null ; un rapport lui-même non communicable dans ses champs obligatoires bloque la projection. Garder les clés exactes et ne publier aucune valeur de rapport interdite. Ne pas présenter une release `complete_mvp` pour une audience à laquelle un test obligatoire devient withheld. Réduire périmètre seulement après revue et nouvelle approbation/release si nécessaire ; ne pas rétrograder automatiquement pour contourner les gates.

### 3.5 GET /api/v1/examples

Le catalogue contient exclusivement des **fichiers complets explicitement autorisés pour l'audience et pour l'inférence** (M1/M3), non des chemins locaux et non des miniatures qui seraient ensuite envoyées à la place de l'image autorisée. `ExamplesResponse` = `request_id`, `api_version`, `status:available|not_available`, `count:int>=0`, `items:list[ExamplePublic]`, `reason:string|null`, `warnings:list[string]`, `research_only:true`. Chaque `ExamplePublic` = `example_id`, `title`, `format`, `media_type`, `byte_length`, `data_base64`, `license_note`, `redistribution_verified:true`, `is_synthetic:bool`, `research_only:true`. `example_id` opaque de catalogue, sans ID de patient/source privée ; titre et note licence nettoyés et approuvés. P0 `png|jpeg`, `media_type=image/png|image/jpeg` exactement correspondant ; catalogue public exclusivement images synthétiques/non-patient autorisées, jamais examen réel d'un patient, conformément à IA §9 et 02 §10.1. DICOM P1 concerne upload contrôlé local ; pas de fichier DICOM brut dans le catalogue public. Si exemples DICOM locaux ultérieurs, validation explicite du périmètre P1 et de l'extension du schéma avant exposition ; non obligatoire ici.

Les octets Base64 sont **le fichier exact autorisé**, que le frontend convertit en Blob/File pour le même POST `file`, sans recompression, changement de pixels ni route `predict/{example_id}`. `byte_length` correspond aux octets décodés ; encodage strict §4.2. Le backend vérifie les droits actuels, les limites `web_limits`, le domaine, et le droit de diffusion du fichier complet, pas simplement celui d'un aperçu. Une image synthétique peut servir de démo de transport autorisée sans être un modèle/score fictif ; **ne pas revendiquer validité scientifique du domaine sur une illustration**. Les exemples réels locaux admissibles exigent toutes preuves de droits/désidentification et restrictions d'usage ; jamais de transfert public de pixels patients. Sans exemple autorisé, 200 `not_available`, `count=0`, `items=[]`, motif ; `available` implique count>0, count=len(items), IDs uniques et raison null. Limites nombre, octets par item et corps total (§6) ; ne pas tronquer silencieusement un fichier, ne pas retourner de liste non vérifiée. Si filtrage autorisé fait dépasser la borne, sélectionner un sous-ensemble déterministe autorisé et signaler catalogue borné ; si aucun item admissible, liste vide avec motif. Aucun nouvel endpoint de pagination/preview/download. Si mode `approved_examples_only`, admission POST applique côté serveur l'allowlist d'identité **des octets** de chaque exemple actuellement approuvé (hash local privé ou comparaison exacte, pas ID client) ; toute image hors liste est refusée 403 même avec MIME valide. Une simple case de consentement ne suffit pas. En l'absence de politique d'admission sûre, mode exemples uniquement ou démo locale non publique.

### 3.6 POST /api/v1/predict — multipart

| Champ | Type OpenAPI / Pydantic conceptuel | Règles |
|---|---|---|
| `file` | `string`, `format: binary`, `UploadFile` obligatoire | exactement une part fichier non vide ; PNG/JPEG P0 ; DICOM P1 explicitement activé, format et syntaxe dans profil web ; nom original non fiable et non conservé |
| `include_gradcam` | booléen multipart textuel, facultatif ; défaut `true` | accepte exactement `true` ou `false` en minuscules ASCII ; analyse explicite avant bool strict ; duplicat, autre texte ou part fichier interdits |

Pas de `class_index` public, seuil, score, ID release, URL, chemin, tensor, DICOM context, `example_id` substitut de fichier ni autre part. Champs inconnus/dupliqués et fichier manquant/vide → 400 ; champ optionnel présent mais valeur hors enum → 422 `INVALID_FORM_FIELD`. Type global non multipart → 415 ; boundary illisible → 400. Les métadonnées HTTP `filename`, extension, MIME sont indices non fiables ; extension/MIME annoncés cohérents avec contenu détecté selon §6. `application/octet-stream` (ou absence de MIME précis) seulement si type réel déterminé avec décodeur audité et politique configurée ; pas une autorisation implicite DICOM. MIME image connu mais discordant → 415. Aucun fichier arbitraire/zip/svg/PDF/GIF/TIFF, polyglotte ambigu ou image multiframe. Pas de proxy fetch de fichier distant.

**Requête illustrative, non exécutée** (les octets figurés ne sont pas une image et ce texte n'est pas un fichier de test) :

```http
POST /api/v1/predict HTTP/1.1
Host: localhost:8080
Accept: application/json
Content-Type: multipart/form-data; boundary=toyBoundary

--toyBoundary
Content-Disposition: form-data; name="file"; filename="exemple.png"
Content-Type: image/png

[octets PNG autorisés]
--toyBoundary
Content-Disposition: form-data; name="include_gradcam"

true
--toyBoundary--
```

Ordre logique d'une requête : contrôle transport/admission → instantané de release autorisé et capacité → `decode_image` → `prepare_image` → contrôler image canonique/geometry et budget de réponse de base → `predict` → contrôle PredictionResult → si requested et status ok, `generate_gradcam` avec **predicted_index** non nul → contrôler contexte/versions/classe/géométrie/pass_logits → projection/encodage → recontrôle droits et release non retirée → réponse, purge. Si `include_gradcam=false`, aucun calcul XAI ; si abstained, aucune carte automatique (pas d'option classe en P0/P1 actuel) ; pas de création d'un GradCAMResult pour les cas non appelés. Ne pas bloquer les threads HTTP avec travail non borné ; exécution synchrone bornée au sens A02-02, sans queue de tâches externe. `request_id` et contexte interne ne se substituent pas. Toute requête garde un snapshot immuable jusqu'à fin (voir §6.4). Un clic double ne crée pas un cache ou historique patient.

## 4. Résultat prédictif, géométrie et transport des pixels

### 4.1 Image canonique — AV-API-01 intégré au contrat IA V1.2

L’avenant approuvé est intégré dans IA V1.2 §§7.1 et 7.1.2, qui sont désormais l'unique norme interne. L'API consomme `PreparedImage.canonical_display: CanonicalDisplay` non nullable, contenant `png_bytes: BoundedBytes`, `channels: Literal[1,3]`, `bit_depth: Literal[8]`. L'en-tête PNG doit donner exactement `geometry.canonical_hw`, sans dimension indépendante. Le moteur M2 capture le raster dans le même preprocessing partagé après orientation/photométrie approuvées, avant géométrie modèle et standardisation. Projection d'affichage uniquement : si recette canonique finie [0,1], q=floor(255*v+0.5) par composante, PNG L/RGB 8 bits sans perte sur ce raster ; hors domaine, mapping visuel approuvé requis avant service. Aucune quantification du tensor ou de Grad-CAM, aucune transformation géométrique supplémentaire, aucun second preprocessing M3. Ne pas reconstruire à partir du tensor, de l'upload brut ou des matrices.

Correspondance HTTP : `canonical_image.data_base64` = Base64 standard des `png_bytes` exacts ; `byte_length` = longueur des octets ; `channels` et `bit_depth` recopiés ; `hw` = `geometry.canonical_hw` après vérification en-tête ; `media_type` et `encoding` constantes. M3 contrôle le format, dimensions, bornes, identité parent et politique de diffusion, ne refait ni orientation ni photométrie ni réencodage. Aucun tag, identifiant, contexte privé ou chemin transmis. Les octets sont éphémères, purge et absence de cache/logs selon §6 ; bornes numériques à confirmer après mesures. La projection doit être tracée par la recette et l'implémentation approuvées, preuve de parité et approbation de promotion ; six artefacts et leurs schémas 1.1 inchangés. Si insuffisant, avenant spécifique avant service.

Interface/recette non supportée : non ready/503 ; rattachement invalide : CONTEXT_MISMATCH, 500 entier ; raster absent/malformé par défaut interne : INTERNAL_ERROR 500 ; entrée inadmissible ou ressources épuisées : codes existants selon cause. Pas de réponse 200 sans image canonique valide, même si Grad-CAM est indisponible. Aucun nouveau code IA. `CANONICAL_INTERFACE_PENDING` reste le code HTTP existant de readiness pour capacité opérationnelle canonique non démontrée (non une approbation d'avenant en attente).

### 4.2 Encodage de transport approuvé — données numériques sans perte

Base64 RFC 4648 standard avec padding, alphabet A–Z a–z 0–9 + /, pas de retour ligne, pas d'enveloppe `data:` dans `data_base64`, pas d'URL ni de Base64 URL-safe. Validation stricte de l'alphabet/padding et des longueurs encodée/décodée **avant allocation excessive** ; ne pas accepter encodages ambigus. `byte_length` = taille des octets après décodage Base64, et longueur Base64 = `4*ceil(byte_length/3)`. Aucun fichier intermédiaire persistant. Les trois payloads sont dans la même réponse JSON ; aucune route, cache image, URL signée, archive, compression applicative imbriquée ni nouveau service. Pas de dépendance obligatoire pour codec XAI.

| Objet HTTP | Représentation et contraintes |
|---|---|
| `CanonicalImage` | `media_type:"image/png"`, `encoding:"base64"`, `hw:[Hc,Wc]`, `channels:1|3`, `bit_depth:8`, `byte_length:int>0`, `data_base64:string` ; PNG affichage selon IA V1.2 §7.1.2, dimensions en-tête exactes, mono L/RGB sans alpha/EXIF/texte/métadonnées sensibles. Le PNG est un affichage, non un tensor d'inférence. |
| `HeatmapPayload` | `encoding:"base64"`, `dtype:"float32"`, `byte_order:"little"`, `order:"C"`, `shape:[Hc,Wc]`, `byte_length:4*Hc*Wc`, `data_base64:string` ; IEEE 754 binary32, row-major (offset en octets 4*(i*Wc+j)), petit-boutiste même sur machine d'autre endianness. Exactement les bits float32 IA (fini [0,1]), sans arrondi, palette, normalisation supplémentaire, PNG ou conversion float16/uint8. |
| `ValidMaskPayload` | `encoding:"base64"`, `dtype:"uint8"`, `logical_dtype:"bool"`, `order:"C"`, `shape:[Hc,Wc]`, `byte_length:Hc*Wc`, `data_base64:string` ; un octet par booléen IA : 0=false, 1=true, aucun autre octet. Offset i*Wc+j. Pas de bitpacking ni ambiguïté d'ordre ; booléens conservés sans perte. |

`HeatmapPayload` et `ValidMaskPayload` sont des **adaptations HTTP** de `GradCAMResult.heatmap` et `valid_mask` (float32 CPU et bool CPU, IA §7.3), pas de nouveaux tenseurs métier. Copier en mémoire contiguë row-major uniquement si nécessaire (pas de transpose scientifique), représenter l'endianness explicitement. En navigateur, lire l'entête, valider la taille, utiliser DataView float32 little-endian ou équivalent vérifié, pas de supposition d'endianness hôte ; mask en Uint8Array. Décodeur et frontend rejettent longueur/shape/dtype/valeurs invalides ; pas d'overlay sur donnée incohérente. `valid_mask=false` impose heatmap=0 de stockage (0.0 numérique), mais transparent en rendu ; ne jamais interpréter comme score d'absence. Un gradient non valide/une carte constante donne **null** et code XAI, jamais un raster de zéros de substitution. Si status ok, masque non vide avec au moins un centre couvert, valeurs conformes et parité attestée ; le moteur reste autorité sur normalisation/constante/tolérances. Le backend ne recalcule pas la carte ni le masque d'après les rectangles.

**Choix et comparaison.** Un tableau JSON de Hc×Wc nombres serait simple mais volumineux et ambigu sur la précision/ressources ; PNG 8/16-bit de CAM impose une quantification non approuvée (refusé) ; image colorisée écrase données numériques/masque (refusée) ; compression binaire optionnelle ultérieure nécessiterait codec, limites de décompression et avenant transport, non indispensable. Base64 float32+masque uint8 est transparent, réversible bit-à-bit, compatible JSON et simple à valider ; coût réseau et mémoire reconnu. L'encodage PNG d'affichage AV-API-01 ne s'applique **jamais** à la CAM. L'éventuel passage à une représentation comprimée sans perte ne peut être imposé sans nouvelle validation et tests de round-trip.

### 4.3 Géométrie : projection exacte de IA §6.3 / G09 §§4.7, 7.1

Les champs `geometry` publics sont les **champs exacts** de `PreparedImage.geometry` (et égalité à `GradCAMResult.geometry` si ce dernier existe). `coordinate_convention:"xy_pixel_edges"` et `reference_frame:"canonical_display"` sont deux métadonnées HTTP constantes provenant de `preprocess.json.geometry` (IA §10.3), non des champs ajoutés à la classe IA `Geometry`. Pas de `transform_id`, `source_width` ou `mapping_to_source` inventés ; pas d'inversion calculée côté UI. Pas de duplication de la géométrie dans plusieurs payloads ; le client associe les trois objets à la même géométrie racine d'une seule réponse.

| `Geometry` | Type wire exact | Validation |
|---|---|---|
| `raw_hw`, `canonical_hw`, `model_hw` | JSON array de deux int>0 `[H,W]` | raw/canonical = tailles effectives du pipeline ; `model_hw=[224,224]` ; pas d'égalité imposée raw/canonical/model |
| `raw_to_canonical`, `canonical_to_model` | matrice homogène 3×3 de floats réels finis | vecteur colonne `[x,y,1]^T`, dernière ligne `[0,0,1]` ; affine inversible selon tolérance approuvée ; composition effective et arrondis conservés |
| `model_valid_rect`, `canonical_valid_rect` | 4 floats finis `[x0,y0,x1,y1]` | demi-ouvert, x0<x1,y0<y1, borné respectivement à [0,Wm]×[0,Hm] / [0,Wc]×[0,Hc] ; peuvent être fractionnaires |
| `operations` | liste ordonnée de `GeometryOp` | chaîne effective, aucune transformation photométrique dans cette liste |
| `interpolation` | string non vide | méthode carte versionnée ; concorde GradCAMConfig (`bilinear` selon IA §10.2) ; ne pas confondre avec image_interpolation de preprocess.json |
| `align_corners` | bool | valeur réelle du moteur/config, pas forcée par backend ; false candidat cohérent G09, à vérifier et approuver |

`GeometryOp` = `kind:orientation|resize|crop|pad`, `input_hw:[H,W]`, `output_hw:[H,W]`, `matrix` 3×3 affine, `rect_xyxy` rectangle ou null. Pour crop : rectangle de découpe dans l'entrée, offsets et dimensions réelles cohérents ; pour pad : rectangle du contenu dans la sortie ; orientation/resize : null pour profil de base. Enchaînement exact des tailles ; les opérations identité peuvent être omises seulement si les tailles et matrices le justifient. Orientation seule donne `raw_to_canonical`, les opérations suivantes composent `canonical_to_model`; vérifier leur continuité et produit dans ordre réel (T1 puis T2 = T2·T1). Les matrices transportent des floats finis sans arrondis de présentation ; vérification numérique avec tolérance préspécifiée M2, pas de recalcul approximatif à partir de 224. Les transformations non affines ou non représentables ne sont pas implicitement acceptées. `raw_hw` concorde au contexte décodé, non au nom/metadata client.

Convention continue : x vers droite (colonne), y vers bas (ligne), origine au coin supérieur gauche, centre du pixel de ligne i/colonne j = `(j+0.5, i+0.5)`. Les bornes de rect sont des bords, pas des indices inclusifs. Pour lettre/padding, `model_valid_rect` exclut le padding ; `canonical_valid_rect` décrit zone observable après crop. Un rectangle valide n'est pas un masque de poumon, et l'image raw n'est pas un repère clinique patient. Vérifier cohérence via la géométrie réellement fournie et les tests M2 ; ne pas reconstruire `valid_mask` avec un arrondi de rectangles. Pas de duplication de la projection inverse Grad-CAM dans l'API. Une erreur de géométrie XAI seule (`CAM_GEOMETRY`) permet une prédiction partielle uniquement si la géométrie de l'image canonique de base reste valide et fiable.

### 4.4 Projection explicite de `PredictionResult` (IA §7.2)

| Champ interne IA (obligatoire) | Type IA | Champ HTTP / adaptation |
|---|---|---|
| `status` | `ok|abstained` | `prediction_status` exact, distinct du `status` enveloppe ok/partial |
| `logits` | K floats finis, float32 CPU en frontière | **omis** HTTP ; validation et parité internes seulement |
| `scores` | liste ordonnée `ClassScore`, K | `scores` mêmes noms/ordre/valeurs, `{class_index:int,class_label:string,score:float}` ; pas de `class_id/label/value` |
| `predicted_class` | string|null | `predicted_class` string|null, pas d'objet ClassLabel |
| `predicted_index` | int|null | `predicted_index` exact |
| `model_version` | string | même clé, identité de bundle (pas release_id) |
| `mapping_version` | string | même clé |
| `preprocess_version` | string | même clé (pas preprocessing_version) |
| `context_id` | string opaque interne | **omis** ; validation par orchestration, `request_id` indépendant |
| `score_method` | `softmax|temperature_softmax` | même clé et enum, pas raw/calibrated/both |
| `abstention_reason` | string|null | même clé, motif validé non clinique nettoyé ; aucune décision backend |
| `warning` | string obligatoire | même clé, avertissement non clinique exact ou traduction fidèle approuvée |

`ClassScore` : class_index = position 0..K−1, class_label = class_order[index], score fini 0≤s≤1. K>0, unique ordre de la release, même mapping/preprocess ; pas de tri par score ni pourcentages dans la réponse. Somme proche de 1 dans la tolérance numérique M2 approuvée, pas de valeur de tolérance imposée sans preuve. Vérifier cohérence de l'argmax fourni selon scores non arrondis et départage premier indice d'IA §4, **sans recalculer softmax/calibration ni remplacer la décision**. `score_method` exactement celui de ScoringConfig de service. Softmax P0 stocke temperature=null ; temperature_softmax P1 exige preuve val/T positive. Pour `ok`, classe et index non null cohérents, abstention_reason=null ; si abstention activée, résultat ne doit pas contredire règle IA max non arrondi et seuil approuvé. Pour `abstained`, seuil P1 actif et validé sur val, classe/index null, raison non vide, scores conservés, aucune conclusion « normal ». La comparaison de cohérence M3 peut détecter un objet IA invalide, mais ne transforme jamais un status ni n'applique elle-même un seuil pour prédire. IA/G10 §4.2 : max < seuil, égalité ne s'abstient pas. Toute incohérence structurelle => 500, pas de renormalisation.

`PredictResponse` complète (§5) ajoute `request_id`, `api_version`, `status` enveloppe, `promotion_level`, `plan`, `deferred_experiments`, `canonical_image`, `geometry`, `coordinate_convention`, `reference_frame`, `gradcam`, `research_only:true`. Les versions viennent du moteur et de la release pin, le niveau/plan/reports de provenance promue, les autres métadonnées de transport sont HTTP. `warning` contient au minimum : « Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique. » Une opacité n'est pas une pneumonie confirmée. La limitation de promotion (reports/plan) doit être visible avec l'avertissement et model-info ; pas de champs de confiance clinique. Les labels définitifs ne sont pas gelés ; les exemples classe_A/B/C du §10 ne sont pas un mapping D04.

### 4.5 Projection explicite de `GradCAMResult` (IA §7.3)

| Champ interne IA | Type | HTTP |
|---|---|---|
| `status` | `ok|unavailable` | `gradcam.status` même statut si résultat IA livré ; HTTP peut ajouter états not_requested/not_applicable, ou unavailable si transport échoue, avec reason explicite |
| `class_index`, `class_label` | int/string | `gradcam.class_index/class_label`, mêmes valeurs ; null seulement si aucune classe demandée (not_requested/not_applicable), jamais null pour une tentative ciblée |
| `model_version`, `mapping_version`, `preprocess_version` | strings | déjà présents au niveau racine ; vérifier égalité avec prédiction et bundle avant omission, aucune valeur mixte |
| `context_id` | string | privé, vérifier égalité PreparedImage et PredictionResult |
| `pass_logits` | K floats finis ou null | privé, comparer logits de passe XAI à PredictionResult selon tolérance M2 ; null uniquement cas indisponible avant forward permis par IA |
| `heatmap`, `valid_mask` | float32 CPU [Hc,Wc]/bool CPU [Hc,Wc] ou null | `HeatmapPayload`/`ValidMaskPayload` §4.2 sans perte ; null ensemble si indisponibles |
| `geometry` | Geometry | racine `geometry` unique, vérifier égalité avec PreparedImage (champs discrets exacts et tolérances approuvées pour numériques) |
| `error_code` | string|null | code **réel IA** parmi CAM_CONSTANT/CAM_GRADIENT/CAM_GEOMETRY/CAM_FAILED si résultat XAI unavailable ; RESOURCE_EXHAUSTED seulement si exception IA réelle et isolable ; null pour échec purement transport ; jamais un faux code interne |
| `warning` | string | `gradcam.warning` fidèle ; même avertissement obligatoire pour états HTTP sans appel |

`GradCAMWire.reason` est un champ de **transport** (pas dans IA) : `null` si ok ; `IA_XAI_UNAVAILABLE`, `RESPONSE_LIMIT`, `XAI_RESOURCE_LIMIT`, `CLIENT_DISABLED`, `PREDICTION_ABSTAINED`. Si raison `IA_XAI_UNAVAILABLE`, erreur CAM_* réelle/produite selon moteur/adaptateur autorisé (IA §9 et §7.3) ; si limite purement de réponse, `error_code=null`; ressource isolée peut porter `RESOURCE_EXHAUSTED` si levé par IA, null si bornage M3 avant calcul. Aucun code IA inventé. Le message utilisateur pour XAI est sobre, pas d'exception brute. `warning` : « Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation. »

| Cas | `prediction_status` | `status` HTTP | `gradcam.status` / reason | Cible / heatmap / masque |
|---|---|---|---|---|
| Prédiction ok, XAI demandée et valide | ok | ok, HTTP 200 | ok / null | index/label prédits, deux payloads non null |
| Prédiction ok, XAI demandée et CAM_* isolée | ok | partial, HTTP 200 | unavailable / IA_XAI_UNAVAILABLE | cible conservée, deux null |
| Prédiction ok, carte transport trop grande ou ressource XAI isolée | ok | partial, HTTP 200 | unavailable / RESPONSE_LIMIT ou XAI_RESOURCE_LIMIT | cible conservée, deux null ; avertir, ne pas réduire silencieusement |
| include_gradcam=false | ok ou abstained | ok, HTTP 200 | not_requested / CLIENT_DISABLED | index/label/error_code/payloads null ; aucun forward XAI |
| Abstention validée, include_gradcam=true | abstained | ok, HTTP 200 | not_applicable / PREDICTION_ABSTAINED | index/label/error_code/payloads null ; aucun forward XAI |
| PredictionResult invalide, mismatch de requête/release, canonique de base invalide, droits retirés | aucun résultat | erreur 4xx/5xx, pas 200 | aucun objet gradcam | pas de fuite de résultat, purge |

Pour le cas `gradcam.status=unavailable`, si retour IA `GradCAMResult` présent, contrôler identité, classe, géométrie et les logits de passe s'ils existent avant projection. Si identité différente (`CONTEXT_MISMATCH` IA §9), **ne rien renvoyer de mélangé : HTTP 500**. Si mêmes identité/contexte/classe/geometry et simple écart inexpliqué entre les logits des deux passes, l'adaptateur IA autorisé classe le défaut XAI isolé `CAM_FAILED` (G10 §9.5) et ne remet aucune carte ; garder prédiction seulement après certitude qu'elle reste valide. Si aucun contrôle ne permet de circonscrire l'incident, échec entier. Pas de comparaison des logits exposée au navigateur, pas d'inférence à partir de la chaleur. L'exception `CAM_GEOMETRY` ne dispense jamais de validité du raster/géométrie de base.

**Cohérence G10 V1.1 §9.5.** La correction ciblée distingue CAM_FAILED (échec numérique XAI isolé, partiel si prédiction, contexte et rendu valides) et CONTEXT_MISMATCH (identité invalide, HTTP 500 entier). Aucun code IA nouveau.

## 5. Schémas Pydantic v2 / OpenAPI conceptuels complets

Ce qui suit est une notation de modèles de données et de validations, **pas du code applicatif ni des classes exécutées**. Elle spécifie ce que les futures classes Pydantic v2 et TypeScript doivent représenter (T04-06, Index §4.3). Tous les objets stricts (`extra="forbid"`, types stricts, nombres finis, champs requis sauf option multipart), nullabilité explicite. `str` = non vide, bornée par politique de service, nettoyée si publique ; `int` exclut bool et coercition ; `float` = nombre JSON fini, les valeurs entières JSON sont représentables si le champ est flottant ; `P` = nombre fini [0,1] ; `F` = float fini ; `PosF` = F>0 ; `NonNegF` = F≥0 ; `PosInt` int>0 ; `NonNegInt` int≥0 ; `Utc` = date UTC RFC3339 validée ; `B64` = string Base64 stricte bornée ; `HW` = tuple PosInt[2] ; `Rect` = tuple F[4] ; `Mat3` = tuple de 3 tuples F[3]. Notation `T|null` signifie clé requise et valeur nullable (ne pas confondre avec option omise). Toutes listes de dimensions/objets doivent respecter bornes du profil, pas d'entiers arbitrairement gros ni d'overflow. `true`, `"..."` littéraux exacts. `list[T]` JSON array.

### 5.1 Types partagés et enveloppes

```text
ApiVersion = Literal["1.2"]
PromotionLevel = Literal["limited_demo", "complete_mvp"]
Plan = Literal["A", "B", "C"]
Experiment = Literal["E1", "E2", "E3", "E4", "E5"]
TrainingExperiment = Literal["E1", "E2", "E3", "E4"]
ScoreMethod = Literal["softmax", "temperature_softmax"]
Format = Literal["png", "jpeg", "dicom"]
AdmissionMode = Literal["authorized_upload", "approved_examples_only"]
BaseResponse = {request_id: str, api_version: ApiVersion}
ResearchResponse = BaseResponse + {research_only: Literal[true]}
ClassScore = {class_index: NonNegInt, class_label: str, score: P}
ScoringConfig = {method: ScoreMethod, temperature: PosF|null,
                 calibration_ref: str|null, abstention_enabled: bool,
                 abstention_threshold: P|null, abstention_ref: str|null}
DecodeLimits = {formats: list[Format], max_bytes: PosInt, max_pixels: PosInt,
                max_height: PosInt, max_width: PosInt, max_decoded_bytes: PosInt,
                dicom_transfer_syntaxes: list[str]}
TransportLimits = {max_multipart_bytes: PosInt, max_response_bytes: PosInt,
                   max_examples: PosInt, max_examples_response_bytes: PosInt}
```

`ScoringConfig` et `DecodeLimits` recopient les champs/types IA §§10.2–10.3, pas une seconde config. `TransportLimits` est HTTP seulement, validé/mesuré et approuvé indépendamment, `max_response_bytes` limite prédiction (corps JSON entier), `max_examples_response_bytes` catalogue. Les bornes de métadonnées, requêtes, mémoire, temps, admission restent configuration serveur, exposées seulement si utiles/autorisées. `allowed_formats` et `web_limits.formats` non vides uniques, mêmes valeurs ; PNG/JPEG P0 requis pour une promotion du périmètre P0 complet ; DICOM P1 conditionnel, liste syntaxes vide si non admis, non vide si admis. Respecter `max_bytes` et capacité multipart, valeurs réellement approuvées. `deferred_experiments` liste unique et liée au plan/niveau (voir §9). `ScoringConfig` contraintes §3.3.

### 5.2 Santé, disponibilité, informations et exemples

```text
HealthResponse = BaseResponse + {
    service: Literal["pneumovision-api"], status: Literal["ok"]}
ReadyReason = Literal["MODEL_UNAVAILABLE", "SERVICE_UNAVAILABLE", "POLICY_UNAVAILABLE",
                      "CANONICAL_INTERFACE_PENDING", "EXAMPLES_UNAVAILABLE"]
ReadyResponse = ResearchResponse + {
    status: Literal["ok", "not_ready"], model_loaded: bool,
    release_verified: bool, prediction_available: bool, gradcam_available: bool,
    examples_available: bool, model_version: str|null,
    promotion_level: PromotionLevel|null, reason_code: ReadyReason|null}
ModelInfoResponse = ResearchResponse + {
    artifact_schema_version: Literal["1.1"], model_contract_version: Literal["1.2"],
    model_version: str, architecture: Literal["cnn_baseline", "densenet121"],
    architecture_version: str,
    training_stage: Literal["baseline", "feature_extraction", "finetuning", "multisource"],
    task: Literal["exclusive_multiclass"], input_shape: tuple[null,3,224,224],
    input_dtype: Literal["float32"], output_dtype: Literal["float32"],
    output_type: Literal["logits"], num_classes: PosInt, class_order: list[str],
    mapping_version: str, preprocess_version: str, scoring: ScoringConfig,
    allowed_formats: list[Format], web_limits: DecodeLimits,
    plan: Plan, experiment_id: TrainingExperiment, promotion_level: PromotionLevel,
    deferred_experiments: list[Experiment], limitations: list[str],
    prediction_available: bool, gradcam_available: bool,
    admission_mode: AdmissionMode, transport_limits: TransportLimits, warning: str}
ExamplePublic = {
    example_id: str, title: str, format: Literal["png", "jpeg"],
    media_type: Literal["image/png", "image/jpeg"], byte_length: PosInt,
    data_base64: B64, license_note: str,
    redistribution_verified: Literal[true], is_synthetic: bool, research_only: Literal[true]}
ExamplesResponse = ResearchResponse + {
    status: Literal["available", "not_available"], count: NonNegInt,
    items: list[ExamplePublic], reason: str|null, warnings: list[str]}
```

Règles interchamps : readiness 200/503 et nullabilité selon §3.2 ; disponibilité de model-info jamais promotion déduite des booléens ; model_version exact et `len(class_order)=num_classes`, labels uniques, tâche/architecture/stage/experiment compatibles IA §§10.2, 10.5, 12.3 ; `E5` jamais training ; `multisource` seulement A/E4 et preuves. `input_shape` fixe en dehors de batch null. `web_limits` lié au snapshot ; plan/reports et droits vérifiés avant construction de réponse. Exemple `format=png` → MIME image/png, jpeg → image/jpeg, taille binaire exacte et signature/décodage admissible. `count` = longueur, IDs uniques, raison null si available, sinon reason non vide et liste vide. Les éventuelles capacités peuvent changer d'une requête à l'autre ; pas d'assimilation de `research_only` à certificat médical.

### 5.3 Prédiction et XAI

```text
PredictMultipart = {file: UploadFile, include_gradcam?: bool = true}
GeometryOp = {
    kind: Literal["orientation", "resize", "crop", "pad"],
    input_hw: HW, output_hw: HW, matrix: Mat3, rect_xyxy: Rect|null}
GeometryWire = {
    raw_hw: HW, canonical_hw: HW, model_hw: HW,
    raw_to_canonical: Mat3, canonical_to_model: Mat3,
    model_valid_rect: Rect, canonical_valid_rect: Rect,
    operations: list[GeometryOp], interpolation: str, align_corners: bool}
CanonicalImage = {
    media_type: Literal["image/png"], encoding: Literal["base64"],
    hw: HW, channels: Literal[1,3], bit_depth: Literal[8],
    byte_length: PosInt, data_base64: B64}
HeatmapPayload = {
    encoding: Literal["base64"], dtype: Literal["float32"],
    byte_order: Literal["little"], order: Literal["C"], shape: HW,
    byte_length: PosInt, data_base64: B64}
ValidMaskPayload = {
    encoding: Literal["base64"], dtype: Literal["uint8"], logical_dtype: Literal["bool"],
    order: Literal["C"], shape: HW, byte_length: PosInt, data_base64: B64}
CamError = Literal["CAM_CONSTANT", "CAM_GRADIENT", "CAM_GEOMETRY", "CAM_FAILED",
                   "RESOURCE_EXHAUSTED"]
CamReason = Literal["IA_XAI_UNAVAILABLE", "RESPONSE_LIMIT", "XAI_RESOURCE_LIMIT",
                    "CLIENT_DISABLED", "PREDICTION_ABSTAINED"]
GradCAMWire = {
    status: Literal["ok", "unavailable", "not_requested", "not_applicable"],
    class_index: NonNegInt|null, class_label: str|null,
    heatmap: HeatmapPayload|null, valid_mask: ValidMaskPayload|null,
    error_code: CamError|null, reason: CamReason|null, warning: str}
PredictResponse = ResearchResponse + {
    status: Literal["ok", "partial"], prediction_status: Literal["ok", "abstained"],
    model_version: str, mapping_version: str, preprocess_version: str,
    promotion_level: PromotionLevel, plan: Plan, deferred_experiments: list[Experiment],
    scores: list[ClassScore], predicted_class: str|null, predicted_index: NonNegInt|null,
    score_method: ScoreMethod, abstention_reason: str|null, warning: str,
    coordinate_convention: Literal["xy_pixel_edges"], reference_frame: Literal["canonical_display"],
    geometry: GeometryWire, canonical_image: CanonicalImage, gradcam: GradCAMWire}
```

Les tableaux des §§4.3–4.5 définissent tous les validateurs interchamps, y compris cohérence de `context_id` privé, versions, classes, argmax, méthode/abstention, géométrie exacte et nullabilité. `CanonicalImage` obligatoire dans PredictResponse, issu de PreparedImage.canonical_display (IA V1.2). `geometry.model_hw` littéral [224,224] validé dynamiquement. `heatmap.shape=valid_mask.shape=canonical_image.hw=geometry.canonical_hw` ; calcul de longueurs sans overflow, octets/shape validés, pas de redimensionnement, pas de transport de la carte sans masque. Cible XAI uniquement predicted_index/label pour status ok. `gradcam.status=ok` implique `prediction_status=ok`, status enveloppe ok, include_gradcam=true, raison et code null, les deux payloads valides. `unavailable` implique prediction_status=ok, status partial, cible et raison non null, payloads null ; les raisons d'indisponibilité ne peuvent être CLIENT_DISABLED/PREDICTION_ABSTAINED. `not_requested` exige include_gradcam=false, status ok, tous payloads/code/cible null, reason CLIENT_DISABLED ; `not_applicable` exige abstained et option true, reason PREDICTION_ABSTAINED, même nullabilité. Ces contraintes sont contrôlées sur l'objet interne et la projection, pas un parsing Pydantic qui recompute l'IA. À réception d'un JSON ne satisfaisant pas les invariants, UI passe en erreur et n'affiche pas de résultat médical trompeur.

### 5.4 Métriques — types normatifs projetés depuis IA §10.4

```text
Split = Literal["train", "val", "test_internal", "test_external"]
EvalSplit = Literal["val", "test_internal", "test_external"]
Scope = Literal["aggregate", "source"]
MetricStatus = Literal["measured", "not_evaluated", "deferred", "not_applicable",
                       "withheld", "invalidated"]
EvaluationScoring = {method: ScoreMethod, temperature: PosF|null, calibration_ref: str|null}
PerClassMetric = {class_label: str, support: NonNegInt,
                  precision: P|null, recall: P|null, specificity: P|null,
                  f1: P|null, roc_auc_ovr: P|null}
LatencyMetric = {device: str, batch_size: PosInt, n_trials: PosInt,
                 warmup_trials: NonNegInt, mean_ms: NonNegF, p95_ms: NonNegF,
                 scope: str, environment_ref: str}
MetricEntry = {split: Split, scope: Scope, source: str|null, scoring: EvaluationScoring,
               status: MetricStatus, evaluated_at: Utc|null, n_examples: PosInt|null,
               n_patients: PosInt|null, confusion_matrix: list[list[NonNegInt]]|null,
               accuracy: P|null, macro_f1: P|null, roc_auc_ovr_macro: P|null,
               per_class: list[PerClassMetric]|null, latency: LatencyMetric|null,
               reason: str|null}
CalibrationEvaluation = {split: EvalSplit, scope: Scope, source: str|null,
                         scoring: EvaluationScoring, status: MetricStatus,
                         ece: P|null, brier: NonNegF|null, reason: str|null}
CalibrationReport = {method: Literal["temperature_softmax"], calibration_ref: str,
                     fit_split: Literal["val"], temperature: PosF, protocol_ref: str,
                     evaluations: list[CalibrationEvaluation]}
AbstentionEvaluation = {split: EvalSplit, scope: Scope, source: str|null,
                        status: MetricStatus, coverage: P|null, reason: str|null}
AbstentionReport = {scoring: EvaluationScoring, threshold: P, abstention_ref: str,
                    fit_split: Literal["val"], evaluations: list[AbstentionEvaluation]}
PublicMetrics = {
    artifact_schema_version: Literal["1.1"], model_version: str,
    dataset_release_id: str, mapping_version: str, split_version: str,
    preprocess_version: str, class_order: list[str],
    evaluation_protocol_ref: str, evaluation_protocol_sha256: str|null,
    entries: list[MetricEntry], calibration: CalibrationReport|null,
    abstention: AbstentionReport|null, limitations: list[str]}
MetricsResponse = ResearchResponse + {
    status: Literal["available", "not_available"], promotion_level: PromotionLevel|null,
    plan: Plan|null, deferred_experiments: list[Experiment], metrics: PublicMetrics|null,
    reason: str|null, warnings: list[str]}
```

`EvaluationScoring` n'est pas `ScoringConfig` : pas d'attribut de seuil de service dans l'entrée. Méthode utilisée **dans chaque évaluation** (ou prévue si non measured), distincte du choix de service ; brute temperature/ref null, calibrée T>0 et calibration_ref réellement lié au rapport val. Pas de T fictive planifiée si aucune calibration. Sélection CE sur logits et val uniquement ; pas de mélange de mesures logits/scores ni nouvelle clé de sélection dans métriques. Pour `evaluation_protocol_sha256` non null, 64 caractères hex d'un protocole **autorisé** (pas manifeste/test privé), sans preuve d'authenticité par hash seul.

**Validations interchamps :**

1. Identités `model_version`, mapping/preprocess/split/dataset_release/class_order et artefact schema concordent aux quatre JSON et provenance ; ordre unique K. La projection HTTP ne prend pas de lignes d'une autre version. Clé `(split,scope,source,scoring.method)` unique dans entries ; `scope=aggregate` ⇒ source=null ; `scope=source` ⇒ source non vide autorisée. Pour la méthode de service, au moins une entrée agrégée val/test_internal/test_external, même non mesurée. Train optionnel. Si méthode calibrée, agrégats bruts sur les mêmes splits aussi. `not_available` sans snapshot autorisé ne fabrique aucune entry. `MetricsResponse.available` exige payload non null, au moins une entry measured communicable, raison null, niveau/plan non null correspondant au snapshot autorisé ; `not_available` exige raison non vide et aucune mesure communicable ; si payload non null autorisé, statut des reports exact et pas de promotion trompeuse ; si pas de payload autorisé, niveau/plan null, deferred_experiments=[] ; ne pas déduire une promotion du nombre d'entrées.
2. `status != measured` : evaluated_at, n_examples, n_patients, confusion_matrix, accuracy, macro_f1, roc_auc_ovr_macro, per_class, latency **tous null** ; reason obligatoire. Le champ scoring reste complet. Aucune valeur de métrique zéro par défaut. Status `withheld` = existence autorisée mais chiffres interdits ; `invalidated` = évaluation invalide (pas de valeur) ; `deferred` = report prévu ; `not_evaluated` = cycle non réalisé ; `not_applicable` = non applicable selon protocole. Aucun statut transformé pour cacher un échec. Si `status=measured` : date réelle UTC, N>0, matrice K×K non négative somme N, liste per_class K exacte class_order, support = somme ligne ; n_patients nullable si non attesté/autorisé, si non null >0 et cohérent au protocole, jamais déduit des images. Métriques non définies/null motivées dans reason/limitations, pas de 0 inventé. Vérification structure et cohérence (par ex. supports) ne signifie pas recalcul de performance côté M3 ; les valeurs calculées restent celles de G08. `latency` nullable, mesures réelles et contexte, pas d'estimation issue d'un ping, pas de garantie <5s. Confusion et argmax **avant abstention** pour méthode déclarée ; couverture et metrics sélectives distinctes.
3. `calibration=null` seulement si absente ; non null si ScoringConfig ou entry utilise temperature_softmax. T et référence identiques pour calibration active de la release et les `EvaluationScoring` calibrés ; méthode brute référence/température null. `fit_split=val` exclusivement ; protocole et mêmes cas/logits attestés pour comparaison brute/calibrée, pas d'ajustement test. CalibrationEvaluation clé unique (split,scope,source,scoring.method), correspond à entry exacte avec même scoring ; measured seulement si entry measured ; états de communicabilité cohérents ; ece/brier null et reason obligatoire si non measured, si measured valeurs non définies null motivées. `brier` ≥0 selon convention G08 (ne pas borner artificiellement à 1), ECE [0,1]. Pas de nouveaux champs PR/AP, IC, logits individuels, métriques patient ou histogrammes confidentiels. Si service calibré, val brute/calibrée measured pour toute promotion, rapports et comparaison exigés sur tests obligatoires pour complète ; aucune preuve fictive.
4. `abstention=null` si désactivée, sinon scoring/threshold/abstention_ref identiques à ScoringConfig (method et T/réf), fit_split=val. AbstentionEvaluation unique (split,scope,source), entry liée à la méthode d'AbstentionReport, même droit/statut compatible ; coverage null si non measured, reason obligatoire ; measured val avec couverture réelle obligatoire si activée, aussi sur tests obligatoires pour complète. Aucune couverture anatomique de heatmap confondue avec coverage scientifique d'abstention. Les sorties de classification conservent les scores même abstained. Aucun fit/calibration/seuil sur test. Si P1 insuffisamment prouvée, désactivation avant gel et nouvelle validation ; jamais substitution au moment de servir.
5. Plan C : chaque entry `test_external` et chaque évaluation P1 externe ont `status=deferred`, tous chiffres null, motif explicite, aucune généralisation externe. A/B externe `not_evaluated` avant cycle final, pas de `deferred` pour prétendre complet B. Les tests obligatoires pour complète doivent être `measured` et communicables pour ce destinataire. Valeur `withheld`/invalidated etc. ne satisfait pas le gate ; règle §9. Les limitations et reports de `provenance.promotion` restent cohérents, aucun calcul métrique dans backend ni dans UI (hors formatage). Les contrôles de droits §3.4 s'appliquent à chaque ligne et à ses rapports liés, pas uniquement au niveau du fichier.

### 5.5 Erreurs et OpenAPI conceptuel (6 opérations)

```text
PublicError = {code: PublicErrorCode, message: str, retryable: bool}
ErrorResponse = BaseResponse + {error: PublicError}
PublicErrorCode = Literal[
    "INVALID_MULTIPART", "FILE_MISSING", "FILE_EMPTY", "INVALID_FORM_FIELD",
    "UNSUPPORTED_MEDIA_TYPE", "UPLOAD_FORBIDDEN", "INPUT_TOO_LARGE", "INPUT_FORMAT",
    "INPUT_DECODE", "INPUT_DOMAIN", "INPUT_PREPROCESS", "TOO_MANY_REQUESTS",
    "MODEL_UNAVAILABLE", "SERVICE_UNAVAILABLE", "INTERNAL_ERROR", "GATEWAY_TIMEOUT",
    "METHOD_NOT_ALLOWED", "ROUTE_NOT_FOUND"]
```

Code de façade et correspondances §7 ; aucune extension IA. `ErrorResponse` racine request_id (conforme 05 §6.3 et 02 §6.2), pas de details arbitraires, pas de raw error `detail` FastAPI contenant input, chemin, stack, métadonnées, etc. Toute validation FastAPI/Starlette/Pydantic (y compris 422) doit être adaptée à ce contrat ; erreurs proxy qui échappent à l'application signalées comme transport, pas d'enveloppe inventée par UI.

OpenAPI 3.1 conceptuel : info.title PneumoVision AI, info.version "1.2" (révision documentaire), chemins exactement ceux-ci ; aucun endpoint d'implémentation généré aujourd'hui. Chaque référence schéma correspond aux types complets §§5.1–5.5, équivalents `components.schemas` avec `additionalProperties:false`, propriétés requises, `type:[...,"null"]`/`anyOf` pour null, littéraux enum/const, `prefixItems`/minItems/maxItems pour tuples. Types statiques ne remplacent pas validateurs dynamiques (K, matrices, dimensions, droits, listes liées, `oneOf` des statuts). Réponse `application/json` pour chaque code documenté ; en-têtes `X-Request-ID`, `Cache-Control`, `Retry-After` lorsque pertinent. OpenAPI exporté localement plus tard, TS aligné et vérifié (pas d'exécution aujourd'hui).

| operationId (proposé) | Path/method | Paramètres / requestBody | responses (code → schema) |
|---|---|---|---|
| `getHealth` | GET /health | aucun | 200 HealthResponse ; 500,503 ErrorResponse |
| `getReady` | GET /ready | aucun | 200,503 ReadyResponse (503 en cas de non-prêt prévu) ; 500 ErrorResponse |
| `getModelInfo` | GET /api/v1/model-info | aucun | 200 ModelInfoResponse ; 500,503 ErrorResponse |
| `getMetrics` | GET /api/v1/metrics | aucun | 200 MetricsResponse ; 500,503 ErrorResponse |
| `getExamples` | GET /api/v1/examples | aucun | 200 ExamplesResponse ; 500,503 ErrorResponse |
| `predict` | POST /api/v1/predict | body required multipart/form-data ; schema PredictMultipart ; `file` requis string/binary ; `include_gradcam` boolean défaut true ; parse strict des valeurs textuelles §3.6 ; aucune query | 200 PredictResponse (discriminations §4.5) ; 400,403,413,415,422,429,500,503 ErrorResponse ; 504 ErrorResponse si proxy normalisé |

Les 429/403 éventuels de politique d'accès/rate limit en amont peuvent s'appliquer à toutes routes (même schéma si applicatif). GET body/query métier inattendus sont refusés 400 si traités (pas d'effet sur modèle). 404/405 sont erreurs de routage transversales (pas de nouvelle route), JSON commun si application les traite. Le schéma OpenAPI conceptuel du requestBody ci-dessous donne les propriétés exactes et les contraintes supplémentaires de transport ; `encoding` ne dispense pas d'admission. Aucun exemple de commande exécutée.

```yaml
requestBody:
  required: true
  content:
    multipart/form-data:
      schema:
        type: object
        additionalProperties: false
        required: [file]
        properties:
          file:
            type: string
            format: binary
          include_gradcam:
            type: boolean
            default: true
      encoding:
        file:
          contentType: image/png, image/jpeg, application/dicom, application/octet-stream
        include_gradcam:
          contentType: text/plain
```

Le listing MIME décrit l'enveloppe possible, **pas l'activation DICOM** ; `web_limits` et droits effectifs restent autorité, vérifier syntaxe spécifique. Les futurs exemples OpenAPI doivent être ceux de §10 marqués explicitement illustratifs. Les schémas ne sont pas des fichiers d'implémentation, aucune génération de code aujourd'hui.

## 6. Validation des uploads, ressources, concurrence et purge

### 6.1 Profil d'admission et rôle exact de DecodePolicy

Les valeurs numériques de V1.0 (10 MiB, 12 MiB, 16 MP, 64–4096 px, 8 MiB, queue 2, TTL 15 min) étaient des **propositions non approuvées**, parfois incompatibles entre elles et avec un transport float32. Elles ne sont pas reconduites comme bornes contractuelles. IA §§6.2.1, 10.3 impose `decode.data_limits` et `decode.web_limits` distincts et `allowed_formats=decode.web_limits.formats`. Ne pas copier les limites fictives de l'exemple `preprocess.json` IA §11.2. Les plafonds **effectifs** sont des entiers positifs dans un snapshot autorisé avant promotion, puis M3 configure le proxy/parser et ressources correspondants. Si une valeur essentielle manque ou dépasse capacité prouvée, non ready. Aucune valeur choisie en silence par le client.

| Limite | Source autorisée | Application |
|---|---|---|
| fichier seul en octets, `max_bytes` | IA `web_limits.max_bytes` | bornage du flux de part, rejet 413 ; `MAX_UPLOAD_MB` d'environnement 05 §7 n'est pas deuxième vérité (convertir explicitement l'unité et cohérence) |
| H×W, `max_pixels` | IA `web_limits.max_pixels` | vérifier avant allocation si header disponible, recontrôle décodé ; 413 au-delà du plafond |
| `max_height`, `max_width` | IA `web_limits` | tailles source positives, recontrôle après orientation selon limites documentées ; 413 pour dépassement de plafond, 422 pour non-admissibilité de domaine distincte |
| `max_decoded_bytes` | IA `web_limits` | estimation et taille effective du décodage y compris alpha/canaux/profondeur ; 413 sur dépassement de l'entrée ; ne garantit pas la RAM totale |
| `formats`, `dicom_transfer_syntaxes` | IA `web_limits` | enum unique ; format non autorisé 415 ; syntaxe non supportée pour DICOM activé 422 selon §7 |
| `single_frame_only`, orientation EXIF, alpha, profil couleur, modes rendus, versions codecs | IA `DecodePolicy`, commun Data/web | appliquer la même politique via moteur, pas règle scientifique M3 ; erreur typée si non admissible |
| PhotometryPolicy, GeometryPolicy, ChannelPolicy, NormalizationPolicy | IA `preprocess.json` §10.3 et implémentation versionnée | aucune modification Web, aucun réencodage pour contourner refus, même recette sur domaine commun |
| `max_multipart_bytes`, nombre de parts, taille des en-têtes/boundary/text, temps lecture et réception | configuration HTTP M3 approuvée, cohérente avec max_bytes | corps entier, même si Content-Length absent/mensonger ; limiter en amont du spool/parser autant que possible ; 413/400 selon cause |
| `max_response_bytes`, limite PNG canonique, budget mémoire/sérialisation et `max_examples_response_bytes`, nombre d'items | contrat API et profil de capacité mesuré | planification §6.3 ; pas d'allocation/base64 hors borne, pas de réponse tronquée |
| concurrence, débit, attente, timeout, RAM/CPU, espace temporaire et TTL de purge | HTTP/runtime M3, étape 10 + essais réalisation G13/G14, approbation M1/M2/M3 | plafonds configurés et contrôlés, distinction admission / capacité réelle ; pas de délai promis |

`max_multipart_bytes` doit permettre le fichier seul admissible au `max_bytes` du snapshot **plus l'enveloppe multipart bornée acceptée**, sinon corriger la configuration avant readiness. Des limites HTTP d'en-têtes/parts, de transport, temps et admission peuvent refuser une requête sans changer la recette Data ; si la capacité impose de restreindre réellement le domaine de fichiers/pixels admis Web, documenter la restriction, l'approuver et versionner le snapshot `web_limits` avant promotion (IA §§6.2.1, 10.3, 12.1). Aucun nombre de pixels « minimum 64 » arbitraire ; les critères scientifiques de domaine et formats supportés sont ceux de la recette/audit et erreurs IA, pas d'exigence API ajoutée. Le service n'accepte pas de fichier au-dessus du profil parce que le client l'a réduit ou renommé. Le frontend peut anticiper un refus d'octets en lisant les limites publiques, mais le serveur reste autorité. Ne pas demander au navigateur de redimensionner/recompresser pour contourner un refus : une modification de fichier est une autre entrée, hors de l'analyse initiale. Parité Data/web sur **même** binaire admissible aux deux profils, pas sur une dérivation DICOM→PNG non attestée. Le hash du YAML Data et celui du snapshot exporté restent distincts ; modifier une limite Web ne modifie pas silencieusement le YAML gelé. Un changement du snapshot publié impose nouvelle release selon IA §10.3/12.1.

### 6.2 Ordre des contrôles et cas de formats

1. Autoriser l'audience et appliquer mode admission (local autorisé ou exemples seulement), vérifier limites transport et quotas avant coût excessif. Rejeter type global incorrect, encodage de requête compressé non supporté, boundary/corps incomplet, doublons, champ/fichier manquant ou vide. `Content-Length` n'est pas suffisant : compter octets réels y compris chunked, interrompre en cas de dépassement ; attention aux parseurs qui spoolent avant traitement route. Configurer proxy ET application de manière cohérente. N'accepter qu'un fichier, pas d'archive ni upload par URL. Ne pas persister `filename` ; contrôler extension et MIME cohérents avec le contenu (nom non utilisé comme chemin), pas de traversal, chemins absolus, symlinks/reparse, multipart imbriqué. Refuser ambiguïtés/polyglottes suspectes et incohérences avant décodeur. Identité d'exemple autorisé vérifiée sur octets privés si mode restreint, pas sur titre/ID. Contrôles de droits restent nécessaires même si les octets sont valides.
2. Détecter signature réelle (PNG/JPEG/DICOM selon profil) avec admission fiable ; PNG/JPEG P0 doivent être traités sous les codecs/versions du snapshot. Rejeter APNG/multiframe, images tronquées/corrompues, dimensions anormales ou allocations massives. La lecture d'en-tête de sécurité ne produit pas un deuxième rendu. Le décodeur IA valide type, format, frame_count=1, profondeur/dtype/canaux réels, alpha, EXIF, profil couleur, modes et pixels ; vérifie tailles annoncées et réelles, multiplication bornée, finitude et contexte. Il applique les transformations communes selon IA §§6.2, 7.1.1, 10.3 et G01/G03. On ne convertit pas un PNG/JPEG déjà rendu en pseudo-DICOM. Les contraintes JPEG/PNG 8-bit illustratives dans le snapshot IA ne sont pas universelles ; le profil approuvé décide.
3. DICOM P1 seulement si activé dans `allowed_formats` ET `web_limits.formats`, capacités/versions/syntaxes attestées, droits et risque maîtrisés, objet image unique, `DecodeContext` valide. `application/dicom` ou octet-stream reconnu, extension cohérente ; ne pas inférer format par seule extension `.dcm` ni supposer absence de préambule acceptable sans décodeur audité. Syntaxes réellement approuvées seulement. Contrôles `samples_per_pixel`, BitsAllocated/BitsStored/HighBit, pixel_representation, photométrie MONOCHROME1/2, padding, modality LUT/rescale, VOI/presentation/polarité et tags requis selon politique commune (IA §7.1.1 et §10.3 ; pas de règles parallèles M3). DICOM multi-frame, objet non radiographie pris en charge ou contexte inadmissible → erreur appropriée, pas extraction arbitraire de première frame. Aucun tag/UID/EXIF/LUT brut transmis ; le PNG canonique affiche seulement le rendu approuvé selon IA V1.2 §7.1.2. Un décodeur ne prouve ni anonymisation des pixels/annotations brûlées ni population, projection ou diagnostic. En public aucune image réelle patient ; DICOM Web P1 local contrôlé si admissible. Si pas de contrôle/droits/codecs : désactiver P1 et laisser P0 intact.
4. Moteur vérifie DecodePolicy web puis `prepare_image`, validité du tensor/Geometry/rendu canonique. Une image techniquement décodable peut être hors domaine (contenu/projection/population/photométrie non admissible selon contrôles disponibles). Ne pas prétendre à détection OOD ou d'anomalies exhaustive ; erreur si contrôle effectif échoue. Les limites, modes, transformations, arrondis et repli audité du snapshot s'appliquent ; aucun fallback arbitraire. Le M3 n'effectue pas de `ToTensor`, resize, softmax ou CAM. Vérifier la réponse de base avant engager calcul XAI coûteux. Valider les objets de résultat et la capacité d'encoder ; revalider droits/snapshot avant remise. Libérer toutes ressources quel que soit résultat.

### 6.3 Dimensionnement de réponse, temps et mémoire (convention proposée, mesures à confirmer)

Pour N=Hc×Wc (entier positif calculé sans overflow), CAM 4N octets et masque N octets, Base64 total `4*ceil(4N/3)+4*ceil(N/3)` octets ASCII. Si PNG canonique produit de B octets, Base64 image `4*ceil(B/3)`. Le corps complet R = ces trois longueurs (ou seulement image si XAI absente) + J, taille **UTF-8 réelle** du reste JSON (scores, géométrie, métadonnées, délimiteurs et échappements). Ne pas confondre N avec 224×224. Exemple arithmétique non mesuré : image canonique 1024² ⇒ N=1 048 576 ; CAM+masque binaire 5 242 880 octets = 5 MiB ; Base64 6 990 512 octets ≈6,67 MiB avant PNG et JSON. 4096² ⇒ N=16 777 216 ; CAM+masque 80 MiB binaire, ≈106,67 MiB Base64 avant PNG. Le plafond 8 MiB de V1.0 ne peut donc pas être imposé avec 16 MP. `1 MiB=2^20` octets, `1 MB=10^6` octets ; budget de stockage 100 Go des décisions n'est pas la RAM d'une requête.

**Bornes requises mais valeurs à fixer sur preuve :** snapshot `web_limits` complet, budget bytes PNG canonique (format/codec/profil), limites réponse totale et catalogue, nombre de champs/chaînes/opérations, taille et profondeur JSON (y compris artefacts), max mémoire d'une requête et du processus/conteneur, temps d'upload et de calcul total, attente admission, budget pour XAI, limite sortie et délais proxy/frontend, nombre d'items autorisés. Mesurer temps, RAM/RSS pic, RAM decode, copie tensor, graphe gradients, buffers PNG/CAM/masque et Base64, sérialisation, réponse proxy/navigateur ; CPU profil obligatoire, GPU seulement admissible ; vérifier sur tailles et cas limites réels autorisés/synthétiques techniques. Comptabiliser plusieurs buffers simultanés, temporaires disque/spool et autres workloads. Fixer marges avec revue M2/M3. `max_decoded_bytes` n'inclut pas à lui seul RAM des copies, modèle, graphes, image affichage et JSON. Ne pas multiplier workers/processus avant mesure, éviter duplication poids.

**Règle de budget :** avant décode allouer seulement dans bornes du profil ; après prepare, connaître Hc,Wc et taille B du PNG, calculer taille max base64 et budget J majoré borné ; recontrôle sur corps JSON UTF-8 réellement sérialisé avant émission. Si sortie canonique/base dépasse malgré une entrée dans profil approuvé, ne pas supprimer image, renvoyer un résultat faux ou convertir les pixels silencieusement. Si le dépassement correspond à une limite d'entrée **explicitement publiée dans le profil approuvé** (p. ex. max pixels/dimensions canonique contrôlé), `INPUT_TOO_LARGE` 413 ; sinon incohérence de capacité/configuration → 503 `SERVICE_UNAVAILABLE` (ou 500 si bug de sérialisation) et revue du profil. Aucune 200 sans image canonique fiable. Si seule la CAM+masque ne tient pas dans le budget, vérifier budget avant calcul (et après) ; prédiction valide peut devenir HTTP 200 partial, `reason=RESPONSE_LIMIT`, deux payloads null, sans code IA inventé. Si ressource XAI isolée ou budget XAI expiré et prédiction intacte et droits valides, `XAI_RESOURCE_LIMIT` partial ; si état du modèle/temps global/réponse de base non sûr, 503/500 entière. Pas de retour après délai global expiré ; l'API ne promet pas une réponse 200 si client a annulé. En cas de saturation généralisée/incompatibilité systématique, retirer readiness et réviser les bornes ; **ne pas promouvoir une capacité CAM qui échoue par construction sur tout ou la plupart du domaine promis**. P0/recette complète exige démonstration d'un périmètre réellement admissible et Grad-CAM alignée ; tester les images représentatives et limites approuvées, pas seulement une miniature.

**Conventions vs chiffres.** Un worker initial (T04-06), une image/POST, frame unique, float32 et 224×224 modèle sont des invariants déjà validés ou conventions contractuelles précises ; `max_*` et temps/TTL/quotas ne sont pas des valeurs mesurées ni fixées aujourd'hui. Point de départ de prudence proposé pour essais futurs : un seul travail de modèle actif par instance, sans file d'attente applicative non bornée, refus d'admission en cas de capacité épuisée ; les quantités additionnelles (travaux simultanés de decode, attente, concurrence et limites exactes) restent à tester et approuver. La cible CPU chaude <5 s de 01/02/04 est indicative, non un SLA ni preuve de latence. Timeout HTTP doit être compatible avec la capacité mesurée et distinguer attente, calcul et délai proxy ; pas de nouvelle tâche asynchrone. Tester absence de dépassement/mort OOM, stabilité CPU/RAM et coût 0 DH, et ajuster seulement avant promotion avec preuves.

### 6.4 Concurrence — protection de **tous** les forwards concernés

IA §§2, 7.3, 12.2 ; G09 §§3.7, 9.4–9.6 ; G10 §9.5. Modèle chargé une fois par processus, état `eval`, poids et BN immuables ; `predict` sous no_grad/inference_mode, XAI forward distinct avec gradient nécessaire hors inference_mode. Aucun `.train()` ni optimizer, aucun hook global persistant, aucune activation réutilisée d'une autre requête. Le snapshot de release est fixé au début de requête : ne pas charger une version pour prédire et une autre pour XAI. Chargement/activation nouveaux atomiquement après gates, sans mutation en place d'un modèle utilisé ; drain des requêtes en cours ou invalidation sûre si droits révoqués. Pas de hot-swap non approuvé ni endpoint de changement.

**Stratégie conservatrice proposée** : verrou/gate exclusif **par instance de modèle** partagé par tous les chemins pouvant effectuer un forward sur cette instance (predict, generate_gradcam, smoke/check éventuel, toute autre invocation interne). Le verrou est acquis AVANT le forward de prédiction et conservé pour la séquence prediction→XAI→retrait des hooks/libération du graphe ; pas de forward concurrent de B alors que les hooks de A sont actifs, même si B est une simple prédiction sans XAI. Un verrou autour du seul register/remove hook ou réservé aux requêtes XAI est insuffisant : B pourrait déclencher le hook de A. On peut libérer le verrou après nettoyage XAI et vérification/fin des usages du modèle ; sérialisation JSON et purge continuent sous budget admission. Les appels qui ne font pas de forward (health/métadonnées) ne doivent pas bloquer ce verrou ni toucher l'état modèle. Toutes entrées au modèle doivent respecter le gate ; `eval()` seul ne résout pas les races. L'orchestration n'est pas une nouvelle architecture : sémaphore borné et verrou local au monolithe. Une optimisation future (p. ex. isolement d'états/modèles ou lock readers/writer réellement sûr) uniquement après preuve absence de contamination et capacité, sans nouveau service obligatoire.

**Admission** : limiter aussi décodages/attentes et allocations AVANT le verrou ; ne pas accumuler un nombre non borné d'uploads ou de PreparedImage pendant attente. Si quota/taux/capacité de la file d'admission bornée atteint, 429 et Retry-After lorsque connu ; si ressources du moteur non disponibles ou time budget interne expiré avant résultat fiable, 503. Une attente locale bornée ne constitue pas une queue durable Redis/Celery. Un abandon client n'autorise pas à relâcher le verrou pendant qu'un thread/GPU continue le forward : annulation sûre/cooperative si possible, sinon drainer le calcul en cours, maintenir son budget et verrou jusqu'à fin effective, nettoyer et ne rien envoyer au client annulé. Vérifier fin GPU effective et pas seulement lancement kernel ; OOM : cleanup sûr et état modèle vérifié, si doute indisponible et pas de prédiction partielle. Hooks retirés dans finally sur succès, erreur et annulation ; activation/graph/gradients libérés, état param/BN inchangé et zéro contamination. Pas de retry automatique d'un upload confidentiel ou replay sans consentement ; UI offre action explicite après erreur réessayable. G13 doit vérifier forward de B pendant capture A, exception avant/après hook, annulation/timeout, changements de release et droits, races d'admission, mémoire et nettoyage. Aucun test exécuté ici.

### 6.5 Confidentialité, sécurité et purge

- Données en mémoire ou espace temporaire dédié non public, permissions minimales, nom serveur aléatoire non patient, aucun chemin client ni retour de chemin. Bound spool/upload parser, disque et RAM ; pas de volume persistant d'uploads, pas de base ou fichier historique. Nettoyage `finally` pour corps/requêtes rejetées, succès, échec et annulation ; fermer UploadFile et descripteurs, supprimer temporaires et buffers/références dès fin effective des usages (ne pas promettre effacement physique instantané de toute mémoire/SSD). Inclure temporaires proxy et traces d'erreur ; purge au redémarrage des fichiers orphelins du seul répertoire contrôlé, TTL maximal à mesurer/approuver, pas de suppression globale d'autres projets. Respect des obligations de rétention/suppression applicables, aucun réemploi pour train.
- Image canonique, masque, carte et scores sont aussi des données de requête sensibles. Pas d'images/base64/logits/scores individuels, filename, UID/EXIF/tags, hashes patient, path, cookies/secrets, traces brutes, corps multipart dans logs, APM, traces analytics, cache CDN/service worker, crash reports ou rapports publics. Logs minimaux : request_id, code public/interne autorisé selon accès, version autorisée, statut et timing opérationnel nettoyés ; agrégats sans donnée patient ; durée de rétention et accès revue (pas de garantie si OS/hébergeur non contrôlé). Pas d'ID de client persistant créé par l'API. Navigateur mémoire session active seulement ; révoquer Blob URLs, libérer buffers/canvas/résultat sur reset/fermeture/nouvelle requête, pas localStorage/IndexedDB, pas de cache automatique ni analytics. Cache-Control no-store, pas de claim que cela empêche tout enregistrement volontaire par utilisateur. Pas de téléchargement de résultats P0 imposé.
- Publication seulement avec TLS HTTPS, proxy même origine si possible, backend non exposé directement, liste CORS exacte (pas wildcard avec credentials), politique d'accès/anti-abus adaptée et vérifiée (rate limit, quotas, taille, timeout), pas de secrets côté JS ni Git. CORS n'est pas authentification. Si cookies/sessions ultérieurs, CSRF selon architecture approuvée ; aucune nouvelle auth/compte/DB obligatoire MVP. Protection contre traversal, contenus actifs/polyglottes, bombes de décompression et requêtes coûteuses ; dépendances/versions verrouillées et revue sécurité étape 10, runtime non root, volumes modèle/exemples autorisés read-only, pas montage de données privées, permissions minimales et réseau sortant bloqué sauf besoins approuvés. Aucune exécution de code/pickle venant d'un upload. `weights_only=True` et SHA-256 ne prouvent pas authenticité/droits ; IA §12.2 et approbation externe obligatoire.
- Public : **pas d'image réelle patient**, même si un décodage semble anonyme ; exemples synthétiques/non-patient explicitement autorisés. Si contrôle d'upload robuste non disponible, mode approved_examples_only imposé au serveur (octets allowlist), pas seulement bouton désactivé en UI. Si doute sur licences de pixels, annotations, poids ou hébergeur/cloud/redistribution : ne pas publier, démo Docker locale avec périmètre autorisé. Aucune promesse clinique/diagnostic/triage. Les exemples ne sont pas des performances ni une garantie de généralisation. Revalidation des droits à chaque diffusion ; retrait suspend toute diffusion concernée, sans éditer metrics/artefact en place. Ne jamais réduire un test externe admissible pour économiser le coût sans procédure approuvée des plans.

## 7. Erreurs HTTP et matrice exhaustive IA V1.2 → HTTP

**IA §9** définit `IAError={code, message, retryable, stage}` et ses 21 codes ; `stage=load/decode/prepare/predict/gradcam/train/evaluate/export`. Ce tableau est l'adaptation normative approuvée, les noms de codes IA ne changent pas. Les messages publics sont des textes de façade maîtrisés ; ne pas propager `IAError.message` brut, même si interne nettoyé, ni stage/debug/trace. `retryable` dépend de la cause et de l'état réel : une même entrée interdite/invalide n'est pas automatiquement réessayable ; absence modèle/config/droits ne devient pas un retry infini ; surcharge transitoire seulement si service pourra redevenir prêt, `Retry-After` si délai établi (secondes), sinon pas d'estimation. Backend journalise code/stage internes nettoyés dans zone contrôlée, pas de preuve sensible. L'exception de readiness est §3.2 ; load détecté par metadata routes peut renvoyer 503, pas de fake 200.

### 7.1 Matrice exhaustive des 21 codes internes

| # | Code IA exact | Cause / stage typique | HTTP ou résultat partiel | `error.code` public si échec entier / `gradcam.error_code` si partiel | Condition / comportement |
|---:|---|---|---|---|---|
| 1 | `MODEL_UNAVAILABLE` | load, bundle absent/retiré | 503 | MODEL_UNAVAILABLE | /ready 503 ; aucune prédiction, droits vérifiés |
| 2 | `ARTIFACT_INTEGRITY` | load, digest/champ/version invalide | 503 | MODEL_UNAVAILABLE | audit interne, bloquer release ; ne pas divulguer détail ni hash |
| 3 | `ARTIFACT_UNTRUSTED` | load, origine/droits/chargeur sûr non établis | 503 | MODEL_UNAVAILABLE | ne pas charger, pas de fallback pickle/mock |
| 4 | `CONFIG_UNSUPPORTED` | load, schéma/architecture/opération non prise en charge | 503 | MODEL_UNAVAILABLE | service non prêt, pas de contournement |
| 5 | `INPUT_TOO_LARGE` | decode/prepare, octets/pixels/dimensions/allocation profil dépassés | 413 | INPUT_TOO_LARGE | arrêt avant coût excessif, identique si limite transport ; retry false pour même fichier |
| 6 | `INPUT_FORMAT` | decode, format/signature non supportés | 415 | INPUT_FORMAT | refuser, DICOM désactivé idem ; pas de conversion automatique |
| 7 | `INPUT_DECODE` | decode, corrompu/tronqué/illisible vs codec/contexte non admissible | 400 si corrompu/malformé ; 422 si fichier format admis mais codec, syntaxe ou contexte inadmissible | INPUT_DECODE | distinction par cause typée/contexte du point d'échec, pas regex de message ; si cause impossible à établir, 422 rejet sûr d'un contenu de format reconnu, 500 si défaut interne avéré |
| 8 | `INPUT_DOMAIN` | decode/prepare, contenu/frame/politique non admissibles | 422 | INPUT_DOMAIN | pas de déclaration clinique ; dépassement de plafond relève de INPUT_TOO_LARGE |
| 9 | `INPUT_PREPROCESS` | prepare, recette inapplicable/NaN/shape/dtype | 422 si imputable à entrée ; 500 si défaut interne | INPUT_PREPROCESS ou INTERNAL_ERROR | pas de réparation/réinterprétation ni masquage ; inconnu interne -> 500, readiness si structurel |
| 10 | `CONTEXT_MISMATCH` | prepare/predict/gradcam, autre contexte/release | 500 | INTERNAL_ERROR | **aucun résultat**, y compris si seule XAI semble en cause ; IA §9, pas de mélange ; retirer readiness si structurel ; voir §4.5 |
| 11 | `CLASS_INDEX_INVALID` | gradcam, index/type/bool invalide | 500 | INTERNAL_ERROR | API ne permet pas classe utilisateur ; indice invalide est défaut interne/contrat ; 422 d'IA réservé à API future si classe explicitement autorisée, pas aujourd'hui |
| 12 | `MODEL_OUTPUT_INVALID` | predict, logits/scores/shape invalides | 500 | INTERNAL_ERROR | aucune prédiction, pas de correction score ; readiness revue si récurrent |
| 13 | `CAM_CONSTANT` | gradcam, plage non informative | 200 partial si prédiction/canonique valides | CAM_CONSTANT | `IA_XAI_UNAVAILABLE`, deux null ; sinon échec prédiction/base selon cause |
| 14 | `CAM_GRADIENT` | gradcam, gradients absents/non finis | 200 partial mêmes conditions | CAM_GRADIENT | idem, cleanup hooks et graphes |
| 15 | `CAM_GEOMETRY` | gradcam, projection non fiable | 200 partial si **geometry/raster de base** valides ; sinon 500 entier (ou erreur d'entrée IA réellement applicable) | CAM_GEOMETRY ou INTERNAL_ERROR | jamais overlay décalé ; pas de masque reconstitué |
| 16 | `CAM_FAILED` | gradcam, autre XAI isolée (y compris parité inexpliquée avec identités sûres) | 200 partial mêmes conditions | CAM_FAILED | ne pas convertir mismatch de contexte en CAM_FAILED ; cleanup |
| 17 | `RESOURCE_EXHAUSTED` | load/decode/prepare/predict/gradcam ; capacité/OOM/temps | 429 si admission/quota ; 503 si capacité/temps global ; 200 partial uniquement XAI isolée et état sûr | TOO_MANY_REQUESTS / SERVICE_UNAVAILABLE / RESOURCE_EXHAUSTED | reason XAI_RESOURCE_LIMIT si partiel ; jamais 200 si modèle/rights/temps global incertains ; pas de dépassement non borné ; 413 seulement INPUT_TOO_LARGE pour limite d'entrée |
| 18 | `DATA_CONTRACT_VIOLATION` | train/evaluate/export, droits/hash/split/target/ACL invalides | hors HTTP : arrêt run/audit | aucun mapping normal | si fuite d'une opération hors ligne dans runtime : 500 INTERNAL_ERROR, isoler ; si preuve d'artefact/autorisation invalidée au chargement/registre, 503 MODEL_UNAVAILABLE, bloquer |
| 19 | `EVALUATION_FORBIDDEN` | evaluate, accès/protocole test interdit | hors HTTP : arrêt/audit | aucun mapping normal | même règle si fuite runtime ; API ne lance pas evaluate |
| 20 | `EXPORT_FORBIDDEN` | export, gates manquants | hors HTTP : aucun bundle promu | aucun mapping normal | si tentative de servir bundle non promu, 503 MODEL_UNAVAILABLE ; opération export en runtime = 500, incident |
| 21 | `INTERNAL_ERROR` | défaut inattendu, tout stage | 500 | INTERNAL_ERROR | ne pas traiter comme XAI isolée sans classification IA CAM_* justifiée et état sûr ; pas de trace publique |

**Règles de résolution.** Une `IAError` peut être levée ou, pour XAI `status=unavailable`, le `GradCAMResult.error_code` peut porter un code CAM_*. Seule la branche XAI isolée explicitement admissible au §4.5 produit 200 partial. Si un code CAM_* arrive avant une prédiction fiable (contrat violé) ou ne concerne pas la phase XAI, 500, aucun `PredictionResult` de substitution. Si un code IA non reconnu ou combinaison stage/code impossible, défaut de contrat 500 avec audit ; ne pas créer de nouveau code IA. Les causes pour les codes à plusieurs branches doivent être déterminées au point de contrôle par l'adaptateur autorisé ou contexte fiable du pipeline ; IAError n'a pas un champ cause supplémentaire et on ne le modifie pas. Si l'adaptateur ne peut pas classifier sûrement INPUT_PREPROCESS, refuser 500 ; pour INPUT_DECODE d'un format reconnu non décodable, 400 si corruption établie sinon 422 contenu non admissible, ne pas attribuer un bug interne à l'utilisateur. Tout défaut d'identité/raster canonique/versions/droits annule la réponse entière. Le code `retryable` du domaine n'autorise pas l'API à réessayer automatiquement, et ne contourne pas la politique de droits. Enregistrement privé des 21 codes/stage et mapping public nettoyé ; aucune donnée réservée.

### 7.2 Erreurs exclusivement HTTP / transport

| HTTP | Code public | Origine / message type (non clinique) | Réessai |
|---|---|---|---|
| 400 | INVALID_MULTIPART | boundary, parts multiples/dupliquées/inconnues, corps illisible, GET payload non prévu ; « Requête invalide. » | après correction |
| 400 | FILE_MISSING / FILE_EMPTY | fichier manquant / vide ; « Choisir un fichier autorisé non vide. » | après correction |
| 422 | INVALID_FORM_FIELD | include_gradcam autre que true/false ; « Option Grad-CAM invalide. » | après correction |
| 415 | UNSUPPORTED_MEDIA_TYPE | type global non multipart, MIME/extension discordants avec type détecté, format non autorisé avant moteur ; « Format non pris en charge. » | après correction |
| 403 | UPLOAD_FORBIDDEN | politique exemples seuls ou droit d'upload refusé (pas de détail juridique/patient) ; « Seuls les fichiers autorisés sont acceptés. » | non identique |
| 413 | INPUT_TOO_LARGE | plafond corps/part/octet/pixel/dimension d'entrée approuvé ; « Fichier au-delà des limites du service. » | après choisir entrée admissible |
| 429 | TOO_MANY_REQUESTS | taux/quota/attente admission bornée atteint ; « Service occupé, réessayer ultérieurement. » | oui si transitoire |
| 503 | MODEL_UNAVAILABLE | modèle/bundle/droits/release non prêt (dont capacité canonique non démontrée) ; « Modèle indisponible dans ce périmètre. » | selon raison, jamais mock |
| 503 | SERVICE_UNAVAILABLE | capacité/délai interne/global/budget réponse de base/registre indisponible ; « Service temporairement indisponible. » | si transitoire |
| 500 | INTERNAL_ERROR | erreur interne, violation contrat/identité ou sérialisation, validation réponse invalide ; « Une erreur interne empêche l'analyse. » | pas de retry automatique |
| 504 | GATEWAY_TIMEOUT | délai proxy/passarelle, si normalisé ; « Délai de réponse dépassé. » | seulement action explicite après résolution |
| 404 | ROUTE_NOT_FOUND | chemin non prévu | non |
| 405 | METHOD_NOT_ALLOWED | méthode non autorisée pour un chemin | après correction |

`retryable` JSON bool signifie possibilité raisonnable d'un nouvel essai **sans changement de l'entrée** si l'état transitoire se résout, non une garantie. Pour validation/forbidden/format/413/422 false. Si interruption du client, aucune réponse reçue garantie ; ne pas inventer 499 contractuel. `504` n'est pas un nouveau code IA ni l'erreur de timeout interne (503). Si proxy émet HTML/aucun request_id, client affiche transport indisponible générique et ne tente pas d'extraire de prédiction. Les handlers FastAPI doivent normaliser ses erreurs de parsing/validation (y compris 422 et réponses 500) sans champ `detail` qui contiendrait entrée/chemin ; préserve codes HTTP réels, pas 200 avec error. Une 503 `/ready` intentionnelle renvoie ReadyResponse, toutes autres erreurs app selon ErrorResponse. Exemples §10.

## 8. Viewer et consommation frontend

- M3 frontend utilise le `canonical_image` reçu (issu de PreparedImage.canonical_display) comme source d'affichage post-analyse. Avant analyse, un aperçu local est **aperçu non canonique** et ne reçoit pas d'overlay ; DICOM P1 aperçu via représentation autorisée après analyse ou message non disponible, pas de nouveau décodeur scientifique obligatoire dans navigateur. L'image affichée après réponse est celle du référentiel `canonical_display`, non l'upload brut, ni l'entrée [224,224], ni une image de classe. Décoder Base64 en mémoire, vérifier PNG dims/canaux et geometry. Si mismatch du raster de base, UI refuse le résultat ; si incohérence de carte détectée côté client, ne pas afficher overlay et signaler erreur de transport, sans falsifier le statut IA/HTTP reçu. Comparer la réponse au cycle d'analyse courant (annuler/ignorer réponse ancienne si nouvelle sélection), `request_id` unique, versions cohérentes avec métadonnées. Le changement de release entre endpoints impose relecture, pas concaténation des scores/classes d'un ancien modèle.
- Sur Canvas/CSS, positionner image et couche colorisée dans **le même rectangle de rendu**, même ratio, mêmes dimensions naturelles Hc,Wc, même zoom/pan/translation et origine. Pixel centre (j+.5,i+.5) du raster correspond à l'élément [i,j] de CAM et mask ; palette et alpha sont **affichage**. Rendu de couverture : alpha=0 si valid_mask=false, pas de coloration en zones non couvertes ; éviter interpolation qui étale visuellement la couleur hors du masque (masque/clip cohérent, valider l'échantillonnage de rendu). Le masque n'est pas une segmentation du poumon ; l'interface ne calcule pas l'inversion de M ou R, ne transforme pas un rectangle en masque et ne re-normalise pas les intensités de CAM. Ne pas étirer l'une des couches seule ni mirrorer/retourner raw. Pour zoom simple, même transformation d'affichage des deux couches ; luminosité/contraste P1 seulement sur affichage et clairement distincts, pas sur tensor/mask. Aucune prétention à une mesure clinique spatiale.
- UX : idle → validating → uploading/processing → success / partial / error ; abstention est résultat algorithmiquement valide, afficher « abstention du modèle » avec raison et scores, aucune classe présentée comme diagnostic. `include_gradcam=false` ou abstained ne signifie pas erreur, XAI non demandée/non applicable explicitement. `partial` garde prédiction et image, message Grad-CAM indisponible et aucun overlay de remplacement ; palette/slider désactivés si pas de carte. F06 : tableaux/graphes de metrics réellement mesurées, source/split/méthode/date/effectifs/protocole/limitations, statuts non mesurés textuels, null comme « non disponible/non défini » et motif, pas 0. Avertissements et niveau de promotion visibles ; plan C réduit ne revendique pas généralisation externe. Aucun score transformé en risque clinique ou label de pneumonie confirmée. Ne pas dépendre seulement des couleurs, messages accessibles et contrôles clavier selon conception 01 et 04.
- Tests d'alignement synthétiques directionnels (portrait/paysage, flip/rotation EXIF approuvée, resize direct, letterbox avec arrondis/padding, crop et rectangle fractionnaire, masque troué, absence CAM, zoom et resizing responsive) et vérification visuelle/numerique de G09/G12/G13 avant livraison. Un DICOM MONOCHROME1 rendu ne doit pas être inversé deux fois ; ne jamais valider en superposant un dessin fictif à une image patient. Aucun test clinique, preuve de segmentation ou performance de localisation ici.

## 9. Droits, six artefacts, promotion et budget

### 9.1 Contrôle de release et métadonnées publiques

IA §§10.1–10.6, 12.1–12.3 ; G10 §§3.3–3.5, 7.4–7.5. Les six fichiers stricts `model.pth`, `model_config.json`, `preprocess.json`, `metrics.json`, `provenance.json`, `checksums.sha256` restent uniques, immuables, dans `artifacts/releases/<model_version>/`. Les quatre JSON et cinq digests sont contrôlés ensemble ; hash exact des octets, source/canal et approbation authentifiés distincts du manifeste. Ne pas accepter ZIP upload, symlink/reparse, chemins hors racine, config dynamique, pickle non sûr, état incohérent, tailles/profondeur non bornées. Whitelist architecture locale, charger `weights=None` quand applicable et état strict, `weights_only=True` si compatible et vérifié ; pas de fallback unsafe ni réseau. Le backend délègue le loader à M2, applique droits d'usage et disponibilité, n'entraîne pas. Pas de bundle avec test manifest/global hashes, ni config privée révélatrice. Commits training/export réels, distincts même s'ils coïncident, preuve compatibilité et parité si différente, reconstruction fidèle approuvée si arbre sale, droits et gates §12.1 ; ces vérifications sont privées et pas un dump public. Réévaluer droits avant usage/diffusion et ne pas servir bundle retiré. Aucune modification des six fichiers ; nouvelle version et nouveaux checksums/revue si changement, même uniquement métriques.

| Métadonnée | Diffusion |
|---|---|
| `model_version`, architecture/version/stage, classe et ordre audités, mapping/preprocess_version, `score_method`, paramètres et refs de scoring autorisés, état runtime, formats et bornes Web utiles | allowlist model-info §3.3, si audience/droits validés ; pas d'inférence clinique |
| `plan`, `experiment_id`, `promotion.level` effectivement approuvé, deferred_experiments, limitations | projection approuvée de provenance ; preuve privée non publiée ; aucune auto-promotion |
| `dataset_release_id`, split_version, méthode/agrégats, class_order, dates/effectifs autorisés, protocol refs/digest public, rapports calibration/abstention | seulement `PublicMetrics` §3.4 et §5.4, après gel/protocole et droit de diffusion du destinataire ; `withheld`/null/omission autorisée selon règles, aucun effectif privé |
| `ExamplePublic` fichier complet et note licence | whitelist d'exemples explicitement autorisés pour l'audience et le modèle ; pas d'image réelle patient en public ; revue continue |
| raw metadata Data, identités patient/étude, manifests et SHA de tests, images réservées, logs et scores individuels, paths, tags/EXIF, secrets et URLs signées, poids/configs privées, run_id/commits/preuves privés non allowlistés | jamais dans API publique ; M3 ne lit pas la zone privée ; même un digest peut être sensible |

Rights IA §10.5 : `research_training`, `model_use_local`, `model_redistribution`, `cloud_hosting`, `public_demo`, `metrics_disclosure` ∈ allowed/denied/unknown, `reviewed_at`, `valid_until`, `evidence_ref`. Ce sont des informations internes, pas un objet public obligatoire. `unknown` interdit l'action concernée (P3-4), null valid_until n'est pas une autorisation permanente, vérifier preuves actuelles. Combiner avec registre Data §5.2 par usage/destination (cloud_transfer/cloud_storage/cloud_processing, lecture/conservation/partage, droits poids initiaux et modèles dérivés, résultats test, pixels et exemples). Le fait d'avoir modèle local ne donne pas droit de le remettre/publi­er/héberger, et niveau complet ne donne pas droit au cloud. Si un agrégat est non communicable, règles de projection §3.4, ne pas cacher absence de tests et ne pas annoncer une complète pour l'audience concernée.

### 9.2 Gates de promotion — application stricte de IA §12.1 et §12.1.1

Toutes les releases **réelles** servies, limited_demo inclus, satisfont les cinq gates communs : (1) autorisations actuelles et preuve pour sources/poids initiaux, entraînement, usage local, partage M3, publication conditionnelle, isolation et attestation Data ; (2) vrai Data frozen avec mapping exclusif/classes/recette audités et split/protocole gelés, architecture/runtime approuvés ; (3) run réel identifiable, checkpoint sélectionné sur val selon règle préspécifiée, val mesurée réelle et communicable pour la méthode déployée, aucun test pour choisir, traçabilité commits et compatibilité ; (4) six fichiers vérifiés/immuables, intégrité/chargeur sûr, cohérences, parité de preprocessing et XAI/forme/tests techniques attestés ; (5) revue M1/M2/M3, approbation authentifiée de la release et du périmètre (approval_ref et evaluation_evidence_ref non null et vérifiables dans zone autorisée), droits actuels, activation atomique. `promotion.level` écrit dans un fichier n'est pas preuve. Aucune fixture synthétique ni mock ne satisfait ces gates, même si schema et tests syntaxiques passent. `limited_demo` n'est pas une dérogation à val réelle, à l'intégrité, à Grad-CAM ou aux droits. Une défaillance XAI isolée d'une requête n'est pas absence de capability validée pour release ; si indisponibilité structurelle, readiness et promotion à revoir, pas de contournement.

| Niveau / plan | Indispensable (en plus des gates communs) | Reports autorisés et communication |
|---|---|---|
| `limited_demo`, A/B/C | au moins un vrai E1/E2/E3, E4 uniquement A après dépendances ; checkpoint val et val measured communicable ; recette technique du périmètre démontré | tests interne/externe peuvent rester not_evaluated en attente pour A/B ; C externe deferred ; liste exhaustive des expériences non réalisées, limites affichées, pas de performance finale/généralisation/MVP complet |
| `complete_mvp`, A | E1 E2 E3 E4 réalisés, comparaison mono/multi préspécifiée ; val et test_internal + E5 test_external mesurés après gel pour modèles requis, agrégats communicables, méthode identifiée ; recette MVP | deferred_experiments=[] ; aucun report de ces expériences/tests ; échec complément/externe avant gel ⇒ plan B/C seulement après règles/accord, jamais sur scores ; sinon limité/incomplet |
| `complete_mvp`, B | E1 E2 E3 réalisés ; val et test_internal et E5 test_external indépendant measured après gel, agrégats autorisés, recette MVP | deferred_experiments=["E4"] ; aucune revendication multisource ; externe non réalisé ou withheld ⇒ pas complet B |
| `complete_mvp`, C (repli approuvé) | E1 E2 E3 réalisés, val et test_internal groupé mesurés après gel ; C explicitement motivé/approuvé après examen des alternatives externes, recette locale et limites | deferred_experiments ensemble {E4,E5} ; externe toujours deferred, aucun chiffre/indépendance externe/généralisation ; complet au périmètre réduit **accepté**, pas celui de A |

A : RSNA principal + CheXpert compatible/complément approuvé, VinDr hors développement et réservé test consensus officiel si admissible ; PadChest alternatif conditionnel, jamais complément et externe à la fois ; parents/dérivés non indépendants, VinDr complément seulement nouvelle approbation et autre externe réservé. B : RSNA seul si complément échoue et externe admissible maintenu. C : RSNA seul/test interne groupé, externe différé **seulement après** alternatives et accord explicite, ne pas décider d'après test/commodité CPU. Si RSNA ou mapping non admissible : arrêt expérimental ; fixtures techniques seulement, IA MVP incomplet. Budget et planning n'autorisent pas à sauter un externe admissible ni à basculer sur scores. Évaluateur habilité garde données/tests, programme et modèle(s) figés avant unique cycle préspécifié ; pas de nouveau choix après lecture du test. Chaque bundle d'un modèle contient ses propres métriques et provenance ; programme E1–E5 attesté séparément, pas plusieurs state_dict exigés dans un bundle.

Pour tests obligatoires, seul measured réel/autorisé/vérifiable pour audience satisfait le gate ; not_evaluated, deferred, not_applicable, withheld, invalidated ne satisfont pas complète. Null motivé si une métrique mathématiquement non définie, examiner critères scientifiques du protocole, ne pas inventer ni déclarer succès arbitraire. Si service P1 calibré, val brute+calibrée measured sur mêmes cas pour toute release ; complet exige aussi comparaison sur tests obligatoires, rapports et méthode déployée. Si abstention P1 activée, couverture val réelle, et couverture sur tests obligatoires pour complète. Si preuve P1 insuffisante, désactiver avant gel et approuver le socle brut, pas après test ni au runtime. Aucun seuil de performance clinique imposé. Invalidation due à fuite/intégrité/protocole affectant gates communs suspend aussi limitée. `promotion_level` HTTP correspond au niveau effectif approuvé pour audience et preuves ; pas de rétrogradation automatique de complète vers limitée pour contourner non communicabilité. Nouvelle approbation et version immuable si changement du bundle ou niveau. Local complet IA ne valide pas MVP global : API/UI, sécurité, documentation, Docker local et autres AC 01 restent à prouver. Mise en ligne conditionnelle, droits et capacité séparés.

### 9.3 Mocks et fixtures : séparation absolue

A02-06 ; IA §12.1.1 : un mock/fixture de développement n'est ni limited_demo ni complete_mvp. La V1.0 contenait des JSON de fixture avec `promotion_level=limited_demo` : **corrigé**. Le moteur réel sans release promue répond `/ready` 503, `promotion_level=null`, `/model-info`/`predict` 503 et métriques `not_available` sans chiffres selon §3.4. Pas de fallback mock. Les fixtures techniques pour tests de schémas, géométrie et parcours UI peuvent être représentées dans environnement local isolé explicitement marqué « MOCK/FIXTURE — pas de prédiction réelle », sans promotion ni publication et jamais dans le bundle réel. Aucun backend mock obligatoire : privilégier mocks de client/test déjà prévus, non branchés au service de livraison ; `ENABLE_DEV_MOCK=false` dans runtime et Docker release ; si stub local explicitement utilisé, ne pas le présenter comme moteur prêt/route réelle promue, tester refus de démarrage release avec flag actif. Les exemples JSON du §10 illustrant **hypothétiquement** une future release promue ne sont pas des fixtures opérationnelles ni des preuves ; aucun mock ne peut réutiliser ces réponses pour annoncer une promotion. Les valeurs `toy-*` doivent être refusées en promotion réelle. Exemples d'images synthétiques autorisées ≠ modèle mock : modèle réel conditionnel peut traiter un exemple autorisé admissible, sans revendication clinique ni preuve scientifique sur ce dessin.

### 9.4 Coût, stockage, déploiement et chemins

0 DH : aucune dépense, service/cloud/API payante ou GPU payant sans accord. Budget stockage cible 100 Go : 65 Go Bronze/archives, 3 métadonnées/audits, 7 cache, 7 artefacts, 8 Python, 7 Docker, 3 réserve, mêmes postes et alertes 80/90/100 Go (03 §3 ; 05 §4 ; IA §8). Pas de cache persistant d'uploads, pas de nouvelle enveloppe, mesurer aussi temporaires/proxy/node/build et pics, pas de duplication Bronze/Gold ou des modèles dans tous les workers/images Docker. Limiter mémoire séparément de stockage. CPU et profil local obligatoire, GPU facultatif et approuvé, pas de réentraînement dans conteneur. Mise en ligne nominale uniquement si droits/capacité/sûreté/coût 0 DH et recette autorisés ; Docker local reproductible obligatoire dans tous plans, sans volume privé ni upload persistant. T04-01/02/06/07/08 : Python 3.12, Node 24 LTS candidats de référence, paire torch/torchvision 2.14/0.29 et repli approuvé 2.13/0.28 si preuve, locks OS/profil étape 10, aucun choix de version nouvelle ici. Chemins 05 §2/§6.3 : `backend/app/api/routes/`, `backend/app/schemas/`, `backend/app/services/`, `backend/app/core/`, `src/pneumovision/inference/`, `src/pneumovision/explainability/`, frontend `frontend/src/`, `backend/Dockerfile`, `frontend/Dockerfile`, `docker-compose.yml`, `docs/contracts/api_contract.md` et registres `docs/management/`. Ce sont chemins existants prévus, pas création de fichiers applicatifs maintenant. Aucun nouveau fournisseur, route, dépendance, service, profil payant ou gestion d'identité clinique imposé.

## 10. Exemples JSON complets — illustrations fictives, non exécutées

Tous les exemples ci-dessous sont des documents de contrat, pas des réponses capturées. Les identifiants `toy-*`, labels `classe_A/B/C`, dates, paramètres, chiffres et niveaux de promotion sont des hypothèses de schéma : **aucune release, aucun droit et aucune évaluation réelle ne sont attestés**. Les exemples décrivant une promotion supposent contrefactuellement une future release réelle ayant franchi tous les gates ; ils ne sont ni des mocks promus, ni des fixtures à servir. Les seuils et plafonds illustratifs ne sont pas retenus comme valeurs opérationnelles. Le minuscule raster abstrait 2×4 ne représente pas une radiographie ; son encodage valide illustre seulement le transport, pas l'admissibilité du domaine. AV-API-01 est approuvé et intégré dans IA V1.2 ; les exemples restent fictifs et ne prouvent aucune capacité opérationnelle.


### 10.1 GET /health — 200

Le processus répond, même sans modèle.

```json
{
  "request_id": "toy-health",
  "api_version": "1.2",
  "service": "pneumovision-api",
  "status": "ok"
}
```


### 10.2 GET /ready — 200, hypothèse de release réelle future



```json
{
  "request_id": "toy-ready",
  "api_version": "1.2",
  "research_only": true,
  "status": "ok",
  "model_loaded": true,
  "release_verified": true,
  "prediction_available": true,
  "gradcam_available": true,
  "examples_available": true,
  "model_version": "toy-model-b-v1",
  "promotion_level": "limited_demo",
  "reason_code": null
}
```


### 10.3 GET /ready — 503, absence de release réelle



```json
{
  "request_id": "toy-notready",
  "api_version": "1.2",
  "research_only": true,
  "status": "not_ready",
  "model_loaded": false,
  "release_verified": false,
  "prediction_available": false,
  "gradcam_available": false,
  "examples_available": false,
  "model_version": null,
  "promotion_level": null,
  "reason_code": "MODEL_UNAVAILABLE"
}
```


### 10.4 GET /api/v1/model-info — 200, B limité

Bornes fictives cohérentes pour expliquer les types, pas un profil Web approuvé. E1 est supposé réalisé ; E2 sélectionné sur val ; E3/E4/E5 non réalisés.

```json
{
  "request_id": "toy-info",
  "api_version": "1.2",
  "research_only": true,
  "artifact_schema_version": "1.1",
  "model_contract_version": "1.2",
  "model_version": "toy-model-b-v1",
  "architecture": "densenet121",
  "architecture_version": "toy-arch-v1",
  "training_stage": "feature_extraction",
  "task": "exclusive_multiclass",
  "input_shape": [
    null,
    3,
    224,
    224
  ],
  "input_dtype": "float32",
  "output_dtype": "float32",
  "output_type": "logits",
  "num_classes": 3,
  "class_order": [
    "classe_A",
    "classe_B",
    "classe_C"
  ],
  "mapping_version": "toy-map-v1",
  "preprocess_version": "toy-pre-v1",
  "scoring": {
    "method": "softmax",
    "temperature": null,
    "calibration_ref": null,
    "abstention_enabled": false,
    "abstention_threshold": null,
    "abstention_ref": null
  },
  "allowed_formats": [
    "png",
    "jpeg"
  ],
  "web_limits": {
    "formats": [
      "png",
      "jpeg"
    ],
    "max_bytes": 4194304,
    "max_pixels": 1048576,
    "max_height": 2048,
    "max_width": 2048,
    "max_decoded_bytes": 8388608,
    "dicom_transfer_syntaxes": []
  },
  "plan": "B",
  "experiment_id": "E2",
  "promotion_level": "limited_demo",
  "deferred_experiments": [
    "E3",
    "E4",
    "E5"
  ],
  "limitations": [
    "Illustration contrefactuelle ; E1 supposé réalisé, tests finaux non réalisés."
  ],
  "prediction_available": true,
  "gradcam_available": true,
  "admission_mode": "authorized_upload",
  "transport_limits": {
    "max_multipart_bytes": 5242880,
    "max_response_bytes": 16777216,
    "max_examples": 3,
    "max_examples_response_bytes": 8388608
  },
  "warning": "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique."
}
```


### 10.5 GET /api/v1/metrics — 200, B limité, softmax brut

Exemple algébrique sur six observations fictives, deux par classe, classement parfait. Ne représente aucune performance de PneumoVision AI.

```json
{
  "request_id": "toy-metrics",
  "api_version": "1.2",
  "research_only": true,
  "status": "available",
  "promotion_level": "limited_demo",
  "plan": "B",
  "deferred_experiments": [
    "E3",
    "E4",
    "E5"
  ],
  "metrics": {
    "artifact_schema_version": "1.1",
    "model_version": "toy-model-b-v1",
    "dataset_release_id": "toy-data-b",
    "mapping_version": "toy-map-v1",
    "split_version": "toy-split-b",
    "preprocess_version": "toy-pre-v1",
    "class_order": [
      "classe_A",
      "classe_B",
      "classe_C"
    ],
    "evaluation_protocol_ref": "toy-protocol-b",
    "evaluation_protocol_sha256": null,
    "entries": [
      {
        "split": "val",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "softmax",
          "temperature": null,
          "calibration_ref": null
        },
        "status": "measured",
        "evaluated_at": "2026-11-28T00:00:00Z",
        "n_examples": 6,
        "n_patients": 6,
        "confusion_matrix": [
          [
            2,
            0,
            0
          ],
          [
            0,
            2,
            0
          ],
          [
            0,
            0,
            2
          ]
        ],
        "accuracy": 1.0,
        "macro_f1": 1.0,
        "roc_auc_ovr_macro": 1.0,
        "per_class": [
          {
            "class_label": "classe_A",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_B",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_C",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          }
        ],
        "latency": null,
        "reason": "Latence non mesurée dans cette illustration."
      },
      {
        "split": "test_internal",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "softmax",
          "temperature": null,
          "calibration_ref": null
        },
        "status": "not_evaluated",
        "evaluated_at": null,
        "n_examples": null,
        "n_patients": null,
        "confusion_matrix": null,
        "accuracy": null,
        "macro_f1": null,
        "roc_auc_ovr_macro": null,
        "per_class": null,
        "latency": null,
        "reason": "Cycle final non réalisé."
      },
      {
        "split": "test_external",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "softmax",
          "temperature": null,
          "calibration_ref": null
        },
        "status": "not_evaluated",
        "evaluated_at": null,
        "n_examples": null,
        "n_patients": null,
        "confusion_matrix": null,
        "accuracy": null,
        "macro_f1": null,
        "roc_auc_ovr_macro": null,
        "per_class": null,
        "latency": null,
        "reason": "Cycle final externe non réalisé."
      }
    ],
    "calibration": null,
    "abstention": null,
    "limitations": [
      "Chiffres entièrement fictifs, aucune mesure réelle."
    ]
  },
  "reason": null,
  "warnings": [
    "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique."
  ]
}
```


### 10.6 GET /api/v1/metrics — 200, aucune métrique communicable



```json
{
  "request_id": "toy-metrics-none",
  "api_version": "1.2",
  "research_only": true,
  "status": "not_available",
  "promotion_level": null,
  "plan": null,
  "deferred_experiments": [],
  "metrics": null,
  "reason": "Aucune métrique autorisée disponible.",
  "warnings": [
    "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique."
  ]
}
```


### 10.7 GET /api/v1/model-info — 200, C complet au périmètre réduit, P1

Hypothèse future uniquement : E1–E3 réalisés, repli C approuvé, val et test interne groupé réalisés, droits et autres gates satisfaits. E4/E5 différés.

```json
{
  "request_id": "toy-info-c",
  "api_version": "1.2",
  "research_only": true,
  "artifact_schema_version": "1.1",
  "model_contract_version": "1.2",
  "model_version": "toy-model-c-v1",
  "architecture": "densenet121",
  "architecture_version": "toy-arch-v1",
  "training_stage": "finetuning",
  "task": "exclusive_multiclass",
  "input_shape": [
    null,
    3,
    224,
    224
  ],
  "input_dtype": "float32",
  "output_dtype": "float32",
  "output_type": "logits",
  "num_classes": 3,
  "class_order": [
    "classe_A",
    "classe_B",
    "classe_C"
  ],
  "mapping_version": "toy-map-v1",
  "preprocess_version": "toy-pre-v1",
  "scoring": {
    "method": "temperature_softmax",
    "temperature": 2.0,
    "calibration_ref": "toy-cal-val",
    "abstention_enabled": true,
    "abstention_threshold": 0.5,
    "abstention_ref": "toy-threshold-val"
  },
  "allowed_formats": [
    "png",
    "jpeg"
  ],
  "web_limits": {
    "formats": [
      "png",
      "jpeg"
    ],
    "max_bytes": 4194304,
    "max_pixels": 1048576,
    "max_height": 2048,
    "max_width": 2048,
    "max_decoded_bytes": 8388608,
    "dicom_transfer_syntaxes": []
  },
  "plan": "C",
  "experiment_id": "E3",
  "promotion_level": "complete_mvp",
  "deferred_experiments": [
    "E4",
    "E5"
  ],
  "limitations": [
    "Hypothèse de repli C approuvé ; externe différé ; aucune généralisation externe."
  ],
  "prediction_available": true,
  "gradcam_available": true,
  "admission_mode": "authorized_upload",
  "transport_limits": {
    "max_multipart_bytes": 5242880,
    "max_response_bytes": 16777216,
    "max_examples": 3,
    "max_examples_response_bytes": 8388608
  },
  "warning": "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique."
}
```


### 10.8 GET /api/v1/metrics — 200, C avec calibration et abstention

Pour illustrer les champs seulement : sur val et interne, six cas abstraits, logits 2 pour la classe vraie et 0 ailleurs ; mêmes cas pour brut/calibré. T=2, seuil 0,5 sont des hypothèses et non un résultat d’ajustement. Les valeurs ECE/Brier illustrent cette distribution simple, convention multiclasse non divisée par K ; tous les scores maximaux calibrés dépassent le seuil. L’externe reste null. Aucun résultat réel ni preuve de fit.

```json
{
  "request_id": "toy-metrics-c",
  "api_version": "1.2",
  "research_only": true,
  "status": "available",
  "promotion_level": "complete_mvp",
  "plan": "C",
  "deferred_experiments": [
    "E4",
    "E5"
  ],
  "metrics": {
    "artifact_schema_version": "1.1",
    "model_version": "toy-model-c-v1",
    "dataset_release_id": "toy-data-c",
    "mapping_version": "toy-map-v1",
    "split_version": "toy-split-c",
    "preprocess_version": "toy-pre-v1",
    "class_order": [
      "classe_A",
      "classe_B",
      "classe_C"
    ],
    "evaluation_protocol_ref": "toy-protocol-c",
    "evaluation_protocol_sha256": null,
    "entries": [
      {
        "split": "val",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "softmax",
          "temperature": null,
          "calibration_ref": null
        },
        "status": "measured",
        "evaluated_at": "2026-11-28T00:00:00Z",
        "n_examples": 6,
        "n_patients": 6,
        "confusion_matrix": [
          [
            2,
            0,
            0
          ],
          [
            0,
            2,
            0
          ],
          [
            0,
            0,
            2
          ]
        ],
        "accuracy": 1.0,
        "macro_f1": 1.0,
        "roc_auc_ovr_macro": 1.0,
        "per_class": [
          {
            "class_label": "classe_A",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_B",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_C",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          }
        ],
        "latency": null,
        "reason": "Latence absente de cette illustration."
      },
      {
        "split": "val",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "temperature_softmax",
          "temperature": 2.0,
          "calibration_ref": "toy-cal-val"
        },
        "status": "measured",
        "evaluated_at": "2026-11-28T00:00:00Z",
        "n_examples": 6,
        "n_patients": 6,
        "confusion_matrix": [
          [
            2,
            0,
            0
          ],
          [
            0,
            2,
            0
          ],
          [
            0,
            0,
            2
          ]
        ],
        "accuracy": 1.0,
        "macro_f1": 1.0,
        "roc_auc_ovr_macro": 1.0,
        "per_class": [
          {
            "class_label": "classe_A",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_B",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_C",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          }
        ],
        "latency": null,
        "reason": "Latence absente de cette illustration."
      },
      {
        "split": "test_internal",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "softmax",
          "temperature": null,
          "calibration_ref": null
        },
        "status": "measured",
        "evaluated_at": "2026-11-28T00:00:00Z",
        "n_examples": 6,
        "n_patients": 6,
        "confusion_matrix": [
          [
            2,
            0,
            0
          ],
          [
            0,
            2,
            0
          ],
          [
            0,
            0,
            2
          ]
        ],
        "accuracy": 1.0,
        "macro_f1": 1.0,
        "roc_auc_ovr_macro": 1.0,
        "per_class": [
          {
            "class_label": "classe_A",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_B",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_C",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          }
        ],
        "latency": null,
        "reason": "Latence absente de cette illustration."
      },
      {
        "split": "test_internal",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "temperature_softmax",
          "temperature": 2.0,
          "calibration_ref": "toy-cal-val"
        },
        "status": "measured",
        "evaluated_at": "2026-11-28T00:00:00Z",
        "n_examples": 6,
        "n_patients": 6,
        "confusion_matrix": [
          [
            2,
            0,
            0
          ],
          [
            0,
            2,
            0
          ],
          [
            0,
            0,
            2
          ]
        ],
        "accuracy": 1.0,
        "macro_f1": 1.0,
        "roc_auc_ovr_macro": 1.0,
        "per_class": [
          {
            "class_label": "classe_A",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_B",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          },
          {
            "class_label": "classe_C",
            "support": 2,
            "precision": 1.0,
            "recall": 1.0,
            "specificity": 1.0,
            "f1": 1.0,
            "roc_auc_ovr": 1.0
          }
        ],
        "latency": null,
        "reason": "Latence absente de cette illustration."
      },
      {
        "split": "test_external",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "softmax",
          "temperature": null,
          "calibration_ref": null
        },
        "status": "deferred",
        "evaluated_at": null,
        "n_examples": null,
        "n_patients": null,
        "confusion_matrix": null,
        "accuracy": null,
        "macro_f1": null,
        "roc_auc_ovr_macro": null,
        "per_class": null,
        "latency": null,
        "reason": "Externe différé par repli C approuvé, hypothèse."
      },
      {
        "split": "test_external",
        "scope": "aggregate",
        "source": null,
        "scoring": {
          "method": "temperature_softmax",
          "temperature": 2.0,
          "calibration_ref": "toy-cal-val"
        },
        "status": "deferred",
        "evaluated_at": null,
        "n_examples": null,
        "n_patients": null,
        "confusion_matrix": null,
        "accuracy": null,
        "macro_f1": null,
        "roc_auc_ovr_macro": null,
        "per_class": null,
        "latency": null,
        "reason": "Externe différé par repli C approuvé, hypothèse."
      }
    ],
    "calibration": {
      "method": "temperature_softmax",
      "calibration_ref": "toy-cal-val",
      "fit_split": "val",
      "temperature": 2.0,
      "protocol_ref": "toy-cal-protocol",
      "evaluations": [
        {
          "split": "val",
          "scope": "aggregate",
          "source": null,
          "scoring": {
            "method": "softmax",
            "temperature": null,
            "calibration_ref": null
          },
          "status": "measured",
          "ece": 0.21301396,
          "brier": 0.06806242,
          "reason": null
        },
        {
          "split": "val",
          "scope": "aggregate",
          "source": null,
          "scoring": {
            "method": "temperature_softmax",
            "temperature": 2.0,
            "calibration_ref": "toy-cal-val"
          },
          "status": "measured",
          "ece": 0.42388312,
          "brier": 0.26951534,
          "reason": null
        },
        {
          "split": "test_internal",
          "scope": "aggregate",
          "source": null,
          "scoring": {
            "method": "softmax",
            "temperature": null,
            "calibration_ref": null
          },
          "status": "measured",
          "ece": 0.21301396,
          "brier": 0.06806242,
          "reason": null
        },
        {
          "split": "test_internal",
          "scope": "aggregate",
          "source": null,
          "scoring": {
            "method": "temperature_softmax",
            "temperature": 2.0,
            "calibration_ref": "toy-cal-val"
          },
          "status": "measured",
          "ece": 0.42388312,
          "brier": 0.26951534,
          "reason": null
        },
        {
          "split": "test_external",
          "scope": "aggregate",
          "source": null,
          "scoring": {
            "method": "softmax",
            "temperature": null,
            "calibration_ref": null
          },
          "status": "deferred",
          "ece": null,
          "brier": null,
          "reason": "Externe différé par repli C approuvé, hypothèse."
        },
        {
          "split": "test_external",
          "scope": "aggregate",
          "source": null,
          "scoring": {
            "method": "temperature_softmax",
            "temperature": 2.0,
            "calibration_ref": "toy-cal-val"
          },
          "status": "deferred",
          "ece": null,
          "brier": null,
          "reason": "Externe différé par repli C approuvé, hypothèse."
        }
      ]
    },
    "abstention": {
      "scoring": {
        "method": "temperature_softmax",
        "temperature": 2.0,
        "calibration_ref": "toy-cal-val"
      },
      "threshold": 0.5,
      "abstention_ref": "toy-threshold-val",
      "fit_split": "val",
      "evaluations": [
        {
          "split": "val",
          "scope": "aggregate",
          "source": null,
          "status": "measured",
          "coverage": 1.0,
          "reason": null
        },
        {
          "split": "test_internal",
          "scope": "aggregate",
          "source": null,
          "status": "measured",
          "coverage": 1.0,
          "reason": null
        },
        {
          "split": "test_external",
          "scope": "aggregate",
          "source": null,
          "status": "deferred",
          "coverage": null,
          "reason": "Externe différé par repli C approuvé, hypothèse."
        }
      ]
    },
    "limitations": [
      "Repli C fictif, externe différé ; chiffres illustratifs uniquement."
    ]
  },
  "reason": null,
  "warnings": [
    "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique."
  ]
}
```


### 10.9 Entrées MetricEntry supplémentaires — withheld, invalidated, not_applicable

Trois exemples indépendants de composants, pas des lignes à ajouter aux réponses précédentes ni des preuves de promotion.

```json
[
  {
    "split": "test_external",
    "scope": "aggregate",
    "source": null,
    "scoring": {
      "method": "softmax",
      "temperature": null,
      "calibration_ref": null
    },
    "status": "withheld",
    "evaluated_at": null,
    "n_examples": null,
    "n_patients": null,
    "confusion_matrix": null,
    "accuracy": null,
    "macro_f1": null,
    "roc_auc_ovr_macro": null,
    "per_class": null,
    "latency": null,
    "reason": "Existence communicable, chiffres non autorisés."
  },
  {
    "split": "test_internal",
    "scope": "aggregate",
    "source": null,
    "scoring": {
      "method": "softmax",
      "temperature": null,
      "calibration_ref": null
    },
    "status": "invalidated",
    "evaluated_at": null,
    "n_examples": null,
    "n_patients": null,
    "confusion_matrix": null,
    "accuracy": null,
    "macro_f1": null,
    "roc_auc_ovr_macro": null,
    "per_class": null,
    "latency": null,
    "reason": "Protocole invalidé, aucune mesure exploitable."
  },
  {
    "split": "train",
    "scope": "aggregate",
    "source": null,
    "scoring": {
      "method": "softmax",
      "temperature": null,
      "calibration_ref": null
    },
    "status": "not_applicable",
    "evaluated_at": null,
    "n_examples": null,
    "n_patients": null,
    "confusion_matrix": null,
    "accuracy": null,
    "macro_f1": null,
    "roc_auc_ovr_macro": null,
    "per_class": null,
    "latency": null,
    "reason": "Évaluation train non requise dans cet exemple."
  }
]
```


### 10.10 GET /api/v1/examples — 200, catalogue illustratif

Le raster de 8 pixels illustre l’encodage seulement. L’existence d’un exemple admissible et autorisé reste à établir en réalisation ; aucun catalogue réel n’est livré.

```json
{
  "request_id": "toy-examples",
  "api_version": "1.2",
  "research_only": true,
  "status": "available",
  "count": 1,
  "items": [
    {
      "example_id": "toy-raster-01",
      "title": "Raster abstrait de démonstration",
      "format": "png",
      "media_type": "image/png",
      "byte_length": 75,
      "data_base64": "iVBORw0KGgoAAAANSUhEUgAAAAQAAAACCAAAAABawyK/AAAAEklEQVR4nGNgcGg4wKCQsOABAA3KA4HW9rITAAAAAElFTkSuQmCC",
      "license_note": "Hypothèse de droits vérifiés ; raster abstrait illustratif uniquement.",
      "redistribution_verified": true,
      "is_synthetic": true,
      "research_only": true
    }
  ],
  "reason": null,
  "warnings": [
    "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique."
  ]
}
```


### 10.11 GET /api/v1/examples — 200, aucun exemple autorisé



```json
{
  "request_id": "toy-examples-none",
  "api_version": "1.2",
  "research_only": true,
  "status": "not_available",
  "count": 0,
  "items": [],
  "reason": "Aucun exemple autorisé disponible.",
  "warnings": [
    "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique."
  ]
}
```


### 10.12 POST /api/v1/predict — requête illustrative, non envoyée

Corps multipart/form-data : une seule part `file` (nom neutre `example.png`, MIME `image/png`, octets d'un fichier autorisé), option `include_gradcam` textuelle `true`. Aucun `class_index`, `model_version`, seuil ou URL. Le client génère le boundary. Exemple avec pseudo-corps non exécutable, pas un fichier d'entrée réel :

```text
POST /api/v1/predict HTTP/1.1
Content-Type: multipart/form-data; boundary=toyBoundary

--toyBoundary
Content-Disposition: form-data; name="file"; filename="example.png"
Content-Type: image/png

[octets du fichier autorisé, non fournis dans cette requête illustrative]
--toyBoundary
Content-Disposition: form-data; name="include_gradcam"

true
--toyBoundary--
```

Les réponses ci-dessous utilisent la même géométrie fictive : raw/canonique 2×4, resize 224×448, crop central x=112..336, repère de bords, masque des deux colonnes centrales. Il ne s'agit pas de la recette finale retenue, mais d'un exemple de projection affine possible. Les valeurs CAM et masque sont des octets illustratifs encodés sans perte ; aucune XAI calculée.


### 10.13 POST /api/v1/predict — 200, prédiction et Grad-CAM

Exemple de scores du contrat IA §7.4 : logits internes [0,1,0], softmax brut, classe_B ; valeurs illustratives arrondies à la précision float32. Les logits ne sont pas publics.

```json
{
  "request_id": "toy-predict",
  "api_version": "1.2",
  "research_only": true,
  "status": "ok",
  "prediction_status": "ok",
  "model_version": "toy-model-b-v1",
  "mapping_version": "toy-map-v1",
  "preprocess_version": "toy-pre-v1",
  "promotion_level": "limited_demo",
  "plan": "B",
  "deferred_experiments": [
    "E3",
    "E4",
    "E5"
  ],
  "scores": [
    {
      "class_index": 0,
      "class_label": "classe_A",
      "score": 0.21194156
    },
    {
      "class_index": 1,
      "class_label": "classe_B",
      "score": 0.57611688
    },
    {
      "class_index": 2,
      "class_label": "classe_C",
      "score": 0.21194156
    }
  ],
  "predicted_class": "classe_B",
  "predicted_index": 1,
  "score_method": "softmax",
  "abstention_reason": null,
  "warning": "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique.",
  "coordinate_convention": "xy_pixel_edges",
  "reference_frame": "canonical_display",
  "geometry": {
    "raw_hw": [
      2,
      4
    ],
    "canonical_hw": [
      2,
      4
    ],
    "model_hw": [
      224,
      224
    ],
    "raw_to_canonical": [
      [
        1,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "canonical_to_model": [
      [
        112,
        0,
        -112
      ],
      [
        0,
        112,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "model_valid_rect": [
      0,
      0,
      224,
      224
    ],
    "canonical_valid_rect": [
      1,
      0,
      3,
      2
    ],
    "operations": [
      {
        "kind": "resize",
        "input_hw": [
          2,
          4
        ],
        "output_hw": [
          224,
          448
        ],
        "matrix": [
          [
            112,
            0,
            0
          ],
          [
            0,
            112,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": null
      },
      {
        "kind": "crop",
        "input_hw": [
          224,
          448
        ],
        "output_hw": [
          224,
          224
        ],
        "matrix": [
          [
            1,
            0,
            -112
          ],
          [
            0,
            1,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": [
          112,
          0,
          336,
          224
        ]
      }
    ],
    "interpolation": "bilinear",
    "align_corners": false
  },
  "canonical_image": {
    "media_type": "image/png",
    "encoding": "base64",
    "hw": [
      2,
      4
    ],
    "channels": 1,
    "bit_depth": 8,
    "byte_length": 75,
    "data_base64": "iVBORw0KGgoAAAANSUhEUgAAAAQAAAACCAAAAABawyK/AAAAEklEQVR4nGNgcGg4wKCQsOABAA3KA4HW9rITAAAAAElFTkSuQmCC"
  },
  "gradcam": {
    "status": "ok",
    "class_index": 1,
    "class_label": "classe_B",
    "heatmap": {
      "encoding": "base64",
      "dtype": "float32",
      "byte_order": "little",
      "order": "C",
      "shape": [
        2,
        4
      ],
      "byte_length": 32,
      "data_base64": "AAAAAAAAAAAAAIA+AAAAAAAAAAAAAEA/AACAPwAAAAA="
    },
    "valid_mask": {
      "encoding": "base64",
      "dtype": "uint8",
      "logical_dtype": "bool",
      "order": "C",
      "shape": [
        2,
        4
      ],
      "byte_length": 8,
      "data_base64": "AAEBAAABAQA="
    },
    "error_code": null,
    "reason": null,
    "warning": "Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation."
  }
}
```


### 10.14 POST /api/v1/predict — 200 partial, CAM_CONSTANT

La prédiction, les pixels canoniques et leur géométrie restent valides. Pas de carte de zéros substituée.

```json
{
  "request_id": "toy-partial",
  "api_version": "1.2",
  "research_only": true,
  "status": "partial",
  "prediction_status": "ok",
  "model_version": "toy-model-b-v1",
  "mapping_version": "toy-map-v1",
  "preprocess_version": "toy-pre-v1",
  "promotion_level": "limited_demo",
  "plan": "B",
  "deferred_experiments": [
    "E3",
    "E4",
    "E5"
  ],
  "scores": [
    {
      "class_index": 0,
      "class_label": "classe_A",
      "score": 0.21194156
    },
    {
      "class_index": 1,
      "class_label": "classe_B",
      "score": 0.57611688
    },
    {
      "class_index": 2,
      "class_label": "classe_C",
      "score": 0.21194156
    }
  ],
  "predicted_class": "classe_B",
  "predicted_index": 1,
  "score_method": "softmax",
  "abstention_reason": null,
  "warning": "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique.",
  "coordinate_convention": "xy_pixel_edges",
  "reference_frame": "canonical_display",
  "geometry": {
    "raw_hw": [
      2,
      4
    ],
    "canonical_hw": [
      2,
      4
    ],
    "model_hw": [
      224,
      224
    ],
    "raw_to_canonical": [
      [
        1,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "canonical_to_model": [
      [
        112,
        0,
        -112
      ],
      [
        0,
        112,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "model_valid_rect": [
      0,
      0,
      224,
      224
    ],
    "canonical_valid_rect": [
      1,
      0,
      3,
      2
    ],
    "operations": [
      {
        "kind": "resize",
        "input_hw": [
          2,
          4
        ],
        "output_hw": [
          224,
          448
        ],
        "matrix": [
          [
            112,
            0,
            0
          ],
          [
            0,
            112,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": null
      },
      {
        "kind": "crop",
        "input_hw": [
          224,
          448
        ],
        "output_hw": [
          224,
          224
        ],
        "matrix": [
          [
            1,
            0,
            -112
          ],
          [
            0,
            1,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": [
          112,
          0,
          336,
          224
        ]
      }
    ],
    "interpolation": "bilinear",
    "align_corners": false
  },
  "canonical_image": {
    "media_type": "image/png",
    "encoding": "base64",
    "hw": [
      2,
      4
    ],
    "channels": 1,
    "bit_depth": 8,
    "byte_length": 75,
    "data_base64": "iVBORw0KGgoAAAANSUhEUgAAAAQAAAACCAAAAABawyK/AAAAEklEQVR4nGNgcGg4wKCQsOABAA3KA4HW9rITAAAAAElFTkSuQmCC"
  },
  "gradcam": {
    "status": "unavailable",
    "class_index": 1,
    "class_label": "classe_B",
    "heatmap": null,
    "valid_mask": null,
    "error_code": "CAM_CONSTANT",
    "reason": "IA_XAI_UNAVAILABLE",
    "warning": "Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation."
  }
}
```


### 10.15 POST /api/v1/predict — 200 partial, limite de réponse

Limite HTTP seule, code IA null ; la réponse de base doit elle-même respecter le plafond.

```json
{
  "request_id": "toy-response-limit",
  "api_version": "1.2",
  "research_only": true,
  "status": "partial",
  "prediction_status": "ok",
  "model_version": "toy-model-b-v1",
  "mapping_version": "toy-map-v1",
  "preprocess_version": "toy-pre-v1",
  "promotion_level": "limited_demo",
  "plan": "B",
  "deferred_experiments": [
    "E3",
    "E4",
    "E5"
  ],
  "scores": [
    {
      "class_index": 0,
      "class_label": "classe_A",
      "score": 0.21194156
    },
    {
      "class_index": 1,
      "class_label": "classe_B",
      "score": 0.57611688
    },
    {
      "class_index": 2,
      "class_label": "classe_C",
      "score": 0.21194156
    }
  ],
  "predicted_class": "classe_B",
  "predicted_index": 1,
  "score_method": "softmax",
  "abstention_reason": null,
  "warning": "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique.",
  "coordinate_convention": "xy_pixel_edges",
  "reference_frame": "canonical_display",
  "geometry": {
    "raw_hw": [
      2,
      4
    ],
    "canonical_hw": [
      2,
      4
    ],
    "model_hw": [
      224,
      224
    ],
    "raw_to_canonical": [
      [
        1,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "canonical_to_model": [
      [
        112,
        0,
        -112
      ],
      [
        0,
        112,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "model_valid_rect": [
      0,
      0,
      224,
      224
    ],
    "canonical_valid_rect": [
      1,
      0,
      3,
      2
    ],
    "operations": [
      {
        "kind": "resize",
        "input_hw": [
          2,
          4
        ],
        "output_hw": [
          224,
          448
        ],
        "matrix": [
          [
            112,
            0,
            0
          ],
          [
            0,
            112,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": null
      },
      {
        "kind": "crop",
        "input_hw": [
          224,
          448
        ],
        "output_hw": [
          224,
          224
        ],
        "matrix": [
          [
            1,
            0,
            -112
          ],
          [
            0,
            1,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": [
          112,
          0,
          336,
          224
        ]
      }
    ],
    "interpolation": "bilinear",
    "align_corners": false
  },
  "canonical_image": {
    "media_type": "image/png",
    "encoding": "base64",
    "hw": [
      2,
      4
    ],
    "channels": 1,
    "bit_depth": 8,
    "byte_length": 75,
    "data_base64": "iVBORw0KGgoAAAANSUhEUgAAAAQAAAACCAAAAABawyK/AAAAEklEQVR4nGNgcGg4wKCQsOABAA3KA4HW9rITAAAAAElFTkSuQmCC"
  },
  "gradcam": {
    "status": "unavailable",
    "class_index": 1,
    "class_label": "classe_B",
    "heatmap": null,
    "valid_mask": null,
    "error_code": null,
    "reason": "RESPONSE_LIMIT",
    "warning": "Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation."
  }
}
```


### 10.16 POST /api/v1/predict — 200, include_gradcam=false

Aucun calcul XAI, aucun payload XAI.

```json
{
  "request_id": "toy-no-cam",
  "api_version": "1.2",
  "research_only": true,
  "status": "ok",
  "prediction_status": "ok",
  "model_version": "toy-model-b-v1",
  "mapping_version": "toy-map-v1",
  "preprocess_version": "toy-pre-v1",
  "promotion_level": "limited_demo",
  "plan": "B",
  "deferred_experiments": [
    "E3",
    "E4",
    "E5"
  ],
  "scores": [
    {
      "class_index": 0,
      "class_label": "classe_A",
      "score": 0.21194156
    },
    {
      "class_index": 1,
      "class_label": "classe_B",
      "score": 0.57611688
    },
    {
      "class_index": 2,
      "class_label": "classe_C",
      "score": 0.21194156
    }
  ],
  "predicted_class": "classe_B",
  "predicted_index": 1,
  "score_method": "softmax",
  "abstention_reason": null,
  "warning": "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique.",
  "coordinate_convention": "xy_pixel_edges",
  "reference_frame": "canonical_display",
  "geometry": {
    "raw_hw": [
      2,
      4
    ],
    "canonical_hw": [
      2,
      4
    ],
    "model_hw": [
      224,
      224
    ],
    "raw_to_canonical": [
      [
        1,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "canonical_to_model": [
      [
        112,
        0,
        -112
      ],
      [
        0,
        112,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "model_valid_rect": [
      0,
      0,
      224,
      224
    ],
    "canonical_valid_rect": [
      1,
      0,
      3,
      2
    ],
    "operations": [
      {
        "kind": "resize",
        "input_hw": [
          2,
          4
        ],
        "output_hw": [
          224,
          448
        ],
        "matrix": [
          [
            112,
            0,
            0
          ],
          [
            0,
            112,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": null
      },
      {
        "kind": "crop",
        "input_hw": [
          224,
          448
        ],
        "output_hw": [
          224,
          224
        ],
        "matrix": [
          [
            1,
            0,
            -112
          ],
          [
            0,
            1,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": [
          112,
          0,
          336,
          224
        ]
      }
    ],
    "interpolation": "bilinear",
    "align_corners": false
  },
  "canonical_image": {
    "media_type": "image/png",
    "encoding": "base64",
    "hw": [
      2,
      4
    ],
    "channels": 1,
    "bit_depth": 8,
    "byte_length": 75,
    "data_base64": "iVBORw0KGgoAAAANSUhEUgAAAAQAAAACCAAAAABawyK/AAAAEklEQVR4nGNgcGg4wKCQsOABAA3KA4HW9rITAAAAAElFTkSuQmCC"
  },
  "gradcam": {
    "status": "not_requested",
    "class_index": null,
    "class_label": null,
    "heatmap": null,
    "valid_mask": null,
    "error_code": null,
    "reason": "CLIENT_DISABLED",
    "warning": "Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation."
  }
}
```


### 10.17 POST /api/v1/predict — 200, abstention P1

Hypothèse C de §10.7 : logits [0,1,0], T=2, max≈0,452 inférieur à 0,5 ; classe/index null, scores conservés. Aucun Grad-CAM ciblé ni diagnostic. Le seuil n’est pas une valeur recommandée.

```json
{
  "request_id": "toy-abstain",
  "api_version": "1.2",
  "research_only": true,
  "status": "ok",
  "prediction_status": "abstained",
  "model_version": "toy-model-c-v1",
  "mapping_version": "toy-map-v1",
  "preprocess_version": "toy-pre-v1",
  "promotion_level": "complete_mvp",
  "plan": "C",
  "deferred_experiments": [
    "E4",
    "E5"
  ],
  "scores": [
    {
      "class_index": 0,
      "class_label": "classe_A",
      "score": 0.27406862
    },
    {
      "class_index": 1,
      "class_label": "classe_B",
      "score": 0.45186276
    },
    {
      "class_index": 2,
      "class_label": "classe_C",
      "score": 0.27406862
    }
  ],
  "predicted_class": null,
  "predicted_index": null,
  "score_method": "temperature_softmax",
  "abstention_reason": "Score maximal inférieur au seuil validé de service.",
  "warning": "Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique.",
  "coordinate_convention": "xy_pixel_edges",
  "reference_frame": "canonical_display",
  "geometry": {
    "raw_hw": [
      2,
      4
    ],
    "canonical_hw": [
      2,
      4
    ],
    "model_hw": [
      224,
      224
    ],
    "raw_to_canonical": [
      [
        1,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "canonical_to_model": [
      [
        112,
        0,
        -112
      ],
      [
        0,
        112,
        0
      ],
      [
        0,
        0,
        1
      ]
    ],
    "model_valid_rect": [
      0,
      0,
      224,
      224
    ],
    "canonical_valid_rect": [
      1,
      0,
      3,
      2
    ],
    "operations": [
      {
        "kind": "resize",
        "input_hw": [
          2,
          4
        ],
        "output_hw": [
          224,
          448
        ],
        "matrix": [
          [
            112,
            0,
            0
          ],
          [
            0,
            112,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": null
      },
      {
        "kind": "crop",
        "input_hw": [
          224,
          448
        ],
        "output_hw": [
          224,
          224
        ],
        "matrix": [
          [
            1,
            0,
            -112
          ],
          [
            0,
            1,
            0
          ],
          [
            0,
            0,
            1
          ]
        ],
        "rect_xyxy": [
          112,
          0,
          336,
          224
        ]
      }
    ],
    "interpolation": "bilinear",
    "align_corners": false
  },
  "canonical_image": {
    "media_type": "image/png",
    "encoding": "base64",
    "hw": [
      2,
      4
    ],
    "channels": 1,
    "bit_depth": 8,
    "byte_length": 75,
    "data_base64": "iVBORw0KGgoAAAANSUhEUgAAAAQAAAACCAAAAABawyK/AAAAEklEQVR4nGNgcGg4wKCQsOABAA3KA4HW9rITAAAAAElFTkSuQmCC"
  },
  "gradcam": {
    "status": "not_applicable",
    "class_index": null,
    "class_label": null,
    "heatmap": null,
    "valid_mask": null,
    "error_code": null,
    "reason": "PREDICTION_ABSTAINED",
    "warning": "Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation."
  }
}
```


### 10.18 Erreur HTTP 400 — FILE_MISSING



```json
{
  "request_id": "toy-error-400",
  "api_version": "1.2",
  "error": {
    "code": "FILE_MISSING",
    "message": "Choisir un fichier autorisé non vide.",
    "retryable": false
  }
}
```


### 10.19 Erreur HTTP 403 — UPLOAD_FORBIDDEN



```json
{
  "request_id": "toy-error-403",
  "api_version": "1.2",
  "error": {
    "code": "UPLOAD_FORBIDDEN",
    "message": "Seuls les fichiers autorisés sont acceptés.",
    "retryable": false
  }
}
```


### 10.20 Erreur HTTP 413 — INPUT_TOO_LARGE



```json
{
  "request_id": "toy-error-413",
  "api_version": "1.2",
  "error": {
    "code": "INPUT_TOO_LARGE",
    "message": "Fichier au-delà des limites du service.",
    "retryable": false
  }
}
```


### 10.21 Erreur HTTP 415 — INPUT_FORMAT



```json
{
  "request_id": "toy-error-415",
  "api_version": "1.2",
  "error": {
    "code": "INPUT_FORMAT",
    "message": "Format non pris en charge.",
    "retryable": false
  }
}
```


### 10.22 Erreur HTTP 422 — INPUT_DOMAIN



```json
{
  "request_id": "toy-error-422",
  "api_version": "1.2",
  "error": {
    "code": "INPUT_DOMAIN",
    "message": "Entrée non admissible dans ce périmètre.",
    "retryable": false
  }
}
```


### 10.23 Erreur HTTP 429 — TOO_MANY_REQUESTS



```json
{
  "request_id": "toy-error-429",
  "api_version": "1.2",
  "error": {
    "code": "TOO_MANY_REQUESTS",
    "message": "Service occupé, réessayer ultérieurement.",
    "retryable": true
  }
}
```


### 10.24 Erreur HTTP 500 — INTERNAL_ERROR

Pour 504, exemple seulement si la passerelle normalise le corps ; pour 500, aucune prédiction ni carte.

```json
{
  "request_id": "toy-error-500",
  "api_version": "1.2",
  "error": {
    "code": "INTERNAL_ERROR",
    "message": "Une erreur interne empêche l’analyse.",
    "retryable": false
  }
}
```


### 10.25 Erreur HTTP 503 — MODEL_UNAVAILABLE



```json
{
  "request_id": "toy-error-503",
  "api_version": "1.2",
  "error": {
    "code": "MODEL_UNAVAILABLE",
    "message": "Modèle indisponible dans ce périmètre.",
    "retryable": false
  }
}
```


### 10.26 Erreur HTTP 504 — GATEWAY_TIMEOUT

Pour 504, exemple seulement si la passerelle normalise le corps ; pour 500, aucune prédiction ni carte.

```json
{
  "request_id": "toy-error-504",
  "api_version": "1.2",
  "error": {
    "code": "GATEWAY_TIMEOUT",
    "message": "Délai de réponse dépassé.",
    "retryable": true
  }
}
```

## 11. Plan de vérification future (aucun test technique exécuté)

Les scénarios suivants sont des spécifications de recette, non des résultats. G11 prépare routes et validation, G12 le Viewer, G13 la sécurité et les tests, G14 le déploiement, G15 la documentation. L'exécution attend la clôture de préparation, l'audit et la confirmation J1. Fixtures techniques séparées du moteur réel ; aucun test final scientifique utilisé pour choisir la recette ou le modèle. Les assertions interchamps utilisent les versions et tolérances effectivement approuvées. Les preuves de promotion sont contrôlées avec M2, M1 et l'évaluateur habilité, pas produites par une requête web.

| ID | Scénario futur | Résultat attendu / preuve | Responsable |
|---|---|---|---|
| API-T01 | Inventaire OpenAPI et méthodes | Exactement les six opérations métier ; paramètres et schemas §5 ; pas de nouvelle route obligatoire | M3 |
| API-T02 | Health avec modèle absent | 200 health, aucune lecture Data ni forward | M3 |
| API-T03 | Readiness sans modèle, bundle non promu ou capacité canonique non démontrée | 503 ReadyResponse ; aucun mock/promesse ; raison publique correcte | M2/M3 |
| API-T04 | Release valide, politique autorisée, capacité XAI et exemple si nécessaire | 200 readiness ; identité et flags réels, instantané cohérent | M2/M3 |
| API-T05 | Révocation de droit, digest invalide, modèle retiré ou XAI structurellement indisponible | Non ready, predict bloqué, metadata non autorisée non publiée | M1/M2/M3 |
| API-T06 | Model-info pour bundle vérifié | Clés allowlist, class_order exact, méthode/température/seuil/réf réels et profil web exact | M2/M3 |
| API-T07 | Metrics sans release ni chiffres communicables | 200 not_available, null, aucun zéro inventé | M3 |
| API-T08 | Métriques measured avec classes désordonnées, matrice non K×K, supports ou N incompatibles | Refus de projection/bundle incohérent ; aucun recalcul scientifique | M2/M3 |
| API-T09 | Six statuts d'évaluation, motifs et valeurs nulles | Correspondance §5.4 ; non measured sans chiffres ; withheld non assimilé à not_evaluated | M2/M3 |
| API-T10 | Scoring mixte brut/calibré sur val et tests | Clé unique incluant méthode, T et calibration_ref liés, rapports alignés aux mêmes cas | M2/M3 |
| API-T11 | Calibration ou seuil ajusté sur test, rapport absent, T invalide | Pas de promotion ; aucune réparation ou substitution au runtime | M2 |
| API-T12 | Catalogue vide, ID dupliqué, format/droit non conforme, entrée retirée | Vide explicite ou refus sûr ; aucune image/metadata interdite | M1/M3 |
| API-T13 | Catalogue autorisé, upload du même exemple en mode exemples seuls | Octets autorisés exacts ; toute modification non autorisée rejetée | M1/M3 |
| API-T14 | Fichier absent/vide, multipart tronqué, parts en double, champ inconnu | 400 contractuel sans fuite ; pas de forward | M3 |
| API-T15 | include_gradcam vrai/faux/omis ; valeur invalide ; injection class_index | Défaut true ; false sans XAI ; 422 option invalide ; refus champ inconnu | M3 |
| API-T16 | PNG/JPEG admis, MIME/extension incohérents, signature non admise | Admission sur preuve ; 415 si incohérence, 400 si corrompu selon §7 | M2/M3 |
| API-T17 | DICOM P1 désactivé puis profil activé (si approuvé), syntaxes admises/interdites, multiframe | P0 sans DICOM ; activation uniquement après preuves ; erreurs exactes, aucune anonymisation supposée | M1/M2/M3 |
| API-T18 | Corps sans Content-Length, dépassement multipart, longueur mensongère | Lecture bornée ; 413 ou rejet syntaxique, cleanup même si interrompu | M3 |
| API-T19 | Octets, H/W, pixels, decoded_bytes : limite−1/limite/limite+1 ; overflow | Contrôle avant allocation risquée et après decode ; dépassement 413, pas de resize de contournement | M2/M3 |
| API-T20 | Image compressée hostile, EXIF/tags, données privées et fichier déguisé | Refus sûr/purge, aucun champ sensible dans logs, aucun accès réseau ni fichier arbitraire | M1/M2/M3 |
| API-T21 | Même image admissible Data/web, même version et politique | Recette déterministe commune, parité tensor/geometry selon tolérance M2 ; aucun preprocessing concurrent | M2 |
| API-T22 | Rendu CanonicalDisplay lié à PreparedImage selon IA V1.2 | Raster exact avant géométrie modèle ; Hc/Wc, contexte et absence mutation tensor vérifiés | M2/M3 |
| API-T23 | Orientation, resize, letterbox, crop, opérations identité | Matrices, tailles, rectangles demi-ouverts, repère centres/bords et composition conformes IA §6.3 | M2/M3 |
| API-T24 | Masque couvrant crop/padding ; test raster asymétrique | Alignement de la carte, zones non couvertes transparentes, pas de confusion x/y ou H/W | M2/M3 |
| API-T25 | Base64 exact, octets float32 little-endian et bool 0/1 | Round-trip bits et masque exacts ; dimensions et longueurs calculées sans overflow | M3 |
| API-T26 | Base64 invalide, NaN/Inf, masque 2, transpose ou longueur discordante | Aucune carte affichée ; défaut isolé XAI partiel seulement si base sûre, sinon erreur entière | M2/M3 |
| API-T27 | PredictionResult softmax ; ordre K, tie-break, scores numériques et somme | Projection exacte, prédiction et index IA conservés, pas de recalcul UI/backend | M2/M3 |
| API-T28 | Temperature_softmax T valide, seuil inférieur/égal/supérieur au max | Méthode exacte ; abstention seulement max<seuil si activée, null des deux champs classe/index, scores conservés | M2/M3 |
| API-T29 | NaN/logits non finis, K incohérent, classe/index incorrects, mauvais contexte | 500 sans prédiction ; blocage si défaut structurel | M2/M3 |
| API-T30 | CAM_CONSTANT, CAM_GRADIENT, CAM_GEOMETRY isolé, CAM_FAILED | 200 partial, classe cible conservée, carte/masque null, code IA fidèle | M2/M3 |
| API-T31 | Erreur geometry de base, CONTEXT_MISMATCH ou release différente | 500 entier ; jamais réponse partielle contenant résultat mélangé | M2/M3 |
| API-T32 | Écart parité logits XAI sans mismatch d'identité | CAM_FAILED partiel seulement si M2 atteste prédiction fiable ; aucun overlay | M2/M3 |
| API-T33 | XAI non demandée ou abstention | 200 ok, not_requested/not_applicable, aucun forward XAI ; option false prioritaire | M2/M3 |
| API-T34 | Réponse complète dépasse plafond, réponse de base admissible | 200 partial RESPONSE_LIMIT ; aucune quantification/réduction silencieuse ; base elle-même hors plafond ⇒ 503 | M3 |
| API-T35 | Toutes les erreurs IA §9, stage, contexte ; erreurs HTTP et proxy | Table §7 exhaustive, JSON public stable, aucun détail sensible ; erreurs hors ligne non appelées | M2/M3 |
| API-T36 | Deux forwards ordinaires en parallèle avec capture CAM | Tous forwards concernés protégés pendant fenêtre hooks/graphes ; aucune capture croisée, même avec annulation | M2/M3 |
| API-T37 | Exception, timeout, déconnexion durant hooks, graphes ou sérialisation | Cleanup confirmé avant relâchement de garde, purge, pas de thread encore actif sur modèle réutilisé | M2/M3 |
| API-T38 | Charge et OOM admission/prédiction/XAI | Limites bornées, 429/503 ou partiel isolé selon §7 ; pas de faux ready après perte d'état sûr | M2/M3 |
| API-T39 | Changement atomique de release pendant requête et retrait des droits | Instantané unique ; aucune fusion de versions ; droits revérifiés avant émission | M2/M3 |
| API-T40 | Vérification des six artefacts, checksums, provenance, chargeur sûr | Bundle non fiable jamais chargé ; aucun accès tests/manifests privés ou réseau en serve | M2/M3 |
| API-T41 | limited_demo A/B/C et E4 hors A ou sans dépendances | Gates communs obligatoires ; E4 rejeté hors A ; liste reports complète ; aucun mock promu | M1/M2/M3 |
| API-T42 | complete_mvp A avec E4 ou E5 absent, B sans externe, C sans repli approuvé | Aucun niveau complet inéligible ; C valide seulement au périmètre accepté avec E4/E5 deferred | M1/M2/M3 |
| API-T43 | Métriques obligatoires withheld/invalidated/non mesurées | Aucun gate complet satisfait par ces statuts ; aucune fuite de chiffres ni rétrogradation automatique | M1/M2/M3 |
| API-T44 | Mock flag actif ou toy IDs dans release | Refus de promotion et de démarrage release ; environnement test isolé | M2/M3 |
| API-T45 | Viewer responsive, zoom, opacité, switch carte, réponse tardive/obsolète | Un repère canonique commun ; pas de données de la requête précédente ; états partiel/abstention lisibles | M3 |
| API-T46 | Données et headers de confidentialité, CORS, cache, logs, fichiers temporaires | Pas d'upload persistant, aucune donnée privée dans logs/cache/URL ; purge succès/échec/annulation | M3 |
| API-T47 | Docker local, profile CPU, verrouillage des dépendances, absence d'accès aux zones privées | Reproductibilité et budget vérifiés sur machines réelles ; aucune acquisition implicite de poids | M2/M3 |
| API-T48 | Mesures taille réponse, RSS/VRAM, concurrence, latence, disque | Seuils argumentés à partir de mesures futures ; 0 DH/100 Go maintenus, pas de garantie avant preuve | M1/M2/M3 |
| API-T49 | Frontend recevant JSON invalide, HTML proxy, erreur 503, changement d'identité | Affichage erreur contractuelle, abandon overlay/résultat obsolète ; aucune prédiction inventée | M3 |
| API-T50 | Mise en ligne envisagée : droits de destination, HTTPS, limites et admission exemples seuls | Mise en ligne uniquement après validation explicite des preuves, sinon Docker local ; pas d'envoi de données privées | M1/M2/M3 |

Chaque scénario produit ultérieurement : environnement/version, entrée autorisée, résultat attendu, sortie observée, preuve non sensible, verdict pass/fail/blocked/not_run, responsable et date. À ce jour **50/50 not_run** ; aucun test applicatif, modèle, serveur ou conteneur exécuté. Les seuls contrôles accomplis lors de cette rédaction sont des contrôles documentaires de texte, de syntaxe JSON et de conservation du STATUS.

## 12. Matrice de conformité et critères d'acceptation

### 12.1 Confrontation normative, point par point

Les références renvoient aux sections des fichiers originaux identifiés au §0. « Aligné » qualifie la spécification écrite, pas une implémentation ni un test réussi. Les adaptations HTTP ont été approuvées ; rédaction finale conjointe validée.

| Demande | Source normative et passage précis | Résultat de confrontation et correction V1.2 | Localisation / état |
|---|---|---|---|
| 1. PredictionResult | IA §4 (logits/scores), §§7.1–7.2 (PreparedImage, ClassScore, PredictionResult), §7.4 (exemple), §10.2 (ScoringConfig) ; G08 §§3.6–3.8, 7.2 | Noms et types IA conservés, `prediction_status` projection du status IA distinct du statut HTTP, logits/context privés, classes K et ordre mapping, méthode et abstention nullabilité exacte. Pas de seuil recalculé. | §§1.2, 3.3, 4.4, 5.1–5.3, 10.13–17 ; aligné documentairement |
| 2. Geometry | IA §6.3 (Geometry, GeometryOp), §7.1, §7.3, §10.3 (géométrie et xy_pixel_edges) ; G09 §§4.7–4.9, 7.1 | Matrices/rectangles/tailles/ops exacts, coords de bords et ordre H,W, masque fourni par IA. Suppression des conventions concurrentes V1.0. | §§4.2–4.3, 5.3, 8, 10.12–17 ; aligné, tolérances à confirmer |
| 3. Canonique affichable | IA V1.2 §§6.3,7.1,7.1.2,7.4 ; G09 §§4.7,7.1 ; G10 V1.1 §§5,7.2 | AV-API-01 approuvé, CanonicalDisplay obligatoire, aucune seconde recette ; lien contexte et géométrie, PNG affichage uniquement | §4.1 ; intégré, preuve opérationnelle future |
| 4. Transport CAM/masque | IA §§7.3, 7.4 (float32, bool, dimensions canoniques) ; §9 ; G09 §§4.6–4.9, 7.1–7.4 | Float32 LE row-major Base64 et masque uint8 0/1 exacts ; null si indisponible ; aucune quantification PNG ; plafond réponse et absence de cache. | §§4.2, 4.5, 5.3, 6.3 ; convention HTTP approuvée, mesures futures |
| 5. MetricsResponse | IA §10.4 (MetricEntry, EvaluationScoring, CalibrationReport, AbstentionReport), §10.5 (rights), §§12.1–12.1.1 ; G08 §§4, 7.2, 9.2, 9.7 | Six statuts exacts, méthode par ligne, agrégats et classe/efficients, nullables, dates, rapports liés et droits par audience. Pas d'accès Data ni calcul backend. | §§3.4, 5.4, 9.1–9.2, 10.5–9 ; aligné, projection publique proposée |
| 6. Erreurs | IA V1.2 §§7.1.2,7.3,9 ; G10 V1.1 §§9.5,13,14 | CAM_FAILED isolé partiel ; CONTEXT_MISMATCH 500 entier ; rendu absent interdit en 200 ; aucun code IA ajouté | §§4.1,4.5,7 ; correction G10 intégrée |
| 7. Promotion | IA §§10.5, 12.1, 12.1.1, 12.3 ; G10 §§3.5, 7.5, 9.6 ; 03 §§5–6 ; P3-1–6 | Gates communs réels ; E4 seulement A et dépendances ; complete A sans reports, B E4 reportée et externe mesuré, C E4/E5 différés avec repli approuvé et test interne. Mock/fixture sans niveau. | §§3.2, 9.1–9.3, 10 ; aligné, preuves futures |
| 8. Concurrence | IA §7.3 et §8 ; G09 §§7.3–7.4 ; G10 §9.5 ; 04 §§9.1, 11 | Garde par instance/release couvrant tous les forwards concernés, pas seulement hooks ; cleanup avant unlock et protection état du modèle. | §6.4, API-T36–39 ; convention d'implémentation future, mesures à confirmer |
| 9. Limites Web | IA §§6.2.1, 7.1 (DecodePolicy), 10.3 (DecodeLimits) ; Data §§8–9 ; 02 §§8–9 ; 04 §9.1 | web_limits autoritaires distinctes data_limits ; contrôles octets/pixels/dimensions/allocation ; plafonds multipart/réponse en plus ; aucun chiffre de démo promu. | §§3.3, 5.1, 6 ; valeurs effectives à approuver après mesures |
| 10. Schémas, JSON, tests | IA §§6–7, 9–10 ; 02 §6.2 ; 05 §6.3 ; Index §§4.3–4.4 | Schémas conceptuels complets des 6 routes, OpenAPI 3.1, exemples de réponse et erreurs, invariants et 50 scénarios non exécutés. | §§3–7, 10–11 ; contrôles documentaires seulement |
| 11. Périmètre, 38 décisions | DECISIONS consolidé D01–10/A02-01–07/P3-1–6/T04-01–08/S05-01–07 ; 01 §§6,10,13 + avenant ; 02 §6.2 ; 05 §§2,4,6.2–6.3 ; Index §§4–5 ; STATUS clôture S6.12 | Six routes, aucun nouveau service, six artefacts, 0 DH/100 Go, Docker local, en ligne conditionnelle, P0/P1 inchangés. Aucun entraînement ni opération Data. | §§0–3, 9 ; décisions et sources non concernées préservées |
| Suivi historique | STATUS original S6.12, dernière section « validation finale G10 et clôture documentaire » ; fiche C01 et G04 §15 | Ajout seul du nouveau journal S6.13 au STATUS S6.13 V1.1 livré (préfixe exact) ; historique S6.12 récupéré préservé. Copie G04 retrouvée encore non corrigée sur C01 : vérification maintenue ouverte. | STATUS ; contrôle préfixe textuel, pas certification binaire de la source originale |

### 12.2 Critères de validation documentaire de S6.13

| ID | Condition | État |
|---|---|---|
| API-D01 | Versions de référence et hiérarchie identifiées, 38 décisions préservées | Texte confronté ; changements limités à IA V1.2/G10 V1.1/API ; Git réel non inspecté |
| API-D02 | Les six routes seules et tous leurs schemas/erreurs/exemples spécifiés | Rédigé ; revue M3/M2 requise |
| API-D03 | Projection IA explicite, Geometry et CAM sans perte, aucun preprocessing parallèle | Conventions HTTP approuvées ; rédaction conjointe validée |
| API-D04 | Sortie canonique disponible par interface validée | AV-API-01 approuvé, intégré IA V1.2 ; preuve opérationnelle future |
| API-D05 | Métriques, droits, promotion et concurrence conformes | Rédigé ; validation conjointe reçue, G10 corrigé ; revue individuelle à attester |
| API-D06 | Exemples JSON syntaxiquement valides, références et cas négatifs documentés | Contrôle de syntaxe documentaire uniquement ; aucun validateur Pydantic exécuté |
| API-D07 | STATUS historique conservé, journal S6.13 seul ajouté | Préfixe du STATUS livré V1.1 contrôlé octet pour octet ; limitation historique d’export Git inchangée |
| API-D08 | Approbation définitive conjointe IA V1.2 / API V1.2 / G10 V1.1 | **Validé documentairement** ; G11 autorisé par instruction explicite |

### 12.3 Critères d'acceptation opérationnels futurs (distincts de la validation du document)

Le contrat ne suffit pas à autoriser la réalisation. En réalisation seulement : (1) capacité canonique IA V1.2 validée et démontrée ; (2) parité du moteur et cohérence contextuelle attestées ; (3) release réelle autorisée et gates du plan franchis, sans mock ; (4) six opérations conformes aux schemas et erreurs sur cas normaux/limites ; (5) garde de tous forwards et cleanup vérifiés ; (6) transport numérique exact et overlay aligné ; (7) droits, limites, purge, absence de fuite et admission démontrés ; (8) métriques réelles communicables, aucun résultat inventé ; (9) Docker local reproductible et budget 0 DH/100 Go contrôlé ; (10) revue de l'équipe, recette non clinique et décision séparée d'hébergement si envisageable. Toutes ces preuves sont **non obtenues dans S6.13**. Les exigences P1 non activées ne sont pas présentées comme satisfaites ; aucun test final scientifique ne sert à optimiser le modèle.

## 13. Clôture documentaire — bilan historique de la proposition et suite

**Livrables de la proposition (historique) :** IA V1.2, API V1.2, G10 V1.1 et STATUS append-only. Data V1.1, DECISIONS, index, G01–G09 et autres guides inchangés. AV-API-01 et conventions HTTP approuvés ; rédaction finale conjointe attendue. C01 ouvert ; seuils et capacités conditionnels.

**Progression :** étape 6 = 14/19 livrables rédigés (73,7 %) et 13/19 validés (68,4 %). Index 1/1, guides 10/15 validés, contrats 3/3 rédigés dont 2/3 validés. Bloc Full Stack 1/6 rédigé, 0/6 validé. Préparation globale 5/11 validées (45,5 %, hors étape 0). Après validation définitive API : 14/19 validés. Aucun Go opérationnel.

**Prompt suivant (après lecture et validation finale conjointe) :**

> Je valide définitivement IA V1.2, API V1.2 et G10 V1.1 sur le plan documentaire. Actualise STATUS sans modifier son historique et passe uniquement à G11 selon l’index et les contrats validés. Maintiens C01 ouvert, les 38 décisions et les contraintes. Aucune installation, acquisition, implémentation, exécution technique ou entraînement.

Rester à S6.13 jusqu’à validation définitive conjointe. Aucun passage automatique à G11.

## 14. Matrice ciblée de la révision AV-API-01

| Exigence | Source normative / guide vérifié | État documentaire et contrôle futur |
|---|---|---|
| Frontière Data | Data V1.1 §9 ; IA V1.2 §3.2 | Triplet et sept clés inchangés ; aucune sortie d'affichage obligatoire dans Dataset. MC01/09. |
| Production canonique | IA V1.2 §§6.3,7.1,7.1.2 ; G10 V1.1 §§5,7.2 ; API §§1.2,4.1 | Même passage, non nullable, immuable et borné ; MC09–14, API-T22. |
| Précision/transport | IA V1.2 §§7.1.2,7.3 ; G09 §§4.6–4.9,7.1–7.4 ; API §§4.2–4.5 | PNG 8 bits affichage uniquement ; tensor/CAM float32, masque bool, Base64 LE/0–1. G09 inchangé : il rappelle les champs consommés par XAI et n'interdit pas le champ additif ; références historiques IA V1.1 restent valables pour ces invariants. |
| Erreurs XAI | IA §9 ; G09 §14 ; G10 V1.1 §§9.5,13,14 ; API §7 | CAM_FAILED isolé partiel ; CONTEXT_MISMATCH 500 entier. G09 distingue déjà le rattachement invalide et l'échec isolé. |
| Schémas/versions | IA §§10–12 ; Data §9 ; API §§2,5,10 | Data contract et artifact schema restent 1.1 ; model_contract_version et api_version 1.2 ; major URI v1 ; aucune version de modèle/recette fixée. |
| Droits/ressources/promotion | DECISIONS 38 ; IA §§6.2.1,10.5,12.1.1 ; API §§6,9 | Six endpoints, six artefacts, plans A/B/C, 0 DH/100 Go et Docker local inchangés. Pas de mock promu ; preuves futures. |
| Historique | STATUS S6.13 V1.1 ; fiche C01 et G04 §15 | Append-only ; C01 maintenu ouvert. |

Aucune exécution technique. La conformité porte sur les textes disponibles et les invariants ; le dépôt Git original, les droits et les performances ne sont pas vérifiés.

## 15. Validation finale conjointe S6.13 — 28 novembre 2026

Validation explicite reçue pour IA V1.2, API V1.2, G10 V1.1, AV-API-01 et matrice ciblée. Les mentions de proposition et le prompt du §13 sont historiques ; le présent journal prévaut. S6.13 clôturée, 14/19 validés à ce jalon. G11 autorisé. Aucun changement de schéma, route, artefact, convention ou preuve opérationnelle.

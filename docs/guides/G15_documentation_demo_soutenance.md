# G15 — Documentation, démonstration et soutenance | PneumoVision AI

**Version : V1.1 — corrections normatives approuvées, guide soumis à validation définitive** · S6.18 · 28 novembre 2026  
**Chemin canonique :** `docs/guides/G15_documentation_demo_soutenance.md`  
**Pilotes :** tous ; M2 coordination technique légère, M1 données/droits, M3 application/déploiement ; revue croisée et accords individuels à attester.  
**Portée :** préparation documentaire exclusivement ; aucun résultat scientifique, test logiciel, acquisition, entraînement, installation, inférence ni déploiement. Prototype de recherche, non clinique.  
**Référentiel :** 38 décisions inchangées (D01–10, A02-01–07, P3-1–6, T04-01–08, S05-01–07), étapes 01–05, index final V1.1 §5, Data V1.1, IA/API V1.2, G01–G14 validés. Les copies textuelles de l'index, 05, DECISIONS, Data, IA/API (sections normatives récupérées lors de la session précédente), G09, G13 et G14 ont été consultées ; la confrontation intégrale de tous les guides et du dépôt Git n'est pas attestée. Pour G10–G12 et étapes 01–04, les renvois contractuels et l'index déjà consultés restent applicables ; pas de prétention de nouvelle vérification intégrale. C01 ouvert : intégration dans G04 complet non vérifiée. **E/P0** essentiel ; **A** approfondissement ; **P1** conditionnel ; **P2** hors MVP. Les durées et modèles rédactionnels proposés ne sont pas des décisions nouvelles.

## 1. Objectifs et acquis mesurables

À l'issue de la future séance, chaque membre doit savoir :
- distinguer documentation fonctionnelle, technique, scientifique, preuve d'exécution et approbation ; relier une affirmation à sa source ;
- remplir README, Dataset Card, Model Card, résumé scientifique et procédure Docker en respectant les chemins et droits ;
- expliquer E1–E5, K conditionnel, la sélection sur validation, l'évaluation indépendante et les limites des scores/Grad-CAM ;
- préparer un parcours Home → Analyze → Performance → About, montrer un résultat partiel et une erreur entière sans faux résultat ;
- décider avec l'équipe si les gates autorisent une release limitée, complète ou aucune release, indépendamment de la publication ;
- défendre en trois voix les choix et les limites avec des preuves vérifiables.

Auto-évaluation future : compléter les exercices §10, répondre aux questions §11 sans support puis vérifier les modèles §9 et la matrice §17. Ne pas déclarer un acquis sur la seule lecture du guide.

## 2. Prérequis/dépendances

| Référence | À maîtriser avant G15 |
|---|---|
| 01 V1.1 et avenant, 02 V1.1 | Périmètre F01–F17, AC01–AC14 selon conditions ; architecture monolithe modulaire, local obligatoire |
| 03–04 V1.1 | Plans, critères de droits/indépendance, choix techniques et budgets |
| 05 V1.1 §§2–8 et index V1.1 §§1–7 | Arborescence, responsabilités, conventions, progression |
| G01–G04 + Data V1.1 | Pixels, droits, mapping, exclusions, groupes, gel et attestation |
| G05–G10 + IA V1.2 | Architecture, apprentissage, métriques, XAI, export et promotion |
| G11–G14 + API V1.2 | Routes et états, Viewer, preuves de recette et Docker |

Les contrats et décisions prévalent sur les anciens schémas du dossier V3. C01 : ne pas déclarer G04 corrigé sans son texte complet ; appliquer Data §9 (sept clés de metadata), pas une convention historique divergente. Toute contradiction restante suspend la partie concernée et appelle revue/avenant, non une correction silencieuse. Les autorisations, labels, ressources et résultats restent opérationnellement conditionnels. La validation de G15 ne sera ni l'audit S6.19 ni l'autorisation de réaliser.

## 3. Concepts théoriques progressifs

### 3.1 [E] Documentation comme chaîne de preuves

| Famille | Question | Support canonique / pilote |
|---|---|---|
| Fonctionnelle | Pour qui, quoi, limites, parcours ? | 01, README, M3 + tous |
| Technique | Comment les frontières fonctionnent-elles ? | 02, 05, contrats, deployment, M3 avec M1/M2 |
| Scientifique | Quelles données, méthodes, mesures, biais ? | Dataset Card M1 ; Model Card et results_summary M2 |
| Gestion | Qui a décidé, quand, pourquoi, avec quel état ? | DECISIONS et STATUS, tous, coordination M2 |

Une spécification est une promesse de comportement, un test exécuté est une observation dans un contexte, une approbation est une décision identifiable. Les trois ne sont pas interchangeables. Git est la source de vérité du code et des documents ; un commit identifie une version, pas la réussite d'une expérience. La carte de données est la fiche d'identité du corpus ; la carte modèle celle d'une version précise du modèle et de ses usages. Un rapport scientifique raconte le protocole et ses résultats, non une publicité du produit.

### 3.2 [E] Question scientifique et hypothèse

Question : à protocole comparable, un entraînement multisource compatible améliore-t-il la généralisation sur un site indépendant par rapport au développement mono-source ? Hypothèse de recherche : amélioration possible du critère préspécifié dans G08, pas une conclusion acquise. Hypothèse nulle de travail : absence d'amélioration démontrée selon ce protocole ; ne pas improviser un test statistique ni un seuil après résultats. En B/C, l'hypothèse multisource n'est pas testée par E4 ; en C, aucune validation externe. Les plans scientifiques sont indépendants de la stratégie CPU/GPU et du mode local/public.

### 3.3 [E] Données et modèles

Bronze conserve l'origine et les droits ; Silver décrit qualité et annotations sans perdre leur sens ; Gold organise les partitions gelées, sans duplication systématique de pixels. La qualité d'une classification dépend aussi des labels, de la population, du protocole et des accès, pas seulement de l'architecture. Voir G01–G04 et Data §§4–9.

CNN baseline : trois blocs Conv→ReLU→Pool, pooling global et tête à K logits. DenseNet121 : concaténation de caractéristiques, backbone officiel et tête Linear(1024,K). E2 apprend la tête, backbone et buffers BN gelés (eval) ; E3 reprend le checkpoint E2 sélectionné sur val et affine les couches autorisées ; E4 conditionnel A. Voir G05–G07, IA §§4–5,8. Un poids préentraîné non autorisé ou absent ne devient pas du transfer learning par une fixture `weights=None`.

### 3.4 [E] Évaluation et explicabilité

La validation sert aux choix ; les tests réservés servent à l'évaluation après gel. Une accuracy élevée peut masquer une classe rare ; macro-F1, rappels par classe, spécificité, matrice et ROC-AUC OVR si définissable apportent des perspectives complémentaires. G08 fixe le protocole, les effectifs, mesures non définies, comparaison et éventuels IC. L'analyse d'erreurs doit distinguer erreurs de label, projection, qualité, dérive de source, sous-groupes et confusions de classes ; ne pas attribuer de cause médicale sans preuve. Grad-CAM indique des régions contribuant au logit cible selon une méthode, pas une segmentation ni une validation anatomopathologique. G09 fixe la géométrie et la couverture ; G10 l'orchestration et l'export.

### 3.5 [E] Trois objets de démonstration distincts

Une maquette mock montre l'ergonomie ; elle n'est ni une inférence réelle ni une release promue. Une `limited_demo` réelle nécessite tous les gates communs et au moins une expérience admissible avec validation mesurée, mais ne prétend pas terminer le programme. Une `complete_mvp` satisfait les exigences IA propres au plan et la recette globale ; C est complet uniquement au périmètre réduit approuvé. Voir §18 pour la matrice exacte. Une installation Docker réussie ne prouve ni l'efficacité scientifique ni les droits de mise en ligne.

## 4. Mathématiques utiles

Rappels, sans remplacer G05–G09 :

- Logits z, scores P0 : `p_i = exp(z_i - max(z))/sum_j exp(z_j - max(z))`. P1 : `softmax(z/T)` avec T>0 fini, ajusté sur val après sélection. La CE reçoit les logits, pas le softmax ; argmax non arrondi, égalité départagée par le plus petit indice. Abstention P1 : max des scores < seuil validé ; égalité ne s'abstient pas. Aucune probabilité clinique revendiquée.
- Matrice C : ligne vrai, colonne prédit ; accuracy = trace(C)/N ; rappel_i=TP/(TP+FN), précision_i=TP/(TP+FP), spécificité_i=TN/(TN+FP), F1_i=2PR/(P+R), macro-F1 moyenne des F1 selon protocole G08. Un dénominateur nul conduit à une mesure non définie traitée selon protocole, pas une valeur inventée.
- Grad-CAM : alpha_k = moyenne spatiale des gradients du logit cible par rapport aux activations A_k ; carte = ReLU(sum_k alpha_k A_k). Projection inverse de la géométrie vers le raster canonique, avec masque de couverture ; pas d'interprétation hors région couverte.
- Transport : N=Hc×Wc, carte float32 =4N octets, masque =N octets, Base64 de n octets =4 ceil(n/3) caractères. Le PNG canonique a une longueur encodée variable ; ne pas l'assimiler au tenseur.
- Exemple arithmétique fictif : Hc=400, Wc=300 → N=120 000, carte 480 000 octets, masque 120 000 octets, Base64 respectivement 640 000 et 160 000 caractères, hors PNG/JSON. Aucun plafond réel ni latence déduits de cet exemple.

## 5. Dimensions et paramètres

| Objet | Forme/type | Ce qu'on rapporte |
|---|---|---|
| Entrée Dataset | float32 [3,224,224] CPU | recette et version ; cible int64 scalaire |
| Batch | [B,3,224,224], cibles [B] | B effectif, même ordre, dernier lot variable |
| Logits | [B,K] | K et ordre approuvés uniquement après audit |
| CNN candidat G05 | [B,16,112,112]→[B,32,56,56]→[B,64,28,28]→[B,64]→[B,K] | 23 584+65K paramètres pour ce profil illustratif uniquement |
| DenseNet121 | [B,1024] avant tête | tête 1025K paramètres ; 3 075 si K=3 ; recompter sur version effective |
| PreparedImage | [1,3,224,224] float32 CPU | même objet/contexte pour les passes |
| Geometry | raw_hw, canonical_hw, model_hw=(224,224), matrices 3×3 | coordonnées et opérations exactes (IA §6.3/API §4.3) |
| CanonicalDisplay | PNG 8 bits L/RGB, Hc×Wc | projection visuelle, non entrée IA |
| Heatmap et masque | [Hc,Wc] float32/bool | couverture et encodage contractuels |
| Confusion | K×K | somme N pour measured ; classe dans ordre canonique |

K=3 est provisoire ; aucun changement implicite de K ni multilabel. LR, batch, tolérances, plafonds, temps et seuils restent ceux approuvés lors de la future configuration et des vérifications, non fixés par G15.

## 6. Technologies déjà sélectionnées, versions P/S et statut vérifié/non testé

| Domaine | Référence / statut |
|---|---|
| Python 3.12 (3.11 repli conditionnel) ; PyTorch/torchvision | Familles candidates 2.14.x/0.29.x ; repli contrôlé 2.13.x/0.28.x (Index §1.2, 04). Versions/compatibilité non testées. |
| Node 24 LTS | Node 22 LTS ≥22.12 repli conditionnel T04-01 ; lock et compatibilité à l'étape 10. |
| FastAPI + Pydantic v2 ; React/Vite/TypeScript/Tailwind | Sélectionnés, versions exactes P/S et locks selon 04/05/étape 10 ; aucune installation. |
| NumPy/Pillow, pydicom, Parquet | Profils Data/IA retenus ; codecs et droits à vérifier. |
| pytest, Vitest, React Testing Library, CI CPU | G13 ; automatisation navigateur avancée conditionnelle, pas de nouvelle dépendance obligatoire. |
| Docker Compose web/api, Nginx | G14 ; images/digests et limites à mesurer, public conditionnel. |
| Markdown, Git/GitHub | Documentation et revue ; dépôt privé par défaut ; aucun outil de rédaction supplémentaire imposé. |

MLflow, DVC, Cornerstone3D, export PDF applicatif et autres extensions restent facultatifs selon périmètre. Un article ou une documentation ne constitue pas une preuve de version installée. G15 ne choisit aucune nouvelle version ni solution d'hébergement.

## 7. Entrées/sorties et liens aux contrats

### 7.1 Data → IA → API → Frontend

Data §9 : `(image,target,metadata)` avec exactement `image_id`, `source`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `split` (privés au développement autorisé). M2 ne reçoit que la vue train/val attestée ; l'évaluateur habilité garde les tests. IA §§6–7 : `load_engine(release_dir,device)` → `decode_image(content,format)` → `prepare_image(image)` → `predict(PreparedImage)` et, si demandé/admissible, `generate_gradcam(même PreparedImage,predicted_index)`. M3 ne répète ni preprocessing, ni softmax, ni seuil, ni Grad-CAM. M3 projette les objets autorisés et contrôle leur cohérence. Le navigateur affiche, ne reconstruit pas la géométrie scientifique.

### 7.2 Six endpoints exclusifs (API §§2–5,7)

| Route | Entrée | Sortie et cas importants |
|---|---|---|
| GET `/health` | aucune | 200 HealthResponse (`request_id`, `api_version`, `service=pneumovision-api`, `status=ok`), disponibilité HTTP seulement ; 500/503 infrastructure |
| GET `/ready` | aucune | 200 ReadyResponse `ok` si capacité réelle autorisée et XAI P0 éprouvée ; 503 `not_ready` même schéma, flags de prédiction/XAI false, motif public ; chargement seul insuffisant |
| GET `/api/v1/model-info` | aucune | 200 ModelInfoResponse, projection allowlist de l'identité, architecture, K/class_order, versions, scoring, formats/limites web, plan, promotion, reports, limitations et capacité ; 503 si release/droits/projection invalides |
| GET `/api/v1/metrics` | aucune | 200 MetricsResponse `available` ou `not_available` : entrées autorisées de metrics.json, statuts, méthodes et unités ; pas d'évaluation live ; 503 registre invalide/illisible, 500 défaut interne |
| GET `/api/v1/examples` | aucune | 200 ExamplesResponse `available` ou `not_available`, fichiers complets Base64 autorisés, count/items et raison ; 503 contrôle de droits/catalogue indisponible, 500 défaut interne |
| POST `/api/v1/predict` | multipart `file` obligatoire non vide, `include_gradcam` optionnel exactement true/false (défaut true) | 200 PredictResponse `ok`/`partial`, y compris abstention valide ; 400/403/413/415/422/429/500/503 (504 proxy) en erreur entière |

GET sans corps/query métier ; aucune septième route (OpenAPI local non métier). `request_id` serveur opaque, même valeur dans X-Request-ID et corps ; JSON fini UTF-8 ; no-store pour données sensibles et états selon API §2 ; aucun cache patient. ReadyResponse : model_loaded, release_verified, prediction_available, gradcam_available, examples_available, model_version, promotion_level, reason_code, research_only en plus de l'enveloppe. Motifs ReadyReason : MODEL_UNAVAILABLE, SERVICE_UNAVAILABLE, POLICY_UNAVAILABLE, CANONICAL_INTERFACE_PENDING, EXAMPLES_UNAVAILABLE. GET metrics/examples peuvent renvoyer absence connue 200 sans contenu ; ne pas confondre avec disponibilité IA. Les références et identités publiques sont allowlistées ; aucune donnée privée ni digest global/test.

Examples : `example_id`, `title`, `format`, `media_type`, `byte_length`, `data_base64`, `license_note`, `redistribution_verified:true`, `is_synthetic`, `research_only:true`. PNG/JPEG P0. Le navigateur reconstruit le File avec octets identiques, pas une miniature/recompression. En public, synthétiques/non-patient autorisés exclusivement ; mode `approved_examples_only` contrôle l'identité des octets côté serveur, hors liste → 403. Aucun exemple réel patient public, aucun DICOM brut dans catalogue public. DICOM upload local P1 conditionnel. Ne pas inventer de chemin client, classe, seuil, URL ou batch multipart.

**Inventaire des champs publics à documenter (API §§5.1–5.5, pas un nouveau schéma).** Les clés requises et les nullabilités exactes sont celles du contrat ; toutes les réponses portent `request_id` et `api_version`, et les réponses de recherche `research_only:true`.

| Objet | Champs à retrouver dans la documentation et la recette |
|---|---|
| ModelInfoResponse | `artifact_schema_version`, `model_contract_version`, `model_version`, `architecture`, `architecture_version`, `training_stage`, `task`, `input_shape`, `input_dtype`, `output_dtype`, `output_type`, `num_classes`, `class_order`, `mapping_version`, `preprocess_version`, `scoring`, `allowed_formats`, `web_limits`, `plan`, `experiment_id`, `promotion_level`, `deferred_experiments`, `limitations`, `prediction_available`, `gradcam_available`, `admission_mode`, `transport_limits`, `warning` |
| ScoringConfig | `method`, `temperature`, `calibration_ref`, `abstention_enabled`, `abstention_threshold`, `abstention_ref` ; refs null si méthode/option inactive selon contrat |
| DecodeLimits | `formats`, `max_bytes`, `max_pixels`, `max_height`, `max_width`, `max_decoded_bytes`, `dicom_transfer_syntaxes` ; aucune valeur de démo fixée |
| TransportLimits | `max_multipart_bytes`, `max_response_bytes`, `max_examples`, `max_examples_response_bytes` |
| MetricsResponse | `status`, `promotion_level`, `plan`, `deferred_experiments`, `metrics`, `reason`, `warnings` |
| PublicMetrics | `artifact_schema_version`, `model_version`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `class_order`, `evaluation_protocol_ref`, `evaluation_protocol_sha256`, `entries`, `calibration`, `abstention`, `limitations` |
| MetricEntry | `split`, `scope`, `source`, `scoring`, `status`, `evaluated_at`, `n_examples`, `n_patients`, `confusion_matrix`, `accuracy`, `macro_f1`, `roc_auc_ovr_macro`, `per_class`, `latency`, `reason` |
| ExamplesResponse | `status`, `count`, `items`, `reason`, `warnings` ; count=longueur, unique ID, disponibilité implique non vide |
| PredictResponse | `status`, `prediction_status`, `model_version`, `mapping_version`, `preprocess_version`, `promotion_level`, `plan`, `deferred_experiments`, `scores`, `predicted_class`, `predicted_index`, `score_method`, `abstention_reason`, `warning`, `canonical_image`, `geometry`, `coordinate_convention`, `reference_frame`, `gradcam` |
| GradCAMWire | `status`, `class_index`, `class_label`, `heatmap`, `valid_mask`, `error_code`, `reason`, `warning` |
| ErrorResponse | `error` = `{code,message,retryable}` ; aucun champ `detail` brut ni prédiction ; exception readiness 503 prévue avec ReadyResponse |

`admission_mode` = `authorized_upload` ou `approved_examples_only`. Pour metrics, `scope=aggregate` implique source=null ; clé unique (split,scope,source,scoring.method). `EvaluationScoring` = method, temperature, calibration_ref, pas de seuil. Les proportions sont des fractions [0,1], latence en ms, Brier non négatif sans borne arbitraire à 1 ; confusion et argmax avant abstention, couverture d'abstention distincte de la couverture géométrique. `available` exige une mesure réellement communicable ; `not_available` impose motif, sans inventer des entrées. En cas de source non communicable omettre la ligne et les rapports liés avec note générique, pas la convertir en agrégat. Toute mesure non diffusable dont l'existence est communicable devient withheld/null dans la projection, sans modifier l'artefact. Ne pas masquer un rapport de calibration existant par un null trompeur. Aucun digest privé de manifeste/test dans `evaluation_protocol_sha256`.

### 7.3 CanonicalDisplay, Geometry et XAI (IA §§6.3,7.1.2,7.2–7.3 ; API §§4–5)

Le raster canonique est capturé par M2 après orientation/photométrie approuvées et avant transformations géométriques modèle et standardisation ; si raster fini [0,1], projection q=floor(255v+0.5) ; autre domaine exige mapping visuel approuvé. `canonical_display` obligatoire : png_bytes, channels 1/3, bit_depth 8 ; dimensions dérivées de geometry.canonical_hw. API `canonical_image`: media_type image/png, encoding base64, hw, channels, bit_depth, byte_length, data_base64. Même PNG exact, pas de réencodage M3. Pas d'EXIF/texte/identifiant sensible, pas de reconstruction depuis l'upload ou le tensor.

Geometry : raw_hw, canonical_hw, model_hw ; raw_to_canonical, canonical_to_model ; model_valid_rect, canonical_valid_rect ; operations ordonnées orientation/resize/crop/pad avec input_hw/output_hw/matrix/rect_xyxy ; interpolation et align_corners. Métadonnées HTTP constantes `coordinate_convention="xy_pixel_edges"` et `reference_frame="canonical_display"`, non champs supplémentaires de Geometry IA. Convention [H,W], x colonne y ligne, centre (i,j)=(j+0,5 ; i+0,5), rectangles xyxy demi-ouverts, matrices homogènes 3×3 vecteurs colonnes. Le Viewer utilise le cadre canonique et une même transformation visuelle pour image/carte/masque ; zoom/alpha ne modifient pas l'IA. Le masque exclut padding et zones hors crop : transparence/inconnu, jamais négatif. G09 et API §4.3 définissent projection et alignement, non le navigateur.

HeatmapPayload : encoding base64, dtype float32, byte_order little, order C, shape [Hc,Wc], byte_length=4HcWc, data_base64. ValidMaskPayload : encoding base64, dtype uint8, logical_dtype bool, order C, shape [Hc,Wc], byte_length=HcWc, valeurs 0/1 strictes, data_base64. Base64 standard RFC4648 avec padding, aucune palette/quantification/recompression des données XAI. Contrôles d'alignement, dimensions, longueur, finitude, identité et parité avant affichage. Logits des deux passes et context_id restent internes. L'API ne transforme pas les scores, l'UI arrondit seulement l'affichage.

| Cas | HTTP / status / prediction_status | gradcam.status / reason | Affichage |
|---|---|---|---|
| Prédiction et XAI valides | 200 / ok / ok | ok / null | classe, scores, image canonique, carte et masque |
| CAM_CONSTANT, CAM_GRADIENT, CAM_GEOMETRY ou CAM_FAILED isolé, base fiable | 200 / partial / ok | unavailable / IA_XAI_UNAVAILABLE | classe/scores et image valides, cible conservée, deux payloads null, erreur réelle |
| Limite XAI/transport isolée et base fiable | 200 / partial / ok | unavailable / RESPONSE_LIMIT ou XAI_RESOURCE_LIMIT | deux null ; error_code null si transport seul, RESOURCE_EXHAUSTED seulement si exception IA réelle |
| Option false | 200 / ok / ok ou abstained | not_requested / CLIENT_DISABLED | pas d'appel XAI ; cible/payloads/error_code null |
| Abstention P1 approuvée, option true | 200 / ok / abstained | not_applicable / PREDICTION_ABSTAINED | scores conservés, classe/index null, raison, aucune carte ni classe normale déduite |
| Mismatch contexte/release, sortie ou raster de base invalide | 500 entier (ou erreur d'entrée/droits applicable) | aucun objet | aucun résultat même si une passe semblait bonne ; purge |

Parité numérique XAI inexpliquée avec identités sûres : CAM_FAILED isolé possible seulement si prédiction et base demeurent fiables. CONTEXT_MISMATCH interne → 500 INTERNAL_ERROR entier (G10 V1.1 §9.5, API §7.1), jamais partiel. Retrait de droit/incohérence structurelle → bloquer et réexaminer readiness. Pas de 206 ni de fallback mock. Avertissements : « Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique. » et « Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation. »

### 7.4 Six artefacts immuables (IA §10 et §12)

Dossier `artifacts/releases/<model_version>/` : exactement six fichiers. Schéma artefact 1.1, contrat IA 1.2, Data 1.1 et API 1.2 sont des identités distinctes.

| Fichier | Rôle | Droits/intégrité à contrôler |
|---|---|---|
| `model.pth` | state_dict CPU, poids et buffers tensors-only | provenance et droits poids/usage local/remise/publication ; strict load, whitelist, map_location CPU, weights_only=True si compatible ; pas de fallback pickle |
| `model_config.json` | architecture/version, stage, classe/ordre/K, formes/dtypes/logits, scoring, couche XAI et paramètres | même mapping/preprocess/versions ; pas d'URL/code dynamique ; config partageable approuvée |
| `preprocess.json` | snapshot recette, decode profiles distincts Data/web, dimensions, normalisation et géométrie | équivalence sémantique au YAML approuvé, digest/version ; pas de recette secrète ou non partageable au runtime |
| `metrics.json` | mesures agrégées, méthodes, statuts, calibration/abstention et limites | vrais résultats et droits par audience ; aucune donnée/test brut ; cohérence méthode de service et promotion |
| `provenance.json` | plan, expérience, sources et versions autorisées, run/export, droits, promotion et limitations | preuve authentifiée externe, refs opaques autorisées ; aucun hash global/test, effectif réservé, chemin ou identifiant patient |
| `checksums.sha256` | SHA-256 des cinq fichiers précédents | cinq lignes, 64 hex minuscules + deux espaces + nom exact ; pas d'auto-hash, doublon, chemin traversant ou fichier supplémentaire |

Vérifier provenance/droits avant désérialisation, exactement six fichiers réguliers, absence de symlink/reparse, tailles bornées, hash sur octets, parse JSON strict, cohérence inter-fichiers IA §12.3, chargement état strict, parité, readiness. Le manifeste seul n'est pas une signature ; canal authentifié et preuve d'approbation hors bundle. Staging atomique, montage RO, pas de TOCTOU ; pas de `latest` non résolu, téléchargement runtime ou fallback. Tout changement d'octets (même métriques ou avertissement) impose nouvelle version, checksums et revue ; retrait par journal externe, jamais édition en place. Aucun septième artefact.

Rights IA §10.5 : research_training, model_use_local, model_redistribution, cloud_hosting, public_demo, metrics_disclosure (allowed/denied/unknown), reviewed_at, valid_until, evidence_ref. Unknown bloque l'action, preuve actuelle requise, droit local distinct de cloud/public ; les droits Data sont plus fins (voir §9.2). Aucun secret, patient, test réservé ni cache dans runtime.

## 8. Chemins V1.1 exacts

Chemins issus de 05 §2, sans nouveau fichier obligatoire :

| Chemin canonique | Usage / propriétaire |
|---|---|
| `README.md`, `PROJECT_INSTRUCTIONS.md`, `PROMPTS.md`, `CONTRIBUTING.md` | navigation, méthode, contribution / tous |
| `LICENSE` | conditionnel après revue de la licence du code ; n'accorde aucun droit sur les données/poids |
| `docs/management/DECISIONS.md`, `docs/management/STATUS.md` | registres / tous |
| `docs/references/README.md`, `docs/references/PneumoVision_AI_Dossier_de_conception_V3.pdf` | références historiques / tous |
| `docs/preparation/00_roadmap.md` à `11_audit_preparation.md` | préparation versionnée, non réécrite par G15 |
| `docs/contracts/data_schema.md`, `model_contract.md`, `api_contract.md` (même dossier) | contrats M1/M2/M3 |
| `docs/guides/G01…G15` | noms exacts dans Index §2 ; G15 au chemin indiqué en tête |
| `docs/dataset_card.md`, `docs/model_card.md`, `docs/deployment.md` | M1/M2/M3 |
| `reports/results_summary.md`, `reports/figures/`, `reports/presentation/` | synthèse approuvée, figures et soutenance conditionnelles |
| `configs/data.yaml`, `labels.yaml`, `preprocess.yaml`, `train_baseline.yaml`, `train_densenet.yaml`, `evaluation.yaml` (même dossier) | paramètres de recherche, accès contrôlé |
| `data/metadata/bronze_inventory.parquet`, `access_register.parquet`, `storage_budget.csv`, `audits/` (même dossier) | registre, preuves privées et stockage |
| `data/bronze/`, `data/silver/manifests/<revision>/manifest.parquet`, `data/gold/<dataset_release_id>/` | originaux et manifestes privés ; Gold manifest.parquet, external_manifest.parquet conditionnel, release.json, checksums.sha256 |
| `data/cache/`, `data/tmp/`, `artifacts/runs/<run_id>/`, `artifacts/releases/<model_version>/` | privés/restrictifs ; release six fichiers uniquement |
| `src/pneumovision/`, `scripts/`, `notebooks/` | composants et expérience, structure exacte en 05 §2 |
| `backend/app/`, `backend/demo/`, `frontend/src/pages/`, `frontend/src/test/` | code et exemples autorisés ; HomePage.tsx, AnalyzePage.tsx, PerformancePage.tsx, AboutPage.tsx |
| `tests/`, `.github/workflows/ci.yml` | recette et CI selon G13 |
| `docker-compose.yml`, `backend/Dockerfile`, `frontend/Dockerfile`, `.dockerignore`, `frontend/.dockerignore`, `frontend/nginx.conf`, `.env.example`, `pyproject.toml`, `requirements/locks/` | environnement local selon G14/05 |

Noms des guides de référence (Index V1.1 §2) :

```text
docs/guides/G01_imagerie_dicom.md
docs/guides/G02_acces_licences_datasets.md
docs/guides/G03_qualite_preprocessing_annotations.md
docs/guides/G04_splits_dataset_builder.md
docs/guides/G05_pytorch_cnn_baseline.md
docs/guides/G06_densenet121_transfer_learning.md
docs/guides/G07_finetuning_entrainement_multisource.md
docs/guides/G08_metriques_calibration_validation_externe.md
docs/guides/G09_gradcam_explicabilite.md
docs/guides/G10_inference_export_artefacts.md
docs/guides/G11_fastapi_backend_inference.md
docs/guides/G12_react_typescript_viewer.md
docs/guides/G13_tests_integration_securite.md
docs/guides/G14_docker_compose_deploiement.md
docs/guides/G15_documentation_demo_soutenance.md
```

Les modèles du §9 sont des sections à intégrer dans ces supports, pas des chemins supplémentaires. Ne pas imposer `docs/scientific/`, `docs/delivery/`, un journal d'expériences séparé, un fichier de checklist ou un septième artefact. Le nom/format du rapport final institutionnel et des slides dans reports/presentation reste à convenir ; aucune nouvelle structure obligatoire créée.

## 9. Réalisation future en petites sous-étapes

Chaque bloc suit : comprendre → examiner preuve réelle → compléter le support → revue croisée → consigner STATUS. Aucun bloc n'est exécuté aujourd'hui. Les durées seront dimensionnées étape 8.

### B1 — Documenter en Markdown et maintenir le README [E]

Entrées : 01–05, contrats, commit réel, preuves de recette. Sortie : README et liens relatifs ; sections courtes, titres hiérarchiques, dates ISO, version/statut/auteur, tableaux avec unités, légendes traçables. Un changement contractuel nécessite approbation ; une PR de code doit synchroniser tests et documentation. Aucun secret ni preuve brute. Revue M3 puis M1/M2.

Modèle à compléter dans README :

```markdown
# PneumoVision AI
Prototype de recherche uniquement — pas de diagnostic médical.
## Périmètre et état
[Maquette explicitement marquée OU release réellement promue et périmètre]
## Architecture et interfaces
[Schéma de conception, liens docs/preparation et docs/contracts]
## Données et modèles
[Sources et versions communicables, droits, renvoi aux deux cartes]
## Reproduction locale
[Commit, OS, locks, paramètres non sensibles, release autorisée obtenue par canal approuvé]
[Procédure éprouvée de démarrage, vérification, arrêt : docs/deployment.md]
## Résultats et recette
[reports/results_summary.md, preuves autorisées ; absence explicite sinon]
## Limites, sécurité, contribution et droits
[Restrictions et responsabilités réelles, pas de promesse clinique]
```

### B2 — Dataset Card [E] (M1, revue M2/évaluateur et M3 diffusion)

Dans `docs/dataset_card.md`, utiliser le canevas suivant. La carte est une **synthèse diffusable**, pas un duplicata de release.json ou des manifestes.

| Section à remplir | Contenu attendu / source |
|---|---|
| Identité | dataset_release_id, version, date, état draft/frozen/withdrawn réel, responsables, plan ratifié ; IDs et refs communicables uniquement (Data §8.3) |
| Provenance | source/release, rôle development/external, population et provenance des annotations ; séparation données et annotation ; modalités réelles d'accès, aucune acquisition supposée |
| Droits par action | accès membre/environnement, status et preuve actuelle, conditions, expiration ; registre privé access_register.parquet. Actions local_research, acquisition, retention, training, evaluation, internal_share, cloud_transfer, cloud_storage, cloud_processing, derived_data, code_publication, metrics_publication, weights_publication, example_publication ; allowed seulement si preuve et conditions satisfaites ; denied/unknown bloque l'action |
| Admission/qualité | adulte AP/PA, critères d'âge/projection/format, mono-frame, photométrie, QC pending/pass/fail/review, exclusions non cliniques et contrôles de qualité |
| Annotations | original_labels (annotation_ref, name, raw_value, state, reader_ref/box_index si permis), label_provenance (méthode, source/release, accès/licence) ; conserver incertitude, cooccurrences, absence de ligne, distinctions CheXpert 1/0/-1/vide ; VinDr consensus officiel pour externe ; No Finding audité |
| Mapping | états confirmed/uncertain/conflict/excluded/pending/unknown/non_comparable ; seulement confirmed et autres gates → cible entière dans ordre approuvé ; aucun mapping numérique avant audit ; incompatibilité → arrêt/avenant D04 |
| Exclusions | codes contractuels Data §6.2 : droits, format/décodage/dimensions/multiframe, projection/âge/qualité, labels manquants/incertains/conflit/non comparables, mapping, doublon, groupe, partition, sélection budget ; other_documented avec audit ; motifs cumulables, aucun chiffre fictif |
| Déduplication | occurrences source/release gardées avec provenance distincte ; exact bytes, pixel_hash versionné et proches à auditer ; cluster confirmé dans un seul split ou exclu ; préserver externe réservé et retirer candidats internes avant gel, sans fuite ; copie physique partagée seulement si droits/ACL compatibles et aucun franchissement domaine test/dev |
| Groupes et splits | patient_group_id uniquement verified_patient ; repli étude/image ne constitue pas preuve patient ; appliquer conditions Data §§8.1–8.1.1, admission dérogatoire explicite si admissible, preuve des limites ; train/val/test_internal, test_external indépendant si A/B ; excluded hors Dataset ; aucune partition réservée accessible au train |
| Gel et attestation | évaluateur vérifie global, indépendance, hashes, exhaustivité, ACL ; M1 produit vue train/val et attestation ; M2 contrôle uniquement sa vue et les originaux/configs autorisés ; refus d'accès réel aux tests, caches, logs/audits ; un filtre Python ou external_test_locked ne suffit pas |
| Statistiques et biais | N autorisés, distributions par source/classe/split et groupes seulement si communicables ; valeurs absentes motivées ; limites des populations, labels, groupement, dérive, exclusions ; aucun effectif réservé avant gel |
| Usage et maintenance | recherche non clinique, rétention/retrait, revue des droits, version immuable, limites et approbateurs ; références privées tenues séparément |

Attestation privée Data §8.2.1 : data_contract_version, dataset_release_id, view_id, allowed_splits (train/val), view_sha256, view_row_count, mapping_version, split_version, preprocess_version, mapping_sha256, preprocess_sha256, class_order, issued_at, issuer_ref, authorization_ref, audit_result=pass pour consommation ; view_columns si projection de colonnes. Vue et attestation en audits privés, ACL distinctes ; M2 ne doit pas recevoir manifestes complets, hashes test, effectifs/exclusions externes, rapprochements ou chemins réservés. Émetteur authentifié, hash sur octets, vérifier colonnes/types, versions et originaux accessibles ; aucune lecture globale en repli. Si isolation impossible, bloquer. Revue individuelle et attestations restent à obtenir. En C external_manifest.parquet absent, statut deferred, jamais un fichier vide présenté comme test.

### B3 — Model Card et protocole [E] (M2, revue M1/M3/évaluateur)

Dans `docs/model_card.md` :

| Section | À renseigner avec la preuve autorisée |
|---|---|
| Identité et périmètre | model_version, architecture/version, stage, experiment_id, task exclusive_multiclass, usage recherche, plan/promotion, reports/limitations |
| Données | dataset_release_id, mapping/split/preprocess_version, ordre K approuvé ; sources et droits communicables ; référence d'attestation opaque si autorisée |
| Architecture | CNN profil effectif ou DenseNet121 officiel, poids ImageNet nommés et provenance, paramètres/trainables/BN, tête K, formes et recette ; pas de chiffre candidat comme résultat |
| Entraînement | run, parent, commit training/export, environnement/locks, seed, config, sélection sur val, perte/optimiseur, politique fine-tuning et compatibilité ; références autorisées uniquement |
| Scoring | softmax brut (T/ref null) ou temperature_softmax P1 (T positive finie et preuve val), seuil abstention et preuve si actif, ordre de scores et argmax ; méthode de service exacte |
| Évaluation | protocole préspécifié, split/scope/source/méthode, date, N et éventuellement patients, métriques, confusion, résultats par classe, latency/context si mesurée, statuts et raisons ; pas de test utilisé pour sélectionner |
| XAI | couche approuvée, parité, géométrie et couverture ; Grad-CAM non segmentation, cas d'indisponibilité et limites |
| Promotion et sécurité | cinq gates IA §12.1, exigences plan/niveau §12.1.1, preuve/revue authentifiée, droits IA §10.5, six fichiers, immutabilité ; local/public distincts |
| Biais et usages interdits | population/domain shift, labels, limites de généralisation, aucun diagnostic/triage/traitement ; réexamen et retrait |

E1 CNN RSNA ; E2 DenseNet121 extraction gelée RSNA (IMAGENET1K_V1 explicitement) ; E3 fine-tuning RSNA depuis checkpoint E2 retenu sur val ; E4 DenseNet multisource seulement A après dépendances, parent et politique tracés ; E5 évaluation comparative externe indépendante après gel selon protocole. Garder comparabilité, mêmes splits de référence quand approprié, recette et critères ; ne pas choisir sur test. En A/B, l'interne et l'externe obligatoires pour complete_mvp, en C interne obligatoire et E4/E5 différées. E5 n'est pas un entraînement.

Statuts IA §10.4 : `measured`, `not_evaluated`, `deferred`, `not_applicable`, `withheld`, `invalidated`. Une ligne non measured a valeurs/effectifs/matrice/date/per_class null, motif explicite ; measured exige preuve, N>0, matrice K×K somme N, per_class dans ordre K, métriques définies par protocole ; n_patients ou métrique non définie null motivé. Une mesure interdite est withheld, pas zéro. Une entrée aggregate par split pour méthode de service ; A/B externe not_evaluated avant cycle, C externe deferred sans chiffre. Méthode brute et calibrée val mesurées si P1 active ; complet exige comparaison sur tests obligatoires dans même cycle gelé ; abstention active requiert couverture val réelle et couverture sur tests obligatoires pour complet. Désactiver P1 insuffisamment prouvée avant gel, jamais après consultation test. withheld/invalidated ne satisfont pas les gates obligatoires. API §3.4 filtre selon droits sans éditer metrics.json ni recalculer agrégats.

### B4 — Traçabilité et rapport scientifique [E]

Dans `reports/results_summary.md`, consigner pour chaque expérience et figure : question, ID expérimental, run et parent, commit de training/export, environnement, config/seed, versions Data et mapping/recette, protocole gelé, règle de sélection sur val, méthode scoring, statut, résultat autorisé ou null motivé, limites, preuve/ref autorisée, relecture. Le détail de run reste sous artifacts/runs privé ; pas de nouveau registre obligatoire. Journaliser décisions dans DECISIONS après approbation et état dans STATUS après session. Ne jamais exposer les tests réservés pour compléter le rapport.

Modèle de tableau de suivi (aucun résultat calculé) :

| Expérience | Objet | Run/commit/protocole | État réel à remplir | Résultat/preuve autorisée |
|---|---|---|---|---|
| E1 | CNN mono-source | à compléter | non réalisé à ce stade | aucune |
| E2 | extraction DenseNet121 | à compléter | non réalisé | aucune |
| E3 | fine-tuning mono-source | à compléter | non réalisé | aucune |
| E4 | multisource A | à compléter si A | conditionnel, non réalisé | aucune |
| E5 | externe indépendant A/B | à compléter si admissible | conditionnel, non réalisé | aucune |

Canevas de tableau métrique futur : `model_version | split | scope/source | scoring | status | N | F1 macro | accuracy | rappel/spécificité/AUC par classe | date | ref | raison/limite`. Ne remplir que depuis agrégat approuvé ; dates et effectifs non mesurés ne sont pas des zéros. Les figures de résultats auront numéro, légende, source, split, méthode et version ; schémas conceptuels légendés comme tels. Pas de figure expérimentale ou capture reconstruite. Discuter les résultats faibles et contradictoires, les facteurs de confusion, l'incertitude et les limites ; ne pas supprimer un résultat parce qu'il déplaît.

Structure professionnelle du futur rapport (modèle, pas rapport final) :

| Chapitre | Questions / pièces à préparer |
|---|---|
| Préliminaires | page de garde selon établissement, résumé/abstract seulement après preuves, mots clés, sommaire, listes de figures/tableaux |
| 1. Introduction | contexte CXR, problématique, hypothèse, contributions et limites non cliniques |
| 2. État de l'art | CNN, DenseNet121, transfert, XAI, décalage de domaine ; articles originaux et justification comparative |
| 3. Conception | exigences, architecture hors ligne/runtime, frontières Data/IA/API/UI, sécurité et responsabilités |
| 4. Données | méthodologie Bronze/Silver/Gold, droits, mapping, QC, groupes, indépendance, plans ; Dataset Card et preuves autorisées |
| 5. Méthode IA | E1–E5 selon plan, formes, choix architecture, optimisation, gel et évaluation ; Model Card |
| 6. Résultats/discussion | tableaux par split/méthode, matrices, erreurs/biais, Grad-CAM et limites ; uniquement mesures réelles autorisées |
| 7. Plateforme | parcours, API, CanonicalDisplay/Geometry, sécurité, Docker et tests réellement attestés |
| 8. Bilan | niveau de livraison, coût/stockage observés, écarts, perspectives réalistes |
| Conclusion | réponse proportionnée à la preuve, hypothèse non démontrée si applicable |
| Bibliographie/annexes | articles, sources officielles, protocoles et références de preuves communicables ; annexes privées distinctes si droit et besoin |

Bibliographie : choisir le style exigé par l'établissement, citer auteurs, année, titre, venue/DOI/URL, date de consultation des docs ; différencier article original, documentation logicielle et donnée. CLAIM sert à vérifier la transparence, pas à revendiquer une certification. Relecture : toutes les affirmations, figures et valeurs ont une provenance ; aucune image patient dans le document public.

### B5 — Documentation API et déploiement [E] (M3, revue M2/M1)

Dans `docs/deployment.md` : commit/OS et profils/locks résolus, deux contextes Docker et ignores, services web/api, proxy même origine, image/montage six artefacts RO, droits et configuration non sensible `.env.example`, limites mesurées, procédure local start/health/ready/parcours/stop, rollback vers release encore autorisée, incidents et preuves. Local reproductible obligatoire ; public conditionnel, pas de dépense sans accord. Ne pas documenter un fournisseur comme retenu sans gate G14. L'API documentée dans contrat canonique (six opérations, schémas et erreurs), OpenAPI local dérivé et confronté, pas une deuxième spécification ni route métier supplémentaire. Aucune donnée brute, token, chemin de test, hash privé ou exemple non autorisé dans docs/API.

### B6 — Storyboard de démonstration [E]

Préparation future : choisir audience et périmètre approuvés, vérifier droits et version release, environnement, budget, tests G13/G14, local hors réseau si possible, exemples autorisés, purge et secours. Préparer captures authentiques seulement après exécution autorisée ; aucun résultat préparé artificiellement. En public uniquement non-patient/synthétique autorisé, sans revendication de validité scientifique sur illustration. En local, image réelle uniquement si tous droits et désidentification attestés, jamais test réservé avant gel ni exemple choisi pour masquer les limites.

| Moment | Action / discours | Preuve future et renvoi |
|---|---|---|
| Home | avertissement recherche, niveau réel et limitations, accès Analyze ; health vs ready | G13-T28, G14-T09/11 |
| Analyze | sélectionner fichier autorisé/exemple du catalogue ; vérifier octets identiques, admission ; aperçu et zoom simple | G13-T08/10, G14-T13 |
| Résultat réel | lire modèle/version, classe et scores dans ordre K, méthode, avertissement ; pas de diagnostic | API §§3.6,4.4 ; G13-T05/28 |
| CanonicalDisplay | montrer PNG canonique retourné, non l'upload brut réorienté par navigateur ; zoom commun | G13-T04/12–14, G09, API §4.1 |
| Geometry et XAI | expliquer cadres raw/canonical/model, opérations, centre pixel, masque ; overlay même repère et alpha ; zone non couverte transparente | G13-T11–15, G09, API §§4.2–4.5 |
| Cas partiel | montrer un incident XAI isolé attesté en environnement de recette contrôlé : scores/image fiables, carte absente, message ; ne pas provoquer un faux résultat en production | G13-T16/22, G14-T15 |
| Erreur entière | fichier inadmissible autorisé pour test, 4xx ; mismatch testé séparément 500 INTERNAL_ERROR, aucune prédiction ; non ready 503 sans fallback | G13-T08/15/22, G14-T06/14/15 |
| Performance | uniquement métriques autorisées, split/méthode/version/N et statuts ; externe C deferred ; pas de graphique inventé | G13-T21, G14-T12 |
| About | rôles, sources et versions autorisées, limites, niveau et plan ; recherche non clinique | G13-T28/29 |
| Secours | si réseau/public indisponible, repli Docker local préalablement éprouvé avec même release autorisée ; sinon expliquer blocage | G14-T21/22, §18 |

Les scénarios d'erreur qui nécessitent injection contrôlée sont montrés comme **tests de recette** et non comme résultat scientifique ou vrai incident spontané. Ne jamais altérer une release pour provoquer un cas. Si maquette seule : badge/texte explicite mock, aucun claim de promotion/readiness réelle ; aucun score fictif présenté comme réel. Si vraie release limitée : dire les évaluations non achevées. Si complet C : préciser périmètre réduit. Fiche à intégrer dans STATUS/results_summary : date, commit, audience, modèle/plan/promotion, exemple autorisé (ref communicable), procédure, résultat observé, preuves autorisées, incident, revue. Pas de capture ni exécution ici.

### B7 — Soutenance en trois voix [E]

Canevas adaptable, exemple de 15 minutes (non planning imposé) : M1 5 min contexte/données ; M2 5 min IA/méthode/résultats ; M3 5 min plateforme/démo/bilan, ajuster selon temps réel et transitions. Une diapo = une idée. Tous savent expliquer l'ensemble.

| Diapo proposée | Intervenant / visuel à préparer |
|---|---|
| 1. Problématique et limites | M1 : question de recherche, pas diagnostic |
| 2. Architecture globale | M1 : schéma Data hors ligne → bundle → API → UI, frontières privées |
| 3. Sources et droits | M1 : tableau réel autorisé et plan |
| 4. Pipeline et splits | M1 : Bronze/Silver/Gold, isolation/gel |
| 5. Modèles | M2 : CNN et DenseNet121, tête K |
| 6. Protocole | M2 : E1–E5, choix val et tests réservés |
| 7. Résultats et limites | M2 : figures réelles autorisées ou état non évalué, erreurs/biais |
| 8. Explicabilité | M2 : schéma conceptuel et vraie carte seulement si obtenue, masque |
| 9. Application | M3 : six routes et parcours, capture réelle seulement si disponible |
| 10. Démo | M3 : storyboard B6, erreur et secours |
| 11. Livraison et perspectives | M3/tous : niveau, preuves, limites, sécurité, prochaine recherche |

Repères de discours : M1 « Nous avons défini les conditions qui rendent une comparaison possible ; l'indépendance est attestée seulement si les contrôles le prouvent. » M2 « Nous comparons des modèles sur un protocole fixé ; les scores ne sont pas un diagnostic. » M3 « L'application transporte et affiche le résultat du moteur, sans réinventer le calcul. » Adapter les temps verbaux à ce qui est réellement acquis. Répéter en équipe, anticiper une panne, n'afficher aucune information sensible en partage écran. Questions jury §11.

### B8 — Revue de livraison [E]

Appliquer §17 et §18 ; chaque membre relit ses éléments et une frontière voisine. Toute preuve manquante reste ouverte, aucun Go par défaut. Distinguer dépôt privé, publication du code autorisée, artefacts et données restreints. La promotion n'est pas une validation médicale.

## 10. Exemples fictifs et exercices

**Tous les exercices sont sur papier et fictifs, sans images patients, sans exécution et sans résultat du projet.** Essayer d'abord seul, puis comparer avec le corrigé. Les références sont les propriétaires de la notion ; aucun nouveau test technique n'est créé.

| Exercice | Énoncé | Corrigé / justification |
|---|---|---|
| 1 [E] | Un README dit « modèle évalué », mais ne cite que le code. Corriger. | « Protocole prévu ; évaluation non exécutée ». Citer un agrégat réellement mesuré et autorisé pour affirmer l'évaluation. |
| 2 [E] | Une équipe veut copier `manifest.parquet` dans Git privé. | Non : privé Git n'implique pas autorisation Data. Garder en zone Data avec ACL, citer une ref opaque autorisée. |
| 3 [E] | Une annotation fictive est not_mentioned, l'autre uncertain. Peut-on les appeler négatives ? | Non ; conserver états et provenance ; exclure du train sans mapping confirmé, Data §6.2. |
| 4 [E] | Deux images d'une même étude, patient inconnu, sont réparties train/val. | Regrouper l'étude ; study_only exclu par défaut, exception train seulement si conditions §8.1.1 approuvées. Jamais prétendre indépendance patient. |
| 5 [E] | M2 reçoit un manifeste global et filtre les lignes externes. | No-Go : filtre ne crée pas d'ACL ; M1 fournit projection train/val et attestation authentifiée ; évaluateur conserve global. |
| 6 [E] | Un complément est refusé mais VinDr externe est admissible. | Proposer B, approbation avant gel ; pas C automatique. |
| 7 [E] | GPU inaccessible, données et externe admissibles. | Adapter batch, ressources, calendrier ou réduire sélection de développement selon protocole approuvé ; pas de bascule automatique A/B/C. |
| 8 [E] | K fictif=3, tête DenseNet 1024→3. | (1024+1)×3=3 075 paramètres ; K réel dépend du mapping. |
| 9 [E] | Logits fictifs [0,0,0], ordre [A,B,C]. | Scores 1/3 chacun, indice 0 si pas d'abstention ; aucun mapping médical. |
| 10 [E] | Seuil fictif d'abstention approuvé dans un exercice seulement, max égal au seuil. | Pas d'abstention, règle stricte `<` ; ne pas transposer ce seuil au projet. |
| 11 [E] | Matrice fictive 2×2 [[8,2],[1,9]], ligne vrai. | N=20, accuracy 17/20 ; rappel A=8/10, B=9/10 ; précision A=8/9, B=9/11 ; F1 A=16/19, B=18/21 ; macro-F1≈0,850. Chiffres pédagogiques uniquement. |
| 12 [E] | F1 macro élevée, test externe non évalué. | Rapport limité au split effectivement mesuré ; généralisation indépendante non démontrée. |
| 13 [E] | Externe évalué mais interdit de diffusion à ce jury. | Ligne withheld si existence communicable, valeurs null ; ne pas annoncer complete_mvp à cette audience si test obligatoire non communicable. |
| 14 [E] | Carte d'une image fictive 100×200. | 20 000 pixels, carte 80 000 octets, masque 20 000 ; Base64 106 668 et 26 668 caractères. PNG et JSON en plus. |
| 15 [E] | Pixel de masque=0 mais carte=0,8. | Masque prime : transparent/inconnu, aucune conclusion ; pas de recalcul dans Viewer. |
| 16 [E] | Prédiction valide, XAI isolée CAM_CONSTANT, base canonique valide. | 200 partial, cible conservée, heatmap et masque null, avertissement, erreur réelle. |
| 17 [E] | L'identité du contexte de CAM diffère de PredictionResult. | 500 INTERNAL_ERROR entier, aucun score/ancien résultat ; audit de CONTEXT_MISMATCH. |
| 18 [E] | model.pth chargé, droits expirés. | /health peut 200, /ready 503 et prédiction interdite ; pas de mock. |
| 19 [E] | Un collègue édite uniquement metrics.json d'une release. | Interdit ; nouvelle release et cinq hashes, preuves et revue ; mêmes poids gelés possibles, pas de nouveau choix sur test. |
| 20 [E] | E1 seul, val réelle communicable et tous gates communs satisfaits. | limited_demo possible après approbation et recette du périmètre, pas complete_mvp. |
| 21 [E] | Plan C, E1–E3 réalisés mais test interne manquant. | Pas de complete_mvp C ; limited_demo seulement si tous gates communs valides. |
| 22 [E] | Budget mesuré fictif 91 Go ; téléchargement de 12 Go. | Révision stricte dès 90 Go, arrêter opération qui dépasserait 100 ; pas de transfert cloud ou purge globale. |
| 23 [A] | Val calibrée disponible, test brut seul pour méthode calibrée servie. | Complete_mvp non démontré : méthode de service et comparaison brute/calibrée doivent satisfaire IA §10.4/12.1.1 ; pas de réglage sur test. |
| 24 [E] | Hébergeur gratuit demande données patients en contexte build. | Refuser ; local autorisé uniquement, public conditionnel séparé. Aucun contournement des droits. |

Exercice de synthèse : préparer une page fictive avec intitulé de plan, niveau, preuves nécessaires et limitations, sans valeur expérimentale. Corrigé attendu : lier chaque affirmation aux supports §8, garder les preuves privées, annoncer « non démontré » en absence de gate, et renvoyer aux tests existants plutôt qu'en inventer.

## 11. Questions de maîtrise

Répondre oralement en 30–60 secondes par question, puis vérifier les repères. Elles constituent également une banque de questions du jury. Si une réponse est imprécise, revoir le guide propriétaire, pas seulement mémoriser la phrase.

| Question | Repère de réponse |
|---|---|
| Quelle est la problématique ? | Effet multisource sur site indépendant à protocole comparable ; pas diagnostic de pneumonie. |
| Pourquoi une hypothèse et non une promesse ? | Il faut données, protocole et preuve ; résultat peut être négatif ou non démontré. |
| Qu'est-ce que Bronze/Silver/Gold ? | Originaux et droits / qualité et harmonisation / partitions gelées logiques. |
| Pourquoi conserver les annotations originales ? | Provenance, incertitudes, cooccurrences ; mapping auditable. |
| No Finding signifie-t-il absence de maladie ? | Non ; observation annotée et audit des autres labels. |
| Qu'est-ce qu'un doublon intersource ? | Rapprochement confirmé, distinct du patient ; cluster indivisible, provenance conservée. |
| Pourquoi groupement patient ? | Éviter recouvrement et estimations optimistes ; study_only ne prouve pas indépendance patient. |
| Comment prouver l'isolation ? | ACL/comptes/montages et tests de refus effectifs ; attestation par évaluateur ; pas un filtre. |
| Pourquoi NIH ne peut pas être test externe RSNA ? | Filiation RSNA/NIH ; provenance non indépendante. |
| Pourquoi DenseNet121 ? | Comparer extraction et fine-tuning au CNN ; transfert potentiellement utile, pas garanti. |
| Quelles couches sont entraînées en E2 ? | Tête seule, backbone et BN en eval, buffers stables. |
| Pourquoi K n'est-il pas fixé arbitrairement ? | Exclusivité et class_order dépendent du mapping audité, D04. |
| Pourquoi val et test séparés ? | Choix sur train/val, test final après gel ; sinon fuite et invalidation. |
| Quel est le rôle d'E5 ? | Évaluation externe finale, pas entraînement ni tuning. |
| Accuracy suffit-elle ? | Non, classe rare masquée ; macro-F1, rappel, confusion et effectifs. |
| Softmax est-il une probabilité médicale ? | Non, score de modèle ; calibration P1 conditionnelle et non clinique. |
| Qu'est-ce que withheld ? | Mesure ou état non communicable selon droits ; pas zéro ni non exécuté. |
| Que signifie une zone sans couverture CAM ? | Inconnue/non observée, jamais saine. |
| Pourquoi CanonicalDisplay est-il obligatoire ? | Même référentiel que geometry et CAM, aucune seconde recette du navigateur. |
| Partiel vs entier ? | XAI isolée et base fiable peut être partiel ; mismatch de contexte ou base invalide annule tout. |
| Pourquoi deux endpoints health/ready ? | Processus vivant vs capacité autorisée de service et release vérifiée. |
| Quel est le rôle des six fichiers ? | Poids, config, preprocess, metrics, provenance, hashes ; ensemble immutable. |
| Un checksum prouve-t-il une licence ? | Non, intégrité des octets seulement ; provenance/authentification et droits séparés. |
| Quand une maquette devient-elle limited_demo ? | Jamais automatiquement ; vrai modèle/val et tous gates communs, approbation. |
| B complet sans externe ? | Non, externe indépendant mesuré obligatoire. |
| C complet est-il équivalent à A complet ? | Non, périmètre réduit approuvé, interne mesuré, E4/E5 deferred. |
| Une panne GPU impose-t-elle C ? | Non ; plans scientifiques dépendent admissibilité du complément/externe. |
| Pourquoi Docker local ? | Reproduction et secours obligatoire, pas preuve de performance clinique. |
| Peut-on mettre en ligne si local prêt ? | Seulement droits, sécurité, ressources, 0 DH et recette publique autorisés. |
| Qu'est-ce qui empêcherait usage clinique ? | Absence de validation clinique et évaluation réglementaire/risques ; prototype non clinique. |

Erreurs de communication : dire « diagnostic », « 100 % fiable », « maladie localisée », « généralisation prouvée » sans preuve, utiliser une courbe illustrative sans légende, comparer des métriques de méthodes/splits différents, cacher les échecs, faire croire qu'un mock est réel, afficher des données patients, annoncer un niveau de promotion non autorisé. Si le jury demande une mesure absente : dire qu'elle n'a pas été effectuée ou n'est pas communicable selon le statut réel, puis expliquer le protocole futur.

## 12. Commandes futures Windows CMD / Colab / Kaggle / Docker selon utilité, jamais exécutées à l'étape 6

G15 ne lance rien. Commandes documentaires/opérationnelles de référence à utiliser seulement après autorisation de réalisation, sous Windows CMD à la racine du dépôt Git, Docker Desktop/WSL2 et locks déjà approuvés. Entrées/sorties et erreurs selon G14 §12 ; port web effectif à adapter à la config approuvée. Ne pas copier de sortie sensible dans le rapport.

| Commande future | Entrée/prérequis | Sortie attendue et erreur probable |
|---|---|---|
| `git status --short` | dépôt local | état des fichiers ; arbre sale → tracer et résoudre avant promotion |
| `git rev-parse HEAD` | dépôt local | commit réel ; pas de commit → aucune attribution fictive |
| `docker compose -p pneumovision-ai config --quiet` | Compose/config approuvées | validation syntaxique ; résoudre variables sans exposer secrets |
| `docker compose -p pneumovision-ai build api web` | contextes et locks autorisés, budget vérifié | images locales ; arrêter si dépassement/droits/lock incompatibles |
| `docker compose -p pneumovision-ai up -d --no-build` | images et release autorisées montées RO | services démarrés ; erreur ports/permissions → G14 |
| `docker compose -p pneumovision-ai ps` | services | état réel ; health ne garantit pas ready |
| `curl.exe -i http://localhost:8080/health` et `curl.exe -i http://localhost:8080/ready` | port 8080 uniquement s'il est celui approuvé | JSON/status selon API ; 503 → ne pas prédire, auditer |
| `docker compose -p pneumovision-ai logs --tail 100 api web` | logs nettoyés | diagnostic local ; ne pas exporter corps/identifiants |
| `docker compose -p pneumovision-ai stop` puis `start` | recette locale et droits | arrêt/drain puis relance, recontrôle readiness |
| `docker compose -p pneumovision-ai down` | projet ciblé | retrait conteneurs/réseaux du projet ; pas de purge globale ni -v par défaut |

Colab/Kaggle : aucun besoin spécifique pour rédiger G15 ; G07/G08 restent propriétaires des procédures de recherche conditionnées aux droits et capacités. Aucun upload de dataset/poids, acquisition ou notebook dans cette étape. Pour les commandes API, G11/G14 donnent les exemples exacts ; le navigateur suit B6. Les commandes de tests appartiennent à G13/G14, pas une nouvelle suite à lancer.

## 13. Tests unitaires/intégration, assertions attendues et preuve future

Réutiliser Data §11 (DC01–DC32), IA §13 (MC01–MC38), API et ses API-T01–50, G13 §13 et G14 §13. Les plages proviennent des copies et registres déjà consultés ; ne pas créer de nouveaux IDs techniques. Chaque scénario ci-dessous est **not_run** : c'est une référence de recette documentaire, pas un test ajouté.

| Objet de preuve | Tests existants | Assertion à rapporter / preuve future |
|---|---|---|
| Contrats et chaîne Data | G13-T01–05 ; DC16/18/19/30/31, MC01/09/15/16 | versions, sept clés, droits et isolation effective ; attestation privée, résultat de refus non sensible |
| Bundle et promotion | G13-T06/07 ; MC17–22/34–37 ; API-T40–44 ; G14-T05/06 | six fichiers, hash/strict load, gates, refus mock ; preuve authentifiée |
| Upload et exemples | G13-T08–10, API-T13–20 ; G14-T13/26 | multipart exact, octets, refus format/droits, zéro forward en rejet |
| CanonicalDisplay/transport | G13-T11/12, API-T22–26 | PNG exact, dimensions, float32 LE et masque 0/1 bit à bit |
| Geometry/Viewer | G13-T13/14, G09/X21–26/34, G12-T37–42 | vrai navigateur, zoom/resize/alpha et zone inconnue, aucune ancienne couche |
| Partiel/entier | G13-T15/16/22, API-T30–35, G14-T15 | CAM_FAILED isolé vs CONTEXT_MISMATCH entier, statuts/nulls exacts, pas de faux score |
| Concurrence et purge | G13-T17/18/26, API-T36/37/46 | garde de tous forwards, annulation et nettoyage, preuve de non-mélange |
| Metrics/version/droits | G13-T20/21, MC28/31/38, API-T07–11/43 | entrées/statuts/méthode/identités autorisées, pas de recomposition |
| Recette et limites | G13-T25/28/29, G14-T09/11–15/20–22 | vrai parcours, ressources, sécurité, repli local et Go/No-Go |
| CI et sécurité | G13-T19/23/24/27, G14-T01–04/07/08 | profils et locks, non-root, pas de donnée/secrets, proxy local |
| Public conditionnel | G14-T25–30, G13-T32 | HTTPS, allowlist exemples, coût/quotas, retrait d'autorisation ; non requis si public No-Go |

Preuve à consigner dans les supports canoniques : ID test, date réelle UTC, commit, versions et environnement, précondition, fixture autorisée, assertion/oracle, commande, sortie expurgée, état not_run/pass/fail/blocked selon réalité, incident/correctif/retest, responsable/relecteur, niveau de diffusion. Conserver le journal détaillé en zone autorisée ; STATUS et results_summary ne contiennent que synthèses et refs communicables. Une capture seule ne suffit pas à prouver parité ni isolation. Les tests unitaires synthétiques ne prouvent pas une expérience médicale. Matrice complète de G13 §13.3 et G14 §13.1 prévalent, ne pas compter deux fois les assertions.

## 14. Erreurs, causes et correctifs

| Situation | Cause possible / correction future |
|---|---|
| README et app n'affichent pas même modèle | versions mélangées ; recharger metadata cohérentes, corriger doc et preuve, pas de renommage |
| Hash correct mais release non approuvée | intégrité ≠ authenticité ; bloquer avant load, obtenir preuve actuelle |
| Manifeste de test visible par M2 | ACL insuffisantes ; arrêt, audit, isolation réelle et nouvel audit/test vierge si nécessaire |
| Métrique externe C affichée 0 | statut deferred confondu avec valeur ; supprimer le faux chiffre, null + raison |
| Classe absente/label ambigu | revoir audit et mapping avant entraînement ; pas de conversion arbitraire |
| 400 INVALID_MULTIPART / FILE_MISSING / FILE_EMPTY | requête invalide ; corriger selon API §7.2, pas de score |
| 403 UPLOAD_FORBIDDEN | fichier hors politique ; choisir exemple autorisé, pas de contournement |
| 413 INPUT_TOO_LARGE | dépasser limite d'entrée ; choisir entrée admissible, ne pas redimensionner silencieusement |
| 415 UNSUPPORTED_MEDIA_TYPE / INPUT_FORMAT | type/format non admis ; rejet, pas de conversion automatique |
| 400 ou 422 INPUT_DECODE | corruption établie vs codec/contexte inadmissible ; 422 prudent si format reconnu et cause non établie ; 500 défaut interne avéré |
| 422 INPUT_DOMAIN / INPUT_PREPROCESS / INVALID_FORM_FIELD | entrée ou option non admissible ; 500 si preprocess défaut interne ; API §7 |
| 429 TOO_MANY_REQUESTS | admission bornée ; attendre, pas de réessai automatique non borné |
| 503 MODEL_UNAVAILABLE / SERVICE_UNAVAILABLE | release/droits/capacité ; arrêter prédiction, health distinct |
| 500 INTERNAL_ERROR | défaut interne/mismatch ; erreur entière, purge et audit, jamais partial opportuniste |
| 502/504 ou corps proxy non JSON | traiter indisponibilité ; pas d'analyse de score, repli local éprouvé si autorisé |
| Carte décalée ou masque invalide | refuser calque/résultat unsafe selon contrat, vérifier repère et transport ; G09/G13 |
| Ancien résultat après nouvelle image | réponse tardive/reset ; G12/G13-T18, purge et contrôle identité |
| Public impossible | local obligatoire, expliquer limites ; aucun fournisseur payant automatique |

API §7.1–7.2 contient le catalogue exhaustif des 21 codes internes et les branches HTTP : aucun nouveau mapping introduit ici. Les raisons et erreurs sont nettoyées ; pas de chemin, stack, ID patient ou hash dans messages et logs publics.

## 15. Optimisation stockage/RAM/CPU/GPU

Budget 0 DH : aucune dépense sans accord. Budget stockage de planification 100 Go, non mesuré :

| Poste | Go | Contrôle futur |
|---|---:|---|
| Bronze et archives | 65 | archive et extraction simultanées, originaux uniques autorisés |
| Manifestes et audits | 3 | Parquet et vues, pas de pixels binaires |
| Cache | 7 | dérivés bornés/reconstructibles, pas de cache patient web |
| Artefacts IA | 7 | runs et releases limités, pas de copies inutiles |
| Environnements Python | 8 | profils research/serve, locks, pas de redondance |
| Docker | 7 | images/caches projet, pas de purge globale |
| Réserve | 3 | aucune consommation sans arbitrage |
| Total | 100 | plafond |

Vigilance 80 Go, révision stricte 90 Go, arrêt nouvelles acquisitions/copies à 100 Go. `data/metadata/storage_budget.csv` futur contient mesures datées par poste et pics, pas des chiffres estimés présentés comme réels. Prétraitement à la demande, Silver/Gold logiques, pas de duplication d'originaux. CPU/GPU et mémoire : adapter batch et workers après mesure, un worker API initial, garde des forwards, limites de réponse, purge et capacité selon G07/G10/G13/G14. Rapporter froid/chaud, matériel, protocole et unités réels ; latence CPU chaude <5 s est indicative, pas un seuil clinique ou alternative de promotion. GPU local puis ressources cloud autorisées selon accès/capacité, CPU/réduction raisonnée si nécessaire ; aucun changement de plan scientifique automatique. Docker local obligatoire, mise en ligne conditionnelle, aucune facturation implicite. Ne pas consommer la réserve ou déplacer les données vers cloud sans accord.

## 16. Sécurité, droits, biais et limites scientifiques

| Catégorie | Zone privée / preuve | Communication autorisée seulement si validée |
|---|---|---|
| Données/annotations | originaux, IDs patients/études, chemins, provenance fine, droits et audits | noms/version source, conditions et agrégats approuvés, pas de patient public |
| Test réservé | manifestes, hashes, effectifs, exclusions, rapprochements, résultats avant gel | état minimal Go/No-Go ; après gel agrégats autorisés seulement |
| Training | attestation de vue et hashes autorisés à M2, runs et checkpoints | refs opaques, configurations non sensibles, statistiques autorisées |
| Release | six fichiers autorisés dans périmètre, approbation externe authentifiée | projection allowlist API, pas de digest global/test ; poids seulement si droit correspondant |
| Logs/captures | preuve nettoyée selon périmètre ; pas d'upload persisté | captures non-patient autorisées, status/ID éphémère non sensible |
| Secrets | configuration locale hors Git et build, permissions minimales | .env.example placeholders uniquement |

Le dépôt privé est un contrôle d'accès, pas une autorisation de redistribution. Publier code/licence, agrégats, poids, exemples, hébergement séparément après revue. Respecter révocation et rétention ; aucun patient, DICOM sensible, token, manifeste ou checkpoint non autorisé envoyé à ChatGPT, CI ou plateforme publique. Aucun identifiant réservé dans rapports/captures. Test d'accès réel par évaluateur, logs de refus sans divulguer contenu. Ne jamais utiliser le test final pour régler seuil/modèle/recette/plan. Limites : population adulte frontale auditée, labels indirects/hétérogènes, biais site/appareil/projection/âge et sous-groupes seulement si disponibles et autorisés ; pas de causalité médicale déduite. Grad-CAM non localisation validée ; score non clinique ; aucun usage clinique, diagnostic, triage, décision thérapeutique. Une future mise en service clinique exigerait validation, expertise, gestion des risques et conformité distinctes.

## 17. Livrables et critères d'acceptation

### 17.1 Acceptation documentaire actuelle

- [ ] Les 20 rubriques Index §5 sont présentes ; aucune rubrique supprimée.
- [ ] Les chemins suivent 05 §2 et les contrats ; aucun nouveau support obligatoire.
- [ ] Les six endpoints et artefacts sont exacts ; pas de changement de schéma ni d'identité.
- [ ] Les cartes et modèles sont prêts à compléter, sans preuves ni métriques inventées.
- [ ] Les plans et promotion correspondent à IA §8/12.1.1 et Data §8 ; pas de seuil alternatif.
- [ ] Les démonstrations CanonicalDisplay/Geometry/XAI, partiel/entier et erreurs respectent API et G09–G14.
- [ ] Les tests sont référencés, tous non exécutés ; C01 reste ouvert.
- [ ] Les 38 décisions, contrats et G01–G14 sont inchangés ; revue définitive par porteuse encore attendue.

### 17.2 Matrice ciblée de conformité des 14 corrections

Les références sont les sections originales, non des nouveaux IDs de décisions. « Repris » signifie contenu documentaire rédigé à partir des sections consultées ; ne signifie pas audit binaire, vérification complète du dépôt, ni validation opérationnelle.

| Correction | Référence normative | Emplacement / contrôle G15 | État documentaire |
|---|---|---|---|
| 1. Trame 20 | Index final V1.1 §5/5.1 | §§1–20, ordre officiel | repris |
| 2. Chemins | 05 V1.1 §§2,6–8 | §8, B1–B8 | repris, aucun nouveau canonique |
| 3. Six endpoints | API V1.2 §§2–3,5,7 | §7.2–7.3, §14 | repris |
| 4. Six artefacts | IA V1.2 §§10.1–10.6,12.2–12.3 | §7.4, §16 | repris |
| 5. Plans | IA §8, Data §§8.1–8.2, Index §1.2, 05 §4.1 | §18, B3 | repris ; alternatives et accord |
| 6. Dataset Card | Data §§5–9, notamment 8.1.1/8.2.1 | B2, §16, §18 | repris |
| 7. Model Card | IA §§3–5,8,10.4–10.5,12.1.1 | B3–B4, §18 | repris |
| 8. Confidentialité | Data §§5,7,8.2–8.3 ; IA §10.5 ; API §§3.4,6.5 | B2–B4, §16 | repris |
| 9. Canonique/Géométrie/XAI | IA §§6.3,7.1.2,7.3,9 ; API §§4.1–4.5,7.1 ; G09 ; G13-T11–16 ; G14-T15 | §7.3, B6, §13–14 | repris ; G10–G12 renvois contractuels, texte intégral non revérifié ici |
| 10. Promotion | IA §12.1/12.1.1 ; API §9.2–9.3 | §3.5, §18 | repris sans seuil alternatif |
| 11. Modèles rapport/démo | Index §2 G15 ; 05 §2 ; G14 §17 | B1–B8 | modèles à compléter |
| 12. Exercices/tests | Index §5/5.1 ; G13 §13, G14 §13, contrats | §§10–14 | 24 exercices + synthèse, 30 questions ; tests référencés |
| 13. Budget/local | Index §1.3, 05 §4, IA §8, G14 §§15/17–18 | §§6,12,15,18 | repris, non mesuré |
| 14. Traçabilité | Index §§5,7, DECISIONS 38, G13 §13.3 | présente matrice et bilan | revue ciblée, pas S6.19 |

Limites : les références textuelles consultées au cours des deux sessions ne certifient pas les octets Git. G04 corrigé complet non vérifié (C01). Les copies intégrales de G01–G08/G10–G12 et étapes 01–04 n'ont pas toutes été recontrôlées directement lors de la révision ; pour ces passages le contrat et l'index priment. Les corrections normatives ont été approuvées par la porteuse, mais le guide reste à valider.

### 17.3 Checklist de livraison future (aucune case cochée aujourd'hui)

| Élément | Responsable | Gate / preuve à obtenir |
|---|---|---|
| README et docs fonctionnelles/techniques, liens valides | tous/M3 | versions et état réel, revue |
| Dataset Card, manifestes et droits | M1/évaluateur | isolation, gel, attestation, preuves privées ; carte autorisée |
| Model Card et results_summary | M2 | protocole, résultats/statuts et limites, revue |
| Bundle six fichiers et droits | M2/M1/M3 | hash, intégrité, parité, approbation authentifiée |
| Contrats et tests G13 | tous | preuves réelles critiques, aucun mock en release |
| Local Docker G14 | M3 | démarrage, six routes et navigateur, relance/rollback/purge, ressources |
| Démo et soutenance | tous | parcours autorisé, captures réelles ou schémas légendés, secours local |
| Publication éventuelle | M1/M3 | droits spécifiques, licence, HTTPS/sécurité, coût et capacité ; No-Go public accepté si local satisfait |
| Rapport final | tous | résultats réels autorisés, sources, limites et bibliographie |
| Registres/gestion | M2 + tous | STATUS et DECISIONS cohérents, approbations réelles, écarts documentés |

Toute affirmation ou sortie non vérifiable reste explicitement non démontrée. Les AC de conception 01, recettes G13/G14 et gates IA priment sur cette checklist. Pas d'audit S6.19 dans G15. Le niveau complet IA ne suffit pas à valider le MVP global.

## 18. Replis A/B/C, distinction P0/P1/P2

### 18.1 Plans scientifiques et alternatives (IA §8, Data §8, Index §1.2)

| Plan | Développement | Test final | Conditions |
|---|---|---|---|
| A | RSNA + complément compatible approuvé (CheXpert candidat) | interne groupé + externe indépendant | complément admissible, droits et mapping ; VinDr préféré réservé en entier, seul test officiel consensus candidat |
| B | RSNA seul | interne groupé + externe indépendant | complément indisponible/incompatible/hors budget mais externe admissible ; approbation |
| C | RSNA seul | interne groupé ; externe différé | aucun externe admissible à temps après examen alternatives ; écart motivé et approuvé avant gel |

PadChest conditionnel en complément OU externe, jamais les deux ; PadChest-GR piste prioritaire si CheXpert échoue, parent PadChest non indépendant. REFLACX requiert images parentes MIMIC-CXR ; MIMIC-CXR-JPG faible priorité sans réannotation, externe nouvelle décision ; CANDID-PTX exploratoire tâche différente ; Shenzhen/Montgomery No-Go généraliste sans nouveau protocole. VinDr ne devient complément que sur nouvelle approbation explicite et réservation préalable d'un autre externe compatible. VinDr entier hors développement (y compris train officiel), consensus officiel seul candidat externe ; NIH/RSNA et parents/dérivés non indépendants. Respecter partitions officielles et labels réellement accessibles. Toute bascule documentée et approuvée avant gel, jamais sur scores de test ; A→B si complément échoue et externe admissible, A/B→C uniquement si externe non admissible/indisponible à temps. Pas de changement automatique GPU. Si RSNA non admissible, arrêt expérimental : fixtures synthétiques techniques seulement, pas de MVP IA fonctionnel.

### 18.2 Gates communs et promotion exacte (IA §12.1 et §12.1.1)

Les cinq gates communs s'appliquent à toute release réelle : (1) droits actuels sur sources/poids, entraînement, conservation, usage et remise, diffusion séparée ; (2) Data frozen, mapping exclusif et class_order approuvés, recette auditée et versionnée, split/protocole gelés, architecture/runtime approuvés, isolation effective ; (3) run réel et checkpoint sélectionné sur val selon règle préspécifiée, val mesurée communicable pour méthode servie, politique BN/trainables et traces, compatibilité commits training/export ; (4) six fichiers conformes, hashes, droits, tests techniques et parité/preprocessing/XAI attestés ; (5) revue M1/M2/M3, approbation authentifiée du périmètre, activation atomique et immuable RO, revalidation droits. Aucun gate remplacé par mock, fixture, simple chargement, métrique arbitraire ou capture. Les tests et critères G08/G13/G14 restent exigés.

| Niveau / plan | Obligatoire | Report et communication |
|---|---|---|
| Maquette mock | démonstration technique explicitement marquée, séparée | aucune promotion, pas de readiness réelle ni scores scientifiques |
| limited_demo A/B/C | gates communs + au moins un vrai E1/E2/E3 (E4 seulement A après dépendances), val mesurée communicable, recette du périmètre | interne/externe peuvent rester not_evaluated ; externe C deferred ; comparaison E1–E4/E5 non achevée signalée ; deferred_experiments exhaustif |
| complete_mvp A | E1–E4 réalisés, comparaison mono/multi préspécifiée, val réelle, test_internal et test_external E5 mesurés après gel pour modèles requis, agrégats communicables et recette globale | deferred_experiments=[] ; aucune évaluation obligatoire différée |
| complete_mvp B | E1–E3 réalisés, val, test_internal et E5 indépendant mesurés après gel, agrégats communicables et recette | deferred_experiments=[E4] ; aucune revendication multisource |
| complete_mvp C | E1–E3 réalisés, val, test_internal groupé mesuré après gel ; C motivé et approuvé après alternatives ; recette locale et limites | deferred_experiments=[E4,E5] ; externe deferred sans chiffre, complet au périmètre réduit uniquement |

Pour les splits obligatoires, measured signifie réellement mesuré, vérifiable et communicable pour ce destinataire. not_evaluated/deferred/not_applicable/withheld/invalidated ne satisfont pas le gate complet. Si métrique particulière non définie, null motivé et examen du critère G08 ; aucun seuil alternatif. Invalidation liée à fuite, intégrité ou protocole peut suspendre également limited_demo si gate commun affecté. Si test obligatoire non communicable à l'audience, limiter périmètre/destinataire après revue et approbation ou arrêter ; aucune rétrogradation automatique. Calibration/abstention P1 uniquement si preuves selon IA §10.4 ; elles ne dispensent pas des tests obligatoires. Une release limitée peut devenir complète uniquement par nouvelle version immutable, mêmes poids gelés si approprié, nouveaux agrégats/hashes et nouvelle approbation ; jamais édition en place ni sélection sur test. Le niveau IA n'autorise pas automatiquement public et ne remplace pas la recette globale.

### 18.3 Prérequis de groupes incertains (Data §8.1.1)

verified_patient admissible sous autres gates, groupement patient obligatoire ; study_only excluded par défaut, exception train seulement si protocole pré-gel approuvé, étude fiable et contrôles ; image_only/unknown excluded par défaut, train exceptionnel après preuve risque acceptable et accord M1/M2, jamais déplacement vers val/test. Tests patient-indépendants exclus pour ces groupes incertains ; évaluation exploratoire séparée uniquement préspécifiée et droits/admissibilité démontrés, limites explicites. Conditions cumulatives : raison absence ID, source/version/population/labels admissibles, étude groupée si disponible, filiation et audit bytes/pixels/proches, aucun groupe/cluster partagé avec val/tests ni fuite connue, risque résiduel approuvé avant gel, effectifs/couverture et sensibilité avec/sans incertains sur développement. Sinon grouping_unresolved. VinDr consensus sans patient ID exploitable : audit provenance et répétitions/chevauchements, externe exploratoire seulement si approuvé/admissible ; sinon plans selon gates. Ne pas annoncer indépendance patient démontrée. Groupes transitifs (patient connu, étude, doublons, filiation), namespace source ou liaison prouvée ; intersections vides. Couverture patient = lignes verified_patient / lignes périmètre ; dénominateur nul non calculable. Aucun seuil numérique ajouté.

### 18.4 Priorités et décision Go/No-Go

P0 : documentation vraie, PNG/JPEG et zoom simple, modèle réel conditionnel, Grad-CAM, mesures réelles et limites, six routes/artefacts, recette locale Docker, sécurité et droits. P1 : DICOM web local, réglages avancés, calibration/abstention, PDF de recherche/statistiques si périmètre approuvé ; non obligatoires au niveau complet. P2 : détection avancée, multimodal, PACS, etc., hors MVP. Mise en ligne est objectif conditionnel F17, jamais une dépense automatique. Repli Docker local indépendant des plans A/B/C.

Décision future : No-Go si droits/mapping/isolation/val/parité/intégrité/recette critique manquants ; maquette uniquement si autorisée et identifiée. limited_demo si tous gates communs et recette de démonstration satisfaits, reports explicites. complete_mvp si conditions de plan et recette globale satisfaites, local éprouvé ; public séparément après droits, HTTPS, sécurité, ressources/quotas et 0 DH. En l'absence de preuves, état actuel **aucun Go opérationnel**.

## 19. Ressources officielles vérifiées

Bibliographie reprise de G15 V1.0 (date de vérification déclarée dans ce document : 28 novembre 2026). Aucun nouveau contrôle Web lors de cette révision, ni preuve de version installée ; les passages ciblés et priorités restent ceux de la recherche antérieure.

Les références suivantes étayent des principes de documentation, de reproductibilité et de transparence ; elles **ne** prouvent aucune expérimentation propre à PneumoVision AI.

1. RSNA, **CLAIM 2024 Update**, checklist méthodologique en imagerie : https://pubs.rsna.org/doi/10.1148/ryai.240300 ; checklist pratique : https://rsna.github.io/claim/checklist.html . Priorité P0 — relire les rubriques données, méthodes, validation, limites pendant la rédaction.
2. Collins et al., **TRIPOD+AI (BMJ 2024)** : https://www.bmj.com/content/385/bmj-2023-078378 . Priorité P1 — vérifier la transparence d'un rapport sur modèle prédictif, sans suggérer une validation clinique.
3. Gebru et al., **Datasheets for Datasets** : https://arxiv.org/abs/1803.09010 . Priorité P0 — structurer la provenance, la composition, les biais et l'usage autorisé du dataset.
4. Mitchell et al., **Model Cards for Model Reporting** : https://arxiv.org/abs/1810.03993 ; documentation Model Cards : https://huggingface.co/docs/hub/main/model-cards . Priorité P0 — documenter chaque version, les performances et limites.
5. Selvaraju et al., **Grad-CAM, ICCV 2017**, version éditeur : https://openaccess.thecvf.com/content_iccv_2017/html/Selvaraju_Grad-CAM_Visual_Explanations_ICCV_2017_paper.html . Priorité P0 — comprendre cartes de saillance et limites d'interprétation.
6. PyTorch, **Reproducibility** : https://docs.pytorch.org/docs/stable/notes/randomness.html ; transfert : https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html . Priorité P0 — journaliser seed, environnement, variantes et limites de répétabilité.
7. FastAPI, **OpenAPI / metadata** : https://fastapi.tiangolo.com/tutorial/metadata/ ; fonctionnalités : https://fastapi.tiangolo.com/features/ . Priorité P0 — documenter les schémas réels à partir du contrat API validé.
8. Docker, **Compose quickstart** : https://docs.docker.com/compose/gettingstarted/ ; **Compose in production** : https://docs.docker.com/compose/how-tos/production/ . Priorité P0 — préparer la documentation opérationnelle, pas effectuer un déploiement.
9. GitHub, **About READMEs** : https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes ; bonnes pratiques : https://docs.github.com/en/repositories/creating-and-managing-repositories/best-practices-for-repositories . Priorité P0 — README, navigation et sécurité du dépôt.

**Temps pédagogiques indicatifs, non consommés :** README et cartes 45–60 min de lecture préparatoire ; reporting scientifique 45–60 min ; démo/soutenance 45–60 min ; revue de conformité 30–45 min. Ce sont des estimations de préparation et non un ajout automatique au planning validé.

Compléments : utiliser les références scientifiques officielles déjà recensées dans G05–G09 pour architectures et évaluation, G02/03 pour droits des datasets, G13/G14 pour tests/Docker. Ne pas prétendre qu'un lien prouve une expérimentation. Étape 7 indexera les ressources, sans la commencer ici.

## 20. Prompt exact pour la future session d'apprentissage et de réalisation

> Nous sommes en phase de réalisation autorisée de PneumoVision AI, G15 V1.1 validé. Consulte les trois contrats, G01–G14, les registres et preuves réelles autorisées du dépôt. Commence par B1, puis accompagne-nous progressivement : théorie simple, exercice, correction, remplissage du support canonique, revue et validation avant le bloc suivant. Ne fabrique aucune métrique, figure ou capture. Respecte la séparation des tests, droits, six endpoints et artefacts, plans A/B/C, promotion IA, local obligatoire et 0 DH/100 Go. Si une preuve manque, marque le blocage. Après chaque session, consigne fichiers, décisions, tests exécutés/non exécutés, preuves, limites et prochaine action dans STATUS, sans réécrire l'historique. Ne lance aucune opération non autorisée.

### Bilan S6.18 — V1.1, soumise à validation

- G15 V1.1 rédigé ; les corrections normatives identifiées précédemment ont été approuvées, mais le guide n'est pas définitivement validé. Les 20 rubriques et la matrice ciblée sont présentes. Modèles de rapport/slides uniquement ; aucun rapport ni présentation finale produit.
- 19/19 livrables rédigés, 18/19 validés (94,7 %) ; index 1/1, contrats 3/3, guides 14/15 validés ; Data 5/5, IA 7/7, Full Stack 5/5, G15 en attente ; préparation globale 5/11 validées, hors étape 0.
- 38 décisions, trois contrats et guides G01–G14 non modifiés ; C01 ouvert. Contrôles documentaires seulement, aucun test technique, installation, acquisition, implémentation, entraînement, inférence, mesure, déploiement ni Go opérationnel. Limites de consultation §17.2 ; comparaison Git et accords individuels restent à attester.
- STATUS : si original binaire non accessible, livrer journal additif séparé et l'intégrer localement sans reconstitution de l'historique. Empreinte d'un texte extrait ne vaut pas empreinte de l'original.
- Prochaine action : attendre validation définitive explicite de G15 V1.1 ; seulement ensuite S6.19 revue finale des 19 livrables. Étape 7 et réalisation non commencées.

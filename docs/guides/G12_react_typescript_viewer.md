# G12 — React, TypeScript et Viewer

**Version : V1.0 — finale validée sur le plan documentaire** · S6.15 · 28 novembre 2026  
**Chemin :** `docs/guides/G12_react_typescript_viewer.md`  
**Pilote :** M3 ; M2 vérifie alignement et scores ; M1 vérifie droits et exemples ; revue individuelle à attester.  
**Référentiel :** 38 décisions consolidées, 01–05, index V1.1 §§2–5, Data V1.1, IA/API V1.2 finales, G01–G11 et STATUS S6.14. Copies de travail consultées, Git non inspecté. Les contrats priment. **[E] essentiel P0, [A] approfondissement pédagogique, [P1] conditionnel, [P2] hors MVP.** Toutes les illustrations sont fictives, les fragments non exécutés et les tests futurs. Aucun fichier applicatif, installation, acquisition, entraînement, inférence, mesure ni déploiement. Prototype de recherche, non clinique.

## 1. Objectifs et acquis mesurables

À la fin de la réalisation future, l'étudiant saura expliquer le trajet fichier → requête → réponse → écran, lire les types stricts, distinguer état React et statut IA/HTTP, empêcher une réponse ancienne d'écraser une nouvelle, décoder les trois payloads, calculer le placement identique des couches, et afficher les performances autorisées sans inventer de chiffres. M3 réalise l'UI ; M2 doit pouvoir expliquer la géométrie et relire la projection ; M1 contrôle l'usage des exemples. Validation par exercices, questions et preuves futures §§10–17. Durées à fixer à l'étape 8.

## 2. Prérequis et dépendances

- G11 : les six routes, HTTP, erreurs, multipart, readiness, limites et droits. G10 : moteur et release ; G09 : géométrie, masque et Grad-CAM ; G08 : métriques et calibration ; G01/G03 : distinction pixels/rendu ; G02 : droits ; G04–G07 : provenance, modèle et expériences, sans reproduction côté UI.
- Savoir lire une variable, un tableau, une fonction et une condition. Aucune maîtrise préalable de React exigée. Node et npm seront vérifiés étape 10 ; ne rien installer maintenant.
- Le contrat API §5 est la seule définition des champs wire. Les types statiques ne remplacent pas les validateurs runtime. Les exemples de transport synthétiques ne constituent ni release promue ni évaluation.

## 3. Concepts théoriques progressifs

### 3.1 [E] HTML, CSS et JavaScript

HTML décrit la structure : `main`, `nav`, `section`, `h1`, `label`, `input`, `button`, `table`. Un bouton déclenche une action, un lien navigue. Une étiquette associée à l'input améliore l'accessibilité ; `accept` est une aide, non une validation de sécurité. CSS contrôle l'apparence : boîte content/padding/border/margin ; Flexbox pour une ligne, Grid pour les colonnes ; unités CSS px distinctes des pixels image. Un conteneur responsive ne doit pas étirer les couches séparément. JavaScript manipule valeurs et événements. `const` interdit la réaffectation, non la mutation d'un objet ; `let` est réassignable. `map` transforme une liste ; `filter` sélectionne ; ni l'un ni l'autre ne doit changer l'ordre scientifique des scores. Les modules `import/export` séparent les responsabilités. `async` renvoie une Promise, `await` suspend cette fonction sans bloquer le thread ; `try/catch/finally` gère échec et nettoyage. Une exception réseau diffère d'une réponse HTTP 422. DOM et état React ne sont pas le serveur.

```html
<label for="cxr">Image de recherche autorisée</label>
<input id="cxr" type="file" accept="image/png,image/jpeg">
<button type="button">Analyser</button>
```

Exemple HTML seul : aucun envoi, aucune preuve de format. En React, `htmlFor`, `onChange` et `onClick` remplacent les attributs correspondants.

### 3.2 [E] TypeScript

`number`, `string`, `boolean`, `null`, tableaux, tuples et interfaces décrivent les valeurs attendues. `type` permet unions littérales, `interface` décrit un objet. `T | null` exige la clé mais permet null ; `field?: T` permet absence ; ne jamais les confondre. `unknown` force une vérification avant usage ; `any` et `as PredictResponse` masquent les erreurs. `strict` et `strictNullChecks` sont essentiels. Un type générique `Decoder<T> = (value: unknown) => T` associe une validation et son résultat, sans prouver que le JSON est correct par le seul type.

```ts
type HW = readonly [number, number];
type ScoreMethod = 'softmax' | 'temperature_softmax';
type ClassScore = { class_index: number; class_label: string; score: number };
function displayPercent(value: number | null): string {
  return value === null ? 'Non disponible' : `${(100 * value).toFixed(1)} %`;
}
```

`number` représente aussi NaN, Infinity et fractions : contrôler finitude, intégralité, bornes à la réception. `displayPercent(0)` donne 0.0 %, null n'est pas zéro. Le formatage ne change jamais les scores du modèle.

### 3.3 [E] React et JSX

Un composant est une fonction qui retourne une description d'interface. JSX combine balises et expressions `{}` ; les props descendent du parent, les événements remontent par callbacks. Le state est un instantané du rendu, non une variable mutable instantanée. `useState` gère la valeur locale ; `useRef` conserve une référence sans provoquer de rendu ; `useEffect` synchronise avec une ressource externe, et son cleanup libère cette ressource. Hooks au sommet du composant, jamais conditionnels. Les clés de liste sont stables dans leur contexte (classe dans une release), pas un index trié. Un envoi sensible doit être initié par un événement volontaire, pas un effet de montage ; StrictMode peut répéter setup/cleanup en développement.

```tsx
function Scores({scores}: {scores: readonly ClassScore[]}) {
  return <ul>{scores.map(s => <li key={s.class_index}>
    {s.class_label}: {displayPercent(s.score)}
  </li>)}</ul>;
}
```

Le composant conserve l'ordre du serveur, sans argmax, softmax, seuil ou traduction arbitraire. Pour l'identité visuelle, le parent remonte le résultat avec la clé de requête/release ; pas de cache persistant.

### 3.4 [E] Vite et Tailwind

Vite sert les modules en développement (HMR) et construit des assets statiques. Le navigateur ne reçoit pas un serveur Node de production dans cette architecture. Tailwind v4 génère CSS à partir des classes utilitaires ; utiliser le plugin Vite correspondant à la branche validée, pas des commandes v3 copiées. Exemple de disposition : `grid grid-cols-1 gap-4 lg:grid-cols-2`, mobile par défaut, deux colonnes sur grands écrans ; vérifier au clavier et en zoom navigateur. Le Viewer gère son repère indépendamment de la mise en page. Les variables `VITE_*` sont publiques au build ; aucun secret, jeton privé ou chemin de dataset. Le client utilise la base API autorisée définie dans la configuration, de préférence même origine en service ; G14 décidera des détails proxy déjà prévus.

### 3.5 [E] Frontières de confiance

Le navigateur ne charge ni PyTorch ni poids ni manifestes, ne lit pas les répertoires Data et ne refait pas les traitements. Le serveur est autorité sur droits, admission, scores, abstention, classes et Grad-CAM. Le client contrôle la cohérence et le rendu, non la validité médicale. Les routes d'écran ne sont pas des endpoints API. Un mock de développement est explicitement étiqueté et absent de toute release réelle. Une image synthétique autorisée n'implique pas un modèle fictif.

## 4. Mathématiques utiles

### 4.1 [E] Mémoire et encodage

Pour Hc×Wc, N=Hc Wc. CAM : 4N octets, masque : N octets. PNG canonique : B octets mesurés (pas 3N imposé, compression sans perte sur raster d'affichage). Base64 de b octets : 4 ceil(b/3) caractères ASCII. Total encodé = 4 ceil(B/3)+4 ceil(4N/3)+4 ceil(N/3), plus JSON et champs. Pour Hc=600, Wc=800, N=480000 : CAM 1 920 000, masque 480 000 ; Base64 2 560 000 + 640 000 = 3 200 000 caractères hors PNG. Si B=120000 fictifs : 160000 supplémentaires, soit 3 360 000 hors structure. Ce n'est ni mesure ni limite approuvée. Une couche RGBA de rendu coûte 4N octets ; une seconde copie et la surface DPR augmentent le pic. Vérifier produit sûr, limites web et budget du corps avant décodage/allocation ; JSON string, octets, pixels, canvas et objets simultanés peuvent coexister. Le budget 100 Go concerne le stockage global du projet, pas la RAM navigateur.

### 4.2 [E] Repères et aspect ratio

Les tailles sont [H,W], les coordonnées [x,y], origine en haut à gauche, centres (j+0.5,i+0.5). Pour le viewport CSS de largeur Vw et hauteur Vh, facteur contain s=min(Vw/Wc,Vh/Hc). Dimensions affichées Dw=s Wc, Dh=s Hc. Marges ox=(Vw-Dw)/2, oy=(Vh-Dh)/2. Avec zoom z positif et translation (tx,ty) en pixels CSS autour du centre du viewport, on peut écrire x'=Vw/2+z(s x+ox-Vw/2)+tx ; y' analogue. La même transformation s'applique à l'image et à la CAM. Au MVP, zoom simple centré, translation facultative ; aucune modification du tensor. Exemple fictif : canonique [600,800], viewport 500×500 : s=0.625, Dw=500,Dh=375, ox=0,oy=62.5. Centre canonique (400,300) → (250,250). Pixel (j=100,i=200) a centre (100.5,200.5) → (62.8125,187.8125). Zoom 2 autour du centre → (-124.375,125.625), hors partie visible horizontalement : le conteneur clippe, ne modifie pas le masque. Avec DPR=2, backing canvas 1000×1000 pour viewport CSS 500×500 ; multiplier les coordonnées une seule fois via transform du contexte, pas dans les deux couches.

### 4.3 [E] Matrices IA et couverture

`raw_to_canonical` et `canonical_to_model` décrivent le preprocessing déjà exécuté, vecteurs colonnes homogènes, convention xy_pixel_edges. Le navigateur reçoit directement CAM et masque dans canonical_hw ; il ne doit PAS appliquer une nouvelle inverse ni reconstruire le masque à partir des rectangles. Exemple de lettrebox pédagogique : Hc=600,Wc=800, modèle 224×224, resize 168×224 et padding haut/bas 28, matrice canonique→modèle [[.28,0,0],[0,.28,28],[0,0,1]], model_valid_rect=[0,28,224,196], canonical_valid_rect=[0,0,800,600]. Ce n'est pas une recette imposée. Un crop peut rendre certaines zones inconnues. Masque 0 → transparent, même si chaleur 0 ; masque 1 et chaleur 0 → valeur faible valide, pas preuve d'absence d'anomalie. Rectangles sont demi-ouverts ; ne pas confondre bord et centre.

### 4.4 [E] Composition visuelle

Soit C la couleur affichée de la CAM issue d'une palette de rendu, I le pixel du PNG et a∈[0,1] l'opacité choisie. Si m=1, Cfinal=(1-a)I+aC ; si m=0, Cfinal=I. Illustration de rendu seulement, pas normalisation scientifique. La palette est une convention UI non normative à rendre lisible et accessible ; les float32 reçus restent inchangés. Choisir le rendu de couche RGBA masquée en résolution canonique, puis redimensionner ensemble avec l'image ; éviter une interpolation qui fuit sur les zones non couvertes, préférer échantillonnage nearest pour la couche masquée ou vérifier un clipping strict du masque. G13 vérifiera les cas limites en navigateur réel.

## 5. Dimensions et paramètres

| Objet | Forme/type | Usage |
|---|---|---|
| Fichier upload | File, octets autorisés | POST sans recompression |
| CanonicalImage | PNG L/RGB, uint8, [Hc,Wc] | affichage seul |
| Tensor IA | [1,3,224,224] float32 | jamais transmis |
| CAM | [Hc,Wc], float32 little-endian C | décodage exact |
| Masque | [Hc,Wc], uint8 0/1 wire | transparence |
| Geometry | HW, matrices 3×3, rect 4 | validation, provenance |
| Scores | K objets ClassScore | ordre class_order audité |
| Confusion | K×K, vrai en ligne, prédit colonne | lecture seulement |
| Canvas | dimensions CSS et backing DPR | rendu et mémoire |

K n'est pas codé à 3, même si trois catégories provisoires sont prévues. Les seuils et dimensions maximales effectives proviennent du profil autorisé ; les limites client additionnelles ne peuvent être fixées qu'après mesure et approbation. Ne pas afficher des valeurs de fixture en production.

## 6. Technologies, versions et choix déjà validés

Selon 04 §versions, T04-06/07 et 05 : React/React DOM 19.x alignés, TS 5.9.x, Vite 8.x (repli 7.x), Node 24 LTS (22 LTS ≥22.12 en secours), Tailwind/plugin Vite 4.x alignés. Vitest 4.x et RTL 16.x candidats ; Recharts 3.x conditionnel, tableau HTML toujours possible. Playwright conditionnel G13 ; Cornerstone3D et DICOM avancé facultatifs, pas de dépendance obligatoire ajoutée. Versions candidates documentaires et compatibilité réelle à vérifier étape 10 : package-lock, moteurs Node, peers, advisories, licence, gratuité, build. Fetch natif ; Viewer léger image + Canvas/CSS recommandé dans le choix existant, SVG possible pour cadre/repères, pas un DOM par pixel. Navigation via App et liens/état/historique, aucun routeur externe imposé. Pas de SSR, stockage persistant, Redux ou bibliothèque d'upload obligatoire.

## 7. Entrées, sorties et liens aux contrats

### 7.1 Six opérations (API §§2–5)

| Route | Consommateur | Traitement |
|---|---|---|
| GET /health | Home | processus vivant, pas modèle prêt |
| GET /ready | Home/Analyze | 200 ok ou 503 not_ready même schéma, bloque l'envoi si non prêt |
| GET /api/v1/model-info | Home/Analyze/About/Performance | identités, classes, limites, modes, capacités, avertissement |
| GET /api/v1/metrics | Performance | métriques et états autorisés, null ≠ 0 |
| GET /api/v1/examples | Analyze | catalogue exact, droits, sélection et File |
| POST /api/v1/predict | Analyze | file + include_gradcam optionnel; 200 ok/partial ou erreur |

GET sans corps/query métier. JSON UTF-8, Accept application/json, no-store ; request_id serveur cohérent avec X-Request-ID si accessible (CORS côté G11). Ne pas confondre avec identifiant local de requête. Pas de route inventée. Pas d'ID exemple en POST, pas de modèle sélectionné par client. Ready 503 attendu, error 503 générique possible si panne. Refuser un contenu non JSON/incohérent ; pas de fallback médical.

### 7.2 Types TypeScript : transcription conceptuelle

Les schémas complets seront générés/transcrits à partir d'API §5, contrôlés par G13 ; ci-dessous déclaration pédagogique exhaustive des formes principales. Les alias number/string nécessitent les validateurs de bornes de l'API. Les clés requises nullable sont conservées. Les interfaces de présentation restent distinctes des wire types.

```ts
type P = number; type HW = readonly [number,number];
type Rect = readonly [number,number,number,number];
type Vec3 = readonly [number,number,number];
type Mat3 = readonly [Vec3,Vec3,Vec3];
type PromotionLevel = 'limited_demo'|'complete_mvp';
type Plan = 'A'|'B'|'C';
type Experiment = 'E1'|'E2'|'E3'|'E4'|'E5';
type TrainingExperiment = Exclude<Experiment,'E5'>;
type ScoreMethod = 'softmax'|'temperature_softmax';
type Format = 'png'|'jpeg'|'dicom';
type AdmissionMode = 'authorized_upload'|'approved_examples_only';
type BaseResponse = {request_id:string; api_version:'1.2'};
type ResearchResponse = BaseResponse & {research_only:true};
type ClassScore = {class_index:number; class_label:string; score:P};
type ScoringConfig = {method:ScoreMethod; temperature:number|null;
 calibration_ref:string|null; abstention_enabled:boolean;
 abstention_threshold:P|null; abstention_ref:string|null};
type DecodeLimits = {formats:Format[]; max_bytes:number; max_pixels:number;
 max_height:number; max_width:number; max_decoded_bytes:number;
 dicom_transfer_syntaxes:string[]};
type TransportLimits = {max_multipart_bytes:number; max_response_bytes:number;
 max_examples:number; max_examples_response_bytes:number};
type HealthResponse = BaseResponse & {service:'pneumovision-api';status:'ok'};
type ReadyReason = 'MODEL_UNAVAILABLE'|'SERVICE_UNAVAILABLE'|'POLICY_UNAVAILABLE'|
 'CANONICAL_INTERFACE_PENDING'|'EXAMPLES_UNAVAILABLE';
type ReadyResponse = ResearchResponse & {status:'ok'|'not_ready';model_loaded:boolean;
 release_verified:boolean;prediction_available:boolean;gradcam_available:boolean;
 examples_available:boolean;model_version:string|null;promotion_level:PromotionLevel|null;
 reason_code:ReadyReason|null};
type ModelInfoResponse = ResearchResponse & {artifact_schema_version:'1.1';
 model_contract_version:'1.2';model_version:string;architecture:'cnn_baseline'|'densenet121';
 architecture_version:string;training_stage:'baseline'|'feature_extraction'|'finetuning'|'multisource';
 task:'exclusive_multiclass';input_shape:[null,3,224,224];input_dtype:'float32';
 output_dtype:'float32';output_type:'logits';num_classes:number;class_order:string[];
 mapping_version:string;preprocess_version:string;scoring:ScoringConfig;
 allowed_formats:Format[];web_limits:DecodeLimits;plan:Plan;experiment_id:TrainingExperiment;
 promotion_level:PromotionLevel;deferred_experiments:Experiment[];limitations:string[];
 prediction_available:boolean;gradcam_available:boolean;admission_mode:AdmissionMode;
 transport_limits:TransportLimits;warning:string};
type ExamplePublic = {example_id:string;title:string;format:'png'|'jpeg';
 media_type:'image/png'|'image/jpeg';byte_length:number;data_base64:string;
 license_note:string;redistribution_verified:true;is_synthetic:boolean;research_only:true};
type ExamplesResponse = ResearchResponse & {status:'available'|'not_available';count:number;
 items:ExamplePublic[];reason:string|null;warnings:string[]};
type GeometryOp = {kind:'orientation'|'resize'|'crop'|'pad';input_hw:HW;
 output_hw:HW;matrix:Mat3;rect_xyxy:Rect|null};
type GeometryWire = {raw_hw:HW;canonical_hw:HW;model_hw:HW;raw_to_canonical:Mat3;
 canonical_to_model:Mat3;model_valid_rect:Rect;canonical_valid_rect:Rect;
 operations:GeometryOp[];interpolation:string;align_corners:boolean};
type CanonicalImage = {media_type:'image/png';encoding:'base64';hw:HW;channels:1|3;
 bit_depth:8;byte_length:number;data_base64:string};
type HeatmapPayload = {encoding:'base64';dtype:'float32';byte_order:'little';order:'C';
 shape:HW;byte_length:number;data_base64:string};
type ValidMaskPayload = {encoding:'base64';dtype:'uint8';logical_dtype:'bool';order:'C';
 shape:HW;byte_length:number;data_base64:string};
type CamError = 'CAM_CONSTANT'|'CAM_GRADIENT'|'CAM_GEOMETRY'|'CAM_FAILED'|'RESOURCE_EXHAUSTED';
type CamReason = 'IA_XAI_UNAVAILABLE'|'RESPONSE_LIMIT'|'XAI_RESOURCE_LIMIT'|
 'CLIENT_DISABLED'|'PREDICTION_ABSTAINED';
type GradCAMWire = {status:'ok'|'unavailable'|'not_requested'|'not_applicable';
 class_index:number|null;class_label:string|null;heatmap:HeatmapPayload|null;
 valid_mask:ValidMaskPayload|null;error_code:CamError|null;reason:CamReason|null;warning:string};
type PredictResponse = ResearchResponse & {status:'ok'|'partial';prediction_status:'ok'|'abstained';
 model_version:string;mapping_version:string;preprocess_version:string;promotion_level:PromotionLevel;
 plan:Plan;deferred_experiments:Experiment[];scores:ClassScore[];predicted_class:string|null;
 predicted_index:number|null;score_method:ScoreMethod;abstention_reason:string|null;warning:string;
 coordinate_convention:'xy_pixel_edges';reference_frame:'canonical_display';geometry:GeometryWire;
 canonical_image:CanonicalImage;gradcam:GradCAMWire};
```

```ts
type Split = 'train'|'val'|'test_internal'|'test_external';
type EvalSplit = Exclude<Split,'train'>;
type Scope = 'aggregate'|'source';
type MetricStatus = 'measured'|'not_evaluated'|'deferred'|'not_applicable'|'withheld'|'invalidated';
type EvaluationScoring = {method:ScoreMethod;temperature:number|null;calibration_ref:string|null};
type PerClassMetric = {class_label:string;support:number;precision:P|null;recall:P|null;
 specificity:P|null;f1:P|null;roc_auc_ovr:P|null};
type LatencyMetric = {device:string;batch_size:number;n_trials:number;warmup_trials:number;
 mean_ms:number;p95_ms:number;scope:string;environment_ref:string};
type MetricEntry = {split:Split;scope:Scope;source:string|null;scoring:EvaluationScoring;
 status:MetricStatus;evaluated_at:string|null;n_examples:number|null;n_patients:number|null;
 confusion_matrix:number[][]|null;accuracy:P|null;macro_f1:P|null;roc_auc_ovr_macro:P|null;
 per_class:PerClassMetric[]|null;latency:LatencyMetric|null;reason:string|null};
type CalibrationEvaluation = {split:EvalSplit;scope:Scope;source:string|null;
 scoring:EvaluationScoring;status:MetricStatus;ece:P|null;brier:number|null;reason:string|null};
type CalibrationReport = {method:'temperature_softmax';calibration_ref:string;fit_split:'val';
 temperature:number;protocol_ref:string;evaluations:CalibrationEvaluation[]};
type AbstentionEvaluation = {split:EvalSplit;scope:Scope;source:string|null;
 status:MetricStatus;coverage:P|null;reason:string|null};
type AbstentionReport = {scoring:EvaluationScoring;threshold:P;abstention_ref:string;
 fit_split:'val';evaluations:AbstentionEvaluation[]};
type PublicMetrics = {artifact_schema_version:'1.1';model_version:string;dataset_release_id:string;
 mapping_version:string;split_version:string;preprocess_version:string;class_order:string[];
 evaluation_protocol_ref:string;evaluation_protocol_sha256:string|null;entries:MetricEntry[];
 calibration:CalibrationReport|null;abstention:AbstentionReport|null;limitations:string[]};
type MetricsResponse = ResearchResponse & {status:'available'|'not_available';
 promotion_level:PromotionLevel|null;plan:Plan|null;deferred_experiments:Experiment[];
 metrics:PublicMetrics|null;reason:string|null;warnings:string[]};
type PublicErrorCode = 'INVALID_MULTIPART'|'FILE_MISSING'|'FILE_EMPTY'|'INVALID_FORM_FIELD'|
 'UNSUPPORTED_MEDIA_TYPE'|'UPLOAD_FORBIDDEN'|'INPUT_TOO_LARGE'|'INPUT_FORMAT'|'INPUT_DECODE'|
 'INPUT_DOMAIN'|'INPUT_PREPROCESS'|'TOO_MANY_REQUESTS'|'MODEL_UNAVAILABLE'|'SERVICE_UNAVAILABLE'|
 'INTERNAL_ERROR'|'GATEWAY_TIMEOUT'|'METHOD_NOT_ALLOWED'|'ROUTE_NOT_FOUND';
type PublicError = {code:PublicErrorCode;message:string;retryable:boolean};
type ErrorResponse = BaseResponse & {error:PublicError};
```

Le wire ne contient ni logits, ni context_id, ni patient ID, ni chemins, ni release_id inventé. `CanonicalDisplay` est interne IA ; le type public est `CanonicalImage`. `GeometryWire` ne contient pas coordinate_convention/reference_frame : ces champs sont à la racine PredictResponse. `api_version` vaut 1.2, URI v1 ; `artifact_schema_version` 1.1 ; ne pas ajouter des versions absentes dans un endpoint. Toutes propriétés sont obligatoires, sauf option multipart. `Split` autorise train pour MetricEntry ; les rapports calibration/abstention ont EvalSplit plus restreint. Les schémas stricts API, et non ces alias TS, fixent la sémantique des entiers, probabilités, chaînes bornées et UTC.

### 7.3 Contrôles runtime et invariants

Avant rendu, vérifier type du corps, statut HTTP compatible avec schéma, clés exactes (sans extra), littéraux, champs requis, booléens sans coercition, entiers sûrs positifs ou non négatifs, nombre fini, dates et listes bornées. Refuser clé dupliquée avant construction de l'objet si validation stricte JSON exigée : `JSON.parse` et `response.json()` seuls écrasent les doublons ; choisir à l'étape réalisation une méthode de parsing strict bornée (review G13, aucune dépendance imposée maintenant). Ne pas appeler `as` pour remplacer la validation. Contrôler la taille du corps décompressé en lisant le flux par morceaux et en interrompant au plafond autorisé, pas seulement Content-Length (absent ou compressé). Le plafond d'amorçage pour GET avant réception de model-info reste à approuver après mesure, sans valeur inventée. Limites et mémoire locales vérifiées avant allocation, valeurs inconnues → pas de résultat affiché. Schéma valide ne prouve ni droit ni performance.

| Objet | Contrôles interchamps (API référence complète) |
|---|---|
| Ready | 200 ok implique flags nécessaires, identité/niveau, reason null ; 503 not_ready bloque prédiction, reason non null, flags prediction/gradcam false ; pas de modèle prêt déduit de health. |
| ModelInfo | class_order unique et longueur K ; input shape littéral ; scoring et calibration/seuil null selon activation ; formats uniques cohérents web_limits ; plans, reports, promotion et droits conformes §3.3/9. |
| Examples | count=items.length, IDs uniques, status/reason cohérents ; format↔MIME, longueur/décodage exacts, redistribution true ; plafonds total et item ; aucune association de version inventée. |
| Predict | même identité modèle/mapping/preprocess, plan, promotion, reports et méthode que snapshot cohérent ; K et ordre exacts ; valeurs [0,1], somme et argmax vérifiés seulement selon règles/tolérances approuvées (pas de décision recalculée) ; abstained → predicted_class/index null, raison non nulle ; ok → classe/index cohérents, raison null. |
| Geometry | matrices 3×3 finies affines inversibles, dernière ligne [0,0,1], opérations chaînées et tailles/rectangles bornés, contrôles API §4.3 selon tolérances approuvées ; model_hw=[224,224]. |
| Canonical + XAI | PNG valide, exact HW, L/RGB 8, signature et en-tête ; longueurs et shapes, identité unique, masques/valeurs vérifiés avant affichage ; règles d'état §7.4. |
| Metrics | disponibilité, identité, plan, ordre et méthode ; entrées uniques (split/scope/source/méthode), champs measured/non measured, effectifs, dimensions matrice, support, date, valeurs finies/null motivées ; liens rapports calibration/abstention, restrictions et statuts plan C (§5.4). Contrôle de cohérence uniquement ; aucune recomposition des métriques. |
| Error | code autorisé, message nettoyé, retryable bool, request_id ; HTTP approprié §7. Corps proxy non JSON traité localement comme indisponible. |

Une validation locale d'argmax signifie vérifier l'index déjà fourni, y compris égalité selon convention M2, non remplacer cet index ni produire une classe. Tolérance de somme/matrices doit venir des conventions approuvées, sans seuil local inventé ; en l'absence d'une politique compatible, bloquer le chemin de rendu et demander revue. Les contrôles privés (contexte IA, logits, preuve de droits) relèvent du backend ; l'UI ne prétend pas les répéter. Le garde strict doit couvrir aussi les états et tableaux imbriqués ; les fragments §9 ne sont pas un validateur complet.

### 7.4 Machine d'états et nullabilité

État UI local : idle → validating → uploading/processing (loading) → success/partial/error/abstention ; une annulation ou changement de fichier revient à idle/validating selon action. Fetch ne donne pas de progression d'upload fiable dans ce choix : indiquer « envoi et analyse en cours » indéterminé, pas de pourcentage fictif ni distinction temporelle inventée. L'état UI n'est jamais envoyé à l'API.

| HTTP / corps | État visuel | Carte |
|---|---|---|
| 200 ok + prediction_status ok + gradcam ok | success | deux payloads valides, cible exacte, code/reason null |
| 200 partial + prediction_status ok + unavailable | partial | cible conservée, payloads null ensemble, motif autorisé, pas de carte noire |
| 200 ok + option false | success ou abstention | not_requested, CLIENT_DISABLED, cible/code/payloads null |
| 200 ok + abstained + option true | abstention | not_applicable, PREDICTION_ABSTAINED, cible/code/payloads null |
| HTTP erreur ou JSON invalide | error | aucune prédiction ni overlay de cette requête |

Pour unavailable : IA_XAI_UNAVAILABLE avec code CAM_* réel ; RESPONSE_LIMIT avec code null ; XAI_RESOURCE_LIMIT avec code RESOURCE_EXHAUSTED ou null selon cause. Toujours warning, motif et classe ciblée valides. `CONTEXT_MISMATCH` est 500 entier ; l'UI ne peut le transformer en partial ; `CAM_FAILED` isolé peut être 200 partial si backend a prouvé prédiction valide. Pas de 206. Abstention conserve scores mais n'affiche pas de diagnostic, pas de predicted_class. Si l'utilisateur désactive CAM après résultat, changer seulement l'opacité/visibilité locale ou demander explicitement nouvelle analyse ; ne pas falsifier le statut déjà reçu.

### 7.5 Cohérence de version

Après une lecture prête, conserver snapshot de model-info validé pour la requête en cours (model_version, mapping_version, preprocess_version, class_order, score_method et plan/promotion/reports). Comparer ready/model-info sur les champs communs ; ne pas accepter résultat mélangé. Lors de la réception de PredictResponse ou PublicMetrics, comparer les identités et champs communs à ce snapshot. Si un changement survient, vider les données liées à l'ancienne version et recharger explicitement les métadonnées ; ne pas envoyer à nouveau un fichier sensible automatiquement. Le catalogue n'a pas de model_version : le recharger au changement de politique et laisser serveur vérifier l'identité des octets à l'admission. Un résultat valide et cohérent est étiqueté avec sa propre version, pas la version courante d'un autre appel. Ne pas présenter un ancien résultat comme actuel si disponibilité/droits retirés. Comparaison de version ne garantit pas absence de changement ultérieur ; le serveur recontrôle droits avant émission.

## 8. Chemins exacts du repository (05 §2)

```text
frontend/
  package.json
  package-lock.json
  index.html
  tsconfig.json
  vite.config.ts
  public/                   assets génériques exclusivement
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
```

Dockerfile, nginx.conf et .dockerignore existent dans la structure cible mais seront traités G14. `main.tsx` monte App ; App organise navigation et état partagé ; pages assemblent composants ; `Upload` ne réalise pas d'inférence, `Viewer` contient le même repère image/couche, `Heatmap` colorise et masque à l'affichage ; `Scores` formatage ; `Warning` messages non cliniques ; `api/client.ts` seul point de Fetch/validation transport ; `types/api.ts` wire types ; CSS global et Tailwind. Helpers internes dans fichiers existants au MVP, pas de nouvelle architecture obligatoire. Les tests de G12 sont ciblés et ne remplacent pas G13.

## 9. Réalisation future en petites sous-étapes

### 9.1 [E] Navigation et structure des pages

Home explique objectif, limites, accès Analyze, état health/ready ; Analyze choisit exemple ou fichier autorisé, consentement informatif, aperçu et bouton, résultat, avertissements, reset ; Performance lit métriques réelles, version, split/source, date, effectifs, statut et limites ; About présente méthodologie, provenance autorisée, équipe, limites, aucun diagnostic. Pas de page supplémentaire obligatoire. Navigation accessible avec lien actif, titre de page et gestion du focus ; choix léger via App, liens réels ou historique navigateur selon réalisation, retour/avance testé. Éviter URL avec fichier/ID sensible. Sur mobile : une colonne, commandes de zoom/alpha accessibles ; large : deux colonnes. Ne pas placer toutes les données dans une variable globale persistante.

```tsx
function Warning({message}: {message:string}) {
  return <aside aria-label="Limites d'utilisation">
    <strong>Usage de recherche uniquement.</strong> {message}
  </aside>;
}
```

React échappe le texte ; pas de dangerouslySetInnerHTML pour les messages API. L'avertissement scientifique obligatoire vient aussi du résultat ; garder sa signification fidèle. Une couleur seule n'indique jamais disponibilité ou classe.

### 9.2 [E] Client Fetch et validation progressive

Exercice de lecture : une fonction reçoit un chemin prédéfini et un décodeur `Decoder<T>`, obtient une réponse, lit un corps borné, parse strictement vers unknown, valide et retourne T. Les trois fonctions `readBoundedJson`, `parseReady` et `parseError` ci-dessous désignent des helpers futurs, non implémentés ici. Pas de promesse qu'un `fetch` rejette pour 404/500. Traiter 503 de readiness séparément, erreurs de réseau/abort et erreurs proxy. Vérifier status et type de contenu, X-Request-ID si disponible, corps strict. Le signal doit être transmis jusqu'à lecture du corps.

```ts
async function getReady(signal: AbortSignal): Promise<ReadyResponse> {
  const r = await fetch(apiBase + '/ready', {
    method:'GET', headers:{Accept:'application/json'}, cache:'no-store', signal
  });
  const raw: unknown = await readBoundedJson(r, signal, approvedBootstrapBudget);
  if (r.status === 200 || r.status === 503) {
    // parseReady vérifie le schéma ET la correspondance status HTTP/corps.
    // Une 503 ErrorResponse valide est propagée comme erreur, pas comme ReadyResponse.
    return parseReadyOrThrowError(raw, r.status);
  }
  throw toUiError(raw, r.status); // erreur nettoyée, jamais corps brut
}
```

Même patron pour `getHealth`, `getModelInfo`, `getMetrics`, `getExamples` ; seule réussite métier HTTP 200 pour ces GET, vérifier schéma et statut de disponibilité. Les helpers de parsing sont à écrire en petites étapes, validés à partir du contrat. Pour apprendre un garde de forme : `typeof x === 'object' && x !== null && !Array.isArray(x)` avant accès ; tester `Object.keys` comparé à ensemble autorisé, `Number.isSafeInteger`, `Number.isFinite`, `Array.isArray`. Ne pas utiliser `Boolean(raw)` pour un booléen ni `Number(raw)` pour accepter chaîne. Les erreurs locales sont distinctes de PublicErrorCode, par exemple étiquette UI « réponse invalide » ; pas de code serveur inventé. La base est une configuration approuvée, pas une URL fournie par un utilisateur.

### 9.3 [E] Upload et catalogue

`Upload.tsx` lit `event.currentTarget.files?.[0]`, vérifie taille et format annoncés à titre préliminaire, domaine déclaré et politique d'admission. Pas de conversion image/canvas avant POST. Si DICOM P1 autorisé localement, pas de preview DICOM brute obligatoire ; afficher le canonique après réponse ; aucun catalogue public DICOM. En mode approved_examples_only, désactiver l'import libre, choisir uniquement octets exacts du catalogue, serveur enforce. Contrôler budget multipart effectif en plus de taille de fichier (boundary et headers ajoutent des octets ; estimation client ne remplace pas mesure serveur). Pour le preview local PNG/JPEG, Object URL éphémère ; marquer « aperçu avant analyse », aucune superposition ; après réponse remplacer par canonical_image.

```ts
async function sendFile(file: File, includeGradcam: boolean, signal: AbortSignal) {
  const body = new FormData();
  body.append('file', file, file.name);
  body.append('include_gradcam', includeGradcam ? 'true' : 'false');
  const r = await fetch(apiBase + '/api/v1/predict', {
    method:'POST', body, signal, cache:'no-store',
    headers:{Accept:'application/json'}
  });
  // Le navigateur ajoute Content-Type multipart + boundary automatiquement.
  const raw: unknown = await readBoundedJson(r, signal, approvedPredictBudget);
  if (r.status !== 200) throw toUiError(raw, r.status);
  return parsePredict(raw, includeGradcam); // helper strict futur §7.3–7.4
}
```

Ne pas fixer manuellement Content-Type. Nom de fichier non fiable, ne pas afficher/journaliser le nom sensible ; éventuellement nom générique selon politique et format. `include_gradcam` peut être omis (défaut true). Ne pas envoyer `example_id`, `class_index`, `threshold`, URL ou autre part. Pour un exemple, décoder les octets stricts, vérifier type/longueur/droits, créer `new File([blob], 'example.png', {type: item.media_type})` avec extension correspondant au format (jpeg → .jpg). Aucune recompression, aucun `canvas.toBlob()` de l'aperçu. Pas de retry automatique d'un POST. 403 droit, 413 trop grand, 415 format, 422 domaine : expliquer l'action appropriée sans afficher exception brute.

### 9.4 [E] Requêtes concurrentes, annulation et stale responses

Supposons analyse A à t0, B à t1, B répond avant A. Sans garde, A remplace B. Deux protections complémentaires : AbortController réduit les travaux client inutiles (ne garantit pas arrêt serveur) et numéro local monotone invalide toute ancienne réponse, y compris après parsing/décodage asynchrone. Au changement de fichier, version, reset, navigation/unmount : incrémenter le numéro, annuler, supprimer preview/résultat, retirer canvas et ressources. Une ancienne erreur/finally ne doit pas changer l'état de B. Ne pas conserver un score A avec un PNG B.

```tsx
// Fragment de logique d'un composant, pas un fichier complet.
const generation = useRef(0);
const active = useRef<AbortController | null>(null);
function invalidate() {
  generation.current += 1;
  active.current?.abort(); active.current = null;
}
useEffect(() => () => {
  generation.current += 1; active.current?.abort(); active.current = null;
}, []);
async function analyze(file: File, include: boolean) {
  invalidate();
  const id = generation.current;
  const ctrl = new AbortController(); active.current = ctrl;
  setState({kind:'loading'}); // retire l'ancien résultat, libère via cleanup
  try {
    const wire = await sendFile(file, include, ctrl.signal);
    const result = await validateAndDecodeForSnapshot(wire, ctrl.signal);
    if (id !== generation.current || ctrl.signal.aborted) return;
    setState(toViewState(result));
  } catch (e: unknown) {
    if (id !== generation.current || ctrl.signal.aborted) return;
    setState({kind:'error', message:safeMessage(e)});
  } finally {
    if (id === generation.current) active.current = null;
  }
}
```

Les helpers, state et snapshot sont illustratifs. Capturer snapshot immuable avant envoi ; vérifier identité encore active après chaque await et avant commit. Préférer décodage sans Object URL dans le résultat, URLs créées uniquement pour état actif ; toute ressource déjà créée par une tâche obsolète doit être libérée dans son finally, même sans commit. Le timeout client doit être validé ultérieurement, jamais inventer de durée ; distinction annulation volontaire/timeout/réseau via motif local, pas faux code IA. Le POST reste déclenché par l'événement explicite. `useEffect` de chargement GET peut être répété et nettoyé ; dédupliquer proprement si utile, pas de cache de pixels. Concurrence backend protégée en G11 ; le navigateur ne gère pas ses hooks PyTorch.

### 9.5 [E] Base64 : décoder sans perte

Base64 standard avec padding, longueur multiple de 4, alphabet exact, pas data URI/whitespace/URL-safe. Avant `atob`, vérifier type, taille attendue entière sûre, bornes et longueur exacte ; vérifier padding et bits non utilisés (réencodage canonique ou contrôle bits final). Réencodage complet accroît mémoire, à mesurer ; exemple papier suivant utilise btoa pour petites fixtures, une solution bornée est à prévoir pour grandes réponses. Vérifier ensuite `bytes.length`. Le nombre de pixels N doit être validé via HW positive, produit sûr et max_pixels, max_height/max_width, contraintes de mémoire ; contrôler 4N sûr avant allocation. Toutes constantes effectives viennent de la politique approuvée.

```ts
function decodeB64Small(s: string, expected: number, cap: number): Uint8Array {
  if (!Number.isSafeInteger(expected) || expected <= 0 || expected > cap ||
      s.length !== 4*Math.ceil(expected/3) ||
      !/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))
    throw new Error('Encodage invalide');
  const binary = atob(s);
  if (binary.length !== expected || btoa(binary) !== s) throw new Error('Longueur/encodage');
  return Uint8Array.from(binary, c => c.charCodeAt(0));
}
```

Cette fonction n'accepte que chaîne déjà vérifiée ; cap approuvé et bornage du corps en amont ; pas de regex ou copie non bornée. Pour CAM, `new DataView(buffer, byteOffset, byteLength)` évite erreur de sous-vue ; getFloat32(offset,true) impose LE même sur hôte différent. Lire `i*W+j` sans transposition. Ne pas utiliser Float32Array directement comme décodeur dépendant de l'endianness. Conserver les octets d'origine ou valeurs float32 exactes ; pas de conversion scientifique en Uint8.

```ts
function readCam(cam: Uint8Array, mask: Uint8Array, n: number): Float32Array {
  // n, 4*n et les budgets ont été validés avant cet appel.
  if (cam.byteLength !== 4*n || mask.byteLength !== n) throw new Error('Dimensions');
  const view = new DataView(cam.buffer, cam.byteOffset, cam.byteLength);
  const values = new Float32Array(n);
  let covered = false;
  for (let k=0; k<n; k++) {
    const v = view.getFloat32(4*k, true), m = mask[k];
    if (!Number.isFinite(v) || v<0 || v>1 || (m!==0 && m!==1) || (m===0 && v!==0))
      throw new Error('Carte ou masque invalide');
    covered ||= m===1; values[k]=v;
  }
  if (!covered) throw new Error('Masque vide');
  return values;
}
```

Les métadonnées `dtype`, `byte_order`, `order`, `shape`, `logical_dtype` sont vérifiées avant appel. `readCam` ne recalcule ni normalisation ni constance scientifique ; le contrôle de validité du moteur reste autorité. Une carte invalide à réception provoque état erreur sans résultat affiché (contrat §5.3), pas conversion locale en partial. Pour rendu, masque est Uint8Array validé 0/1 ; pas de booléen généré par seuil de chaleur.

### 9.6 [E] PNG canonique et durée de vie

Le backend retourne `canonical_image.data_base64` = octets PNG exacts de CanonicalDisplay. Vérifier signature, IHDR (largeur/hauteur, bit depth 8, type couleur 0 ou 2 cohérent avec channels), absence des métadonnées interdites selon API, bornes chunks et décodage, dimensions effectives égales à canonical_hw, sans redécoder de manière scientifique. Ne pas prétendre que seul IHDR prouve validité ; contrôle complet serveur et navigateur (parse borné + décodage image). PNG d'affichage seul, pas source de l'inférence. Blob mime imposé et validé, pas data URL arbitraire. Préférer objet Blob en mémoire, Object URL créée dans composant uniquement quand affiché. Nettoyer sur remplacement/unmount/error, pas trop tôt avant chargement.

```tsx
function CanonicalPreview({blob}: {blob: Blob}) {
  const [url,setUrl] = useState<string|null>(null);
  useEffect(() => {
    const next = URL.createObjectURL(blob); setUrl(next);
    return () => URL.revokeObjectURL(next);
  }, [blob]);
  return url === null ? null : <img src={url} alt="Image canonique de recherche" />;
}
```

Monter ce composant avec clé request_id du résultat, pour éviter un rendu transitoire ancien lors du changement de blob ; contrôle d'erreur décodage/image avant résultat visible, et dimensions `naturalWidth/Height` au chargement. Le fragment démontre le cycle de vie uniquement, le Viewer final gère aussi repère et validation. `new Blob([bytes], {type:'image/png'})` utilise les octets exacts, aucun tag ajouté. Libérer aussi les ImageBitmap (`close` si utilisé), canvas, refs, buffers et listeners ; JS GC non déterministe, révocation URL ne garantit pas effacement mémoire immédiat. Ne jamais promettre effacement sécurisé du navigateur.

### 9.7 [E] Viewer léger et Heatmap

Proposition de présentation compatible 05 : conteneur avec overflow hidden, une surface de ratio Wc:Hc contenant PNG et couche Canvas transparente, même origine et taille CSS, même transform de zoom. Le canvas de couche peut avoir backing Wc×Hc pour construire le raster RGBA une fois ; le CSS redimensionne ensemble. Alternative canvas de viewport avec DPR et drawImage des deux sources, une seule transformation ; ne pas mélanger les deux approches. SVG peut contenir `<image>` et cadre, pas besoin de milliers de rects. Éviter `object-fit:cover` ou `width:100%;height:100%` séparés. Si responsive, mesurer zone via ResizeObserver (cleanup), recalculer contain et non la CAM. Quand la zone est 0×0 (onglet masqué), attendre une dimension positive ; prévenir allocation nulle ou excessive.

```ts
// Convention de rendu pédagogique : palette simple, non scientifique.
function makeOverlay(values: Float32Array, mask: Uint8Array, w:number, h:number) {
  const rgba = new Uint8ClampedArray(4*w*h); // budget prévalidé
  for (let k=0; k<w*h; k++) {
    if (mask[k]===0) continue; // RGBA initial zéro, alpha transparent
    const v = values[k];
    rgba[4*k]=Math.round(255*v);
    rgba[4*k+1]=Math.round(255*(1-v));
    rgba[4*k+2]=0;
    rgba[4*k+3]=255;
  }
  return new ImageData(rgba,w,h);
}
```

Cette quantification ne touche que la couleur d'affichage, pas le payload float32 ; palette illustrative à revoir accessibilité, ne pas confondre couleur avec diagnostic. `putImageData` sur canvas Wc×Hc, image source alignée. Appliquer alpha global via CSS opacity à la couche seule ; si masque 0, reste transparent pour toute alpha. Le zoom se fait sur parent commun (transform-origin center), pas uniquement heatmap. Rendu masqué sans fuite : vérifier pixel synthétique bord de crop, utiliser nearest/clip exact selon méthode retenue. Contraste/luminosité P1 affectent uniquement image affichée, pas CAM, sans changer pixels envoyés. P0 zoom simple, reset, réglage opacité, légende « intensité relative de la carte », mention zones non couvertes inconnues, option masquer. Accessibilité : boutons zoom +/-/réinitialiser, label slider, valeurs et textes, focus et pas de dépendance à couleur. Aucune annotation clinique ou segmentation. Pas de rotation/flip P1 improvisés ; si ajout ultérieur, même transform aux couches et tests.

### 9.8 [E] Performance et About

`PerformancePage` valide MetricsResponse, compare model_version/mapping/preprocess/class_order avec model-info ; `not_available` montre raison, éventuellement états autorisés si metrics non null. Table `split`, `scope/source`, `scoring.method`, statut, date, `n_examples`, `n_patients`, accuracy, macro_f1, roc_auc_ovr_macro, détails par classe et matrice de confusion, latence et contexte. Afficher null « non disponible » avec motif, jamais 0 ou chaîne vide trompeuse ; rendre 0 mesuré comme 0. `measured` seul autorise les chiffres réellement communicables. Les six états restent distincts, notamment withheld ≠ not_evaluated, deferred ≠ échec, invalidated ≠ performance zéro. `calibration` et `abstention` rapports conditionnels ; afficher méthode, fit_split=val, protocole/référence et couverture quand mesurée. Brier non nécessairement ≤1 ; ne pas modifier. Ne pas confondre coverage d'abstention et couverture du masque. Comparaison brute/calibrée uniquement selon lignes du même protocole autorisé, pas agrégation côté frontend. Matrice ligne vraie, colonne prédite, libellés selon class_order. Pas de graphique de courbe ROC fabriquée à partir d'AUC. Recharts conditionnel, tableau accessible suffit. About explique provenance publiable, plan A/B/C, limites et non clinique, sans révéler les preuves privées.

### 9.9 [E] Ordre de réalisation et preuves

| Bloc futur | Travail minimal | Preuve attendue (non réalisée) |
|---|---|---|
| B1 | HTML/TS/React, navigation, Warning | 4 pages accessibles, aucune API inventée |
| B2 | types/api et client GET, validation runtime | health/ready et erreurs distinctes, modèle/metrics/exemples cohérents |
| B3 | Upload, File/Blob, FormData, preview | exactement deux parts max, droits et limites respectés |
| B4 | Analyze state, abort/génération, snapshot | réponses inversées ne mélangent pas les données |
| B5 | décodage exact, PNG canonique, Viewer | alignement et masque vérifiés sur fixtures synthétiques |
| B6 | scores, performances, limites, accessibilité | valeurs null/stats et versions exactes |
| B7 | tests ciblés Vitest/RTL + contrôle navigateur | rapports sans pixels privés, critères §17 |

Après chaque bloc, faire expliquer les entrées/sorties et formes par M3 ; M2 relit la science, M1 les droits. Ne pas démarrer le bloc suivant si un invariant échoue. Les fragments du guide restent des supports de compréhension : aucun code applicatif prêt à exécuter ni environnement créé.

## 10. Exemples fictifs et exercices corrigés

Tous les exemples sont de papier, pas de résultats réels. Les deux JSON suivants sont des objets complets de leurs schémas respectifs (identifiants illustratifs, pas de serveur).

```json
{"request_id":"toy-health","api_version":"1.2","service":"pneumovision-api","status":"ok"}
```

```json
{"request_id":"toy-ready","api_version":"1.2","research_only":true,"status":"not_ready","model_loaded":false,"release_verified":false,"prediction_available":false,"gradcam_available":false,"examples_available":false,"model_version":null,"promotion_level":null,"reason_code":"MODEL_UNAVAILABLE"}
```

Le premier correspond à HTTP 200, le second à HTTP 503. Les exemples PredictResponse complets et leurs octets illustratifs sont déjà dans API §10 ; les relire en entier plutôt que produire un second jeu de valeurs divergentes. Pour les exercices suivants, cacher la correction et expliquer à voix haute.

| Exercice | Correction attendue |
|---|---|
| E01. Différence HTML/CSS/JS ? | Structure/sémantique, apparence, comportement ; JSX décrit structure via JS. |
| E02. `const arr=[]; arr.push(1)` ? | Autorisé en JS, mais mutation directe du state React déconseillée ; créer un nouvel array pour mise à jour. |
| E03. `score?:number` vs `score:number|null` ? | Option omise vs clé requise nullable. Le wire exige la seconde si nullable. |
| E04. Pourquoi `as PredictResponse` ne suffit pas ? | Assertion compilateur sans validation de données reçues ; unknown + garde strict. |
| E05. L'utilisateur clique sur Analyser ; useEffect de montage ? | Non, handler volontaire ; effets pour synchronisation/cleanup. |
| E06. Health 200 et ready 503 : activer upload ? | Non ; health ne garantit pas release/capacité/droits. |
| E07. fetch renvoie 422 ; catch automatique ? | Non, vérifier status, parser erreur structurée si disponible. |
| E08. FormData exemple : ajouter example_id et fichier ? | Non, fichier exact et include_gradcam facultatif seulement. |
| E09. Quel Content-Type multipart fixer ? | Aucun manuellement : navigateur produit boundary. |
| E10. A démarre, B démarre, B termine, A termine ? | Annuler A et invalider génération ; seul B commit. |
| E11. CAM de 300×500 : taille binaire et Base64 ? | N=150000 ; 600000 octets CAM, 150000 masque ; Base64 800000+200000=1000000 caractères, hors PNG/JSON. |
| E12. Deux valeurs float32 0.5 et 1.0 : octets ? | 00 00 00 3f et 00 00 80 3f en little-endian ; lire offsets 0/4 avec true. |
| E13. Pixel i=2,j=4, W=10 : offset CAM et masque ? | k=24 ; CAM 96 octets, masque 24. |
| E14. Canonique [400,800], viewport 300×300 ? | s=.375 ; Dw=300,Dh=150 ; ox=0,oy=75. Centre (400,200) → (150,150). |
| E15. Modèle 224×224, carte [400,800] : inverse à refaire ? | Non, carte déjà en repère canonique ; mêmes dimensions PNG/carte/masque. |
| E16. Masque 0, CAM 0, alpha .8 ? | Pixel overlay transparent, image intacte ; hors couverture inconnue. |
| E17. 200 partial : afficher quelle image ? | PNG canonique valide + scores et motif ; aucune carte. |
| E18. Abstention avec trois scores non nuls ? | Scores conservés, predicted_class/index null ; pas de classe inventée, carte not_applicable si demandée. |
| E19. Accuracy null et accuracy 0 ? | Absence motivée vs mesure zéro réelle ; pas de conversion null→0. |
| E20. Métriques version X et prédiction Y ? | Ne pas fusionner ; invalider état dépendant et rafraîchir métadonnées, sans retry auto d'upload. |
| E21. Object URL remplacée : que faire ? | Cleanup révoque l'ancienne, retire les références et ressources; pas de garantie d'effacement physique immédiat. |
| E22. Un test affiche une heatmap sur PNG brute EXIF ? | Échec : utiliser canonique serveur, même repère. |
| E23. Un champ secret dans VITE_TOKEN ? | Exposé au build, interdit ; configuration frontend publique seulement. |
| E24. DPR=2 sur viewport 500×300 ? | Backing 1000×600 si canvas viewport ; 600000 pixels, RGBA 2 400 000 octets pour une surface, transform une seule fois. |

## 11. Questions de maîtrise

Répondre sans document, puis justifier avec la référence. Aucune note ou seuil officiel fixé ici.

1. Pourquoi un composant React doit-il être pur au rendu ? (Le rendu peut se répéter ; effets dans handlers/cleanup.)
2. Quel est le rôle de props, state et ref ? (Entrée, état de rendu, référence stable.)
3. Pourquoi les classes ne sont-elles pas hardcodées ? (Mapping audité et class_order de release.)
4. Comment différencier un type statique d'un garde runtime ? (Compilation vs contrôle de unknown.)
5. Que signifie `api_version=1.2` avec URI v1 ? (Révision du contrat, major URI stable.)
6. Quels six endpoints et quelles responsabilités ? (Table §7.1.)
7. Quel cas spécial pour ready 503 ? (ReadyResponse not_ready, parfois ErrorResponse de panne.)
8. Comment les exemples sont-ils analysés ? (Octets exacts → File → même POST.)
9. Pourquoi pas de Content-Type multipart manuel ? (Boundary automatique.)
10. Abort suffit-il pour stale responses ? (Non, garde génération après await et cleanup.)
11. Quelle différence entre `status` et `prediction_status` ? (Transport ok/partial vs ok/abstained IA.)
12. Pourquoi CAM_FAILED diffère de CONTEXT_MISMATCH ? (Échec isolé partial vs échec entier.)
13. Quelle taille et ordre des octets CAM ? (4N, row-major LE.)
14. À quoi sert DataView ? (Lecture explicite endianness et offset.)
15. Quel référentiel pour le Viewer ? (CanonicalDisplay, HTTP CanonicalImage.)
16. Quand une chaleur zéro est-elle transparente ? (Lorsque masque 0 ou alpha 0, pas par seuil.)
17. Quel effet du zoom sur l'inférence ? (Aucun ; transform visuel partagé.)
18. Pourquoi ne pas appeler le modèle depuis React ? (Frontière validée, droits/moteur serveur.)
19. Comment afficher une métrique withheld ? (État et motif, pas chiffres.)
20. Pourquoi les métriques d'abstention ne sont pas un masque anatomique ? (Protocole de décision vs couverture géométrique.)
21. Quels nettoyages lors de reset ? (Annuler, invalider, retirer résultat, révoquer URLs, libérer canvas/listeners/buffers.)
22. Pourquoi CORS n'est pas authentification ? (Politique lecture navigateur, pas contrôle des droits serveur.)
23. Quel lien entre promotion et mock ? (Aucun mock/fixture promu.)
24. Pourquoi G13 reste nécessaire ? (Tests croisés, sécurité, navigateur réel et release, non exécutés ici.)

## 12. Commandes futures (non exécutées)

À utiliser uniquement en phase réalisation autorisée, après étape 10, audit 11 et J1. Windows CMD depuis racine repo ; Node compatible et lock validés au préalable. Ne pas lancer aujourd'hui.

| Dossier / commande | Entrée et sortie attendue | Erreur probable |
|---|---|---|
| racine : `cd frontend` | dossier existant validé | mauvais chemin |
| frontend : `node --version` puis `npm --version` | versions effectives à comparer au profil | PATH absent |
| frontend : `npm ci` | package-lock approuvé, installation reproductible future | lock incohérent ou peer/moteur incompatible ; ne pas remplacer lock silencieusement |
| frontend : `npm run dev` | scripts validés, URL locale de dev | port pris, base API/CORS |
| frontend : `npm run build` | sources TS/CSS, assets statiques dist selon configuration | erreur TS/plugin ; vérifier type-check dédié selon scripts |
| frontend : `npm run test` | script futur à aligner package.json (Vitest/RTL) | DOM setup absent ; ne pas déclarer réussite sans preuve |

Aucune commande Colab/Kaggle utile au frontend. Docker réservé G14. Pas de téléchargement de données/poids pour vérifier le frontend ; fixtures synthétiques et services autorisés seulement. `npm run` exige scripts existants ; ne pas présumer leur présence. Éviter `npx` auto-installant un outil non approuvé.

## 13. Tests futurs — assertions et preuves

Tous les tests G12-Txx sont **not_run**. Vitest pour helpers, RTL pour comportements accessibles ; `setup.ts` prépare environnement DOM compatible (à vérifier étape 10). Les tests de pixels réels du navigateur, intégration FastAPI/IA, sécurité approfondie et recette E2E appartiennent à G13. Ne pas conclure à une preuve Canvas à partir d'un stub jsdom. Captures uniquement fixtures synthétiques, pas données patients. Une fixture peut être une réponse valide de transport avec version toy, explicitement test-only ; ne jamais la présenter comme release promue. Pour chaque test : noter version Git, environnement, fixture, assertion, sortie et statut réel ultérieurement.

| ID | Cas et assertion future | Fichier cible |
|---|---|---|
| G12-T01 | Health ok ne rend pas modèle prêt | api.test.ts |
| G12-T02 | Ready 503 not_ready reconnu ; aucune analyse | AnalyzePage.test.tsx |
| G12-T03 | 503 ErrorResponse distinguée de Ready | api.test.ts |
| G12-T04 | GET sans corps/query et Accept correct, six chemins exacts | api.test.ts |
| G12-T05 | 422 JSON erreur structurée ; aucun score | api.test.ts |
| G12-T06 | 502/504 non JSON, erreur transport sobre | api.test.ts |
| G12-T07 | champ absent, extra, type faux, null interdit → rejet | api.test.ts |
| G12-T08 | clés dupliquées / NaN / Infinity / entier non sûr → rejet | api.test.ts |
| G12-T09 | corps stream dépasse cap même sans Content-Length → abort | api.test.ts |
| G12-T10 | class_order dynamique, K et ordre exacts | api.test.ts |
| G12-T11 | score zéro et null distingués, absence de recalcul | AnalyzePage.test.tsx |
| G12-T12 | classe/index ou méthode incohérents → rejet | api.test.ts |
| G12-T13 | formulaire exact, boundary gérée par navigateur | api.test.ts (parts), G13 wire |
| G12-T14 | include_gradcam false textuel ; aucune part supplémentaire | api.test.ts |
| G12-T15 | fichier trop grand ou vide : rejet préliminaire, aucun POST | AnalyzePage.test.tsx |
| G12-T16 | mode exemples only : import libre désactivé | AnalyzePage.test.tsx |
| G12-T17 | exemple exact Blob/File, octets identiques après décodage | api.test.ts |
| G12-T18 | catalogue vide : raison et état, pas de mock | AnalyzePage.test.tsx |
| G12-T19 | double clic : requête active unique côté UI ou annulation explicite | AnalyzePage.test.tsx |
| G12-T20 | A/B réponse inversée : B seul rendu | AnalyzePage.test.tsx |
| G12-T21 | erreur tardive A ne remplace pas B | AnalyzePage.test.tsx |
| G12-T22 | reset/unmount pendant décodage : aucun commit tardif | AnalyzePage.test.tsx |
| G12-T23 | abort et timeout distingués, aucun retry auto POST | api.test.ts |
| G12-T24 | modèle change entre ready/info/predict : état invalidé | AnalyzePage.test.tsx |
| G12-T25 | metrics version différente : aucun mélange | api.test.ts |
| G12-T26 | base64 non canonique, URL-safe, padding/longueur faux → rejet | api.test.ts |
| G12-T27 | float32 LE synthétique, offset sous-vue exact | api.test.ts |
| G12-T28 | masque octet 2, non couvert chaleur non nulle → rejet | api.test.ts |
| G12-T29 | dimensions, dtype/order, N trop grand → rejet avant allocation | api.test.ts |
| G12-T30 | PNG signature/IHDR/canaux/profondeur/HW incompatibles → rejet | api.test.ts |
| G12-T31 | geometry affine, rectangles/operations invalides → rejet | api.test.ts |
| G12-T32 | partial valide : scores + canonique, pas de carte | AnalyzePage.test.tsx |
| G12-T33 | partial avec carte non nulle ou motif incohérent → rejet | api.test.ts |
| G12-T34 | abstained : raison et scores, aucun diagnostic | AnalyzePage.test.tsx |
| G12-T35 | not_requested/not_applicable cohérents avec option | api.test.ts |
| G12-T36 | CONTEXT_MISMATCH (code IA interne) → HTTP 500 INTERNAL_ERROR reçu par le frontend, erreur entière | AnalyzePage.test.tsx |
| G12-T37 | contain non carré : offsets et dimensions calculés | Viewer.test.tsx |
| G12-T38 | zoom/resize/DPR : même transformation des couches | Viewer.test.tsx (math), G13 pixels |
| G12-T39 | overlay RGBA : masque 0 alpha 0, masque 1 alpha valide | Viewer.test.tsx |
| G12-T40 | opacité modifie uniquement couche, pas float32/PNG | Viewer.test.tsx |
| G12-T41 | image canonique remplacée, URL précédente révoquée | Viewer.test.tsx |
| G12-T42 | image decode error → erreur et cleanup, pas overlay | Viewer.test.tsx |
| G12-T43 | métriques non mesurées/null, Brier et coverage sans recalcul | api.test.ts |
| G12-T44 | plan C external deferred sans chiffre | api.test.ts |
| G12-T45 | warnings et noms accessibles, contrôles clavier/labels | AnalyzePage.test.tsx |
| G12-T46 | changement fichier efface résultat et preview, réinitialise état | AnalyzePage.test.tsx |
| G12-T47 | strings API affichées comme texte, HTML non exécuté | AnalyzePage.test.tsx |
| G12-T48 | aucun stockage persistant/URL sensible ou log de payload | revue G12, G13 sécurité |

Fragment de test futur, non exécuté ; helper du §9.5 à extraire dans `api/client.ts` selon structure. Il illustre assertion, fixture et valeur attendue, pas une preuve de succès :

```ts
import {expect, test} from 'vitest';
test('lecture little-endian de deux valeurs', () => {
  const b = new Uint8Array([0,0,0,63,0,0,128,63]);
  const m = new Uint8Array([1,1]);
  expect(Array.from(readCam(b,m,2))).toEqual([0.5,1]);
});
```

Exemple RTL futur : rendre AnalyzePage avec client mocké strictement dans test, interroger bouton par `getByRole('button', {name:/analyser/i})`, déclencher événement, attendre état via `findByRole` ou texte accessible ; résoudre B puis A et vérifier qu'un seul résultat B est présent. Ne pas vérifier classes CSS internes comme preuve scientifique. Pas de code de test complet avant réalisation. G13 vérifiera intégration réelle avec serveur, multipart wire, scénarios sécurité et pixels de rendu.

## 14. Erreurs, causes et correctifs

| Symptôme | Cause probable | Action future sûre |
|---|---|---|
| ready 503 malgré health ok | release/capacité/droits indisponibles | désactiver analyse, message, relire readiness ; ne pas bypass |
| HTTP 400/415 | multipart mal formé ou MIME refusé | laisser navigateur boundary, vérifier champs et format autorisé |
| HTTP 403 | politique d'admission/droits | utiliser exemple autorisé si disponible, ne pas contourner |
| HTTP 413 | fichier/multipart/limites | informer, choisir entrée autorisée admissible ; ne pas recomprimer silencieusement |
| HTTP 422 | entrée domaine/décodage/preprocess non admissible | expliquer rejet ; pas d'auto-réparation scientifique |
| HTTP 429 | admission bornée | message de réessai volontaire, respecter indication serveur si présente |
| HTTP 500/503/504 | défaut, indisponibilité ou timeout | pas de résultat ; erreur sobre et request_id si autorisé |
| HTTP 200 partial | échec XAI isolé/limite | canonique+scores, avertissement, pas de carte |
| Score NaN ou types incohérents | schéma invalide | échec entier local, ne pas corriger ni normaliser |
| Carte transposée | H/W ou offset incorrect | appliquer [H,W], i*W+j, tests non carrés |
| Carte décalée | PNG brut, contain différent ou double inverse | canonique et couche même parent, aucune inverse IA |
| Zones inconnues colorées | masque ignoré ou interpolation fuite | alpha 0 strict, clipping/nearest testé |
| Mémoire croissante | URLs/canvas/buffers non libérés | cleanup, mesure des pics, limiter admission selon profil |
| 200 mais modèle changé | snapshot obsolète | vider résultats dépendants, recharger métadonnées, pas retry POST auto |
| `Failed to fetch` | réseau/CORS/abort | distinguer cause, revoir origine autorisée G11 ; jamais désactiver sécurité navigateur |
| StrictMode envoie deux POST | upload dans effet | déplacer dans handler volontaire, invalider tâches |
| Tailwind absent | plugin/version/configuration | vérifier v4 et lock, pas migration silencieuse |

## 15. Optimisation stockage/RAM/CPU/GPU

Le navigateur ne requiert ni GPU IA ni poids ; le moteur serveur demeure seul responsable des calculs. Éviter duplication de base64 et pixels dans plusieurs states/contexts ; conserver résultat actif unique, données numériques immuables et ressources de rendu nécessaires. Libérer JSON brut et bytes après décodage si plus utiles, garder float32 et masque tant que résultat affiché ; vérifier pics (parsing, Blob, PNG décompressé, RGBA, DPR). Recoloriser au changement de carte, pas à chaque mouvement alpha ; alpha CSS sur couche, zoom parent commun ; useMemo seulement si mesure utile, ne remplace pas cleanup. Pas de WebWorker obligatoire (approfondissement conditionnel si UI bloque et besoin démontré), ni GPU/WebGL ou Cornerstone3D imposés. Aucun chiffre de débit/latence/RAM garanti ; borner en fonction des mesures, profil web et cap local approuvé. Les 100 Go provisoires sont budget projet, 0 DH aucun service payant ; pas de dépendance lourde ajoutée sans justification. Éviter assets de dataset dans frontend/public, caches service worker et copies persistantes. G14 traite build/stockage Docker.

## 16. Sécurité, droits, biais et limites scientifiques

- Confidentialité : aucune image patient réelle sur démo publique, aucun fichier restreint sans autorisation locale explicite ; catalogue public synthétique/non-patient autorisé uniquement. Le contrôle UI n'est pas la preuve de droits : serveur refuse hors allowlist. Aucun upload automatique, analytics, suivi externe, logs de base64, noms fichiers, identifiants patients ou résultats ; aucune donnée dans localStorage, sessionStorage, IndexedDB, URL/query, service worker, cache persistant. Ne pas partager captures privées. Browser peut conserver des ressources hors contrôle : ne pas promettre effacement garanti.
- Vite : variables exposées publiques, secrets hors frontend/Git. Origine API fixe approuvée, HTTPS public conditionnel, pas de CORS wildcard imposé, `no-cors` ne résout pas validation ; pas de proxy arbitraire, HTML injecté ou rendu SVG upload. Les erreurs et textes API rendus comme texte. Types TS ne sont pas une barrière de sécurité. G13 vérifie défenses ; G11 applique validation serveur et purge.
- Avertissement persistant sur Analyze, Performance, About : recherche uniquement, pas diagnostic, pas triage, opacité ≠ pneumonie confirmée ; scores du modèle non probabilités cliniquement validées. Grad-CAM visualisation explicative, ni segmentation ni localisation pathologique validée. Zone non couverte inconnue, faible chaleur ne signifie pas absence d'anomalie. Aucun conseil thérapeutique. Les métriques ne prouvent pas généralisation sans test indépendant et protocole ; limitations plan C clairement visibles. Ne pas traiter la classe « absence d'anomalie annotée » comme certificat de normalité. Les classes et labels proviennent uniquement du mapping audité.
- Accessibilité : sémantique HTML, contraste lisible, focus visible, clavier, alternatives textuelles et `aria-live` pour loading/résultats, éviter annoncer répétitivement chaque mouvement slider. Indiquer classe/score, état XAI, version et avertissement en texte ; table avec en-têtes, légende et unités. Pas d'information uniquement par couleur. Responsive et zoom navigateur testés ; ne pas bloquer zoom utilisateur. Image alt décrit sa fonction et non un diagnostic. Les réglages visuels ne changent ni fichier envoyé ni scores.

## 17. Livrables et critères d'acceptation

Livrable documentaire présent : G12 V1.0, 20 rubriques, ressources vérifiées, 24 exercices et questions, 48 scénarios futurs. Acceptation documentaire : conformité 05/index/API/IA, absence de nouvelle route/algorithme, classes dynamiques, exemples fictifs, séparation G13/G14, limites non mesurées. Validation explicite de la porteuse avant G13 ; revue individuelle à attester.

| Critère opérationnel futur | Preuve requise (non exécutée) |
|---|---|
| G12-AC01 | Quatre pages accessibles, navigation et avertissements, responsive ; revue M3 |
| G12-AC02 | Six opérations consommées avec types exacts et garde runtime ; schéma et fixtures |
| G12-AC03 | Upload P0 PNG/JPEG et exemples exacts ; mode admission, erreurs et annulation |
| G12-AC04 | États ok/partial/abstention/error cohérents, aucune réponse obsolète |
| G12-AC05 | CanonicalImage + CAM/mask exacts, test non carré et zones couvertes, zoom/alpha P0 |
| G12-AC06 | Scores et métriques autorisées, versions cohérentes, null/withheld/deferred lisibles |
| G12-AC07 | Cleanup et confidentialité, mémoire bornée selon mesures, pas de persistance |
| G12-AC08 | Vitest/RTL ciblés avec preuves ; G13 recette croisée ultérieure ; pas de mock en release |

P1 DICOM upload contrôlé, réglages avancés et calibration/abstention affichés si validés et disponibles. Le frontend ne choisit aucun seuil ni mapping. L'absence de P1 non validé ne doit pas casser P0. Une release complète requiert les gates IA/API, pas simplement UI fonctionnelle.

## 18. Replis A/B/C et priorités

Plan A : multisource et externe indépendant selon gates ; plan B : mono-source avec externe indépendant ; plan C : mono-source et externe différé explicitement approuvé. Ne pas modifier les gates de promotion IA §12.1.1/API §9 : les expériences E1–E3, E4/E5 selon plan, mesures internes/externes requises, val et P1 conditionnel selon contrat. `limited_demo` est une vraie release promue limitée, non fixture ; `complete_mvp` uniquement si toutes conditions plan satisfaites pour audience. Afficher le plan et les expériences différées reçus, jamais déduire promotion à partir d'un score. Si aucun modèle autorisé, interface informative/non ready et tests synthétiques explicitement marqués hors release. P0 : pages, PNG/JPEG, aperçu, zoom, scores, Grad-CAM masque/alpha, erreurs, mesures et avertissements. P1 : DICOM local si profil, réglages avancés d'affichage, abstention/calibration si validées ; ne pas ajouter export/rapport comme obligation de G12. P2 : Cornerstone3D avancé, PACS, segmentation, multi-modal. Budget 0 DH, 100 Go ; Docker local reproductible et mise en ligne conditionnelle restent G14. Si mémoire insuffisante, discuter profil/limites et périmètre approuvé, pas réduire CAM silencieusement. C01 de G04 reste ouvert jusqu'à preuve du fichier corrigé, hors responsabilité G12.

## 19. Ressources officielles vérifiées et parcours conseillé

Recherche ciblée le 28 novembre 2026. Les liens suivants ont été retrouvés/consultés via les résultats officiels ; il s'agit de documentation de référence, pas de versions installées ni de test de compatibilité. Les explications du guide sont des synthèses et exemples propres. Étape 7 indexera ressources et durées ; aucune formation commencée ici.

| Priorité | Ressource officielle et passage utile | Résultat attendu |
|---|---|---|
| E | [MDN Core learning modules](https://developer.mozilla.org/en-US/docs/Learn_web_development/Core) — HTML/CSS/JS | Sémantique, mise en page, fonctions, événements |
| E | [TypeScript Everyday Types](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html) — unions, objets, null | Lire types wire |
| E | [TypeScript Narrowing](https://www.typescriptlang.org/docs/handbook/2/narrowing.html) — guards et unions discriminées | Valider unknown |
| E | [TypeScript Generics](https://www.typescriptlang.org/docs/handbook/2/generics) — type parameters | Comprendre Decoder<T> |
| E | [React Quick Start](https://react.dev/learn) — composants, listes, state | Écrire composant simple |
| E | [React Responding to Events](https://react.dev/learn/responding-to-events) — handlers | Déclencher upload volontaire |
| E | [React Synchronizing with Effects](https://react.dev/learn/synchronizing-with-effects) — cleanup et fetch | Éviter stale state |
| E | [React useEffect](https://react.dev/reference/react/useEffect) — setup/cleanup | Libérer ressources |
| E | [Vite Getting Started](https://vite.dev/guide/) — scripts, build, moteurs | Comprendre dev/build |
| E | [Vite Env and Modes](https://vite.dev/guide/env-and-mode) — VITE_* | Aucun secret client |
| E | [Tailwind Using Vite](https://tailwindcss.com/docs/installation/using-vite) — branche v4 | Lire configuration plugin |
| E | [Tailwind Responsive design](https://tailwindcss.com/docs/responsive-design) — breakpoints | UI adaptable |
| E | [MDN fetch](https://developer.mozilla.org/en-US/docs/Web/API/Window/fetch) — Promise et Response | Erreurs HTTP vs réseau |
| E | [MDN FormData](https://developer.mozilla.org/en-US/docs/Web/API/FormData) — append et fichier | Multipart exact |
| E | [MDN Using FormData](https://developer.mozilla.org/en-US/docs/Web/API/XMLHttpRequest_API/Using_FormData_Objects) — boundary | Ne pas fixer Content-Type |
| E | [MDN AbortController](https://developer.mozilla.org/en-US/docs/Web/API/AbortController) — signal | Annulation |
| E | [MDN DataView getFloat32](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/DataView/getFloat32) — byteOffset, littleEndian | Lecture exacte CAM |
| E | [MDN createObjectURL](https://developer.mozilla.org/en-US/docs/Web/API/URL/createObjectURL_static) — Blob URL | Preview éphémère |
| E | [MDN revokeObjectURL](https://developer.mozilla.org/en-US/docs/Web/API/URL/revokeObjectURL_static) — libération | Cleanup |
| E | [MDN Canvas tutorial](https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API/Tutorial) — images, transformations, pixels | Viewer léger |
| E | [Vitest Guide](https://vitest.dev/guide/) — assertions, async, setup | Tests helpers |
| E | [React Testing Library Intro](https://testing-library.com/docs/react-testing-library/intro/) — requêtes orientées utilisateur | Tests composants |
| A | [Testing Library user-event](https://testing-library.com/docs/user-event/intro/) — interactions | Tests clavier/clics, compatibilité à vérifier |

Parcours : R1 HTML/JS/TS puis React ; R2 Vite/Tailwind ; R3 Fetch/FormData/abort ; R4 DataView/Blob/Canvas ; R5 Vitest/RTL. Lire les sections ciblées et réaliser d'abord exercices papier §10, pas toutes les documentations. Les contrôles contractuels et scientifiques sont ceux des références internes, non déduits des tutoriels web. Les références de G11 et G09 complètent HTTP et géométrie sans duplication.

## 20. Prompt exact de la future séance d'apprentissage et réalisation

> Nous sommes en phase réalisation autorisée de PneumoVision AI, guide G12 V1.0 validé, bloc B1. Consulte les 38 décisions, index V1.1, contrats Data V1.1 et IA/API V1.2, G09–G12 et STATUS à jour. Explique-moi progressivement HTML/CSS/JS puis TypeScript et React au niveau étudiant, avec une démonstration, un exercice et une correction après ma réponse. Ne passe au code que par petits blocs validés ; explique entrées, sorties, dimensions, chemins, commandes CMD et erreurs. Respecte les six endpoints, ne recalcule ni scores ni preprocessing ni Grad-CAM, utilise exclusivement le canonique et masque serveur pour overlay. N'utilise que les fixtures synthétiques et ressources autorisées. Conserve 0 DH/100 Go et les limites approuvées ; ne présente aucun résultat fictif comme preuve. Après chaque bloc, demande validation et donne fichiers, tests exécutés avec preuves réelles, tests non exécutés, blocages et prochaine action. G13 et G14 restent distincts.

### Bilan S6.15 — rédaction et prochaine validation

G11 validé explicitement ; étape 6 : 16/19 livrables rédigés, 15/19 validés (78,9 %), index 1/1, contrats 3/3, guides 11/15 validés (12/15 rédigés). Data 5/5, IA 7/7 validés ; Full Stack 3/5 rédigés et 2/5 validés (contrat API + G11 ; G12 à valider), documentation finale G15 0/1. Préparation globale 5/11 validées (45,5 %, hors étape 0). Après validation G12 : 16/19 (84,2 %), Full Stack 3/5 validés. C01 ouvert ; Git, droits, mapping, parité, capacités, limites, évaluations et accords individuels à démontrer. Aucun test technique exécuté. Suite : attendre validation de G12, puis G13 uniquement sur demande. DECISIONS, contrats Data/IA/API et guides autres que G11 conservés inchangés. G11 finalisé uniquement statut et dénominateur historique de son bilan ; STATUS append-only. Aucun nouveau seuil ni fonctionnalité obligatoire.


### Validation finale S6.15

Validation documentaire explicite de G12 V1.0 par la porteuse, le 28 novembre 2026. Seule clarification de fond : G12-T36 distingue le code IA interne CONTEXT_MISMATCH de la façade HTTP 500 INTERNAL_ERROR. Bilan de rédaction et prompt antérieurs historiques. Aucun test technique exécuté.

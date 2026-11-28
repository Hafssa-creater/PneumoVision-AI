# G10 — Inférence, export et artefacts

**Version : V1.1 — finale validée explicitement — révision ciblée AV-API-01 / erreurs XAI** · S6.12 · 28 novembre 2026  
**Chemin :** `docs/guides/G10_inference_export_artefacts.md`  
**Pilote :** M2 ; M1 vérifie la liaison Data, M3 réceptionne et valide l'intégration future.  
**Référentiel normatif :** 38 décisions (D01–D10, A02-01–07, P3-1–6, T04-01–08, S05-01–07), préparation 01–05 V1.1, index V1.1, Data V1.1 et IA V1.2 (AV-API-01), G01–G09 validés, revue G04–G06 et STATUS. Ce guide ne modifie aucun contrat. [E] essentiel P0 ; [A] approfondissement facultatif ou P1, selon priorité approuvée. Tous les nombres d'exercice sont fictifs ou des calculs théoriques ; aucune exécution, acquisition de poids, installation, implémentation applicative, mesure ou entraînement.

## 1. Objectifs et acquis mesurables

[E] À la fin de la future session, savoir expliquer le trajet d'un checkpoint sélectionné sur validation jusqu'à une prédiction de recherche ; reconstruire une architecture locale, distinguer paramètre et buffer, vérifier les six fichiers et leurs liaisons, tracer le code et le preprocessing, expliquer le refus d'un bundle non fiable et restituer les types internes du moteur. Savoir calculer les dimensions, les coûts mémoire et les scores, contrôler la parité des deux passes et expliquer la différence entre service techniquement prêt et promotion autorisée. [A] comparer les optimisations CPU/GPU, quantifier les latences et comprendre les compromis des formats de sérialisation avancés. Les preuves de maîtrise et de recette seront obtenues en réalisation, pas aujourd'hui.

## 2. Prérequis et dépendances

G01/G03 traitent pixels et photométrie, G02 droits, G04 Dataset et isolation ; G05/G06 architectures, G07 sélection sur validation et entraînement, G08 évaluations et scoring, G09 Grad-CAM et projection canonique. G10 intègre ces composants sans refaire leurs algorithmes. Le contrat IA §§3–12 est la source normative ; Data §§8–9 régit les accès et l'interface Dataset. Les exemples de ce guide ne constituent pas une nouvelle API. S6.13 définira le contrat API après validation de G10 et de la clôture du bloc ; G11–G15 et la réalisation restent non commencés. Avant réalisation : préparation complète validée, étape 10 environnement, étape 11 audit, confirmation J1, droits et plan opérationnel approuvés. C01 G04 approuvée mais report local non vérifiable ; ne pas recréer G04. G05/G06 corrigés conservés.

## 3. Concepts théoriques progressifs

### 3.1 [E] Trois modes, trois responsabilités

| Activité | Entrées | Sortie | Modification des poids |
|---|---|---|---|
| Entraînement | train autorisé, cibles, recette et configuration | checkpoints privés, historique | oui, gradients + optimiseur |
| Validation | val autorisée, cibles | critère de sélection, choix P1 si autorisé | non pendant la passe ; choix ultérieurs sur val |
| Évaluation finale | test réservé, modèle et protocole gelés | agrégats réels autorisés | jamais, aucun réglage |
| Inférence | image admissible sans cible | logits, scores, classe ou abstention, XAI facultative à la requête | jamais |

La validation est une activité de développement. Le test interne/externe est une activité d'évaluation finale distincte ; l'API n'est ni un outil d'entraînement ni un accès au test. L'inférence seule n'est pas une mesure de qualité. Une heatmap ne démontre ni localisation clinique ni diagnostic.

### 3.2 [E] Du run à la release

`artifacts/runs/<run_id>/` contient les artefacts privés de recherche, dont éventuellement checkpoint meilleur et dernier pour reprise, état optimiseur/scheduler/scaler et références de configs. Le meilleur checkpoint signifie celui sélectionné selon le critère et le départage préspécifiés sur val, pas le dernier epoch ni le meilleur score test. G07 fixe la procédure ; G08 fournit les mesures réellement obtenues. L'export est un transfert contrôlé : sélectionner la référence attestée, reconstruire le modèle exact, contrôler le checkpoint, extraire le seul state_dict, préparer les quatre JSON conformes, vérifier parité, calculer les cinq hashes, obtenir les approbations, publier atomiquement en lecture seule. Aucun test réservé ne sert à départager les candidats. E5 est une évaluation, pas un run d'entraînement.

| Objet | Contient | Usage | Livraison |
|---|---|---|---|
| `state_dict` modèle | paramètres et buffers persistants, noms → tenseurs | reconstruire état dans architecture connue | `model.pth` uniquement |
| checkpoint de reprise | état modèle, optimiseur, epoch, scheduler, scaler, RNG selon protocole | reprise hors ligne autorisée | privé, pas de livraison runtime |
| modèle Python complet picklé | objet et références de classes | dépendant du code et risqué à charger | interdit au MVP |
| JSON | architecture, recettes, résultats, provenance | interpréter et auditer | quatre fichiers exacts |

Un buffer BN running_mean ou running_var est nécessaire à la sortie eval même sans gradient. `num_batches_tracked` est également un buffer persistant dans le profil DenseNet standard. `requires_grad` et mode train/eval ne sont pas restaurés comme politique de service par le seul state_dict : le moteur impose eval et gel des paramètres. Le snapshot ne doit pas être une référence Python mutable au state_dict d'un modèle poursuivant son entraînement ; la sauvegarde au moment de sélection ou la copie indépendante est nécessaire. Un fichier `.pth` n'indique pas à lui seul le contenu ni sa fiabilité.

### 3.3 [E] Les six fichiers et la frontière de confiance

| Nom exact | Rôle | Ne contient pas |
|---|---|---|
| `model.pth` | état tensors-only CPU chargeable dans architecture locale | optimiseur, objet modèle, code distant |
| `model_config.json` | forme, architecture, ordre de classes, scoring et XAI | paramètres d'entraînement secrets |
| `preprocess.json` | snapshot déterministe complet | nouvelle recette concurrente du YAML Data |
| `metrics.json` | résultats réels/statuts et méthodes | chiffres imaginaires, prédictions individuelles réservées |
| `provenance.json` | origine, commits, sélection, export, droits, promotion | patients, manifestes de test, secrets |
| `checksums.sha256` | cinq empreintes octet à octet | auto-hash, signature d'origine |

Dossier `artifacts/releases/<model_version>/`, exactement ces six fichiers. La confiance ne provient pas du manifeste lui-même : un adversaire peut changer poids et hash ensemble. Canal de livraison authentifié, approbations et droits actuels, copie immuable et contrôle local sont indispensables. Les preuves privées existent hors bundle dans le processus approuvé ; aucun septième fichier obligatoire. Un hash de la recette YAML de recherche n'est pas le hash du JSON exporté, et le hash du checkpoint source n'est pas celui du state_dict extrait. Ne pas comparer des empreintes de rôles différents comme si elles devaient être égales.

### 3.4 [E] Le moteur associé à une seule release

Configuration serveur de confiance → vérification provenance/droits → intégrité/schémas → reconstruction locale → load strict → eval/gel → contrôle synthétique futur → état ready autorisé. Puis, par requête : contenu borné et format validé → decode_image → DecodedImage → prepare_image → PreparedImage → predict → PredictionResult ; si XAI demandé et admissible, generate_gradcam sur ce même PreparedImage → GradCAMResult → contrôle de parité → adaptation M3. Pas de nouvelle lecture réseau, pas d'accès aux données de recherche, pas de téléchargement implicite de poids, pas de cache global d'activations. Le moteur est chargé une fois par instance de processus, pas par image. La readiness implique aussi la validité des droits et des gates, pas seulement l'existence d'un objet modèle. Un service vivant mais non prêt refuse les prédictions.

### 3.5 [E] Promotion et immutabilité

La promotion n'est pas une simple opération de copie. IA §12.1.1 impose val réelle et communicable, sélection documentée, intégrité, provenance/droits, recette et revue du périmètre, même pour `limited_demo`. `complete_mvp` exige en plus le programme scientifique du plan et les tests finaux prescrits. Un agrégat withheld, deferred, not_evaluated ou invalidated ne satisfait pas un test obligatoire. Le niveau limité ne remplace pas une autorisation publique, et le niveau complet IA ne suffit pas à valider l'intégration globale API/UI/Docker. Une mise à jour métrique même avec poids identiques crée une nouvelle release ; ne pas modifier une release publiée. Un retrait est une décision de contrôle d'accès/registre, pas une réécriture des preuves.

## 4. Mathématiques utiles — démonstrations

### 4.1 [E] Coût d'un tenseur et de l'état

Nombre de valeurs = produit des dimensions. En float32, 4 octets par valeur ; en int64, 8. Entrée unitaire = 1×3×224×224×4 = 602 112 octets = 0,57421875 Mio. B=16 : 9,1875 Mio. Les paramètres float32 du CNN G05 illustratif K=3 sont 23 779, soit 95 116 octets ≈0,091 Mio. DenseNet121 : 6 953 856 paramètres backbone + 1024K+K pour la tête. K=3 → 6 956 931 ×4 = 27 827 724 octets ≈26,54 Mio. Ce ne sont pas des tailles de fichiers mesurées. Ajouter buffers, métadonnées du conteneur, allocateur, activations et copies. Pour le profil torchvision standard G06, 41 824 canaux BN cumulés ; deux buffers float32 par canal = 334 592 octets et 121 compteurs int64 = 968 octets ; total théorique état = 28 163 284 octets ≈26,86 Mio, hors overhead et selon implémentation exacte à vérifier. Deux copies simultanées CPU de cet état ≈53,72 Mio, hors autres objets. Pas de gradient/optimiseur en prédiction simple ; XAI construit un graphe temporaire et son coût est distinct.

### 4.2 [E] Logits, Softmax et calibration

Soit z ∈ R^K. Pour éviter l'overflow, m=max(z), p_i=exp((z_i−m)/T)/Σ_j exp((z_j−m)/T), T=1 mathématiquement pour le brut ; le JSON brut stocke temperature=null. T>0 uniquement si calibrage P1 validé sur val ; mêmes logits bruts retournés. Somme des scores =1 (tolérance numérique approuvée), chaque p_i∈[0,1]. Avec z=[0,1,0], exp(−1)=0,367879 ; dénominateur 1,735759 ; p≈[0,21194156,0,57611688,0,21194156]. Classe B fictive. T=2 : p≈[0,2740686,0,4518628,0,2740686]. Le classement intravecteur reste identique pour T>0 en arithmétique exacte ; le classement interimages peut changer. Pas de Softmax dans forward ni avant CE. L'abstention P1 éventuelle compare max score non arrondi au seuil τ ; max<τ → predicted_class/index null, scores/logits conservés et raison explicite. À égalité avec τ, pas d'abstention. Un départage argmax suit la règle contractuelle d'ordre (premier indice en cas d'égalité selon IA §4). Exemple τ=0,6 et p brut ci-dessus : abstained, fictif uniquement. Les scores ne sont pas des probabilités cliniques validées.

### 4.3 [E] Géométrie et parité

Réutiliser G09 : repère continu des bords de pixels, x à droite, y vers bas, tailles [H,W], vecteur colonne. Exemple canonique 100×200, letterbox 224 : resize 112×224, s=1,12 ; padding vertical 56+56. Matrice canonique→modèle [[1.12,0,0],[0,1.12,56],[0,0,1]] (point décimal dans cette représentation). Un point (x=50,y=25) devient (56,84). Inverse (56/1,12,(84−56)/1,12)=(50,25). Rectangle utile [0,56,224,168] ; pas de preuve sur padding. La carte et le masque retournent à [100,200] ; normalisation sur région valide après projection. Même PreparedImage, mêmes matrices, même version et context_id dans les deux passes. Comparaison des logits par critère |a_i−b_i|≤atol+rtol×|b_i|, référence b et tolérances fixées avant tests ; aucune valeur définitive ici. L'égalité de l'argmax seule ne prouve pas la parité des scores. Un test de parité doit aussi contrôler dtype/shape, geometry et identité de contexte. Une divergence inexpliquée invalide la carte, pas de recoloration pour la masquer.

### 4.4 [E] Empreintes et latence

SHA-256 produit 256 bits = 32 octets = 64 caractères hexadécimaux. Une empreinte couvre une suite exacte d'octets ; espaces et fins de ligne JSON peuvent changer le hash sans changer le sens. Une représentation canonique sémantique n'est donc pas le manifeste de livraison. Streaming par blocs (par ex. 1 Mio candidat) limite mémoire du calcul sans modifier le digest. Vérifier les cinq fichiers et la source d'approbation, puis consommer exactement les mêmes octets, sans fenêtre de substitution.

Temps requête = admission + attente + décodage + preprocessing + transfert + forward + scoring + XAI éventuelle + sérialisation (selon périmètre mesuré, pas somme forcée si recouvrement). Moyenne = Σt_i/n ; p95 selon méthode de quantile préspécifiée. Exemple fictif de 5 mesures triées 80,90,100,110,120 ms : moyenne 100 ms ; nearest-rank p95 = rang ceil(0,95×5)=5 →120 ms ; d'autres estimateurs donnent un résultat différent, préciser le protocole. GPU asynchrone : mesurer fin effective, pas seulement lancement des kernels. Débit n/temps total distinct de 1/latence moyenne sous concurrence. Cible CPU chaud <5 s indicative de 01, pas garantie ni seuil clinique.

## 5. Dimensions, types et mémoire — fil rouge

| Étape | Forme | Type |
|---|---|---|
| contenu | octets bornés | bytes |
| pixels décodés | [H,W] ou [H,W,3] | dtype initial audité |
| image canonique | dimensions dépendantes orientation | représentation commune avant géométrie modèle |
| transformation spatiale | [224,224] ou [224,224,3] | plage et dtype recette |
| canaux et normalisation | [3,224,224] | float32 CHW |
| PreparedImage.tensor | [1,3,224,224] | float32 CPU |
| PreparedImage.canonical_display | raster [Hc,Wc] mono ou [Hc,Wc,3] | PNG 8 bits borné ; affichage uniquement, IA §7.1.2 |
| CNN (exemple) bloc 3 / GAP | [1,64,28,28] / [1,64] | flottant |
| DenseNet dernière activation / GAP | [1,1024,7,7] / [1,1024] | flottant |
| forward | [1,K] | float32 à frontière runtime |
| scores | [1,K] puis listes K | float32 CPU puis flottants |
| Grad-CAM activation/gradient | [1,C,h,w] | float32 profil de référence |
| carte brute / projetée | [h,w] / [Hc,Wc] | float32 |
| valid_mask | [Hc,Wc] | bool CPU |

Pour 3000×3000 mono uint16 : 18 000 000 octets décodés ≈17,17 Mio ; intermédiaire float32 ≈34,33 Mio ; carte float32 canonique ≈34,33 Mio ; masque bool à 1 octet ≈8,58 Mio. Leur coexistence seule ≈94,41 Mio, sans pixels RGB, modèle, codec et graphes. Les limites max_decoded_bytes ne bornent pas à elles seules cette somme. Activation DenseNet [1,1024,7,7] =50 176 valeurs ×4 =200 704 octets, gradient autant ; graphes intermédiaires bien plus grands. Pour B=1 ne retirer que l'axe batch ; pas de squeeze général. K=3 conditionnel à l'audit exclusivité ; aucune classe réelle fixée.

## 6. Technologies, versions et choix candidats

Python 3.12 ; PyTorch/torchvision 2.14.x/0.29.x candidats, secours 2.13.x/0.28.x après incompatibilité prouvée, profil CPU obligatoire. Versions/locks réels non installés ; ne pas confondre documentation stable actuelle avec paire testée. `hashlib`, `json`, chemins locaux et contrôles OS ; Pillow/pydicom et codecs selon recette, NumPy, PyTorch ; pytest. Pas de nouveau moteur, service, base de données, ONNX/TorchScript/safetensors obligatoire. [A] mmap, quantification, compilation, batching ou autre sérialisation peuvent modifier ressources, opérateurs, dtype et parité ; étude ultérieure uniquement après validation explicite et preuve, pas de modification silencieuse du bundle ni perte de compatibilité Grad-CAM. CPU float32 constitue profil de référence candidat ; GPU conditionnel à droits, compatibilité et mesure. AMP d'entraînement G07 n'autorise pas automatiquement une précision réduite en service.

## 7. Entrées, sorties et contrats — lecture du contrat IA V1.2

### 7.1 [E] Signatures exactes (conceptuelles, sans implémentation)

```text
load_engine(release_dir: AuthorizedLocalPath, device: ApprovedDevice) -> Engine
engine.decode_image(content: BoundedBytes, format: ValidatedFormat) -> DecodedImage
engine.prepare_image(image: DecodedImage) -> PreparedImage
engine.predict(image: PreparedImage) -> PredictionResult
engine.generate_gradcam(image: PreparedImage, class_index: int) -> GradCAMResult
```

AuthorizedLocalPath et ApprovedDevice proviennent de configuration de confiance, jamais du client. BoundedBytes déjà contrôlé transport puis encore validé au décodage. Engine contient modèle et quatre JSON vérifiés, identité, device et droits. M3 orchestre ces méthodes, n'implémente ni resize, ni Softmax ni Grad-CAM une seconde fois. IAError code/message/retryable/stage est interne ; transport HTTP à S6.13 seulement.

### 7.2 [E] Types internes et décodage

DecodedImage = `pixels`, `format`, `decode_context` ; pixels CPU mono H×W ou RGB H×W×3, avant transformations communes, format png/jpeg/dicom. DecodeContext (§7.1.1 IA) discriminé, toutes clés présentes. Préserver profondeur et signe ; aucune conversion uint8 systématique. Contexte privé, pas de tags/EXIF complets ou identifiants en réponse.

| Champ DecodeContext | Type/règle |
|---|---|
| format | png/jpeg/dicom, égal au format décodé |
| raw_hw | paire d'int positifs avant orientation |
| frame_count | int positif, 1 exigé |
| decoded_dtype | uint8/uint16/int16/uint32/int32/float32/float64, compatible pixels |
| decoded_channels | 1 ou 3 |
| pixel_representation_stage | stored_samples DICOM brut, rendered_samples PNG/JPEG |
| decoder_ref | string locale non vide, version/config effective |
| rendered | RenderedDecodeContext ou null, non null PNG/JPEG |
| dicom | DicomDecodeContext ou null, non null DICOM brut |

RenderedDecodeContext : source_mode string, source_bit_depth int positif, exif_orientation 1..8 ou null, orientation_applied bool, color_profile_kind srgb/icc/none, color_profile_ref string ou null, alpha_present et alpha_composited bool, alpha_plane tableau numérique H×W ou null. Règles exactes de nullabilité et composition IA §7.1.1 ; orientation déjà appliquée refusée dans profil brut proposé sauf variante auditée. DicomDecodeContext conserve syntaxe de transfert, samples_per_pixel=1, bits_allocated/bits_stored/high_bit/pixel_representation, photometric_interpretation MONOCHROME1/2, rescale_slope/intercept tous deux présents ou null, modality_lut, voi_luts, window_centers/widths, voi_lut_function, presentation_lut_shape/lut, pixel_padding_value/range_limit, padding_mask, modality_applied/voi_applied/presentation_applied/polarity_applied. Reprendre les types LUT et règles par format du contrat, sans créer de schéma parallèle. Pas de double inversion, pas de fallback implicite si tag requis absent. Les contextes privés ne sont pas des JSON publics.

DecodePolicy possède data_limits et web_limits séparés : formats, max_bytes, max_pixels, max_height, max_width, max_decoded_bytes, dicom_transfer_syntaxes. Le web peut refuser un original admissible côté Data ; DICOM web P1, Data obligatoire si source concernée. La parité concerne le domaine commun admissible. Admission stricte avant allocation coûteuse et recontrôle après decode ; limites numériques après mesures. Même orientation, photométrie, interpolation, normalisation et geometry pour même entrée et version ; pas d'augmentation val/test/web. `configs/preprocess.yaml` et snapshot `preprocess.json` : équivalence sémantique de recette attestée, deux empreintes distinctes, restrictions web traçables. G04 garde le triplet et sept champs de metadata, sans DecodeContext/Geometry ajoutés.

PreparedImage : `tensor` float32 CPU [1,3,224,224] fini, `geometry`, `model_version`, `preprocess_version`, `context_id` opaque par requête ; canonical_hw dérivé de geometry, pas une taille indépendante. `canonical_display: CanonicalDisplay` obligatoire (IA V1.2 §7.1.2) : png_bytes bornés, channels 1 ou 3, bit_depth 8 ; dimensions PNG = geometry.canonical_hw. Tensor, geometry et rendu immuables pour les deux passes. M2 capture le raster dans le preprocessing partagé après orientation/photométrie, avant géométrie modèle et standardisation ; quantification 8 bits pour affichage uniquement selon le mapping approuvé, sans altérer tensor/CAM float32 ni masque bool. Le backend transporte les octets sans refaire le preprocessing ; contexte parent, bornes, traçabilité et purge selon IA §7.1.2 et API. Pas de champ supplémentaire Dataset. Geometry contient raw_hw, canonical_hw, model_hw, raw_to_canonical, canonical_to_model, model_valid_rect, canonical_valid_rect, operations, interpolation, align_corners (IA §6.3). G09 est propriétaire du calcul, non reproduit ici. Aucune image pré-normalisée fournie par client, aucun pickle utilisateur. Zoom/réglage UI ne modifie pas l'entrée modèle.

### 7.3 [E] PredictionResult et GradCAMResult

PredictionResult a exactement status (ok/abstained), logits list float K, scores list ClassScore K dans class_order, predicted_class string/null, predicted_index int/null, model_version, mapping_version, preprocess_version, context_id, score_method softmax/temperature_softmax, abstention_reason string/null, warning string. ClassScore : class_index, class_label, score. Si erreur de prédiction, IAError et pas de PredictionResult factice. Argmax avant arrondi, ordre non trié. Avertissement non clinique obligatoire. L'exemple complet contractuel est repris en annexe B (données fictives). GradCAMResult reprend strictement IA §7.3 : status ok/unavailable, class_index, class_label, model_version, mapping_version, preprocess_version, context_id, pass_logits, heatmap, valid_mask, geometry, error_code, warning. Cas unavailable : pas de carte ; classe invalide lève IAError. Si prédiction ok mais XAI impossible, conserver résultat de prédiction et signaler carte indisponible ; ne pas inventer de nouveau status PredictionResult. Abstention : pas de carte automatique d'une classe absente. Parité des logits, versions, contexte, classe et geometry avant livraison ; aucune carte issue de la passe no_grad. Le résultat interne ne préjuge pas de la représentation HTTP.

### 7.4 [E] Lecture des quatre schémas JSON

Les exemples complets de l'annexe B sont **reproduits du contrat IA**, pas des fichiers opérationnels. IA §10 est normatif pour types, champs obligatoires, enums et nullabilité.

| JSON | Familles de champs et contrôles |
|---|---|
| model_config | schema 1.1, model_version, architecture/version/config discriminée, input_shape [null,3,224,224], input/output_dtype float32, output_type logits, task exclusive_multiclass, K et class_order, mapping/preprocess versions, InitialWeights, training_stage, GradCAMConfig, ScoringConfig |
| preprocess | schema/model/preprocess versions, preprocess_sha256 de Data, implementation_version, allowed_formats, DecodePolicy, PhotometryPolicy, GeometryPolicy, ChannelPolicy, NormalizationPolicy, output_shape [3,224,224], output_dtype float32, deterministic true |
| metrics | schema/model/Data/split/mapping/preprocess versions, class_order, evaluation_protocol_ref et digest nullable autorisé, entries, calibration, abstention, limitations |
| provenance | schema/model/run identités, created_at, training_code_commit et export_code_commit, export_trace, promotion, versions Data, mapping/preprocess digests, ordre, plan/experiment_id, sources, external_status, data_attestation_ref, run_config_ref, run_config_sha256 nullable, seed, environment, initialization, training, selection, rights, approved_by et limitations selon §10.5 |

CNNConfig reprend 3 CNNBlock ordonnés, paramètres de convolution, activation relu et PoolConfig discriminé, GAP [1,1], classifier_bias true. Vérifier groupes divisant canaux, padding/stride/dilation et dimensions positives, pas de defaults silencieux. DenseNetConfig : growth_rate 32, block_config [6,12,24,16], num_init_features 64, bn_size 4, drop_rate 0, head_in_features 1024, classifier_bias true. InitialWeights : random/imagenet/parent_checkpoint avec weights_id/source_ref/sha256, nullabilité §10.2 ; provenance de départ, pas instruction de téléchargement. GradCAMConfig et ScoringConfig restent ceux de G08/G09 et IA §10.2. Pour brut temperature/calibration_ref null ; calibration P1 : T et preuve val ; abstention désactivée → seuil/réf null.

MetricEntry : split, scope, source, scoring, status, evaluated_at, n_examples, n_patients, confusion_matrix, accuracy, macro_f1, roc_auc_ovr_macro, per_class, latency, reason. Unicité (split,scope,source,scoring.method), source null en aggregate. Au moins val/test_internal/test_external agrégés pour méthode déployée. Non measured → mesures, effectifs, matrice/date/per_class/latency null et motif ; measured → mesures vérifiables, valeurs non définies null motivées. Si méthode calibrée, référence brute sur mêmes splits, val brute et calibrée mesurées même pour limitée ; complet exige comparaison sur tests obligatoires et rapport de calibration. Abstention distincte de confusion avant abstention ; couverture val obligatoire si activée, tests obligatoires aussi pour complet. Aucun nouveau champ bootstrap/PR, G08 renvoie à rapports autorisés.

Provenance : training_code_commit et export_code_commit réels (SHA Git), distincts même s'ils ont même valeur. `selection` est val uniquement, avant calibration, metric_input logits/scores/argmax et scoring explicite, selected_epoch≤epochs_completed. `export_trace` lie source_checkpoint_sha256 au checkpoint sélectionné, environnement d'export, training_tree_clean/export_tree_clean, compatibility_ref/parity_evidence_ref. Si digest non diffusable, null uniquement selon preuve privée authentifiée exigée ; jamais substituer digest d'ImageNet. Si commits diffèrent, compatibility_ref obligatoire et revue des différences/état exact/parité ; si arbres sales, preuve de reconstruction fidèle exigée, bloquer si impossible de rattacher au commit effectif. Ne pas changer rétroactivement les commits. Rights distingue training, local, redistribution, cloud, démo publique, metrics_disclosure, date et preuve ; unknown ne vaut pas allowed. PromotionTrace niveau, approval_ref, evaluation_evidence_ref, deferred_experiments, limitations ; preuves obligatoires en promotion réelle.

### 7.5 [E] Contrôles croisés et ordre de vérification

| Liaison | Contrôle et raison |
|---|---|
| dossier / quatre JSON | model_version et schema 1.1 cohérents |
| config / metrics / provenance | ordre exact et unique des classes, K et mapping_version |
| Data attestée / provenance | versions et hashes configs autorisés, dataset_release_id ; pas d'accès aux hashes des tests |
| preprocess / config / provenance | preprocess_version, preprocess_sha256 là où présent ; shape/dtype ; hash du YAML ≠ hash du JSON |
| config / poids | whitelist, noms/formes/dtypes/buffers exacts, strict load, finitude |
| initial_weights / initialization / training | E1 random ; E2 ImageNet nommé hash complet ; E3/E4 parent et chaîne vérifiée ; stage, BN et trainables cohérents |
| scoring / metrics / selection | méthode déployée vs agrégats obligatoires ; calibration/abstention preuves val ; sélection brute avant calibrage |
| decode / preprocess | allowed_formats = web_limits.formats ; syntaxes par profil, parité domaine commun |
| provenance / export | checkpoint sélectionné, commits et environnement effectifs, preuve parité |
| plan / promotion / metrics | val measured, reports et tests exigés par niveau ; aucune E5 train |
| XAI / config / geometry | couche locale et capture vérifiées, même contexte et parité |
| droits / approbation | preuve authentifiée externe actuelle pour usage et destinataire |
| checksums | cinq noms exacts, octets vérifiés et même copie immuable |

Vérification avant désérialisation : droits, canal, chemin et regular files, tailles, six noms exacts, cinq digests, JSON strict borné et cross-file, puis whitelist et état tensors-only ; strict load ; smoke test futur, eval/gel et readiness. Rejeter NaN/Inf JSON, clés dupliquées, chemins hors racine, symlink/reparse, champs non supportés. Un digest conforme n'autorise pas un objet non fiable ; `weights_only=True` n'est pas un sandbox. Empêcher TOCTOU par copie/staging local contrôlé, immutable et publication atomique ; ne pas vérifier une copie puis charger une autre. Le mode safe incompatible bloque le service, pas de fallback pickle.

## 8. Chemins exacts du repository

| Chemin | Usage futur |
|---|---|
| `src/pneumovision/models/baseline.py`, `densenet.py` (même dossier) | reconstruction locale |
| `src/pneumovision/inference/preprocessing.py` | recette commune |
| `src/pneumovision/inference/loader.py` | contrôles bundle et chargement |
| `src/pneumovision/inference/predictor.py` | scores, orchestration IA et contrôle parité |
| `src/pneumovision/explainability/gradcam.py` | G09 |
| `scripts/export_model.py` | export hors ligne M2 |
| `configs/preprocess.yaml`, `configs/train_baseline.yaml`, `configs/train_densenet.yaml`, `configs/evaluation.yaml` | configs de recherche autorisées |
| `artifacts/runs/<run_id>/` | recherche privée |
| `artifacts/releases/<model_version>/` | exactement six fichiers |
| `tests/models/test_artifact.py`, `tests/models/test_preprocessing.py`, `tests/models/test_shapes.py`, `tests/models/test_gradcam.py` | tests futurs |
| `tests/integration/test_pipeline.py` | liaison future Data/IA/API |
| `docs/contracts/model_contract.md`, `docs/contracts/data_schema.md` | normes existantes |
| `docs/model_card.md`, `reports/results_summary.md` | preuves et limites autorisées, G15 |

Aucun dossier exports, fichier inference.yaml concurrent, best_model.pth de livraison, notebook ou septième fichier obligatoire ajouté. Aucun de ces fichiers applicatifs n'est créé ici.

## 9. Compréhension progressive du futur code — fragments non exécutés

Ces fragments illustrent les API officielles, avec variables et fonctions de contrôle conceptuelles, non un programme prêt à lancer. Aucun téléchargement ni import exécuté. En réalisation, écrire et tester un bloc à la fois sur fixtures synthétiques autorisées ; ne jamais coller ces fragments comme chargeur de production sans les gates.

### 9.1 [E] Exporter l'état sélectionné

```python
# Après vérification du checkpoint source et de la sélection sur val.
# selected_model désigne l'instance reconstruite et chargée strictement.
state = {name: tensor.detach().cpu().clone()
         for name, tensor in selected_model.state_dict().items()}
# Contrôles tensors-only, formes/dtypes, finitude, provenance avant sauvegarde.
torch.save(state, staging_dir / 'model.pth')
```

La copie fige les tenseurs CPU indépendamment de l'entraînement ; paramètres ET buffers, aucun optimizer. Ce fragment suppose le profil local standard sans état supplémentaire non tensor ; si incompatible, arrêter et revoir le profil, ne pas filtrer les clés arbitrairement. Staging privé, jamais directement dans une release publiée. Le digest source et le digest final sont différents objets. Les quatre JSON réels proviendront des preuves, pas d'un copier-coller des exemples toy. Export hors ligne, vérifications et approbations avant publication atomique. Une erreur -> EXPORT_FORBIDDEN ou IAError pertinent, aucun bundle promu.

### 9.2 [E] Comprendre le hash et la vérification

```python
# Fragment sur un fichier local régulier déjà autorisé, borné et stable.
import hashlib
h = hashlib.sha256()
with verified_path.open('rb') as stream:
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        h.update(chunk)
digest = h.hexdigest()
```

Lire binaire, pas mode texte. La taille de bloc est illustrative. Le parseur du manifeste doit vérifier 64 hex minuscules, deux espaces, cinq noms exacts et uniques, aucune entrée supplémentaire ni auto-hash. Vérifier tailles, chemins et stabilité avant lecture. Le digest doit correspondre à un manifeste lui-même issu d'un canal authentifié. Les helpers d'ouverture et de vérification atomique restent à implémenter ultérieurement ; ce fragment seul n'empêche pas la substitution entre validation et chargement.

### 9.3 [E] Reconstruction et chargement sûr

```python
# config déjà validée par le chargeur, K audité ; aucun accès réseau.
if architecture == 'densenet121':
    model = torchvision.models.densenet121(weights=None)
    model.classifier = torch.nn.Linear(1024, K, bias=True)
elif architecture == 'cnn_baseline':
    model = build_local_cnn_from_validated_config(config)  # helper futur G05
else:
    # erreur typée CONFIG_UNSUPPORTED
    ...
```

DenseNet weights=None signifie construire l'architecture sans poids externes ; le state_dict livré remplace ensuite tout l'état. Ce n'est pas un changement de l'initialisation historique du run E2. Le CNN est reconstruit à partir des trois blocs exacts, pas les valeurs d'exercice si profil différent. Aucun `eval` Python de chaîne ou import arbitraire. Ne pas confondre `model.eval()` avec la fonction Python eval. Vérifier l'architecture_version, constantes DenseNet et disponibilité du module cible.

```python
# Seulement après authentification, bornes, intégrité et schémas.
state = torch.load(verified_model_path, map_location='cpu', weights_only=True)
# Contrôles futurs : mapping strict, noms, shapes, dtypes, finitude, buffers.
model.load_state_dict(state, strict=True)
model.eval()
model.requires_grad_(False)
model.to(approved_device)
```

`map_location='cpu'` évite chargement direct GPU non prévu. strict=True vérifie correspondance des clés mais ne suffit pas à imposer le dtype (copy peut convertir) ni finitude ; contrôles explicites avant load. Ne jamais réparer un mismatch par strict=False, désérialisation non restreinte ou ajout automatique de safe_globals. Si fail, non ready, aucune prédiction. Contrôler le coût avant et pendant lecture, même avec weights_only. Libérer le state temporaire lorsque plus nécessaire, mesurer les pics.

### 9.4 [E] Prédiction : une passe, scoring interne

```python
# prepared.tensor est le tenseur ordinaire CPU validé, [1,3,224,224].
# Vérifier contexte/versions, device et readiness avant ce bloc.
with torch.inference_mode():
    logits = model(prepared.tensor.to(approved_device))
    logits_cpu = logits.to(device='cpu', dtype=torch.float32)
    # Vérifier [1,K] et finitude AVANT calcul des scores.
    scores = torch.softmax(logits_cpu / temperature_for_math, dim=1)
    # température_for_math=1 pour brut, T validée sinon.
    # Vérifier shape, finitude, intervalle et somme.
    values = logits_cpu[0].tolist()
    probabilities = scores[0].tolist()
```

L'indexation [0] retire uniquement batch. L'argmax non arrondi et la règle d'égalité sont appliqués sur scores selon IA §4 ; labels viennent de class_order. Construire ClassScore dans l'ordre, ajouter version et warning ; si P1 validée et seuil non atteint, predicted_index/class null et raison. La variable temperature_for_math n'est pas un champ contractuel. Les contrôles réellement exécutables, les exceptions typées et les limites sont à construire ultérieurement. Le PreparedImage d'entrée doit rester utilisable pour XAI hors inference_mode ; ne pas créer ce contexte durable sous inference_mode et le réutiliser sans contrôle. Ne pas renvoyer tenseurs du graphe, ne pas journaliser contenu.

### 9.5 [E] Intégrer la passe Grad-CAM G09

```text
prediction = engine.predict(prepared)
si carte demandée et classe admissible :
    cam = engine.generate_gradcam(prepared, class_index)
    # Toute IAError CONTEXT_MISMATCH levée suit aussi cette branche fatale.
    si contexte, versions, classe ou rattachement incompatibles :
        CONTEXT_MISMATCH -> échec entier HTTP 500, aucune prédiction ni carte
    sinon si parité numérique invalide mais identité, prédiction et rendu valides :
        CAM_FAILED isolé -> HTTP 200 partial, heatmap=null, valid_mask=null
    sinon si cam.status == ok : transmettre carte et masque via adaptation future
    sinon : appliquer la matrice API §7 ; partiel uniquement si XAI isolée admissible
    # Dans tous les cas, cleanup effectif avant libération du verrou.
```

G09 calcule le logit cible, gradient ciblé, projection puis normalisation sur région valide. eval reste actif ; gradients permis hors inference_mode, pas d'optimizer. Les hooks sont privés à la requête, nettoyés en finally, pas de cache global. Une stratégie conservatrice de sérialisation des forwards du même modèle pendant capture XAI évite contamination par une prédiction simultanée ; un simple verrou autour du seul hook ne suffit pas si d'autres forwards entrent. La stratégie définitive dépend des tests de concurrence et mémoire. Si divergence numérique inexpliquée mais identité/contextes, prédiction et rendu valides, échec XAI isolé CAM_FAILED : résultat partiel sans heatmap ni masque, après cleanup. Si rattachement release/requête/contexte invalide, CONTEXT_MISMATCH : échec entier HTTP 500, jamais partiel, aucune prédiction ni carte exposée. Ne pas convertir un mismatch en CAM_FAILED. Les détails HTTP suivent API §§4.5,7.

### 9.6 [A] Mesurer sans changer le modèle

```python
# Illustration d'une mesure wall-clock synchronisée, GPU autorisé seulement.
# Warm-up hors mesures ; même scope et entrée pour toutes répétitions.
if device_is_cuda:
    torch.cuda.synchronize(approved_device)
t0 = time.perf_counter()
result = engine.predict(prepared)
if device_is_cuda:
    torch.cuda.synchronize(approved_device)
elapsed_ms = (time.perf_counter() - t0) * 1000
```

Chronomètre monotonique, distinguer scope predict warm et end-to-end, avec/sans XAI, batch, matériel, threads, versions, taille originale, warm-up, nombre essais, p95 et méthode, RAM/VRAM. Synchronisation GPU avant/après pour fin effective ; événements CUDA utiles pour kernels seuls, pas confondre avec latence utilisateur. Ne pas mesurer sur tests réservés pour tuning ; fixtures admissibles et protocole approuvé, aucun benchmark aujourd'hui. Mesures réelles autorisées uniquement dans LatencyMetric (§10.4) : device,batch_size,n_trials,warmup_trials,mean_ms,p95_ms,scope,environment_ref. Détails supplémentaires dans rapport autorisé. Aucun champ nouveau.

## 10. Exercices corrigés — calculs fictifs, sur papier

1. **Sélection.** Epochs 1/2/3, val loss 0,9/0,7/0,8, dernier checkpoint epoch 3. Critère préspécifié min loss : exporter epoch 2, pas dernier. Test ne peut pas inverser le choix.
2. **Paramètres CNN.** 23 584+65K avec K=3 →23 779 ; 95 116 octets float32. K reste fictif. Ajouter buffers éventuels et conteneur pour taille réelle.
3. **DenseNet.** 6 953 856+1025×3=6 956 931 ; 27 827 724 octets de paramètres ; plus 335 560 octets de buffers standard théoriques →28 163 284. Ce n'est pas une mesure `.pth`.
4. **Batch.** B=4 : 4×602112=2 408 448 octets =2,296875 Mio pour entrées seules. Ne pas déduire VRAM totale.
5. **Pixels.** Mono 2048×1024 uint16 =4 194 304 octets =4 Mio ; float32 =8 Mio ; RGB float32 =24 Mio. Le fichier compressé peut être plus petit sans réduire allocation décodée.
6. **Score.** z=[0,1,0] → [0,21194,0,57612,0,21194], classe indice 1. Retourner les labels dans class_order, non triés.
7. **Stabilité.** z=[1000,1001,1000] ; soustraire max →[-1,0,-1], mêmes scores que exercice 6. Ne jamais exponentier directement les grands logits sans stabilisation.
8. **Température.** T=2 pour exercice 6 →[0,27407,0,45186,0,27407] ; classe 1 reste, confiance différente. T non validée → ne pas activer.
9. **Abstention.** τ fictif 0,6, max brut 0,57612 → abstained, predicted_index/class null, scores conservés. τ=0,5 → ok ; aucun seuil réel proposé.
10. **Ordre classes.** Config [A,B,C], metrics [B,A,C] avec même K. Refus : les indices ne désignent plus les mêmes labels. Ne pas réordonner silencieusement.
11. **Hashes.** Digest d'ImageNet de départ différent du model.pth exporté. Normal : poids entraînés différents et sérialisation différente. Vérifier chaque digest contre sa source propre.
12. **JSON.** Ajouter un espace à preprocess.json publié. Même sens, octets différents ; hash invalide. Ne pas recalculer le manifeste en place, incident et nouvelle release si légitime.
13. **Checkpoint.** Fichier avec model_state_dict + optimizer_state_dict. Pas directement un model.pth admissible. M2 extrait hors ligne l'état exact validé, trace le checkpoint source ; pas d'optimiseur côté API.
14. **Buffers.** Si BN running_var absente et strict=False permet chargement, le résultat eval peut changer. Refuser bundle, ne pas fabriquer valeurs initiales.
15. **Lettrebox.** 100×200 →112×224 puis top=56 ; point (50,25) →(56,84) et inverse exact ; map canonique [100,200], padding non affiché. G09 gère projection par pixels/masque.
16. **Parité.** Logits référence [0,1,0], XAI [0; 0,9; 0]. Même argmax mais différence 0,1 ; comparer tolérance approuvée, pas simplement classe. Si non justifiée, aucune carte.
17. **Concurrence.** Deux requêtes A/B partagent hook global, activations B écrasent A. Sérialiser tous forwards concernés ou isoler états/modèles ; tester absence de mélange et nettoyage en échec.
18. **Latence.** 80,90,100,110,120 ms → moyenne 100 ms, nearest-rank p95 120 ms. 5 essais pédagogiques ne suffisent pas à établir une performance projet.
19. **Promotion.** Plan B val et test interne measured, externe not_evaluated. Pas complete_mvp B ; limited_demo uniquement si gates communs et reports approuvés, sinon refus. Pas de bascule automatique vers C.
20. **Traçabilité.** Entraînement commit A, export B. Les deux sont conservés ; revue compatibility_ref et preuve parité requises. Un commit ultérieur ne doit pas effacer le véritable commit d'exécution.
21. **Droits.** Local allowed, cloud unknown. Local seulement si toutes autres gates ; cloud interdit tant que non vérifié. Aucun poids public sans droits redistribution/démo applicables.
22. **Release.** Démo limitée devenue complète après tests autorisés avec mêmes poids. Créer nouvelle model_version, quatre JSON concordants et nouveau manifeste, preuves et validation ; ancien dossier immuable. Pas d'édition metrics en place.

## 11. Questions de maîtrise

Sans corrigé immédiat : 1) Pourquoi val n'est-elle pas test ? 2) Quel checkpoint exporter ? 3) Différence state_dict/checkpoint ? 4) Pourquoi BN buffers nécessaires ? 5) Pourquoi weights=None au runtime DenseNet ? 6) Pourquoi strict=True insuffisant pour dtype ? 7) Pourquoi weights_only n'établit pas confiance ? 8) Pourquoi cinq hashes et six fichiers ? 9) Qu'est-ce que TOCTOU ? 10) Quels deux commits tracer ? 11) Pourquoi YAML et JSON ont des digests distincts ? 12) Pourquoi deux profils decode ? 13) Quand parité Data/web exigée ? 14) Quelles dimensions PreparedImage ? 15) Pourquoi ne pas trier scores ? 16) Quelle condition d'abstention ? 17) Quand Grad-CAM nécessite gradients ? 18) Pourquoi contexte et logits à comparer ? 19) Que faire si carte constante ? 20) Différence service vivant/ready ? 21) Pourquoi warm-up ? 22) Pourquoi synchroniser CUDA ? 23) Quand plan C complet ? 24) Pourquoi withheld ne satisfait pas gate ? 25) Que reçoit M3 ? 26) Pourquoi nouvelle release pour nouvelles métriques ? 27) Que faire si provenance inconnue ? 28) Pourquoi ne pas afficher un score clinique ? Preuves futures : expliquer oralement, résoudre §10, puis tests autorisés avec résultats réels.

## 12. Commandes futures — Windows CMD, Colab/Kaggle et Docker

Après validation de la préparation, droits et environnement : depuis racine Git, `cd /d C:\chemin\PneumoVision-AI`, `python --version`, `python -m pytest tests/models/test_artifact.py tests/models/test_preprocessing.py`, puis `python -m pytest tests/models/test_shapes.py tests/models/test_gradcam.py tests/integration/test_pipeline.py`. `python scripts/export_model.py --help` uniquement après création de ce script ; arguments réels à définir en réalisation, pas inventés. En notebook Colab/Kaggle privé autorisé, même commit/lock et montage contrôlé, commandes pytest préfixées `!` si approprié, fixtures synthétiques, pas de test réservé ni secret ; transfert de bundle uniquement si autorisé. Docker local web/api G14 : modèle approuvé monté lecture seule selon profil retenu, aucun accès Data ni poids récupérés au build ; commandes et variables seront formalisées ultérieurement, aucune exécution ici. En cas de module absent ou version incompatible, vérifier étape 10, ne pas installer improvisément. Aucun accès réseau requis pour reconstruction et load.

## 13. Tests futurs — assertions et preuves attendues

Tous non exécutés ; fixtures synthétiques sans patients/poids non autorisés d'abord. Les contrôles de promotion réelle nécessitent preuves réelles et évaluateur habilité. Rapporter date, commit, lock, OS/device, commande, résultat, référence privée autorisée, erreur nettoyée. Les IDs ci-dessous sont des scénarios pédagogiques, pas nouveaux champs ni exigences concurrentes aux MC01–MC38.

| ID | Chemin futur | Assertion |
|---|---|---|
| X01 | test_artifact | six fichiers exacts, manque/extra refusés |
| X02 | test_artifact | cinq hashes corrects, noms uniques, pas auto-hash |
| X03 | test_artifact | octet modifié dans chacun des cinq → refus avant load |
| X04 | test_artifact | digest syntaxiquement faux, chemin traversal ou nom absolu → refus |
| X05 | test_artifact | symlink/reparse ou fichier non régulier → refus |
| X06 | test_artifact | bundle hash correct mais origine/droits non fiables → refus |
| X07 | test_artifact | modification entre vérification et load empêchée (copie stable) |
| X08 | test_artifact | JSON trop volumineux/profond, NaN ou doublon de clé refusé |
| X09 | test_artifact | schema_version non supportée ou model_version différente refusée |
| X10 | test_artifact | mapping/class_order/K divergents refusés |
| X11 | test_artifact | YAML hash Data et JSON hash distincts, équivalence sémantique requise |
| X12 | test_artifact | architecture hors whitelist ou config dimensions invalides refusée |
| X13 | test_artifact | chargement CPU weights_only=True ; réseau interdit |
| X14 | test_artifact | état avec objet non tensor ou mode sûr incompatible → aucun fallback |
| X15 | test_artifact | clé manquante/supplémentaire ou buffer BN absent → strict refus |
| X16 | test_artifact | forme/dtype incompatibles ou tenseur non fini → refus explicite |
| X17 | test_shapes | CNN et DenseNet fixture [1,3,224,224] → [1,K] |
| X18 | test_artifact | eval et paramètres gelés ; BN invariants après prédiction |
| X19 | test_preprocessing | format/signature et limites avant/après decode contrôlés |
| X20 | test_preprocessing | DecodeContext discriminé, nullabilité et dtype corrects |
| X21 | test_preprocessing | Data DICOM admissible mais web P0 refus ; PNG/JPEG commun parité |
| X22 | test_preprocessing | mêmes pixels autorisés → même tenseur et geometry selon tolérance |
| X23 | test_preprocessing | orientation/crop/padding, aucun double traitement photométrique |
| X24 | test_shapes | logits non finis ou mauvais K → MODEL_OUTPUT_INVALID |
| X25 | test_shapes | scores stables, somme, ordre exact, égalité/argmax non arrondi |
| X26 | test_shapes | brut/calibré/abstention uniquement selon config et preuve val |
| X27 | test_pipeline | PreparedImage autre version/contexte refusé (500 entier CONTEXT_MISMATCH) ; raster absent/mal lié ou dimensions/canaux/bit depth incohérents refusés, purge |
| X28 | test_gradcam | XAI même PreparedImage, couche et classe, parité logits ; CAM_FAILED isolé partiel seulement si contexte, prédiction et rendu valides ; tensor/CAM float32 non quantifiés, masque bool et PNG alignés |
| X29 | test_gradcam | gradient absent, carte constante, geometry invalide → unavailable |
| X30 | test_gradcam | échec XAI laisse prédiction valide, aucun faux score/carte |
| X31 | test_pipeline | concurrence et erreur nettoient hooks, temporaires et graphes |
| X32 | test_pipeline | erreur chargement/non ready → aucun mock ; droits révoqués bloquent |
| X33 | test_artifact | selection val et source_checkpoint exacts, epoch et stage cohérents |
| X34 | test_artifact | commits différents sans preuve compatibility/parity → refus |
| X35 | test_artifact | arbre sale non traçable → refus, aucune fausse déclaration |
| X36 | test_artifact | metrics non measured null motivés, pas de fuite test |
| X37 | test_artifact | méthode scores et P1 rapports cohérents, preuves val exigées |
| X38 | test_artifact | limited_demo sans val mesurée/refus, reports explicites |
| X39 | test_artifact | complete_mvp A/B sans externe measured/refus ; C sans interne/refus |
| X40 | test_artifact | C E4/E5 deferred, aucune revendication externe ; changement de plan sur test refus |
| X41 | test_artifact | démo→complet nouvelle release, ancien dossier intact |
| X42 | test_pipeline | limites ressources, erreurs OOM, aucune donnée privée dans logs |
| X43 | test_pipeline | mesure froide/chaude CPU et GPU si autorisé, scope et quantile tracés |
| X44 | test_pipeline | M3 runtime sans accès données/poids réseau ; revue des six fichiers |

Tester aussi les cas de droits révoqués pendant service, concurrence de publication et nouvelle instance, parité CPU/GPU si GPU autorisé, stabilité répétée avec cleanup. Aucun résultat n'est revendiqué. Les tests unitaires de fixture ne valident ni les labels ni les performances scientifiques.

## 14. Erreurs fréquentes et comportements contractuels

| Symptôme | Code IA V1.2 / réponse interne attendue |
|---|---|
| bundle absent/retiré ou non ready | MODEL_UNAVAILABLE, aucune prédiction |
| digest ou cross-file incohérent | ARTIFACT_INTEGRITY, non ready |
| provenance/droits/safe loader insuffisants | ARTIFACT_UNTRUSTED, arrêt |
| architecture, schema ou opération non supportée | CONFIG_UNSUPPORTED, arrêt |
| taille brute/pixels/allocation trop grande | INPUT_TOO_LARGE, arrêt avant coût excessif |
| format/signature non admis | INPUT_FORMAT |
| contenu corrompu ou contexte manquant | INPUT_DECODE |
| domaine/frame/politique non admissible | INPUT_DOMAIN |
| recette/dtype/shape non valide | INPUT_PREPROCESS |
| identité version/requête différente | CONTEXT_MISMATCH, HTTP 500 entier, pas de mélange ni réponse partielle |
| indice invalide (y compris bool) | CLASS_INDEX_INVALID |
| logits/score invalides | MODEL_OUTPUT_INVALID, pas de résultat |
| carte constante/gradient/alignement/échec | CAM_CONSTANT/CAM_GRADIENT/CAM_GEOMETRY/CAM_FAILED, pas de carte ; partiel seulement si prédiction/rendu/contexte valides |
| OOM, capacité, temps | RESOURCE_EXHAUSTED, cleanup |
| violation de Data/accès test | DATA_CONTRACT_VIOLATION/EVALUATION_FORBIDDEN, arrêt hors HTTP |
| export non approuvé | EXPORT_FORBIDDEN |
| exception inattendue | INTERNAL_ERROR, message nettoyé |

IAError : code, message, retryable bool, stage enum load/decode/prepare/predict/gradcam/train/evaluate/export. Retryable dépend cause et preuve de capacité, pas retry automatique illimité. Pas de trace brute, chemins privés, UID, hash réservé, secret, pixels, résultats de test dans réponse/log public. Les mappings HTTP indicatifs du contrat IA ne sont pas encore ratifiés par le contrat API ; ne pas introduire d'endpoint ni de status HTTP définitif. Si carte échoue mais prédiction reste valide, résultat partiel côté adaptation future, status PredictionResult reste ok ; ne jamais signifier « normal » à partir d'une carte absente.

## 15. Optimisation mémoire, CPU/GPU et stockage

[E] Budget 0 DH, 100 Go cible : Bronze/archives 65, manifestes/audits 3, cache 7, artefacts IA 7, environnements 8, Docker 7, réserve 3. Alertes 80/90/100 Go selon registre ; réserve non consommée sans accord. Une seule copie Bronze et pas de données dans runtime. Les runs, checkpoints et releases (anciens conservés selon politique et droits), staging temporaire, copie transférée et sorties comptent dans 7 Go artefacts ; mesurer le pic réel, pas seulement fichier final. Nettoyer seulement objets privés autorisés et non nécessaires à reproduction ; ne pas modifier release immuable. Une release DenseNet théorique ~27 Mio d'état ne justifie pas des centaines de copies ; dimensionner nombre de runs avant exécution. Cache optionnel de recherche sous 7 Go, séparation ACL ; aucun cache global de requêtes/heatmaps.

CPU profil de référence : charger une fois par processus, limiter workers, threads intra/inter-op et concurrence, mesurer oversubscription. 4 workers DenseNet impliquent potentiellement 4×26,86≈107,44 Mio d'état seul, hors Python/codec/activations. Ne pas présumer mémoire partagée. GPU approuvé : transférer modèle une fois, tenseur par requête, éviter copies et synchronisations inutiles hors mesure ; pas de GPU obligatoire. B=1 par signature moteur. Limiter nombre de requêtes et tailles avant decode, respecter pic RSS/VRAM. XAI demande gradients et graphe : sérialisation candidate, timeout/backpressure définis plus tard selon tests ; libération en succès/échec. Ne pas appeler empty_cache systématiquement en prétendant libérer des tenseurs vivants ; mesurer allocations/peak et ressources OS. [A] mmap, pin_memory/non_blocking ou batching mesurés et revus uniquement ; ils ne sont pas automatiquement des gains. Quantification/compilation peuvent affecter parité et XAI, non requises.

## 16. Sécurité, droits, reproductibilité et limites scientifiques

- Origine authentifiée du paquet et preuve d'approbation, ACL read-only, tailles et formats bornés, whitelist de code local, checksums vérifiés, pas de symlinks ni chemin utilisateur, pas de pickle arbitraire ; safe loader ne garantit pas protection contre OOM ni authenticité.
- Export avec commits effectifs, état exact, versions et locks réels, run, seed, snapshots et attestations autorisées, sélection val, preuves de parité. Ne pas supposer égalité bit-à-bit entre devices/versions ; tolérances préspécifiées et justifiées avant tests ; aucun tuning sur test. M2 vérifie seules vues train/val autorisées, évaluateur habilité contrôle global/test ; M3 ne reçoit aucun accès aux données de recherche.
- Droits séparés par usage : accès local, entraînement passé autorisé, partage interne, redistribution poids, cloud, démo publique et métriques. Réexaminer preuves/échéance ; unknown interdit usage concerné ; révoqué → readiness bloquée. Pas d'envoi de poids, patients, tags, secrets ou rapports non autorisés. Aucune télémétrie image ; temporaires purgés, pas d'upload réinjecté dans train. Public : exemples autorisés uniquement lorsque contrôle robuste des uploads impossible ; jamais examen réel patient public.
- Scoring non clinique, calibration P1 ne prouve pas fiabilité clinique, domaine AP/PA adulte audité, décalage de source et biais G08. Grad-CAM n'est ni segmentation, ni détection validée, ni preuve de localisation clinique. Ne pas assimiler score opacité à pneumonie confirmée. Une démo ne remplace pas une étude indépendante ; Plan C ne démontre aucune généralisation externe. La latence indicative ne constitue pas promesse de service ni validation clinique.

## 17. Livrables et critères d'acceptation

Documentaire maintenant : ce guide 20 rubriques, fragments de lecture, exercices, exemples contractuels, tests non exécutés, bilan annexe A. En réalisation : M2 fournit bundle exact, preuves de sélection, intégrité et parité, références autorisées ; M1 confirme Data, droits et indépendance avec évaluateur ; M3 contrôle réception, local read-only, readiness, limites, erreurs et recette future. Les signatures, JSON des six artefacts et niveaux de promotion restent inchangés par IA V1.2 ; PreparedImage inclut désormais CanonicalDisplay (§7.1.2 IA).

| ID | Responsable | Critère futur / preuve |
|---|---|---|
| A01 | M2 | six fichiers, pas de septième ; manifeste et contrôle local |
| A02 | M2/M3 | provenance et droits authentifiés, version immuable |
| A03 | M2 | checkpoint val traçable, aucun choix test, état tensors-only |
| A04 | M2 | reconstruction locale CNN/DenseNet, strict load sans réseau |
| A05 | M1/M2 | Data versions/attestation et recette commune, aucune fuite test |
| A06 | M1/M2 | parité preprocessing Data/web sur domaine commun et geometry |
| A07 | M2 | dimensions/dtypes/logits/scores conformes, P1 conditionnelles |
| A08 | M2/M3 | XAI G09, parité, masque, cleanup et échec partiel sûr |
| A09 | M2/M3 | erreurs typées, readiness réelle, ressources et concurrence contrôlées |
| A10 | M2 | metrics et provenance cohérents, commits distincts, évaluations obligatoires selon plan |
| A11 | M1/M2/M3 | niveau de promotion et droits par destinataire, aucun résultat inventé |
| A12 | M3/M2 | CPU chaud/froid, RAM/VRAM/latence mesurées, budget et recette locale |
| A13 | Tous | documentation limites et preuves, revue commune, pas de diagnostic |

Critères documentaires : 20 rubriques, signatures et schémas conformes, exercices et réponses, références, six fichiers exacts, aucun nouveau choix ratifié, limites et progression. Les accords individuels ne sont pas attestés par la seule validation de la porteuse. Tous les critères opérationnels restent non vérifiés.

## 18. Plans A/B/C, replis et priorités

| Niveau | Programme et évaluations exigés | Reports |
|---|---|---|
| limited_demo | vrai modèle sélectionné sur val, val measured communicable, gates communs, intégrité et recette limitée autorisées | expériences et tests restants explicités ; aucune performance finale revendiquée |
| complete_mvp A | E1–E4, val et test_internal + E5 test_external measured pour modèles requis | aucun E1–E5 différé |
| complete_mvp B | E1–E3, val et test_internal + E5 measured | E4 uniquement reportée |
| complete_mvp C | E1–E3, val et test_internal groupé measured, repli C ratifié après alternatives | E4/E5 reportées, externe deferred sans chiffres |

Plan A : RSNA + CheXpert compatible ou autre complément approuvé ; VinDr de préférence entièrement hors développement, seul test officiel consensus candidat. PadChest externe alternatif conditionnel jamais les deux rôles, NIH non indépendant de RSNA ; PadChest-GR, REFLACX, MIMIC-CXR-JPG et autres alternatives suivent 03 et autorisations, aucune réaffectation automatique de VinDr. A→B si complément non admissible mais externe possible ; A/B→C uniquement si externe non admissible/indisponible après examen des alternatives et accord, jamais selon résultats du test ni par simple absence GPU. Réduire train/cache/runs, évaluer externe par petits lots si possible. RSNA inadmissible → arrêt expérimental, fixtures techniques seules, aucun modèle promu. P0 : moteur CPU, six artefacts, parité, scores bruts, Grad-CAM, droits et contrôles ; P1 DICOM web, calibration, abstention, optimisations justifiées ; P2 nouveaux formats/runtime, non nécessaires. Même règle de gel et approbation pour changement de niveau. Local complet ne garantit pas hébergement public ; Docker local global à G14, contrat API à S6.13 après accord.

## 19. Ressources officielles — lectures vérifiées ou reprises

Les extraits officiels PyTorch/Torchvision ci-dessous ont été retrouvés dans la recherche documentaire du 28 novembre 2026 ; ce contrôle porte sur les API et concepts, pas une installation ou exécution. Les pages Python hashlib et json ont également été ouvertes ; les autres références transversales sont reprises des guides précédents. Aucune lecture intégrale de toutes les pages ni compatibilité effective ne sont revendiquées. Les résultats stable/main peuvent correspondre à des versions différentes de la paire candidate ; confirmer précisément étape 10.

| Priorité | Référence | Passage utile / portée |
|---|---|---|
| E | [PyTorch — Saving and Loading Models](https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html) | state_dict, checkpoint général, load CPU et eval ; extrait consulté |
| E | [PyTorch — torch.load](https://docs.pytorch.org/docs/stable/generated/torch.load.html) | map_location et weights_only ; extrait consulté |
| E | [PyTorch — Serialization semantics](https://docs.pytorch.org/docs/stable/notes/serialization.html) | format ZIP, restrictions weights_only, compatibilité ; extrait consulté |
| E | [PyTorch — What is a state_dict](https://docs.pytorch.org/tutorials/recipes/recipes/what_is_state_dict.html) | paramètres et buffers ; extrait retrouvé |
| E | [Torchvision — densenet121](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.densenet121.html) | signature weights=None ; extrait consulté, version main |
| E | [Torchvision — Models and pre-trained weights](https://docs.pytorch.org/vision/stable/models.html) | enum ImageNet explicite ; extrait consulté |
| E | [PyTorch — CUDA semantics](https://docs.pytorch.org/docs/stable/notes/cuda.html) | asynchronisme, synchronisation et timing ; extrait consulté |
| A | [PyTorch — Tips for Loading an nn.Module](https://docs.pytorch.org/tutorials/recipes/recipes/module_load_state_dict_tips.html) | mmap, copies et optimisations ; extrait consulté, non imposé |
| A | [PyTorch — pin_memory and non_blocking](https://docs.pytorch.org/tutorials/intermediate/pinmem_nonblock.html) | transfert et synchronisation ; extrait retrouvé |
| E | [Python — hashlib](https://docs.python.org/3/library/hashlib.html) | SHA-256 streaming ; page ouverte |
| E | [Python — json](https://docs.python.org/3/library/json.html) | encodage, limites de lecture et validation ; page ouverte |
| E | [PyTorch — Autograd mechanics](https://docs.pytorch.org/docs/stable/notes/autograd.html) | modes gradients et eval, repris G09/IA §16 |

Les références contractuelles locales sont prioritaires : IA V1.2 §§6–7,9–14, Data V1.1 §§8–9, G07/G08/G09. Aucun exemple de documentation officielle n'a été exécuté. Les références bibliographiques G08/G09 restent inchangées, pas de nouvelle étude scientifique exigée ici.

## 20. Prompt de future session d'apprentissage et réalisation G10

> Après validation complète de la préparation, droits, environnement et confirmation J1, accompagne M2/M3 avec M1 dans G10 en petites sous-étapes. Reprends Data V1.1 et IA V1.2, G05–G09 et les six fichiers ; applique CanonicalDisplay et la distinction CAM_FAILED/CONTEXT_MISMATCH. Commence par exercices d'état, hashes, formes, scores et promotion. Implémente uniquement sur fixtures synthétiques autorisées les blocs de vérification et reconstruction locale sûre, preprocessing partagé, predict, intégration Grad-CAM et parité, export privé du checkpoint choisi sur val puis recette réelle lorsque gates levées. Explique chaque entrée/sortie, ligne de code, chemin et erreur, vérifie les acquis avant le bloc suivant. Aucun téléchargement implicite, no pickle arbitraire, aucun accès test réservé pour tuning. Mesure CPU/GPU, mémoire et latence avec protocole, documente preuves réelles et droits, transmets à M3 six fichiers immuables seulement. Fais valider chaque sous-étape, ne modifie pas les contrats sans accord, consigne bilan fichiers/tests/blocages/prochaine action. Aucun diagnostic ni localisation clinique validée.

---

# Annexe A — Bilan de clôture documentaire du bloc Medical AI Engineering

**Statut : définitivement validé par la porteuse avec G10 V1.0 ; bloc clôturé sur le plan documentaire.** Périmètre S6.6–S6.12, contrats Data/IA et revue transversale. La clôture documentaire n'est ni une livraison de modèle ni une preuve d'aptitude clinique.

| Livrable du bloc | État |
|---|---|
| G05 PyTorch et CNN | V1.0 validé, C02 appliquée |
| G06 DenseNet121 et Transfer Learning | V1.0 validé, C03 appliquée |
| Contrat IA | V1.1 définitivement validé |
| Revue G04–G06 | validée, C01–C03 approuvées ; C01 report local non vérifié |
| G07 Fine-tuning et multisource | V1.0 validé, précision scheduler/GradScaler intégrée |
| G08 Métriques et calibration | V1.0 validé |
| G09 Grad-CAM | V1.0 validé, final téléchargé et enregistré selon porteuse |
| G10 Inférence et export | V1.0 finale validée |

Six guides IA sur six rédigés et validés ; contrat IA validé. Total du bloc hors rapport transversal : 7/7 rédigés et 7/7 validés documentairement après approbation explicite de G10 et de la clôture par la porteuse. Revue individuelle M1/M2/M3 et gates opérationnels encore à obtenir. Rapport de revue déjà validé, non compté comme livrable supplémentaire. Aucun changement des 38 décisions ni des contrats.

**Matrice de transfert documentaire M2→M3** : M1 livre les conventions et preuves Data autorisées (Data §§8–9), M2 les signatures moteur, formats, règles de score et XAI, six fichiers et procédure de vérification/promotion (IA §§6–14), M3 prépare ensuite le contrat API sans dupliquer les calculs. En réalisation, réception réelle exige sélection val, droits/provenance/ACL, audits scientifiques, états et checksums, parité, erreurs, mesure et revue. Aucun fichier de poids ou résultat mesuré fourni aujourd'hui.

**Critères de clôture documentaire :** (1) G05–G10 validés ; (2) contrat IA V1.1 validé et compatible Data ; (3) revue G04–G06 validée et C01 maintenue comme suivi ouvert ; (4) mathématiques, formes, signatures, chemins et six fichiers documentés ; (5) limites et responsabilités tracées ; (6) aucun résultat ou choix scientifique inventé ; (7) validation explicite de la porteuse du bilan. Les points 1 et 7 sont satisfaits par la validation explicite de G10 et du bilan. La clôture commune de toute l'étape 6 n'est pas atteinte, contrat API et G11–G15 restent à préparer.

**Blocages opérationnels :** droits et accès sources/poids/cloud, mapping exclusif et recette audités, indépendance patient et isolation réelle, choix A/B/C, capacité CPU/GPU/RAM et disque, locks, paramètres candidats, couche XAI/tolérances, comparaisons E1–E5 et mesures, réception M3, accords individuels et dépôt Git réel non vérifiés. C01 G04 corrigé non accessible. Contrôle étape 10, audit 11, confirmation J1. Pas de Go opérationnel.

**Progression :** préparation 5/11 validées (45,5 %, hors étape 0) ; index 1/1 validé ; guides 10/15 rédigés et validés ; contrats 2/3 rédigés et validés ; total 13/19 rédigés et validés (68,4 %), sans anticiper le contrat API. Réalisation 0.

**Fichiers de session :** remplacer G10 par sa version finale validée, remplacer STATUS complet après comparaison Git ; conserver G09 final, G01–G08, index, préparation 01–05, revue, contrats et DECISIONS.md. Aucun nouveau chemin obligatoire pour la clôture, intégrée ici. Aucun test technique, entraînement, acquisition, installation, implémentation ou mesure. Les fragments sont uniquement des supports documentaires. Les choix candidats (sérialisation concurrence, mesure, optimisation, tolérances) ne sont pas de nouvelles décisions.

### Prompt suivant — S6.13, uniquement après validation G10 et du bilan

> Je valide définitivement `docs/guides/G10_inference_export_artefacts.md` V1.0 et le bilan de clôture documentaire du bloc Medical AI Engineering. Fournis la version finale validée de G10 sans modifier son contenu pédagogique. Prépare uniquement S6.13 — contrat API, `docs/contracts/api_contract.md`, selon les 38 décisions, étapes 01–05, index V1.1, contrats Data/IA V1.1, G01–G10, revue et STATUS. Formalise les six endpoints déjà retenus, méthodes et chemins, upload PNG/JPEG P0 et DICOM P1, validation/limites, schemas Pydantic et OpenAPI conceptuels, PredictionResult et GradCAMResult adaptés sans exposition des données privées, géométrie et masque, statuts de service, erreurs et résultat partiel, modèle/versions/métriques et niveau de promotion, droits, concurrence et purge. Ne duplique pas le preprocessing/scoring, ne crée pas de nouvelle route obligatoire ni de champ IA concurrent, distingue les décisions ouvertes et les limites numériques à mesurer. Fournis contrat complet, exemples fictifs, tests futurs, critères M2/M3, STATUS complet avec historique et prompt suivant. DECISIONS et contrats Data/IA inchangés. Attends ma validation du contrat API avant G11. Aucune installation, acquisition, implémentation, exécution technique ou entraînement.

# Annexe B — Exemples contractuels fictifs complets (reproduction IA V1.1)

Les exemples suivants sont copiés du contrat normatif, pour lecture pédagogique des liaisons. Ils sont expressément No-Go : aucune mesure, empreinte, autorisation ni release réelle. Ne pas les écrire dans artifacts/releases ni les utiliser pour charger un modèle. Les valeurs toy ne fixent pas le mapping, la recette, la couche XAI, les limites ou les hyperparamètres. Les règles du contrat IA §§7,10–12 prévalent.

## B.1 — Résultats internes (IA §7.4)

Pour un PreparedImage toy [1,3,224,224], Geometry du contrat IA §11.2 et CanonicalDisplay mono 8 bits [100,200] défini par le raster fictif de IA V1.2 §7.4 (octets PNG non matérialisés), `predict` renverrait **mathématiquement** sur les logits inventés [0,1,0] le résultat suivant (non exécuté) :

```json
{
  "status":"ok", "logits":[0.0,1.0,0.0],
  "scores":[{"class_index":0,"class_label":"classe_A","score":0.21194156},
            {"class_index":1,"class_label":"classe_B","score":0.57611688},
            {"class_index":2,"class_label":"classe_C","score":0.21194156}],
  "predicted_class":"classe_B", "predicted_index":1,
  "model_version":"toy-model-v1", "mapping_version":"toy-map-v1", "preprocess_version":"toy-pre-v1",
  "context_id":"toy-request-01", "score_method":"softmax", "abstention_reason":null,
  "warning":"Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique."
}
```

Exemple complet de résultat XAI fictif indisponible (objet interne représenté en JSON ; aucune carte calculée). La géométrie est l’exemple de IA §11.2, reproduit ici ; les logits inventés sont ceux de la passe fictive :

```json
{
  "status":"unavailable","class_index":1,"class_label":"classe_B",
  "model_version":"toy-model-v1","mapping_version":"toy-map-v1","preprocess_version":"toy-pre-v1",
  "context_id":"toy-request-01","pass_logits":[0.0,1.0,0.0],"heatmap":null,"valid_mask":null,
  "geometry":{
    "raw_hw":[100,200],"canonical_hw":[100,200],"model_hw":[224,224],
    "raw_to_canonical":[[1,0,0],[0,1,0],[0,0,1]],
    "canonical_to_model":[[1.12,0,0],[0,1.12,56],[0,0,1]],
    "model_valid_rect":[0,56,224,168],"canonical_valid_rect":[0,0,200,100],
    "operations":[
      {"kind":"resize","input_hw":[100,200],"output_hw":[112,224],"matrix":[[1.12,0,0],[0,1.12,0],[0,0,1]],"rect_xyxy":null},
      {"kind":"pad","input_hw":[112,224],"output_hw":[224,224],"matrix":[[1,0,0],[0,1,56],[0,0,1]],"rect_xyxy":[0,56,224,168]}
    ],"interpolation":"bilinear","align_corners":false
  },
  "error_code":"CAM_CONSTANT",
  "warning":"Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation."
}
```

Variante succès synthétique : même objet et logits, status=ok, error_code=null, heatmap = tenseur float32 [100,200] défini sur papier par A[i,j]=j/199 pour tout i,j, valid_mask = tenseur bool [100,200] entièrement true. Cette définition donne toutes les valeurs sans imprimer 20 000 nombres. Aucun résultat Grad-CAM ni image générés. Le JSON de transport et la compression de la carte ne sont pas définis ici.

## B.2 — Exemples de fichiers et contextes (IA §11)

**ILLUSTRATION EXCLUSIVEMENT DOCUMENTAIRE.** Les valeurs suivantes représentent un scénario E2 de forme correcte, avec classes abstraites et dates, versions, ressources et hyperparamètres fictifs. Les droits sont inconnus, l'approbation est vide, les empreintes sont des placeholders et les métriques ne sont pas évaluées : ce jeu d'exemples est volontairement **No-Go** et ne satisfait pas la promotion opérationnelle. Aucun fichier d'artefact n'est créé. Le lecteur ne doit copier aucune valeur vers une expérience réelle sans audit et revue. Les valeurs de limites, couche XAI et recette sont purement illustratives. Exemples JSON complets des clés de chaque fichier, le binaire model.pth est spécifié exhaustivement par règle de §10.1 plutôt que fabriqué.

### 11.1 model_config.json — fictif

```json
{
  "artifact_schema_version": "1.1",
  "model_version": "toy-model-v1",
  "architecture": "densenet121",
  "architecture_version": "toy-arch-v1",
  "architecture_config": {
    "growth_rate": 32,
    "block_config": [6,12,24,16],
    "num_init_features": 64,
    "bn_size": 4,
    "drop_rate": 0.0,
    "head_in_features": 1024,
    "classifier_bias": true
  },
  "input_shape": [null,3,224,224],
  "input_dtype": "float32",
  "output_dtype": "float32",
  "output_type": "logits",
  "task": "exclusive_multiclass",
  "num_classes": 3,
  "class_order": ["classe_A","classe_B","classe_C"],
  "mapping_version": "toy-map-v1",
  "preprocess_version": "toy-pre-v1",
  "initial_weights": {
    "kind": "imagenet",
    "weights_id": "DenseNet121_Weights.IMAGENET1K_V1",
    "source_ref": "toy-official-source-ref",
    "sha256": "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd"
  },
  "training_stage": "feature_extraction",
  "gradcam": {
    "target_layer": "features.norm5",
    "activation_point": "post_relu",
    "algorithm": "gradcam",
    "implementation_version": "toy-cam-v1",
    "interpolation": "bilinear",
    "align_corners": false,
    "constant_tolerance": 0.000001
  },
  "scoring": {
    "method": "softmax",
    "temperature": null,
    "calibration_ref": null,
    "abstention_enabled": false,
    "abstention_threshold": null,
    "abstention_ref": null
  }
}
```

Alternative CNN candidate : remplacer architecture par cnn_baseline, architecture_version par une révision CNN, architecture_config par l'objet complet suivant ; initial_weights = {kind:random,weights_id:null,source_ref:null,sha256:null}, training_stage=baseline, gradcam.target_layer=nom exact validé du dernier bloc CNN (aucun nom arbitraire imposé ici), activation_point cohérent. Les autres champs restent de même forme, versions et provenance changent pour la release distincte.

```json
{
  "blocks": [
    {"out_channels":16,"kernel_size":[3,3],"stride":[1,1],"padding":[1,1],"dilation":[1,1],"groups":1,"bias":true,"activation":"relu","pool":{"kind":"max","kernel_size":[2,2],"stride":[2,2],"padding":[0,0],"ceil_mode":false,"dilation":[1,1],"count_include_pad":null,"divisor_override":null}},
    {"out_channels":32,"kernel_size":[3,3],"stride":[1,1],"padding":[1,1],"dilation":[1,1],"groups":1,"bias":true,"activation":"relu","pool":{"kind":"max","kernel_size":[2,2],"stride":[2,2],"padding":[0,0],"ceil_mode":false,"dilation":[1,1],"count_include_pad":null,"divisor_override":null}},
    {"out_channels":64,"kernel_size":[3,3],"stride":[1,1],"padding":[1,1],"dilation":[1,1],"groups":1,"bias":true,"activation":"relu","pool":{"kind":"max","kernel_size":[2,2],"stride":[2,2],"padding":[0,0],"ceil_mode":false,"dilation":[1,1],"count_include_pad":null,"divisor_override":null}}
  ],
  "gap_output_hw":[1,1],"classifier_bias":true
}
```

### 11.2 preprocess.json — fictif

Cet exemple conserve DICOM comme format de recherche candidat, sans l'autoriser à l'upload web ; les paramètres DICOM illustratifs ne sont pas ratifiés. Resize letterbox illustratif, statistiques ImageNet de référence, pas de crop ImageNet imposé. `decoder_versions` marquées toy indiquent que rien n'a été installé. Pour ce profil exemple, les deux limites sont explicitement représentées ; elles sont fictives, sans mesure ni ratification. Un format commun suit les mêmes opérations déterministes. La liste de syntaxes DICOM contient ici, pour la recherche seulement, un UID de syntaxe non compressée 1.2.840.10008.1.2.1 ; c’est une valeur de norme, pas un test de support. Un upload DICOM reste refusé car absent de allowed_formats.

```json
{
  "artifact_schema_version":"1.1",
  "model_version":"toy-model-v1",
  "preprocess_version":"toy-pre-v1",
  "preprocess_sha256":"cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
  "implementation_version":"toy-pre-impl-v1",
  "allowed_formats":["png","jpeg"],
  "decode":{
    "decoder_versions":{"Pillow":"toy-version","pydicom":"toy-version"},
    "data_limits":{"formats":["png","jpeg","dicom"],"max_bytes":50000000,"max_pixels":64000000,"max_height":8000,"max_width":8000,"max_decoded_bytes":256000000,"dicom_transfer_syntaxes":["1.2.840.10008.1.2.1"]},
    "web_limits":{"formats":["png","jpeg"],"max_bytes":10000000,"max_pixels":16000000,"max_height":4000,"max_width":4000,"max_decoded_bytes":48000000,"dicom_transfer_syntaxes":[]},
    "single_frame_only":true,"exif_orientation":"apply","alpha_policy":"reject",
    "alpha_background_rgb":null,"color_profile_policy":"assume_srgb",
    "rendered_modes":["L","RGB"]
  },
  "photometry":{
    "rendered_policy":"preserve_rendering",
    "rendered_range":{"method":"fixed_range","min":0.0,"max":255.0,"clip":false,"output_range":[0.0,1.0]},
    "dicom_policy":{
      "modality_policy":"apply_if_present","voi_policy":"audited_range","voi_index":null,
      "presentation_policy":"apply_if_present","polarity_policy":"canonical_once",
      "padding_policy":"mask_if_present",
      "range":{"method":"audited_minmax","min":null,"max":null,"clip":false,"output_range":[0.0,1.0]},
      "missing_tags_policy":"reject","fallback_ref":null
    },
    "nonfinite_policy":"reject","constant_policy":"reject"
  },
  "geometry":{
    "strategy":"letterbox","target_hw":[224,224],"resize_short_side":null,
    "image_interpolation":"bilinear","antialias":true,"resize_rounding":"half_up",
    "offset_policy":"center_extra_bottom_right","pad_value":0.0,
    "coordinate_convention":"xy_pixel_edges","reference_frame":"canonical_display"
  },
  "channels":{"gray_to_rgb":"repeat","rgb_policy":"preserve","channel_order":"RGB","layout":"CHW"},
  "normalization":{
    "method":"standardize","mean":[0.485,0.456,0.406],"std":[0.229,0.224,0.225],
    "statistics_origin":"imagenet_imagenet1k_v1","statistics_ref":"DenseNet121_Weights.IMAGENET1K_V1"
  },
  "output_shape":[3,224,224],"output_dtype":"float32","deterministic":true
}
```

Exemples fictifs de DecodeContext (tableaux pixels de DecodedImage non matérialisés ; toutes clés du contexte présentes). PNG mono 8 bits H=100,W=200, sans EXIF/ICC/alpha, aucune orientation appliquée :

```json
{
  "format":"png","raw_hw":[100,200],"frame_count":1,"decoded_dtype":"uint8","decoded_channels":1,
  "pixel_representation_stage":"rendered_samples","decoder_ref":"toy-Pillow",
  "rendered":{"source_mode":"L","source_bit_depth":8,"exif_orientation":null,"orientation_applied":false,"color_profile_kind":"none","color_profile_ref":null,"alpha_present":false,"alpha_composited":false,"alpha_plane":null},
  "dicom":null
}
```

JPEG utilise exactement le même schéma discriminé que PNG, avec format=jpeg et les valeurs réelles de mode, profondeur, orientation et profil (p. ex. RGB 8 bits, orientation=6 non encore appliquée). DICOM mono 12 bits stockés dans 16 bits non signés, sans LUT/fenêtre/padding, rescale illustratif identité ; syntaxe Data seulement dans ce snapshot :

```json
{
  "format":"dicom","raw_hw":[100,200],"frame_count":1,"decoded_dtype":"uint16","decoded_channels":1,
  "pixel_representation_stage":"stored_samples","decoder_ref":"toy-pydicom","rendered":null,
  "dicom":{"transfer_syntax_uid":"1.2.840.10008.1.2.1","samples_per_pixel":1,"bits_allocated":16,"bits_stored":12,"high_bit":11,"pixel_representation":0,"photometric_interpretation":"MONOCHROME2","rescale_slope":1.0,"rescale_intercept":0.0,"modality_lut":null,"voi_luts":[],"window_centers":[],"window_widths":[],"voi_lut_function":null,"presentation_lut_shape":null,"presentation_lut":null,"pixel_padding_value":null,"pixel_padding_range_limit":null,"padding_mask":null,"modality_applied":false,"voi_applied":false,"presentation_applied":false,"polarity_applied":false}
}
```

Ces objets décrivent un contexte seulement, pas de pixels ni de preuve de décodage. Pour PNG/JPEG commun admissible, Data/web doivent produire contexte utile équivalent, même tenseur et géométrie ; pour ce DICOM, le web refuse avant préparation (format absent de web_limits), sans effet sur l'admission Data auditée. Les valeurs toy ne valident aucun codec.

Exemple dynamique de Geometry (entrée canonique H=100,W=200 ; resize H=112,W=224 ; padding vertical 56+56 ; sx=sy=1,12) :

```json
{
  "raw_hw":[100,200],"canonical_hw":[100,200],"model_hw":[224,224],
  "raw_to_canonical":[[1,0,0],[0,1,0],[0,0,1]],
  "canonical_to_model":[[1.12,0,0],[0,1.12,56],[0,0,1]],
  "model_valid_rect":[0,56,224,168],"canonical_valid_rect":[0,0,200,100],
  "operations":[
    {"kind":"resize","input_hw":[100,200],"output_hw":[112,224],"matrix":[[1.12,0,0],[0,1.12,0],[0,0,1]],"rect_xyxy":null},
    {"kind":"pad","input_hw":[112,224],"output_hw":[224,224],"matrix":[[1,0,0],[0,1,56],[0,0,1]],"rect_xyxy":[0,56,224,168]}
  ],
  "interpolation":"bilinear","align_corners":false
}
```

Le point canonique (100,50) correspond à (112,112) dans le modèle. Inverse : x=(x_m)/1,12, y=(y_m−56)/1,12. Carte sortie H=100,W=200, toute la région couverte dans ce cas ; les lignes de padding ne sont pas des pixels source. Pour un crop, le masque canonique peut être partiel. G09 démontrera des fixtures d'orientation, de padding impair et de crop ; aucun alignement effectif testé ici.

### 11.3 metrics.json — fictif, non évalué

```json
{
  "artifact_schema_version": "1.1",
  "model_version": "toy-model-v1",
  "dataset_release_id": "toy-data-v1",
  "mapping_version": "toy-map-v1",
  "split_version": "toy-split-v1",
  "preprocess_version": "toy-pre-v1",
  "class_order": [
    "classe_A",
    "classe_B",
    "classe_C"
  ],
  "evaluation_protocol_ref": "toy-protocol-v1",
  "evaluation_protocol_sha256": null,
  "entries": [
    {
      "split": "val",
      "scope": "aggregate",
      "source": null,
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
      "reason": "Exemple documentaire, aucune mesure.",
      "scoring": {
        "method": "softmax",
        "temperature": null,
        "calibration_ref": null
      }
    },
    {
      "split": "test_internal",
      "scope": "aggregate",
      "source": null,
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
      "reason": "Aucun test final effectué.",
      "scoring": {
        "method": "softmax",
        "temperature": null,
        "calibration_ref": null
      }
    },
    {
      "split": "test_external",
      "scope": "aggregate",
      "source": null,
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
      "reason": "Scénario fictif Plan C ; validation externe différée.",
      "scoring": {
        "method": "softmax",
        "temperature": null,
        "calibration_ref": null
      }
    }
  ],
  "calibration": null,
  "limitations": [
    "Exemple exclusivement fictif, non opérationnel.",
    "Aucune généralisation externe démontrée."
  ],
  "abstention": null
}
```

Pour illustrer la variante measured sans inventer de performance réelle : une matrice fictive identité 3×3 avec 1 par diagonale correspond à 3 exemples et accuracy=macro-F1=1 sur ce jouet ; chaque support=1, précision/rappel/spécificité/F1=1 ; ROC-AUC non calculable à partir de la seule matrice, donc null dans cet exemple. Représentation complète d’une entrée indépendante de l’exemple non évalué ci-dessus (calcul sur papier, aucun run) :

```json
{
  "split": "val",
  "scope": "aggregate",
  "source": null,
  "status": "measured",
  "evaluated_at": "2026-11-28T00:00:00Z",
  "n_examples": 3,
  "n_patients": null,
  "confusion_matrix": [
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
  "accuracy": 1.0,
  "macro_f1": 1.0,
  "roc_auc_ovr_macro": null,
  "per_class": [
    {
      "class_label": "classe_A",
      "support": 1,
      "precision": 1.0,
      "recall": 1.0,
      "specificity": 1.0,
      "f1": 1.0,
      "roc_auc_ovr": null
    },
    {
      "class_label": "classe_B",
      "support": 1,
      "precision": 1.0,
      "recall": 1.0,
      "specificity": 1.0,
      "f1": 1.0,
      "roc_auc_ovr": null
    },
    {
      "class_label": "classe_C",
      "support": 1,
      "precision": 1.0,
      "recall": 1.0,
      "specificity": 1.0,
      "f1": 1.0,
      "roc_auc_ovr": null
    }
  ],
  "latency": null,
  "reason": "Fictif ; seuls des comptes sur papier sont disponibles, aucune AUC ni latence calculée.",
  "scoring": {
    "method": "softmax",
    "temperature": null,
    "calibration_ref": null
  }
}
```

Exemple indépendant de scoring calibré, sans mesure : pour un checkpoint et une calibration fictifs, une seconde entrée val de même périmètre peut être décrite ainsi (T=2 seulement pour illustrer le type ; aucune calibration réellement ajustée) :

```json
{
  "split":"val","scope":"aggregate","source":null,"scoring":{"method":"temperature_softmax","temperature":2.0,"calibration_ref":"toy-calibration"},
  "status":"not_evaluated","evaluated_at":null,"n_examples":null,"n_patients":null,"confusion_matrix":null,"accuracy":null,"macro_f1":null,"roc_auc_ovr_macro":null,"per_class":null,"latency":null,"reason":"Exemple de structure, calibration et évaluation non réalisées."
}
```

Dans une variante fictive distincte du bundle brut, ScoringConfig.method=temperature_softmax, temperature=2.0, calibration_ref=toy-calibration ; le rapport associé aurait la structure suivante. Les entrées val/test_internal/test_external de cette méthode s'ajoutent aux entrées brutes du bundle ; pour l'exemple Plan C, interne not_evaluated et externe deferred, valeurs null, raisons explicites. Le rapport ne prouve aucun fit ; références toy non admissibles.

```json
{
  "method":"temperature_softmax","calibration_ref":"toy-calibration","fit_split":"val","temperature":2.0,"protocol_ref":"toy-protocol-v1",
  "evaluations":[
    {"split":"val","scope":"aggregate","source":null,"scoring":{"method":"temperature_softmax","temperature":2.0,"calibration_ref":"toy-calibration"},"status":"not_evaluated","ece":null,"brier":null,"reason":"Fictif, aucun fit ni mesure."},
    {"split":"test_internal","scope":"aggregate","source":null,"scoring":{"method":"temperature_softmax","temperature":2.0,"calibration_ref":"toy-calibration"},"status":"not_evaluated","ece":null,"brier":null,"reason":"Test non réalisé."},
    {"split":"test_external","scope":"aggregate","source":null,"scoring":{"method":"temperature_softmax","temperature":2.0,"calibration_ref":"toy-calibration"},"status":"deferred","ece":null,"brier":null,"reason":"Plan C fictif."}
  ]
}
```

Exemple distinct de structure AbstentionReport, P1 brut (seuil fictif uniquement, aucune preuve de choix sur val) ; si variante activée, ScoringConfig.abstention_enabled=true, abstention_threshold=0.8 et abstention_ref=toy-abstention. Entrées de base brutes correspondantes requises.

```json
{
  "scoring":{"method":"softmax","temperature":null,"calibration_ref":null},"threshold":0.8,"abstention_ref":"toy-abstention","fit_split":"val",
  "evaluations":[{"split":"val","scope":"aggregate","source":null,"status":"not_evaluated","coverage":null,"reason":"Seuil illustratif, non validé."}]
}
```

Ne jamais transformer ce calcul en entry réelle. Le statut measured illustre uniquement une branche du schéma, non une mesure attestée. En réel n_examples, date et preuves proviennent du run évalué. G08 traitera les dénominateurs, AUC, ECE et incertitudes.

### 11.4 provenance.json — fictif et explicitement non autorisé

```json
{
  "artifact_schema_version": "1.1",
  "model_version": "toy-model-v1",
  "run_id": "toy-run-e2",
  "created_at": "2026-11-28T00:00:00Z",
  "data_contract_version": "1.1",
  "dataset_release_id": "toy-data-v1",
  "mapping_version": "toy-map-v1",
  "split_version": "toy-split-v1",
  "preprocess_version": "toy-pre-v1",
  "mapping_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "preprocess_sha256": "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
  "class_order": [
    "classe_A",
    "classe_B",
    "classe_C"
  ],
  "plan": "C",
  "experiment_id": "E2",
  "development_sources": [
    {
      "source": "rsna",
      "source_release": "toy-release",
      "license_ref": "toy-unverified-license"
    }
  ],
  "external_status": "deferred",
  "data_attestation_ref": "toy-view-01",
  "run_config_ref": "toy-run-config",
  "run_config_sha256": null,
  "seed": 42,
  "environment": {
    "python": "toy-version",
    "torch": "toy-version",
    "torchvision": "toy-version",
    "os": "toy-os",
    "device": "cpu",
    "cuda": null,
    "driver": null,
    "profile": "research",
    "lock_ref": "toy-lock",
    "deterministic_algorithms": true,
    "reproducibility_notes": "Fictif : aucun environnement testé."
  },
  "initialization": {
    "imagenet_weights_id": "DenseNet121_Weights.IMAGENET1K_V1",
    "imagenet_weights_sha256": "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd",
    "parent_checkpoint_ref": null,
    "parent_checkpoint_sha256": null
  },
  "training": {
    "started_at": "2026-11-28T00:00:00Z",
    "ended_at": "2026-11-28T00:00:00Z",
    "epochs_completed": 1,
    "trainable_parameter_count": 3075,
    "total_parameter_count": 6956931,
    "trainable_modules": [
      "classifier"
    ],
    "bn_policy": "frozen_backbone_eval",
    "optimizer": "AdamW",
    "optimizer_config_ref": "toy-optimizer-config",
    "scheduler": null,
    "amp_enabled": false,
    "batch_size": 1,
    "loss": "CrossEntropyLoss"
  },
  "selection": {
    "split": "val",
    "metric_name": "toy-metric",
    "direction": "max",
    "checkpoint_ref": "toy-checkpoint",
    "selected_epoch": 1,
    "selected_at": "2026-11-28T00:00:00Z",
    "criterion_ref": "toy-selection-rule",
    "metric_input": "scores",
    "scoring": {
      "method": "softmax",
      "temperature": null,
      "calibration_ref": null
    }
  },
  "rights": {
    "research_training": "unknown",
    "model_use_local": "unknown",
    "model_redistribution": "unknown",
    "cloud_hosting": "unknown",
    "public_demo": "unknown",
    "metrics_disclosure": "unknown",
    "reviewed_at": null,
    "valid_until": null,
    "evidence_ref": null
  },
  "approved_by": [],
  "limitations": [
    "Valeurs d'illustration, aucun run exécuté ni droit établi.",
    "Aucune sélection effective sur validation.",
    "Plan C fictif, aucun externe démontré."
  ],
  "training_code_commit": "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
  "export_code_commit": "ffffffffffffffffffffffffffffffffffffffff",
  "export_trace": {
    "source_checkpoint_sha256": null,
    "environment": {
      "python": "toy-version",
      "torch": "toy-version",
      "torchvision": "toy-version",
      "os": "toy-os",
      "device": "cpu",
      "cuda": null,
      "driver": null,
      "profile": "research",
      "lock_ref": "toy-lock",
      "deterministic_algorithms": true,
      "reproducibility_notes": "Fictif : export non exécuté."
    },
    "training_tree_clean": true,
    "export_tree_clean": true,
    "compatibility_ref": null,
    "parity_evidence_ref": null
  },
  "promotion": {
    "level": "limited_demo",
    "approval_ref": null,
    "evaluation_evidence_ref": null,
    "deferred_experiments": [
      "E1",
      "E3",
      "E4",
      "E5"
    ],
    "limitations": [
      "Fictif : expériences et tests non exécutés ; aucun accord."
    ]
  }
}
```

Les champs de training/selection de cet exemple montrent le type attendu, non un entraînement même minimal réalisé. L'incohérence volontaire entre une sélection décrite fictivement et metrics val non évaluées, les droits inconnus, les deux commits placeholders distincts sans preuve de compatibilité/parité et l’approbation de promotion absente doivent bloquer toute tentative de promotion. Le niveau limited_demo demandé ne donne aucun droit d’usage. Un exemple de configuration de run non gelée reste hors bundle ; les vrais snapshots devront porter les preuves réelles, la sélection attestée et les statuts corrects.

### 11.5 checksums.sha256 — fictif, jamais vérifié

```text
1111111111111111111111111111111111111111111111111111111111111111  model.pth
2222222222222222222222222222222222222222222222222222222222222222  model_config.json
3333333333333333333333333333333333333333333333333333333333333333  preprocess.json
4444444444444444444444444444444444444444444444444444444444444444  metrics.json
5555555555555555555555555555555555555555555555555555555555555555  provenance.json
```

Ces cinq lignes sont des marqueurs de structure, pas des digests calculés. Aucune archive, aucun poids ou fixture créé. Les références d'attestation et de config de §3.3 correspondent structurellement aux versions et class_order des exemples ; aucune identité réelle ou mapping ne s'en déduit.


## Journal de révision ciblée S6.13 — V1.1

AV-API-01 approuvé : mise à jour des passages PreparedImage et erreurs XAI (§§5,7.2,9.5,13,14, annexe B). Les exemples d’artefacts en annexe B restent la reproduction historique des schémas IA V1.1, inchangés en V1.2 ; aucune modification des six fichiers ou du bilan historique de clôture. Aucune recréation de G09 ni nouvelle implémentation. Validation finale conjointe reçue.

## Validation finale conjointe S6.13 — 28 novembre 2026

G10 V1.1 validé explicitement. Seul le pseudocode §9.5 a été clarifié à la demande de la porteuse : CAM_FAILED isolé permet 200 partial si la base est valide ; CONTEXT_MISMATCH impose 500 entier. Le reste du contenu pédagogique et des exemples est conservé. Aucun test technique.

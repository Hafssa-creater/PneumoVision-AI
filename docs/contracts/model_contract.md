# Contrat IA — PneumoVision AI

**Version documentaire : V1.2 — finale validée explicitement sur le plan documentaire — AV-API-01 intégré**  
**Séquence :** S6.8 · révision du 28 novembre 2026  
**Chemin canonique :** `docs/contracts/model_contract.md`  
**Producteur :** M2 Medical AI Engineering ; **consommateurs :** M1 pour la frontière Data, M3 pour l'intégration API ; revue commune avant clôture de l'étape 6.  
**Portée :** spécification documentaire uniquement. Aucun modèle construit, poids acquis, test technique, entraînement, mesure, acquisition ni déploiement. Prototype de recherche non clinique.

**Historique :** V1.0 : proposition initiale complète ; organisation générale approuvée explicitement. V1.1 : cinq précisions demandées (scoring par évaluation, limites Data/web, contexte typé, commits distincts, promotion). Les autres conventions sont conservées ; validation définitive explicite reçue le 28 novembre 2026. V1.2 (S6.13) : seul AV-API-01 approuvé est intégré ; les autres conventions V1.1 demeurent validées. Les mentions historiques de V1.1 restent historiques.

## 1. Référentiel, hiérarchie et conventions

Références examinées : PROJECT_INSTRUCTIONS.md ; DECISIONS consolidé (copie `DECISIONS(20261127-235947).md`, pas la copie initiale à dix IDs) ; STATUS complet S6.8 (historique S6.7 inclus) ; étapes 01 à 05 V1.1, notamment 02 interfaces/sécurité, 03 sources/plans, 04 solutions, 05 §6.2 ; index 06 V1.1 §§2–5 ; contrat Data V1.1 §§5–9, 11–13 ; G01–G06 V1.0, G06 validé explicitement lors de S6.8 initiale. Le dossier V3 est historique, non prioritaire sur ces arbitrages. Dépôt Git réel non inspecté ; validation documentaire par la porteuse distincte des accords individuels M1/M2/M3 et des preuves opérationnelles.

Les 38 décisions restent intactes : D01–D10 (10), A02-01–07 (7), P3-1–6 (6), T04-01–08 (8), S05-01–07 (7). Le présent contrat applique notamment D04/D06/D10, A02-07, P3-1–6, T04-05 et S05-01/03/07. Il ne crée pas de 39e décision. Les conventions nouvelles de types, clés, signatures et validations ci-dessous sont **approuvées sur le plan documentaire par la porteuse** ; elles n'annulent aucune décision. Après validation, une divergence avec un choix déjà ratifié exige un avenant motivé ; une divergence entre un guide et le contrat est traitée lors de la revue G04–G06 avant G07.

**DOIT** : exigence de ce contrat documentaire validé ; **PEUT** : facultatif ; **CONDITIONNEL** : dépend de preuves. P0 = socle MVP ; P1 = extension si admissible ; P2 = hors MVP. Une version V1.1 validée autorise la suite documentaire, non le lancement des expériences. Contrôles étape 10, audit 11, reconfirmation J1 obligatoires avant réalisation autorisée.

| Invariants antérieurs | Points encore conditionnels |
|---|---|
| PyTorch ; CNN trois blocs Conv/ReLU/Pool + GAP + Linear ; DenseNet121 et transfert ImageNet nommé ; Grad-CAM | Largeurs/noyaux/pooling exacts CNN ; paramètres d'entraînement, gel partiel détaillé, couche XAI définitive |
| NCHW float32 [B,3,224,224], cible entière et logits [B,K] pour tâche exclusive | K=3 et ordre/labels définitifs, exclusivité, mapping, exclusions, population et admissibilité |
| Prétraitement partagé, train/val/test isolés, six fichiers de release, chargement local sûr | Recette exacte, géométrie, tolérances, codecs, versions installées, preuve des droits |
| Pas de diagnostic, pas de mock présenté comme résultat, pas d'optimisation test | Plan opérationnel A/B/C, mesures, quotas, calibration/abstention P1, publication |

## 2. Architecture, frontières et responsabilités

```text
M1 : Gold gelé + vue train/val attestée + configs autorisées
       → Dataset partagé (lecture paresseuse) → batches CPU
M2 : training hors ligne → validation → checkpoint sélectionné → modèle/protocole gelés
       → évaluateur habilité (test interne / externe réservés)
       → agrégats autorisés → export immuable six fichiers
M3 : API valide l'upload → moteur IA partagé prépare l'image → predict
       → si demandé, generate_gradcam → résultat interne typé → contrat API futur
```

M1 atteste les données, droits, exclusions et versions ; M2 vérifie ce qu'il peut lire, produit le modèle, le preprocessing commun et les artefacts ; évaluateur habilité contrôle les tests réservés ; M3 ne reçoit que le bundle autorisé et agrégats/exemples explicitement autorisés. Aucun chemin de recherche, accès Gold/Bronze, optimiseur ni boucle training dans le runtime web. Entraînement et évaluation séparés conformément à S05-03. Modèle chargé une fois par processus, mode eval, lecture seule, pas de réseau implicite. Concurrence bornée après mesures ; changements de release atomiques avec validation complète et aucune requête mélangeant deux versions.

| Chemin canonique | Rôle futur, pas un fichier implémenté aujourd'hui |
|---|---|
| `src/pneumovision/data/dataset.py` | triplet Data §9 |
| `src/pneumovision/models/baseline.py`, `src/pneumovision/models/densenet.py` | construction locale connue |
| `src/pneumovision/training/train.py`, `scripts/train_model.py` | entraînement hors ligne, G07 |
| `src/pneumovision/evaluation/{metrics,evaluate}.py`, `scripts/evaluate_model.py` | G08, accès réservé |
| `src/pneumovision/inference/{preprocessing,loader,predictor}.py` | recette commune, chargement, prédiction |
| `src/pneumovision/explainability/gradcam.py` | calcul XAI, G09 |
| `configs/{data,labels,preprocess,evaluation}.yaml`, `configs/train_{baseline,densenet}.yaml` | configurations de recherche versionnées |
| `artifacts/runs/<run_id>/` | checkpoints/reprise/trace privée autorisée |
| `scripts/export_model.py`, `artifacts/releases/<model_version>/` | export et bundle immuable G10 |
| `backend/app/services/`, `docs/contracts/api_contract.md` | adaptation transport et erreurs ; contrat API S6.13 uniquement |
| `tests/models/{test_shapes,test_preprocessing,test_metrics,test_gradcam,test_artifact}.py`, `tests/integration/test_pipeline.py` | tests futurs |

Pas de nouveau service ni de dépendance imposée. Python 3.12 ; paire torch/torchvision candidate 2.14.x/0.29.x ; repli contrôlé 2.13.x/0.28.x après preuve d'incompatibilité, CPU même paire si possible ; exactes versions/locks étape 10. Profiles research/serve déjà décidés. Ne pas supposer que les API publiques stable correspondent à l'environnement futur.

## 3. Frontière Data → IA (contrat Data V1.1 strictement conservé)

### 3.1 Admission et isolation

Seul Gold admissible, figé, audit et droits courants valides. M2 reçoit uniquement la projection autorisée train/val et attestation Data §8.2.1, jamais le manifeste global (même interne car il contient test_internal), hashes des tests, effectifs réservés, originaux, annotations, caches, audits ou logs révélant les tests. L'évaluateur contrôle globalement la release en zone réservée ; M2 ne prétend pas effectuer cet audit lui-même. ACL/montages/comptes séparés, test effectif de refus d'accès ; `external_test_locked` ne vaut pas verrou. Aucun filtre Python ne remplace les ACL. Aucun contournement en cas d'échec.

Attestation existante : `data_contract_version`, `dataset_release_id`, `view_id`, `allowed_splits`, `view_sha256`, `view_row_count`, `mapping_version`, `split_version`, `preprocess_version`, `mapping_sha256`, `preprocess_sha256`, `class_order`, `issued_at`, `issuer_ref`, `authorization_ref`, `audit_result` ; `view_columns` si projection. Types/règles exacts Data §8.2.1, aucun ajout de colonne. Vérifier canal authentifié, émetteur et permission actuels, digest de la vue, nombre de lignes, schéma, splits, configs/hashes autorisés, classes et contraintes accessibles. Vérifier tailles et SHA-256 des seuls originaux accessibles avant consommation. Le compte train n'a pas besoin de `manifest_sha256` global ni de `external_manifest_sha256`. Ces deux champs ne doivent pas apparaître dans les artefacts remis au développeur ou à M3. L'attestation globale d'audit reste privée.

Lignes utilisables : quality_status=pass, label_status=confirmed, harmonized_label non nul et membre de class_order, exclusion_reason=[], population admissible, droits, groupes et versions conformes à Data ; split autorisé. Les exceptions train à groupement incertain restent exclusivement celles de Data §8.1.1, jamais généralisées à val/tests. Aucune imputation de normalité, aucun skip ou remplacement silencieux. Si erreur : arrêter lot/run, consigner incident nettoyé et auditer avant reprise. Pas de correction en place d'un test gelé.

### 3.2 Interface Dataset / DataLoader

Le constructeur conceptuel reste celui de Data §9 : `manifest_path`, `data_root`, `split`, `preprocess_config`, `release_metadata`. Pour train/val, release_metadata est l'attestation de vue ; global uniquement pour l'évaluateur habilité. `__len__` = nombre N admissible du split ; `__getitem__(i)` retourne `(image,target,metadata)` pour 0≤i<N, erreur explicite hors bornes. Pas de lecture réseau ; chemins POSIX relatifs privés validés selon Data §7. Le Dataset n'envoie pas de données sur GPU depuis un worker ; transfert dans la boucle d'entraînement.

| Objet | Type exact / forme | Règle |
|---|---|---|
| image unitaire | torch.float32 `[3,224,224]` CHW CPU | RGB ou gris répété selon recette auditée ; fini, déjà normalisé |
| target unitaire | torch.int64 `[]` (scalaire) CPU | 0≤target<K, index dans class_order approuvé, pas one-hot |
| metadata | dict[str,str] | exactement sept clés ci-dessous |
| images batch | torch.float32 `[B,3,224,224]` NCHW CPU | B effectif≥1, taille du dernier lot variable |
| targets batch | torch.int64 `[B]` CPU | même ordre que les images |
| metadata batch | dict[str,list[str]] | sept listes de longueur B |
| logits forward | tenseur flottant `[B,K]` | valeurs finies, pas de softmax dans le modèle |
| loss CE | scalaire flottant pour réduction mean/sum | cible exclusive seulement ; réduction et pondération documentées G07 |

Les sept clés : `image_id`, `source`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `split`. Aucun patient/study ID, chemin, annotation brute, hash ou géométrie imposée dans metadata. G04 reste propriétaire du builder et des splits. `drop_last=false` et parcours exhaustif déterministe en val/test, train sampler selon protocole approuvé. Pas de `squeeze()` supprimant B=1 ; Flatten conserve le batch. Le train PEUT employer AMP en interne après contrôle G07, sans changer la frontière Data float32. Inférence et scores exposés en float32 (conversion contrôlée depuis le calcul interne si autorisé). Le batch ne doit pas mélanger des versions ou recettes incompatibles.

### 3.3 Exemple fictif complet de triplet et attestation

Exemples de ce contrat : toutes les valeurs `toy-*`, `classe_A/B/C`, dates, empreintes répétées et indices sont des illustrations, pas des preuves ni un mapping médical. Aucune fixture ni release créée. Les chaînes de 64 hex ci-dessous sont des marqueurs fictifs syntaxiquement conformes, pas des SHA-256 calculés ; interdit de les accepter en runtime réel. Les représentations tensorielles sont descriptives, pas du JSON physique Data. Exemple : image = tenseur float32 de zéros, forme [3,224,224] ; target = scalaire int64 1 ; metadata =

```json
{"image_id":"toy-image-01","source":"rsna","dataset_release_id":"toy-data-v1","mapping_version":"toy-map-v1","split_version":"toy-split-v1","preprocess_version":"toy-pre-v1","split":"train"}
```

Attestation fictive (source rsna citée comme candidat, aucun accès revendiqué) :

```json
{
  "data_contract_version":"1.1",
  "dataset_release_id":"toy-data-v1",
  "view_id":"toy-view-01",
  "allowed_splits":["train","val"],
  "view_sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "view_row_count":2,
  "mapping_version":"toy-map-v1",
  "split_version":"toy-split-v1",
  "preprocess_version":"toy-pre-v1",
  "mapping_sha256":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "preprocess_sha256":"cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
  "class_order":["classe_A","classe_B","classe_C"],
  "issued_at":"2026-11-28T00:00:00Z",
  "issuer_ref":"toy-issuer",
  "authorization_ref":"toy-authorization",
  "audit_result":"pass",
  "view_columns":["image_id","source","image_path","source_sha256","file_size_bytes","harmonized_label","label_status","quality_status","exclusion_reason","dataset_release_id","split","mapping_version","split_version","preprocess_version","external_test_locked"]
}
```

Cette représentation explique seulement la structure Data. Un lot réel de deux exemples peut avoir x [2,3,224,224], y [2] ; les métadonnées sont regroupées champ par champ. Même pour l'exemple toy, l'attestation ne prouve aucune admission réelle et ne peut servir de donnée d'entraînement.

## 4. Classes, logits et scores

D04 : trois catégories radiologiques provisoires (absence d'anomalie annotée, opacité cible, autres anomalies) ; aucune correspondance numérique ratifiée. Absence de mention ≠ négatif. Opacité ≠ pneumonie confirmée ; consolidation/pneumonie/autres labels ne deviennent pas automatiquement positifs. Exclusivité, cooccurrences, population, règles d'exclusion et compatibilité intersource à auditer. `configs/labels.yaml` après audit fixe `mapping_version` et `class_order`, qui DOIVENT correspondre à l'attestation Data et au bundle. Avant audit, K et ordre opérationnels sont absents (null dans brouillon de conception, pas bundle admissible). Aucun alias, tri alphabétique, libellé inventé ou déduction à partir des poids. Si cible incompatible, arrêt et avenant D04 ; pas de bascule implicite vers multilabel/BCE ou autre K en production.

Pour un z de forme [B,K], CE reçoit directement z et y long. Pour la prédiction, sur la dimension des classes : p_i=exp(z_i−max(z))/Σ_j exp(z_j−max(z)). Chaque ligne a K valeurs finies dans [0,1] et somme proche de 1 selon tolérance justifiée et testée ultérieurement. Aucune conversion de logits en pourcentages avant softmax, aucun softmax avant CE. `predicted_class` suit l'indice argmax des scores non arrondis ; en cas d'égalité exacte choisir le plus petit indice (convention proposée déterministe, non critère clinique). Ordre des scores = class_order, jamais ordre décroissant implicite. La mise en forme UI n'altère pas la décision.

P0 : softmax brut (`softmax`, p=softmax(z), T implicite 1 ; temperature=null dans le schéma). Pour la calibration P1 par température, `temperature_softmax` signifie p=softmax(z/T), T strictement positive et finie, ajustée sur val après sélection du checkpoint. Une température positive conserve l’argmax en arithmétique exacte ; les scores, la calibration et éventuellement les métriques fondées sur les scores peuvent changer. Ne pas déduire une AUC multiclasse identique de cette propriété. Aucun score ne constitue une probabilité de maladie validée cliniquement. Chaque MetricEntry porte la méthode effectivement utilisée (ou prévue, si non évaluée), indépendamment du choix de service ; voir §10.4. P1 : calibration et abstention seulement après sélection et preuve sur val en G08 ; température positive finie, seuil validé, protocole/version tracés. P1 désactivé si absent ; si abstention, predicted_class=null, scores conservés et raison explicitée, jamais « normal ». Aucun seuil clinique, aucune règle de sécurité clinique revendiquée. Exemple papier toy logits [0,1,0] → scores [1/(2+e),e/(2+e),1/(2+e)] ≈ [0,21194;0,57612;0,21194] ; classe_B dans un ordre fictif uniquement.

## 5. Conventions des architectures

### 5.1 CNN baseline (E1)

Invariant : exactement trois blocs Conv2d → ReLU → Pool2d, puis GAP adaptatif 1×1, Flatten à partir de dim 1, Linear(C3,K) avec biais, sortie logits. CNN initialisé sans poids ImageNet ; poids et biais appris sur train. G05 propose 16/32/64, kernel 3, stride 1, padding 1, dilation 1, groups 1, biais vrai, MaxPool 2/2. **Ce profil reste un candidat illustratif**, non arrêté avant les audits/ressources et l'accord de configuration. MaxPool/AveragePool candidats compatibles avec G05. Aucun ajout de BatchNorm, Dropout, couche dense intermédiaire, architecture alternative ou transformation implicite. Si ajout nécessaire, proposer modification motivée.

Le snapshot d'architecture DOIT décrire chacun des trois blocs : in_channels déduit du bloc précédent (3 pour le premier), out_channels positif, kernel_size/stride/padding/dilation (paires H,W), groups diviseur de Cin/Cout, bias bool ; activation `relu`, pool `max` ou `avg`, paramètres de pooling et modes explicites. Forme de chaque sortie calculable : Hout=floor((H+2P−D(Kh−1)−1)/S+1) ; largeur analogue. Pas de dimension nulle ; pooling floor par défaut contractuel proposé ; AvgPool ne supporte pas dilation ; MaxPool ne retourne pas les indices au modèle. Pour profil G05 : [B,3,224,224] → [B,16,112,112] → [B,32,56,56] → [B,64,28,28] → [B,64] → [B,K]. 23 584+65K paramètres, soit 23 779 si K=3 ; chiffres valables seulement pour ce profil fictif, pas compte du modèle final. Forward accepte B variable et ne modifie pas l'entrée.

### 5.2 DenseNet121 (E2/E3/E4)

Architecture officielle torchvision, non réinventée : stem Conv7×7 s2 p3 64 canaux, BN/ReLU, MaxPool3 s2 p1 ; growth rate 32, blocs [6,12,24,16], bottleneck 4k=128, concaténation sur canaux, transition BN/ReLU/Conv1×1 de compression 1/2 puis AvgPool2/2, BN finale, ReLU, GAP, Flatten, Linear(1024,K) avec biais. Drop rate standard 0 dans l'architecture de référence. [B,64,56,56] → [B,256,56,56] → [B,128,28,28] → [B,512,28,28] → [B,256,14,14] → [B,1024,14,14] → [B,512,7,7] → [B,1024,7,7] → [B,1024] → [B,K]. Caractéristiques officielles structurelles et calculs G06 : 7 978 856 paramètres modèle ImageNet original ; backbone 6 953 856, tête nouvelle (1024+1)K, total 6 956 931 si K=3. Recompter sur version réellement installée. Buffers BN non comptés comme paramètres, mais sauvegardés dans state_dict.

- Initialisation E2 : `DenseNet121_Weights.IMAGENET1K_V1` explicitement, provenance officielle, version, URL et digest complet des octets vérifié lors de l'acquisition autorisée ; jamais alias DEFAULT silencieux. Charger d'abord la tête ImageNet originale puis la remplacer par Linear(1024,K) après audit. Pas de download pendant le chargement de release. Si poids indisponibles/non autorisés : fixtures `weights=None` techniques uniquement, pas de prétention transfert ; écart à approuver si vrai MVP incomplet.
- Feature extraction E2 : paramètres du backbone non entraînables (`requires_grad=False`), seule tête entraînable ; backbone `eval()` y compris toutes ses BN, même si `model.train()` a été appelé ; réappliquer le mode du backbone à chaque entrée en phase train. BN affine gelée et running_mean, running_var, num_batches_tracked invariants. Tête en train pendant mise à jour ; val/test/inférence tout modèle eval. Optimiseur futur ne reçoit que trainables. Tête K=3 : 3 075 trainables ; 6 953 856 gelés. En G06 la politique de gel BN était proposée ; elle est maintenant convention normative **validée documentairement** du présent contrat.
- E3 : initialiser selon checkpoint E2 retenu sur validation, fine-tuning du dernier bloc selon plan déjà retenu ; sous-ensemble exact de paramètres, traitement norm5/BN, LR différencié, nombre d'époques et politique d'arrêt à spécifier G07 avant exécution. Blocs gelés restent eval. BN dégelée ou maintenue fixe selon configuration approuvée et journalisée, jamais par accident. E4 multisource conditionnel au plan A et protocole G07 ; conserver provenance du checkpoint parent et politique effective. Aucun chiffre de LR, batch, patience, seuil ou seed définitif imposé ici.
- Chargement runtime pour toutes architectures : construire architecture locale sans téléchargement (`weights=None` pour DenseNet) puis `load_state_dict(strict=True)` ; eval ; état complet gelé pour servir. Les masques de trainables historiques documentent le run, pas un motif de relancer l'entraînement au serveur.

## 6. Preprocessing commun, normalisation et géométrie

### 6.1 Recette et identité

`configs/preprocess.yaml` est la source de recherche. `preprocess.json` contient le snapshot de sa sémantique déterministe applicable et la provenance de sa configuration, pas une deuxième recette écrite à la main. Une version `preprocess_version` identifie une recette complète approuvée après audits réels ; `preprocess_sha256` au sens Data = hash des octets de la configuration privée figée (typiquement YAML). Le hash du JSON exporté est distinct et apparaît dans `checksums.sha256` ; ils n'ont aucune raison d'être identiques. Le snapshot documente la sémantique Data et les limites web séparément ; l’approbation d’export trace ces dernières sans les confondre avec le hash Data. Une restriction web seule ne change pas le hash Data ; aucune divergence de transformation sur le domaine commun. Vérifier source, version et équivalence sémantique à l'export, plus fixtures de parité ; M3 vérifie le snapshot, ses digests de liaison et le canal d'approbation, sans lire les configs privées. Une recette différente exige nouvelle version, audit et cohérence avec release Data/attestation ; pas de normalisation supplémentaire dans le modèle, pas de second transform de poids ImageNet après préparation. Si une variante de modèle nécessite recette différente, émettre la version et l'attestation Data compatibles, sans changer les groupes/partitions ; expliquer les différences et garder protocole comparable. Si modification du contenu scientifique gelé, nouvelle release selon Data, jamais réécriture en place.

### 6.2 Pipeline candidat à auditer (G01/G03)

1. Contrôler format réel et octets, limites de pixels/dimensions, décodage sûr, une image/frame admissible. Appliquer le profil `data_limits` ou `web_limits` selon le contexte de confiance (§6.2.1), jamais selon une valeur choisie par le client. Les limites numériques seront fixées après capacité et sécurité ; aucun nombre garanti. P0 PNG/JPEG web ; DICOM source requis si nécessaire au pipeline Data ; DICOM upload P1 seulement après codecs/risques validés. Une entrée hors domaine n'est pas automatiquement identifiable par l'IA : ne pas prétendre détecter tous les cas non CXR, latéraux ou non adultes.
2. DICOM : respecter type signé/non signé, BitsStored/HighBit et transformations nécessaires, pixel padding, modality LUT/rescale selon tags, VOI ou dynamique choisie, photométrie/presentation LUT ; éviter double inversion MONOCHROME1 et transformation DICOM appliquée à un JPEG déjà rendu. Les intensités ne sont pas des HU. Source originale intacte. Rendu/photométrie/identifiants confidentiels traités selon G01/G03 et droits.
3. PNG/JPEG : conversion contrôlée de profondeur, canaux, orientation EXIF si approuvée, alpha et profils colorimétriques selon politique explicite ; refuser ceux non supportés. Ne pas réinterpréter un rendu PNG comme un DICOM brut. Contrôles QA et exclusion en Data ; en API refus sûr, pas de réparation arbitraire.
4. Transformation photométrique vers une plage float documentée (souvent [0,1] candidat), gestion des valeurs constantes/NaN et clipping justifié. Géométrie : resize direct ou letterbox/crop audité, dimensions finales 224×224, interpolation/antialias, arrondis et valeurs de padding fixés dans snapshot. Préserver la couverture anatomique autant que possible, crop central ImageNet non imposé.
5. Conversion canaux : gris répété trois fois ou RGB selon recette auditée ; ordre RGB, dtype float32, CHW. Normalisation z_c=(t_c−μ_c)/σ_c, σ_c>0. Pour poids `IMAGENET1K_V1` le preset officiel fait resize côté court 256 (bilinear) puis center crop 224 et conversion [0,1], μ=[0.485,0.456,0.406], σ=[0.229,0.224,0.225]. **Référence ImageNet, pas prescription médicale**. La recette CXR définitive dépend des audits réels ; vérifier choix de champ de vue, interpolation/antialias et stats sur développement uniquement. Si normalisation spécifique CXR, calcul stats sur train seulement et justifier écart aux poids. Conserver transformations réellement utilisées, pas une mention vague « ImageNet ». Les trois canaux initialement égaux peuvent devenir différents après normalisation par canal. Aucun contrôle `[0,1]` après normalisation.
6. Augmentations train seulement, paramétrées/seedées selon G07 ; ne pas introduire automatiquement flip horizontal ou crop destructeur. Val/test/inférence : déterministes et même recette par version. Cache éventuellement déterministe borné et séparé des domaines ; jamais augmenter le test. Contrôle final float32 [3,224,224] fini, batch via collation ou unsqueeze(0). Affichage/zoom/contraste utilisateur ne modifie jamais la recette modèle.

### 6.2.1 Limites de décodage distinctes, recette déterministe commune

Le snapshot représente deux profils d’admission explicites (`decode.data_limits`, `decode.web_limits`) et une politique de transformation commune. Data applique ses limites aux originaux autorisés, y compris DICOM si requis ; le web applique les siennes aux uploads et exemples servis, avec validation du transport en amont. Les listes de formats/syntaxes et plafonds peuvent différer, sans imposer un ordre numérique entre les deux profils. La politique commune de décodage, orientation, photométrie, couleur, géométrie, normalisation et dtype ne varie pas selon l’appelant. Un format ou codec autorisé dans Data ne l’est pas automatiquement côté web. Les limites de taille du multipart complet, timeout, concurrence et quotas HTTP restent au contrat API ; elles ne remplacent pas les limites du fichier décodé.

Pour une même entrée binaire admissible dans les deux profils, sous la même recette et environnement compatible, comparer pixels décodés utiles, contexte effectif, tenseur déterministe et géométrie (égalité exacte des champs discrets ; égalité numérique ou tolérance préspécifiée par opération/dtype). Val/test/inférence doivent produire des résultats équivalents ; train se compare avant augmentations, jamais après augmentation aléatoire. Documenter les cas limites, versions des codecs, arrondis, et rejets asymétriques attendus. Une entrée admise Data mais refusée web ne doit pas être redimensionnée ou recompressée en silence pour contourner une borne ; un rejet web n'est pas un label ni un échec d'équivalence sur le domaine commun. Un DICOM et un PNG dérivé ne sont pas la même entrée binaire : pas d'équivalence présumée sans preuve de la conversion. Aucune parité testée ici. Si aucun domaine commun utilisable ou si la parité échoue, pas de promotion web pour le périmètre concerné.

Contrôles avant allocation lorsque possible : taille des octets, en-tête, dimensions positives, multiplication vérifiée H×W, nombre de frames, estimation de l'allocation décodée y compris canaux/profondeur ; contrôler de nouveau les valeurs réelles après décodage et borner les ressources du décodeur. Pas de troncature, skip, conversion avec perte ou fallback implicite. Dans Data, respecter arrêt sûr et audit G04 ; dans le web, erreur typée et purge. Les valeurs exactes et leur justification restent conditionnelles ; `configs/preprocess.yaml` fixe les limites Data et la politique commune ; le snapshot reprend ces règles et ajoute les limites web approuvées à l’export. La référence d’approbation authentifiée de promotion couvre notamment le digest du snapshot et les limites web effectives ; pas de fichier supplémentaire obligatoire.

### 6.3 Géométrie normative proposée (G09 affinera algorithme et tests)

La référence de superposition est **l'image canonique affichable** après correction d'orientation/photométrie approuvée, avant géométrie modèle. L'API/UI doivent afficher ce même référentiel, pas superposer la carte sur l'image brute orientée autrement. L'image brute et la canonicalisation sont représentées par tailles et orientation explicite. Coordonnées : origine coin supérieur gauche, x vers droite, y vers bas ; repère continu en coordonnées de bords pixels, centre pixel (i+0,5,j+0,5). Les tailles sont paires `[H,W]`, boîtes `[x0,y0,x1,y1]` demi-ouvertes. Matrices homogènes 3×3 en convention vecteur colonne `[x,y,1]^T`, coefficients réels finis. L'ordre des transformations est enregistré, pas seulement une taille cible. Orientation brute→canonique et canonique→entrée modèle doivent être explicites ; matrice affine inversible sur région valide, pas de reconstruction de pixels retirés par crop.

Pour resize, sx=Wout/Win, sy=Hout/Hin ; letterbox : dimensions entières H_r,W_r mesurées selon règle d'arrondi retenue, puis padding left/top, right/bottom ; x_m=sx*x+left, y_m=sy*y+top ; crop retire un offset (−left,−top). L'inversion emploie les facteurs réellement appliqués après arrondi, pas uniquement le facteur nominal. Interpolation des cartes `bilinear`, align_corners=false candidat de convention pour repère de centres (validation de G09 nécessaire) ; masque de couverture via géométrie, pas interpolation des régions inexistantes comme évidence. Retourner carte sur image canonique avec masque booléen des pixels couverts ; zones hors crop sont transparentes/inconnues, non « absence d'anomalie ». Zone de padding exclue. Si alignement impossible ou non supporté, erreur XAI explicite, jamais carte décalée. Matrice et rectangles définissent une chaîne affine de base seulement ; toute transformation non affine nécessite extension approuvée. Les transformations aléatoires train ne sont pas utilisées pour la superposition d'inférence.

`Geometry` (objet interne) :

| Champ | Type | Règle |
|---|---|---|
| raw_hw, canonical_hw, model_hw | tuple[int,int] | H,W positifs ; model_hw=(224,224) |
| raw_to_canonical | matrix float[3,3] | affine, orientation réellement appliquée |
| canonical_to_model | matrix float[3,3] | affine, inclut resize/crop/padding |
| model_valid_rect | tuple[float,float,float,float] | partie modèle correspondant à pixels canonisés, bornée au cadre |
| canonical_valid_rect | idem | partie canonique observable après crop, bornée au cadre |
| operations | liste ordonnée de `GeometryOp` | description exacte des opérations, y compris arrondis réalisés |
| interpolation | string | méthode carte versionnée |
| align_corners | bool | politique d'interpolation carte |

`GeometryOp` : `kind` enum `orientation/resize/crop/pad`, `input_hw`, `output_hw` paires positives, `matrix` 3×3, `rect_xyxy` pair de coins ou null (rect crop dans entrée, rect contenu pour pad dans sortie). Composition des matrices dans l'ordre ; orientation seule donne raw_to_canonical ; opérations suivantes composent canonical_to_model. Les opérations photométriques n'entrent pas dans cette liste. Opérations identité peuvent être omises, avec matrices identité cohérentes. Aucun identifiant patient/chemin/EXIF/DICOM brut. Ce type reste interne ; le contrat API décidera projection minimale sérialisable et format heatmap. Les détails géométriques qui varient selon image sont calculés à la préparation, non stockés comme constantes dans preprocess.json.

## 7. Interface IA → API (signature Python conceptuelle, non implémentée)

Les signatures historiques `predict(image)` et `generate_gradcam(image,class_index)` sont conservées, précisées ci-dessous comme méthodes d'un moteur associé à une seule release validée. Les annotations sont une spécification, pas du code à exécuter ni une décision sur la sérialisation HTTP. M3 valide transport/limites, délègue décodage/transforms à la recette commune, ne reproduit ni softmax ni Grad-CAM. G11/contrat API définiront Pydantic/OpenAPI, champ multipart `file`, option Grad-CAM, codes HTTP, taille et encodage. Aucune nouvelle route ici.

### 7.1 Types et préparation

| Type | Champs / contraintes |
|---|---|
| `DecodedImage` | `pixels`: tableau numérique CPU H×W mono ou H×W×3 RGB, dtype initial conforme recette (pas conversion uint8 aveugle) ; `format`: `png/jpeg/dicom` ; `decode_context`: objet `DecodeContext` §7.1.1, nécessaire aux transforms ; privé, jamais métadonnées brutes dans sortie. | 
| `PreparedImage` | `tensor`: torch.float32 CPU `[1,3,224,224]` fini ; `geometry`: Geometry §6.3 ; `model_version`, `preprocess_version`: strings correspondant au moteur ; `context_id`: string opaque éphémère interne à une requête ; `canonical_hw`: dérivé de geometry, pas valeur indépendante. `canonical_display`: CanonicalDisplay §7.1.2, obligatoire ; tensor, géométrie et rendu considérés immuables durant requête. |
| `Engine` | modèle chargé validé, model_config/preprocess/metrics/provenance vérifiés, device autorisé, identité de release et flags droits ; état non exposé à l'utilisateur. |

Le contexte de décodage n'est pas une API publique. Les champs nécessaires et leur nullabilité sont explicités au §7.1.1. Un format qui nécessite un champ absent doit échouer ou suivre le fallback explicitement audité du snapshot, pas une supposition. Le rendu canonique d'affichage est produit par le moteur dans le même preprocessing avant géométrie modèle, via CanonicalDisplay (§7.1.2) ; l'API gère exclusivement sa projection HTTP et sa durée de vie côté transport. Pas de stockage persistant ni d'upload réutilisé pour le train. Ne pas accepter un tenseur pré-normalisé envoyé par un client HTTP ni un objet pickle utilisateur.

Signatures proposées (types conceptuels, pas de code applicatif) :

```text
load_engine(release_dir: AuthorizedLocalPath, device: ApprovedDevice) -> Engine
engine.decode_image(content: BoundedBytes, format: ValidatedFormat) -> DecodedImage
engine.prepare_image(image: DecodedImage) -> PreparedImage
engine.predict(image: PreparedImage) -> PredictionResult
engine.generate_gradcam(image: PreparedImage, class_index: int) -> GradCAMResult
```

`load_engine` appartient à loader.py ; décodage et préparation à preprocessing.py ; predict à predictor.py ; Grad-CAM à explainability/gradcam.py. La méthode `prepare_image` est l'adaptateur unitaire de la recette déterministe commune, pas une deuxième implémentation du Dataset. L'adaptateur Data applique uniquement les augmentations train prévues ; G04 conserve exactement son triplet. Aucune signature publique requise pour ces helpers côté Data. `BoundedBytes` est un contenu déjà soumis aux bornes de transport, encore vérifié au décodage ; `ApprovedDevice` CPU ou GPU approuvé, pas une valeur fournie par le client. `AuthorizedLocalPath` provient de configuration de service de confiance, jamais de requête. Toutes les méthodes peuvent lever une erreur typée `IAError` (§9) pour échec d'entrée/chargement/contrat. Aucune exception brute ne traverse l'API. Conserver un même PreparedImage pour les deux passes ; vérifier les versions/contextes, ne pas recalculer avec une image affichée modifiée. Pas de cache partagé de requêtes ni de hook global réutilisant des activations d'autres images.

### 7.1.1 `DecodeContext` — schéma interne typé

Toutes les clés ci-dessous sont présentes ; `null` signifie absent/non applicable selon les règles, jamais une valeur par défaut implicite. Contexte construit par le décodeur de confiance, pas fourni par un utilisateur. `pixels` contient les échantillons décodés avant transformations communes (palette/alpha ou conversion couleur technique du codec explicitement tracées dans `pixel_representation_stage`). Aucun chemin, tag DICOM brut, EXIF complet, UID patient/étude, texte libre ni octet de profil non contrôlé ne sort du moteur. Les valeurs LUT/masques ne sont pas journalisées ni sérialisées HTTP.

| Champ | Type / nullabilité | Règle par format |
|---|---|---|
| `format` | enum png/jpeg/dicom, non null | égal à DecodedImage.format, dérivé du contenu validé |
| `raw_hw` | tuple[int>0,int>0] | H,W avant orientation ; cohérents pixels et dimensions décodées |
| `frame_count` | int>0 | 1 exigé ; DICOM NumberOfFrames absent pour single-frame admissible selon décodeur audité, jamais supposer si ambigu |
| `decoded_dtype` | enum uint8/uint16/int16/uint32/int32/float32/float64 | conforme aux pixels réels et à la recette ; rejeter variantes non supportées |
| `decoded_channels` | int | 1 ou 3 ; alpha éventuellement traité par le codec selon politique commune, jamais perdu silencieusement |
| `pixel_representation_stage` | enum `stored_samples/rendered_samples` | DICOM brut stored_samples (décompression/sign extension technique documentées) ; PNG/JPEG rendered_samples ; DICOM déjà rendu hors profil brut, exige variante auditée avant usage |
| `decoder_ref` | string non vide | bibliothèque/version/config effective, compatible decoder_versions ; référence locale, pas chemin |
| `rendered` | RenderedDecodeContext ou null | non null PNG/JPEG ; null DICOM brut |
| `dicom` | DicomDecodeContext ou null | non null DICOM ; null PNG/JPEG |

`RenderedDecodeContext` :

| Champ | Type | Règle |
|---|---|---|
| `source_mode` | string non vide | mode réel contrôlé par rendered_modes (ex. L/RGB ; autres uniquement si audités) |
| `source_bit_depth` | int>0 | profondeur source réelle ; JPEG/PNG selon codec ; ne pas supposer 8 bits universels |
| `exif_orientation` | int 1..8 ou null | valeur présente et valide ; null si absente ; erreur si invalide/non supportée ; absence traitée selon règle d'orientation explicite |
| `orientation_applied` | bool | indique si décodeur a déjà appliqué orientation ; si vrai, `raw_hw` reste taille source et l’adaptateur fournit la matrice correspondante ; profil proposé impose false avant préparation commune, sinon rejeter jusqu'à variante auditée |
| `color_profile_kind` | enum srgb/icc/none | aucune donnée de profil brute en sortie ; none signifie absence et non preuve sRGB |
| `color_profile_ref` | string ou null | référence locale éphémère au profil ICC validé, non null si nécessaire pour conversion ; null si none/srgb sans profil nécessaire ; pas d'URL |
| `alpha_present` | bool | présence source ; si true, rejet ou composition commune approuvée ; aucune perte arbitraire |
| `alpha_composited` | bool | true seulement si alpha_present et composition selon fond versionné ; si false et alpha présent, décodeur doit conserver le plan alpha privé jusqu'à composition ou rejeter |
| `alpha_plane` | tableau numérique [H,W] ou null | plan privé conservé uniquement si alpha présent non composé ; dtype/plage bornés et cohérents avec la recette |

Le profil privé éventuel et le plan alpha (`alpha_plane`: tableau numérique H×W ou null dans RenderedDecodeContext) sont des données techniques éphémères bornées, nécessaires à l'opération ; non null seulement si alpha_present et non composited, null sinon. La composition se fait avant sortie CHW ; pour un mode rejeté, aucune PreparedImage. `color_profile_ref` doit désigner un profil réellement disponible au moteur et validé, pas une référence distante. Aucune conversion couleur supplémentaire ne peut être implicite ; parité Data/web sur le même contenu.

`DicomDecodeContext` (profil mono-canal brut) :

| Champ | Type | Règle |
|---|---|---|
| `transfer_syntax_uid` | string UID non vide | syntaxe effective autorisée par profil d'admission ; pas d'UID identifiant patient |
| `samples_per_pixel` | int | 1 dans profil mono ; autres → rejet jusqu'à recette approuvée |
| `bits_allocated`, `bits_stored` | int>0 chacun | bits_stored≤bits_allocated ; cohérence dtype/codecs ; profil exact audité |
| `high_bit` | int>=0 | cohérent bits_stored ; profil standard high_bit=bits_stored−1 ; cas non supporté rejeté |
| `pixel_representation` | int 0 ou 1 | 0 non signé, 1 signé ; vérifier représentation effective |
| `photometric_interpretation` | enum MONOCHROME1/MONOCHROME2 | obligatoire pour profil mono ; pas d'inversion aveugle |
| `rescale_slope`, `rescale_intercept` | float fini ou null chacun | tous deux présents ou tous deux null ; slope non nulle si présent ; règle modality détermine application, pas de mélange avec LUT |
| `modality_lut` | LUT ou null | présente si utilisée ou disponible dans source ; choisir explicitement LUT ou rescale selon recette, ambiguïté non résolue → rejet |
| `voi_luts` | list[LUT] | liste vide si absentes, ordre source conservé |
| `window_centers`, `window_widths` | list[float fini] chacune | longueurs égales, listes vides si absentes ; width et fonction conformes à la recette (LINEAR≥1, LINEAR_EXACT/SIGMOID>0) |
| `voi_lut_function` | enum LINEAR/LINEAR_EXACT/SIGMOID ou null | null si absente ; défaut normatif seulement si explicitement prévu par recette, jamais substitution silencieuse |
| `presentation_lut_shape` | enum IDENTITY/INVERSE ou null | selon source ; LUT effective et polarité traitées une seule fois |
| `presentation_lut` | LUT ou null | si applicable ; conflit/combinaison non supportée → rejet |
| `pixel_padding_value`, `pixel_padding_range_limit` | int ou null chacun | valeurs dans domaine stocké signé/non signé ; range_limit non null exige padding_value ; intervalle inclusif entre les deux bornes |
| `padding_mask` | bool tableau [H,W] ou null | true=pixel padding exclu ; dérivé des valeurs stockées selon politique ; si présent cohérent avec celles-ci ; pas de masque inventé |
| `modality_applied`, `voi_applied`, `presentation_applied`, `polarity_applied` | bool chacun | profil brut : tous false ; toute transformation préalable non représentée/auditée → rejet, pas de double application |

`LUT` = `{entry_count:int>0, first_mapped_value:int, bits_per_entry:int>0, values:list[int>=0]}`. Le descripteur DICOM est interprété par le décodeur (compte 0 encodé → 65536 entrées), `values` a exactement entry_count éléments bornés par profondeur autorisée, premier index interprété selon contexte signé de la LUT. Refuser taille excessive, incohérence et variante non prise en charge ; bornes mémoire avant allocation. Les LUT, fenêtres, valeurs padding et fonctions réellement choisies sont déterminées par `PhotometryPolicy`/`DicomPolicy` versionnées, non par les seuls champs disponibles. Tags requis manquants ou contradictoires → rejet, sauf fallback explicite déjà audité et représentable ; ne pas fabriquer de tags ni substituer le rendu. L’orientation géométrique est la chaîne §6.3 ; le profil DICOM brut ne réoriente pas sur la seule base AP/PA ou de tags patient. Tout autre traitement spatial doit être décrit par recette approuvée et Geometry, sinon refus. Aucune information clinique, de patient ou de projection n’est déduite de DecodeContext.

### 7.1.2 CanonicalDisplay — avenant AV-API-01 approuvé

AV-API-01 a été approuvé explicitement par la porteuse en S6.13. Cette révision ciblée V1.2 expose une projection d'affichage obligatoire de l'adaptateur d'inférence unitaire. Elle ne change aucune transformation scientifique, signature de méthode, classe, score, dimension modèle, géométrie, métrique, code IA, politique Data ou artefact. Validation finale conjointe de la rédaction V1.2 reçue ; aucune preuve opérationnelle.

| Champ de `CanonicalDisplay` | Type exact | Invariant |
|---|---|---|
| `png_bytes` | `BoundedBytes` (octets PNG immuables, non vides) | PNG statique, mono L ou RGB, sans alpha, sans métadonnées sensibles ni EXIF, texte ou ICC non approuvé ; taille bornée |
| `channels` | `Literal[1,3]` | type PNG grayscale ou truecolor respectivement, sans palette ; bool interdit |
| `bit_depth` | `Literal[8]` | profondeur du rendu seulement, bool interdit |

`CanonicalDisplay` n'a ni champ de taille indépendant ni ID public : les dimensions de l'en-tête PNG sont [Hc,Wc] = `PreparedImage.geometry.canonical_hw` (positives) ; le raster décodé doit avoir exactement ces dimensions, ces canaux et cette profondeur. `PreparedImage.canonical_display` est non nullable dans le chemin unitaire ; le lien au `context_id`, `model_version` et `preprocess_version` est celui de l'objet parent, créé atomiquement, sans possibilité de substitution par un autre rendu. Immuabilité des octets, du tenseur et de la géométrie pendant la requête ; pas de référence à un chemin, objet mutable réutilisé, cache partagé, tag DICOM, identifiant patient ou upload original. Les droits et l'admission restent nécessaires : supprimer les métadonnées ne garantit pas l'anonymat des pixels (texte brûlé notamment).

**Production :** le preprocessing partagé M2 capture le raster canonique issu du même passage déterministe, après orientation et photométrie approuvées, avant resize/crop/padding modèle et avant standardisation. Il en dérive le rendu sans modifier le raster utilisé par la branche scientifique. Aucun changement de champ de vue, ordre H/W, orientation, position des centres pixel ou couverture ; aucune seconde lecture/décodage scientifique par M3, inversion du tensor normalisé, réapplication de LUT ou interpolation d'affichage dans le moteur. Pour la recette approuvée dont les composantes canoniques finies sont dans [0,1], projection par composante `q=floor(255*v+0.5)` puis PNG sans perte sur le raster uint8. Exemple papier v=0,0.5,1 donne 0,128,255 ; erreur de quantification au plus 0.5/255 dans ce domaine. Si domaine différent, ne pas clipper ou renormaliser silencieusement : soumettre le mapping visuel compatible et tracé avant service. La quantification est exclusivement visuelle ; le tensor torch.float32 [1,3,224,224] et la CAM float32 canonique restent inchangés, masque bool inchangé. Aucun nouveau paramètre scientifique.

**Traçabilité et bornes :** recette/version et implémentation commune approuvées, version de code, référence d'approbation de promotion et preuve de parité et d'alignement couvrent la projection ; aucune nouvelle clé obligatoire dans preprocess.json/provenance.json ni modification de leur schema 1.1. Si ces preuves ne suffisent pas, soumettre un avenant spécifique avant service. Pas de nouvelle release réputée promue par cette seule révision documentaire ; compatibilité de code/snapshot et droits à vérifier. Respecter DecodePolicy.web_limits, contrôler Hc×Wc×channels, mémoire des copies, octets PNG et plafond HTTP complet (API §§4.2,6.3), y compris Base64 et CAM ; bornes numériques après mesures autorisées, pas de quota fixé ici. Ne pas réduire la résolution pour contourner une borne. Le backend vérifie type, en-tête, cohérence et bornes et encode les octets PNG en Base64 ; pas de réencodage scientifique. Aucun nouveau fichier ni endpoint.

**Durée de vie et erreurs :** objet par requête, réservé à l'adaptateur de service ; ne pas l'ajouter au triplet Dataset ou au batch, ni au cache ou aux logs. Libérer références, buffers, temporaires et graphes sur succès, erreur, annulation et timeout ; libération effective après arrêt du travail en cours, pas de promesse de zéroisation physique Python. Le Viewer détruit les références à la réponse/URL objet à la fin de son cycle selon API. Interface/recette d'affichage non supportée : CONFIG_UNSUPPORTED/MODEL_UNAVAILABLE selon cause, non ready/503 ; incohérence de rattachement au contexte ou à la release : CONTEXT_MISMATCH, échec entier 500 ; défaut interne de raster manquant/malformé : INTERNAL_ERROR 500 ; entrée inadmissible et ressources épuisées : codes existants §9 selon cause, aucune réponse prédictive 200 sans rendu valide. CAM_FAILED n'est partiel que si l'identité, le rendu canonique et la prédiction restent valides et l'échec XAI isolé ; aucune nouvelle erreur IA.

### 7.2 PredictionResult

Forward générique : `[B,3,224,224] → [B,K]` logits. Interface `predict` unitaire : B=1, ne retire que l'axe batch explicitement pour produire des listes de K flottants ; pas de `squeeze()` général. Mode eval + `no_grad` ou `inference_mode` uniquement pour la prédiction. Transférer sur device du moteur, convertir sorties en float32 CPU, vérifier forme/finitude et scores, ne pas conserver graphe. Les métadonnées de version sont tirées du bundle, non de l'upload. Contrat des champs internes (tous obligatoires ; null seulement explicitement autorisé) :

| Champ | Type | Règle |
|---|---|---|
| `status` | enum `ok/abstained` | abstained seulement P1 validé ; échec lève IAError |
| `logits` | list[float] longueur K | logits bruts finis, pas nécessairement exposés HTTP |
| `scores` | list[`ClassScore`] longueur K | ordre canonique, pas tri par score |
| `predicted_class` | string ou null | class_order[argmax], null seulement si abstained |
| `predicted_index` | int ou null | indice correspondant, null si abstained |
| `model_version`, `mapping_version`, `preprocess_version` | string chacun | concordance bundle |
| `context_id` | string | identifiant éphémère interne, rattachement XAI ; pas un ID de patient |
| `score_method` | enum `softmax/temperature_softmax` | deuxième P1 validé seulement |
| `abstention_reason` | string ou null | null si ok ; raison validée non clinique si abstained |
| `warning` | string | avertissement non clinique obligatoire |

`ClassScore` = `{class_index:int, class_label:string, score:float}` ; indice exactement position, label égal class_order[position], score non arrondi pour argmax ; score positif ou nul et ≤1, somme validée. Aucune classe inventée ou confiance garantie. `warning` type string : formulation minimale « Prototype de recherche uniquement — pas de diagnostic médical. Scores du modèle non validés pour un usage clinique. » M3 peut adapter présentation/traduction sans altérer le sens. L'API peut omettre logits et context_id, choisir enveloppe et noms selon contrat API futur ; pas d'exposition de données internes sensibles.

### 7.3 GradCAMResult et gradients

P0 Grad-CAM explicative. Le logit cible est celui de `class_index` (int dans [0,K-1], bool refusé). Le moteur utilise une couche spatiale désignée et validée dans `model_config.json`, appartenant au modèle local autorisé ; jamais module dynamique choisi par utilisateur. Candidats : dernière convolution du troisième bloc CNN avant réduction spatiale ; dernière activation spatiale de DenseNet (`features.norm5` suivie de ReLU ou dernière convolution candidate) à justifier et tester G09. Aucun nom de module final imposé ici ; le snapshot opérationnel nommera le module exact et la sortie effectivement capturée. Si hook sur sortie pré-ReLU, ne pas prétendre qu'elle est post-ReLU. Pour DenseNet, certaines ReLU sont in-place : éviter une capture mutée, vérifier graphe/hook. Aucun choix clinique de couche garanti.

Pour activation A `[1,C,h,w]` et logit z_c : gradient G de même forme ; α_k = moyenne spatiale de ∂z_c/∂A_k ; carte brute ReLU(Σ_k α_k A_k). G09 expliquera dérivation et implémentation ; convention ici : normaliser sur région valide après projection selon politique versionnée, sans division par zéro. Carte constante/non informative (plage ≤ tolérance préspécifiée en G09), gradient absent, NaN/Inf ou géométrie non alignable → indisponibilité explicite et **aucune fausse carte**. Une carte de zéros légitime n'est pas un résultat « normal ». Un hook sur module doit capturer une activation connectée au logit de la même passe, pas un tensor détaché.

Modèle **eval** pendant XAI également (pas de BN/Dropout en train). Passe forward distincte avec gradients activés, hors du contexte `inference_mode`; reconstruire/cloner un tenseur ordinaire si nécessaire et rendre l'entrée différentiable, y compris si tous les poids sont gelés. Ne pas dégeler ni modifier poids/BN/optimiseur ; préférer gradient ciblé par autograd sur activation. Pas de `.backward()` d'entraînement ni accumulation de gradients paramètres ; préserver état et vérifier absence d'effets de bord. Libérer hooks et graphes dans succès/échec, isoler chaque requête ou sérialiser accès XAI ; pas d'utilisation des activations provenant d'une prédiction `no_grad`. Utiliser le même PreparedImage, modèle, version et classe ; le résultat GradCAM fournit les logits de sa passe pour vérification par l’orchestrateur avec PredictionResult, dans une tolérance approuvée ; différence inexpliquée → pas de carte. Ce contrôle est interne au moteur/adaptateur d’intégration, pas un recalcul frontend ni un cache de prédictions. Ne pas recalculer le score à partir de la carte.

| Champ | Type | Règle |
|---|---|---|
| `status` | enum `ok/unavailable` | unavailable pour carte impossible/non informative ; entrée invalide lève IAError |
| `class_index` | int | classe explicitement demandée, validée |
| `class_label` | string | class_order[class_index] |
| `model_version`, `mapping_version`, `preprocess_version`, `context_id` | strings | mêmes que PredictionResult |
| `pass_logits` | list[float] longueur K ou null | logits de la passe XAI pour contrôle de parité interne ; non null si ok, null possible si échec avant forward, jamais exigés du frontend |
| `heatmap` | float32 CPU tensor `[Hc,Wc]` ou null | Hc,Wc canonique ; fini [0,1] uniquement si ok |
| `valid_mask` | bool CPU tensor `[Hc,Wc]` ou null | true pour région couverte, false pour zone hors crop ; valeurs de heatmap hors masque=0 seulement comme stockage, affichage transparent |
| `geometry` | Geometry | taille et transformations de l'image préparée |
| `error_code` | string ou null | null si ok, code XAI si unavailable |
| `warning` | string | « Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation. » |

Si prédiction ok et Grad-CAM échoue, M3 conserve prédiction et indique résultat partiel (pas de carte) ; détails statut HTTP à S6.13. Si abstention, politique P0/P1 proposée : ne pas générer automatiquement une carte de classe prédite (classe absente), possibilité de classe explicitement autorisée seulement si l'API future le prévoit. Carte indisponible ≠ absence d'anomalie. Ne pas revendiquer localisation supervisée.

### 7.4 Exemple fictif complet des résultats internes

Pour un PreparedImage toy [1,3,224,224], Geometry §11.2 et CanonicalDisplay conceptuel ci-dessous, `predict` renverrait **mathématiquement** sur les logits inventés [0,1,0] le résultat suivant (non exécuté) :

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

Exemple complémentaire AV-API-01 : pour le même contexte toy-request-01, le raster canonique fictif H=100, W=200 est mono avec v[i,j]=j/199. `canonical_display` contient channels=1, bit_depth=8 et png_bytes = encodage PNG sans perte du raster q[i,j]=floor(255*j/199+0.5) ; dimensions PNG [100,200], sans métadonnées. Définition mathématique complète du raster (octets PNG non matérialisés), non une image ou une inférence réelle. Le tensor est une valeur interne distincte, non déduite du PNG ; PredictionResult et GradCAMResult gardent exactement leurs champs.

Exemple complet de résultat XAI fictif indisponible (objet interne représenté en JSON ; aucune carte calculée). La géométrie est l’exemple de §11.2, reproduit ici ; les logits inventés sont ceux de la passe fictive :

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

## 8. Reproductibilité, expériences et gel scientifique

| Expérience | Cadre documentaire | Condition |
|---|---|---|
| E1 | CNN RSNA | droits, cible et protocole audités |
| E2 | DenseNet121 ImageNet + tête, backbone/BN gelés RSNA | mêmes critères/splits de référence |
| E3 | DenseNet121 fine-tuning dernier bloc RSNA | politique G07 après approbation |
| E4 | DenseNet multisource | plan A, complément compatible et comparaison préspécifiée |
| E5 | évaluation externe finale | source indépendante admissible, modèle(s) et protocole figés |

Sélection de checkpoint et hyperparamètres uniquement sur train/val (weights, normalisation apprise, class weights calculés sur train ; seuil/calibration sur val). Garder test_internal et test_external hors optimisation, EDA développement et préentraînement. Pour comparaison mono/multi, définir même population d'évaluation, mapping, critères, version de recette et différences nécessaires, tailles et mélange, identifiants des candidats, métrique primaire et règle de sélection **avant** test. Si protocole compare plusieurs modèles, les figer tous avant un seul cycle d'évaluation finale préspécifié ; pas de sélection après lecture des scores réservés. Si fuite, retirer revendication et auditer ; nouvelle version et nouveau test vierge si nécessaire. Évaluateur habilité réalise E5 et remet uniquement agrégats approuvés après gel ; aucun accès test brut au développeur ou M3. Ne pas déclarer indépendance patient sans preuve.

Plan A : RSNA + CheXpert compatible ou complément approuvé, externe VinDr préféré et intégralement hors développement, seul test officiel consensus candidat. Pistes du catalogue 03 maintenues : PadChest (complément ou externe jamais les deux), PadChest-GR (priorité d'étude si CheXpert échoue, parent PadChest non indépendant), REFLACX (images parentes MIMIC-CXR nécessaires), MIMIC-CXR-JPG (faible priorité sans réannotation), CANDID-PTX (exploratoire, cible différente), Shenzhen/Montgomery (No-Go généraliste sans nouveau protocole). PadChest externe conditionnel ; MIMIC-CXR-JPG externe demande nouvelle décision. VinDr ne pourrait devenir complément que par nouvelle approbation explicite et réservation préalable d'un autre externe compatible, pas implicitement. NIH/RSNA et parents/dérivés non indépendants. Plan B : RSNA seul + externe admissible si complément échoue. Plan C : RSNA seul + test interne groupé, externe différé seulement si aucun externe admissible à temps après examen des alternatives. Toute bascule documentée, accordée et préspécifiée avant gel ; jamais sur scores de test. Si RSNA non admissible : arrêt expérimental, fixtures synthétiques techniques seules, MVP IA incomplet. Aucun Go opérationnel ici.

Reproductibilité future : run_id unique, commit d’entraînement exact et commit d’export exact, distincts même s’ils ont la même valeur ; arbre propre exigé pour promotion ou reconstruction fidèle prouvée et approuvée avant release, jamais simple attribution d’un commit à un arbre sale (§10.5), version dataset/vue/attestation/mapping/split/preprocess, versions des configs et digests, seed Python/NumPy/PyTorch et workers/sampler, environnement (Python, torch, torchvision, versions clés, OS, device, driver/CUDA si applicable, profil/lock), modes déterministes et limites connues, configuration effective trainables/BN, optimiseur/scheduler/AMP et LR, epochs réellement exécutées, sélection métrique/checkpoint val, horodatages UTC et preuves. Seed 42 est référence historique, non preuve ni hyperparamètre gelé ; valeur réelle à consigner. Reproductibilité bit-for-bit interplateforme non promise. Run config privée complète conservée avec les droits ; bundle ne contient qu'une projection partageable et références opaques. Checkpoints de reprise/optimiseur réservés `artifacts/runs/`, jamais dans modèle web. Ne pas dupliquer toutes les époques ; quota artefacts 7 Go. Budget 0 DH/100 Go et enveloppes 65/3/7/7/8/7/3 Go conservés. Batches adaptés aux ressources, CPU/Colab/Kaggle seulement selon droits et capacité, aucun cloud implicite.

## 9. Erreurs, sûreté et comportements attendus

`IAError` conceptuel (interne) : `code` enum ci-dessous, `message` string nettoyé non clinique, `retryable` bool, `stage` enum `load/decode/prepare/predict/gradcam/train/evaluate/export`. Le stage et diagnostics privés ne sont pas nécessairement exposés HTTP. Pas de trace Python, chemin, hash privé, ID patient, metadata brute, secret, URL signée ou image dans réponse/log public. Logs minimaux request_id côté API, code, versions autorisées, timing agrégé et statut, accès contrôlé. Erreur de chargement => moteur non ready ; ne jamais renvoyer mock ni scores de substitution. Les correspondances HTTP suivantes sont **indicatives** (contrat API S6.13 les ratifiera), pas des codes d'API déjà validés.

| Code interne | Cause / comportement | Correspondance indicative |
|---|---|---|
| `MODEL_UNAVAILABLE` | bundle absent, retiré, moteur non prêt ; pas de prédiction | 503 |
| `ARTIFACT_INTEGRITY` | fichier/digest invalide, incohérence/version, modèle non chargé | 503, incident interne |
| `ARTIFACT_UNTRUSTED` | origine/droits inconnus, chargeur sûr impossible ; bloquer | 503 |
| `CONFIG_UNSUPPORTED` | schéma/architecture/opération non supportée ; bloquer | 503 |
| `INPUT_TOO_LARGE` | octets/pixels/dimensions/allocation estimée hors limites du profil Data ou web, arrêt avant coût excessif | 413 |
| `INPUT_FORMAT` | format/signature non supporté | 415 |
| `INPUT_DECODE` | fichier corrompu, codec non admissible ou contexte de décodage invalide/incomplet | 400/422 selon transport futur |
| `INPUT_DOMAIN` | contenu/dimensions/frame/politique non admissibles selon contrôles effectifs | 422 |
| `INPUT_PREPROCESS` | recette inapplicable, photométrie/NaN/shape/dtype invalides | 422 si entrée, 500 si interne |
| `CONTEXT_MISMATCH` | prepared image ou XAI d'une autre release/requête | 500, aucun mélange |
| `CLASS_INDEX_INVALID` | bool, type ou indice invalide | 422 si entrée utilisateur autorisée |
| `MODEL_OUTPUT_INVALID` | logits/score/shape non valides, aucune prédiction | 500 |
| `CAM_CONSTANT` | carte non informative, aucune heatmap | résultat partiel si prédiction ok |
| `CAM_GRADIENT` | gradient absent/non fini, aucune heatmap | idem |
| `CAM_GEOMETRY` | alignement non fiable, aucune heatmap | idem |
| `CAM_FAILED` | autre erreur XAI isolée, hooks nettoyés | idem |
| `RESOURCE_EXHAUSTED` | OOM/temps/capacité ; libérer ressources, pas de résultat inventé | 503 ou 429 selon cause/contrat API |
| `DATA_CONTRACT_VIOLATION` | droits/hash/split/target/version/ACL/lecture Data invalides | arrêt run, hors HTTP |
| `EVALUATION_FORBIDDEN` | accès ou protocole test non autorisé | arrêt, audit |
| `EXPORT_FORBIDDEN` | critères/revue/droits manquants | aucun bundle promu |
| `INTERNAL_ERROR` | défaut inattendu, message générique | 500 |

Les erreurs d'entrée ne doivent pas désactiver silencieusement un contrôle. Les erreurs de modèle peuvent conduire à invalider readiness si récurrentes/structurelles. Limites taille/temps/concurrence et classification exacte 400/415/422/429/503 définies plus tard par M3 après mesures ; aucun quota promis. Purger temporaires même si exception. Aucun diagnostic médical ou assurance que le contenu est anonymisé à partir du seul décodage ; en public pas d'image réelle de patient, exemples autorisés uniquement si contrôle robuste impossible. L'inférence ne remplace pas QA clinique.

## 10. Schémas des six fichiers de livraison (proposition normative)

Dossier `artifacts/releases/<model_version>/`, exactement les six fichiers suivants. Pas de septième fichier, pas de `best_model.pth` en livraison. Les champs sont proposés dans ce contrat, distincts des schémas Data. `artifact_schema_version="1.1"` référence le présent schéma IA (à modifier seulement par versionnement explicite). Le passage V1.0 → V1.1 modifie les clés requises (scoring des entrées, profils decode, provenance et promotion). Ne pas charger un ancien bundle en inventant des champs manquants ; migration explicite, revue et réexport seulement à partir de preuves réelles. Aucun ancien bundle opérationnel n’est attesté. JSON UTF-8, objet racine, clés obligatoires sauf mention, clés uniques, pas de NaN/Infinity, bool distinct d'int, entiers non négatifs selon contraintes, flottants finis, chaînes non vides sauf null explicitement permis ; rejeter clés inconnues en V1.1 ou négocier une version compatible explicitement. SHA-256 lowercase 64 hex, dates UTC ISO 8601, identifiants non sensibles et sans traversal. `model_version` identifiant immuable unique de release, pas alias `latest` non résolu ni chemin. Cross-file cohérence obligatoire. Les exemples §§10–11 sont complets sur le plan des champs, **fictifs/non opérationnels** ; aucune approbation, preuve, empreinte ou mesure prétendue. Les champs `null` conditionnels ne permettent pas une release réelle si un gate obligatoire manque.

### 10.1 `model.pth`

Binaire PyTorch `state_dict` uniquement : mapping clé string nom de paramètre/buffer → tensor correspondant à architecture locale connue. CPU au chargement ; paramètres float32 pour profil de release proposé, buffers entiers (p. ex. BN `num_batches_tracked` int64) et float32, formes/dtypes attendus vérifiés par modèle de confiance. Entraînement AMP interne ne change pas le type attendu à la frontière de release ; exporter le state_dict conforme et tester parité. Inclure buffers BN, ni module picklé, ni optimizer, ni callable, ni checkpoint de reprise, ni config exécutable, ni poids tiers uploadés. Strict=True, aucune correction de préfixe ou mismatch silencieuse ; éventuelle migration hors ligne, approuvée et réexportée sous nouvelle version. Vérifier finitude des tenseurs flottants, contraintes de taille/dtype/shape, pas de clés superflues ni absentes.

Exemple de schéma de contenu fictif (DenseNet, extrait explicatif, pas un vrai state_dict) : `features.conv0.weight` [64,3,7,7] float32 ; `features.norm0.weight/bias/running_mean/running_var` [64] float32 ; `features.norm0.num_batches_tracked` [] int64 ; … toutes les clés exactes de la version torchvision réellement retenue … ; `classifier.weight` [K,1024] float32 et `classifier.bias` [K] float32. Le contrat d'exhaustivité est **l'ensemble exact des clés/tenseurs de l'architecture reconstruite dans la version verrouillée**, pas une liste abrégée autorisant des clés manquantes. Aucun fichier binaire généré ici. Pour le CNN candidat, les trois convolutions ont poids [16,3,3,3], [32,16,3,3], [64,32,3,3] et biais [16],[32],[64], tête [K,64] et [K] ; noms de modules locaux à valider en réalisation, tous requis.

### 10.2 `model_config.json`

| Champ | Type | Règle |
|---|---|---|
| artifact_schema_version | string | 1.1 |
| model_version | string | égal dossier et autres JSON |
| architecture | enum `cnn_baseline/densenet121` | pas de classe Python arbitraire |
| architecture_version | string | révision du modèle local/structure |
| architecture_config | objet discriminé | CNNConfig ou DenseNetConfig ci-dessous |
| input_shape | list[int ou null] | `[null,3,224,224]`, null = batch variable, pas un axe dynamique autre |
| input_dtype, output_dtype | string | `float32`, `float32` pour frontière runtime |
| output_type | enum `logits` | pas softmax intégré |
| task | enum `exclusive_multiclass` | seulement si audit exclusivité approuvé |
| num_classes | int | K positif, K=3 si cible D04 validée ; autre K exige avenant |
| class_order | list[string] | K uniques, identiques Data/mapping |
| mapping_version, preprocess_version | string | identiques provenance et snapshot |
| initial_weights | objet `InitialWeights` | origine des poids initiaux, pas instruction réseau |
| training_stage | enum `baseline/feature_extraction/finetuning/multisource` | cohérent architecture/expérience |
| gradcam | objet `GradCAMConfig` | cible de couche et politique XAI versionnées |
| scoring | objet `ScoringConfig` | score brut P0, calibration/abstention P1 |

`CNNConfig` : `blocks` liste de 3 `CNNBlock` ordonnée ; `gap_output_hw`=[1,1], `classifier_bias`=true. `CNNBlock` : `out_channels:int>0`, `kernel_size/stride/dilation:list[int>0]` de longueur 2, `padding:list[int>=0]` longueur 2, `groups:int>0`, `bias:bool`, `activation:"relu"`, `pool:PoolConfig`. `PoolConfig` : `kind:"max"|"avg"`, `kernel_size,stride:list[int>0]` paires, `padding:list[int>=0]` paire, `ceil_mode:false` (profil proposé), `dilation:list[int>0]` paire si max sinon null, `count_include_pad:bool` si avg sinon null, `divisor_override:int>0|null` si avg, null si max. Pas d'indices retournés ; vérifier contraintes PyTorch (padding/pool/groups, sorties positives). Le premier Cin=3 ; suivants déduits ; Linear in_features=dernier Cout. Valeurs G05 illustratives, à approuver comme profil réel après audits. Exemple de bloc fictif complet :

```json
{"out_channels":16,"kernel_size":[3,3],"stride":[1,1],"padding":[1,1],"dilation":[1,1],"groups":1,"bias":true,"activation":"relu","pool":{"kind":"max","kernel_size":[2,2],"stride":[2,2],"padding":[0,0],"ceil_mode":false,"dilation":[1,1],"count_include_pad":null,"divisor_override":null}}
```

`DenseNetConfig` : `growth_rate:32`, `block_config:[6,12,24,16]`, `num_init_features:64`, `bn_size:4`, `drop_rate:0.0`, `head_in_features:1024`, `classifier_bias:true`. Ce sont les constantes structurelles torchvision de référence, non des valeurs de LR etc. Pas de code distant, pas de variation silencieuse de l'architecture.

`InitialWeights` : `kind` enum `random/imagenet/parent_checkpoint`, `weights_id:string|null` (ImageNet: `DenseNet121_Weights.IMAGENET1K_V1` ; random null ; parent ref du checkpoint approuvé), `source_ref:string|null` (URL officielle ou référence opaque autorisée, jamais chemin/secret), `sha256:string|null` (poids initiaux réels vérifiés si non random). DenseNet E2 doit porter ImageNet nommé, E3/E4 parent + chaîne ImageNet dans provenance ; random DenseNet seulement fixture technique, non release transfert. CNN baseline random. `GradCAMConfig` : `target_layer:string` (nom local exact), `activation_point:enum module_output/post_relu` ; `algorithm:"gradcam"`, `implementation_version:string`, `interpolation:"bilinear"`, `align_corners:bool`, `constant_tolerance:float>=0` (seuil technique validé, pas seuil clinique). `ScoringConfig` : `method:softmax|temperature_softmax`, `temperature:float>0|null` (null si softmax brut), `calibration_ref:string|null` (preuve val autorisée si calibré), `abstention_enabled:bool`, `abstention_threshold:float in [0,1]|null` (seuil max score P1 seulement, abstention si max<seuil), `abstention_ref:string|null` (preuve val). Aucun seuil opérationnel dans cette proposition.

### 10.3 `preprocess.json`

| Champ | Type | Règle |
|---|---|---|
| artifact_schema_version, model_version, preprocess_version | strings | versions identiques config |
| preprocess_sha256 | string SHA-256 | digest Data de la config de recherche figée, **pas** digest JSON de ce fichier |
| implementation_version | string | version commune de transformation |
| allowed_formats | list[enum png/jpeg/dicom] | formats web effectivement autorisés (PNG/JPEG P0, DICOM P1) ; liste Data dans decode.data_limits |
| decode | `DecodePolicy` | règles explicites du décodeur et limites |
| photometry | `PhotometryPolicy` | traitement selon format, pas de double transformation |
| geometry | `GeometryPolicy` | paramètres déterministes spatiaux et convention de coordonnées |
| channels | `ChannelPolicy` | RGB/gray répété selon cas ; ordre/layout |
| normalization | `NormalizationPolicy` | méthode, stats et provenance |
| output_shape | list[int] | [3,224,224] |
| output_dtype | string | float32 |
| deterministic | bool | true, aucune augmentation de service |

`DecodePolicy` : `decoder_versions` objet dict[string,string] des bibliothèques autorisées ; `data_limits:DecodeLimits`, `web_limits:DecodeLimits` ; `single_frame_only:true`, `exif_orientation:apply|reject_non_identity|ignore` (absence = identité si acceptée par recette ; si ignore, référentiel affichage correspondant), `alpha_policy:reject|composite`, `alpha_background_rgb:list[float in 0,1]` longueur 3 ou null (null si reject), `color_profile_policy:convert_srgb|reject_non_srgb|assume_srgb` (assume ne prouve pas le profil), `rendered_modes:list[string]` modes source admis explicitement. Ces politiques sont communes aux deux contextes ; les restrictions d'admission, pas les opérations, diffèrent.

`DecodeLimits` (chaque champ obligatoire et non null, valeurs effectives à auditer avant gel) :

| Champ | Type | Règle |
|---|---|---|
| `formats` | list[enum png/jpeg/dicom] | non vide, sans doublon ; profil web exactement égal à allowed_formats |
| `max_bytes` | int>0 | taille du fichier seul, avant décodage |
| `max_pixels` | int>0 | H×W par frame autorisée, avant/après décodage |
| `max_height`, `max_width` | int>0 chacun | dimensions source ; contrôles après orientation également selon limites effectives documentées |
| `max_decoded_bytes` | int>0 | plafond de représentation décodée, y compris canaux/alpha et profondeur ; pas une garantie RAM totale |
| `dicom_transfer_syntaxes` | list[string] | UIDs uniques ; non vide si dicom admis, vide sinon ; codec réellement testé en réalisation |

Les limites ne sont pas des seuils scientifiques. Les valeurs web peuvent être plus restrictives sans réviser le contrat Data. Les limites Data sont cohérentes avec la release et les capacités de recherche ; celles du web avec la recette et les contrôles de service. Aucun format Data n'est implicitement autorisé en upload ; DICOM web P1 exige sa propre preuve. Les formats communs doivent employer la même transformation déterministe et satisfaire la parité §6.2.1, y compris le contexte §7.1.1. Toute modification de snapshot publié exige nouvelle version du bundle ; si elle modifie la recette de recherche figée ou l'admission scientifique Data, appliquer aussi la politique de versionnement/audit Data. Une restriction purement web n'autorise pas à réécrire le YAML Data gelé ni à changer son digest ; la politique web approuvée doit rester traçable dans le snapshot et l'approbation d'export. La source de recherche et les règles web d'admission sont vérifiées séparément, sans second preprocessing.

`PhotometryPolicy` : `rendered_policy:preserve_rendering` ; `rendered_range` objet `RangePolicy` ; `dicom_policy:DicomPolicy|null` (non null si source de recherche ou service DICOM utilisé), `nonfinite_policy:"reject"`, `constant_policy:reject|preserve` (critère audité). `RangePolicy` : `method:fixed_range|audited_minmax`, `min:float|null`, `max:float|null` (fixed_range min<max ; minmax null), `clip:bool`, `output_range:[0.0,1.0]` dans le profil normalisation ImageNet candidat ; si autre plage nécessaire, version/compatibilité à revoir, pas de changement implicite. Pour minmax, masque et pixels pris en compte selon G03, constante traitée par constant_policy sans division nulle. `DicomPolicy` : `modality_policy:apply_if_present|require|none` ; `voi_policy:lut|window|audited_range` ; `voi_index:int>=0|null` pour LUT/window, null sinon ; `presentation_policy:apply_if_present|require|none` ; `polarity_policy:"canonical_once"` ; `padding_policy:mask_if_present|require_mask|none` ; `range:RangePolicy` ; `missing_tags_policy:reject|audited_fallback` ; `fallback_ref:string|null` (référence de règle explicite et versionnée résolue localement, pas de code distant ; null si reject). Le snapshot doit être assez complet pour reconstruire les opérations sans lire une référence privée non disponible ; si une règle de fallback ne peut pas être exprimée par l'implémentation locale versionnée, elle n'est pas supportée et la release est refusée. G01/G03 déterminent ordre exact/compatibilité réelle et fixtures ; aucun enchaînement LUT+fenêtre arbitraire.

`GeometryPolicy` : `strategy:direct_resize|letterbox|resize_center_crop`, `target_hw:[224,224]`, `resize_short_side:int>0|null` si resize_center_crop, `image_interpolation:bilinear|bicubic|nearest`, `antialias:bool` (vérifier compatibilité), `resize_rounding:floor|half_up`, `offset_policy:center_extra_bottom_right` (répartition impaire padding/crop, proposition), `pad_value:float|null` dans plage pré-normalisation si letterbox, null sinon, `coordinate_convention:"xy_pixel_edges"`, `reference_frame:"canonical_display"`. `Geometry` dynamique §6.3 enregistre tailles effectivement réalisées ; une stratégie non prise en charge est refusée. Pas d'augmentation aléatoire dans snapshot de service ; recette recherche trace celle du train dans run config privée.

`ChannelPolicy` : `gray_to_rgb:repeat|reject`, `rgb_policy:preserve|convert_to_gray_repeat|reject`, `channel_order:"RGB"`, `layout:"CHW"`. La formule de conversion RGB→gris, si choisie, doit être fixée par la version d'implémentation et auditée (proposition de profil, pas choix final). `NormalizationPolicy` : `method:standardize|identity`, `mean:list[float] longueur 3|null`, `std:list[float>0] longueur 3|null`, `statistics_origin:imagenet_imagenet1k_v1|train_only|none`, `statistics_ref:string|null`. Standardize exige mean/std, origin non none, ref de poids ou preuve train ; identity null/null/none/null. ImageNet valeurs officielles exactes si origine déclarée ImageNet ; train_only exclut val/test du calcul. Si un format a une plage distincte ou une profondeur différente, implémentation doit disposer de la règle de conversion effective versionnée avant normalisation ; le profil fictif simple ci-dessous accepte seulement PNG/JPEG 8 bits rendus. Le choix final doit être représentable sans ambiguïté ; sinon réviser le schéma avant opérationnel.

### 10.4 `metrics.json`

Ce fichier est toujours présent ; il n'invente pas de résultats manquants. Proposition de structure compacte (G08 détaillera les formules et le calcul, pas de seuil de performance fixé ici) :

| Champ | Type | Règle |
|---|---|---|
| artifact_schema_version, model_version | string | concordance bundle |
| dataset_release_id, mapping_version, split_version, preprocess_version | string | concordance provenance |
| class_order | list[string] | ordre exact |
| evaluation_protocol_ref | string | référence versionnée autorisée, sans hash global test |
| evaluation_protocol_sha256 | string ou null | digest du protocole partageable si autorisé, pas celui du manifeste ni config privée révélatrice |
| entries | list[MetricEntry] | au moins val/test_internal/test_external agrégés pour la méthode de service ; unicité (split,scope,source,scoring.method) ; train facultatif |
| calibration | `CalibrationReport` ou null | preuve d’ajustement sur val et évaluations de calibration si méthode calibrée ; null si calibration absente |
| abstention | `AbstentionReport` ou null | rapport séparé si abstention activée ; null sinon |
| limitations | list[string] | limites scientifiques et données manquantes |

`MetricEntry` :

| Champ | Type / valeurs | Invariant |
|---|---|---|
| split | enum train/val/test_internal/test_external | pas de split synthétique confondu avec vrai test |
| scope | enum aggregate/source | source=null si aggregate |
| source | string ou null | source autorisée si scope=source |
| scoring | `EvaluationScoring` | méthode brute/calibrée effectivement utilisée si measured, prévue si non mesuré ; aucune métrique sans méthode explicite |
| status | enum `measured/not_evaluated/deferred/not_applicable/withheld/invalidated` | `withheld` si agrégat non communicable ; `invalidated` si mesure invalidée, aucun chiffre publié |
| evaluated_at | UTC string ou null | date réelle si measured |
| n_examples | int>0 ou null | mesuré et autorisé uniquement |
| n_patients | int>=1 ou null | seulement si attesté et autorisé ; jamais déduit d'un nombre d'images |
| confusion_matrix | list[list[int>=0]] ou null | K×K, vrai en ligne/prédit en colonne ; somme=n_examples, mesure sans abstention (argmax non arrondi de la méthode de score déclarée, avant abstention) |
| accuracy, macro_f1, roc_auc_ovr_macro | float [0,1] ou null | null si non défini ; règles de macro/missing à préspécifier G08, pas de substitution zéro |
| per_class | list[PerClassMetric] ou null | K éléments dans class_order si measured |
| latency | `LatencyMetric` ou null | mesure réelle distincte, protocole et environnement indiqués |
| reason | string ou null | obligatoire si status≠measured ; si measured peut indiquer métrique non définie |

`PerClassMetric` : `class_label:string`, `support:int>=0`, `precision/recall/specificity/f1/roc_auc_ovr:float [0,1]|null`. Support = somme ligne correspondante ; métriques non définies = null et motif dans reason/limitations. `LatencyMetric` : `device:string`, `batch_size:int>0`, `n_trials:int>0`, `warmup_trials:int>=0`, `mean_ms:float>=0`, `p95_ms:float>=0`, `scope:string` (p. ex. predict warm / end-to-end, préciser preprocessing et XAI), `environment_ref:string`. `EvaluationScoring` = `{method:softmax|temperature_softmax, temperature:float>0|null, calibration_ref:string|null}`. Softmax brut : temperature=null et calibration_ref=null. Calibré : T finie >0 et référence non nulle à l'ajustement autorisé de la température sur val, identique à CalibrationReport et, si méthode déployée, à ScoringConfig. Ces champs sont également requis pour une entrée non mesurée : ils décrivent alors la méthode prévue, pas une exécution. Si aucune calibration n'est définie, ne pas créer une entrée calibrée fictivement planifiée ; conserver l'entrée brute. Une seule version de calibration par bundle ; un autre ajustement exige nouvelle version. Aucune modification de T sur test. Le protocole préspécifié précise la méthode pour chaque split et métrique, y compris le cas des métriques calculées directement sur logits ; CE de sélection n'utilise pas de softmax préalable.

`CalibrationReport` = `{method:"temperature_softmax", calibration_ref:string, fit_split:"val", temperature:float>0, protocol_ref:string, evaluations:list[CalibrationEvaluation]}`. Référence d'ajustement réelle, traçable au checkpoint gelé et au protocole val ; jamais fit sur test. Le rapport est null en l'absence de calibration, non null si ScoringConfig ou une entry utilise temperature_softmax. `CalibrationEvaluation` = `{split:val|test_internal|test_external, scope:aggregate|source, source:string|null, scoring:EvaluationScoring, status:measured|not_evaluated|deferred|not_applicable|withheld|invalidated, ece:float[0,1]|null, brier:float>=0|null, reason:string|null}` ; chaque ligne correspond à une MetricEntry de même clé et scoring, et ne peut être measured que si cette entry est measured. Null pour métrique non définie avec motif. ECE bins, convention Brier multiclasse et autres paramètres préspécifiés dans protocole G08. Comparer brut/calibré sur mêmes exemples/logits si les deux sont rapportés, sans choisir sur test. Les mesures val ayant servi au fit sont signalées comme telles, pas une évaluation indépendante.

`AbstentionReport` = `{scoring:EvaluationScoring, threshold:float[0,1], abstention_ref:string, fit_split:"val", evaluations:list[AbstentionEvaluation]}`. `AbstentionEvaluation` = `{split:val|test_internal|test_external, scope:aggregate|source, source:string|null, status:measured|not_evaluated|deferred|not_applicable|withheld|invalidated, coverage:float[0,1]|null, reason:string|null}`. Lien à la même MetricEntry et méthode par clé ; seuil/référence/méthode exactement ceux de ScoringConfig, preuve val. Mesures sélectives séparées de confusion argmax, dénominateurs non mélangés. Pour rapports non measured, ece/brier/coverage null et raison obligatoire ; aucun chiffre réservé divulgué. Les clés (split,scope,source,scoring.method) sont uniques dans les évaluations de calibration ; les clés (split,scope,source) uniques dans celles d’abstention. Même source/scope et même état de communicabilité que l’entrée liée ; les rapports ne peuvent exposer une mesure interdite dans l’entrée de base. P1 ne devient pas obligatoire : si non activée, abstention=null. Les extensions IC/groupes/métriques sélectives supplémentaires sont réservées à G08.

Une entrée aggregate par split pour la méthode de service est obligatoire même si non évaluée/différée. Si la méthode de service est calibrée, la validation brute et calibrée sont toutes deux mesurées pour toute promotion réelle ; le rapport de calibration doit attester les mesures requises sur les mêmes données et le protocole fixe leurs limites. Si abstention activée, une couverture val réelle liée à la méthode et au seuil déployés est requise ; pour le niveau complet, la couverture est également rapportée sur les tests obligatoires. Si preuve insuffisante, désactiver P1 avant gel, jamais en réaction à un test final. Si calibration active, prévoir aussi la référence brute agrégée sur les mêmes splits, avec états non mesurés explicites lorsque différés ; pour MVP complet, les mesures requises du §12.1 portent sur la méthode réellement déployée et la comparaison brute/calibrée P1 doit être mesurée sur val et sur les tests obligatoires préspécifiés, dans le même cycle gelé (pas de nouvelle sélection). Si P1 non démontrée, ne pas activer ; le socle brut reste admissible si ses gates propres sont remplis. Aucun seuil de performance n'est introduit. Toute mesure de score non autorisée est withheld ; ne pas substituer un score brut à un score calibré de service.

Status non measured => toutes les valeurs métriques, effectifs, matrice, date et per_class null. Pour measured, date réelle, n_examples>0, matrice K×K de somme n_examples, per_class ordonné et métriques définies par le protocole sont requis ; n_patients et mesures non calculables/non disponibles restent null avec motif, jamais imputés. Une entry ne peut pas être measured si les preuves correspondantes sont invalidées. Une mesure réelle mais non diffusable est withheld, jamais 0. Pour le plan C, toute entrée test_external a status deferred et aucune performance externe (y compris rapports P1). Pour A/B, status not_evaluated tant que cycle final non réalisé (cela ne prouve pas indépendance ni succès). Les chiffres du test ne sont remis qu'après gel, en agrégats autorisés et sans retour au développement pour ajuster le modèle. Si le bundle est retiré après incident, suspendre diffusion ; ne pas éditer metrics.json en place. `metrics.json` peut porter un statut non évalué/différé dans une démonstration limitée autorisée (§12.1), mais ne dispense jamais d’une validation mesurée et de la sélection réelle sur val ni des critères scientifiques nécessaires au MVP complet. Les évaluations de test requises ne peuvent être remplacées par une mesure de val. Les résultats affichés suivent les preuves disponibles, pas des promesses.

### 10.5 `provenance.json`

Ce fichier relie les six artefacts à un run traçable sans révéler la zone réservée. Schéma proposé :

| Champ | Type | Règle |
|---|---|---|
| artifact_schema_version, model_version, run_id | string | identifiants uniques |
| created_at | UTC string | date réelle d'export |
| training_code_commit | string | commit exact du code qui a effectivement entraîné/sélectionné le checkpoint (40 hex SHA-1 ou 64 hex SHA-256 Git selon dépôt) |
| export_code_commit | string | commit exact du code d'export effectif ; distinct même si valeur égale |
| export_trace | `ExportTrace` | traçabilité du lien checkpoint/export et compatibilité, sans chemins privés |
| promotion | `PromotionTrace` | niveau demandé, preuves des gates et limitations, approbation indépendante de droits |
| data_contract_version | string | 1.1 |
| dataset_release_id, mapping_version, split_version, preprocess_version | string | mêmes valeurs que Data attestée |
| mapping_sha256, preprocess_sha256 | string SHA-256 | empreintes des configs autorisées au développement ; diffusion seulement si approuvée |
| class_order | list[string] | ordre audité et concordant |
| plan | enum A/B/C | accord opérationnel avant entraînement |
| experiment_id | enum E1/E2/E3/E4 | E5 est évaluation, pas entraînement |
| development_sources | list[`SourceRef`] | sources/révisions approuvées, RSNA référence ; pas de liste d'images |
| external_status | enum reserved/locked/deferred/ineligible | état Data du protocole, pas mesure scientifique ; C=deferred |
| data_attestation_ref | string | référence opaque à preuve privée, partage autorisé, jamais chemin/jeton |
| run_config_ref, run_config_sha256 | string, string SHA-256 ou null | référence et digest de la config privée complète si digest diffusable, pas de secret |
| seed | int>=0 | valeur réellement utilisée |
| environment | `Environment` | environnement réel d’entraînement, profil et reproductibilité ; export distinct dans export_trace |
| initialization | `InitializationTrace` | origine et chaîne de poids |
| training | `TrainingTrace` | politique effective, non choix anticipé |
| selection | `SelectionTrace` | checkpoint sélectionné sur val uniquement |
| rights | `Rights` | par usage et revue ; unknown interdit pour action concernée |
| approved_by | list[string] | rôles signataires documentés, pas d'accord inventé |
| limitations | list[string] | risques/limites, écart et repli explicités |

Types imbriqués :

- `SourceRef` = `{source:string, source_release:string, license_ref:string}` ; source et release autorisées et uniques, pas de chemin privé ni identité patient.
- `Environment` = `{python:string, torch:string, torchvision:string, os:string, device:string, cuda:string|null, driver:string|null, profile:string, lock_ref:string, deterministic_algorithms:bool, reproducibility_notes:string}`. Versions effectives, pas paire candidate prétendue installée ; device CPU implique cuda/driver null si non utilisés.
- `InitializationTrace` = `{imagenet_weights_id:string|null, imagenet_weights_sha256:string|null, parent_checkpoint_ref:string|null, parent_checkpoint_sha256:string|null}` ; E1 random tous null ; E2 ImageNet deux premiers non nuls ; E3/E4 parent checkpoint et chaîne d'origine ImageNet vérifiés. Si un autre profil approuvé utilise initialisation directe ImageNet, expliciter via `initial_weights` et réviser le profil en G07 avant exécution. Pas de chargement réseau à partir de ces champs.
- `TrainingTrace` = `{started_at:UTC string, ended_at:UTC string, epochs_completed:int>=1, trainable_parameter_count:int>=1, total_parameter_count:int>=1, trainable_modules:list[string], bn_policy:enum frozen_backbone_eval/explicit_train_eval_policy/not_applicable, optimizer:string, optimizer_config_ref:string, scheduler:string|null, amp_enabled:bool, batch_size:int>0, loss:string}`. Trainables ≤ total ; listes/modules exacts de la politique réelle, `optimizer_config_ref` pointe vers snapshot privé autorisé avec LR/weight decay etc. CE uniquement après audit exclusif. Champs obligatoires en release réelle, valeurs d'exemple ne préjugent pas G07 ; provenance ne permet pas de relancer entraînement sans config privée. Hyperparamètres effectifs sont reportés après réalisation ; aucun champ ne fixe LR/epochs aujourd'hui.
- `SelectionTrace` = `{split:"val", metric_name:string, metric_input:logits|scores|argmax, scoring:EvaluationScoring, direction:max|min, checkpoint_ref:string, selected_epoch:int>=1, selected_at:UTC string, criterion_ref:string}` ; référence du checkpoint source choisi uniquement sur val, epoch≤epochs_completed ; pas de chiffre de test. Règle de départage et métrique primaire à préspécifier G07 ; preuve privée. Scoring brut pour sélection du checkpoint avant calibration ; metric_input=logits pour CE, scores pour métrique probabiliste, argmax pour métrique discrète. La méthode de score et la règle de sélection ne sont pas déduites de la méthode du service. Si la métrique de sélection n’est pas un champ public de metrics.json, preuve privée authentifiée obligatoire, aucune valeur inventée.
- `ExportTrace` = `{source_checkpoint_sha256:string SHA-256|null, environment:Environment, training_tree_clean:bool, export_tree_clean:bool, compatibility_ref:string|null, parity_evidence_ref:string|null}`. Les deux commits identifient les arbres effectivement exécutés. Les SHA Git ne sont ni hash du checkpoint ni hash des fichiers livrés. En réel, source_checkpoint_sha256 obligatoire si partage autorisé, sinon preuve authentifiée privée contrôlant le digest et référence de parité/compatibilité obligatoire ; si non diffusable, null explicite. Le checkpoint est celui de selection.checkpoint_ref, pas le parent initial. Deux environnements et deux commits même si identiques ; conserver les locks/configs réellement utilisés. Si arbre sale, trace privée du diff et reconstruction fidèle à un commit approuvé avant promotion ; ne pas prétendre que le commit antérieur identifie à lui seul l'exécution. Pour promotion, les deux indicateurs clean doivent être vrais au moment des exécutions attestées, ou, si false, une reconstruction fidèle et une preuve authentifiée de l’arbre réellement exécuté sont exigées via compatibility_ref avant export ; aucune fausse déclaration de propreté. Si cette preuve ne permet pas de rattacher exactement le code exécuté à un commit, bloquer la promotion jusqu’à régularisation autorisée. Les commits d’exécution ne sont pas remplacés rétroactivement par un commit ultérieur. Si commits différents, compatibility_ref obligatoire et preuve de revue des différences (architecture, recette, score, chargement et protocole), état exact et parité logits/scores/géométrie attestés sur fixtures et périmètre autorisé ; si identiques, parité toujours obligatoire, compatibility_ref peut être null si absence d'écart attestée. Aucune modification silencieuse des poids ni choix sur test ; si changement scientifique, nouvelle version/protocole et règles de test vierge. Refs opaques et droits, pas de diff privé dans bundle. `created_at` date d’export, postérieure ou égale à sélection/fin de run.
- `PromotionTrace` = `{level:limited_demo|complete_mvp, approval_ref:string|null, evaluation_evidence_ref:string|null, deferred_experiments:list[enum E1/E2/E3/E4/E5], limitations:list[string]}`. Niveau demandé dans un brouillon, accordé seulement si référence authentifiée et gates §12.1 satisfaits ; liste unique des expériences reportées et motifs dans limitations (les évaluations de splits sont décrites dans metrics). Pour complète, E1–E3 jamais différées, E4/E5 selon plan. Pour limitée, expériences restantes explicitement différées, aucune sélection réelle absente. Preuve d'évaluation agrégée et de recette à confirmer par évaluateur/M1/M2/M3, pas de données brutes. `approval_ref` et `evaluation_evidence_ref` non null en promotion, null possibles dans exemple No-Go. Le niveau n'est pas une autorisation publique/cloud : droits par usage restent distincts. Pas de septième fichier.
- `Rights` = `{research_training:allowed|denied|unknown, model_use_local:allowed|denied|unknown, model_redistribution:allowed|denied|unknown, cloud_hosting:allowed|denied|unknown, public_demo:allowed|denied|unknown, metrics_disclosure:allowed|denied|unknown, reviewed_at:UTC string|null, valid_until:UTC string|null, evidence_ref:string|null}` ; décisions par usage/version/périmètre, synthèse de preuves de toutes sources/poids. `allowed` nécessite preuve authentifiée et revue actuelle, échéance si applicable ; null valid_until ne signifie pas licence perpétuelle. Local nécessite model_use_local allowed, entraînement passé doit avoir été autorisé, distribution à M3 seulement selon droits et périmètre interne ; publication/cloud dépendent de droits correspondants, pas de permission déduite d'une autre. Metrics/disclosure bloquée implique withheld pour valeurs non partageables. Réévaluer à chaque usage et retrait ; preuve de consentement/autorisation hors bundle privé. Les noms de champs de Rights ne remplacent pas le registre Data par action (§5) et ne modifient pas son vocabulaire normatif.

Jamais `manifest_sha256`, `external_manifest_sha256`, `view_row_count`, liste d'images, patients, annotations, secrets ou caches de test dans provenance publique. La traçabilité fine (vue exacte, digest/attestation autorisés à M2, configs, audit, run, checkpoint) reste dans espace privé et ACL ; une référence opaque suffit à M3, qui vérifie l'approbation de publication authentifiée. Si un digest de mapping/preprocessing lui-même est non diffusable, ne pas exposer ce bundle à ce destinataire ; solliciter version/profil partageable approuvé, ne pas falsifier la liaison. Les données nécessaires à la recette de service doivent être partageables et présentes dans preprocess.json ; si droits insuffisants, pas de service. Aucun artefact ne révèle un effectif réservé avant autorisation de l'évaluation finale.

### 10.6 `checksums.sha256`

Texte UTF-8 (ASCII pour les lignes), cinq lignes, format `64 caractères hex minuscules`, deux espaces, nom exact de fichier relatif au dossier. Liste fixe : model.pth, model_config.json, preprocess.json, metrics.json, provenance.json ; aucun auto-hash ni nom de chemin traversant, doublon, lien symbolique, entrée supplémentaire ou omission. Le SHA-256 porte sur **les octets livrés**. Le hash de `preprocess.json` ne remplace pas `preprocess_sha256` Data ; le digest de `model.pth` n'est pas le digest des poids ImageNet initiaux. Le manifeste n'est pas une signature ; confiance établie par canal de release authentifié et preuve d'approbation séparée, conservée dans processus de livraison/revue (pas de septième fichier exigé). Rejeter incohérence et empêcher TOCTOU : vérification et chargement de la même copie locale immutable/read-only contrôlée, staging atomique, aucune modification concurrente.

## 11. Exemples fictifs complets des JSON, du contexte de décodage, de la géométrie et des checksums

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

## 12. Promotion, intégrité et chargement sécurisé

### 12.1 Gates de promotion (M2 producteur, M1/M3 relecteurs)

1. Autorisations actuelles : sources et poids initiaux, entraînement, conservation, usage local et remise à M3, publication éventuelle. Unknown = bloque l'action ; cloud/public contrôlés séparément. M1 vérifie Data, évaluateur atteste l'isolation globale, M2 vérifie vue autorisée.
2. Dataset frozen réel, mapping exclusif et class_order approuvés, recette auditée/versionnée, split/evaluation protocol gelés, architecture et runtime approuvés. Aucun exemple toy admissible.
3. Run réel identifiable et sélection de checkpoint sur val selon règle préspécifiée ; validation agrégée mesurée pour la méthode déployée, politique BN/trainables, config et logs privés, paramètres cohérents, pas de test utilisé pour choisir. Commits training/export et compatibilité prouvés selon §10.5 ; E5 après gel si admissible. Appliquer ensuite les gates spécifiques au niveau de promotion ci-dessous ; plan C dérogation explicite, pas de généralisation externe revendiquée.
4. Export état poids/buffers CPU conforme, modèles localement connus, quatre JSON partageables complets, checksums des cinq fichiers. Contrôler cohérences de versions, métrique réelle si affichée, schémas, géométrie, droits. Six fichiers stricts. Tests d'artefact, de forme, preprocessing et XAI exécutés et attestés ultérieurement avant usage réel. Ne pas promouvoir si test de parité échoue.
5. Revue M1/M2/M3, approbation authentifiée de la release et périmètre d'usage (local/public), dépôt immuable en lecture seule, activation atomique. Journal d'approbation hors dossier (pas de septième fichier), pas de signature fictive. Revalidation des droits à chaque diffusion. Une correction quelconque des octets publiés, même métriques ou avertissement intégré, exige nouvelle version, nouveaux checksums, réapprobation. Ne pas changer le contenu de l'ancienne release ; retirer par décision/log externe si nécessaire. Une mise à jour de métriques après test n'autorise pas un nouveau choix de modèle ; nouveau bundle de mêmes poids possible si protocole/poids figés et agrégats autorisés, traçabilité de la relation entre versions.

#### 12.1.1 Niveaux de promotion et évaluations obligatoires

Le niveau est une convention de recette proposée, pas une nouvelle décision de périmètre. Les cinq gates communs ci-dessus sont obligatoires pour toute release réelle servie, même limitée : droits actuels, Data frozen et exclusivité/mapping/recette audités, modèle réellement entraîné et sélectionné sur val, mesures val réelles autorisées pour la méthode déployée, isolation effective, intégrité/sûreté/parité/Grad-CAM, tests techniques attestés et approbation authentifiée. Une fixture synthétique ou un mock de développement n'est **aucun** de ces niveaux et n'est jamais présenté comme livraison. L'absence de droits RSNA ou de mapping admissible arrête l'expérience ; ne pas utiliser une démonstration limitée pour contourner ces gates.

| Niveau / plan | Expériences et évaluations indispensables | Évaluations ou expériences différables et communication |
|---|---|---|
| Démonstration limitée — A/B/C | Au moins un vrai modèle E1/E2/E3 (E4 seulement A et après ses dépendances), checkpoint et val mesurée selon protocole ; gates communs et recette technique du périmètre réellement démontré | Test interne/externe peuvent rester not_evaluated en attente ; externe plan C deferred. Comparaison E1–E4 et E5 non achevées explicitement signalées ; aucune affirmation de performance finale, de généralisation ni de MVP complet. |
| MVP complet — A | E1, E2, E3 et E4 réalisés ; comparaison mono/multisource préspécifiée ; val réelle ; test_internal et test_external (E5) mesurés après gel pour les modèles requis par protocole, avec résultat agrégé communicable et méthode de score identifiée ; recette MVP et documentation des limites | Aucune de ces expériences/évaluations obligatoires différée. Si complément ou externe échoue avant gel, nouvelle décision de plan selon règles A→B/C, jamais sur scores du test ; sinon limité ou incomplet. |
| MVP complet — B | E1, E2, E3 réalisés ; val réelle ; test_internal et E5 test_external indépendant mesurés après gel selon protocole ; agrégats autorisés et recette MVP | E4 reportée car mono-source, motif consigné ; aucune revendication multisource. Externe non réalisé → pas de complet B. |
| MVP complet — C (repli approuvé) | E1, E2, E3 réalisés ; val réelle ; test_internal groupé mesuré après gel ; repli C motivé et approuvé après examen des alternatives externes ; recette MVP locale et limites | E4 et E5 différées, externe `deferred`, aucun chiffre ni revendication d'indépendance externe/généralisation. Complet au périmètre réduit explicitement accepté, pas au périmètre scientifique du plan A. |

Les exigences d'expérience portent sur le programme de recherche et sa comparaison documentée, pas sur l'obligation d'avoir plusieurs state_dict dans un même bundle. Pour chaque modèle requis, références de runs/protocole/agrégats autorisés attestent la réalisation ; le bundle du modèle livré contient ses propres metrics.json et provenance. L'évaluateur habilité conserve les preuves privées et ne transmet aucun résultat réservé avant gel de tous les modèles et règles nécessaires. Une fois le test consulté, ne pas ajuster seuil, modèle, recette ou plan ; toute modification scientifique exige nouvel audit et nouveau test vierge lorsque nécessaire. Les tests mesurés peuvent être faibles : aucune garantie clinique ni seuil de performance arbitraire ; critères scientifiques préspécifiés G08 et recette doivent être satisfaits pour le périmètre revendiqué.

Pour les splits obligatoires, `measured` signifie mesures réelles, autorisées et vérifiables ; `not_evaluated`, `deferred`, `not_applicable`, `withheld` ou `invalidated` ne satisfont pas le gate de livraison complète pour ce destinataire. Si une métrique particulière est mathématiquement non définie, null motivé et protocole G08, sans prétendre succès ni inventer un chiffre ; examiner si le critère scientifique reste satisfait. Une évaluation effectuée mais non communicable peut être attestée en zone privée, mais ne suffit pas à présenter au destinataire une livraison complète avec transparence F06 ; limiter périmètre/destinataire ou arrêter selon droits et revue. Une invalidation due à une fuite, un défaut d’intégrité ou un protocole invalide suspend aussi la démonstration limitée lorsque ses gates communs sont affectés ; elle ne peut être contournée par changement de niveau. Une démo limitée exige toujours val mesurée communicable dans le périmètre approuvé. P1 calibration/abstention ne sont pas obligatoires ; si activées, preuve val et évaluation de la méthode active selon §10.4 requises. Les reports plan C ne dispensent jamais du test interne.

`promotion.level` et `deferred_experiments` concordent avec preuves, plan, metrics et approbation. Pour niveau complet A : liste vide ; B : E4 uniquement ; C : E4 et E5 uniquement. Pour limitée, liste exhaustive des expériences non réalisées, distincte des statuts de test ; tout report et limitation est communiqué. Une démo déjà autorisée peut devenir complète seulement par nouvelle release immuable, même checkpoint gelé si approprié, nouveaux agrégats, hashes, preuve et revue ; pas d'édition en place. Le statut de service doit signaler le niveau réel et ses limites ; représentation HTTP/UI à S6.13. Le niveau complet du contrat IA ne valide pas seul le MVP global : intégration API/UI, sécurité, documentation, recette Docker locale et autres AC de conception 01 restent exigées. La mise en ligne reste conditionnelle à droits, sécurité et capacité ; local complet n'implique pas public. Le niveau limité n'autorise ni mise en ligne ni usage public automatique, qui nécessitent preuves séparées.

### 12.2 Ordre de chargement futur (pas de code exécuté)

1. Identifier release locale approuvée via config serveur de confiance, pas de `latest` non résolu ; vérifier dossier regular files sous racine autorisée, aucun symlink/reparse/chemin sortant, taille bornée et permissions. Bloquer avant désérialisation si origine ou droits invalides.
2. Vérifier six fichiers exacts et manifeste de hash, puis SHA-256 octet à octet de chaque fichier ; preuve authentifiée extérieure au manifeste. Verrouiller copie lecture seule et éviter modification entre validation et load. Hash valide ne protège pas d'un paquet malveillant fourni par attaquant.
3. Parser JSON strict avec taille/profondeur bornées, versions et champs supportés ; contrôler cross-file : model_version, class_order/K, mapping, preprocess_version et digest config, dataset/split/plan, méthode scores/calibration et scoring de chaque entrée, profils Data/web et contexte, initial weights et provenance, commits training/export et preuve de compatibilité, expérience/stage, droits, niveau de promotion et statuts measured vs différés. Refuser config arbitraire, code dynamique, chemin ou URL exécutables.
4. Construire architecture par whitelist locale (`cnn_baseline` ou `densenet121`), paramètres bornés et validés, sans chargement réseau ni `eval()` Python de chaînes. `torch.load(..., map_location='cpu', weights_only=True)` lorsque compatible et vérifié ; état tensors-only, vérifier noms/formes/dtypes/finitude, `load_state_dict(..., strict=True)`. Si mode sûr indisponible/incompatible, **arrêt** et adaptation hors ligne approuvée (pas de fallback `weights_only=False`, pas d'allowlist automatique, pas de modèle picklé arbitraire). `weights_only` réduit surface de désérialisation mais ne garantit ni authenticité ni protection exhaustive contre OOM/code malveillant ; taille, provenance, ressources et accès restent indispensables.
5. Passer modèle en eval, device approuvé, désactiver gradients paramètres en service, tester shape/finitude sur fixture synthétique autorisée et compatibilité recipe (étape réalisation uniquement), vérifier mode BN et readiness. Aucune métrique clinique ne découle du smoke test. Aucun `torch.hub.load` ou download implicite dans API. Si échec, non ready et modèle indisponible, pas de fallback mock.
6. `predict` exécute passage sans gradients ; `generate_gradcam` passage distinct avec gradients nécessaires, même état modèle. Revue état avant/après XAI et concurrence en G09/G13. Limiter charge CPU/RAM, pas d'accès Data dans runtime, libérer temporaires. Health technique distinct de readiness modèle ; règles endpoint au contrat API. Un modèle peut être techniquement chargé mais interdit d'usage si droits révoqués ou gate scientifique invalide ; readiness du service de prédiction doit refléter l'interdiction.

### 12.3 Règles cross-file récapitulatives

| Liaison | Vérification future |
|---|---|
| Dossier et 4 JSON | model_version identique ; schema 1.1 supporté |
| config / provenance / metrics | class_order exactement même ordre ; num_classes=longueur ; mapping_version identique |
| Data attestation / provenance / config | data_contract_version, dataset_release_id, mapping/split/preprocess et class_order concordants ; digests mapping/preprocess contrôlés par M2, pas divulgation test |
| preprocess / provenance / config | preprocess_version et preprocess_sha256 identiques là où présents ; output_shape/dtype correspondent input_shape sans B |
| Data YAML vs JSON snapshot | vérification équivalence sémantique lors export ; hash YAML différent du hash octets JSON |
| model.pth / architecture | tensor keys exactes, formes/dtypes/buffers, compte total, strict load |
| initial_weights / initialization | E2 ImageNet nommé et digest, E3/E4 parent traçable ; stage/experiment conformes |
| training / architecture | trainables≤total, E2 head only + frozen BN, E1 tous paramètres du profil, E3/E4 politique approuvée |
| scoring / metrics / selection | méthode de service = scoring des entrées agrégées obligatoires ; brut T/ref null, calibré T/ref concordants avec rapport val ; unicité split/scope/source/méthode ; selection avant calibration, metric_input explicite ; abstention séparée et preuve val ; aucun ajustement test |
| decode / preprocessing / Data | allowed_formats = web_limits.formats ; syntaxes selon chaque profil ; même politique commune, contexte discriminé et parité attestée sur domaine commun ; hash YAML distinct du snapshot |
| provenance / run / export | training_code_commit et export_code_commit effectifs ; checkpoint sélectionné lié à export_trace ; environnements et preuves de compatibilité/parité, notamment si commits diffèrent ; aucune fausse trace d'arbre propre |
| promotion / metrics / provenance | niveau, preuves et reports selon §12.1.1 ; val measured pour les deux niveaux ; interne obligatoire pour complet ; A/B externe measured, C externe deferred et E4/E5 reportées ; pas de promotion toy ni simple droit déduit |
| plan / external_status / metrics | C deferred sans chiffre externe, A/B indépendance et gates avant évaluation ; E4 A seulement |
| gradcam / architecture / geometry | couche locale connue, activation spatiale, convention et interpolation compatibles ; aucun alignement présumé |
| rights / approbation | preuves actuelles par usage, release et destinataire, accès révoqué bloqué |
| checksums | cinq noms exacts, digests corrects, canal authentifié, aucune modification |

## 13. Tests futurs et critères techniques de preuve

**Aucun test exécuté dans cette session.** Ces IDs MC01–MC38 sont des scénarios de recette proposés, pas des décisions supplémentaires ni des fichiers créés. Priorité P0 sauf indications. Fixtures synthétiques sans patient, poids techniques `weights=None` seulement pour tests de structure, ne simulent pas une expérience réelle. Les tolérances numériques, temps et limites doivent être préspécifiés après examen dtype/device, sans les ajuster au test réservé. Preuve future : date, commit, environnement/lock, commande réelle, fixture autorisée, assertion, sortie pytest/log nettoyé, échec et correction ; revue des écarts.

| ID | Fichier cible futur | Cas / assertion attendue | Revue |
|---|---|---|---|
| MC01 | test_shapes.py | Dataset triplet et metadata 7 clés, dtype/shape conformes, dernier B variable | M1/M2 |
| MC02 | test_shapes.py | B=1 et B>1 → [B,K], pas de squeeze, logits finis | M2 |
| MC03 | test_shapes.py | labels float, one-hot, hors K ou class_order différent refusés, aucune CE avant audit réel | M1/M2 |
| MC04 | test_shapes.py | CNN profil fictif G05 : couches, shapes et 23 779 params si K=3 ; autre profil recalculé | M2 |
| MC05 | test_shapes.py | DenseNet121 standard : 1024 features, compte backbone, tête K et buffers BN | M2 |
| MC06 | test_shapes.py | E2 seuls paramètres tête gradients/optimiseur ; poids et BN buffers backbone invariants après pas synthétique | M2 |
| MC07 | test_shapes.py | après appel model.train, backbone BN restent eval ; val tout modèle eval | M2 |
| MC08 | test_shapes.py | logits et CE/softmax toy, stabilité logits extrêmes, somme scores, égalité départagée | M2 |
| MC09 | test_preprocessing.py | même PNG/JPEG commun admissible : contexte utile, pixels, tenseur et géométrie val/serve équivalents, shape/finitude | M1/M2/M3 |
| MC10 | test_preprocessing.py | DICOM fixtures autorisées si source : bits, signed, padding, photométrie, LUT, inversion unique | M1/M2 |
| MC11 | test_preprocessing.py | mauvais format, pixels/frames/octets/allocation hors profil, nonfini, alpha non permis → rejet sûr ; refus web distinct de Data | M1/M2/M3 |
| MC12 | test_preprocessing.py | ordre RGB, normalisation ImageNet illustrative et autre profil audité, pas double normalisation | M2 |
| MC13 | test_preprocessing.py | resize, letterbox impair, crop, orientation, matrices/inverses et coins connus | M2/M3 |
| MC14 | test_preprocessing.py | déterminisme val/test/serve, augmentation train isolée, affichage zoom indépendant | M1/M2/M3 |
| MC15 | test_pipeline.py | attestation/vue valide, hash et droit erronés, ACL refuse manifeste/originaux/caches/logs réservés | M1/M2 |
| MC16 | test_pipeline.py | tentative accès test_internal/external depuis train → refus effectif ; aucune fuite metadata | M1/évaluateur |
| MC17 | test_artifact.py | exactement 6 fichiers, hash invalide ou modifié/duplicata/nom traversal/symlink → rejet | M2/M3 |
| MC18 | test_artifact.py | config JSON malformé/NaN/clés dupliquées ou version incompatible, droits unknown/retrait → non ready | M2/M3 |
| MC19 | test_artifact.py | cross-file mismatch versions/class_order/K/preprocess/plan/poids → refus | M1/M2/M3 |
| MC20 | test_artifact.py | state_dict strict, buffer absent, mauvaise shape/dtype/nonfini, objet picklé non autorisé → arrêt sûr | M2/M3 |
| MC21 | test_artifact.py | loader sans réseau, map CPU, mode sûr, pas fallback unsafe, limites ressources | M2/M3 |
| MC22 | test_artifact.py | export/reload sur fixture, logits/scores parité dans tolérance justifiée, modèle eval | M2/M3 |
| MC23 | test_gradcam.py | classe cible valide et mauvais indice, activation/gradient même forme, carte finie bornée | M2 |
| MC24 | test_gradcam.py | tous poids gelés, gradients XAI actifs en eval, aucun effet de bord poids/BN/grads | M2 |
| MC25 | test_gradcam.py | carte constante/gradient absent/NaN/géométrie impossible → unavailable sans fausse carte | M2/M3 |
| MC26 | test_gradcam.py | géométrie, masque hors crop, padding exclu, même context/model/class ; mismatch refuse | M2/M3 |
| MC27 | test_pipeline.py | prédiction et XAI concurrentes isolées, hooks libérés, échec partiel explicite sans fuite | M2/M3 |
| MC28 | test_metrics.py | schéma not_evaluated/deferred/withheld sans valeurs, scoring prévu explicite, confusion cohérente, dénominateur nul, pas AUC inventée | M2/évaluateur |
| MC29 | test_pipeline.py | modèle retiré/absent non ready, aucun mock en livraison ; purge temporaires, logs nettoyés | M3/M2 |
| MC30 (P1) | test_metrics.py | calibration/abstention uniquement preuve val, threshold versionné, statut et scores corrects | M2/M3 |
| MC31 | test_metrics.py | brut vs temperature_softmax sur mêmes logits synthétiques ; T/ref null vs valides, unicité par méthode, mauvaise liaison rapport/config ou méthode déployée absente → rejet ; aucune métrique inventée | M2/évaluateur |
| MC32 | test_preprocessing.py | DICOM Data admissible mais web absent ; PNG/JPEG commun ; plafonds distincts et bornes avant allocation, refus asymétrique explicite sans conversion de contournement | M1/M2/M3 |
| MC33 | test_preprocessing.py | DecodeContext PNG/JPEG/DICOM discriminé : champs obligatoires/nullabilité, EXIF, alpha, signed/bits, UID, LUT/window/padding ; contradictions ou transformations déjà appliquées non supportées → refus | M1/M2/M3 |
| MC34 | test_artifact.py | deux commits identiques autorisés avec preuve de parité ; différents avec revue et preuve ; commit absent, diff non traçable, checkpoint différent ou parité absente → non ready | M2/M3 |
| MC35 | test_artifact.py | limited_demo avec val réelle attestée et tests finaux non évalués admise seulement si tous gates communs ; toy/mock, val absente, droit inconnu ou approbation absente → refus | M1/M2/M3 |
| MC36 | test_artifact.py | matrice promotion complète A/B/C : A sans E4/E5 refus, B sans E5 refus, C sans interne refus, C externe deferred + E4/E5 reportées et repli attesté admissible sous autres gates ; withheld/invalidated ne satisfont pas gate obligatoire | M1/M2/M3/évaluateur |
| MC37 | test_pipeline.py | passage limitée→complète par nouvelle version seulement, mêmes poids gelés si applicable ; refus modification en place, changement post-test non autorisé, niveau/droits public incohérents | M2/M3 |
| MC38 | test_metrics.py | P1 activée : rapport de calibration/abstention lié à méthode et split, T/seuil figés, comparaison brute/calibrée selon protocole, absence de test requis ou dénominateur nul signalés ; P0 sans P1 accepté | M2/évaluateur |

Les tests Data DC01–DC20 et ceux de G04 restent applicables, non remplacés par MC. Les tests de conformité des schémas de bundle sont regroupés dans test_artifact.py ; aucun module de validation supplémentaire imposé. Les tests des réponses HTTP, contrôles upload avancés et UI sont complétés lors contrat API/G13. Étape 10 vérifiera versions et environnement, étape 11 audit global, J1 reconfirmation. Pas de commandes d'installation ou de scripts exécutés ici.

### 13.1 Complément AV-API-01 — assertions futures associées aux tests existants

| Référence existante | Assertion supplémentaire, non exécutée |
|---|---|
| MC09/MC10/MC12–14/MC32–33 | Même passage partagé, rendu avant géométrie/standardisation ; PNG L/RGB 8 bits et dimensions canoniques, orientation EXIF/DICOM conforme, arrondi connu sur valeurs [0,1], mapping hors domaine non approuvé refusé, tenseur float32 identique à recette sans branche affichage ; aucun ajout au triplet Data. |
| MC11/MC29 | Octets PNG invalides, canaux/bit depth/dimensions divergents, bornes mémoire et réponse, fuite metadata, cleanup succès/erreur/annulation : refus sûr, pas de réponse 200 sans rendu valide. |
| MC23–27 | Même contexte et geometry ; CAM float32/masque bool et rendu alignés ; mismatch identité → 500 entier ; CAM_FAILED isolé → partiel seulement si prédiction et rendu valides ; capture protégée et cleanup. |
| MC18/MC19/MC22 | Compatibilité et traçabilité de la projection visuelle avec snapshot et code ; six artefacts inchangés ; aucune promotion automatique. |

## 14. Critères d'acceptation documentaire et revue M1/M2/M3

| ID | Critère de validation documentaire (proposition) | Relecteur(s) | Preuve opérationnelle ultérieure |
|---|---|---|---|
| IA-AC01 | Data V1.1 préservé : attestation, sept clés, accès et splits exacts | M1/M2 | MC01/03/15/16 + audit |
| IA-AC02 | NCHW float32 et cibles int64, B variable, logits exclusifs conditionnels | M1/M2 | MC02/03 |
| IA-AC03 | CNN trois blocs/GAP paramétrable sans figer canaux, DenseNet121 standard | M2 | MC04/05 |
| IA-AC04 | ImageNet nommé, provenance, gel et BN invariants E2, E3/G07 séparé | M2 | MC06/07/19 |
| IA-AC05 | Mapping non gelé, score ordonné, argmax et CE corrects, P1 non imposée | M1/M2/M3 | MC03/08/30/31/38 |
| IA-AC06 | Recette partagée, hash YAML vs snapshot distingués, audit réel avant gel | M1/M2/M3 | MC09–14/19/32/33 |
| IA-AC07 | Signatures unitaire et batch, types et contexte compatibles M3 | M2/M3 | MC02/22/27 |
| IA-AC08 | XAI gradients en eval, même image/modèle/classe, géométrie/masque et échec sûr | M2/M3 | MC23–27 |
| IA-AC09 | Six fichiers exacts, schémas complets, exemples clairement fictifs, aucune métrique inventée | M2/M3 | MC17–22/28/31/34–38 |
| IA-AC10 | Chargeur sûr et originaux autorisés, aucun unsafe fallback ou réseau | M2/M3 | MC17–22/29 |
| IA-AC11 | Traçabilité, plans A/B/C, gel avant évaluation, agrégats seulement | M1/M2/évaluateur | protocole G08, MC34–38 et audit |
| IA-AC12 | Erreurs typées, confidentialité, droits, readiness sans mock, pas diagnostic | M3/M2 | MC11/18/27/29/32–37 |
| IA-AC13 | Hyperparamètres, seuils et recette conditionnels ; aucune décision silencieuse | M1/M2/M3 | preuves G07/G08 et audits |
| IA-AC14 | Chemins canoniques et dépendances G09→G10→contrat API, pas de divergence Data | M2/M3 | revue et intégration future |
| IA-AC15 | Approbation explicite porteuse puis revue G04–G06 avant G07 | Tous | compte rendu documentaire distinct |

Pour M1 : confirmer forme, dtype, triplet, attestation, class_order, versions/empreintes, non-divulgation des tests et droits. Pour M2 : confirmer architectures, politiques BN, logits, gradients, partage preprocessing, schémas/chargeur et reproductibilité. Pour M3 : confirmer types du moteur, version et disponibilité, rendu géométrique, statut partiel, six artefacts, droits et sécurité. Statut actuel : **à relire et valider**, aucun accord individuel attesté. Un document validé ne garantit pas l'accès, la fiabilité des données, la capacité matériel, la précision clinique ni la réussite des tests.

**Complément IA-AC07/08/12 (AV-API-01)** : CanonicalDisplay obligatoire et borné, même repère que Geometry et CAM, projection visuelle distincte de la recette scientifique ; contrôles §13.1 avant mise en service. Revue M2/M3 et M1 pour frontières/droits ; aucune exécution.

## 15. Points ouverts, limites et revue post-validation

- Audit réel de labels et exclusivité D04, population et qualité, sources/indépendance et groupes patients, plan A/B/C, droits et quotas. Ne pas figer C0/C1/C2 numériques, ratios, sous-ensembles ou mapping avant preuve.
- Recette finale : décodage/codecs, orientation, polarité, gestion padding/LUT, profondeur, resize/crop/letterbox, stats de normalisation, géométrie et tolérances ; variantes représentables et équivalence à vérifier. Les choix de enums/structures ici sont proposés ; si un audit exige une opération non représentée, avenant de schéma avant usage, jamais comportement implicite. ImageNet n'est pas validation CXR.
- CNN profil exact et couche XAI, politique G07 de dégel détaillé/BN, batch/LR/optimiseur/scheduler/epochs/seed/AMP/early stopping, calibration/abstention, métrique primaire et protocole G08 restent à préciser après validation documentaire et audits réels. Couches de référence officielles DenseNet et formes sont des caractéristiques structurelles, pas résultats d'expérience.
- Compatibilité versions, CPU/GPU/driver, limites de fichiers, temps et mémoire, stockage 100 Go et coût 0 DH ; aucun benchmark ni quota testé. Versions publiques de documentation plus récentes que paire candidate possibles.
- La forme du transport HTTP, option Grad-CAM, encodage carte/masque, erreurs API, Pydantic/OpenAPI, statut readiness précis et UI restent au contrat API/G11–G13. G09/G10 devront préciser calcul et export sans ajouter septième fichier ni contrat concurrent.
- Revue post-validation **obligatoire** : comparer G04 §7 (Dataset et attestation), G05 §§5/7 (baseline, formes, loss), G06 §§7/9/13 (DenseNet, gel/BN, preprocessing) et leurs chemins avec le contrat validé. Dresser matrice conformité/écarts/preuves ; corriger uniquement les écarts ciblés avec approbation, ou avenant si décision/Data affectée. Ne pas anticiper aujourd'hui une conclusion de conformité. G07 commence seulement après revue approuvée et instruction explicite. Les autres guides et contrats ne sont pas modifiés.

## 16. Références officielles et portée de la vérification documentaire

Références locales de premier rang listées §1 ; les passages précis de G05/G06 sont conservés dans leurs guides. Pour les règles d'API PyTorch, références de la recherche documentaire V1.0 du 28/11/2026 conservées (extraits de pages officielles consultés lors de V1.0, pas de nouvelle consultation externe ni environnement testé lors de V1.1) :

| Référence officielle | URL directe | Portée |
|---|---|---|
| Torchvision DenseNet121 | https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.densenet121.html | enum IMAGENET1K_V1 et transforms officielles, détails à vérifier dans lock |
| Torchvision modèles et poids | https://docs.pytorch.org/vision/stable/models.html | poids, références modèle |
| PyTorch CrossEntropyLoss | https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html | logits, long index, dimensions |
| PyTorch Autograd mechanics | https://docs.pytorch.org/docs/stable/notes/autograd.html | requires_grad, modes de gradient, hooks |
| PyTorch inference_mode | https://docs.pytorch.org/docs/stable/generated/torch.autograd.grad_mode.inference_mode.html | distinction eval et contexte sans autograd |
| PyTorch torch.load | https://docs.pytorch.org/docs/stable/generated/torch.load.html | weights_only, map_location, provenance de confiance |
| PyTorch Serialization semantics | https://docs.pytorch.org/docs/stable/notes/serialization.html | état et limites de désérialisation |
| PyTorch Save and Load the Model | https://docs.pytorch.org/tutorials/beginner/basics/saveloadrun_tutorial.html | state_dict et load_state_dict |
| Grad-CAM, Selvaraju et al. | https://arxiv.org/abs/1610.02391 | référence scientifique déjà consignée dossier V3/index ; pas de nouvelle lecture intégrale revendiquée ici |
| DenseNet, Huang et al. | https://arxiv.org/abs/1608.06993 | référence déjà traitée G06 ; pas de nouvelle lecture intégrale revendiquée ici |

La recherche a retourné notamment des pages stable PyTorch 2.15 et torchvision 0.29 ; les résultats ne valident pas la paire candidate du projet ni l'installation. G06 a ses propres vérifications et limites de lecture. Revalider signatures, état et transforms sur la version réellement verrouillée à l'étape 10. Sources publiques servent à spécifier, pas à inventer résultats ni droits de données/poids.

## 17. Bilan S6.8 et prochaine action

- Historique : G06 V1.0 validé définitivement et finalisé sans changer le contenu pédagogique ; contrat IA V1.0 rédigé lors de S6.8 initiale. Organisation générale V1.0 désormais approuvée par la porteuse. V1.1 intègre les cinq précisions demandées, validation définitive encore attendue. Les schémas, choix de signature, tie-break, géométrie et erreurs sont des conventions proposées ; aucune nouvelle décision technique numérotée ou hyperparamètre définitif.
- Progression à cet instant : index 1/1 validé ; guides 6/15 rédigés et validés ; contrats 2/3 rédigés, 1/3 validé ; total 9/19 rédigés, 8/19 validés (42,1 %) ; préparation globale 5/11 (45,5 %, hors étape 0). Bloc Data 5/5 validé ; Medical AI : G05/G06 validés, contrat IA à valider, G07–G10 non commencés.
- Fichiers de cette révision : CONSERVER `docs/guides/G06_densenet121_transfer_learning.md` (finale déjà livrée), REMPLACER `docs/contracts/model_contract.md` par V1.1, REMPLACER `docs/management/STATUS.md` complet après comparaison Git, CONSERVER `docs/management/DECISIONS.md` inchangé et tous autres documents. Historique de la copie complète STATUS S6.8 conservé additivement ; aucune synchronisation automatique du dépôt.
- Vérifications documentaires : reprise intégrale de V1.0 et de STATUS S6.8, révision ciblée des cinq points, cohérence des schémas/exemples/liaisons et 38 scénarios futurs. Les références officielles de V1.0 sont conservées (pas de nouvelle vérification web revendiquée). Les changements de structure sont des conventions V1.1 proposées, non des paramètres scientifiques ratifiés. Aucun runtime de validation utilisé. Aucune installation, acquisition, implémentation, import PyTorch, instanciation de modèle, entraînement, inférence, test technique, mesure ou déploiement. Aucun Go opérationnel ni accord individuel M1/M3 attesté.
- Blocages maintenus : droits, audits Data, mapping/recette et plan, isolation réelle, ressources, compatibilité, revue équipe, Git non inspecté. Contrôle étape 10, audit étape 11, confirmation J1.

### Prompt suivant — uniquement après validation explicite du contrat IA

> Je valide définitivement `docs/contracts/model_contract.md` V1.1 sur le plan documentaire. Fournis sa version finale validée sans modifier les conventions approuvées, puis réalise uniquement la revue documentaire de conformité G04, G05 et G06 au contrat IA et au contrat Data V1.1. Consulte les 38 décisions, les étapes 01–05, l'index V1.1 et STATUS complet. Établis une matrice avec référence précise de chaque exigence, état conforme/écart/conditionnel et correction ciblée proposée. Si un écart affecte une décision ou un contrat validé, propose un avenant motivé avant toute modification. Ne recrée pas les guides conformes. Fournis le bilan de revue et les éventuelles versions corrigées à soumettre à validation, STATUS.md complet avec historique, DECISIONS.md inchangé sauf accord explicite. Attends mon approbation de la revue avant G07. Ne commence pas G07 ni aucune installation, acquisition, implémentation, exécution technique ou entraînement.


### Journal de validation finale — 28 novembre 2026

La porteuse valide définitivement le contrat IA V1.1 sur le plan documentaire. Les conventions, schémas, exemples, exigences et scénarios de tests sont conservés sans changement de fond. Les mentions de proposition et de validation attendue dans les bilans et prompts historiques se rapportent à la rédaction initiale ; cette validation prévaut. Les 38 décisions, le contrat Data V1.1, les six fichiers de livraison et les chemins restent inchangés. Aucun accord individuel M1/M3 ni Go opérationnel attesté. La revue G04–G06 est autorisée ; G07 demeure interdit avant approbation de cette revue et instruction explicite. Contrôle étape 10, audit 11, reconfirmation J1.

## Journal S6.13 — intégration documentaire AV-API-01 (V1.2)

Approbation explicite de l’avenant par la porteuse reçue. Révision limitée aux §§7.1, 7.1.2, 7.4, 13.1 et complément 14, en-tête et journal. Contrat Data V1.1, 38 décisions, signatures, Geometry, PredictionResult, GradCAMResult, IAError, six artefacts et schéma artefact 1.1, plans A/B/C et contraintes 0 DH/100 Go inchangés. Rédaction finale conjointe validée avec API V1.2 et G10 V1.1. G11 non commencé ; aucun test technique.

## Validation finale conjointe S6.13 — 28 novembre 2026

La porteuse valide explicitement IA V1.2, API V1.2, G10 V1.1, AV-API-01 et la matrice ciblée. S6.13 est clôturée documentairement ; S6.14 autorisée. Les bilans et prompts antérieurs sont historiques. Aucune modification de fond, accord individuel supplémentaire ni preuve opérationnelle.

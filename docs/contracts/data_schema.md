# Contrat Data — PneumoVision AI

**Version documentaire : V1.1 — finale validée explicitement sur le plan documentaire**  
**Date :** 27 novembre 2026 · S6.3 · `docs/contracts/data_schema.md`  
**Producteur :** M1 Medical Data Engineering ; **consommateur :** M2 Medical AI Engineering ; **revue sécurité :** M3.  
**Portée :** spécification documentaire, pas de schéma exécuté, de données acquises, de modèle entraîné ou de résultat mesuré. Prototype de recherche non clinique.

**Historique :** V1.0 : organisation générale approuvée ; V1.1 : six corrections demandées le 27/11/2026, validation documentaire définitive reçue de la porteuse du projet. Aucun changement aux 38 décisions.

## 1. Référentiel et portée normative

Références : conception 01 V1.1 §6–7 et §10–12 ; architecture 02 V1.1 §3, §8.1 ; catalogue 03 V1.1 §2.1–2.4, §3–5 ; solutions 04 V1.1 (Parquet, SHA-256, profils et interface Data) ; structure 05 V1.1 §2, §4 et §6.1 ; index 06 V1.1 §4.1 ; G01/G02 V1.0 validés ; instructions, prompts, roadmap, dossier V3 pp.4–5, 7, 9–10 ; registres canoniques `docs/management/`. Les références 02–05 consultées proviennent de la bibliothèque, les autres des copies disponibles ; Git réel non inspecté. Les choix plus récents approuvés priment sur V3 historique.

D01–D10, A02-01–07, P3-1–6, T04-01–08 et S05-01–07 (38 décisions) sont conservés. A02-05/07, P3-2/4/5/6, T04-03/04/05 et S05-01/03/07 sont particulièrement concernés. Les noms, types, enums et politiques de validation ci-dessous sont des **conventions contractuelles approuvées documentairement par la porteuse**, sans nouvelle décision technique numérotée. Ils servent de référence documentaire ; toute modification ultérieure doit être versionnée et revue. Aucune classe numérique, correspondance intersource, proportion de split, seuil de qualité/similarité ni recette de pixels n'est figée ici.

**Convention :** DOIT = invariant documentaire approuvé ; PEUT = option ; CONDITIONNEL = valeur dépendant d'une preuve. Les champs physiques des tables sont spécifiés ci-dessous ; nullable ne signifie pas facultatif dans le schéma. Aucun champ supplémentaire silencieux. Tous les exemples sont fictifs.

## 2. Architecture, chemins et responsabilités

| Objet | Chemin canonique | Responsable / consommation |
|---|---|---|
| Originaux | `data/bronze/{rsna,chexpert,vindr_cxr,padchest}/<source_release>/` | M1, accès selon droits ; externe réservé |
| Archives nécessaires / transit | `data/bronze/archives/`, `data/tmp/` | M1, pic compté dans Bronze pour acquisition |
| Inventaire Bronze | `data/metadata/bronze_inventory.parquet` | M1, M2 uniquement périmètre autorisé |
| Registre droits | `data/metadata/access_register.parquet` | M1, revue M2/M3, preuve privée |
| Budget et audits | `data/metadata/storage_budget.csv`, `data/metadata/audits/` | M1, agrégats autorisés pour équipe |
| Silver | `data/silver/manifests/<revision>/manifest.parquet` | M1, M2 seulement développement autorisé |
| Gold interne | `data/gold/<dataset_release_id>/manifest.parquet` | M1 → M2, vues autorisées selon split |
| Gold externe | `data/gold/<dataset_release_id>/external_manifest.parquet` | évaluateur habilité uniquement |
| Métadonnées release | `data/gold/<dataset_release_id>/release.json`, `checksums.sha256` | M1/M2, accès contrôlé |
| Cache | `data/cache/` | borné, privé, séparé par périmètre d'accès |
| Configurations | `configs/data.yaml`, `configs/labels.yaml`, `configs/preprocess.yaml`, `configs/evaluation.yaml` | M1/M2, sans données privées |
| Dataset Card | `docs/dataset_card.md` | M1, synthèse diffusable après revue |

`DATA_ROOT` désigne la racine privée correspondant à `data/` (pas le dépôt entier). Les chemins internes partent de cette racine, par exemple `bronze/rsna/example_release/img_001.dcm`. Le contexte de résolution est configuré localement, non stocké dans Parquet. Les zones Silver/Gold sont logiques : aucun pixel ni copie physique systématique. Un fichier original immuable peut être référencé par plusieurs lignes de versions successives, sans nouvelle copie. M3 ne reçoit ni manifestes privés, ni Bronze/Gold, seulement agrégats/exemples explicitement autorisés. Aucun backend ne lit Gold/Bronze.

Flux : droit vérifié → original Bronze → inventaire → décodage/QA et annotations Silver → audit du mapping et groupement → Gold figé → Dataset lecture paresseuse. Le registre et les inventaires globaux ne sont pas accessibles au compte entraînement s'ils exposent le test réservé. Des vues autorisées ou permissions effectives sont nécessaires, sans dupliquer les images. Les mêmes chemins logiques peuvent correspondre à des montages privés distincts ; un nom de dossier ne constitue pas une protection.

## 3. Conventions de types et réconciliation des noms

Types logiques Arrow/Parquet : `string` UTF-8 ; `int32`, `int64` signés ; `float64` fini ; `bool` ; `timestamp[us, UTC]` ; `list<T>` ; `struct<...>`. Enums stockés en string, vérifiés par liste fermée (pas d'encodage de dictionnaire imposé). Toutes les colonnes listées existent ; N = non nullable, O = nullable. Listes non nulles sauf mention : éléments non nuls, liste vide = absence constatée d'éléments, null = inconnu/non disponible/non autorisé. Pas de NaN comme substitut de null. Les structs ont les contraintes internes indiquées. Ordre des colonnes = ordre des tableaux et extensions ci-dessous ; ordre des lignes sans signification scientifique. PyArrow est le référentiel de types, Pandas ne doit pas transformer des entiers nullables en floats silencieusement. Compression Parquet à choisir/tester à l'étape 10 ; jamais de pixels binaires. Champs inconnus ou incompatibles : rejet de la release, pas de cast implicite.

| Ancienne variante (sources) | Nom canonique | Règle de migration |
|---|---|---|
| `image_uri_private` (03), URI/image_path (02/V3) | `image_path` | chemin relatif POSIX privé, pas de vraie URL ; rejeter chemins non résolubles |
| `checksum`, `checksum_sha256` (V3/02) | `source_sha256` | hash SHA-256 des octets originaux ; vérifier algorithme, recalculer si autorisé ; ne pas renommer un hash d'autre nature |
| `patient_id` (V3) | `patient_group_id` | pseudonymiser/qualifier le groupe ; jamais copier un identifiant brut ; null si non établi |
| `original_label` (V3/02) | `original_labels` | liste de structs, conserver la multiplicité, le code brut et la provenance ; pas de concaténation destructrice |
| `dimensions` (V3) | `height`, `width` | entiers, respectivement lignes et colonnes d'origine ; pas une colonne supplémentaire |
| `boxes_uri` (03) / `boxes` (02) | `boxes` | liste structurée en coordonnées originales ; importer seulement si droits et référentiel établis ; sinon null ; conserver fichier source dans Bronze |
| `harmonized_label_candidate` / `harmonized_label` | les deux, rôles distincts | candidat textuel non opérationnel vs indice entier confirmé ; pas des synonymes ; ne jamais convertir automatiquement |
| `unknown`, `non_comparable` (03), cinq statuts (02) | `label_status` étendu §6 | conserver distinction et exclure de Gold utilisable ; pas de conversion en négatif |
| `patient_grouping_confidence` (03) | même nom | documenter qualité du groupement, ne pas confondre avec confiance du modèle |

Migration future : inventaire des champs historiques, copie de travail privée, conversion explicite, vérification types/valeurs/relations/hash, comparaison des effectifs et des exclusions, nouvelle révision et rapport. Si deux variantes coexistent et divergent, bloquer et demander arbitrage ; ne pas choisir par ordre de colonnes. Aucun fichier source écrasé.

## 4. Bronze : schéma `bronze_inventory.parquet`

Grain : une ligne par occurrence logique d’image originale acquise autorisée (source, release et objet) (y compris une image ultérieurement rejetée). Les archives, CSV/annotations et preuves non-images restent fichiers Bronze ou audits privés ; leur provenance/hash est référencée par les annotations, preuves et inventaire de lots d'audit, pas par de fausses lignes image. Une image multiframe non admissible reste une ligne auditée, non une ligne par frame. Les occurrences intersources sont conservées séparément, même lorsqu’un objet physique unique est légalement partagé (§7). La table n'est pas un inventaire prévisionnel : un fichier non obtenu ne reçoit jamais un hash ou une taille fictive.

| Champ | Type | Null ? | Définition / contrainte |
|---|---|---|---|
| `image_id` | string | N | identifiant opaque stable, unique dans l'inventaire, non nominatif |
| `source` | string | N | `rsna`, `chexpert`, `vindr_cxr`, `padchest` ; autre source uniquement après décision approuvée |
| `source_release` | string | N | version officielle ou identifiant de snapshot documenté, non vide |
| `source_image_id` | string | O | identifiant source seulement si autorisé, sinon null ; pas de PHI |
| `study_id` | string | O | identifiant d'étude pseudonymisé si autorisé, non global par défaut |
| `image_path` | string | N | chemin relatif privé ; partage entre occurrences seulement selon §7 |
| `source_sha256` | string | N | 64 hex minuscules, SHA-256 des octets originaux |
| `file_size_bytes` | int64 | N | >0 ; correspond au fichier ; tout fichier vide est refusé et consigné dans audit de lot |
| `source_format` | string | N | `dicom`, `png`, `jpeg`, `unknown` ; identification réelle, pas extension seule |
| `source_partition` | string | O | partition officielle originale telle que documentée, jamais équivalente automatiquement à split projet |
| `source_ref` | string | N | référence de provenance vers fiche/lot officiel, non sensible, sans jeton |
| `acquired_at` | timestamp[us, UTC] | N | date de réception réelle |
| `license_ref` | string | N | référence versionnée de licence/DUA, preuve privée |
| `usage_policy` | struct UsagePolicy | N | droits au moment de la revue, §5 ; ne remplace pas contrôle d'accès actuel |
| `access_ref` | string | N | référence à autorisation d'acquisition dans registre §5 |

Identifiants : `image_id` attribué une fois par M1 dans un namespace source/release, stable via registre privé ; génération opaque ou pseudonymisation déterministe protégée, jamais hash non salé d'un identifiant patient. Méthode et version consignées dans audit. Une réimportation du même objet conserve son ID ; autre représentation ou release peut recevoir un autre ID, à rapprocher via filiation/hash. Aucun ID réutilisé pour un autre contenu. Un hash identique ne prouve pas même patient. Si plusieurs objets acquis ont exactement les mêmes octets, ne pas garder une seconde copie lorsque droits/rétention permettent : retenir un original physique et conserver chaque occurrence logique ainsi que sa provenance dans le manifeste et l’audit privé ; ne pas fusionner les droits ou labels sans vérification. En cas de politiques incompatibles, isoler et arrêter plutôt que partager un chemin à travers des droits différents. Dans une vue inventaire, `image_id` unique ; un même `image_path` peut référencer plusieurs occurrences exactes uniquement avec même hash, taille et domaine de droits compatible. Chaque occurrence conserve ses propres identifiants et droits.

## 5. Droits, provenance et registre auxiliaire

`UsagePolicy` : struct de chaînes non nulles, enum `allowed`, `denied`, `unknown`, `not_applicable`. G02 emploie aussi `forbidden` : migration explicite vers `denied`. `not_applicable` n’autorise aucune action. Chaque usage est évalué séparément, par source/release, membre, environnement, objet et destination ; `allowed` requiert une preuve applicable et toutes les conditions remplies. `unknown` bloque l’action concernée, notamment toute diffusion. Aucun droit n’est déduit d’un autre.

| Champ (string N) | Périmètre |
|---|---|
| `local_research` | recherche locale non clinique |
| `acquisition` | obtenir/extracter les objets autorisés |
| `retention` | conserver, sauvegarder, durée et suppression |
| `training` | apprentissage et ajustement sur développement uniquement |
| `evaluation` | évaluation selon protocole et partition autorisés |
| `internal_share` | partage interne avec chaque destinataire habilité |
| `cloud_transfer` | transfert vers service/région identifiés |
| `cloud_storage` | conservation distante et rétention fournisseur |
| `cloud_processing` | calcul dans environnement distant approuvé |
| `derived_data` | prétraitement, manifestes, conversions et autres dérivés |
| `code_publication` | publication du code, sans secrets ni données |
| `metrics_publication` | publication des métriques et agrégats autorisés |
| `weights_publication` | publication des poids et checkpoints |
| `example_publication` | publication des exemples, images et démonstrations autorisés |

### 5.1 Registre `data/metadata/access_register.parquet`

Une ligne par revue d’un membre, source/release et périmètre précis ; append-only, même clé de périmètre pour les révisions successives. Toutes les colonnes sont obligatoires dans le schéma, N/O comme §3.

| Champ | Type | Null ? | Règle |
|---|---|---|---|
| `access_ref` | string | N | identifiant unique de revue |
| `source`, `source_release` | string chacun | N | conventions Bronze |
| `member_ref` | string | N | rôle/identifiant interne non nominatif |
| `environment_ref` | string | N | environnement et destination, périmètre précis |
| `access_status` | string | N | administratif : `not_requested`, `requested`, `approved`, `denied`, `revoked`, `expired` |
| `access_verification_status` | string | N | technique : `not_verified`, `verified`, `failed` ; indépendant du précédent |
| `access_verified_at` | timestamp[us, UTC] | O | date du contrôle effectif, obligatoire si verified/failed, null si not_verified |
| `access_verification_ref` | string | O | preuve privée du contrôle effectif, obligatoire si verified/failed, null si not_verified |
| `license_ref` | string | O | obligatoire si approved |
| `usage_policy` | struct UsagePolicy | N | tous usages présents ; unknown par défaut |
| `usage_evidence` | list<UsageEvidence> | N | une entrée par usage, même ordre que UsagePolicy ; justification et conditions |
| `official_url` | string | N | page officielle publique sans token |
| `proof_ref` | string | O | preuve administrative privée, obligatoire si approved |
| `reviewed_at` | timestamp[us, UTC] | N | date de revue documentaire/administrative |
| `expires_at` | timestamp[us, UTC] | O | échéance applicable ; null ne garantit pas validité perpétuelle |
| `supersedes_access_ref` | string | O | revue précédente du même périmètre, sans cycle |

`UsageEvidence` : `usage:string N` (clé de UsagePolicy), `evidence_ref:string O` (obligatoire pour allowed/denied), `conditions:string N` (résumé non sensible des clauses, destinataires, attribution, rétention, limites, obligations de code associé si applicables), `conditions_status:string N` parmi `satisfied`, `pending`, `failed`, `not_applicable`. Pour allowed, preuve et satisfied obligatoires ; sinon action bloquée. Aucun secret ni texte de DUA signé dans le registre. Les preuves détaillées restent privées.

### 5.2 Gates par action

Une demande approuvée administrativement ne démontre pas l'accès aux fichiers. Vérification effective = contrôle authentifié autorisé du périmètre exact (compte habilité, fichiers/listes accessibles, environnement), horodaté et référencé ; page publique HTTP 200 insuffisante. Aucune acquisition nécessaire pour constater une liste accessible. `approved + not_verified` reste conditionnel ; `verified + denied/revoked/expired` ne donne aucun droit. Recontrôler accès et conditions avant chaque action, changement de périmètre, expiration ou révocation ; ne pas réutiliser une preuve périmée. Si une action locale sur un original conservé légalement ne nécessite plus l'accès fournisseur, vérifier le périmètre local et la preuve applicable distinctement, sans prétendre que le compte fournisseur est toujours actif.

- Acquisition : approved + verified + acquisition + retention + local_research, sécurité, budget et validation ; entraînement : training et droits de lecture/conservation/dérivés applicables ; évaluation : evaluation et gate de gel ; partage : internal_share et habilitation individuelle du destinataire.
- Cloud : cloud_transfer, cloud_storage, cloud_processing et autres usages concernés, destination exacte autorisée, sans partage de compte ; aucun transfert si doute.
- Publication : contrôler séparément code, métriques, poids, exemples et obligations d'attribution/DUA ; combiner les restrictions de toutes les sources et annotations contributrices, du test pour ses résultats, et des poids préentraînés pour le bundle. Une permission de code n'autorise pas les pixels ; une obligation de publier le code associé n'autorise pas les poids. Revue M1/M2/M3 avant diffusion, aucun exemple privé.

La politique effective est l'intersection des droits applicables à l'action et à ses dépendances, sans promotion de unknown ni compensation d'un denied. Le snapshot Bronze/Silver/Gold ne remplace pas la revue actuelle. En cas de révocation, suspendre, isoler, appliquer les obligations de rétention/suppression et analyser les dérivés selon leurs conditions ; audit privé sans réécrire une release gelée. Pour chaque lot : provenance, version, liste autorisée, tailles, hashes fournisseur si disponibles, preuve, erreurs et responsable. SHA-256 ne prouve pas authenticité ou anonymisation. Aucun accès effectif n'est attesté à ce jour.

Migration V1.0 : `access_status=not_verified` ne devient pas approved ; retrouver l'état administratif prouvé, sinon `not_requested` seulement si absence de demande attestée, à défaut revue bloquée jusqu'à clarification. `access_verification_status=not_verified` sans preuve. Les nouveaux usages restent unknown sans clause applicable ; `local_research` ne se propage pas automatiquement. Nouvelle version de registre, historique préservé.

## 6. Silver : schéma de `manifest.parquet` par révision

Silver contient toutes les colonnes Bronze (types et contraintes identiques, snapshot immuable) **puis** les colonnes suivantes dans cet ordre. Grain : une ligne par `image_id` audité, jointure 1:1 avec inventaire Bronze. Les images en attente/rejetées restent traçables. Pas de réécriture des originaux. Un changement de recette/annotation crée une nouvelle révision Silver.

| Champ | Type | Null ? | Règle |
|---|---|---|---|
| `silver_revision` | string | N | identifiant de révision identique dans le manifeste |
| `patient_group_id` | string | O | pseudonyme de groupe patient établi ; null si inconnu |
| `patient_grouping_confidence` | string | N | `verified_patient`, `study_only`, `image_only`, `unknown` ; ne pas déclarer patient confirmé par étude/image seule |
| `projection` | string | N | `AP`, `PA`, `other`, `unknown` ; origine auditée |
| `age_status` | string | N | `adult`, `non_adult`, `unknown` ; sans date de naissance ni âge nominatif |
| `height` | int32 | O | H original >0 si décodable/établi |
| `width` | int32 | O | W original >0 si décodable/établi |
| `samples_per_pixel` | int32 | O | >0 ; vérifié pour mode supporté |
| `number_of_frames` | int32 | O | >0 ; MVP mono-frame, 1 pour PNG/JPEG décodé admissible |
| `bits_allocated` | int32 | O | valeur DICOM vérifiée ; pour autres formats null si non applicable |
| `bits_stored` | int32 | O | 1 ≤ valeur ≤ bits_allocated pour DICOM entier |
| `pixel_representation` | int32 | O | DICOM 0 non signé / 1 signé, sinon null |
| `photometric_interpretation` | string | O | valeur source DICOM (ex. MONOCHROME1/2) ; null pour non applicable |
| `transfer_syntax_uid` | string | O | UID de syntaxe DICOM, pas UID d'instance patient ; null hors DICOM |
| `decoded_dtype` | string | O | dtype du tableau avant transformations, documenté (ex. uint16) |
| `pixel_hash` | string | O | SHA-256 sur représentation canonique décodée §7 ; pas exigé si interdit/non décodable |
| `duplicate_cluster_id` | string | O | groupe de doublons confirmés, audit §7 ; null si aucun groupe établi |
| `quality_status` | string | N | `pending`, `pass`, `fail`, `review` |
| `original_labels` | list<OriginalLabel> | O | null si annotations non disponibles/non autorisées ; [] si absence constatée, jamais interprété normal |
| `label_provenance` | list<LabelProvenance> | O | sources d'annotations, null si inconnu/non permis |
| `harmonized_label_candidate` | string | O | symbole candidat non opérationnel, pas d'indice numérique imposé |
| `harmonized_label` | int32 | O | indice dans mapping approuvé ; null avant audit et si non confirmé |
| `label_status` | string | N | `confirmed`, `uncertain`, `conflict`, `excluded`, `pending`, `unknown`, `non_comparable` |
| `mapping_version` | string | O | version candidate ou validée selon preuve de mapping ; obligatoire si candidat ou label présent |
| `boxes` | list<Box> | O | facultatif, géométrie §6.3 |
| `exclusion_reason` | list<string> | N | [] si aucune exclusion identifiée ; codes contrôlés ci-dessous |

`patient_grouping_confidence=verified_patient` exige `patient_group_id` non nul et preuve de la méthode ; pour les autres valeurs, `patient_group_id=null`, le groupement de repli repose sur `study_id` ou `image_id` sans le prétendre patient. Ne pas déduire patient de la projection ou de l'aspect. Les métadonnées de justification QA et lecture (version décodeur, attributs spécifiques, transformations candidates, audit projection/âge) sont dans les audits privés liés à `silver_revision` et `image_id`, pas dans une seconde table canonique d'images.

### 6.1 Structs d'annotations

`OriginalLabel` : `annotation_ref:string N` (clé de provenance), `name:string N` (libellé original), `raw_value:string O` (valeur textuelle d'origine sans perte sémantique ; null pour absence de cellule, chaîne vide préservée si c'est le token original), `state:string N` parmi `positive`, `negative`, `uncertain`, `not_mentioned`, `categorical`, `unknown`, `reader_ref:string O` (pseudonyme autorisé), `box_index:int32 O` (index 0-based vers `boxes`). Préserver plusieurs annotations, lecteurs et cooccurrences ; état interprété selon la documentation source, sans mapping radiologique implicite. L'absence de ligne ne devient pas une ligne négative.

`LabelProvenance` : `annotation_ref:string N` unique dans la liste, `source:string N`, `source_release:string N`, `access_ref:string N` (revue applicable aux annotations), `annotation_path:string O` (chemin relatif privé si fichier local autorisé), `annotation_sha256:string O` (obligatoire si fichier local référencé), `annotation_release:string N`, `annotation_locator:string O` (ligne/index/clé non sensible), `method:string N` parmi `radiologist`, `consensus`, `report_derived`, `challenge`, `other`, `unknown`, `license_ref:string N`, `source_ref:string N`. Toute annotation doit référencer une provenance existante ; droits d'annotation vérifiés indépendamment des pixels. Si la provenance n'est pas admissible, pas de label confirmé. Conserver le fichier d'origine autorisé en Bronze, pas un rapport clinique textuel dans le manifeste. Une annotation multi-ligne se représente par plusieurs structs, pas plusieurs lignes image.

### 6.2 États et règles de mapping

| État | Signification | Label confirmé / Gold utilisable |
|---|---|---|
| pending | audit non fait | null / non |
| unknown | preuve ou annotation manquante | null / non |
| uncertain | incertitude explicitée | null / non |
| conflict | annotations discordantes | null / non |
| non_comparable | définition non compatible | null / non |
| excluded | écart documenté de la tâche | null / non |
| confirmed | audit et mapping exclusif approuvés | entier / possible si autres gates OK |

Le mapping définit plus tard les trois catégories provisoires : absence d'anomalie annotée, opacité pulmonaire cible, autres anomalies annotées. Aucun ordre final 0/1/2 ici. `configs/labels.yaml` contiendra version, source/release, règles de correspondance, cooccurrences, incertitudes, exceptions, ordre des classes, preuves et état d'approbation. Les labels RSNA et CheXpert/VinDr ne sont pas présumés équivalents ; CheXpert 1/0/-1/vide garde ses états distincts ; RSNA « No Lung Opacity / Not Normal » n'exclut pas toutes les opacités ; VinDr consensus officiel seul pour externe. `No Finding` exige audit des autres observations. Toute incompatibilité D04 demande arbitrage et approbation, pas conversion silencieuse. `harmonized_label_candidate` peut rester non nul après confirmation pour provenance, mais ne sera jamais lu comme cible ; il peut aussi rester null si aucun candidat n'était nécessaire.

Codes `exclusion_reason` proposés : `rights_not_established`, `format_unsupported`, `decode_error`, `invalid_dimensions`, `multiframe_unsupported`, `projection_ineligible`, `age_ineligible`, `age_unknown`, `quality_failure`, `label_missing`, `label_uncertain`, `label_conflict`, `label_non_comparable`, `mapping_pending`, `duplicate_unresolved`, `duplicate_redundant`, `grouping_unresolved`, `source_partition_ineligible`, `budget_selection`, `other_documented`. Liste unique triée ; `other_documented` requiert audit explicite. Une sélection budgétaire est une exclusion de protocole, pas un défaut médical. Les motifs peuvent se cumuler. Les critères d'âge inconnu, QC et sélection sont à approuver après audit ; par défaut prudent, cas non prouvé admissible reste hors entraînement. Un label confirmé peut coexister avec une exclusion non sémantique (ex. qualité), sans être utilisé.

### 6.3 Boîtes facultatives

`Box` : `x_min`, `y_min`, `x_max`, `y_max` float64 N ; `annotation_ref:string N` ; `label_name:string N`. Convention proposée : pixels de l'image originale, origine coin haut gauche, x colonne, y ligne, limites demi-ouvertes [min,max), 0 ≤ xmin < xmax ≤ W, 0 ≤ ymin < ymax ≤ H. Convertir format source (x,y,w,h ou bornes inclusives) uniquement après lecture de sa définition, conserver source brute et règle de conversion dans audit. `box_index` doit exister et correspondre à la provenance/label. Null si indisponible/interdit ; [] si absence de boîte explicitement constatée. Ne jamais inventer une boîte négative ni utiliser les boîtes comme preuve de localisation Grad-CAM. Pas de tâche de détection P0.

## 7. Intégrité, chemins, identifiants et doublons

`image_path` et `annotation_path` : UTF-8, séparateur `/`, chemin relatif à DATA_ROOT, sans segment vide, `.`, `..`, antislash, drive Windows, URI, préfixe absolu, NUL ou contrôle ; uniquement sous racine autorisée. Refuser liens symboliques/reparse points ou vérifier cible réelle et périmètre après résolution, y compris casse Windows et collisions de normalisation. Aucune lecture avant autorisation. Validation future : existence, fichier régulier, taille et SHA-256 ; accès en lecture seule. Hash fournisseur comparé si disponible ; ne pas confondre hash local avec signature de confiance.

`pixel_hash` : proposition de calcul versionné sur pixels décodés avant augmentation/resize/normalisation, avec en-tête déterministe forme, dtype et ordre C, octets little-endian pour types multioctets, version de recette dans audit de révision. Ne pas comparer hashes de recettes incompatibles. Aucun hash perceptuel obligatoire ; similarité candidate peut être auditée sélectivement (T04-04), ne prouve ni identité patient ni équivalence clinique. Comparer exact bytes, pixels comparables et filiation source ; revue des proches, conserver preuves et décisions sans exposer les images. Un cluster de doublons confirmé est affecté à un seul split ou exclu ; si externe impliqué, préserver le test réservé et retirer les candidats internes avant gel sans divulguer la correspondance. Si conflit non résolu, exclure les cas concernés, sans arbitrer sur les labels réservés.

### 7.1 Déduplication intersource sans perte

1. M1 conserve une ligne Bronze et Silver par occurrence logique source/release, avec `image_id`, `source_image_id`, `study_id`, `source_ref`, droits, annotations et provenance propres. Même hash exact ne fusionne ni patients ni labels. `duplicate_cluster_id` identifie le rapprochement confirmé, distinct du patient.
2. Octets identiques : une seule copie physique seulement si toutes les conditions de rétention, d'accès et de traçabilité sont compatibles, et si aucun domaine test/développement n'est franchi. Les chemins partagés doivent avoir mêmes taille/hash ; sinon conserver originaux distincts si permis et sous budget, ou exclure un lot avant acquisition. Des pixels similaires ou identiques mais des octets différents ne permettent pas de supprimer l'original d'une représentation. Pas de conversion destructive.
3. L'audit privé dans `data/metadata/audits/` conserve, pour chaque cluster : ID, liste des occurrences et sources/releases, hashes, méthode/version, preuves, caractère exact/pixel/proche, décision confirmée ou suspecte, provenance et droits applicables, représentant choisi ou aucun, motifs, relecteur/date. Les annotations restent liées aux occurrences d'origine, avec références de provenance distinctes. Si une annotation d'une autre occurrence est utilisée pour la cible, sa provenance et son access_ref sont explicitement ajoutés à la liste de provenance du représentant, seulement si les droits le permettent et le mapping audité l'autorise ; les autres lignes restent intactes. Aucun vote automatique ni fusion implicite.
4. Gold : au plus un représentant utilisable par cluster confirmé dans l'ensemble de la release, autres occurrences `excluded` avec `duplicate_redundant` ou motif de conflit. Les droits du représentant et de chaque annotation effectivement utilisée sont vérifiés conjointement ; une restriction ne disparaît pas par changement de chemin. Si un cluster touche un test réservé, aucune occurrence de développement utilisable ; les détails de rapprochement sont exclusivement dans l'audit réservé. Les vues train/val ne contiennent aucun ID de cluster réservé ni annotation provenant du test. Une impossibilité juridique de conserver une annotation est documentée par référence minimale autorisée, sans conserver de contenu interdit.
5. Les rapprochements suspects ne sont pas assimilés à des doublons confirmés : revue autorisée, exclusion prudente si irrésolus, aucun seuil arbitraire. Les groupes transitifs combinent patients/études/doublons ; aucun partage intersplit. Le budget compte les objets physiques uniques et les copies juridiquement nécessaires, pas les occurrences logiques.

## 8. Gold : schémas interne et externe, release et gel

Les deux manifestes Gold partagent **exactement** le schéma Silver complet, puis les champs ci-dessous (même ordre). Ils ne copient pas les images. Chaque ligne provient d'une révision Silver autorisée ; une seule ligne par image dans la release. Le manifeste interne inclut les exclusions internes documentées ; l'externe, si présent, inclut les exclusions de sa sélection officielle dans son périmètre contrôlé. Ne jamais faire apparaître les lignes externes dans le fichier interne, y compris `excluded`.

| Champ | Type | Null ? | Contrainte |
|---|---|---|---|
| `dataset_release_id` | string | N | identique à répertoire/release.json |
| `split` | string | N | `train`, `val`, `test_internal`, `test_external`, `excluded` |
| `split_version` | string | N | version du protocole et allocation |
| `preprocess_version` | string | N | version recette ; candidate si release non opérationnelle, jamais recette absente |
| `external_test_locked` | bool | N | true pour toutes lignes de l'externe figé, y compris exclues ; false pour interne |

Règles Gold opérationnel : `train/val/test_internal/test_external` exigent `quality_status=pass`, `label_status=confirmed`, label non nul dans ordre approuvé, mapping_version validée et identique à release, dimensions H/W >0, projection AP/PA, population admissible selon protocole approuvé, droits actuels et `exclusion_reason=[]`. `excluded` exige au moins un motif ; ne jamais charger dans Dataset. La version du mapping est obligatoire pour lignes utilisables ; exclusions peuvent avoir null (le contexte de release reste versionné). Les champs de versions Gold désignent un seul protocole cohérent par release, pas des recettes différentes selon l'usage caché. Une release candidate peut être préparée en documentation/fixtures, mais ne peut être sélectionnée pour entraînement sans gates. Pas de release réelle avant audit.

### 8.1 Partitions et groupes

- Plan A : RSNA + complément compatible approuvé (CheXpert candidat), externe indépendant réservé (VinDr de préférence) ; plan B : RSNA seul + externe admissible ; plan C : RSNA seul + test interne, externe différé. Si RSNA non admissible, arrêt expérimental, uniquement fixtures synthétiques de test technique. Pas de plan opérationnel Go aujourd'hui.
- VinDr **entier** hors développement, même ses 15 000 images train officielles ; seul test officiel consensus (jusqu'à 3 000 avant filtres) candidat externe. PadChest alternatif uniquement conditionnel, jamais complément et externe simultanément. NIH non indépendant de RSNA. Respecter les partitions officielles lorsqu'imposées ; labels compétition non accessibles = non utilisables. Filiation de dérivés contrôlée.
- Groupement avant split : même patient connu dans une source, même étude si patient inconnu, mêmes doublons confirmés et filiations connues sont des contraintes indivisibles. Les groupes patients sont namespace source ou groupe intersource prouvé, jamais égalité naïve d'ID source. Regrouper transitivement les contraintes (composantes connexes). Vérifier intersections vides de groupes et doublons entre train, val, test interne/externe. Si patient inconnu, documenter couverture et limites ; repli étude/image ne prouve pas indépendance patient, peut interdire revendication rigoureuse. Pas de split aléatoire image par défaut.
- Stratégie candidate : partition groupée et stratification approximative par classe/source, seed de référence 42 (V3), proportions et tolérances à approuver après audit des effectifs. Aucun ratio imposé ; si classes absentes ou groupes trop petits, revoir protocole sur développement ou arrêter, pas déplacer des cas du test pour améliorer les chiffres. Comparaison mono/multisource sur protocole et ensembles d'évaluation identiques selon 03/04 ; différences de volume explicitement contrôlées. Journal des effectifs par source/classe/split et niveau de groupement.
- Sélection de modèle, hyperparamètres, seuils et calibration sur train/val internes uniquement. Test interne et externe réservés à évaluation finale après gel. Aucun pseudo-étiquetage, augmentation exploratoire, calibration ni sélection de modèle sur externe. Si nécessité de changer protocole après accès aux résultats, nouvelle version et nouveau test indépendant vierge si possible ; ne pas appeler l'ancien test vierge.

### 8.1.1 Admission conditionnelle des groupes incertains

| Confiance | Développement | Tests réservés et limites |
|---|---|---|
| verified_patient | admissible sous autres gates ; groupement patient obligatoire | admissible si indépendance et autres preuves établies |
| study_only | défaut : excluded ; exception train seulement si protocole approuvé avant gel, étude fiable et contrôles de chevauchement | exclu des tests patient-indépendants ; exception évaluation exploratoire distincte, préspécifiée et explicitement limitée |
| image_only / unknown | défaut : excluded ; train exceptionnel uniquement après preuve de risque acceptable et accord M1/M2, sans déplacer vers val/test | non admissible à une revendication patient-indépendante ; évaluation exploratoire séparée seulement si protocole et droits l’autorisent |

Conditions cumulatives de toute exception : raison de l'absence d'ID documentée ; source/version, population et annotations admissibles ; étude groupée si disponible ; audit filiation, octets/pixels et proches, aucune fuite connue ; aucun groupe/cluster partagé avec validation/tests ; risque résiduel motivé et approuvé avant gel ; effectifs et couverture par source/split ; analyse de sensibilité avec et sans cas incertains sur développement (pas de réglage sur test). Si risque non maîtrisé, exclusion `grouping_unresolved`. Pour VinDr consensus officiel, l’absence de patient ID exploitable ne peut être compensée par le seul nom du dataset : indépendance de provenance auditée, limites de répétition patients et chevauchement résiduel ; évaluation externe exploratoire seulement si protocole approuvé et admissibilité démontrée, sinon B/C selon gates. Ne jamais annoncer indépendance patient démontrée si elle ne l’est pas. Une exception ne change pas le mapping ni les plans sans avenant si nécessaire.

Couverture patient = nombre de lignes avec verified_patient / nombre de lignes du périmètre ; si dénominateur nul, non calculable. Rapporter aussi nombre de groupes connus, inconnus et doublons, sans inférer nombre de patients à partir des images ; métriques image-level et incertitudes corrélées à signaler. Aucun seuil numérique d’admission fixé ici.

### 8.2 Contrôle d'accès et gel effectif

M1/évaluateur habilité fixe source/version, critères d'éligibilité et mapping à partir des définitions autorisées sans utiliser résultats du test ; applique critères préspécifiés au test en environnement contrôlé. Audit d'indépendance par personne habilitée ; transmet au développement uniquement état Go/No-Go et informations minimales nécessaires, sans images/labels externes ni résultats. Séparer identités, permissions et montages : compte entraînement lecture des seuls train/val autorisés, aucun accès au manifeste test externe, ses originaux, caches, annotations, inventaires globaux ou logs révélateurs. Le fichier interne contient test interne par convention : exposer au training uniquement une vue filtrée train/val avec contrôle d'accès effectif aux originaux et annotations de test, pas un simple filtre Python sur un fichier librement lisible. Pas de nouvelle copie physique requise : permissions/montages dédiés et projections de métadonnées contrôlées. Si environnement ne permet pas isolation, bloquer entraînement/évaluation concernés jusqu'à solution approuvée ; ne pas prétendre séparation effective. M3 n'a pas accès aux données de recherche. Les manifests et `release.json` globaux peuvent eux-mêmes révéler le test ; mêmes restrictions.

Gel : revue M1/M2, manifeste interne/externe hashé, mapping/split/preprocess et critères d'évaluation versionnés, date et approbateurs, mode lecture seule et vérification de hashes avant consommation. `external_test_locked` est un indicateur, pas un mécanisme de sécurité. Autorisation d'évaluation délivrée après modèle et protocole figés ; évaluation finale unique prévue, journal des accès et incidents, rapport agrégé autorisé uniquement. Toute fuite suspectée suspend la revendication externe et déclenche audit. Pour Plan C, fichier externe absent et statut `deferred`, pas fichier vide présenté comme test exécuté.

### 8.2.1 Intégrité vérifiable des vues train/val sans divulgation

L'évaluateur habilité vérifie `checksums.sha256`, `release.json` et les manifestes complets en zone réservée, puis M1 produit une projection train/val exacte de la release gelée (uniquement les champs nécessaires et autorisés). Aucun accès du compte entraînement aux fichiers complets, hashes du test, effectifs réservés, exclusions externes, identifiants, audits de rapprochement ou chemins réservés. Les vues et leur attestation sont des artefacts d'audit privés sous `data/metadata/audits/` (pas de nouveau fichier canonique obligatoire ni nouvelle copie de pixels), avec ACL distinctes ; seules les pièces autorisées sont remises à M2.

Contrat d'attestation de vue (JSON UTF-8, champs obligatoires) : `data_contract_version`, `dataset_release_id`, `view_id`, `allowed_splits` (liste train/val non vide), `view_sha256`, `view_row_count` (int >=0), `mapping_version`, `split_version`, `preprocess_version`, `mapping_sha256`, `preprocess_sha256`, `class_order` (ordre approuvé), `issued_at` (UTC), `issuer_ref`, `authorization_ref`, `audit_result` (`pass` uniquement pour consommation). Tous identifiants et hashes sont des strings ; aucun digest global ou du test. Le hash porte sur les octets de la vue effectivement remise ; si colonnes sensibles retirées, la projection et son schéma sont explicités dans l'attestation par `view_columns` (liste ordonnée de strings) ; champs nécessaires Dataset : image_id, source, image_path, source_sha256, file_size_bytes, harmonized_label, label_status, quality_status, exclusion_reason, dataset_release_id, split, mapping_version, split_version, preprocess_version, external_test_locked. Aucun champ réservé ; les autres champs Gold restent privés si non nécessaires.

1. Évaluateur : contrôle intégrité globale, appartenance exacte des lignes à la release, exhaustivité train/val autorisée, groupes/duplications et absence de fuite ; consigne preuves en zone réservée. M1 établit l'attestation via canal authentifié, protégée en écriture, remise par personne habilitée ; un hash livré avec un fichier modifiable par le même acteur ne suffit pas à établir confiance.
2. M2 : vérifier identité de l'émetteur et autorisation actuelle, hash de la vue contre attestation de confiance, nombre de lignes, colonnes/types, versions, hashes des configurations autorisées, classes, splits, unicité et contraintes accessibles ; vérifier taille/hash des seuls originaux accessibles avant consommation et droits courants. Refuser hash, version, split, attestation ou ACL incompatibles. Aucun besoin de lire le manifeste global ou de recalculer le hash du test. Les contrôles non accessibles sont attestés par l'évaluateur, non prétendus vérifiés indépendamment par M2.
3. Tester séparément refus d'accès aux tests, caches, logs et audits globaux ; journal minimal sans données réservées. Si vue ou attestation change, nouvelle émission liée à la release ; si contenu scientifique gelé change, nouvelle release et audit. En cas d'incident arrêter le run, pas de repli sur fichier global. Les vues comptent dans 3 Go manifestes/audits.

### 8.3 Métadonnées de release et checksums

`release.json` (UTF-8 JSON, pas de NaN, clés obligatoires sauf null explicitement admis) :

| Clé | Type | Règle |
|---|---|---|
| `data_contract_version` | string | version approuvée du contrat |
| `dataset_release_id`, `silver_revision` | string chacun | identifiants immuables |
| `plan` | string | A/B/C ; choix ratifié avant usage |
| `status` | string | `draft`, `frozen`, `withdrawn` ; seul frozen admissible avec preuves et droits actuels |
| `created_at`, `frozen_at` | string ISO 8601 UTC / null pour frozen_at avant gel | dates réelles |
| `sources` | array de structs | `source`, `source_release`, `role` (`development`/`external`), `license_ref` ; non vides, unicité source/release |
| `mapping_version`, `split_version`, `preprocess_version` | string chacun | versions et états approuvés avant gel |
| `mapping_sha256`, `split_config_sha256`, `preprocess_sha256`, `evaluation_config_sha256` | string chacun | hash des snapshots/configs privés figés, pas des fichiers modifiés ensuite |
| `class_order` | array de string ou null | null avant audit ; après accord, ordre unique, longueur 3 uniquement si cible validée |
| `seed` | int | valeur de référence ou changement approuvé |
| `manifest_sha256` | string | hash octets du manifest interne |
| `external_manifest_sha256` | string ou null | non nul si externe présent, sinon null |
| `external_status` | string | `reserved`, `locked`, `deferred`, `ineligible` ; aucun statut de performance |
| `audit_refs` | array de string | références privées aux preuves droits, mapping, QC, fuites, stockage, critères et autorisations |
| `approved_by` | array de string | rôles signataires, vide avant accord ; M1/M2 et revue M3 sécurité avant gel |
| `code_commit` | string | commit réel des scripts/recettes, obligatoire pour release opérationnelle |

`checksums.sha256` : lignes `hash␠␠nom_relatif` pour `manifest.parquet`, `external_manifest.parquet` si présent et `release.json` ; jamais auto-hash. Les snapshots référencés par hashes restent conservés dans configuration versionnée ou audit privé autorisé. Les hashes sont sur octets, pas sur contenu sémantique ; réécriture Parquet implique nouveau hash et nouvelle release si déjà gelée. Ne pas réécrire release.json pour ajouter des métriques : celles-ci appartiennent aux artefacts IA. Retrait d'une release par événement d'audit et invalidation des droits, sans modifier l'objet gelé ; `withdrawn` pour un état publié ultérieur de registre/description, pas réécriture du fichier gelé. Manifestes privés hors Git. Aucun hash fictif présenté comme vérifié.

## 9. Interface Dataset PyTorch — frontière Data → IA

Chemins futurs : `src/pneumovision/data/dataset.py` (M1/M2), `src/pneumovision/inference/preprocessing.py` (recette partagée M2), `configs/preprocess.yaml`. G03 explicite le preprocessing, G04 le builder ; contrat IA après G06 fixe détails de géométrie et snapshot `preprocess.json`. Pas de double implémentation. Spécification conceptuelle, pas de code applicatif :

| Entrée constructeur proposée | Type / règle |
|---|---|
| `manifest_path` | chemin local autorisé d'une vue/manifeste compatible et gelé |
| `data_root` | racine privée résolue, hors logs |
| `split` | un seul split utilisable ; `excluded` refusé |
| `preprocess_config` | recette versionnée et vérifiée contre release ; augmentation train uniquement |
| `release_metadata` | attestation de vue §8.2.1 pour train/val ; release globale uniquement pour évaluateur habilité ; intégrité et mapping validés |

`__len__()` retourne N lignes admissibles dans le split demandé. `__getitem__(i)` pour 0 ≤ i < N retourne un triplet `(image, target, metadata)` (convention proposée) ; index hors limites → erreur explicite. Aucun accès externe implicite, pas de réseau, pas de fallback vers une autre image. Lecture paresseuse, decode, application recette, contrôle tensor. Pour une tâche exclusive validée :

| Sortie | Type / dimension |
|---|---|
| `image` | `torch.float32`, `[3,224,224]`, CHW, fini ; RGB ou répétition du gris selon recette auditée |
| `target` | `torch.int64`, scalaire shape `[]`, indice de classe approuvé ; pas de one-hot pour CrossEntropyLoss |
| `metadata` | dict minimal : `image_id`, `source`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `split` (strings) ; aucun chemin, patient/study ID, hash privé ou annotation brute |

Collation standard de PyTorch : images `[B,3,224,224]`, targets `[B]` int64, métadonnées regroupées par champ (listes de B chaînes). B peut être inférieur au batch nominal sur dernier lot ; évaluation sans suppression silencieuse du dernier lot. Pas de classe cible avant audit ; fixtures synthétiques testent les formes avec labels fictifs distincts d'une expérience. `CrossEntropyLoss` reçoit logits `[B,K]`, cibles entières `[B]` avec 0 ≤ cible < K ; K=3 seulement après validation D04, pas de softmax avant la loss. Dtype float32 à la frontière Data ; éventuelle AMP interne au modèle à G07. Le Dataset n'envoie pas de tenseur GPU par worker ; transfert par boucle d'entraînement. Augmentation train uniquement, validation/test/inférence déterministes selon recette approuvée ; affichage/zoom indépendant. Garder la géométrie de transformation nécessaire à G09/G10 dans la fonction de preprocessing (pas d'ajout obligatoire aux métadonnées d'entraînement).

Mémoire théorique : une entrée 3×224×224×4 = 602 112 octets ≈ 0,574 Mio ; B=32 → 19 267 584 octets ≈ 18,375 Mio, hors activations, décodage, copies et poids. `num_workers=0` Windows comme point de départ documentaire (04), augmenter seulement après mesures. Cache optionnel, clé `source_sha256` + version/paramètres de preprocessing (et séparation de domaine d'accès), pas d'augmentation aléatoire cachée ; limite 7 Go, invalidation et purge contrôlées. Pas de préchargement global. Erreur lecture/hash/dtype/label/version → arrêt sûr du lot/run et audit ; aucune substitution par zéro, skip silencieux ou label inventé. Si correction nécessaire, réviser le dataset avant reprise ; ne pas modifier test gelé en place.

## 10. Exemples fictifs complets (non exécutables)

Les quatre lignes JSON ci-dessous représentent tous les champs physiques, y compris structs et nulls ; dates ISO représentent les timestamps Arrow, et les hashes répétitifs sont fictifs, non calculés sur des fichiers. Aucun droit réel ni acquisition n'est attesté. Les valeurs administratives approved/verified sont uniquement une simulation de format. Aucun mapping clinique ni ordre numérique n'est adopté.

### 10.1 Registre des droits

```json
{
  "access_ref": "toy-access-r",
  "source": "rsna",
  "source_release": "toy-release",
  "member_ref": "M1-toy",
  "environment_ref": "toy-local",
  "access_status": "approved",
  "access_verification_status": "verified",
  "access_verified_at": "2026-11-27T10:00:00Z",
  "access_verification_ref": "toy-proof-access",
  "license_ref": "toy-license-r",
  "usage_policy": {
    "local_research": "allowed",
    "acquisition": "allowed",
    "retention": "allowed",
    "training": "allowed",
    "evaluation": "allowed",
    "internal_share": "unknown",
    "cloud_transfer": "unknown",
    "cloud_storage": "unknown",
    "cloud_processing": "unknown",
    "derived_data": "allowed",
    "code_publication": "unknown",
    "metrics_publication": "unknown",
    "weights_publication": "unknown",
    "example_publication": "unknown"
  },
  "usage_evidence": [
    {
      "usage": "local_research",
      "evidence_ref": "toy-clause-local_research",
      "conditions": "Condition fictive satisfaite",
      "conditions_status": "satisfied"
    },
    {
      "usage": "acquisition",
      "evidence_ref": "toy-clause-acquisition",
      "conditions": "Condition fictive satisfaite",
      "conditions_status": "satisfied"
    },
    {
      "usage": "retention",
      "evidence_ref": "toy-clause-retention",
      "conditions": "Condition fictive satisfaite",
      "conditions_status": "satisfied"
    },
    {
      "usage": "training",
      "evidence_ref": "toy-clause-training",
      "conditions": "Condition fictive satisfaite",
      "conditions_status": "satisfied"
    },
    {
      "usage": "evaluation",
      "evidence_ref": "toy-clause-evaluation",
      "conditions": "Condition fictive satisfaite",
      "conditions_status": "satisfied"
    },
    {
      "usage": "internal_share",
      "evidence_ref": null,
      "conditions": "Non vérifié",
      "conditions_status": "pending"
    },
    {
      "usage": "cloud_transfer",
      "evidence_ref": null,
      "conditions": "Non vérifié",
      "conditions_status": "pending"
    },
    {
      "usage": "cloud_storage",
      "evidence_ref": null,
      "conditions": "Non vérifié",
      "conditions_status": "pending"
    },
    {
      "usage": "cloud_processing",
      "evidence_ref": null,
      "conditions": "Non vérifié",
      "conditions_status": "pending"
    },
    {
      "usage": "derived_data",
      "evidence_ref": "toy-clause-derived_data",
      "conditions": "Condition fictive satisfaite",
      "conditions_status": "satisfied"
    },
    {
      "usage": "code_publication",
      "evidence_ref": null,
      "conditions": "Non vérifié",
      "conditions_status": "pending"
    },
    {
      "usage": "metrics_publication",
      "evidence_ref": null,
      "conditions": "Non vérifié",
      "conditions_status": "pending"
    },
    {
      "usage": "weights_publication",
      "evidence_ref": null,
      "conditions": "Non vérifié",
      "conditions_status": "pending"
    },
    {
      "usage": "example_publication",
      "evidence_ref": null,
      "conditions": "Non vérifié",
      "conditions_status": "pending"
    }
  ],
  "official_url": "https://www.rsna.org/",
  "proof_ref": "toy-proof-admin",
  "reviewed_at": "2026-11-27T10:05:00Z",
  "expires_at": null,
  "supersedes_access_ref": null
}
```

### 10.2 Bronze

```json
{
  "image_id": "toy-r-001",
  "source": "rsna",
  "source_release": "toy-release",
  "source_image_id": "toy-src-001",
  "study_id": "toy-study-001",
  "image_path": "bronze/rsna/toy-release/r001.dcm",
  "source_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "file_size_bytes": 2100000,
  "source_format": "dicom",
  "source_partition": "train",
  "source_ref": "toy-lot-r",
  "acquired_at": "2026-11-27T10:10:00Z",
  "license_ref": "toy-license-r",
  "usage_policy": {
    "local_research": "allowed",
    "acquisition": "allowed",
    "retention": "allowed",
    "training": "allowed",
    "evaluation": "allowed",
    "internal_share": "unknown",
    "cloud_transfer": "unknown",
    "cloud_storage": "unknown",
    "cloud_processing": "unknown",
    "derived_data": "allowed",
    "code_publication": "unknown",
    "metrics_publication": "unknown",
    "weights_publication": "unknown",
    "example_publication": "unknown"
  },
  "access_ref": "toy-access-r"
}
```

### 10.3 Silver

```json
{
  "image_id": "toy-r-001",
  "source": "rsna",
  "source_release": "toy-release",
  "source_image_id": "toy-src-001",
  "study_id": "toy-study-001",
  "image_path": "bronze/rsna/toy-release/r001.dcm",
  "source_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "file_size_bytes": 2100000,
  "source_format": "dicom",
  "source_partition": "train",
  "source_ref": "toy-lot-r",
  "acquired_at": "2026-11-27T10:10:00Z",
  "license_ref": "toy-license-r",
  "usage_policy": {
    "local_research": "allowed",
    "acquisition": "allowed",
    "retention": "allowed",
    "training": "allowed",
    "evaluation": "allowed",
    "internal_share": "unknown",
    "cloud_transfer": "unknown",
    "cloud_storage": "unknown",
    "cloud_processing": "unknown",
    "derived_data": "allowed",
    "code_publication": "unknown",
    "metrics_publication": "unknown",
    "weights_publication": "unknown",
    "example_publication": "unknown"
  },
  "access_ref": "toy-access-r",
  "silver_revision": "toy-silver",
  "patient_group_id": "toy-patient-r",
  "patient_grouping_confidence": "verified_patient",
  "projection": "PA",
  "age_status": "adult",
  "height": 1024,
  "width": 1024,
  "samples_per_pixel": 1,
  "number_of_frames": 1,
  "bits_allocated": 16,
  "bits_stored": 12,
  "pixel_representation": 0,
  "photometric_interpretation": "MONOCHROME2",
  "transfer_syntax_uid": "1.2.840.10008.1.2.1",
  "decoded_dtype": "uint16",
  "pixel_hash": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "duplicate_cluster_id": null,
  "quality_status": "pass",
  "original_labels": [
    {
      "annotation_ref": "toy-ann-r",
      "name": "Lung Opacity",
      "raw_value": "Lung Opacity",
      "state": "categorical",
      "reader_ref": null,
      "box_index": 0
    }
  ],
  "label_provenance": [
    {
      "annotation_ref": "toy-ann-r",
      "source": "rsna",
      "source_release": "toy-release",
      "access_ref": "toy-access-r",
      "annotation_path": "bronze/rsna/toy-release/labels.csv",
      "annotation_sha256": "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
      "annotation_release": "toy-ann-release",
      "annotation_locator": "row:1",
      "method": "challenge",
      "license_ref": "toy-license-r",
      "source_ref": "toy-lot-r"
    }
  ],
  "harmonized_label_candidate": "candidate_opacity",
  "harmonized_label": null,
  "label_status": "pending",
  "mapping_version": "toy-candidate",
  "boxes": [
    {
      "x_min": 20.0,
      "y_min": 30.0,
      "x_max": 120.0,
      "y_max": 80.0,
      "annotation_ref": "toy-ann-r",
      "label_name": "Lung Opacity"
    }
  ],
  "exclusion_reason": [
    "mapping_pending"
  ]
}
```

### 10.4 Gold interne (draft, exclu)

```json
{
  "image_id": "toy-r-001",
  "source": "rsna",
  "source_release": "toy-release",
  "source_image_id": "toy-src-001",
  "study_id": "toy-study-001",
  "image_path": "bronze/rsna/toy-release/r001.dcm",
  "source_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "file_size_bytes": 2100000,
  "source_format": "dicom",
  "source_partition": "train",
  "source_ref": "toy-lot-r",
  "acquired_at": "2026-11-27T10:10:00Z",
  "license_ref": "toy-license-r",
  "usage_policy": {
    "local_research": "allowed",
    "acquisition": "allowed",
    "retention": "allowed",
    "training": "allowed",
    "evaluation": "allowed",
    "internal_share": "unknown",
    "cloud_transfer": "unknown",
    "cloud_storage": "unknown",
    "cloud_processing": "unknown",
    "derived_data": "allowed",
    "code_publication": "unknown",
    "metrics_publication": "unknown",
    "weights_publication": "unknown",
    "example_publication": "unknown"
  },
  "access_ref": "toy-access-r",
  "silver_revision": "toy-silver",
  "patient_group_id": "toy-patient-r",
  "patient_grouping_confidence": "verified_patient",
  "projection": "PA",
  "age_status": "adult",
  "height": 1024,
  "width": 1024,
  "samples_per_pixel": 1,
  "number_of_frames": 1,
  "bits_allocated": 16,
  "bits_stored": 12,
  "pixel_representation": 0,
  "photometric_interpretation": "MONOCHROME2",
  "transfer_syntax_uid": "1.2.840.10008.1.2.1",
  "decoded_dtype": "uint16",
  "pixel_hash": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "duplicate_cluster_id": null,
  "quality_status": "pass",
  "original_labels": [
    {
      "annotation_ref": "toy-ann-r",
      "name": "Lung Opacity",
      "raw_value": "Lung Opacity",
      "state": "categorical",
      "reader_ref": null,
      "box_index": 0
    }
  ],
  "label_provenance": [
    {
      "annotation_ref": "toy-ann-r",
      "source": "rsna",
      "source_release": "toy-release",
      "access_ref": "toy-access-r",
      "annotation_path": "bronze/rsna/toy-release/labels.csv",
      "annotation_sha256": "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
      "annotation_release": "toy-ann-release",
      "annotation_locator": "row:1",
      "method": "challenge",
      "license_ref": "toy-license-r",
      "source_ref": "toy-lot-r"
    }
  ],
  "harmonized_label_candidate": "candidate_opacity",
  "harmonized_label": null,
  "label_status": "pending",
  "mapping_version": "toy-candidate",
  "boxes": [
    {
      "x_min": 20.0,
      "y_min": 30.0,
      "x_max": 120.0,
      "y_max": 80.0,
      "annotation_ref": "toy-ann-r",
      "label_name": "Lung Opacity"
    }
  ],
  "exclusion_reason": [
    "mapping_pending"
  ],
  "dataset_release_id": "toy-draft",
  "split": "excluded",
  "split_version": "toy-split",
  "preprocess_version": "toy-preprocess",
  "external_test_locked": false
}
```

### 10.5 Cas complémentaires fictifs

- Registre : même périmètre avec `access_status=approved`, `access_verification_status=not_verified`, dates/preuves de vérification nulles : acquisition bloquée. Une permission de publication du code allowed ne change pas weights_publication unknown.
- Une occurrence CheXpert et une occurrence RSNA avec hash exact égal : deux IDs et provenances, cluster commun ; si restrictions compatibles une copie physique, sinon isolation ou exclusion. Garder `-1` uncertain et absence de cellule not_mentioned distincts ; jamais les rabattre sur normal. Si conflit non résolu, aucune cible. Si un membre du cluster est réservé au test, aucun représentant train/val.
- Gold externe : même schéma complet que Gold interne ; source/release, droits, labels, provenance, chemins et identifiants propres à la source externe ; `external_test_locked=true` après gel, `split=test_external` uniquement si toutes les gates sont satisfaites, sinon `excluded` motivé. Le fichier n'est pas fourni au compte training. Plan C : aucun fichier externe. L'exemple Gold ci-dessus reste draft, aucun test ni cible opérationnelle.
- Fixture de forme exclusivement synthétique : classe fictive 2 dans `{toy_a,toy_b,toy_c}`, sans correspondance radiologique ; batch [B,3,224,224].

## 11. Tests contractuels futurs — non exécutés

Fixtures synthétiques non médicales sous `tests/fixtures/` (Parquet généré à l'exécution, pas de manifestes privés commités). Les noms de tests ci-dessous sont des scénarios à intégrer dans les fichiers validés, pas de nouveaux fichiers obligatoires. pytest selon profils validés ; aucun package installé, aucune commande exécutée ici.

| ID | Fichier futur | Scénario | Résultat attendu |
|---|---|---|---|
| DC01 | `tests/data/test_manifest.py` | aller-retour Parquet, colonnes, types, nulls/listes/structs | identiques, aucun cast implicite |
| DC02 | idem | champ absent, type incorrect, enum inconnu, null obligatoire | refus explicite |
| DC03 | idem | ID dupliqué, chemin partagé incompatible, taille 0 ou hash mal formé | refus |
| DC04 | idem | `../`, chemin absolu/drive/URL, lien sortant | refus avant ouverture |
| DC05 | idem | octet modifié, taille incohérente, hash fournisseur discordant | quarantaine/arrêt, audit |
| DC06 | idem | annotation sans provenance, box_index invalide | refus/label non confirmé |
| DC07 | idem | -1, vide, conflit, non comparable | distinction préservée, aucune cible normale implicite |
| DC08 | idem | label confirmé sans mapping approuvé / cible hors ordre | refus |
| DC09 | `tests/data/test_pixels.py` | dimensions négatives, bits incohérents, multiframe, polarité, fichier illisible | exclusions/erreurs attendues, aucun décodage non borné |
| DC10 | idem | box hors image, conversion et limites | rejet ou conversion vérifiée |
| DC11 | `tests/data/test_splits.py` | même patient/étude/doublon connu dans deux splits | rejet |
| DC12 | idem | patient inconnu | pas de faux patient ID, couverture et limite rapportées |
| DC13 | idem | VinDr train officiel dans développement, NIH externe RSNA | rejet |
| DC14 | idem | externe dans manifeste interne même excluded ; flags faux | rejet |
| DC15 | idem | Plan C sans externe ; plan A/B avec externe absent/non verrouillé | C peut rester interne ; A/B non opérationnels tant que gates ouverts |
| DC16 | `tests/integration/test_pipeline.py` | compte training tente lecture externe (manifest, images, cache, audits) et test interne réservé | accès réellement refusé ; preuve système nécessaire, pas seulement filtre |
| DC17 | idem | droit unknown ou accès révoqué/expiré, cloud non approuvé | action bloquée, aucun transfert |
| DC18 | `tests/integration/test_release.py` | hash manifeste/config changé, version incompatible, fichier manquant | release refusée |
| DC19 | `tests/models/test_shapes.py` | fixture [3,224,224], target scalaire int64, batch B=1 puis B>1 | formes/dtypes conformes, metadata sans PII |
| DC20 | `tests/models/test_preprocessing.py` | même fixture val/test/inférence ; augmentation train isolée | équivalence selon tolérance justifiée ; aucune augmentation en évaluation |
| DC21 | `tests/integration/test_pipeline.py` | index hors limites, image devenue illisible, label null | erreur explicite, aucun skip/substitut |
| DC22 | idem | pic stockage Bronze >65 Go, total >100 Go, cache >7 Go | blocage ou réduction approuvée avant écriture |
| DC23 | `tests/data/test_manifest.py` | migration anciens noms concordants/discordants | un nom canonique, conflits bloqués, historique préservé |
| DC24 | `tests/integration/test_release.py` | droits expirés après gel / essai de modification du test après sélection | consommation bloquée, incident/version documentés |

| DC25 | `tests/data/test_manifest.py` | approved + not_verified ; verified + revoked ; preuve absente | aucune acquisition |
| DC26 | idem | permissions par usage, clause cloud/poids/code distincte, conditions non satisfaites | seule action explicitement autorisée passe |
| DC27 | idem | doublon intersource avec labels et droits différents | deux occurrences, provenance intacte, partage physique seulement compatible |
| DC28 | `tests/data/test_splits.py` | cluster réservé / conflit / représentant redondant | aucun représentant train/val si réservé ; au plus un sinon |
| DC29 | idem | study_only et image_only sans exception ; exception documentée | exclusion par défaut ; limites et couverture explicites |
| DC30 | `tests/integration/test_release.py` | vue train/val modifiée, attestation absente, config discordante | refus sans ouverture de test |
| DC31 | `tests/integration/test_pipeline.py` | vue complète autorisée mais tentatives de lire hashes/audits/cache réservés | contrôles de vue réussis, accès réservé refusé |
| DC32 | `tests/data/test_manifest.py` | exemples complets et migration des droits V1.0 | champs/types/nulls conformes, unknown non promu |

Tests techniques après préparation selon autorisations : étape 10 compatibilité versions et smoke tests (fixtures uniquement si droits non établis), étape 11 audit des contrats, J1 confirmation, puis tests réels à la réalisation. Rapport attendu : commit, version, commande future, environnement, fixture/provenance, résultat observé et preuve ; aujourd'hui tous les résultats sont **attendus, non exécutés**. Un test de sécurité sur fixture ne démontre pas anonymisation ou conformité clinique.

## 12. Budget, erreurs et conditions de livraison

0 DH, aucune dépense sans accord ; 100 Go cible : Bronze/archives 65, manifestes/audits 3, cache 7, artefacts IA 7, Python 8, Docker 7, réserve 3. Respecter chaque poste et pic global, alertes 80/90/100 Go ; réserve non consommée sans arbitrage. Mesurer tailles réelles et transit archives/extraction avant lot ; ne pas garder ZIP+extraction sans justification. Préférer réduire sélection train/cache/runs plutôt que sacrifier externe ; A→B si complément non admissible mais externe possible, C uniquement si externe indisponible. Une source externe non indépendante ne devient pas admissible par budget. Aucun résultat réel de stockage ou performance disponible.

Erreur de schéma → rejet du manifeste et nouvelle révision ; erreur de droits → arrêt immédiat ; erreur de pixels → audit/exclusion avant Gold ; erreur de groupement → ne pas geler ; échec après gel → incident, ne pas éditer le test ; mémoire insuffisante → réduire lot/worker, revalider sans changer protocole scientifique ; impossibilité d'acquérir RSNA → prototype technique incomplet, jamais MVP IA prétendument fonctionnel. Décisions scientifiques et droits prévalent sur optimisation du stockage. Pas de publication de données/poids sans preuve applicable ; absence d'anomalie annotée ≠ absence de pathologie, opacité ≠ pneumonie confirmée.

## 13. Matrice d'acceptation et points ouverts

- [ ] M1 valide grain, champs, nullabilité, structs, provenance, chemins et mécanisme de droits.
- [ ] M2 valide interface Dataset, versions, cibles conditionnelles, formes/dtypes, séparation train/val/test et comparaison scientifique.
- [ ] M3 valide frontière d'accès, non-divulgation, absence de données privées en runtime.
- [ ] Réconciliation des variantes 02/03/05/V3 explicite et sans colonnes synonymes.
- [ ] Parquet unique, aucune copie de pixels Silver/Gold ; enveloppes 65/3/7/7/8/7/3, 0 DH, A/B/C maintenus.
- [ ] Test externe réellement isolable, critères de gel, droits, limites en cas d'identifiants inconnus et règles anti-fuite décrits.
- [ ] Statuts administratif/technique séparés ; permissions détaillées par usage et preuves.
- [ ] Déduplication conserve toutes les occurrences, annotations et restrictions ; admission incertaine motivée.
- [ ] Attestation train/val vérifiable sans accès aux tests ; exemples complets des quatre schémas.
- [ ] Exemples fictifs, tests futurs, gestion des erreurs et changements versionnés compréhensibles.
- [ ] Validation explicite du contrat par la porteuse ; accord producteurs/consommateurs/relecteur à consigner (non attesté à ce jour).

**Points ouverts** : droits authentifiés et licences effectives (G02), formats/codecs et inventaires réels, méthode de pseudonymisation et groupement, critères qualité/âge, mapping exclusif, proportions et seuils, plan A/B/C opérationnel, recette de preprocessing et géométrie (G03/contrat IA), compatibilité PyArrow/PyTorch et isolation réellement réalisable sur environnements choisis, coût et tailles. Les nouvelles conventions contractuelles proposées (noms de structs, enums, grain, triplet Dataset, clés de release, format hash pixels et coordonnées) sont à approuver ; elles ne sont pas des décisions techniques déjà ratifiées. Si un arbitrage contredit une des 38 décisions, consigner motif, alternatives, impacts et demander accord avant modification. Pas de nouvel ID aujourd'hui.

Références techniques héritées de 04/G01 : Apache Parquet https://parquet.apache.org/docs/overview/ ; PyArrow https://arrow.apache.org/docs/python/ ; PyTorch https://docs.pytorch.org/docs/stable/data.html ; DICOM PS3.3 https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.3.html ; sources officielles des datasets et droits dans G02. Ces liens servent de références documentaires ; pas de nouvelle vérification web ni de test de compatibilité dans cette session.

## 14. Bilan et prompt suivant

G02 V1.0 validé explicitement ; contrat Data V1.1 proposé ; index et G01 déjà validés. 2/15 guides rédigés et validés, 1/3 contrats rédigé, 0/3 validé ; 4/19 livrables rédigés, 3/19 validés ; préparation globale 5/11 (45,5 %). STATUS actualisé additivement, DECISIONS inchangé. V1.1 corrige les six points demandés ; grain logique par occurrence, preuve par usage, attestation de vue et admission conditionnelle sont des conventions proposées à validation. Vérifications : lecture des références, réconciliation des champs et contrôle documentaire des contraintes. Aucun test technique, installation, acquisition, implémentation ni entraînement. Git non inspecté, accords individuels non attestés.

> Je valide explicitement `docs/contracts/data_schema.md` V1.1 sur le plan documentaire. Fournis sa version finale validée et prépare uniquement `docs/guides/G03_qualite_preprocessing_annotations.md`. Consulte les 38 décisions, les documents 01–05, l'index, G01, G02 et le contrat Data. Respecte ses champs et règles, explique progressivement QA, décodage et preprocessing canonique candidat, harmonisation et audits, incertitudes, conflits, exclusions, doublons, calculs pixels/dimensions et tests synthétiques futurs. Ne fige pas le mapping ni les seuils avant preuves. Respecte les 20 rubriques, les chemins V1.1, les plans A/B/C, les droits et budgets. Évite de répéter G01/G02. Fournis le Markdown complet, critères, limites, progression, STATUS actualisé et prompt G04. Ne modifie pas DECISIONS sans accord. Aucune installation, acquisition, implémentation ou exécution technique ; attends ma validation de G03.

**Ne pas commencer G03 avant validation explicite du présent contrat. Étape 6 non clôturée.**


### Journal de validation finale — S6.3

Validation explicite de la porteuse reçue le 27 novembre 2026 pour V1.1, sur le plan documentaire. Les mentions de proposition ou d’attente de validation dans le corps historique sont à lire comme antérieures à cette validation ; les conventions de schéma sont désormais la référence de G03/G04. Aucun changement de champs ou de règles de fond. Les points scientifiques, droits, paramètres, faisabilité, revue individuelle M1/M2/M3, contrôle étape 10, audit 11 et confirmation J1 restent ouverts. G03 autorisé documentairement uniquement. 38 décisions inchangées.

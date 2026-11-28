# G04 — Splits et Dataset Builder

**Version : V1.0 — finale validée explicitement sur le plan documentaire** · S6.5 · 27 novembre 2026  
**Chemin :** `docs/guides/G04_splits_dataset_builder.md`  
**Pilote :** M1 ; co-revue M2 (interface IA) ; M3 (sécurité et diffusion).  
**Références normatives :** contrat Data V1.1 §§4–9, index 06 V1.1, G01–G03 V1.0 validés par la porteuse, 38 décisions, préparation 01–05. Git réel non inspecté ; accords individuels à consigner. [E] essentiel ; [A] approfondissement facultatif. Toutes les données numériques ci-dessous sont fictives. Aucun code implémenté, installation, acquisition, test technique ni mesure.

## 1. Objectifs et acquis mesurables

[E] Savoir construire une release logique à partir de Silver, expliquer la différence entre image, étude, patient et groupe de fuite, attribuer des groupes indivisibles aux partitions, vérifier l'indépendance et les droits, livrer à M2 une vue attestée, expliquer chaque entrée/sortie du Dataset et calculer dimensions, nombre de lots et mémoire. Savoir documenter exclusions, provenance, limites et reproductibilité dans la Dataset Card. [A] optimiser le chargement et comparer des méthodes de stratification groupée. La réussite future se démontre par exercices, fixtures synthétiques et revue de livraison ; aucun acquis ou résultat réel n'est attesté aujourd'hui.

## 2. Prérequis et dépendances

G01 : représentation des pixels ; G02 : droits et inventaire ; G03 : QC, harmonisation et recette candidate. Ne pas refaire leur théorie. Contrat Data V1.1 approuvé : seuls ses champs et types sont normatifs. G04 prépare G05/G07/G08 et les éléments Data du futur contrat IA (après G06). G04 documentaire ne requiert pas ce contrat IA déjà signé ; en réalisation il faudra les contrats validés, contrôle étape 10, audit 11 et confirmation J1. Bases : listes, dictionnaires, indices, ensembles, moyenne, fractions, produit de dimensions. Aucun ratio, quota d'échantillonnage, ordre de classes, recette, seuil de similarité ni plan opérationnel fixé ici.

## 3. Concepts théoriques progressifs

### 3.1 [E] Un dataset est une collection versionnée, pas un dossier de photos

PneumoVision-CXR est le nom cible, non un corpus déjà constitué. Bronze conserve les originaux autorisés ; Silver contient une occurrence logique auditée avec métadonnées, droits, annotations et exclusions ; Gold référence ces lignes et fige leur usage, leurs versions et leur partition. Une image décodée à la demande n'est pas un nouvel original. Un manifeste interne contient train, val, test_internal et exclusions internes ; le manifeste externe distinct contient test_external et exclusions de son propre périmètre. Aucune ligne externe dans le manifeste interne. Pas de pixels dans Parquet. Le compte M2 n'obtient pas le manifeste interne entier : voir §3.6.

### 3.2 [E] Rôles des partitions

| Partition | Rôle | Ce qui est interdit |
|---|---|---|
| train | ajuster les poids, estimer les statistiques apprises du preprocessing, équilibrer l'apprentissage | accéder aux tests ou copier leurs labels |
| val | choisir architecture/hyperparamètres, checkpoint, seuils/calibration selon protocole | ajuster les poids sur val, transformer val en test final |
| test_internal | évaluation finale sur source(s) de développement, groupes réservés | choix de modèle, seuil, transformation |
| test_external | évaluation finale sur source indépendante admissible, protocole préfigé | toute optimisation, préentraînement, EDA de développement ou sélection de modèle |
| excluded | conserver motif(s) et trace autorisée | chargement comme exemple utilisable |

Le test n'est pas une validation supplémentaire. M1/évaluateur habilité applique les critères préspécifiés aux données réservées sans communiquer leurs détails au développeur. Gel du modèle et protocole avant évaluation finale. Une modification après consultation du test exige nouvelle version et, si possible, nouveau test vierge ; l'ancien n'est plus vierge. Plan A : RSNA + complément compatible approuvé, externe VinDr préférentiel ; B : RSNA seul + externe admissible ; C : RSNA seul, externe différé. VinDr intégralement hors développement (seul consensus test officiel candidat externe) ; PadChest remplacement externe conditionnel ; NIH non indépendant de RSNA. Aucune sélection opérationnelle actuellement Go.

### 3.3 [E] Groupement transitif et déduplication

Construire un graphe d'occurrences : sommets = `image_id` ; liens = même patient prouvé, même étude quand patient inconnu, doublon confirmé, filiation connue. Les composantes connexes sont les unités indivisibles du split, même si un lien est indirect. Identifiants patient/étude qualifiés par source, sauf rapprochement intersource prouvé ; égalité de chaînes seules insuffisante. Les liens suspects ne sont pas confirmés automatiquement : audit privé, exclusion prudente si non résolus. Un groupe ne signifie pas nécessairement un patient unique (il peut réunir plusieurs identifiants reliés). Ne pas introduire de colonne contractuelle `component_id` : association et preuves dans l'audit privé. Au plus un représentant utilisable par cluster de doublons confirmé sur toute la release ; conserver les autres occurrences, provenance et restrictions comme spécifié §7 du contrat. Si cluster touche un test réservé, aucun représentant développement ; ne révéler ni identifiants ni correspondances au compte train. Les octets identiques ne permettent partage physique que si droits compatibles et même domaine d'accès. Pas de fusion d'annotations automatique.

| Confiance contractuelle | Admission |
|---|---|
| `verified_patient` | preuve et `patient_group_id` non nul ; autres gates obligatoires |
| `study_only` | exclusion par défaut ; exception train préapprouvée, étude fiable |
| `image_only`, `unknown` | exclusion par défaut ; exception train exceptionnelle, risque justifié |

Pour ces trois dernières valeurs, `patient_group_id=null`. Toute exception suit contrat §8.1.1 : raison documentée, droits/population/labels admissibles, groupement étude si possible, audit de filiation et doublons, aucune fuite connue, approbation M1/M2 avant gel, couverture et analyse de sensibilité sur développement. Pas d'exception val/test patient-indépendant. Évaluation exploratoire distincte, préspécifiée et autorisée seulement ; pour VinDr sans ID patient exploitable, ne pas revendiquer indépendance patient démontrée. Sinon repli selon gates. Motif `grouping_unresolved` si risque non maîtrisé.

### 3.4 [E] Stratification ≠ équilibrage

Stratifier vise à préserver approximativement la distribution des classes et éventuellement des sources entre partitions internes tout en respectant les groupes et partitions officielles. Équilibrer vise à modifier le poids d'apprentissage des classes dans train seulement. Une partition 50/50 entre classes n'est pas nécessairement représentative. Ne pas déplacer une image seule pour améliorer les proportions. Comparer candidats : allocation groupée manuelle auditée pour petit pilote, GroupShuffleSplit (groupes, pas garantie de proportions d'images/classes), StratifiedGroupKFold (approximations par folds, pas solution universelle à un découpage à trois partitions). Aucun algorithme définitivement choisi. Stratification conjointe classe/source peut échouer si strates rares ou groupes énormes ; prioriser zéro fuite connue, rapporter écarts et classes absentes, revoir sur développement avant gel. Ne pas équilibrer l'externe ni sélectionner ses cas selon performances. [A] pondération de loss ou sampler pondéré, à choisir avec M2 en G07 sur train/val uniquement ; ne pas combiner aveuglément les deux. Une surreprésentation d'un patient rare peut amplifier la corrélation et le surapprentissage.

### 3.5 [E] Fuites de données à anticiper

| Fuite | Exemple | Prévention |
|---|---|---|
| patient | deux examens d'une même personne dans train et val | composantes connexes avant split |
| image | DICOM et dérivé JPEG du même cliché | filiation, hash octets/pixels, revue des proches |
| transformation | moyenne calculée sur tout Gold | fit sur train seulement ; application figée aux autres |
| augmentation | copies augmentées réparties avant split | augmentation à la lecture, train uniquement |
| protocole | modifier mapping après score externe | gel, audit, test vierge ultérieur |
| accès | M2 peut ouvrir le manifeste global ou un cache réservé | ACL/montages distincts, vue attestée |
| source | NIH comme externe à RSNA | contrôle filiation, exclusion de la fausse indépendance |
| raccourcis | texte incrusté ou source corrélée aux labels | audit G03, rapport par source, limites scientifiques |

### 3.6 [E] Gel et vues autorisées

Contrat §§8.2–8.3 : M1 et évaluateur habilité vérifient globalement les fichiers, groupes, doublons, droits et versions ; les preuves détaillées restent réservées. Gold est immuable, en lecture seule. `checksums.sha256` couvre les octets de `manifest.parquet`, `external_manifest.parquet` si présent et `release.json`, jamais lui-même. `release.json` contient notamment les versions, hashes de configs, `class_order` (null avant audit), plan, approbateurs, commit réel, statut frozen pour usage opérationnel. Plan C : externe absent et `external_status=deferred`, hash externe null. Ne pas réécrire le JSON gelé pour ajouter des métriques ou modifier son statut ; retrait consigné par événement d'audit.

M1 produit sous `data/metadata/audits/` une projection exacte autorisée train/val, sans duplication de pixels. Attestation JSON selon contrat §8.2.1 : `data_contract_version`, `dataset_release_id`, `view_id`, `allowed_splits`, `view_sha256`, `view_row_count`, `mapping_version`, `split_version`, `preprocess_version`, `mapping_sha256`, `preprocess_sha256`, `class_order`, `issued_at`, `issuer_ref`, `authorization_ref`, `audit_result` ; `view_columns` explicite la projection si colonnes sensibles retirées. M2 contrôle canal authentifié, émetteur, droit actuel, digest de la vue, nombre de lignes, colonnes/types, versions, configs et classes, unicité et contraintes accessibles, taille/hash des originaux accessibles. Aucun hash, chemin, effectif ou identifiant réservé. Contrôle global attesté, pas prétendu indépendamment exécuté par M2. Hash seul ne prouve ni origine ni autorisation. Filtre Python ou Parquet sur un fichier global lisible ≠ isolation. Tester ACL sur originaux, annotations, caches, logs, audits, inventaires et métadonnées globales. Si impossible, arrêt. `external_test_locked` est un indicateur, pas un verrou.

### 3.7 [E] Dataset et DataLoader : distinction intuitive

Dataset = catalogue avec accès à un exemple par indice. DataLoader = organise la lecture des indices, rassemble les exemples en lots et peut paralléliser les lectures. Un Dataset map-style expose `__len__` et `__getitem__`; le premier compte les lignes utilisables, le second charge seulement l'exemple demandé. Le sampler définit l'ordre des indices ; le batch sampler les regroupe ; la collation empile les tenseurs. Pour train : permutation ou sampler approuvé ; pour val/tests : parcours exhaustif déterministe, pas de drop du dernier batch. Le DataLoader ne crée pas les splits et ne résout pas les fuites. `shuffle` ne signifie ni stratification ni équilibrage ; sampler explicite et shuffle ne se cumulent pas. Un epoch correspond au parcours prévu par le sampler, pas nécessairement à chaque image une fois si tirage avec remise. Lecture paresseuse = pixels décodés au moment du besoin, pas absence de toute mémoire ; index de métadonnées, buffers et workers occupent de la RAM. Le Dataset n'envoie jamais les données sur GPU depuis un worker : transfert dans boucle IA. G05 reprendra uniquement l'utilisation des lots pour le CNN.

## 4. Mathématiques utiles

### 4.1 [E] Ensembles et contraintes

Soit I_s l'ensemble des `image_id` utilisables du split s, G_s les composantes correspondantes, D_s les clusters confirmés. Pour tous s ≠ t : I_s ∩ I_t = ∅, G_s ∩ G_t = ∅, D_s ∩ D_t = ∅. Contrôler aussi unicité du représentant par cluster dans une même partition. Égalité du nombre de lignes n'est pas une preuve d'absence de fuite. Bilan d'occurrences : N_interne = N_train + N_val + N_test_internal + N_excluded_interne ; N_externe = N_test_external + N_excluded_externe. Ne jamais sommer ces nombres pour prétendre connaître le nombre de patients. Couverture patient = N_verified_patient/N_périmètre ; dénominateur 0 → non calculable. Par exemple 78/100 = 78 %, et non 78 patients.

### 4.2 [E] Distribution et écart de stratification

Pour classe abstraite c, source r, split s : n(s,c,r) = nombre de lignes admissibles ; n(s)=somme sur c,r ; p(c|s)=n(s,c)/n(s). Si p(c|développement)=0, ne pas créer d'exemples artificiels pour établir une preuve. Écart en points de pourcentage = 100 × |p(c|s)-p(c|développement)|. Un split avec 9/30 exemples A a 30 % ; référence 36/100 =36 %, écart 6 points. Le ratio d'images obtenu diffère du ratio de groupes. [A] objectif d'allocation candidate : minimiser somme pondérée des écarts absolus d'effectifs de classes/sources et des tailles cibles, sous contraintes indivisibles ; poids/tolérances/ratios à approuver, jamais appris du test externe. Si groupe rare indivisible, solution exacte impossible.

### 4.3 [E] Équilibrage du train (exemple sans mapping médical)

Avec classes fictives A/B/C et effectifs 60/30/10, N=100, K=3, pondération inverse normalisée candidate w_c=N/(K n_c) : 0,556 ; 1,111 ; 3,333. Pour une CE pondérée, somme w_y × perte / somme w_y sur lot, selon réduction choisie ; G07 détaillera. Si sampler donne à chaque image un poids 1/n_c, masse par classe n_c/n_c=1, probabilité théorique 1/3 chacune ; avec remise 90 tirages donnent en moyenne 30 par classe, pas exactement 30. Un n_c=0 interdit le calcul ; revoir admissibilité et tâche, pas inventer un label. Ne calculer poids qu'à partir du train autorisé. Les effectifs d'évaluation gardent leur distribution préspécifiée.

### 4.4 [E] Lots et volume

Pour N exemples et batch B nominal : q=floor(N/B), r=N mod B ; avec drop_last=false, L=q+1 si r>0 sinon q. Avec N=103,B=16 : 6 lots pleins, dernier de 7, 7 lots ; supprimer dernier perd 7 observations. Pour sampler avec remplacement, utiliser nombre de tirages S à la place de N. Taille tensor = produit des dimensions × taille dtype. Débit futur = exemples réellement traités / secondes écoulées, chronométrage après warm-up et environnement documenté, aucune valeur mesurée ici.

## 5. Dimensions, types et mémoire

| Étape | Forme | Type / règle |
|---|---|---|
| pixels source mono, exemple | [H,W] | dtype dépendant du décodage, G01/G03 |
| transformation déterministe | [224,224] si mono | recette candidate auditée ; garder géométrie dans preprocessing |
| image Dataset | [3,224,224] | torch.float32 CHW, fini, trois canaux selon recette |
| cible exclusive | [] | torch.int64, indice confirmé dans [0,K-1] |
| batch images | [B,3,224,224] | float32 |
| batch cibles | [B] | int64 |
| métadonnées | dict de listes de B strings | champs exacts §7 |
| future sortie modèle | [B,K] | logits ; K=3 seulement si cible exclusive validée |

Une entrée : 3×224×224=150528 valeurs ; ×4=602112 octets=0,57421875 Mio. B=16 : 9,1875 Mio ; B=32 : 18,375 Mio ; B=64 : 36,75 Mio. Cibles B=32 : 256 octets. Précharger 10 000 images transformées : 6 021 120 000 octets ≈ 5,608 Gio, hors overhead, originaux et métadonnées. Un original 3000×3000 uint16 occupe théoriquement 18 000 000 octets ≈17,17 Mio décodé ; intermédiaire float32 ≈34,33 Mio ; coexistence ≈51,50 Mio. Ne pas confondre avec taille compressée. Estimation grossière : W workers × P batches préchargés par worker × B × 602112 octets. W=2,P=2,B=16 → 36,75 Mio de tensors en file théorique, plus lot consommé 9,1875 Mio, tableaux de décodage, index répliqués, copies pinned et overhead. Pas une borne garantie ni mesure RAM. VRAM inclut activations/gradients/poids/optimiseur, pas seulement batch. AMP interne éventuelle G07 ; frontière Data float32 inchangée. 1 Mio=2^20 octets, 1 Gio=2^30 ; budget projet en Go décimaux selon G02.

## 6. Technologies sélectionnées et statut

Python 3.12 référence, PyTorch/torchvision 2.14/0.29 candidat, CPU même paire obligatoire ; secours 2.13/0.28 si incompatibilité prouvée ; Python 3.11 seulement repli contrôlé. Aucun lock résolu ni environnement testé. PyArrow/Parquet pour types et lecture sélective, Pandas/NumPy pour audit, scikit-learn pour méthodes groupées candidates, pydicom/Pillow et codecs ciblés selon G03 ; pytest pour tests. Pas de nouveau framework, base de données, DVC ou dépendance imposée. Documentation stable consultée peut correspondre à une autre version que la paire candidate : vérifier API et locks étape 10.

## 7. Entrées, sorties et contrats

Entrées M1 : Silver autorisé et audité, inventaire Bronze, droits actuels, preuves de groupes/doublons, configurations et mapping validés après audit réel, critères de population et protocole. Gold = schéma Silver complet + `dataset_release_id` string N, `split` string N, `split_version` string N, `preprocess_version` string N, `external_test_locked` bool N (ordre exact du contrat §8). Pour tout split utilisable : `quality_status=pass`, `label_status=confirmed`, `harmonized_label` non nul selon `class_order`, mapping validé identique à release, dimensions positives, AP/PA, population admissible, droits actuels et `exclusion_reason=[]`. `excluded` exige au moins un motif contractuel. Aucun champ nouveau. Gold externe verrouillé : true même pour ses exclusions ; interne false.

Interface constructeur conceptuelle (§9 du contrat) : `manifest_path`, `data_root`, `split`, `preprocess_config`, `release_metadata` (attestation pour train/val, global seulement évaluateur habilité). Les chemins sont relatifs POSIX privés à DATA_ROOT, résolution contrôlée. `__len__()` retourne N lignes utilisables du split. `__getitem__(i)` pour 0≤i<N retourne `(image,target,metadata)` ; index hors limites explicite. Metadata strictement : `image_id`, `source`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `split` (strings). Pas de path, hash, patient ID, étude ou labels bruts. La collation standard empile images et cibles et regroupe les métadonnées par champ. Les champs nécessaires de la vue : `image_id`, `source`, `image_path`, `source_sha256`, `file_size_bytes`, `harmonized_label`, `label_status`, `quality_status`, `exclusion_reason`, `dataset_release_id`, `split`, `mapping_version`, `split_version`, `preprocess_version`, `external_test_locked` ; projection conforme et attestée. Erreur → arrêt sûr, audit et révision si nécessaire, pas de zéro, skip ou remplacement arbitraire. Aucune lecture réseau implicite. La recette commune (G03/G10) n'est pas réimplémentée dans le Dataset. Géométrie gardée dans preprocessing, pas nouveau champ de metadata.

## 8. Chemins exacts du repository

| Chemin | Usage futur |
|---|---|
| `data/bronze/{rsna,chexpert,vindr_cxr,padchest}/<source_release>/` | originaux privés |
| `data/metadata/bronze_inventory.parquet`, `data/metadata/access_register.parquet` | inventaire, droits |
| `data/metadata/audits/`, `data/metadata/storage_budget.csv` | preuves, vues/attestations privées, budget |
| `data/silver/manifests/<revision>/manifest.parquet` | Silver |
| `data/gold/<dataset_release_id>/manifest.parquet`, `external_manifest.parquet`, `release.json`, `checksums.sha256` (même répertoire) | release privée |
| `data/cache/`, `data/tmp/` | temporaires bornés |
| `configs/data.yaml`, `configs/labels.yaml`, `configs/preprocess.yaml`, `configs/evaluation.yaml` | protocole versionné |
| `src/pneumovision/data/split.py`, `src/pneumovision/data/dataset.py` | allocation et lecture |
| `src/pneumovision/inference/preprocessing.py` | fonction partagée |
| `scripts/prepare_data.py`, `scripts/freeze_splits.py` | orchestration fine |
| `notebooks/02_data_quality.ipynb` | audit pédagogique privé autorisé |
| `tests/data/test_manifest.py`, `tests/data/test_splits.py`, `tests/data/test_pixels.py`, `tests/models/test_shapes.py`, `tests/integration/test_pipeline.py` | preuves futures |
| `docs/contracts/data_schema.md`, `docs/dataset_card.md` | contrat et documentation |

Aucun nouveau chemin canonique imposé, aucun fichier applicatif créé.

## 9. Procédure future par petites sous-étapes

Après validation de toute la préparation et droits effectifs :

1. M1 vérifie registre d'accès et permissions par usage (G02), tailles réelles, Silver et rapport QC (G03). Entrée non admissible → arrêt/exclusion documentée. Fixer périmètre de développement et externe réservé, respecter partitions officielles.
2. M1/M2 auditent définitions et cooccurrences sur développement autorisé ; proposent mapping et critères ; accord explicite, ordre des classes versionné, sinon pas de release opérationnelle. Évaluateur applique critères préfigés au test sans exposer ses cas.
3. M1 construit les composantes transitives ; conserve toutes occurrences, sélectionne au plus un représentant de cluster suivant droits et protocole, exclut conflits/risques irrésolus. Auditeur réservé traite chevauchements externes sans révéler détails.
4. M1 évalue faisabilité de stratification groupée sur périmètre interne contrôlé, propose ratios/tolérances après effectifs et droits ; M1/M2 approuvent. Attribuer chaque composante admissible à une partition, pas de réallocation sur résultats tests. Réserver tests. Consigner seed de référence 42 (contrat, candidate), ordre stable, méthode et versions ; pas de ratio fixé ici.
5. Construire candidat Gold à partir de Silver, vérifier invariants, comptes, versions, exclusions, source, splits. Choisir recette d'après train/val uniquement ; calculer statistiques apprises sur train. Versions approuvées et contrôles globaux avant gel. Aucun test ne pilote recette.
6. Évaluateur vérifie hashes, appartenance, indépendance et droits ; M1/M2 et revue M3 sécurité approuvent ; geler release, produire attestation et projection train/val sans droits sur tests. En cas d'échec, ne pas promouvoir.
7. M1/M2 préparent Dataset conceptuellement puis en réalisation par sous-étapes : vérifier vue et configuration ; indexer les lignes ; charger un exemple synthétique ; vérifier forme/type et erreur ; collation ; tester intégration. Aucun code fourni aujourd'hui.
8. Choisir DataLoader initial avec workers=0 Windows, batch candidat dimensionné ; train shuffle ou sampler ; val/tests exhaustifs ; vérifier reproductibilité et profil mémoire sur environnement autorisé ; augmenter workers seulement sur mesures. Pas de test externe pour tuning.
9. Documenter Dataset Card, bilan de comptes, limites et preuves d'accès. M2 reçoit uniquement vue et attestation, configs et agrégats permis. M3 reçoit documentation publique validée et exemples autorisés, jamais manifestes privés. Revue conjointe, test final après modèle gelé (G08).

## 10. Exercices corrigés (fictifs, sur papier)

**1 — Unité de split.** a,b même patient ; b,c doublon ; c,d même étude fiable ; e isolée. Peut-on mettre a train et d val ? Correction : non, composantes {a,b,c,d}, {e}. Si b,c doublons confirmés, un seul représentant utilisable parmi b,c ; cela ne supprime pas les autres liens de la composante.

**2 — Namespace.** RSNA patient « 17 », CheXpert patient « 17 » sans preuve commune. Correction : ne pas fusionner ; qualifier source ; rechercher preuve de filiation/doublons selon droits. Égalité textuelle ne démontre pas identité.

**3 — Groupe incertain.** 120 lignes dont 90 verified_patient, 20 study_only, 10 unknown. Correction : couverture 75 % ; ni 90 patients ni preuve d'indépendance complète. Les 30 autres sont exclues par défaut ; exception train sous conditions §8.1.1, pas val/test patient-indépendant.

**4 — Stratification.** Composantes indivisibles G1=4 A, G2=2 A+2 B, G3=3 B, G4=1 A. Total 7 A,5 B. Si exercice attribue G2 à val, 2 A/4=50 % vs 7/12=58,33 %, écart 8,33 points. Ratio val images 4/12=33,33 %, groupes 1/4=25 %. Ce n'est pas une recommandation de proportions. Ne pas déplacer une seule image de G1.

**5 — Fuite intersource.** Une occurrence interne est liée à un cliché externe réservé. Correction : évaluateur garde le test et retire toutes occurrences développement concernées avant gel ; conserve preuve privée, pas de détails transmis à M2. Pas de partage physique entre domaines.

**6 — Comptes Gold.** Interne fictif : 500 train, 90 val, 110 test_internal, 30 excluded. Externe : 80 test_external, 5 excluded. Correction : 730 lignes internes, 85 externes, 780 utilisables au total, 35 exclusions. Ces comptes sont visibles uniquement dans l'espace habilité, pas dans la vue M2 ; vue train/val 590 lignes si toutes autorisées.

**7 — Lots.** N=103, B=16. Correction : 7 lots dont dernier de 7, image dernier [7,3,224,224], cible [7]. Évaluation conserve les 103. `__len__` Dataset=103, nombre de lots DataLoader=7 dans ce cas.

**8 — Pondération.** Train A=60,B=30,C=10. Correction : w=100/(3n), soit 0,556/1,111/3,333 ; sampler inverse donne masses identiques en théorie, pas d'assurance d'un lot équilibré. Ne pas calculer avec test.

**9 — Tenseurs.** B=8, images float32. Correction : 8×3×224×224=1 204 224 valeurs, 4 816 896 octets=4,59375 Mio ; cibles int64 64 octets. Une cible scalaire n'est pas `[K]` one-hot.

**10 — Préchargement.** 10 000 images transformées, RAM disponible 4 Gio. Correction : ~5,608 Gio de pixels seuls, donc impossible en préchargement global ; lecture paresseuse, cache borné, mesure de l'index et temporaires.

**11 — Workers.** 2 workers, 2 lots préchargés chacun, B=16. Correction : 4×9,1875=36,75 Mio de tenseurs en file, + lot consommé + autres buffers ; ce n'est pas la RAM réelle. Commencer workers=0, mesurer.

**12 — Attestation.** Vue train/val hash identique, mais permission expirée. Correction : refuser ; intégrité ne vaut pas autorisation. Si M2 demande hashes de tests pour contrôler la release, refuser et s'appuyer sur preuve de l'évaluateur.

**13 — Reproductibilité.** Même seed, nouvel ordre de lignes et nouvelle version de librairie. Correction : pas de garantie de même split/batch ; figer ordre, versions, paramètres et manifeste, enregistrer environnement et RNG. Réutiliser allocation gelée plutôt que recalculer.

**14 — Classe absente.** Après groupement, classe C absente de val. Correction : avant gel, évaluer une allocation groupée différente selon critères de développement ; si impossible, rapporter limite/revoir tâche sur avenant. Ne pas emprunter d'exemples au test réservé ; métrique non définie à signaler (G08).

**15 — Échec de lecture.** Fichier correct hier, hash aujourd'hui différent. Correction : arrêt du lot/run et audit privé, pas de substitution, récupération autorisée et vérification ; nouvelle release si contenu gelé change.

## 11. Questions de maîtrise

Sans corrigé : 1) distinguer image/étude/patient/composante ; 2) pourquoi splitter avant augmentation ? 3) pourquoi val n'est pas test ? 4) différence stratification/équilibrage ? 5) quel rôle de `external_test_locked` ? 6) pourquoi attestation authentifiée ? 7) différence Dataset et DataLoader ? 8) quelles formes et dtypes ? 9) pourquoi seed insuffisante ? 10) comment calculer mémoire des files de prefetch ? 11) quand exclure un groupe incertain ? 12) que montrer à M3 ? Preuve future : expliquer à un équipier et résoudre les exercices sans aide, puis valider les tests synthétiques en réalisation. Aucun seuil pédagogique imposé au projet.

## 12. Commandes futures — ne pas exécuter maintenant

Après préparation validée et autorisation, depuis racine dépôt, environnement vérifié étape 10 : Windows CMD `cd /d C:\\chemin\\PneumoVision-AI`, `python --version`, `python -m pytest tests/data/test_splits.py`, `python -m pytest tests/data/test_manifest.py tests/models/test_shapes.py`. `python scripts/prepare_data.py --help` et `python scripts/freeze_splits.py --help` uniquement après implémentation de ces scripts ; arguments exacts à définir en réalisation. Colab/Kaggle : seulement environnement et données autorisés, même commit/lock et montages privés isolés ; commandes futures `!python -m pytest tests/data/test_splits.py` sur fixtures synthétiques, pas d'import de test réservé dans un notebook train. Pas de commande d'acquisition ni d'installation ici. Docker web/api n'est pas le runtime de formation ; pas de données Gold dans contexte/image Docker. Aucun de ces exemples n'a été exécuté.

## 13. Tests futurs (non exécutés)

Fixtures synthétiques uniquement pour tests unitaires initiaux ; aucune donnée réelle exigée. Preuves futures : résultat pytest réel, commit, profil OS, version, rapport d'audit privé et résumé expurgé. Les tests globaux sont exécutés seulement par personne habilitée.

| ID | Test / chemin | Assertion attendue |
|---|---|---|
| S01 | test_manifest | Gold respecte Silver + 5 champs, types/nullabilité exacts |
| S02 | test_manifest | usable implique qualité/label confirmés, droits, AP/PA, population, versions et exclusion vide |
| S03 | test_manifest | excluded exige motif et n'est jamais chargé |
| S04 | test_manifest | chemins relatifs sûrs, traversal et lien hors racine refusés |
| S05 | test_splits | intersections image_id vides entre splits |
| S06 | test_splits | liens patients/études/doublons transitifs indivisibles |
| S07 | test_splits | namespace source distinct sans preuve intersource |
| S08 | test_splits | au plus un représentant par cluster confirmé |
| S09 | test_splits | cluster touchant test → aucun développement |
| S10 | test_splits | groupement incertain exclu sauf exception train conforme |
| S11 | test_splits | VinDr entier hors développement, NIH non externe |
| S12 | test_splits | externe jamais dans manifeste interne même excluded ; verrou correct |
| S13 | test_splits | comptes de lignes et groupes cohérents, écarts de stratification documentés |
| S14 | test_splits | même entrée ordonnée, seed/config/version → allocation attendue sur fixture |
| S15 | test_manifest | mapping pending / release draft refusés pour entraînement |
| S16 | test_manifest | digest global invalide détecté par évaluateur |
| S17 | test_manifest | Plan C : externe absent, deferred, hash null |
| S18 | test_pipeline | vue modifiée / attestation non authentifiée / droit expiré refusés |
| S19 | test_pipeline | projection conforme et exhaustive autorisée, aucun split réservé ni champ interdit |
| S20 | test_pipeline | compte train ne peut lire originaux/manifests/caches/logs/audits réservés (contrôle ACL réel) |
| S21 | test_shapes | len exact, index invalide explicite, triplet avec metadata exacte |
| S22 | test_shapes | image float32 CHW finie, cible scalaire int64 dans ordre approuvé fictif |
| S23 | test_shapes | batch et dernier lot de tailles attendues, évaluation exhaustive |
| S24 | test_pixels | recette déterministe hors train, augmentation train seule ; stats apprises train |
| S25 | test_pipeline | lecture paresseuse, pas de réseau ni pixels chargés globalement |
| S26 | test_pipeline | hash ou décodage invalide → arrêt, pas de skip/substitution |
| S27 | test_pipeline | cache invalidé si source/recette change, séparation d'accès |
| S28 | test_pipeline | reproductibilité contrôlée avec workers et RNG sur profil vérifié |

Tests conceptuels seulement ; noms de fonctions et fixtures à définir en réalisation. Aucun résultat, benchmark ou taux de réussite affirmé.

## 14. Erreurs fréquentes et résolution future

| Symptôme | Cause plausible | Action |
|---|---|---|
| classes absentes | groupes rares / labels non comparables | audit avant gel, revoir développement, documenter métriques non définies |
| score artificiellement haut | fuite patient, source ou duplication | suspendre revendication, audit et nouvelle release si nécessaire |
| batch shape incohérente | resize/layout non conforme | vérifier recette et forme avant collation |
| dtype cible float | cast Pandas nullable ou transformation | refuser null/float, contrôler int64 après validation |
| RAM saturée | preload, workers multiples, prefetch/cache | workers=0, réduire batch, mesurer ; ne pas réduire test selon résultats |
| DataLoader bloqué Windows | spawn, objet non sérialisable | point d'entrée protégé, fonctions top-level et test profil ; pas de CUDA worker |
| accès refusé | droit/ACL expiré ou montage absent | arrêt, revoir autorisation ; jamais bypass |
| digest différent | modification ou réécriture | vérifier provenance, nouvelle version si gel modifié |
| ordre variable | RNG, workers, ordre source | versions, ordre stable, générateurs et journal ; réutiliser split figé |

## 15. Optimisation stockage, RAM, CPU et GPU

Budget 0 DH et 100 Go : 65 Bronze/archives, 3 manifestes/audits (vues comprises), 7 cache, 7 artefacts IA, 8 Python, 7 Docker, 3 réserve ; alertes 80/90/100 Go selon registre. Ne pas copier les pixels pour matérialiser Gold ; ne pas dupliquer par notebook, cloud ou Docker. Lire colonnes et lots Parquet utiles uniquement sur fichier déjà autorisé ; pour l'accès aléatoire du Dataset, index de métadonnées compact, éviter listes Python géantes répliquées par workers ; mesurer. Cache déterministe optionnel, clé `source_sha256` + version/paramètres preprocessing + domaine d'accès, pas d'augmentation aléatoire cachée, invalidation/purge ; 7 Go max pour cache. Décoder en CPU, transférer lot au GPU dans boucle IA. `num_workers=0` point de départ Windows ; augmenter progressivement sur mesure CPU/RAM/I/O, éviter surabonnement threads. `prefetch_factor` uniquement avec workers>0 ; persistent_workers garde processus et mémoire ; `pin_memory` conditionnel GPU, peut accroître RAM, transfert non bloquant à mesurer. Ne pas activer toutes optimisations par défaut. Profil CPU obligatoire ; GPU local admissible, Colab/Kaggle si droits, quotas et isolation.Sinon, utiliser le CPU, adapter la taille des batches et réduire raisonnablement le sous-ensemble d'entraînement. Toute bascule A→B ou A/B→C exige le respect des critères de l'étape 03 §5, l'examen des alternatives, les preuves nécessaires et l'accord de l'équipe. Conserver le test externe admissible et l'évaluer par petits lots si nécessaire. Aucune bascule ne peut être décidée à partir des performances du test. Mesurer temps/lot, débit, pic RSS/VRAM, espace cache, erreurs, configuration et nombre d'exemples ; aucune valeur mesurée aujourd'hui.

## 16. Sécurité, droits, biais et reproductibilité

[E] G02 et contrat §5 : statut administratif et accès effectif distincts ; vérifier chaque permission (acquisition, retention, training, evaluation, partage/cloud/dérivés/publication) à chaque usage. Aucune donnée privée ni identifiant brut, secret, chemin ou hash réservé dans Git/logs/UI ; pas de stockage de tests en cloud train. L'indépendance réelle nécessite preuve, pas seulement absence de doublons connus. Dataset adulte frontal AP/PA ; population, annotation, source, projection et appareils peuvent induire biais ; métriques image-level ne sont pas patient-level. Aucun diagnostic ni généralisation externe revendiquée sans test admissible. Grad-CAM non localisation validée.

[E] Reproductibilité : enregistrer commit, versions Python/torch/torchvision/Arrow/codecs, profil matériel/OS, configs et snapshots hashés, release/split/mapping/preprocess, seed (42 référence documentaire), ordre de lignes, règles d'arrondi, générateur sampler et seeds workers Python/NumPy/PyTorch, politiques d'augmentation, batch/worker/drop_last, déterminisme et exceptions. La seed ne garantit pas résultats identiques entre versions/matériels ; documenter tolérances futures et compromis performance. Préserver affectation gelée plutôt que recalculer. Pas de modification silencieuse des fichiers gelés.

## 17. Livrables et critères d'acceptation

Documentaire maintenant : ce guide 20 rubriques, exercices, tests non exécutés, interface conforme au contrat, ratios/mapping ouverts, plans et limites, bilan bloc ci-dessous. Opérationnel futur : M1 fournit Silver audité, Gold figé et contrôlé en espace habilité, vue train/val attestée, protocole et configs autorisés, preuves droits/indépendance, tests Dataset et budget mesuré ; M2 valide triplet et lots ; M3 valide frontière de diffusion. Pas de livraison opérationnelle sans gates. Dataset Card `docs/dataset_card.md` à produire en réalisation :

| Section future | Contenu attendu (pas de valeur inventée) |
|---|---|
| Identité | nom cible, release réelle, date, responsables, statut |
| Finalité | recherche non clinique, adulte AP/PA, usages exclus |
| Provenance | sources/releases et filiation, droits et attribution |
| Composition | effectifs autorisés par source/classe/split, groupes et couverture, exclusions et données manquantes |
| Annotation | définitions auditées, provenance, incertitudes, mapping/version et ordre réellement approuvés |
| Préparation | QC, transformations et versions, duplications/groupement, sélection et limites |
| Partitions | méthode, seed, règles et indépendance, plan réel A/B/C, test externe différé si C |
| Risques | biais, incertitude patient, dérive, limites de généralisation |
| Reproduction | commit, environnement, versions, références de preuves accessibles selon droits |
| Publication | revue des droits code/métriques/poids/exemples ; aucune information réservée avant autorisation |

Une version publique de la Card est expurgée et revue : pas de détail test réservé, chemins, identifiants ou données non autorisées. Avant évaluation finale, M2 n'obtient que les agrégats train/val autorisés. Card et métriques ne prouvent pas un diagnostic.

## 18. Replis et extensions

P0 : pipeline logique, contrôles droits/qualité, groupes, séparation réelle, Dataset et lots, tests futurs, Card, test interne valide. Externe objectif scientifique conditionnel : A si complément et externe admissibles ; B si complément non admissible mais externe admissible ; C si externe indisponible, expliciter « généralisation externe non évaluée ». Si RSNA non admissible, arrêt expérimental et fixtures synthétiques techniques seulement, pas de MVP IA fonctionnel prétendu. P1/A : comparaison de samplers, optimisations mesurées, analyses exploratoires préspécifiées et autorisées ; pas d'extension qui retarde P0. DVC/MLflow facultatifs après MVP. Aucun changement de plan ou de tâche sans accord et registre si nécessaire.

## 19. Ressources officielles vérifiées

Recherche documentaire le 27 novembre 2026 ; pages/extraits officiels consultés, pas de téléchargement de dataset, ni test des API. Documentation stable peut évoluer ; version exacte à vérifier étape 10.

| Priorité | Référence directe | Passage utile |
|---|---|---|
| E | [PyTorch — torch.utils.data](https://docs.pytorch.org/docs/stable/data.html) | map-style datasets, sampler, collation, DataLoader et multiprocessing |
| E | [PyTorch — Datasets & DataLoaders](https://docs.pytorch.org/tutorials/beginner/basics/data_tutorial.html) | custom dataset et parcours des minibatches |
| E | [scikit-learn — StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html) | groupes non chevauchants et approximation des proportions |
| E | [scikit-learn — GroupShuffleSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html) | taille exprimée en groupes, splits candidats |
| E | [scikit-learn — Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) | distinction stratification et groupement |
| E | [Apache Arrow — ParquetFile](https://arrow.apache.org/docs/python/generated/pyarrow.parquet.ParquetFile.html) | iter_batches et projection colonnes |
| A | [PyTorch — CUDA semantics](https://docs.pytorch.org/docs/stable/notes/cuda.html) | mémoire pinned et transfert CPU/GPU |
| A | [PyTorch — Data Loading Optimization](https://docs.pytorch.org/tutorials/intermediate/intermediate_data_loading_tutorial.html) | workers, prefetch et mesures ; optimisations avancées non imposées |

La page PyTorch Reproducibility `https://docs.pytorch.org/docs/stable/notes/randomness.html` a redirigé lors de la consultation ; pas comptée parmi les références vérifiées de fond ici. Les éléments RNG sont aussi abordés par la documentation DataLoader consultée. G01/G02/G03 restent propriétaires des références médicales, juridiques et de preprocessing. Les exemples numériques sont originaux et pédagogiques.

## 20. Prompt de future session d'apprentissage et réalisation G04

> Après validation complète de la préparation et des droits, accompagne M1/M2 dans G04, un bloc à la fois. Reprends le contrat Data V1.1, les décisions et le profil vérifié. Commence sur papier avec des groupes transitifs fictifs, puis questions/exercices corrigés ; utilise ensuite uniquement des fixtures synthétiques pour implémenter et tester le bloc autorisé. Fais valider chaque sous-étape : groupes, split, release, attestations, Dataset, collation et budget. Ne lis aucun test réservé pour optimiser. Ne fige mapping et ratios qu'après audit et accord. Explique chaque entrée/sortie et dimension, commandes Windows/Colab/Kaggle pertinentes, erreurs et preuves réelles. Documente la Card, les fichiers modifiés et le bilan. Attends la revue M1/M2/M3 avant transfert opérationnel.

---

## Bilan documentaire du bloc Medical Data Engineering (annexe de clôture documentaire validée)

| Livrable | État |
|---|---|
| G01 imagerie/DICOM | V1.0 validée par la porteuse |
| G02 accès/licences | V1.0 validée par la porteuse |
| Contrat Data | V1.1 validée par la porteuse |
| G03 qualité/preprocessing/annotations | V1.0 validée par la porteuse |
| G04 splits/Dataset Builder | V1.0 validée par la porteuse |

Quatre guides rédigés et validés sur quatre pour le bloc ; contrat Data V1.1 validé. Bilan préparé dans cette annexe pour ne pas imposer un nouveau chemin de dépôt. Bloc Data documentaire clôturé par validation explicite de G04 et de la clôture par la porteuse ; revue commune M1/M2/M3 encore à consigner. Aucun dataset, code, test, mesure ou entraînement produit. Les preuves futures sont : droit effectif, inventaire et audit QC, mapping audité, groupement/indépendance, choix A/B/C, budget réel, Gold gelé, vue attestée, tests synthétiques puis opérationnels, Card autorisée. Les éventuels écarts doivent être tracés. Contrôle environnement étape 10, audit 11, confirmation J1. Le transfert documentaire vers IA comprend contrat, dimensions et conventions, pas de pixels ni de test réservé. En réalisation, M1 livre les artefacts autorisés après gates ; M2 ne sélectionne pas sur test ; M3 contrôle les droits de diffusion.

### Progression et bilan historique de la rédaction S6.5

Index 1/1 validé, guides 4/15 rédigés et 3/15 validés, contrats 1/3 rédigé et validé par la porteuse ; total 6/19 rédigés, 5/19 validés. Préparation globale 5/11 (45,5 %). G03 finalisé, G04 ajouté, STATUS actualisé ; DECISIONS inchangé (38). Aucun test technique. Références contractuelles locales et extraits officiels vérifiés ; compatibilité effective non démontrée. Git réel non inspecté. Les méthodes d'allocation/pondération et valeurs d'exercices sont candidates ou fictives, pas des décisions ratifiées. G05 non commencé.

### Prompt de transition vers Medical AI Engineering — référence historique, à utiliser uniquement dans une nouvelle discussion

> Je valide définitivement `docs/guides/G04_splits_dataset_builder.md` V1.0 sur le plan documentaire. Fournis sa version finale validée et consigne la clôture documentaire du bloc Medical Data Engineering, sans prétendre que les données ont été acquises ou les tests exécutés. Prépare uniquement S6.6 — G05, `docs/guides/G05_pytorch_cnn_baseline.md`. Consulte les 38 décisions, étapes 01–05 validées, index V1.1, G01–G04 et contrat Data V1.1. Respecte les 20 rubriques. Réutilise le triplet Dataset et les lots de G04 sans répéter la théorie ; approfondis tenseurs, convolution, padding, stride, pooling, activation, pooling global, logits, CrossEntropy, forward/backprop, gradients, nombre de paramètres et dimensions couche par couche du CNN de référence à trois blocs. Distingue essentiel/facultatif, propose architecture et exemples fictifs sans figer mapping ni hyperparamètres avant audits. Fournis exercices corrigés, ressources PyTorch officielles vérifiées, tests futurs, critères, limites, Markdown et prompt G06 ; actualise STATUS, DECISIONS inchangé sauf décision explicitement approuvée. G05/G06 alimentent le futur contrat IA ; ne le rédige pas maintenant. Aucune installation, acquisition, implémentation ou exécution technique. Attends ma validation avant G06.


### Validation finale et clôture documentaire

G04 V1.0 et la clôture documentaire du bloc Medical Data Engineering sont explicitement validés par la porteuse du projet. Les quatre guides et le contrat Data sont donc validés (5/5 livrables du bloc). Le contenu pédagogique est conservé ; seules les mentions de statut et de clôture sont actualisées. La revue individuelle M1/M2/M3 reste à consigner. Aucun dataset constitué, mapping définitif, accès effectif, test technique ou capacité matérielle n’est attesté. G05 reste non commencé dans cette discussion ; ouverture d’une nouvelle discussion Medical AI Engineering sur instruction explicite uniquement.

# 03 — Catalogue et sélection des datasets | PneumoVision AI

**Version :** V1.1 finale — validée sur le plan documentaire — **27 novembre 2026**  
**Chemin cible dans Git :** `docs/preparation/03_catalogue_datasets.md`  
**Phase :** préparation, étape 3/11 ; **aucune acquisition, installation, exécution, mesure locale ou expérience réalisée**.  
**Finalité :** proposer un protocole documentaire de sélection, non autoriser à lui seul l'exploitation des images.

## 0. Référentiel, divergences et statut des validations

**Documents consultés :** `PROJECT_INSTRUCTIONS.md`, dossier de conception V3 (notamment p. 2–5, 9–13), `DECISIONS.md`, `STATUS.md`, `00_roadmap.md`, ancienne copie de `01_conception_fonctionnelle.md`, et **`02_architecture_technique.md` V1.1 finale retrouvée dans la bibliothèque ChatGPT**. La présente responsable déclare les étapes 1 V1.1 et 2 V1.1 validées ; l'architecture finale consultée confirme sa validation le 27/11/2026.

**Problème de référence non résolu :** la copie jointe de `01_conception_fonctionnelle.md` porte « proposition à valider », et les copies jointes de `DECISIONS.md` et `STATUS.md` sont anciennes ; **la copie exacte Git de la conception V1.1 validée et les registres Git mis à jour ne sont pas disponibles**. `02_architecture_technique.md` V1.1 finale a été consulté dans la bibliothèque, mais **n'est pas joint comme fichier monté dans la session**. Aucun de ces documents n'est remplacé ici. La responsable a explicitement validé l'étape 3 V1.1 sur le plan documentaire le 27/11/2026 ; cette validation ne lève pas les conditions techniques et juridiques. **Action de synchronisation ultérieure :** réimporter les versions Git authentiques, comparer les différences et ne fusionner qu'après revue. L'ancien F01 « DICOM P0 » et F02 « contraste P0 » diffèrent des priorités clarifiées dans l'architecture V1.1 (PNG/JPEG P0, DICOM UI P1, visualisation/zoom P0, contraste avancé P1) ; l'architecture demande un avenant si la conception Git persiste à les classer P0. Ce sujet n'est **pas arbitré** à l'étape 3.

**Décisions immuables ici :** D01–D10 inchangées ; A02-01 monolithe modulaire Data/IA hors ligne ; A02-02 runtime limité sans DB/queue ; A02-03 artefacts immuables ; A02-04 mise en ligne conditionnelle et Docker local obligatoire en secours ; A02-05 test externe gelé et non utilisé pour sélectionner ; A02-06 mocks interdits en release/métriques authentiques ; A02-07 contrats provisoires. D03 = objectif multisource conditionnel et source indépendante ; D04 = classes non figées ; D05 = Bronze/Silver/Gold **sans copies systématiques** ; D10 = recherche non clinique et droits stricts. **Aucun nouvel ID D ou A02 attribué.**

**Convention de preuve** : [OFF] caractéristiques annoncées par éditeur/plateforme, [EST] calculs conditionnels de planification, [À-VÉRIFIER] accès, droits ou propriété non attestés, [NON-EXÉCUTÉ] aucune vérification par compte utilisateur / fichiers locaux. Vérification des pages publiques réalisée le **27/11/2026** ; dates propres aux releases précisées ci-dessous. Une URL consultable n'atteste pas l'accès authentifié. Les sources sont référencées par [S#] en fin de document.

## 1. Comparaison structurée et datée des sources

| Collection et provenance [OFF] | Volume public annoncé — **pas le nombre utilisable** | Projections, formats, labels | Place dans MVP et obstacle principal |
|---|---|---|---|
| **RSNA Pneumonia Detection Challenge 2018**, radiographies issues du **NIH ChestX-ray8 / NIH Clinical Center (États-Unis)** ; annotations ajoutées par radiologues [S1–S3] | **30 000 clichés frontaux** ; **16 248 PA / 13 752 AP** selon fiche RSNA ; fiche mentionne **4 527 en test** (des publications décrivent d'autres découpages historiques : ne pas les confondre). Nombre de clichés d'entraînement effectivement accessibles avec étiquettes = **inconnu jusqu'à inventaire des fichiers et CSV** | PNG NIH convertis en **DICOM** ; classes de challenge **Lung Opacity**, **Normal**, **No Lung Opacity / Not Normal** ; boîtes pour opacités suspectes de pneumonie ; présence de splits et labels de challenge à vérifier. **« No Lung Opacity / Not Normal » peut avoir une autre opacité** non suspecte de pneumonie [S2, S4] | **Principale source d'entraînement proposée**. Le « négatif RSNA » ne signifie pas absence de toute opacité, et les labels du test de compétition ne sont pas garantis accessibles. **NIH n'est pas externe** à RSNA. |
| **CheXpert**, Stanford Health Care (États-Unis), examens 2002–2017, patients hospitalisés/ambulatoires [S5–S7] | **224 316 images / 65 240 patients**, ensemble total publié ; images frontales et latérales, plusieurs examens/vues possibles par patient ; **nombre de frontales adultes éligibles inconnu** | Images radiographiques distribuées via plateforme Stanford (représentations JPG dans le corpus historique ; vérifier le package et résolution disponibles) ; 14 observations extraites des **rapports** par règles NLP, valeurs **1 positive / 0 négative / −1 incertaine / vide non mentionnée** ; annotations expert distinctes sur petits ensembles d'évaluation | **Complément d'entraînement candidat**, sous-ensemble frontal, seulement si label mapping défendable ; **CheXpert possède une colonne Lung Opacity, mais sa définition n’est pas identique à RSNA**. Conditions d'accès Redivis/Stanford à confirmer. |
| **VinDr-CXR v1.0.0**, deux hôpitaux du Vietnam (H108 et HMUH), adultes [S8–S10] | **18 000 images PA publiées** (15 000 train, **3 000 test**), extraites de >100 000 images collectées ; **18 000 annoncées ≠ fichiers effectivement autorisés/obtenus** | **DICOM**, 17 radiologues ; **22 labels locaux** avec boîtes et **6 labels globaux**, dont *Lung opacity*, *No finding*, *Consolidation*, *Pneumonia* ; labels train de 3 lecteurs, test à consensus de 5. Identifiants SOP pseudonymisés ; **patient ID non garanti exploitable** | **Réserve exclusive proposée pour test externe** : **partition officielle test 3 000**, avec examen de l'éligibilité. **Ne télécharger/utiliser aucune image VinDr pour entraîner ou valider** dans ce protocole. Accès PhysioNet credentialed avec formation et DUA. |
| **PadChest**, Hospital San Juan de Alicante / BIMCV (Espagne), 2009–2017 [S11–S12] | **>160 000 images / ~67 000 patients** ; chiffres descriptifs publiés, pas un inventaire local. **1,02 TB** annoncés pour le package complet par BIMCV (unité affichée par source, volume non mesuré) ; **échantillon 167 MB** affiché | Plusieurs vues (six positions), modalités/métadonnées DICOM recensées ; annotations multilibellés en espagnol : **174 constatations**, 19 diagnostics différentiels, 104 localisations ; **27 %** des rapports annotés manuellement, reste automatiquement | **Alternative externe conditionnelle** si VinDr impossible, **jamais ajouté silencieusement**. Dataset complet hors budget 100 Go ; sous-ensemble seulement si autorisé et sélection auditée. Accès par demande formelle, interdiction de redistribuer. |
| **MIMIC-CXR v2.1.0**, Beth Israel Deaconess (États-Unis), version du 23/07/2024 [S13] ; **MIMIC-CXR-JPG v2.1.0**, version 2024 [S14] | **377 110 images / 227 835 études** (DICOM) ; variante JPG : **377 110 images**, 227 827 rapports étiquetés ; **pas** un nombre de patients | Vues frontales + latérales, DICOM / JPG ; textes et labels structurés dérivés des rapports, incertitudes ; patient/study IDs pseudonymisés dans métadonnées de version | **Extension ou alternative conditionnelle**, pas nécessaire au MVP ; accès PhysioNet avec DUA/formation ; corpus complet trop lourd pour budget ciblé et temps court. Les variantes DICOM et JPG représentent les **mêmes cas** : pas deux sources indépendantes. |
| **NIH ChestX-ray14**, NIH Clinical Center (États-Unis), origine de RSNA [S1–S3] | **112 120 images** historiquement publiées (fiche RSNA arrondit à 112 000) ; chiffres/version à confirmer sur package retenu | PNG, frontal, labels rapport/NLP faibles ; identifiants patients proposés dans métadonnées NIH | **No-Go comme test externe** face à RSNA : chevauchement de provenance assuré. Pas de fusion innocente avec RSNA. |
| **Kermany/Pediatric CXR**, source hospitalière pédiatrique (Guangzhou, Chine), Mendeley [S15] | **5 856 images** usuellement citées pour package v2 ; nombre par split et disponibilité à confirmer | JPEG, pédiatrique, étiquettes *Normal/Pneumonia* | **No-Go pour fusion ou validation de population adulte** ; comparaison pédagogique séparée possible hors objectif. |

**Population** : RSNA, CheXpert et VinDr sont des radiographies cliniques, mais l'existence d'un champ âge ou d'un filtre « adulte » ne prouve pas que tous les fichiers utilisables sont adultes. Appliquer et décrire la règle d'âge **après** vérification des métadonnées et de leurs qualités ; âge manquant = statut distinct. VinDr décrit explicitement des « adult cases ». AP/PA à conserver comme facteurs de domaine, pas à confondre avec la projection latérale. **Répartition sexe/âge, appareils, centres, prévalences et qualité des métadonnées** : non auditées localement ; pas de représentativité affirmée.

### 1.1 Accès effectif et droit d'utilisation — matrice conservatrice

| Source | Conditions officielles publiques au 27/11/2026 | **Accès effectif équipe** | Redistribution images / annotations | Hébergement et poids dérivés |
|---|---|---|---|---|
| **RSNA** | [S2, S3] page RSNA et termes d'attribution : usages académiques/éducatifs **et commerciaux ou non commerciaux** sous obligations, notamment attribution et absence de réidentification ; accès historique Kaggle soumis aussi à ses **Competition Rules** [S16] ; la fiche de description RSNA emploie également « non-commercial », **incohérence apparente entre documents** | **Non testé / aucune acceptation Kaggle attestée** | Termes RSNA envisagent le partage avec attribution ; **vérifier version précise, héritage NIH, règles Kaggle et contenu redistribué avant publication**. Ne pas assimiler droit de citer à droit de publier tous les fichiers | **Modèle/poids publiables : non établi pour l'ensemble de la chaîne**. Démo publique sans images sources avant revue juridique et sécurité ; obtenir confirmation écrite si doute sur conflit de termes |
| **CheXpert** | [S5–S7] AIMI/Stanford via Redivis ; AIMI indique **recherche non commerciale** gratuitement sous conditions spécifiques ; usage commercial requiert licence dédiée. La fiche de dataset affiche une rubrique « License » sans texte exploitable dans la page consultée | **Non testé**, ni accès Redivis ni acceptation de terms enregistrés | **Non présumée autorisée** ; lire l'accord exact présenté lors de l'accès, consigner sa version | Déploiement sur cloud tiers, partage de dérivés et poids : **à demander/valider explicitement** suivant accord exact |
| **VinDr-CXR** | [S8–S10] **PhysioNet Credentialed Health Data License / DUA 1.5.0**, formation CITI **Data or Specimens Only Research** et compte credentialed ; scientifique légal seulement ; **ne pas partager l'accès** | **Non testé**, autorisation individuelle non attestée | **Non**, sauf autorisation expresse applicable ; ne pas partager fichiers ou credentials au sein de l'équipe sans accès individuel autorisé | **Aucune publication publique des images** ; poids et cloud : **validation contractuelle explicite nécessaire**, car l'accord cité ne constitue pas à lui seul une licence générale de redistribution de modèles |
| **PadChest** | [S11–S12] accès complet par demande formelle ; **Research Use Agreement** : recherche, pas de vente, approbation requise pour non-académique ; **interdit publication/distribution de copies sans accord écrit** ; partage du lien de téléchargement limité | **Non testé**, aucune réponse d'équipe BIMCV | **Interdite sans autorisation écrite** | Conditions suggèrent de partager code/poids des travaux publiés, mais ce n'est **pas** un blanc-seing pour les usages dérivés, données ou démo ; demander validation si diffusion prévue |
| **MIMIC-CXR / JPG** | [S13–S14] PhysioNet credentialed, DUA, formation ; recherche, non-partage, sécurité des données | **Non testé** | **Non partageable** | Stockage cloud tiers et publication de poids à vérifier selon DUA et politiques institutionnelles |

**Règle de diffusion** : conserver `data_access_decision` et `release_permissions` **par source et version** (research_use / local_storage / cloud_processing / public_examples / redistributable_labels / model_weights_publication / commercial_use, avec *yes/no/unknown* et référence contractuelle). **unknown = non autorisé** jusqu'à confirmation. Pour une démo en ligne, seules images de démonstration explicitement autorisées, ou illustrations originales ; pas de requêtes identifiantes ou d'accès public à un entrepôt de patients. Les poids ne sont pas automatiquement libres sous prétexte d'avoir été entraînés.

### 1.2 Démarches administratives préliminaires autorisées, sans téléchargement actuellement

1. **Responsable données (M1) / RSNA :** lire page RSNA, « Terms of Use and Attribution », règles Kaggle et descriptions de stage 2 ; créer/se connecter au compte Kaggle lors des vérifications administratives, accepter les règles si compatibles ; relever liste/tailles réelles des objets, CSV de labels, noms des splits, distinction train/test, image IDs, coûts d'archives et disponibilité des étiquettes. Consigner date, URL, texte de licence/attribution et éventuel conflit [S1–S3, S16]. **Pas d'acquisition tant que les droits ne sont pas levés.**
2. **M1 / Stanford :** suivre le bouton « Download here » de CheXpert vers le canal actuel Stanford/Redivis ; lire le DUA/conditions spécifiques **au moment de la demande** ; déterminer si sous-ensemble sélectionné, stockage local, cloud et modèle dérivé sont permis ; demander attestation écrite si ambigu, vérifier accès réel et inventaire ultérieurement [S5–S7].
3. **M1 (et chaque utilisateur habilité) / PhysioNet :** créer compte individuel ; compléter l'identification et formation requise (CITI), demander **credentialed access**, accepter la DUA de VinDr **sans partager les identifiants**, attendre l'approbation ; vérifier que les fichiers test 3 000 + annotations consensus sont réellement accessibles, et existence/qualité d'identifiants patient [S8–S10]. Ne pas exposer les fichiers à ChatGPT, au GitHub public ou à un cloud non autorisé.
4. **En parallèle, sans attendre un blocage VinDr**, M1 contacte BIMCV via PadChest, formalise question scientifique et volume nécessaire, demande autorisation d'accès à un sous-ensemble et confirmation des droits/localisation, puis seulement après accord étudie faisabilité [S11–S12]. MIMIC-CXR-JPG est une autre option **nécessitant une nouvelle décision de source externe** [S14].
5. **Tous :** consigner dans un registre local `access_register` : date de demande, version, utilisateur autorisé (sans secrets), DUA, droit de partage interne, stockage/hébergement, expiration, statut **requested/approved/denied/not_requested**, justificatif conservé hors dépôt public. **Statut actuel pour toutes : `not_verified`; aucune autorisation n'est déduite d'une page web.**

## 2. Plan principal : PneumoVision-CXR multisource *conditionnel*

**Hypothèse d'expérience E4, à approuver après audit (pas une sélection exécutable aujourd'hui) :**

- **Entraînement/validation/test interne** : RSNA comme référence, plus **un sous-ensemble CheXpert frontal adulte** dont les labels respectent une définition commune prouvée. Envisager d'abord une expérience RSNA seule E1–E3 sur un protocole identique ; comparer ensuite E4 avec tailles/échantillonnage et évaluation interne identiques. CheXpert ne se fusionne pas s'il ne permet pas la cible.
- **Test externe *entièrement isolé*** : **VinDr-CXR**, source vietnamienne distincte des sites RSNA/Stanford, **partition officielle test consensus 3 000** ; la totalité de **VinDr-CXR (train ET test)** reste **exclue de l'entraînement, validation, pseudo-étiquetage, calibration et sélection**. Ne pas examiner ses performances pendant le développement. La partition retenue peut ensuite être réduite **uniquement par critères préspécifiés** (projection, qualité, labels audités) et la population finale doit être documentée : 3 000 est un plafond de départ, **pas 3 000 cas éligibles garantis**.
- **Indépendance** : provenance hospitalière distincte = argument fort, **pas garantie de non-duplication**. Contrôles prévus : inventaire source/étude/patient si disponible ; hashes des octets et hash de pixels normalisés ; perceptual hashes + revue contrôlée des paires similaires ; audit des exports, dérivés, variantes ou jeux dérivés (NIH/RSNA, CheXphoto/CheXpert, MIMIC-CXR/MIMIC-JPG). Ne jamais affirmer une absence de chevauchement patient intersites sur simples identifiants pseudonymisés. Risque résiduel déclaré.
- **Splits** : patient-groupés **au sein de chaque source** quand identifiants stables ; ne jamais séparer plusieurs vues du même patient en train et validation/test. Si patient ID n'existe pas (p.ex. VinDr anonymisé), unité de groupement prudente par étude/image et expliciter **impossibilité de prouver la séparation patient** ; cela peut rendre le test conditionnel / No-Go pour revendication rigoureuse. Répartition train/val/test interne déterminée **plus tard**, par script audité et seed, sans utiliser la source externe pour valider les choix.
- **Gouvernance de l'externe** : fixer à l'avance identité de source, release, critères d'exclusion, mapping, agrégation de boîtes, métriques, seuils et config ; les figer avec hashes ; une unique évaluation finale après sélection sur validation interne. Pas d'optimisation, même indirecte, sur VinDr. Si l'externe échoue qualitativement, documenter l'échec, ne pas « réparer » le test en réentraînant puis en réutilisant le même externe comme nouveau test vierge.

### 2.1 Matrice provisoire de labels — **ne pas figer 0/1/2**

| Idée cible provisoire | RSNA | CheXpert | VinDr-CXR | PadChest | Règle **proposée**, non validée |
|---|---|---|---|---|---|
| **C0 : absence d'anomalie *annotée*** | `Normal` (statut annotateur) | `No Finding = 1` explicite + audit des autres labels et de l'incertitude | `No finding` consensus explicite | label explicite normal, statut annotation connu | **Pas** de négatif par absence de mention ; ne signifie pas « patient sain » ou absence de pathologie |
| **C1 : opacité cible** | `Lung Opacity` **suspecte de pneumonie** | **pas d’équivalence directe démontrée** ; `Lung Opacity` existe dans CheXpert ; `Consolidation`, `Lung Lesion`, `Edema` ne peuvent être substitués sans avis expert | `Lung opacity` local avec boîte ; différent périmètre diagnostique, vérifier cooccurrences/consensus | étiquettes d'opacité et synonymes dans taxonomie à expertiser | **Correspondance RSNA ↔ VinDr non démontrée** ; CheXpert C1 = *non mappable automatiquement* ; pas d'assimilation pneumonie/consolidation/opacité |
| **C2 : autres anomalies, sans C1 démontrée** | `No Lung Opacity / Not Normal` : **pas d'opacité suspecte de pneumonie**, peut contenir une autre opacité | au moins une observation pertinente positive, avec définition exhaustive des exceptions ; `No Finding` absent ne suffit pas | autre pathologie positive, aucune opacité cible retenue, revue des cooccurrences | catégories d'anomalies taxonomiques à expertiser | « Autres » est un agrégat hétérogène ; ne pas attribuer C2 si C1 ambigu, négatif incomplet ou contradiction |
| **Ambigu, non comparable, inconnu** | labels incohérents, compétition sans vérité terrain, vue/qualité inadmissible | `−1`, vide, rapports discordants, vue inconnue ; attention aux labels multiples | annotations de lecteurs divergentes, patient ID absent, cooccurrences ; test consensus seulement | labels auto, synonymes et qualité variables | `label_status` = `uncertain/unknown/conflict/non_comparable`; **exclusion contrôlée** du 1er protocole, jamais rabattement sur C0 |

**Avant toute CrossEntropyLoss à 3 logits :** établir une politique d'exclusivité et un *coverage report* par source (positifs/négatifs/incertains/exclus, âge, vues, doubles, cooccurrences), une revue scientifique/radiologique des définitions et un seuil minimal de cas exploitables **sans le fixer arbitrairement dans ce document**. Alternatives à soumettre à l'équipe si incompatibilité : (i) **RSNA seulement** pour le MVP, 3 catégories *RSNA-spécifiques* correctement nommées ; (ii) cible binaire plus étroite documentée, avec approbation formelle des contrats ; (iii) multilabel en extension, pas transformation tacite du cahier des charges. **Ne pas importer un mapping d'une publication sans l'auditer sur la release réelle.**

### 2.2 Manifeste logique, traçabilité et séparation

**Bronze :** un exemplaire de chaque fichier original *autorisé* + inventaire immuable, provenance, droits, hash et chemin privé (pas de partage d'images Git). **Silver :** manifeste Parquet de liens Bronze, projection, photo-interprétation, qualité DICOM, version de lecture/labels, statut d'incertitude et exclusion, sans nouvelle image. **Gold :** manifeste Parquet figé (IDs, split, recette de prétraitement à la demande, mapping versionné, stats autorisées), pas de copie systématique des pixels. Prétraitement à la lecture (`Dataset.__getitem__` à l'étape réalisation), cache **optionnel borné** et invalidé par hash/version. Les boîtes, si gardées, ne sont pas une preuve que Grad-CAM localise correctement l'opacité.

Champs proposés pour futurs `docs/contracts/data_schema.md` : `dataset_release_id`, `source`, `source_release`, `source_image_id`, `study_id`, `patient_group_id` (nullable), `patient_grouping_confidence`, `image_uri_private`, `source_sha256`, `pixel_hash` (après contrôle), `projection`, `age_status`, `original_labels`, `label_provenance`, `label_status`, `harmonized_label_candidate` (nullable), `mapping_version`, `boxes_uri` (si droit), `split`, `split_version`, `preprocess_version`, `license_ref`, `usage_policy`, `exclusion_reason`, `external_test_locked`. Les manifestes contenant IDs, voies d'accès privées ou métadonnées sensibles restent non publics. **Les contrats définitifs ne sont pas changés ici (A02-07).**

## 2.3 Audit approfondi de la compatibilité — protocole à appliquer ultérieurement

RSNA (Shih et al., 2019 [S4]) demande aux lecteurs de repérer une opacité pouvant correspondre à une pneumonie dans un contexte clinique hypothétique ; les masses évidentes, nodules, collapsus lobaires et atélectasies linéaires sont exclus de cette cible. CheXpert (2019 [S6]) utilise 14 observations au niveau du compte rendu : No Finding, Enlarged Cardiomediastinum, Cardiomegaly, Lung Lesion, Lung Opacity, Edema, Consolidation, Pneumonia, Atelectasis, Pneumothorax, Pleural Effusion, Pleural Other, Fracture, Support Devices. Le label Lung Opacity existe bien dans CheXpert (correction factuelle de V1.0, tableau 1 de l’article original [S27]) ; sa présence ne démontre pas son équivalence avec la cible RSNA. VinDr (Nguyen et al., 2022 [S8, S17]) distingue Lung opacity, Consolidation, Infiltration, Pneumonia et autres constatations ; la granularité locale/globale et la présence de plusieurs anomalies doivent être conservées.

| Situation | Traitement provisoire |
|---|---|
| RSNA Lung Opacity positif | Référence de la cible RSNA, pas diagnostic confirmé |
| CheXpert Lung Opacity=1 | Candidat à revue ; opacité générique issue d'un rapport, jamais positif automatique RSNA |
| CheXpert Pneumonia=1 ou Consolidation=1 | Indices complémentaires, pas équivalence ; vérifier contexte, niveau étude et image, autres labels |
| VinDr Lung opacity avec boîte | Candidat à revue ; vérifier distinction avec consolidation/infiltration et autres causes |
| No Finding positif | Candidat C0 seulement si politique source, autres labels et dispositifs compatibles ; normalité annotée, non clinique |
| Autre anomalie positive | Candidat C2 uniquement si absence de cible établie, pas simplement absence de mention |
| Incertitude, conflit, mention absente, cooccurrence ambiguë | Exclure du protocole initial, conserver statut original et motif |

Protocole : M1 établit dictionnaire versionné (définition, unité image/étude, exhaustivité, lecteur/NLP, valeurs et exceptions) ; M2 et un encadrant compétent en radiologie, si disponible, examinent un échantillon de développement proposé de 30–50 cas par catégorie candidate et source, incluant les conflits. Deux lectures indépendantes si réalisable, adjudication des divergences ; rapport de concordance brute et kappa si pertinent, IC et effectifs ; aucun seuil clinique implicite. Une cible et une règle d'exclusion communes doivent être approuvées avant évaluation. Aucun échantillon du test externe n'est utilisé pour concevoir le mapping ; pour cet externe, un évaluateur séparé applique le protocole gelé, sans fournir d'informations d'ajustement au développeur. Si le mapping échoue, abandonner la comparaison sur cette cible, ne pas sélectionner a posteriori les cas faciles. Une réduction binaire ou une réannotation indépendante exige accord et mise en cohérence des contrats ; sans expertise disponible, rester sur les catégories natives RSNA et ne pas revendiquer une équivalence.

### Alternatives hospitalières au complément CheXpert

| Candidat | Intérêt et limites | Rôle possible |
|---|---|---|
| PadChest (Alicante) | Sous-ensemble annoté manuellement ; taxonomie riche, rapports et vues variés ; audit de cible indispensable ; accès et lots à confirmer | Complément ou externe, jamais les deux |
| PadChest-GR (2025 [S18]) | Sous-ensemble dérivé de PadChest, annotations de constatations localisées avec revue radiologique ; sélection et couverture C0/C2 à vérifier, pas équivalence automatique | Priorité d'étude si CheXpert échoue ; ne pas utiliser PadChest comme externe si GR entraîne |
| REFLACX (2021 [S19]) | Annotations manuelles et localisation de constatations sur images MIMIC-CXR, 3 032 sessions et non autant de patients ; accès aux images parent nécessaire, couverture limitée | Complément exploratoire conditionnel ; MIMIC et ses dérivés ne sont pas externes entre eux |
| MIMIC-CXR-JPG | Même labeler CheXpert : plus de données ne résout pas le problème sémantique | Faible priorité sans réannotation |
| CANDID-PTX (Dunedin, Nouvelle-Zélande [S20]) | 19 237 radiographies adultes DICOM 1024² avec rapports, corpus ciblé pneumothorax ; couverture de la cible RSNA non établie | Réserve exploratoire, pas fusion immédiate |
| Shenzhen/Montgomery (NLM [S21]) | Cohortes de dépistage tuberculose, PA, annotations spécifiques ; biais de recrutement important | No-Go pour cible généraliste sans nouveau protocole |

Pour chaque alternative : vérifier licence de la release et des images parentes, accès effectif, population, projections, labels et patients, tailles, droit de sous-ensemble et dérivés avant sélection. VinDr pourrait devenir complément uniquement si une autre source externe compatible est réservée **avant** toute utilisation de VinDr pour le développement et après validation explicite ; pas de réaffectation automatique.

## 2.4 Sélection progressive, stratification et biais

| Jalon futur | Taille indicative, non acquise | Critère de passage |
|---|---|---|
| V0.1 | 300–500 images développement autorisées | Décodage, métadonnées, labels, provenance et groupes contrôlables |
| V0.2 | 3 000–5 000 RSNA | Mapping natif, splits groupés, couverture et stockage acceptables |
| V0.3 | 10 000 RSNA + jusqu'à 5 000 complément | Mapping commun accepté, matrice classe × source exploitable |
| V1.0 | 15 000–25 000 au total si possible, externe compris | Gel des manifestes, budget et droits vérifiés ; réduire si nécessaire |

Ordre : inventorier métadonnées autorisées → filtrer adultes et AP/PA, qualité et droits → réunir les groupes patient/étude et doublons → réserver le test externe et le test interne → sélectionner progressivement uniquement dans train, conserver validation fixe → documenter inclusions/exclusions et seed 42. Les quotas sont des propositions, pas des acquisitions ni des objectifs impératifs. Proposition de split interne 70/15/15 par groupe patient, à ajuster avant gel selon effectifs ; respecter les partitions officielles lorsque nécessaires. Stratifier approximativement par classe × source puis projection et âge/sexe si disponibles ; un groupe ne traverse jamais deux splits, même si plusieurs labels ; impossibilité de stratifier déclarée plutôt que fuite. Identifiant patient manquant : rechercher preuve éditeur ou rapprochement autorisé ; ne pas assimiler identifiant image à patient. Si séparation interne non démontrable, pas de revendication patient-indépendante et gate bloquant pour protocole strict.

Train : suivre nombres d'images ET patients par cellule ; proposer plafond initial de 3 images par patient en train si compatible, plafonner source dominante et sous-échantillonner majorité ou pondérer loss à partir du train seulement (pas de cumul automatique). Alerte proposée si rapport classe majoritaire/minoritaire > 5 ou source > 80 % du train multisource ; ce sont des déclencheurs de revue, pas des seuils médicaux. Éviter de rendre une classe exclusive à un hôpital. Validation et tests : pas de suréchantillonnage, conserver distribution éligible, publier prévalences et effectifs, F1 macro, rappel par classe, IC groupés patient si possible, analyses AP/PA et source. Comparer RSNA seul vs multisource avec même test, même cible et prétraitement ; ajouter comparaison à taille train égale si possible pour distinguer effet volume et diversité. Vérifier marqueurs, bordures, appareils et différences de résolution sans supprimer de signal clinique ; analyser raccourcis hospitaliers sur développement seulement. Aucun résultat de biais ou d'équilibre n'est acquis.


## 3. Audit du budget **100 Go local** (architectural, pas une mesure)

**Budget V1.1 déjà établi :** Bronze + éventuelles archives conservées **65 Go**, manifestes/audits **3 Go**, cache **7 Go**, checkpoints/sorties **7 Go**, Python/environnements **8 Go**, Docker **7 Go**, réserve **3 Go** = **100 Go**. Les archives ZIP + images extraites ne sont **pas** comptées comme une copie unique ; ne conserver les deux que si leur taille totale est incluse. Pas de fusion physique Bronze/Silver/Gold. Les allocations Docker Desktop/WSL et couches partagées seront comptées **au prorata attribuable**, méthode à documenter, et le disque libre global est distinct de la limite du projet.

**Hypothèses conservatrices de simulation (non observées, non tirées de mesures fournisseur) :** bande moyenne **0,4–1,5 Mo/image** pour DICOM RSNA sélectionné ; **0,1–0,8 Mo/image** pour petit format image CheXpert (résolution/delivery à vérifier) ; **2–15 Mo/image** pour DICOM VinDr. Ici **1 Go = 1 000 Mo** pour simplifier. Ces plages sont des *variables de sensibilité*, non des tailles officielles : si un seul format réel diffère, recalculer avant acquisition. Taille totale image ≈ `Σ(n_i × taille_moyenne_i)`, plus fichiers d'annotations, archives et overhead. Les métadonnées peuvent être petites mais **3 Go est une réserve**, non une mesure Parquet.

| Variante théorique | RSNA | CheXpert | VinDr **externe isolé** | **Images estimées**, hors archives | Face aux 65 Go Bronze |
|---|---|---|---|---:|---|
| **Pilote multisource contenu** | 10 000 × (0,4–1,5 Mo) = **4–15 Go** | 5 000 × (0,1–0,8 Mo) = **0,5–4 Go** | 3 000 × (2–15 Mo) = **6–45 Go** | **10,5–64 Go** | **Conditionnel** : marge au pire **1 Go**, trop faible pour fichiers annexes et archives. Nécessite tailles confirmées/échantillonnage réduit si haut de plage |
| **Point central seulement illustratif** | 10 000 × 0,8 Mo = **8 Go** | 5 000 × 0,3 Mo = **1,5 Go** | 3 000 × 6 Mo = **18 Go** | **27,5 Go** | **Possible en hypothèse** ; pas une prévision fiable, ni quota autorisé |
| **Dérive haute / No-Go avant réduction** | 15 000 × 1,5 Mo = **22,5 Go** | 8 000 × 0,8 Mo = **6,4 Go** | 3 000 × 15 Mo = **45 Go** | **73,9 Go** | **Dépasse** 65 Go sans même les archives |
| **Plan C — RSNA seul** | 10 000 × (0,4–1,5) = **4–15 Go** | — | **non acquis**, externe différé | **4–15 Go** | Hypothétiquement adapté ; **pas de test externe acquis** |

**Précautions :** l'intégralité **PadChest (1,02 TB publié)** est hors plafond. Les **224 316 CheXpert**, **377 110 MIMIC** ou le lot complet de VinDr peuvent dépasser le budget selon format ; **on ne peut pas déduire leurs tailles exactes des seules quantités**. Un téléchargement empaqueté non sélectif peut rendre impossible le pilote, même si seulement 5 000 images seront finalement conservées. Le coût de transit/téléchargement et l'espace temporaire sont à prévoir, sans supposer que la plateforme propose un téléchargement par fichier. Avant acquisition, inspecter *sans télécharger* si l'interface expose taille et sélection de fichiers, demander procédure de sous-ensemble admissible, prévoir marge pour fichiers temporaires. Si archive 100 Go imposée : **No-Go local** ; envisager stockage externe/à distance **autorisé** ou repli.

**Gates stockage proposés** : à **80 Go** prévisionnels, revue et réduction ; **90 Go**, blocage des nouvelles copies non essentielles ; **100 Go**, aucun nouvel ajout sans arbitrage. **Mesures ultérieures** (étape 10 / réalisation) avec horodatage, preuve et poste : `source_files_bytes`, `archives_bytes`, `temporary_bytes_peak`, `manifests_bytes`, `cache_bytes`, `checkpoints_bytes`, `venv_bytes`, `docker_attributable_bytes`, `free_space_before_after`. Ne jamais annoncer qu'un scénario « tient » sans les valeurs réellement accessibles et le pic temporaire.

## 3.1 Acquisition sélective et pic disque — procédures futures seulement

| Canal | Possibilité documentée | Limite / vérification administrative maintenant |
|---|---|---|
| Kaggle RSNA | CLI officiel permet de lister et télécharger un objet de compétition [S22] | Objet peut être un ZIP entier ; vérifier granularité, tailles compressées/décompressées et droits ; aucune commande lancée |
| Stanford Redivis | Plateforme documente sélection de fichiers associés à des lignes de tables [S23] | Droit d'export et présence de fichiers individuels dans la version CheXpert non prouvés ; demander si JPG réduit ou liste d'IDs exportable |
| PhysioNet VinDr/MIMIC | Accès authentifié aux fichiers et mécanismes de téléchargement documentés [S24] | Vérifier répertoire test, correspondance annotations/fichiers et tailles affichées ; pas de miroir Kaggle pour contourner DUA |
| BIMCV PadChest/GR | Canal officiel de demande [S11,S18] | Demander inventaire des lots, taille, index image→lot, possibilité d'extraction partielle et droits ; pas de promesse de sélection individuelle |

Calcul de pic : Bronze présent + archive en transit + nouveaux originaux extraits simultanément + temporaires de décodage ; autres postes et réserve ajoutés une seule fois au total projet. Ex. central V1.0 : 27,5 Go d'images + 20 Go d'archive hypothétique simultanée = 47,5 Go Bronze avant autres temporaires ; scénario haut 64 + 20 = 84 Go, dépassement Bronze même si archive supprimée après. Pour Plan B 10 000 RSNA + 3 000 VinDr : 10–60 Go images (4–15 + 6–45) ; Plan C 4–15 Go. Ces hypothèses reprennent les plages V1.0, ne sont pas mesurées. Dimensionnement DICOM non compressé : lignes × colonnes × échantillons × bits alloués / 8 ; 1024² × 1 × 16/8 ≈ 2,10 Mo et 3000² × 2 ≈ 18 Mo hors en-tête. RSNA peut avoir une profondeur différente ; JPEG/transfer syntax rendent ce calcul non prédictif de taille sur disque.

Privilégier index et métadonnées avant images (acquisition uniquement en réalisation), liste blanche des IDs, téléchargement par lots autorisés, reprise sans duplication, contrôle intégrité, suppression archive seulement après vérification et si conservation non requise. Si ZIP indivisible, compter tout le ZIP avant décision, extraire seulement les membres sélectionnés si permis, garder preuve de provenance et vérifier capacité de réacquisition. Ne pas dupliquer les images dans Docker, Parquet ou caches de notebooks. L'usage cloud ou disque externe n'est pas une échappatoire juridique ; chiffrer coûts et droits avant accord. Réserve 3 Go non consommée sans arbitrage ; maintenir 65 Go Bronze et 100 Go total à tout instant.


## 4. Grille de décision Go / Conditionnel / No-Go

| Gate | **Go** si preuve documentaire puis technique | **Conditionnel** | **No-Go** | État au 27/11/2026 |
|---|---|---|---|---|
| **G1 Droits & accès** | Licence/version et comptes approuvés, usage local/cloud/poids documentés | Conditions publiées, autorisations non encore obtenues | Accès refusé, usage envisagé interdit | **Conditionnel** toutes sources ; accès effectif non testé |
| **G2 Source d'entraînement RSNA** | CSV + images effectivement accessibles, labels cohérents, usage autorisé | Catalogue et règles vérifiés, pas d'inventaire | Ensemble étiqueté indisponible ou restrictions incompatibles | **Conditionnel** |
| **G3 Multisource harmonisé** | CheXpert frontal exploitable, mapping documenté avec cas exclus et revue experte | Correspondance des classes C1/C2 insuffisante | Fusion oblige à confondre labels ou truquer les négatifs | **Conditionnel — risque fort** |
| **G4 Externe indépendant** | VinDr autorisé, exclu de tout train/tuning, critères gelés, annotations compatibles, fuites auditées | DUA et labels non encore vérifiés | Externe mélangé au train, fuite démontrée, droits non respectés | **Conditionnel** ; pas de revendication de généralisation |
| **G5 Groupes et doublons** | patient-level auditable dans sources internes + limites intersources explicites | ID patient absent / contrôle visuel non réalisé | Fuite prouvée non traitée | **Conditionnel** ; VinDr ID patient absent à confirmer |
| **G6 Stockage** | Taille réelle + archives + pic temporaires + environnements ≤ 100 Go, Bronze ≤ 65 Go | Simulation seulement ; sélectionner plus petit / autre stockage légal | Package indivisible ou pic au-delà du plafond sans plan | **Conditionnel** |
| **G7 Sécurité/diffusion** | Démos/poids vérifiés autorisés, logs sans données sensibles | Licence dérivés ou cloud incertaine → démo Docker locale privée | Diffusion/traitement interdit ou images sensibles exposées | **Conditionnel** |
| **G8 Qualité scientifique** | protocole reproductible, pas de test final pour tuning ; métriques calculées | audit des exclusions/labels non effectué | revendication clinique ou métriques inventées | **Conditionnel** |

**Verdict actuel : `GO pour poursuivre la préparation documentaire`, `CONDITIONNEL pour la réalisation multisource`, `NO-GO pour acquisition/diffusion/entraînement maintenant`** puisque l’ensemble de la phase de préparation n’est pas encore validé et l’accès utilisateur est inconnu. L'acceptation de cette étape **n'est pas** une autorisation clinique ni une preuve de faisabilité expérimentale.

## 5. Trois scénarios et conditions objectives de bascule

| Plan | Développement | Évaluation | Conclusion autorisée |
|---|---|---|---|
| A (prioritaire) | RSNA + CheXpert ou complément compatible approuvé | Test interne + source externe réservée (VinDr de préférence) | Comparaison mono/multisource à protocole comparable, si réellement mesurée |
| B | RSNA seul | Test interne + source externe indépendante compatible | Transfert externe du modèle mono-source seulement ; E4 reportée |
| C | RSNA seul | Test interne RSNA groupé | Performance interne uniquement ; E4/E5 reportées |

Critères éliminatoires par source et par rôle : G1 droits effectifs, G2 fichiers et annotations appariables, G3 cible scientifiquement comparable pour complément/externe, G4 indépendance externe, G5 groupes et doublons maîtrisés, G6 pic disque sous plafonds, G7 sécurité. Aucun score global ne compense un critère éliminatoire. Pour départager les sources admissibles : priorité à concordance de définition et qualité de référence, puis couverture des classes/patients, provenance distincte, délai d'accès et coût disque. Consigner preuve, date, responsable, statut et motif par gate.

Seuils de planification proposés (à ratifier avant analyse et non cliniques) : zéro fichier admis sans droit, zéro conflit non résolu dans les labels retenus, zéro doublon connu entre splits, 100 % des lignes retenues traçables vers leur source ; cible initiale d'au moins 100 cas éligibles par classe dans chaque test et 300 par classe et source dans train multisource, à discuter selon patients indépendants et précision statistique requise. Une proportion de mapping exploitable <50 % ou une classe absente déclenche revue de faisabilité, jamais modification opportuniste de la cible. Pour un rappel autour de 0,5, 100 observations indépendantes donnent une marge approximative de 9,8 points à 95 % (1,96 × sqrt(0,25/100)) ; les corrélations patients élargissent l'incertitude. Si effectifs insuffisants, documenter test exploratoire ou reporter, pas de généralisation forte. Tous ces seuils sont proposés, aucun n'a été mesuré.

Bascule A→B si complément indisponible, mapping non fiable, quota ou délai incompatible mais externe admissible ; A/B→C si aucune source externe admissible ou autorisée à temps ; C→ arrêt expérimental si RSNA lui-même non admissible (mock synthétique technique seulement, jamais présenté comme modèle validé). B→A ou C→B uniquement avant gel du protocole et si gates levés ; après gel, nouvelle version et nouveau test vierge si nécessaire. Si externe déjà évalué, ne pas le réutiliser pour choisir un plan ou ajuster le modèle. Préserver le même test interne et le même externe pour les comparaisons prévues, si cible identique. M1 prépare preuves, M2 arbitre validité scientifique avec encadrant, M3 valide contraintes stockage/diffusion ; équipe valide explicitement le plan. Journaliser raison, date, impact E1–E5, contrat concerné, conditions de réexamen. Aucun plan n'est actuellement Go pour exécution.

## 5.1 Calendrier administratif anticipé

T0 = accord actuel pour vérifications administratives préliminaires, distinct du J1 de réalisation (date réelle non fixée). Aucun compte créé, demande envoyée ou DUA signée par l'assistant. L'équipe peut consulter conditions, préparer et soumettre ses demandes administratives, sans images, annotations téléchargées, installation ni développement. Les signatures sont personnelles et soumises aux droits et à l'accord institutionnel nécessaire.

| Moment proposé | Responsable | Action / preuve attendue |
|---|---|---|
| T0–T0+1 | M1 + chaque membre habilité | RSNA/Kaggle : compte individuel, règles et licence ; Stanford : demande Redivis ; PhysioNet : affiliation institutionnelle, formation CITI requise et dossier credentialing ; BIMCV : demande en parallèle pour alternative |
| T0+2 à +3 | M1 | Vérifier réception et statut, demander précisions sur lots, identifiants patient, droits cloud/poids, partage interne ; pas de téléchargement |
| T0+5 à +7 | M1/M2 | Revue des réponses et blocages ; prévoir B/C si accès non garanti ; relance raisonnable via canal officiel, pas de promesse de délai |
| Avant J1 | équipe | Fixer plan provisoire selon accès, budget et dépendances ; conserver demandes en attente sans bloquer préparation |
| J2 réalisation | équipe | Gate accès RSNA/complément et échantillon seulement après validation complète préparation ; décision A/B provisoire |
| J4–J6 réalisation | équipe | Gate final complément et externe (droits, mapping, fichiers, taille) ; choisir A/B/C avant gel J8 ; conserver J13–14 intégration/soutenance |

PhysioNet précise que les demandes sont traitées dans l'ordre, sans procédure accélérée [S24] ; alerte officielle 2024 sur retards [S25], et annonce historique 2022 jusqu'à 45 jours [S26] : ni SLA ni prévision actuelle. Stanford, Kaggle et BIMCV : délais non établis ; prévoir attente pouvant dépasser 14 jours. Ne pas partager comptes, certificats ou liens restreints. Le registre distingue `not_requested`, `requested`, `pending`, `approved`, `denied`, `expired` et preuve d'accès effective (non testée actuellement). Une approbation tardive ne force pas un changement après gel.


## 6. Risques, limites, priorités et acceptation de l'étape 3

| Risque clé | Prévention/proposition | Responsable |
|---|---|---|
| Libellés radiologiques non alignés, « faux normal » | audit label par label, cas incertains masqués/exclus, revue experte ; mapping non figé | M1 + M2 |
| Risque droits / cloud / poids et citation | registre d'accès par release, confirmation écrite au besoin, démo limitée | M1 + M3 |
| Fuites NIH/RSNA, mêmes patients/images, variantes DICOM/JPG | provenance, groupement, hashes exacts + pixels/perceptuels, isoler externe | M1 + M2 |
| VinDr PA seulement vs RSNA AP/PA, CheXpert autres vues ; biais domaine | frontal uniquement, analyses stratifiées, déclarer shift et limites | M1 + M2 |
| 100 Go insuffisants / archive indivisible | inspection tailles de packages, sélection raisonnée, cache borné, plans B/C | M1 |
| DICOM varié, photométrie/windowing, pertes de bits | consigner tags et recettes, future validation codec sans conversion silencieuse | M1 |
| Échéance 14 jours avec approbations lentes | démarches administratives préliminaires autorisées dès maintenant, seuil de repli explicite | équipe |

**Critères d'acceptation documentaire (étape 3 uniquement)** : les cases cochées attestent la présence des dispositions dans le document approuvé, pas leur exécution ni leur vérification sur données réelles.

- [x] Les éditions officielles, établissements, populations, vues, formats, labels, incertitudes, accès, droits, volumes annoncés et lacunes sont identifiés, avec dates et URL ; la licence effective non prouvée reste **inconnue**.
- [x] Une source VinDr distincte est **réservée** sans fuite vers le développement et une alternative externe est documentée ; NIH n'est jamais externe à RSNA.
- [x] L'harmonisation des 3 catégories est présentée comme hypothèse, avec masques d'incertitude, règles d'exclusion et points à soumettre à expertise ; pas de mapping fixé par fiat.
- [x] Les hypothèses d'espace et la décomposition 100 Go sont auditées ; aucune valeur calculée n'est déclarée mesurée.
- [x] Les trois plans A/B/C et leurs gates, les seuils proposés et limites de généralisation sont explicites.
- [x] La responsable valide le catalogue V1.1 sur le plan documentaire le 27/11/2026, **sans acquisition ni programmation à cette étape**. La mise en œuvre des démarches par l’équipe n’est pas attestée.
- [ ] Les versions Git validées de conception, décisions et statut sont récupérées et les divergences arbitrées **avant tout changement** de leurs contrats (action de synchronisation pouvant rester un blocage signalé pour validation conditionnelle).

**Orientations d’étape 3 validées sur le plan documentaire, sous réserve des gates, avec les identifiants P3 existants (aucun nouvel ID D/A02) :** P3-1 RSNA principal/ CheXpert candidat d'apprentissage ; P3-2 VinDr *intégralement* hors développement (test officiel consensus réservé) ; P3-3 PadChest externe de remplacement si accès et volume autorisés ; P3-4 `unknown` juridique = interdit pour diffusion ; P3-5 sélection sous budget sur tailles réelles, sans duplication ; P3-6 mapping non verrouillé, repli RSNA si incompatible. Compléments V1.1 : plans A/B/C, calendrier administratif anticipé, seuils de sélection proposés et alternatives conditionnelles. **Ces orientations sont validées comme stratégie documentaire, non comme sélection définitive des sources ni modifications D01–D10/A02-01–07. Les seuils numériques, le mapping, les quotas et le plan opérationnel restent à ratifier avant exécution.**

## 7. Références officielles (consultées le 27 novembre 2026)

- **[S1] RSNA**, *2018 Pneumonia Detection Challenge* (2018), page de l'organisateur : https://www.rsna.org/artificial-intelligence/ai-image-challenge/rsna-pneumonia-detection-challenge-2018
- **[S2] RSNA**, *Dataset Description* (2018 ; fichier officiel, proportions AP/PA, DICOM, annotations et 30 000) : https://www.rsna.org/education/ai-resources-and-training/-/media/Files/RSNA/Education/AI%20resources%20and%20training/AI%20image%20challenge/RSNA-2018-Pneumonia-Detection-Challenge-Dataset-Description.ashx?hash=8331DDFA52AA5EE9C3C99B5983BB680D7BD2ABBF&la=en
- **[S3] RSNA**, *Pneumonia Detection Challenge Terms of Use and Attribution* (document officiel, consulté 2026) : https://www.rsna.org/-/media/Files/RSNA/Education/AI-resources-and-training/AI-image-challenge/pneumonia-detection-challenge-terms-of-use-and-attribution.ashx?hash=FF7A635F6DFFAD31A30C8715DFA3B8FC21131543&la=en
- **[S4] RSNA / Shih et al.**, *Augmenting the NIH Chest Radiograph Dataset with Expert Annotations of Possible Pneumonia*, *Radiology: AI*, 2019 : https://pubs.rsna.org/doi/10.1148/ryai.2019180041
- **[S5] Stanford AIMI**, *CheXpert Chest X-rays*, page officielle : https://aimi.stanford.edu/datasets/chexpert-chest-x-rays
- **[S6] Stanford ML Group**, *CheXpert Dataset & Label Extraction* (2019) : https://stanfordmlgroup.github.io/competitions/chexpert/
- **[S7] Stanford AIMI**, *Shared Datasets — Access/licensing guidance* : https://aimi.stanford.edu/data
- **[S8] PhysioNet**, *VinDr-CXR v1.0.0*, publié le **22/06/2021**, DOI 10.13026/3akn-b287 : https://physionet.org/content/vindr-cxr/1.0.0/
- **[S9] PhysioNet**, *Credentialed Health Data License 1.5.0*, version affichée en 2026 : https://physionet.org/content/vindr-cxr/view-license/1.0.0/
- **[S10] PhysioNet**, *VinDr-CXR DUA/required training* : https://physionet.org/content/vindr-cxr/view-dua/1.0.0/ et https://physionet.org/content/vindr-cxr/view-required-training/1.0.0/
- **[S11] BIMCV**, *PadChest* (volumes, images, vues, accès) : https://bimcv.cipf.es/bimcv-projects/padchest/
- **[S12] BIMCV**, *PadChest Research Use Agreement* : https://bimcv.cipf.es/bimcv-projects/padchest/padchest-dataset-research-use-agreement/
- **[S13] PhysioNet**, *MIMIC-CXR v2.1.0*, publié le **23/07/2024**, DOI 10.13026/4jqj-jw95 : https://physionet.org/content/mimic-cxr/2.1.0/
- **[S14] PhysioNet**, *MIMIC-CXR-JPG v2.1.0* (2024, labels structurés), DOI 10.13026/jsn5-t979 : https://physionet.org/content/mimic-cxr-jpg/2.1.0/
- **[S15] Mendeley Data**, *Chest X-Ray Images (Pneumonia), version 2* : https://data.mendeley.com/datasets/rscbjbr9sj/2
- **[S16] Kaggle / RSNA**, *Competition data/rules* (conditions de distribution précises à confronter) : https://www.kaggle.com/competitions/rsna-pneumonia-detection-challenge/data et https://www.kaggle.com/competitions/rsna-pneumonia-detection-challenge/rules

- **[S17] Nguyen et al.**, VinDr-CXR, Scientific Data (2022): https://doi.org/10.1038/s41597-022-01498-w
- **[S18] PadChest-GR**, NEJM AI (2025): https://doi.org/10.1056/AIdbp2401120 ; canal BIMCV https://bimcv.cipf.es/bimcv-projects/padchest-gr/
- **[S19] REFLACX**, PhysioNet v1.0.0 (2021): https://physionet.org/content/reflacx-xray-localization/1.0.0/
- **[S20] CANDID-PTX**, University of Otago, https://ourarchive.otago.ac.nz/esploro/outputs/dataset/CANDID-PTX/9926556140101891 ; article 2021 https://pmc.ncbi.nlm.nih.gov/articles/PMC8637219/
- **[S21] NLM**, Tuberculosis Chest X-ray Datasets: https://lhncbc.nlm.nih.gov/LHC-publications/pubs/TuberculosisChestXrayDatasets.html
- **[S22] Kaggle**, documentation CLI officielle, https://github.com/Kaggle/kaggle-cli/blob/main/docs/competitions.md
- **[S23] Redivis**, documentation sélection de fichiers, https://docs.redivis.com/guides/analyze-data-in-a-workflow/work-with-data-in-notebooks ; Stanford AIMI https://aimi.stanford.edu/data
- **[S24] PhysioNet**, FAQ accès et téléchargement, https://physionet.org/about/faqs/
- **[S25] PhysioNet**, annonce retards credentialing (2024), https://physionet.org/news/post/2024-delay-expected-credentialing/
- **[S26] PhysioNet**, annonce historique de retards (2022), https://physionet.org/news/post/397/
- **[S27] Irvin et al.**, CheXpert, AAAI (2019), tableau 1 p. 591 : https://cdn.aaai.org/ojs/3834/3834-13-6892-1-10-20190701.pdf

Sources complémentaires consultées le 27/11/2026 ; aucune connexion authentifiée.

**Limites des sources** : certains documents exposés par pages web et PDF se contredisent sur la licence RSNA ; les conditions d'inscription Redivis/Kaggle et les tailles de fichiers non publics n'ont pas été consultées via session authentifiée. Une source officielle apporte un état des conditions publiées, **pas une attestation de droits personnalisés**. La compatibilité clinique reste à valider avec compétence radiologique ; les nombres de patients, études, images et annotations ne sont pas interchangeables. Le présent catalogue n'est pas un avis juridique.

## 7.1 Synchronisation documentaire précise (sans écrasement)

| Chemin Git | Version attendue / écart | Action |
|---|---|---|
| `docs/preparation/01_conception_fonctionnelle.md` | V1.1 finale validée ; copie jointe brouillon | Récupérer Git, comparer F01/F02, avenant seulement si nécessaire et validé |
| `docs/preparation/02_architecture_technique.md` | V1.1 finale 27/11, retrouvée en bibliothèque lors de V1.0 | Réimporter la copie Git exacte ; vérifier A02-01–07 et enveloppes |
| `DECISIONS.md` | copie jointe ancienne D01–D10 ; registre final doit conserver historique et A02-01–07 | Récupérer Git, fusionner après revue ; ajouter les orientations P3 validées après réception du registre Git actuel |
| `STATUS.md` | copie jointe indique étape 1 non validée | Récupérer Git, mettre à jour étapes 1/2 validées, 3 V1.1 validée documentairement, blocages et absence de tests |
| `docs/preparation/03_catalogue_datasets.md` | V1.1 finale validée documentairement | Conserver historique Git ; enregistrer la version finale |
| `PROJECT_INSTRUCTIONS.md`, `00_roadmap.md`, `PROMPTS.md`, dossier PDF V3 | références de cadrage, pas de modification imposée | Comparer versions Git si elles ont changé ; ne pas éditer le PDF historique silencieusement |
| `docs/contracts/data_schema.md`, `model_contract.md`, `api_contract.md` | existence/version finale non attestée | Vérifier si déjà présents ; ne pas créer ni figer ici, signaler tout impact de mapping pour étape prévue |

Ordre : récupérer les fichiers Git exacts (commit/date), comparer avec références ChatGPT, soumettre écarts à l'équipe, fusionner sans réattribuer D01–D10/A02-01–07, réimporter références validées. Aucun autre fichier n'est modifié ici.

## 8. État du projet et fin de session (27/11/2026)

| Point | État réel |
|---|---|
| Étape 0 | Kit de départ disponible |
| Étape 1 | **V1.1 déclarée validée**, copie Git à réimporter |
| Étape 2 | **V1.1 finale validée**, consultée en bibliothèque, copie Git à synchroniser |
| **Étape 3** | **Catalogue V1.1 final, validé explicitement sur le plan documentaire le 27/11/2026** |
| Étapes 4–11 | Non entamées |
| Acquisition/installation/code/entraînement/tests de fichiers | **NON EXÉCUTÉS** |
| Vérifications | Pages et conditions officielles publiques examinées uniquement ; aucun login, demande administrative soumise, téléchargement, inventaire local ou mesure machine |
| Fichier modifié | `docs/preparation/03_catalogue_datasets.md` |
| D01–D10 / A02-01–07 | **Inchangées** ; aucune mise à jour de `DECISIONS.md` / `STATUS.md` jointe effectuée pour éviter d'écraser des versions Git potentiellement plus récentes |
| Blocages | Copies Git V1.1 et registres manquants, licences/accès effectifs, compatibilité annotations, identifiants patient, empreinte réelle, hébergement et poids |
| Prochaine action | Recevoir les dernières versions Git de DECISIONS.md et STATUS.md, les actualiser sans perte d’historique ; synchroniser les références, puis ouvrir l’étape 4 uniquement sur demande explicite. |

### Prompt pour l'étape 4 — à utiliser **uniquement après validation explicite de l'étape 3**

> Je confirme la validation documentaire de l’étape 3 — Recherche et sélection des datasets de PneumoVision AI, V1.1 finale, avec ses conditions et réserves. Les plans A/B/C sont des stratégies conditionnelles ; aucun accès ni mapping ni seuil numérique n’est réputé vérifié. Consulte les versions Git validées de `DECISIONS.md`, `STATUS.md`, `docs/preparation/01_conception_fonctionnelle.md`, `docs/preparation/02_architecture_technique.md` et `docs/preparation/03_catalogue_datasets.md`. Lance **uniquement l'étape 4 — Comparaison et sélection des solutions techniques**. Analyse les versions et compatibilités officielles (PyTorch/torchvision, pydicom et codecs, prétraitement, FastAPI/Pydantic, React/Vite/TypeScript/Tailwind, Docker), CPU/GPU/RAM, licences, coût et déploiement, sans installer ni développer. Consulte aussi `PROJECT_INSTRUCTIONS.md`, `00_roadmap.md` et `PneumoVision_AI_Dossier_de_conception_V3.pdf`. Signale toute version manquante ou divergente. Respecte D01–D10, A02-01–07 et les orientations P3 validées sur le plan documentaire, le plafond local cible de 100 Go, les plans A/B/C, la réservation intégrale de la source externe et le mapping provisoire. Compare les solutions par composant, justifie les choix MVP et alternatives, propose des versions compatibles et une matrice de compatibilité avec sources officielles datées ; distingue les hypothèses des mesures et les droits publiés des autorisations effectives. N’effectue aucun téléchargement de données, installation, code, test technique, entraînement ou déploiement ; seules les démarches administratives préliminaires déjà autorisées restent possibles. Livre `docs/preparation/04_solutions_techniques.md`, ses critères d'acceptation, ses limites, le bilan de session et le prompt suivant. Attends ma validation avant l'étape 5.

**Fin de l’étape 3 : V1.1 validée sur le plan documentaire. Étape 4 non commencée. Aucun gate opérationnel n’est levé par cette validation.**

# État du projet — PneumoVision AI

> Les sections antérieures à la consolidation après étape 5 sont conservées comme historique ; la dernière section définit l’état courant.

**Date de consolidation :** 27 novembre 2026  
**Nature :** suivi documentaire. Les copies Git validées non réimportées ne sont pas présumées synchronisées.

## Historique de la copie de référence (préservé)

> Préparation : étape 0 kit créé ; étape 1 brouillon disponible, non validé. Étapes 2 à 11 à réaliser. Aucun téléchargement de dataset, entraînement, test matériel ou déploiement confirmé.
>
> Bloquants à vérifier : accès/licences, compatibilité annotations, GPU/stockage, disponibilité, hébergement. Prochaine action historique : valider conception fonctionnelle.

## Historique de la consolidation après étape 2 (préservé)

<details>
<summary>État historique avant les validations 3 et 4</summary>

## État courant confirmé par validations explicites

| Élément | État au 27/11/2026 |
|---|---|
| Étape 0 — organisation | Kit documentaire créé |
| Étape 1 — conception fonctionnelle V1.1 | **Validée** ; réimport de la version Git finale demandé pour audit de texte |
| Étape 2 — architecture technique V1.1 | **Validée et finalisée** ; A02-01 à A02-07 ratifiées |
| Étape 3 — catalogue des datasets | **Non commencée** ; nouveau fil uniquement sur ordre explicite |
| Étapes 4–11 | Non commencées |
| Réalisation | Non commencée |

## Décisions et exigences confirmées

- Dataset PneumoVision-CXR **multisource** prioritaire, sous réserve d'accès/licences et compatibilité ; source indépendante réservée pour l'évaluation ; mono-source en secours avec écart documenté.
- Architecture monolithe modulaire, pipeline Data/entraînement/évaluation hors ligne, FastAPI/PyTorch et frontend React ; Docker local socle reproductible et solution de secours ; **mise en ligne objectif principal conditionnel**.
- Budget local cible **100 Go maximum provisoire**, à auditer après estimation des données ; pas de duplication physique systématique Bronze/Silver/Gold ; optimisation RAM/CPU/GPU, checkpoints, environnements et Docker.
- **P0** : PNG/JPEG et zoom simple ; **P1** : import DICOM dans l'interface et réglages avancés ; DICOM côté Data Engineering conservé si nécessaire.
- Non clinique, sécurité/confidentialité, séparation du test final, Grad-CAM non assimilé à une localisation validée.

## Documents de cette session

- `docs/preparation/02_architecture_technique.md` : V1.1 finale validée.
- `DECISIONS.md` : consolidation additive D01–D10 + journal des décisions A02-01 à A02-07 validées.
- `STATUS.md` : actualisé.
- `docs/preparation/01_conception_fonctionnelle_avenant_coherence.md` : avenant proposé ; **ne remplace pas** la V1.1 Git.
- `docs/preparation/03_prompt_lancement.md` : prompt de l'étape 3 prêt, **étape non commencée**.

## Tests, vérifications et blocages

- **Exécuté :** édition et vérification documentaire des identifiants, statuts et références ; aucune vérification du matériel ou des datasets.
- **Non exécuté :** acquisition/téléchargement, installation, génération du dataset, entraînement, inférence, test API, Docker, mesure disque/GPU/CPU, hébergement.
- **À vérifier :** version Git finale de `01_conception_fonctionnelle.md` et version courante des registres ; conformité des labels et des licences ; preuve d'indépendance ; empreinte réelle sous 100 Go ; capacité d'hébergement et sécurité ; disponibilité équipe.

## Prochaine action

1. Comparer/fusionner les documents consolidés avec les versions Git si plus récentes ; ne pas écraser les historiques.
2. À la demande expresse de la responsable **dans une nouvelle discussion**, ouvrir l'étape 3 — recherche et sélection des datasets, sans téléchargement ni développement.

**Règle de session :** consigner date, fichiers, décisions, tests exécutés et non exécutés, blocages et prochaine action après chaque session.

</details>

## État courant confirmé — 27 novembre 2026

| Étape | État documentaire |
|---|---|
| 0 — organisation | Kit initial créé |
| 1 — conception fonctionnelle V1.1 | Validée ; copie Git finale exacte à réimporter |
| 2 — architecture technique V1.1 | Validée ; A02-01 à A02-07 ratifiées |
| 3 — catalogue datasets V1.1 | Validée ; P3-1 à P3-6 sous réserve des gates |
| 4 — solutions techniques V1.1 | Validée ; T04-01 à T04-08 sous réserve des vérifications techniques |
| 5 — structure du repository | Prochaine étape, non commencée |
| 6 — guides techniques | Non commencée |
| 7 — ressources | Non commencée |
| 8 — programme | Non commencée |
| 9 — organisation ChatGPT | Non commencée |
| 10 — environnement | Non commencée |
| 11 — audit | Non commencée |
| Réalisation MVP | Non commencée |

Progression : 4/11 étapes de préparation validées (36,4 %, hors étape 0) ; aucun avancement d'implémentation attesté.

## Décisions et objectifs courants

- D01–D10 et A02-01 à A02-07 conservées ; P3-1 à P3-6 et T04-01 à T04-08 intégrées dans DECISIONS.md.
- MVP 14 jours, trois membres ; prototype de recherche non clinique.
- Plan A : RSNA + complément compatible approuvé, externe réservé (VinDr de préférence). Plan B : RSNA seul + externe admissible. Plan C : RSNA seul + test interne, externe différé. Incompatibilité CheXpert ne signifie pas abandon automatique de l'externe. Aucun plan Go opérationnel à ce jour.
- Trois catégories provisoires, audit des labels et exclusivité avant entraînement ; test externe gelé hors sélection/optimisation.
- Budget financier cible 0 DH ; aucune dépense sans accord. Budget stockage cible 100 Go, enveloppes 65/3/7/7/8/7/3 Go (Bronze, manifestes, cache, artefacts, Python, Docker, réserve). Prétraitement à la demande et pas de duplication systématique.
- Optimiser CPU/RAM/GPU ; GPU local admissible puis Colab/Kaggle autorisés sinon CPU et réduction raisonnée ; quotas non garantis. Dépendances minimales.
- Architecture monolithe modulaire, Data/train/évaluation hors ligne ; FastAPI/PyTorch + React, Docker Compose local obligatoire, mise en ligne conditionnelle ; pas de DB/queue MVP.
- PNG/JPEG et zoom simple P0 ; DICOM interface et réglages avancés P1 ; DICOM pipeline Data conservé. Grad-CAM non assimilé à localisation validée ; aucune donnée privée ni diffusion non autorisée.

## Blocages et vérifications restantes

| Sujet | Action / preuve attendue | Responsable |
|---|---|---|
| Synchronisation | Réimporter conception Git V1.1 exacte ; comparer F01/F02 et appliquer avenant seulement si approuvé ; vérifier copies Git étapes 2–4 et fusionner registres | Tous |
| Accès et licences | Autorisations individuelles, conditions RSNA/Kaggle, Stanford, PhysioNet/BIMCV ; droits locaux/cloud/dérivés/poids/démo ; unknown interdit pour diffusion | M1 + M3 |
| Labels et indépendance | Audit cible, population adulte AP/PA, groupes patients, doublons, provenance, gel externe ; choisir A/B/C seulement après gates | M1 + M2 |
| Stockage | Inventaire tailles et pics archives/extraction/cache/venv/Docker ; mesurer sous 100 Go | Tous |
| Environnement | Vérifier Python/Node, paires PyTorch/torchvision, wheels, CUDA/driver, codecs et sécurité ; lockfiles et smoke tests à l'étape 10 selon autorisation | M1/M2/M3 |
| Calcul | Inventaire CPU/RAM/GPU/VRAM, quotas Colab/Kaggle, batch et workers, latences, temps d'entraînement ; aucune mesure attestée | M2 + M3 |
| Hébergement | Vérifier gratuité effective, quotas, droits, HTTPS, sécurité uploads, RAM/CPU et cold start ; Docker local en secours | M3 |
| Contrats et planning | Formaliser Data/IA/API aux étapes prévues ; confirmer disponibilité et accord de chaque membre, charge 14 jours | Tous |

## Bilan de session — consolidation après étapes 3 et 4

- Fichiers reçus : DECISIONS.md et STATUS.md consolidés jusqu'à l'étape 2 ; historique conservé.
- Références utilisées : catalogue datasets V1.1 finale (bibliothèque), solutions techniques V1.1 finale (fichier disponible), validations explicites de la responsable.
- Fichiers produits : DECISIONS.md et STATUS.md actualisés ; aucun autre document modifié. Pas de synchronisation automatique avec Git.
- Vérifications exécutées : lecture documentaire, contrôle des identifiants et statuts, cohérence des plans et contraintes ; pas de test technique.
- Non exécutés : demande d'accès par l'assistant, acquisition, installation, création d'environnement, programmation, entraînement, benchmark, inférence, tests API/UI/Docker, déploiement. Les démarches administratives préliminaires restent autorisées mais leur état réel n'est pas attesté.
- Validation documentaire des étapes 1–4 acquise ; ne vaut ni autorisation de données ni preuve de compatibilité ou de performance. Accord individuel des autres membres non attesté.

## Prochaine action

1. Remplacer les deux registres à la racine du dépôt après revue des différences et conserver l'historique Git ; réimporter les versions actualisées dans le projet ChatGPT.
2. Vérifier la synchronisation des quatre documents validés (en particulier la conception V1.1 exacte).
3. Sur instruction expresse uniquement, ouvrir une nouvelle discussion « 05 — Structure du repository » avec le prompt complet de la section 15 de `docs/preparation/04_solutions_techniques.md` V1.1 finale. Produire ensuite `docs/preparation/05_structure_repository.md` sans développement ni création effective de l'arborescence.

Étape 5 non commencée. Attendre la demande explicite de la responsable.

## État courant — après validation de l’étape 5 (27 novembre 2026)

| Étape | État documentaire actuel |
|---|---|
| 0 Organisation | Kit initial créé |
| 1 Conception fonctionnelle | V1.1 validée, copie finale reçue |
| 2 Architecture | V1.1 validée |
| 3 Datasets | V1.1 validée, gates ouverts |
| 4 Solutions techniques | V1.1 validée, compatibilité à vérifier |
| 5 Structure repository | V1.1 finale validée explicitement |
| 6 Guides et contrats | Non commencée |
| 7 Ressources | Non commencée |
| 8 Programme | Non commencée |
| 9 Organisation ChatGPT | Non commencée |
| 10 Environnement | Non commencée |
| 11 Audit | Non commencée |
| Réalisation | Non commencée |

**Progression : 5/11 étapes validées (45,5 %, hors étape 0).** 38 décisions documentaires, dont les 31 précédentes inchangées et S05-01 à S05-07. Aucun avancement d’implémentation attesté.

### Bilan de session

- Fichiers produits : `docs/preparation/05_structure_repository.md`, `docs/management/DECISIONS.md`, `docs/management/STATUS.md` ; copies téléchargeables uniquement, aucun déplacement effectif dans Git.
- Validation reçue : monorepository, arborescence, pyproject, séparation entraînement/évaluation, dépendances et profils CPU/CUDA, deux dockerignore, registres centralisés, contrats complets à l’étape 6.
- Vérification documentaire : reprise de la V1.1 approuvée et conservation des 31 entrées historiques ; la conception 01 V1.1 reçue confirme PNG/JPEG et zoom P0, DICOM UI et réglages avancés P1.
- Non exécuté : commandes CMD du projet, création du code, installations, acquisition, entraînement, tests techniques, Docker, mesures, déploiement. Aucun contrat ni guide de l’étape 6 créé.

### Blocages et prochaines vérifications

Les blocages de la consolidation précédente restent ouverts sauf réception de la copie finale 01 et clarification de son périmètre. Tous : comparer le commit Git, migrer les registres sans écraser, confirmer accords individuels et calendrier 14 jours (étape 8). M1/M2 : droits, labels, indépendance, gates A/B/C. Tous : budget 65/3/7/7/8/7/3 Go et 0 DH, capacité matérielle, wheels/codecs/locks et tests à l’étape 10 selon autorisation. M3 : hébergement conditionnel, droits de diffusion, HTTPS et capacité ; Docker local obligatoire. Aucun résultat scientifique ni accès effectif établi.

### Prochaine action

Enregistrer les trois documents après comparaison avec Git ; conserver historique et corriger les références aux anciens chemins. Réimporter les trois copies finales dans le projet ChatGPT. Ouvrir une nouvelle discussion « 06 — Préparation des guides techniques » uniquement sur instruction explicite. Produire G01–G15, leur index et les trois contrats à cette étape ; validation documentaire avant étape 7, contrôle étape 10, audit étape 11 et confirmation J1. Les règles dépendant des données restent conditionnelles jusqu’à audit et gel. Ne pas commencer l’étape 6 ici.


## État courant — étape 6, index validé et G01 rédigé (27 novembre 2026)

Cette section prévaut sur les états historiques ci-dessus, conservés intégralement.

| Étape | État documentaire actuel |
|---|---|
| 0 — Organisation | Kit initial créé |
| 1 — Conception fonctionnelle | V1.1 validée, copie finale reçue |
| 2 — Architecture | V1.1 validée |
| 3 — Datasets | V1.1 validée, gates ouverts |
| 4 — Solutions techniques | V1.1 validée, compatibilité à vérifier |
| 5 — Structure repository | V1.1 finale validée |
| 6 — Guides et contrats | En cours : index validé ; G01 à valider |
| 7 — Ressources | Non commencée |
| 8 — Programme | Non commencée |
| 9 — Organisation ChatGPT | Non commencée |
| 10 — Environnement | Non commencée |
| 11 — Audit | Non commencée |
| Réalisation | Non commencée |

**Progression globale : 5/11 étapes validées (45,5 %, hors étape 0).**

| Livrable étape 6 | Rédigé | Validé |
|---|---:|---:|
| Index V1.1 | 1/1 | 1/1 |
| Guides G01–G15 | 1/15 | 0/15 |
| Contrats Data, IA, API | 0/3 | 0/3 |
| Total | 2/19 | 1/19 |

### Bilan documentaire

- `docs/preparation/06_index_guides.md` : V1.1 finale, validation explicite reçue. Ordre de rédaction, dépendances et calendrier contractuel approuvés ; aucun contrat validé par anticipation.
- `docs/guides/G01_imagerie_dicom.md` : V1.0 rédigée, proposée pour validation ; aucune validation explicite reçue à ce jour. G02–G15 non commencés.
- `docs/management/DECISIONS.md` et `docs/management/STATUS.md` : consolidation additive de la présente session à partir des copies fournies, historique intact. 38 décisions inchangées.
- Vérifications effectuées : lecture des registres fournis, contrôle des 38 identifiants distincts, présence et en-têtes des deux livrables documentaires. Les vérifications de cohérence et références de G01 sont rapportées dans le guide ; elles ne constituent pas des essais techniques. Aucune nouvelle vérification externe réalisée pendant cette consolidation.
- Non exécuté : installation, acquisition de données, développement applicatif, entraînement, inférence, tests techniques, mesures CPU/GPU/RAM/disque, déploiement. Les exemples du guide sont pédagogiques et théoriques.

### Blocages et prochaine action

Les blocages scientifiques, juridiques et techniques de l'étape 5 restent ouverts : droits, accès, labels, indépendance du test, plan A/B/C opérationnel, codecs, compatibilité, budget réel, hébergement et calendrier. Comparaison avec Git et accords individuels non attestés. Aucune décision technique nouvelle.

1. Comparer ces registres avec les versions Git avant remplacement ; conserver l'historique, puis réimporter les copies de référence dans ChatGPT.
2. Lire et valider explicitement G01 V1.0. Ne pas interpréter le téléchargement ou le classement du fichier comme une validation.
3. Après validation explicite seulement, produire G01 final et préparer G02 `docs/guides/G02_acces_licences_datasets.md` ; attendre ensuite sa validation avant le contrat Data. Respecter l'ordre de l'index, formaliser les trois contrats à l'étape 6, vérifier à l'étape 10, auditer à l'étape 11 et reconfirmer à J1.

**Étape 6 non clôturée. Ne pas passer à l'étape 7 ni à la réalisation.**


## État courant — étape 6, sous-étape S6.2 (après validation G01)

Cette section prévaut sur les précédentes, conservées comme historique.

| Étape | État documentaire |
|---|---|
| 0 | Kit initial créé |
| 1–5 | Validées V1.1 |
| 6 | En cours : index et G01 validés ; G02 rédigé, à valider |
| 7–11 | Non commencées |
| Réalisation | Non commencée |

**Progression globale : 5/11 (45,5 %, hors étape 0).**

| Livrable | Rédigé | Validé |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides | 2/15 | 1/15 |
| Contrats | 0/3 | 0/3 |
| Total | 3/19 | 2/19 |

### Bilan S6.2

- `docs/guides/G01_imagerie_dicom.md` V1.0 : validation documentaire explicite consignée ; aucun changement pédagogique de fond.
- `docs/guides/G02_acces_licences_datasets.md` V1.0 : rédigé, validation attendue. G03–G15 et contrat Data non commencés.
- `docs/management/STATUS.md` : consolidation additive, historique conservé.
- `docs/management/DECISIONS.md` : inchangé octet pour octet ; 38 décisions maintenues. Les anciennes mentions d'attente de G01 dans son journal sont historiques et cet état courant prévaut.
- Vérifications documentaires : consultation de l'index, G01, registres et catalogue 03 ; sources publiques RSNA/Kaggle, Stanford AIMI, PhysioNet et BIMCV. Texte spécifique CheXpert authentifié et règles Kaggle applicables au compte non vérifiés intégralement ; aucune autorisation individuelle établie.
- Non exécutés : installation, inscription/demande d'accès au nom de l'équipe, téléchargement de données, code applicatif, test technique, audit de labels, mesure matérielle, entraînement et déploiement.

### Blocages et suite

M1 : accès et droits par source/version/utilisateur/usage, inventaire de lots, tailles et coût ; M1/M2 : audit labels, groupe patient, indépendance, gel et plan A/B/C ; tous : capacité disque/RAM/GPU, accords individuels et calendrier ; M3 : droits de démo/poids, sécurité et hébergement. Aucun plan Go opérationnel. Commit Git non inspecté ; comparer avant remplacement et réimporter les fichiers de référence.

Prochaine action : validation explicite de G02 V1.0, puis S6.3 `docs/contracts/data_schema.md` seulement. Contrat Data à soumettre à validation séparée avant G03. Contrats complets à l'étape 6, contrôle étape 10, audit 11 et reconfirmation J1. Ne pas passer à l'étape 7 ni à la réalisation.


## État courant — étape 6, S6.3 (27 novembre 2026)

Cette section prévaut sur les sections historiques, conservées intégralement.

| Étape | État documentaire |
|---|---|
| 0 | Kit initial créé |
| 1–5 | Validées V1.1 |
| 6 | En cours : index, G01 et G02 validés ; contrat Data V1.0 rédigé, à valider |
| 7–11 | Non commencées |
| Réalisation | Non commencée |

**Progression globale : 5/11 (45,5 %, hors étape 0).**

| Livrable | Rédigé | Validé |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides | 2/15 | 2/15 |
| Contrats | 1/3 | 0/3 |
| Total | 4/19 | 3/19 |

### Bilan S6.3

- `docs/guides/G02_acces_licences_datasets.md` : V1.0 finale, validation explicite reçue ; contenu pédagogique conservé.
- `docs/contracts/data_schema.md` : V1.0 proposé, validation explicite attendue ; schémas Parquet, registre de droits, conventions de champs, provenance, partitions, gel et interface Dataset spécifiés. Les nouvelles conventions contractuelles restent proposées, mapping et paramètres scientifiques conditionnels.
- `docs/management/STATUS.md` : consolidation additive ; historique intact.
- `docs/management/DECISIONS.md` : inchangé octet pour octet ; 38 décisions maintenues, aucune nouvelle décision ratifiée.
- Vérifications documentaires : consultation des copies de référence, conventions 02–05, index, G01/G02 et registres ; réconciliation des champs et contrôle des chemins. Aucun test technique, installation, acquisition, implémentation, entraînement, mesure ni déploiement.

### Blocages et prochaine action

Droits et accès authentifiés, tailles réelles, audit des annotations, groupement et indépendance, mapping, recette de preprocessing, plan opérationnel A/B/C, isolation effective, compatibilité et ressources restent ouverts. Les accords individuels et le commit Git courant ne sont pas attestés. Contrôle étape 10, audit 11 et reconfirmation J1 selon S05-07. Aucun plan Go opérationnel.

Attendre la validation explicite du contrat Data V1.0 avant de préparer G03 `docs/guides/G03_qualite_preprocessing_annotations.md`. G03–G15, contrat IA et contrat API non commencés. Comparer les fichiers avec Git avant remplacement, puis réimporter les copies actualisées. Ne pas passer à l’étape 7 ni à la réalisation.


## État courant — S6.3, révision du contrat Data (27 novembre 2026)

Cette section prévaut sur les états historiques. Organisation générale V1.0 approuvée ; six corrections demandées et intégrées dans V1.1, validation définitive encore attendue. Index V1.1 et G01/G02 validés ; guides 2/15, contrats rédigés 1/3 et validés 0/3 ; total 4/19 rédigés, 3/19 validés. Préparation 5/11 (45,5 %).

- Fichiers actualisés : `docs/contracts/data_schema.md` V1.1 et ce registre. Historique conservé ; `docs/management/DECISIONS.md` inchangé, 38 décisions.
- Corrections : statut administratif et preuve effective, droits par usage, déduplication par occurrence avec droits/provenance, critères de groupement incertain, intégrité des vues train/val isolées, exemples complets. Conventions contractuelles soumises à approbation.
- Vérifications documentaires uniquement ; aucune installation, acquisition, implémentation, exécution de tests techniques ni mesure. Aucun accès ou plan Go établi. Git non inspecté.
- Blocages précédents maintenus : droits, indépendance, mapping, ressources, compatibilité, isolation effective, accords équipe.
- Prochaine action : attendre validation explicite du contrat Data V1.1 avant G03. Ne pas commencer G03, étape 7 ni réalisation. Contrôle étape 10, audit 11, confirmation J1.


## État courant — S6.4 (27 novembre 2026)

Cette section prévaut sur les états historiques. Index V1.1, G01/G02 V1.0 et contrat Data V1.1 validés explicitement par la porteuse sur le plan documentaire. G03 V1.0 rédigé, validation attendue. G04–G15 et contrats IA/API non commencés.

| Livrables | Rédigés | Validés par la porteuse |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides | 3/15 | 2/15 |
| Contrats | 1/3 | 1/3 |
| Total | 5/19 | 4/19 |

Préparation globale 5/11 (45,5 %, hors étape 0). Réalisation non commencée.

- Fichiers : `docs/contracts/data_schema.md` V1.1 finale (validation consignée, fond préservé), `docs/guides/G03_qualite_preprocessing_annotations.md` V1.0 proposé, présent STATUS. DECISIONS inchangé, 38 décisions.
- Vérifications : lecture du contrat, index, registres et références locales ; sources officielles de preprocessing/annotations recherchées et extraits consultés ; cohérence documentaire des champs et exercices. Aucun test technique, installation, acquisition, implémentation, entraînement, mesure ou déploiement.
- Blocages : droits et accès, audit réel, qualité et seuils, mapping, recette, groupement et indépendance, isolation effective, plan A/B/C, budget/ressources, compatibilité, accords individuels, Git non inspecté. Contrôle étape 10, audit 11, confirmation J1.
- Prochaine action : attendre validation explicite de G03 avant G04 ; comparer avec Git puis réimporter les copies actualisées. Ne pas commencer étape 7 ni réalisation.


## État courant — S6.5 (27 novembre 2026)

Cette section prévaut sur les états historiques. Index V1.1, G01–G03 V1.0 et contrat Data V1.1 validés explicitement par la porteuse. G04 V1.0 rédigé, validation attendue. G05–G15 et contrats IA/API non commencés.

| Livrables | Rédigés | Validés par la porteuse |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides | 4/15 | 3/15 |
| Contrats | 1/3 | 1/3 |
| Total | 6/19 | 5/19 |

Préparation globale 5/11 (45,5 % hors étape 0). Réalisation non commencée. Bloc Medical Data Engineering : 4/4 guides rédigés, 3/4 validés, contrat Data validé ; clôture documentaire conditionnée à validation G04 et revue commune à consigner. Bilan et prompt de transition annexés à G04, aucun nouveau chemin canonique imposé.

- Fichiers : `docs/guides/G03_qualite_preprocessing_annotations.md` V1.0 finale (validation consignée), `docs/guides/G04_splits_dataset_builder.md` V1.0 proposé, présent STATUS. `docs/management/DECISIONS.md` inchangé, 38 décisions.
- Vérifications documentaires : contrat Data V1.1, index, guides et registres disponibles ; sources officielles PyTorch, scikit-learn et Arrow consultées via pages/extraits. Pas de vérification technique des API ni locks ; page Reproducibility redirigée, non comptée comme vérifiée de fond. Aucun test technique, acquisition, installation, implémentation, entraînement, mesure ou déploiement.
- Blocages : droits et accès, audit réel, qualité, mapping, recette, ratios, groupement et indépendance, isolation effective des tests, choix A/B/C, budget/ressources, compatibilité, accords individuels, Git non inspecté. Contrôle étape 10, audit 11, confirmation J1. Aucun plan Go opérationnel.
- Prochaine action : attendre validation explicite de G04 avant G05 `docs/guides/G05_pytorch_cnn_baseline.md`. Ne pas commencer G05/G06, contrat IA, étape 7 ou réalisation. Comparer avec Git avant remplacement et réimporter les versions de référence.


## État courant — clôture documentaire du bloc Medical Data Engineering (S6.5)

Cette section prévaut sur les états historiques. Validation définitive explicite de G04 V1.0 et de la clôture documentaire du bloc Data Engineering par la porteuse. Index V1.1, G01–G04 V1.0 et contrat Data V1.1 validés. Revue individuelle des autres membres non attestée.

| Livrables | Rédigés | Validés par la porteuse |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides | 4/15 | 4/15 |
| Contrats | 1/3 | 1/3 |
| Total | 6/19 | 6/19 |

- Bloc Medical Data Engineering : **5/5 livrables validés (100 % documentaire)**. G01, G02, G03, G04 et contrat Data. Aucun résultat opérationnel attesté.
- Étape 6 : 6/19 livrables validés (31,6 %). Préparation globale : 5/11 étapes validées (45,5 %, hors étape 0). Étapes 7–11 et réalisation non commencées.
- Fichiers : `docs/guides/G04_splits_dataset_builder.md` V1.0 finale, `docs/management/STATUS.md` actualisé additivement. G03 V1.0 finale déjà fournie et conservée sans modification. `docs/management/DECISIONS.md` conservé strictement inchangé, 38 décisions. Contrat Data V1.1 inchangé.
- Vérifications de cette session : lecture des statuts documentaires de G03, G04 et STATUS, actualisation des mentions de validation et contrôle de conservation des fichiers. Aucun test technique, installation, acquisition, implémentation, mesure ou déploiement.
- Blocages maintenus : accès et droits effectifs, audit des annotations et mapping, qualité et recette, ratios, groupes patients et indépendance, isolation des tests, choix A/B/C, budget 0 DH/100 Go et capacités, compatibilité, accords individuels et synchronisation Git. Contrôle étape 10, audit étape 11, confirmation J1 ; aucun Go opérationnel.
- Prochaine action : comparer avec Git et réimporter les versions de référence ; ouvrir une **nouvelle discussion Medical AI Engineering** et lancer S6.6 — G05 uniquement sur instruction explicite. G05–G15 et contrats IA/API non commencés. Ne pas commencer G05 dans la discussion actuelle.


## État courant — S6.6 / G05 PyTorch et CNN de référence (28 novembre 2026)

Cette section **s'ajoute après** la section de clôture documentaire du bloc Medical Data Engineering (S6.5) sans supprimer ni réécrire l'historique précédent. Elle prévaut sur les états historiques antérieurs pour l'avancement documentaire. La validation explicite du bloc Data (G01–G04 et contrat Data V1.1) est confirmée par la porteuse. Revue individuelle M1/M3 à consigner séparément.

| Livrables étape 6 | Rédigés | Validés explicitement par la porteuse |
|---|---:|---:|
| Index des guides V1.1 | 1/1 | 1/1 |
| Guides G01–G15 | 5/15 | 4/15 |
| Contrats Data / IA / API | 1/3 | 1/3 |
| **Total** | **7/19** | **6/19** |

- **Étape et date :** préparation, S6.6, 28 novembre 2026. G05 V1.0 intégralement rédigé, **proposé à validation, non validé**. Étapes 1–5 documentaires validées ; 5/11 étapes validées (45,5 %), étape 6 en cours. Aucune réalisation technique commencée.
- **Fichier ajouté :** `docs/guides/G05_pytorch_cnn_baseline.md` V1.0. La présente section doit être ajoutée dans `docs/management/STATUS.md` par append-only après comparaison avec le dépôt réel. Index, G01–G04 et contrat Data V1.1 inchangés.
- **Décisions :** 38 décisions consolidées conservées ; aucune nouvelle décision validée. `docs/management/DECISIONS.md` **inchangé**. La proposition pédagogique 16/32/64 canaux et les exercices mathématiques ne constituent pas un arbitrage d'architecture ni un mapping approuvé.
- **Vérifications documentaires :** index V1.1, contrat Data V1.1, G04 V1.0 et nomenclature vérifiés à partir des fichiers de projet ; pages de documentation officielle PyTorch consultées et références identifiées. Calculs mathématiques présentés comme démonstrations, non tests d'environnement.
- **Tests techniques exécutés et preuves :** **aucun**. Pas d'installation, acquisition de données, développement de code, import PyTorch, entraînement, benchmark mémoire/latence, ni déploiement. Aucun résultat clinique, performance ou validation externe.
- **Blocages ouverts :** licences et accès réels, harmonisation et exclusivité des labels, recettes de preprocessing, capacité GPU/RAM/stockage, verrouillage des tests, droits cloud/poids, compatibilité des versions candidates, revue M1/M3, synchronisation Git. Contrôle étape 10, audit 11, confirmation J1 attendus ; aucun Go opérationnel.
- **Prochaine action :** faire relire et **valider explicitement G05**. Seulement après, préparer S6.7 G06 — DenseNet121 et transfert ; ensuite S6.8 contrat IA, puis G07/G08/G09/G10 dans cet ordre. Ne pas commencer l'étape 7 ni la réalisation.


## État courant — S6.7 / G06 DenseNet121 et Transfer Learning (28 novembre 2026)

Cette section prévaut sur les états historiques précédents, qui restent conservés. La porteuse a explicitement validé G05 V1.0 sur le plan documentaire et demandé sa finalisation avec deux précisions. G05 final : toutes les alternatives conditionnelles de 03 V1.1 maintenues dans le plan A ; recette définitive de preprocessing soumise aux audits réels. Index V1.1, G01–G05 V1.0 et contrat Data V1.1 validés. G06 V1.0 rédigé, **validation explicite attendue**. G07–G15, contrats IA/API, étapes 7–11 et réalisation non commencés. Revue individuelle M1/M3 non attestée.

| Livrable étape 6 | Rédigés | Validés explicitement par la porteuse |
|---|---:|---:|
| Index des guides | 1/1 | 1/1 |
| Guides G01–G15 | 6/15 | 5/15 |
| Contrats Data / IA / API | 1/3 | 1/3 |
| **Total** | **8/19** | **7/19** |

**Progression :** 7/19 livrables validés (36,8 %), 8/19 rédigés (42,1 %) ; préparation globale inchangée, 5/11 étapes validées (45,5 %, hors étape 0). Bloc Data Engineering : 5/5 livrables validés documentairement. Bloc Medical AI Engineering : G05 validé, G06 soumis à validation ; G07–G10 et contrat IA encore à préparer selon l'ordre approuvé.

### Bilan documentaire S6.7

- **Fichiers :** REMPLACER `docs/guides/G05_pytorch_cnn_baseline.md` par V1.0 finale validée ; AJOUTER `docs/guides/G06_densenet121_transfer_learning.md` V1.0 proposé ; REMPLACER `docs/management/STATUS.md` par le présent fichier après revue Git ; CONSERVER `docs/management/DECISIONS.md`, index, G01–G04, contrat Data, étapes 01–05. Aucune modification du dépôt réel.
- **Historique du registre :** la nouvelle pièce jointe STATUS complète annoncée dans le message n'est pas apparue parmi les fichiers disponibles. La copie complète la plus récente retrouvée dans la bibliothèque du projet (`STATUS(20261127-235946).md`, clôture S6.5) a été lue intégralement et son texte récupéré dans le présent document, suivi de l'entrée S6.6 déjà disponible et de cette nouvelle section S6.7. L'export des octets bruts de la copie bibliothèque n'a pas été autorisé ; la stricte identité octet pour octet avec le fichier Git ou une éventuelle version locale plus récente ne peut pas être certifiée. Comparer avant remplacement, fusionner d'éventuels ajouts locaux. Le présent livrable n'est pas une section additive seule.
- **Décisions :** 38 décisions conservées, aucun nouvel arbitrage ratifié. Les comptes de DenseNet sont des caractéristiques structurelles et calculs théoriques ; la proposition pédagogique de gel BN en mode eval du backbone en E2 sera formalisée au contrat IA. Le mapping exclusif, les hyperparamètres, la recette définitive, le dégel détaillé et le plan opérationnel ne sont pas fixés. Aucun changement de DECISIONS.
- **Vérifications documentaires :** G05 relu ; index V1.1, contrat Data V1.1, registre consolidé et documents pertinents 03–05 consultés ; continuité G01–G04 établie par les statuts, conventions et extraits retrouvés ; source officielle DenseNet torchvision, métadonnées du poids ImageNet, documentation transfert/BN/autograd/transformations et références CVPR recherchées. Pages sources 0.28 et 2.13 servies lors de la consultation, malgré certaines références de recherche plus récentes ; recontrôle exact à l'étape 10. Pages HTML CVF non intégralement accessibles ; vérification limitée aux références/résumés disponibles. Dimensions et nombres de paramètres théoriques, non mesures d'exécution.
- **Tests techniques exécutés et preuves :** aucun. Aucun import de PyTorch, instanciation de DenseNet, téléchargement de poids ou données, installation, implémentation, entraînement, inférence, benchmark mémoire/latence, déploiement ou vérification opérationnelle des accès. Aucune performance médicale ou validation externe attestée.
- **Blocages maintenus :** droits et provenance des sources et poids, audit des labels, exclusivité/mapping, recette et géométrie, qualité et population, groupement et indépendance, isolation des tests, plan A/B/C, ressources et budget, compatibilité des versions/locks, accords individuels et comparaison Git. Aucun Go opérationnel. Contrôles étape 10, audit étape 11 et confirmation J1 restent nécessaires.
- **Prochaine action :** lire et valider explicitement G06 V1.0. Ensuite seulement finaliser G06 et préparer S6.8 `docs/contracts/model_contract.md` (contrat IA). Après validation séparée du contrat IA, vérifier conformité G04–G06 et traiter les écarts par correction approuvée/avenant avant G07. Puis G07→G08→G09→G10, conformément à l'index. Ne pas commencer le contrat IA, l'étape 7 ni la réalisation avant les validations requises.


## État courant — S6.8 / contrat IA (28 novembre 2026)

Cette section prévaut sur les états historiques précédents, qui sont conservés intégralement dans cette copie complète S6.7. La porteuse a explicitement validé définitivement G06 V1.0 sur le plan documentaire. G06 est finalisé sans changement de contenu pédagogique. Étapes 01–05 V1.1, index V1.1, G01–G06 V1.0 et contrat Data V1.1 restent validés par la porteuse. Contrat IA V1.0 rédigé, validation explicite distincte attendue. Revue individuelle M1/M3 et revue commune non attestées. G07–G15, contrat API, étapes 7–11 et réalisation non commencés.

| Livrables étape 6 | Rédigés | Validés explicitement par la porteuse |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides G01–G15 | 6/15 | 6/15 |
| Contrats Data / IA / API | 2/3 | 1/3 |
| **Total** | **9/19** | **8/19** |

**Progression :** étape 6, 9/19 rédigés (47,4 %), 8/19 validés (42,1 %) ; préparation globale inchangée, 5/11 étapes validées (45,5 %, hors étape 0). Bloc Data 5/5 livrables validés. Bloc Medical AI : G05/G06 validés, contrat IA proposé, G07–G10 non commencés. Aucun avancement opérationnel attesté.

### Bilan documentaire S6.8

- **Fichiers :** REMPLACER `docs/guides/G06_densenet121_transfer_learning.md` par V1.0 finale ; AJOUTER `docs/contracts/model_contract.md` V1.0 proposé ; REMPLACER `docs/management/STATUS.md` complet après comparaison Git ; CONSERVER `docs/management/DECISIONS.md` (38 décisions, aucun changement), index, G01–G05, contrat Data V1.1, étapes 01–05, instructions et autres documents. Aucune modification du dépôt réel.
- **Historique :** la copie complète STATUS S6.7 disponible dans la conversation a été conservée octet pour octet comme préfixe du présent fichier ; seule cette section S6.8 est ajoutée. La limite historique de récupération de la version S6.5 (texte bibliothèque, export brut non disponible à l'époque) demeure consignée dans S6.7 ; l'identité du fichier Git local reste à vérifier.
- **Contenu du contrat IA :** frontières Data et API, attestation et isolation, tenseurs, architectures, gel/BN, logits et scores, recette commune versionnée et géométrie, signatures d'inférence/XAI, erreurs, reproductibilité, gel scientifique, six fichiers immuables avec schémas et exemples fictifs, promotion/chargeur sûr, 30 scénarios de tests futurs et 15 critères d'acceptation. Conventions de clés, types, signatures, géométrie, départage et erreurs proposées à validation ; elles ne sont pas une nouvelle décision ratifiée. Les valeurs fictives et paramètres du CNN candidat ne sont pas des configurations opérationnelles.
- **Décisions :** 38 décisions inchangées. Mapping, ordre des classes, recette de preprocessing, hyperparamètres, plan opérationnel, couche XAI, seuils P1 et version exacte du runtime restent conditionnels. Contrat Data V1.1 normatif ; aucune réécriture de ses champs. Pas de changement silencieux de cible ou d'alternative du plan A.
- **Vérifications documentaires :** lecture de la copie consolidée des décisions, étapes 01–05, index, contrat Data, G01–G06 et STATUS ; réconciliation des interfaces et références ; documentation officielle PyTorch/torchvision recherchée (versions stable potentiellement différentes de la paire candidate, recontrôle étape 10) ; contrôle de structure documentaire des fichiers et préservation du préfixe STATUS. Les conventions et exemples n'ont pas été validés par un runtime ou un test de schéma opérationnel.
- **Tests techniques exécutés et preuves : aucun.** Aucune installation, acquisition de données/poids, implémentation applicative, instanciation de modèle, entraînement, inférence, mesure, test matériel ou déploiement. Aucun résultat clinique, performance, indépendance ou autorisation effective attestés.
- **Blocages maintenus :** accès/droits et provenance des données et poids, audits qualité/population/labels/exclusivité, mapping, recette et géométrie, groupes et indépendance, isolation réelle, plan A/B/C, budget 0 DH/100 Go, ressources CPU/RAM/GPU, versions/locks, validation équipe et comparaison Git. Aucun Go opérationnel.
- **Prochaine action :** attendre validation explicite du contrat IA V1.0. Ensuite le finaliser et réaliser uniquement la revue de conformité de G04, G05 et G06 aux contrats Data et IA, avec matrice des écarts, corrections ciblées ou avenant motivé si décision/contrat affecté. Attendre approbation de cette revue et instruction explicite avant G07. Puis G07→G08→G09→G10, contrat API S6.13, et suite de l'index. Contrôle étape 10, audit 11, reconfirmation J1. Ne pas commencer G07, contrat API, étape 7 ni réalisation aujourd'hui.


## État courant — S6.8 / révision du contrat IA V1.1 (28 novembre 2026)

Cette section prévaut sur les états historiques, intégralement conservés. Organisation générale de `docs/contracts/model_contract.md` V1.0 approuvée explicitement par la porteuse ; cinq précisions demandées et intégrées dans V1.1, **validation définitive attendue**. Étapes 01–05, index V1.1, G01–G06 V1.0 et contrat Data V1.1 restent validés. Revue de conformité G04–G06 non commencée ; G07–G15, contrat API, étapes 7–11 et réalisation non commencés.

| Livrables étape 6 | Rédigés | Validés définitivement par la porteuse |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides G01–G15 | 6/15 | 6/15 |
| Contrats Data / IA / API | 2/3 | 1/3 |
| Total | 9/19 | 8/19 |

Préparation globale : 5/11 étapes validées (45,5 %, hors étape 0) ; étape 6 : 9/19 rédigés (47,4 %), 8/19 validés (42,1 %). Bloc Data 5/5 validé. Aucun avancement opérationnel.

- **Fichiers :** REMPLACER `docs/contracts/model_contract.md` par V1.1 et `docs/management/STATUS.md` par ce fichier complet après comparaison Git. CONSERVER `docs/management/DECISIONS.md` inchangé, contrat Data V1.1, G01–G06, index, étapes 01–05 et autres références. Aucun changement du dépôt Git réel.
- **Révision :** (1) méthode scoring explicite pour chaque entrée metrics, température et preuve val, rapports P1 et liens inter-fichiers ; (2) profils de limites Data/web séparés avec recette déterministe et parité sur entrées communes ; (3) DecodeContext typé discriminé, nullabilité, règles PNG/JPEG/DICOM ; (4) commits Git entraînement/export, environnements, preuve de compatibilité et parité ; (5) promotion limited_demo/complete_mvp, matrice des évaluations et reports A/B/C. Exemples fictifs, schémas V1.1, règles cross-file, 38 scénarios de tests futurs et critères d'acceptation mis à jour.
- **Historique :** la copie complète STATUS S6.8 disponible a été conservée octet pour octet en préfixe (40106 octets) ; seule cette section est ajoutée. La limite historique de récupération de S6.5 reste consignée dans S6.7. Comparer avec Git avant remplacement.
- **Décisions :** 38 décisions conservées, aucune nouvelle décision technique ratifiée. Les clés/types et niveaux de promotion sont des conventions contractuelles proposées à validation ; aucun mapping, recette, seuil, hyperparamètre, plan opérationnel ou score réel figé. Les six artefacts restent inchangés en nombre/nom, contrat Data V1.1 et alternatives des plans conservés.
- **Vérifications documentaires :** reprise du texte exact V1.0, des références antérieures et de STATUS ; contrôle de structure (17 sections, 38 scénarios futurs), lecture syntaxique des 17 blocs JSON fictifs, cohérence ciblée des nouvelles clauses. Pas de validation de schéma par moteur ni nouvelle vérification web revendiquée ; références officielles V1.0 conservées.
- **Tests techniques exécutés : aucun.** Aucune installation, acquisition, code applicatif, import PyTorch, instanciation, entraînement, inférence, mesure, test technique ou déploiement. Aucun Go opérationnel ni accord individuel M1/M3 attesté.
- **Blocages :** droits, audits Data et exclusivité, mapping/recette, indépendance et isolation, plan A/B/C, ressources/budget, versions/locks, preuves de scoring/calibration éventuelle, limites et parité, preuve des commits, évaluations et approbations, comparaison Git. Contrôle étape 10, audit 11, confirmation J1.
- **Suite :** attendre validation définitive explicite du contrat IA V1.1. Ensuite seulement finaliser le contrat et réaliser la revue de conformité G04–G06 aux contrats Data et IA ; corrections ciblées à approuver ou avenant motivé. Attendre validation de cette revue et instruction explicite avant G07. Ne pas commencer G07, contrat API, étape 7 ou réalisation.


## État courant — S6.8 / validation définitive IA et revue G04–G06 (28 novembre 2026)

La porteuse valide définitivement le contrat IA V1.1 sur le plan documentaire. Index, G01–G06 et contrats Data/IA V1.1 validés ; revue G04–G06 effectuée sur documents, approbation attendue. Les guides restent intacts.

| Livrable | Rédigés | Validés |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides | 6/15 | 6/15 |
| Contrats | 2/3 | 2/3 |
| Total | 9/19 | 9/19 |

Préparation globale 5/11 (45,5 %), étape 6 : 9/19 (47,4 %) validés. La revue transversale ne constitue pas un vingtième livrable de l'index.

- Fichiers : REMPLACER `docs/contracts/model_contract.md` par V1.1 finale (statut/journal uniquement), REMPLACER ce STATUS complet après comparaison Git ; CONSERVER G04–G06, Data V1.1, index, étapes 01–05, `docs/management/DECISIONS.md` (38 décisions). Rapport de revue Markdown séparé, sans nouveau chemin canonique imposé.
- Vérifications documentaires : documents originaux complets G04–G06, Data/IA, registre consolidé, étapes 01–05, index et STATUS ; matrice de 22 contrôles (10 conformes, 9 conformes sous conditions opérationnelles, 3 précisions rédactionnelles). Aucun écart bloquant de fond détecté. Corrections proposées C01 G04 §15 (repli non automatique), C02 G05 §7 (chemins/hashes autorisés vs réservés), C03 G06 §16 (empreinte poids obligatoire). Aucune appliquée avant accord.
- Historique : copie S6.8 V1.1 conservée intégralement en préfixe ; limite historique S6.5 inchangée. Git réel non inspecté, comparaison nécessaire.
- Tests techniques exécutés : aucun. Aucun code, modèle, acquisition, installation, entraînement, mesure ou déploiement.
- Blocages : droits, mapping/recette et plan, audit patients et isolation, ressources/locks, provenance et empreintes, preuves de parité et évaluations, accords individuels M1/M2/M3. Aucun Go opérationnel. Contrôle étape 10, audit 11, reconfirmation J1.
- Suite : attendre approbation explicite de la revue et des corrections proposées ; appliquer uniquement les corrections approuvées, puis G07 sur instruction explicite. G07–G15, contrat API, étapes 7–11 et réalisation non commencés.


## État courant — S6.9 / revue G04–G06 validée et G07 rédigé (28 novembre 2026)

La porteuse valide définitivement la revue de conformité documentaire G04–G06 et approuve les trois corrections ciblées C01, C02 et C03. Le contrat IA V1.1 et le contrat Data V1.1 restent définitivement validés. G07 V1.0 est rédigé et soumis à validation ; G08 non commencé.

| Livrable | Rédigés | Validés par la porteuse |
|---|---:|---:|
| Index | 1/1 | 1/1 |
| Guides | 7/15 | 6/15 |
| Contrats | 2/3 | 2/3 |
| Total | 10/19 | 9/19 |

Préparation globale : 5/11 étapes validées (45,5 %, hors étape 0). Étape 6 : 10/19 livrables rédigés (52,6 %), 9/19 validés (47,4 %). La revue de conformité ne constitue pas un vingtième livrable. Réalisation non commencée ; le bloc Medical Data Engineering reste clôturé sur le plan documentaire.

- **Corrections approuvées :** C01 G04 §15 (CPU et repli A/B/C non automatique, préserver externe admissible), C02 G05 §7 (chemins relatifs, tailles et hashes train/val autorisés uniquement au périmètre habilité, interdiction de divulguer ou de lire les tests), C03 G06 §16 (provenance des poids nommés et SHA-256 complet vérifié obligatoire lors de l’acquisition autorisée ; empreinte fournisseur si disponible). C02 et C03 appliquées aux passages originaux des fichiers complets accessibles ; tout autre contenu pédagogique conservé. C01 approuvée et fournie sous forme de remplacement textuel exact dans une fiche séparée, non un guide complet : l’original G04 est consultable en texte intégral indexé mais l’export brut de ses deux copies retrouvées a été refusé. Appliquer C01 localement et réimporter G04 complet corrigé ; ne pas écraser par une reconstruction approximative. Application locale non attestée. Revue définitivement validée, aucun écart bloquant de fond ; suivi documentaire de C01 reste ouvert.
- **G07 :** vingt rubriques, E2→E3 (dégel dernier bloc), politiques BN proposées, calcul des gradients et paramètres, SGD/AdamW, LR différenciés, scheduler et early stopping, CE pondérée et agrégation exacte, protocoles E1–E5, multisource et biais, fragments de lecture train/val, AMP/accumulation conditionnelles, 15 exercices corrigés, 24 tests futurs et 12 critères d’acceptation. Valeurs et politiques d’optimisation candidates, non ratifiées ; mapping, ordre classes, recette et plan opérationnel restent conditionnels. G08 reste propriétaire des métriques, calibration/abstention et évaluation approfondie. Aucun nouvel identifiant de décision.
- **Fichiers :** AJOUTER `docs/guides/G07_finetuning_entrainement_multisource.md` ; REMPLACER `docs/guides/G05_pytorch_cnn_baseline.md`, `docs/guides/G06_densenet121_transfer_learning.md` par les copies corrigées ; CORRIGER seulement G04 §15 dans sa copie locale selon C01 ; REMPLACER `docs/management/STATUS.md` complet après comparaison Git ; CONSERVER `docs/management/revue_conformite_G04_G06.md`, `docs/management/DECISIONS.md` (38 décisions), les deux contrats, étapes 01–05, index et G01–G03. La fiche C01 est un auxiliaire de report, sans nouveau chemin canonique obligatoire. Le dépôt Git réel n’a pas été inspecté ni modifié.
- **Historique :** les 46 240 octets de la version STATUS précédente ont été conservés intégralement en préfixe ; seule cette section est ajoutée. La limite historique de récupération S6.5 reste consignée. Aucun registre de décisions n’est réécrit à partir de la copie initiale obsolète.
- **Vérifications documentaires :** lecture des sources originales disponibles (G04 via texte indexé, G05/G06 et IA via copies complètes locales), Data V1.1, registre consolidé, index, étapes 01–05, G01–G03, revue et STATUS ; contrôle ciblé des corrections, présence des 20 rubriques et cohérence des formes, formules et règles. Recherche de pages/extraits officiels PyTorch sur AdamW, CE, autograd, BN, scheduler, AMP, DataLoader et checkpoints ; certaines pages stable redirigent et ne sont pas assimilées à des API installées ou testées. La note Reproducibility reste renvoi officiel à relire. Les fragments de code figurent uniquement en support de lecture dans le Markdown, non en fichiers exécutables.
- **Tests techniques exécutés : aucun.** Aucune installation, acquisition, import PyTorch, création de modèle ou code applicatif, entraînement, mesure, inférence, exécution technique ni déploiement. Aucun checkpoint, poids ou donnée acquis. Les calculs sont théoriques ou fictifs ; aucun résultat réel revendiqué.
- **Blocages :** report local C01 et comparaison Git, droits réels et preuves des poids, audits qualité/mapping/exclusivité et recette, groupes/indépendance, isolation effective tests, plan A/B/C, budget 0 DH/100 Go et capacité, compatibilité/locks, choix candidats de LR/batch/BN/scheduler/arrêt et protocole comparatif à approuver, accords individuels M1/M2/M3 non attestés. Aucun Go opérationnel. Contrôle étape 10, audit étape 11 et reconfirmation J1.
- **Suite :** attendre validation explicite G07 V1.0 et confirmer le report local C01 ; ensuite seulement finaliser G07 et préparer S6.10 `docs/guides/G08_metriques_calibration_validation_externe.md` conformément au prompt du guide. Ne pas commencer G08, G09–G15, contrat API, étapes 7–11 ou réalisation sans autorisation et gates prévues.


## Journal S6.10 — 28 novembre 2026 : G07 final, G08 proposé

- Validation explicite définitive de G07 V1.0 reçue. §4.6 clarifié conformément à la demande : un pas sauté par GradScaler ne fait avancer ni le compteur des updates effectifs ni le scheduler par update ; scaler.update() reste nécessaire ; ne pas inférer le succès à partir du retour None de scaler.step(), contrôle de détection à vérifier en réalisation. Statut et journal final ajoutés, reste pédagogique conservé.
- C01 : porteuse annonce G04 complet corrigé joint. Recherche du fichier dans le runtime et les résultats conversation/bibliothèque : seules anciennes copies indexées retrouvées ; aucun G04 corrigé accessible. Ne pas déclarer vérification réussie. Réimporter G04 complet et contrôler le remplacement exact §15 ultérieurement ; aucune réécriture du guide. G05/G06 corrigés conservés sans changement. La revue G04–G06 reste validée.
- G08 V1.0 proposé : 20 rubriques, matrice et comptes OvR, accuracy/précision/rappel/spécificité/FPR/FNR, F1 macro/micro/weighted, ROC/PR/AP/AUC, classes absentes, bootstrap par patient/composantes, biais et domain shift, calibration/temperature/ECE/Brier/abstention P1, collecte PyTorch/scikit-learn conceptuelle, protocoles E1–E5 et A/B/C, promotion et metrics.json strictement IA V1.1. 20 exercices corrigés, 25 questions, 32 tests futurs, 12 critères d’acceptation, 11 références. Macro stricte, Brier non divisé, bins, IC et critères val/P1 proposés, à approuver avant gel ; aucun seuil définitif ni décision numérotée nouvelle.
- Fichiers : REMPLACER docs/guides/G07_finetuning_entrainement_multisource.md par finale validée ; AJOUTER docs/guides/G08_metriques_calibration_validation_externe.md ; REMPLACER docs/management/STATUS.md après comparaison Git. CONSERVER G01–G06, revue, étapes 01–05, index, contrats Data/IA V1.1 et DECISIONS.md (38 décisions). Historique STATUS précédent conservé intégralement en préfixe (51 659 octets) ; limites de récupération historiques inchangées.
- Vérifications documentaires : références originales indexées 01–05, registre consolidé, index, Data, G01–G04 anciennes copies ; contrats IA et G05–G07 disponibles localement ; recherche officielle scikit-learn, PyTorch AMP, SciPy et Guo et al. PMLR. Contrôle des 20 rubriques et syntaxe de l’exemple JSON documentaire ; aucune validation technique de schéma/runtime. Calculs sur papier, aucun résultat réel. Git réel et accords individuels non inspectés.
- Tests techniques exécutés : aucun. Aucune installation, acquisition, implémentation, import PyTorch/scikit-learn, évaluation réelle, entraînement, inférence ou mesure. Aucune donnée, poids ou checkpoint acquis.
- Blocages : G04 corrigé non accessible, comparaison Git, droits et accès, audit mapping/exclusivité/recette, groupes et indépendance, isolation, choix plan, capacités et locks, conventions de métriques et protocole comparatif à ratifier, accord équipe. Budget 0 DH et 100 Go maintenu. Contrôle étape 10, audit 11 et reconfirmation J1 nécessaires.
- Progression : préparation 5/11 (45,5 %) ; index 1/1 validé ; guides 8/15 rédigés et 7/15 validés ; contrats 2/3 rédigés et validés ; total 11/19 rédigés (57,9 %), 10/19 validés (52,6 %). Revue ne compte pas comme livrable supplémentaire.
- Suite : attendre validation explicite de G08, puis seulement finaliser G08 et préparer S6.11 G09 — Grad-CAM et explicabilité, selon le prompt du guide. G09 non commencé ; aucune réalisation technique.


## Journal S6.11 — 28 novembre 2026 : G08 final et livraison G09 V1.0

- **Validation :** G08 V1.0 définitivement validé sur le plan documentaire par la porteuse. Lors de la première réponse S6.11, orientation G09 proposée mais fichiers non livrés ; l’orientation est ensuite approuvée, sans validation de G09. La présente reprise livre effectivement les deux guides prioritaires. G09 V1.0 reste soumis à validation explicite ; G10 non commencé.
- **G08 :** seul le statut d’en-tête a été remplacé et un journal de validation ajouté ; vérification documentaire réversible du contenu original conservé à l’identique. Aucun changement des conventions pédagogiques, calculs, exercices, fragments ou références ; paramètres et preuves opérationnelles restent à approuver avant gel.
- **G09 :** 20 rubriques, XAI/CAM/Grad-CAM/Grad-CAM++, gradient du logit et dérivation alpha, relation GAP+Linear, exemple numérique complet, shapes CNN/DenseNet, capture connectée et ReLU in-place, eval/grad/gel BN, interpolation bilinéaire, Geometry canonique, resize/crop/padding et masque de couverture, normalisation sur région valide, erreurs contractuelles, parité et nettoyage/concurrence, 20 exercices corrigés, 30 questions, 36 scénarios de tests futurs, 12 critères d’acceptation, 9 références reprises de la recherche précédente. Aucun seuil clinique ni couche finale arrêté. Interpolation masquée, align_corners=False, extension bord, tolérances numériques, traitement des échecs isolés, capture post_relu, float32 et sérialisation des forwards constituent des propositions techniques à valider et vérifier, pas de nouvelles décisions numérotées.
- **Référentiel et vérification :** reprise du travail documentaire antérieur (38 décisions, préparation 01–05, index, Data V1.1, revue et G01–G04 indexés lors des sessions précédentes) ; relecture directe du contrat IA V1.1 local, G05–G08 et STATUS local, clauses de Geometry/GradCAMResult/GradCAMConfig/IAError, exemple JSON identique à IA §7.4, contrôle des rubriques/identifiants et calculs arithmétiques documentaires. Pas de nouvelle recherche bibliographique, conformément à la demande ; liens et références repris de la réponse précédente, compatibilité effective non vérifiée. Aucun audit Git réel ni accord individuel des autres membres attesté.
- **C01 :** G04 complet corrigé reste inaccessible dans le runtime, vérification ouverte ; ne pas recréer G04 ou prétendre contrôle réussi. G05/G06 corrigés et G07 validé conservés. Ce suivi ne bloque pas la livraison documentaire G09.
- **Fichiers :** REMPLACER `docs/guides/G08_metriques_calibration_validation_externe.md` par V1.0 finale ; AJOUTER `docs/guides/G09_gradcam_explicabilite.md` V1.0 proposée ; REMPLACER `docs/management/STATUS.md` complet après comparaison Git. CONSERVER contrats Data/IA V1.1, DECISIONS.md (38 décisions), index, étapes 01–05, G01–G07 et rapport de revue. Historique STATUS antérieur (55 257 octets) conservé intégralement en préfixe ; limites historiques de récupération inchangées.
- **Tests techniques exécutés : aucun.** Aucune installation, acquisition, implémentation applicative, import PyTorch/scikit-learn, entraînement, inférence, test de modèle, mesure ou déploiement. Seules opérations de rédaction et contrôle documentaire des fichiers ; aucun résultat Grad-CAM, image de patient ou poids acquis.
- **Blocages :** accès/droits, mapping/exclusivité/recette, preuve d’indépendance et isolation, plan A/B/C, compatibilité/locks, ressources CPU/GPU/RAM et budget 0 DH/100 Go, point de capture exact et tolérances à vérifier, preuve géométrique/numérique, accords équipe, report C01 et comparaison Git. Aucune promotion opérationnelle. Contrôle étape 10, audit 11, confirmation J1 avant réalisation. Grad-CAM n’est pas une segmentation, une détection validée ni une preuve de localisation clinique.
- **Progression :** préparation 5/11 (45,5 %, hors étape 0), index 1/1 validé, guides 9/15 rédigés et 8/15 validés, contrats 2/3 rédigés et validés, total 12/19 rédigés (63,2 %) et 11/19 validés (57,9 %). Revue G04–G06 validée, non comptée comme livrable supplémentaire.
- **Suite :** attendre validation définitive de G09 V1.0 ; ensuite seulement finaliser G09 et préparer S6.12 — G10 suivant le prompt de fin de guide. G10, contrat API et réalisation non commencés.


## Journal S6.12 — 28 novembre 2026 : G09 final validé, G10 proposé et bilan de clôture IA

- **Validation reçue :** G09 V1.0 définitivement validé par la porteuse ; version finale déjà fournie, téléchargée et enregistrée selon son message. Aucun changement de G09 ni des guides antérieurs dans cette session. G10 V1.0 complet et bilan de clôture du bloc Medical AI Engineering soumis à validation explicite conjointe. Le bloc n'est pas encore définitivement clôturé. Le contrat API S6.13 n'est pas commencé.
- **G10 :** 20 rubriques pédagogiques, 22 exercices corrigés, 28 questions de maîtrise, 44 scénarios de tests futurs et 13 critères d'acceptation opérationnels, annexe A bilan de clôture et prompt suivant, annexe B exemples fictifs repris d'IA V1.1 §§7.4 et 11. Thèmes : sélection val, état vs checkpoint, six fichiers, chargement local sûr, hashes/TOCTOU, reconstruction CNN/DenseNet weights=None, schémas/cross-file, contexte typé et recette commune, scores/abstention conditionnelles, Grad-CAM/parité, erreurs/ressources/latence, commits entraînement/export et promotion. Aucun septième fichier, aucune nouvelle route, aucun nouveau choix scientifique ratifié.
- **Référentiel :** reprise des lectures complètes précédentes du registre consolidé 38 décisions, étapes 01–05, index V1.1, Data V1.1 et G01–G04 indexés ; relecture locale du contrat IA V1.1 final, G09 final, STATUS, références et contraintes de revue. Les guides G05–G08 restent disponibles et conservés ; pas de nouvelle revue exhaustive G01–G08. Recherche documentaire ciblée d'extraits officiels PyTorch/Torchvision (sérialisation, torch.load, DenseNet, CUDA et état), pages Python hashlib/json ouvertes. Vérification documentaire de présence des 20 rubriques, 44 IDs et syntaxe des exemples JSON, non des validateurs applicatifs. Compatibilité effective et dépôt Git réel non vérifiés.
- **C01 :** version G04 corrigée non disponible dans les fichiers de travail ; vérification ouverte, non bloquante pour G10. Ne pas recréer G04. C02/C03, G05/G06 corrigés, G07–G09 validés conservés. Revue G04–G06 déjà approuvée.
- **Fichiers :** AJOUTER `docs/guides/G10_inference_export_artefacts.md` (inclut bilan annexe A, aucun nouveau chemin obligatoire) ; REMPLACER `docs/management/STATUS.md` complet après comparaison Git. CONSERVER G09 final et G01–G08, contrats Data/IA V1.1, index, étapes 01–05, revue et `docs/management/DECISIONS.md` (38 décisions). Historique STATUS disponible de 59 734 octets conservé intégralement comme préfixe ; seules ces lignes sont ajoutées. Les limites historiques de récupération déjà consignées restent inchangées.
- **Tests techniques exécutés : aucun.** Aucune installation, acquisition, implémentation applicative, import de PyTorch, création de modèle, entraînement, inférence, benchmark, mesure réelle ni déploiement. Contrôles de texte et rédaction Markdown uniquement ; aucun des six artefacts de modèle créé.
- **Clôture IA proposée :** G05–G10 rédigés 6/6, validés 5/6 ; contrat IA validé 1/1 ; bloc 7/7 rédigés, 6/7 validés hors rapport transversal. Après validation G10 et bilan : clôture documentaire du bloc 7/7, distincte d'une validation technique, d'une revue individuelle et de la clôture globale étape 6. Transfert M1/Data vers M2/IA et M2 vers M3 documenté ; M3 ne reçoit pas de données de recherche.
- **Progression actuelle :** préparation globale 5/11 (45,5 %, hors étape 0) ; index 1/1 validé, guides 10/15 rédigés et 9/15 validés, contrats 2/3 rédigés et validés ; total 13/19 rédigés (68,4 %) et 12/19 validés (63,2 %). Après validation G10 : 13/19 validés. Revue transversale et bilan non comptés comme livrables supplémentaires. Réalisation non commencée.
- **Blocages :** accès/droits sources/poids/cloud, mapping et recette audités, indépendance et isolation effective, plan A/B/C, budget réel, CPU/GPU/RAM, locks et codecs, couche XAI et tolérances, mesures et évaluations autorisées, preuve provenance/parité, report C01, accords individuels et synchronisation Git. Aucun Go opérationnel ; contrôle étape 10, audit 11 et confirmation J1. Choix candidats de concurrence, latence et optimisation soumis à vérification ; aucune dépense ni seuil de performance imposé.
- **Suite :** attendre validation explicite G10 V1.0 ET bilan annexe A ; ensuite finaliser G10 et, sur instruction explicite, préparer uniquement S6.13 — `docs/contracts/api_contract.md`, selon le prompt en annexe A. Ne pas commencer contrat API, G11–G15, étapes 7–11 ou réalisation sans validation et autorisation requises.


## Journal S6.12 — 28 novembre 2026 : validation finale G10 et clôture documentaire Medical AI Engineering

- **Validation explicite :** la porteuse valide définitivement G10 V1.0 et le bilan de clôture présenté dans son annexe A. Bloc Medical AI Engineering clôturé sur le plan documentaire : G05–G10 (6/6) et contrat IA V1.1 (1/1), soit **7/7 livrables validés (100 %)**. Revue G04–G06 validée, hors décompte des livrables. Cette clôture ne constitue ni une validation technique, ni un accord individuel des autres membres, ni une autorisation de réalisation.
- **Fichiers modifiés :** `docs/guides/G10_inference_export_artefacts.md` : uniquement statut d’en-tête et mentions de validation/clôture/progression dans l’annexe A ; contenu pédagogique, exercices, tests futurs, références, exemples JSON et prompt historique conservés. `docs/management/STATUS.md` : ajout de ce journal ; les 64 439 octets de la version précédente disponible sont conservés intégralement en préfixe. Limites historiques de récupération inchangées. Remplacer ces deux fichiers dans Git après comparaison.
- **Conservation :** 38 décisions consolidées inchangées ; contrats Data et IA V1.1, G01–G09, index V1.1, étapes 01–05 et revue de conformité conservés. Aucun septième artefact de modèle ni nouveau livrable obligatoire. Budget 0 DH et 100 Go maintenu.
- **C01 :** correction approuvée ; G04 complet corrigé non accessible dans les fichiers de travail, intégration effective toujours à vérifier. Ne pas recréer G04. Ce suivi ne bloque pas la clôture documentaire.
- **Progression :** préparation globale 5/11 validées (45,5 %, hors étape 0) ; index 1/1 validé ; guides 10/15 rédigés et validés ; contrats 2/3 rédigés et validés ; étape 6 **13/19 livrables rédigés et validés (68,4 %)**. Bloc Data 5/5 validés ; bloc IA 7/7 validés ; six livrables Full Stack restent à préparer (contrat API et G11–G15).
- **Tests techniques : aucun.** Aucune installation, acquisition, implémentation, exécution technique, inférence, mesure ou entraînement. Seules les modifications documentaires demandées et le contrôle de conservation des textes sont effectués. Git réel non inspecté.
- **Blocages opérationnels :** droits et accès, mapping/recette audités, indépendance et isolation, plan A/B/C, capacités et budget mesurés, locks, provenance/parité, évaluations, accords individuels et synchronisation Git. Contrôle étape 10, audit 11, confirmation J1 avant réalisation.
- **Suite :** fin de cette discussion Medical AI Engineering. La préparation Full Stack sera poursuivie dans une nouvelle discussion dédiée sur instruction explicite de la porteuse. S6.13 — contrat API non commencé ; G11–G15 et réalisation non commencés.

## Journal S6.13 — 28 novembre 2026 : révision du contrat API V1.1, validation définitive en attente

- **Validation reçue :** l'organisation générale du contrat API V1.0 est approuvée par la porteuse ; son contenu définitif ne l'est pas. Les onze corrections demandées sont traitées dans la proposition V1.1. Aucun nouveau guide commencé.
- **Référentiel retrouvé et confronté textuellement :** contrat IA V1.1 final (`model_contract (2).md`), contrat Data V1.1 (`data_schema(3).md`), DECISIONS consolidé 38 IDs (`DECISIONS(20261127-235947).md`), STATUS complet S6.12 (`STATUS (7).md`), étapes 01–05 et avenant 01, index V1.1, G01–G10 et fiche C01. Les sections exactes et la provenance des copies figurent aux §§0 et 12.1 du contrat API. Les fichiers de la bibliothèque du projet ont été consultés en extraction textuelle, pas par export binaire original ; Git réel non inspecté.
- **Contrat API V1.1 :** six routes inchangées ; projection explicite de PredictionResult et GradCAMResult, Geometry/GeometryOp et convention xy_pixel_edges, transport proposé float32 little-endian Base64 et masque booléen en octets 0/1, schémas Pydantic/OpenAPI conceptuels, métriques et rapports calibration/abstention conformes aux types IA, matrice des 21 codes IA, gates limited_demo/complete_mvp pour A/B/C, aucun mock promu, garde de tous forwards pendant capture Grad-CAM, DecodePolicy/web_limits distincts des plafonds HTTP, droits et purge, 50 scénarios futurs, matrice de confrontation en 11 points.
- **Avenant AV-API-01 proposé, non appliqué :** PreparedImage n'expose pas les pixels canoniques attendus par le Viewer (IA §§6.3 et 7.1). Proposition d'une sortie d'affichage issue du même pipeline, PNG 8 bits pour affichage uniquement, liée au contexte et à la géométrie ; aucune quantification CAM ni nouveau preprocessing backend. Approbation explicite et revue M2/M3 requises avant mise à jour versionnée de l'interface IA et validation du chemin prédictif. Contrat IA V1.1 inchangé aujourd'hui. Les adaptations HTTP et choix d'encodage restent soumis à validation. Limites numériques, capacités, tolérances et preuves opérationnelles à confirmer après mesures autorisées.
- **Cohérence G10 :** note ciblée sur §9.5 ; écart de parité isolé CAM_FAILED peut être partiel, CONTEXT_MISMATCH reste échec entier HTTP 500 conformément à IA §9. Aucune modification de G10. **C01 :** fiche de correction approuvée retrouvée ; la copie G04 consultée conserve au §15 l'ancien passage visé. Vérification d'intégration du correctif dans G04 complet maintenue ouverte ; ne pas recréer le guide.
- **Fichiers :** remplacer `docs/contracts/api_contract.md` V1.0 de travail par V1.1 soumise à validation ; `docs/management/STATUS.md` : seul ce journal est ajouté au texte complet S6.12 récupéré, sans reconstruire ni modifier les sections antérieures. Conserver DECISIONS (38), Data/IA V1.1, G01–G10, index, 01–05 et revue. Aucun septième artefact IA, aucune nouvelle route, aucun autre livrable obligatoire.
- **Contrôles documentaires :** 25 blocs JSON analysés syntaxiquement (rejet des clés dupliquées et constantes non JSON), longueurs Base64 illustratives contrôlées, 50 IDs de scénarios futurs présents. Préfixe de l'extraction STATUS S6.12 : 67,245 octets conservés exactement (SHA-256 de l'extraction : `c8d026c97ee419ac2056bf7baa08c2f744a1d8fcfa1f24b63fb0756e22498716`). Le fichier source de la bibliothèque est annoncé à 67 246 octets ; extraction récupérée 67 245 octets, vraisemblablement le saut de ligne final. L'export brut ayant été refusé, aucune certification binaire de l'original ni du dépôt Git ; comparaison de l'original Git recommandée avant remplacement. Aucun historique reconstruit à partir de résumés.
- **Tests techniques exécutés : aucun.** 50 scénarios API not_run. Aucune installation, acquisition, implémentation applicative, exécution technique, inférence, modèle chargé, entraînement, mesure réelle ou déploiement. Les exemples `toy-*` sont uniquement des illustrations de schéma ; aucune release ni évaluation réelle créée ou promue.
- **Progression :** préparation globale 5/11 validées (45,5 %, hors étape 0). Étape 6 : index 1/1 validé, guides 10/15 rédigés et validés, contrats 3/3 rédigés dont 2/3 validés, total 14/19 rédigés (73,7 %) et 13/19 validés (68,4 %). Data 5/5 et IA 7/7 validés ; Full Stack 1/6 rédigé, 0/6 validé. Après validation définitive API : 14/19 validés. Budget 0 DH/100 Go et Docker local inchangés, hébergement conditionnel.
- **Blocages et suivi :** décision AV-API-01, clarification G10 et C01, preuves de droits et d'accès, audit mapping/recette, plan A/B/C et isolation, ressources et limites Web mesurées, locks/codecs, provenance/parité, évaluations, accords individuels, synchronisation Git. Aucun Go opérationnel ; étape 10, audit 11 et confirmation J1 avant réalisation.
- **Suite :** attendre validation définitive explicite du contrat API V1.1 et décision sur AV-API-01 ; appliquer la procédure d'avenant seulement après accord. G11–G15 non commencés ; G11 uniquement sur instruction après validation. Ne pas commencer la réalisation.


## Journal S6.13 — 28 novembre 2026 : intégration AV-API-01 et validation conjointe attendue

- **Approbation explicite reçue :** corrections API V1.1 et conventions HTTP (Base64 float32 little-endian, masque bool 0/1) approuvées ; AV-API-01 approuvé. Rédaction finale conjointe IA V1.2, API V1.2, G10 V1.1 à valider avant G11.
- **Fichiers modifiés :** `docs/contracts/model_contract.md` V1.2 : CanonicalDisplay obligatoire dans PreparedImage, projection visuelle PNG 8 bits, traçabilité, bornes/durée de vie, exemple et assertions futures ; `docs/guides/G10_inference_export_artefacts.md` V1.1 : seuls passages concernés PreparedImage et CAM_FAILED/CONTEXT_MISMATCH, références et journal ; `docs/contracts/api_contract.md` V1.2 : interface intégrée, versions/documentation et matrice ciblée, transport déjà approuvé préservé ; `docs/management/STATUS.md` : ce journal seul ajouté.
- **Conservation :** Data V1.1, DECISIONS 38 IDs, G09 et autres guides, index/01–05 inchangés. G09 §§7,14 compatibles avec champ additif non consommé par XAI et distinction identité/échec isolé ; aucune recréation. Six endpoints, six artefacts, artifact_schema_version 1.1, plans A/B/C, 0 DH, 100 Go, Docker local et hébergement conditionnel inchangés. Aucune nouvelle valeur scientifique ou opérationnelle.
- **Contrôles documentaires :** JSON syntaxique sans doublons ni constantes non JSON : IA 17, G10 14, API 25 blocs. Tous les blocs IA et G10 conservés textuellement ; blocs API conservés sauf champs api_version et model_contract_version passés à 1.2. Préfixe STATUS S6.13 de 72507 octets conservé exactement (SHA-256 `b9210e47633aa4daf46f138c91508219ed68fb23eb1c19b9ce2f1330584b6e59`). IA/G10 réassemblés depuis les extractions textuelles complètes en deux parties, indentation de la ligne de jonction restaurée ; octets Git originaux non certifiés. Aucun test de schéma exécutable ni test technique.
- **C01 :** suivi ouvert, aucune preuve d'intégration du G04 corrigé. Revue M1/M2/M3, accès/droits, audit mapping/recette, limites Web, capacité, parité, promotion et évaluations à démontrer ; Git réel non inspecté.
- **Progression :** 14/19 rédigés, 13/19 validés au dernier jalon, les révisions des livrables IA/G10 déjà comptés ne sont pas de nouveaux livrables ; validation conjointe requise pour leurs versions révisées et pour le quatorzième livrable API. Préparation 5/11. G11–G15 non commencés.
- **Tests techniques exécutés : aucun.** Aucun développement applicatif, installation, acquisition, entraînement, inférence, mesure ni déploiement. Suite : validation conjointe explicite, ensuite seulement G11 sur instruction.


## Journal S6.13 — 28 novembre 2026 : validation définitive conjointe et clôture documentaire

- **Validation explicite reçue de la porteuse :** IA V1.2, API V1.2, G10 V1.1, intégration AV-API-01 et matrice ciblée définitivement validées sur le plan documentaire. S6.13 clôturée, 14/19 livrables validés (73,7 %). Les accords individuels M1/M2/M3 et preuves opérationnelles ne sont pas présumés. Passage à S6.14 explicitement demandé.
- **Finalisations :** `docs/contracts/model_contract.md` V1.2 finale et `docs/contracts/api_contract.md` V1.2 finale : uniquement statuts/journaux et références de validation ; `docs/guides/G10_inference_export_artefacts.md` V1.1 finale : statut/journal et précision demandée du pseudocode §9.5, CAM_FAILED isolé partiel HTTP 200 si base valide, CONTEXT_MISMATCH HTTP 500 entier, sans résultat. Aucune modification de fond restante ; les anciens bilans/prompts sont historiques.
- **Conservation :** DECISIONS 38, Data V1.1, index V1.1, guides G01–G09 et autres documents inchangés. Six endpoints, six artefacts, versions schémas Data/artefacts 1.1, IA/API 1.2 et plans A/B/C inchangés ; 0 DH, 100 Go, Docker local et mise en ligne conditionnelle. C01 ouvert, G04 corrigé non attesté. Aucun test technique.

## Journal S6.14 — 28 novembre 2026 : G11 FastAPI et Backend d'inférence, soumis à validation

- **Livrable :** `docs/guides/G11_fastapi_backend_inference.md` V1.0, 20 rubriques de l’index §5, 20 exercices corrigés, 20 questions de maîtrise, fragments pédagogiques non exécutés, 40 scénarios de tests futurs not_run, 8 critères d’acceptation opérationnels. Références : 38 décisions consolidées, copies 01–05, index V1.1, Data V1.1, IA/API V1.2 finales et G01–G10, STATUS complet. Aucun nouvel algorithme scientifique, schéma concurrent, route ni artefact. M3 pilote, M2/M1 relecteurs à attester.
- **Portée :** architecture client-serveur, HTTP/REST/ASGI, Uvicorn/FastAPI/Pydantic V2, six routes, multipart strict, admission web et DecodePolicy, moteur unique et lifespan, PreparedImage/CanonicalDisplay, JSON Base64 float32 LE/masque 0–1, budget complet, erreurs IA/HTTP, garde de tous forwards, purge, droits et CORS. React/Viewer réservés G12, intégration approfondie G13, Docker G14 ; aucun de ces guides commencé. Les seuils numériques et versions exactes restent conditionnels.
- **Sources externes :** 21 pages officielles référencées dans G11 §19, recherche ciblée le 28/11/2026 ; anciens liens Uvicorn et Starlette indisponibles, nouvelles adresses officielles retrouvées. Aucune installation ni téléchargement de données. Vérification de compatibilité/locks/advisories étape 10.
- **Contrôles documentaires :** 58 blocs JSON syntaxiquement valides sans clés dupliquées ou constantes non JSON (IA 17, API 25, G10 14, G11 2). Les blocs JSON des trois documents finalisés sont textuellement identiques aux versions révisées approuvées. 20 rubriques G11 et 40 IDs de tests vérifiés. Préfixe exact du dernier STATUS livré : 75213 octets, SHA-256 `97c59b0235a129a4f0b7e6a270cc9ebf6e66eb92a6e7eb0beb0a6387bbca0190` ; aucun historique supprimé. Limitation antérieure de récupération des originaux Git inchangée ; Git réel non inspecté. Aucun validateur applicatif, moteur ou test technique exécuté.
- **Progression :** 15/19 livrables rédigés (78,9 %), 14/19 validés (73,7 %), dont index 1/1, contrats 3/3, guides 10/15 validés (11/15 rédigés). Bloc Data 5/5, IA 7/7 validés ; Full Stack 2/6 rédigés, 1/6 validé. Préparation globale 5/11 validées (45,5 % hors étape 0). Après validation explicite G11 : 15/19 validés.
- **Blocages et suivi :** C01 reste ouvert tant que la correction effective dans G04 complet n’est pas attestée ; droits, accès, mapping/recette, isolation, plan A/B/C, capacités/limites, provenance/parité, évaluations, revue individuelle et synchronisation Git à démontrer. Aucun Go opérationnel. Étape 10, audit 11 et confirmation J1 requis. Aucune installation, acquisition, implémentation, exécution technique, inférence, entraînement ni déploiement.
- **Suite :** attendre validation explicite de G11 avant S6.15 G12. Remplacer uniquement les cinq documents livrés après comparaison Git. Ne pas modifier les documents non concernés.


## Journal S6.14 — 28 novembre 2026 : validation définitive G11 et correction du dénominateur

- Validation explicite reçue de la porteuse : G11 V1.0 définitivement validé sur le plan documentaire. S6.14 clôturée ; 15/19 validés. Accords individuels et preuves opérationnelles non présumés. G11 finalisé uniquement par statut et correction du dénominateur dans son bilan historique (2/5 rédigés, 1/5 validé au moment de rédaction). Aucun changement pédagogique.
- Correction de suivi : bloc Full Stack = contrat API et G11–G14, soit 5 livrables ; G15 appartient à la documentation finale (1 livrable). Les anciens journaux restent intacts, leurs anciens dénominateurs sont historiques et ne définissent pas l’état courant.

## Journal S6.15 — 28 novembre 2026 : G12 React, TypeScript et Viewer, soumis à validation

- Livrable : `docs/guides/G12_react_typescript_viewer.md` V1.0, 20 rubriques, 24 exercices corrigés, 24 questions de maîtrise, 48 tests futurs not_run, 8 critères opérationnels. Références : DECISIONS consolidé 38 IDs, 01–05, index V1.1, Data V1.1, IA/API V1.2, G01–G11 et STATUS complet (copies de travail, Git non inspecté). M3 pilote ; M2/M1 relecteurs à attester.
- Portée : HTML/CSS/JS, TS, React/Vite/Tailwind, quatre pages, six endpoints, FormData exact, types wire et validation runtime, états et annulation, cohérence versions, Blob/URL, Base64 float32 LE et masque 0/1, Viewer canonique et géométrie, scores et métriques autorisées, accessibilité, confidentialité et mémoire. Palette et fragments uniquement pédagogiques ; limites opérationnelles à mesurer, pas de nouveau seuil. G13 tests croisés, G14 Docker/déploiement non commencés.
- Recherche ciblée : 23 ressources officielles React, TS, Vite, Tailwind, MDN, Vitest et RTL référencées §19, consultées/retrouvées le 28/11/2026. Compatibilité réelle et locks étape 10.
- Contrôles documentaires : 20 rubriques et IDs G12-T01 à T48 présents ; blocs JSON G11/G12 syntaxiquement analysés. Préfixe exact STATUS S6.14 de 79549 octets, SHA-256 `470559b3abdbb61baacd0e2a1dcc587af67fea20f4f2422632251b991d5723a7` conservé sans suppression ; limites historiques d’accès aux originaux Git inchangées. Aucun test technique ni validateur applicatif exécuté.
- État courant : 16/19 rédigés (84,2 %), 15/19 validés (78,9 %). Index 1/1, contrats 3/3 validés, guides 11/15 validés (12/15 rédigés). Bloc Data 5/5 et IA 7/7 validés ; Full Stack **3/5 rédigés, 2/5 validés** ; documentation finale G15 0/1. Préparation globale 5/11 validées (45,5 %, hors étape 0). Après validation explicite G12 : 16/19 validés et Full Stack 3/5 validés.
- Conservation : DECISIONS 38, trois contrats, autres guides, six routes, six artefacts, plans A/B/C, 0 DH et 100 Go, Docker local et hébergement conditionnel inchangés. C01 ouvert tant que G04 corrigé non attesté. Droits, accès, mapping/recette, isolation, capacités, limites, parité, évaluations, accords individuels et Git à démontrer. Étape 10, audit 11 et J1 avant réalisation autorisée.
- Tests techniques exécutés : aucun. Aucune installation, acquisition, implémentation applicative, exécution technique, inférence, entraînement, mesure ni déploiement. Suite : validation explicite G12 avant G13. Remplacer uniquement les trois fichiers livrés après comparaison Git.


## Journal S6.15 — 28 novembre 2026 : validation définitive de G12

- Validation explicite de G12 V1.0 par la porteuse sur le plan documentaire ; S6.15 clôturée, 16/19 livrables validés. G12 finalisé sans modification pédagogique, sauf précision demandée G12-T36 : CONTEXT_MISMATCH est un code IA interne ; le frontend reçoit HTTP 500 INTERNAL_ERROR, échec entier. Statut et journal de validation actualisés. Les anciens bilans sont historiques. Accords individuels et preuves opérationnelles non présumés.

## Journal S6.16 — 28 novembre 2026 : G13 Tests, intégration et sécurité, soumis à validation

- Livrable : `docs/guides/G13_tests_integration_securite.md` V1.0, 20 rubriques, 22 exercices corrigés, 24 questions de maîtrise, 32 scénarios transversaux futurs G13-T01–T32, 8 gates opérationnels. Référentiel : 38 décisions consolidées, étapes 01–05, index V1.1, Data V1.1, IA/API V1.2 finales, G01–G12 et STATUS (copies disponibles, Git réel non inspecté). M3 pilote, M1/M2 et évaluateur habilité pour leurs frontières ; relectures individuelles à attester.
- Portée : tests unitaires/contractuels/intégration/système/E2E, fixtures, pytest/HTTPX/TestClient/Vitest/RTL, traçabilité DC01–DC32/MC01–MC38/API-T01–50 et guides, parité Data/IA/API, intégrité six artefacts, transport Base64 float32 LE, masque, vrai navigateur, concurrence/cleanup, erreurs et confidentialité, OWASP, CI CPU, dépendances, mesures et Go/No-Go. Playwright et couverture avancée conditionnels ; aucune nouvelle dépendance ni seuil numérique obligatoire. Séquencement 14 jours proposé, à affiner étape 8. Docker et déploiement réservés G14.
- Recherche ciblée : 18 ressources officielles pytest, FastAPI, HTTPX, Vitest, RTL, Playwright, GitHub Actions, OWASP et PyTorch référencées §19, retrouvées/consultées le 28/11/2026. Versions effectives et compatibilités à vérifier étape 10.
- Contrôles documentaires : 20 rubriques et 32 IDs G13 vérifiés ; diff G12 limité au statut, G12-T36 et journal de validation ; préfixe du dernier STATUS livré de 82949 octets, SHA-256 `2c94400681a8b29ab353dbfca5eaa8df4d679fd825c76240d5033f7310c2c0ba`, conservé exactement. Aucune suppression historique ; limite antérieure d'identité avec Git original inchangée. Aucun test applicatif exécuté.
- État courant : 17/19 rédigés (89,5 %), 16/19 validés (84,2 %). Index 1/1, contrats 3/3, guides 12/15 validés (13/15 rédigés). Data 5/5 et IA 7/7 validés ; Full Stack 4/5 rédigés, 3/5 validés ; documentation finale G15 0/1. Préparation globale 5/11 (45,5 %, hors étape 0). Après validation G13 : 17/19 et Full Stack 4/5 validés.
- Conservation : DECISIONS 38, trois contrats, six endpoints, six artefacts, plans A/B/C, autres guides et 0 DH/100 Go inchangés. C01 ouvert tant que G04 corrigé effectif non attesté ; droits, accès, mapping, recette, isolation, capacités, limites, parité, évaluations, accords individuels et Git à vérifier. Aucun Go opérationnel ; étape 10, audit 11, J1 requis avant réalisation.
- Tests techniques exécutés : aucun. Aucune installation, acquisition, implémentation, exécution technique, inférence, entraînement, mesure ni déploiement. Suite : attendre validation explicite G13 avant G14. Remplacer uniquement les trois fichiers livrés après comparaison Git.


## Journal S6.16 — 28 novembre 2026 : validation définitive G13 après corrections ciblées

- Validation explicite documentaire par la porteuse sous réserve des trois corrections maintenant intégrées : §4.3 centre pixel (i,j) = (j+0,5 ; i+0,5), i ligne/j colonne ; §6 Node 24 LTS référence et Node 22 LTS ≥22.12 repli conditionnel T04-01 ; §13.1 G06-T01–15, G10 X01–44 après vérification des plages G01–G12. Statut G13 V1.0 final ; aucune autre modification de fond. S6.16 clôturée, 17/19 validés.

## Journal S6.17 — 28 novembre 2026 : G14 Docker Compose et déploiement et bilan Full Stack, soumis à validation

- Livrable : `docs/guides/G14_docker_compose_deploiement.md` V1.0, 20 rubriques, 22 exercices corrigés, 24 questions de maîtrise, 30 tests futurs not_run, 8 gates opérationnels, annexe A bilan de clôture à valider conjointement. M3 pilote, M1 droits et M2 release ; revue individuelle à attester. Référentiel : DECISIONS 38, étapes 01–05, index V1.1, Data V1.1, IA/API V1.2, G01–G13, STATUS complet. Copies locales, Git original non inspecté.
- Portée : Docker/WSL2, contextes et deux Dockerfiles, Compose web/api, CPU/worker unique, Nginx/proxy, montages RO, six artefacts/routes, ressources et purge, non-root, confidentialité, commandes Windows futures, rollback, recette locale obligatoire et public conditionnel. Fragments d'étude incomplets tant que locks/limites/permissions non validés. 26 références officielles, vérifiées/retrouvées le 28/11/2026 ; Uvicorn ancienne adresse indisponible, nouvelle vérifiée ; lien bind mounts indisponible, renvoi Compose services. Render free limité, HF nouveau Docker Space requiert plan payant, Cloud Run franchise non garantie de 0 DH, académique non vérifié. Aucun fournisseur retenu définitivement.
- Contrôles documentaires : 20 rubriques et 30 IDs G14 ; plages des guides G01–G12 contrôlées dans les copies accessibles. Préfixe du STATUS S6.16 conservé exactement : 86327 octets, SHA-256 `285f0d3268826b15a0c1e5c7d9cc2d983af8412048324d5c1eb68476917a786c`. Limite historique d'identité avec originaux Git inchangée. Aucun test technique ni validation des fragments Docker exécutés.
- État courant : 18/19 rédigés (94,7 %), 17/19 validés (89,5 %). Index 1/1, contrats 3/3, guides 13/15 validés (14/15 rédigés). Data 5/5, IA 7/7, Full Stack 5/5 rédigés et 4/5 validés, documentation finale G15 0/1. Préparation globale 5/11 validées (45,5 %, hors étape 0). Après validation conjointe G14 et annexe : 18/19 validés, Full Stack 5/5 ; G15 distinct.
- Conservation : 38 décisions, trois contrats, six endpoints, six artefacts, plans A/B/C, autres guides, 0 DH/100 Go dont Docker 7 Go inchangés. C01 ouvert tant que correction G04 effective non attestée. Droits, accès, mapping/recette, isolation, parité, évaluations, capacités et accords individuels à démontrer. Aucune installation, acquisition, implémentation, exécution technique, entraînement, inférence, mesure ni déploiement. Aucun Go opérationnel. Étape 10, audit 11 et J1 avant réalisation autorisée.
- Suite : attendre validation explicite G14 et bilan ; G15 non commencé et à traiter dans une autre discussion. Remplacer uniquement les trois documents livrés après comparaison Git.


## Journal S6.17 — 28 novembre 2026 : validation définitive conjointe de G14 et clôture du bloc Full Stack

- Validation explicite par la porteuse de G14 V1.0 et de son annexe A sur le plan documentaire. S6.17 et le bloc Full Stack Engineering et déploiement sont clôturés : contrat API V1.2 et G11–G14, **5/5 livrables validés**. G14 finalisé uniquement par actualisation du statut et du bilan de clôture ; les 20 rubriques pédagogiques sont textuellement inchangées.
- État courant : **18/19 livrables rédigés et validés (94,7 %)** pour l'étape 6 ; index 1/1, **guides 14/15**, **contrats 3/3** (Data V1.1, IA V1.2, API V1.2). Data 5/5, IA 7/7, Full Stack 5/5, documentation finale G15 0/1. Préparation globale : 5/11 étapes validées (45,5 %, hors étape 0). L'étape 6 n'est pas encore clôturée.
- Fichiers livrés : `docs/guides/G14_docker_compose_deploiement.md` V1.0 finale et `docs/management/STATUS.md`. Préfixe historique du dernier STATUS livré : 89635 octets, SHA-256 `8fa2474f14e9aa3da3c3dd93aacd430b498d6838ec2049821d10bca15be1c82e`, conservé exactement ; aucune suppression ni réécriture. Identité avec le dépôt Git original non vérifiée.
- Conservation : 38 décisions, trois contrats, autres guides validés, six endpoints, six artefacts, plans A/B/C, budget 0 DH et stockage 100 Go dont 7 Go Docker, local reproductible obligatoire et publication conditionnelle. C01 reste ouvert tant que G04 corrigé effectif n'est pas accessible et vérifié. Accords individuels M1/M2/M3, droits, capacités, accès, mapping, isolation, parité et preuves scientifiques et opérationnelles restent à attester.
- Aucun test technique exécuté ; aucune installation, acquisition, implémentation, inférence, mesure, entraînement ou déploiement. Aucun Go opérationnel. Étape 10, audit 11 et reconfirmation J1 requis avant réalisation autorisée.
- Prochaine action : S6.18 — G15, exclusivement dans une nouvelle discussion dédiée à la documentation finale et à la clôture de l'étape 6. G15 non commencé ici.


## Journal S6.18 — 28 novembre 2026 : G15 Documentation, démonstration et soutenance, V1.1 soumise à validation définitive

- Livrable : `docs/guides/G15_documentation_demo_soutenance.md` V1.1. Orientation pédagogique V1.0 puis corrections normatives identifiées approuvées par la porteuse ; **G15 non définitivement validé**. 20 rubriques dans l'ordre Index V1.1 §5, 24 exercices corrigés et un exercice de synthèse, 30 questions de maîtrise/jury, modèles README/Dataset Card/Model Card/rapport/démo/soutenance à compléter, matrice ciblée des 14 corrections. Aucune présentation ni rapport final rédigé. M1 droits/Data, M2 IA et coordination légère, M3 Full Stack/déploiement ; revue individuelle à attester.
- Référentiel : index V1.1, 05 V1.1, DECISIONS consolidé, Data V1.1, passages normatifs IA/API V1.2, G09, G13, G14 consultés sur copies textuelles ; autres références via renvois validés, confrontation intégrale de G01–G08/G10–G12 et étapes 01–04 non attestée. G15 respecte les contrats prioritaires, chemins canoniques, six opérations, six artefacts, plans A/B/C, K conditionnel, droits, isolation, scoring/statuts, CanonicalDisplay/Geometry/masque, erreurs, gates limited_demo/complete_mvp, 0 DH/100 Go et local Docker obligatoire. Bibliographie reprise de V1.0, aucune nouvelle recherche Web. Pas de nouveau seuil, décision ou fichier obligatoire.
- Contrôles documentaires : 20 sections numérotées consécutives, 24 exercices corrigés, 30 questions, 14 lignes de conformité ; G15 V1.1 : 87471 octets, SHA-256 `0f99844f056c15c3d28d9a82f36c3fa644d5f53818d67900637bdc8c7ea2689a`. Tests techniques exécutés : aucun. Les scénarios de G13/G14 et contrats sont référencés, non dupliqués. Aucune installation, acquisition, implémentation applicative, exécution technique, inférence, entraînement, mesure ni déploiement. Aucun Go opérationnel.
- Historique : original S6.17 annoncé de 91697 octets non accessible en binaire dans cette session ; deux extractions textuelles identiques de 91696 octets, SHA-256 `928c05b0c56e7749ed05c7cf9605967a4cd83ec9bafa4de1275aa7e97ccf72ba`. Les préfixes historiques 86327 et 89635 octets ont été vérifiés sur ces extractions, respectivement `285f0d3268826b15a0c1e5c7d9cc2d983af8412048324d5c1eb68476917a786c` et `8fa2474f14e9aa3da3c3dd93aacd430b498d6838ec2049821d10bca15be1c82e`. Aucune certification de l'empreinte intégrale originale. Journal livré séparément pour ajout binaire local à l'original S6.17 sans reconstruction ; vérifier longueur et SHA-256 des 91697 octets avant et après ajout, conserver le préfixe exactement. Ce journal ne prétend pas qu'une intégration locale a déjà été exécutée.
- État courant : **19/19 livrables rédigés (100 %), 18/19 validés (94,7 %)**. Index 1/1, contrats 3/3 validés, guides 15/15 rédigés et 14/15 validés. Data 5/5, IA 7/7, Full Stack 5/5 validés, G15 1/1 rédigé et 0/1 validé. Préparation globale 5/11 étapes validées (45,5 %, hors étape 0) ; étape 6 ouverte.
- Conservation : 38 décisions, trois contrats Data V1.1 / IA V1.2 / API V1.2, G01–G14, six endpoints, six artefacts, plans A/B/C, 0 DH et enveloppes 65/3/7/7/8/7/3 Go inchangés. C01 reste ouvert tant que l'intégration de sa correction dans G04 complet n'est pas vérifiée. Accords individuels, Git, droits, accès, mapping, recette, isolation, parité, évaluations, ressources et preuves opérationnelles restent à attester.
- Suite : enregistrer G15 V1.1 au chemin canonique et ajouter uniquement ce journal au STATUS S6.17 authentique après vérification locale. Attendre validation définitive explicite de G15 V1.1 avant S6.19 ; aucune revue finale S6.19, étape 7 ni réalisation commencée. Étape 10, audit 11 et reconfirmation J1 restent nécessaires avant réalisation autorisée.


## Journal S6.19 — 28 novembre 2026 : validation définitive G15 et revue finale de conformité, bilan soumis à validation

- **Validation explicite reçue :** la porteuse valide définitivement G15_documentation_demo_soutenance.md V1.1 sur le plan documentaire et autorise uniquement S6.19. Les 19/19 livrables sont rédigés et validés par la porteuse : index 1/1, guides 15/15, contrats 3/3 (Data V1.1, IA/API V1.2). Data 5/5, IA 7/7, Full Stack 5/5, G15 1/1. Ce bilan n'est pas un vingtième livrable. L'étape 6 n'est pas définitivement clôturée avant validation explicite du bilan et décision sur les réserves ; préparation globale 5/11 validées (hors étape 0).
- **Fichiers produits :** `docs/guides/G15_documentation_demo_soutenance.md` V1.1 finale, 88336 octets, SHA-256 `5b7898d3ab9a75439489b499abf92a0e152310fe3bae3c56cf743f3ed8d80b95` ; la V1.1 soumise (87 471 octets, SHA-256 `0f99844f056c15c3d28d9a82f36c3fa644d5f53818d67900637bdc8c7ea2689a`) est identifiée exactement, seule substitution du statut d'en-tête et ajout du journal administratif ; §§1–20 et matrice textuellement/binai­rement inchangés (tranche SHA-256 `4dd10c86c25a117864978d4d56206d4b7f32022fc6bfbacb6ebd7ecd195630ad`). `docs/management/revue_finale_etape_06.md` V1.0, SHA-256 `b966146c5d111969b8d65a50be50b1b228f8a10300cd9272f69390c065239ad4`, rapport soumis à validation et proposition de clôture conditionnelle.
- **Contrôles documentaires réalisés :** 38 IDs distincts exacts ; 15/15 guides avec numérotation 1–20 ; textes 01–05, index, Data et sections normatives IA/API, G01–G15 consultables ; extractions longues IA/API/G10 complétées par lectures ciblées des originaux indexés. Concordance documentaire des six routes, six fichiers, frontières et AV-API-01, plans, promotion, sécurité, contraintes dans passages contrôlés. Aucune certification binaire des originaux Git manquants, aucune confrontation exhaustive de tous les exemples volumineux.
- **C01 ouvert :** G04 complet textuel retrouvé, §15 contient encore une occurrence exacte de « sinon CPU et réduction raisonnée A→B→C. ». Fiche C01 déjà approuvée retrouvée ; ne pas modifier G04 ici. Diff ciblé de l'original Git et réimport complet attendus. Aucun changement de plan fondé seulement sur GPU ou performances du test ; 03 §5 et Data §8.1 prévalent. G10 V1.1 contient AV-API-01, validation finale attestée IA/API S6.13 ; statut ancien dans copie à rapprocher Git. Accords individuels producteurs/consommateurs/relecteurs et synchronisation Git restent à attester ; avenant 01 séparé non récupéré.
- **Historique STATUS :** la porteuse déclare l'intégration locale S6.18 avec préfixe de 91 697 octets intégralement conservé, taille 95 546 octets. Aucun original de 95 546 octets accessible ici ; ne pas reconstruire ni remplacer par une ancienne version. Extraits S6.17 identiques de 91 696 octets, SHA-256 `928c05b0c56e7749ed05c7cf9605967a4cd83ec9bafa4de1275aa7e97ccf72ba` ; préfixes historiques 86 327 et 89 635 vérifiés, respectivement `285f0d3268826b15a0c1e5c7d9cc2d983af8412048324d5c1eb68476917a786c` et `8fa2474f14e9aa3da3c3dd93aacd430b498d6838ec2049821d10bca15be1c82e`. Journal S6.18 accessible 3 849 octets, SHA-256 `895ee5ddd020b754765e6612f7e1def71e270802aeee3fd2b93eb83e2d0f4dd7`. Journal S6.19 livré séparément pour append binaire sur vrai STATUS S6.18, contrôle SHA-256 du préfixe 95 546 avant/après, suffixe et taille ; procédure dans rapport §10. Aucune fusion binaire locale prétendue réalisée par cette session.
- **Conservation :** 38 décisions, autres 18 livrables, trois contrats, six endpoints, six artefacts, plans A/B/C, 0 DH et 100 Go (65/3/7/7/8/7/3), Docker local obligatoire et public conditionnel inchangés. C01 reste ouvert. Aucun accord individuel ou Go opérationnel déduit.
- **Tests techniques :** aucun. Aucune installation, acquisition, implémentation, exécution technique du projet, entraînement, inférence, mesure, déploiement. Étape 10, audit 11, reconfirmation J1 et preuves futures restent requis.
- **Prochaine action :** attendre validation explicite du bilan S6.19, lever ou accepter explicitement les réserves documentaires avec propriétaires/échéances et conserver C01 ouvert jusqu'à preuve d'intégration. Ne déclarer l'étape 6 définitivement clôturée ni commencer l'étape 7 sans instruction appropriée. Réimporter STATUS authentique après append local et vérification.
## État courant — R00.1, 29 novembre 2026

Cette entrée additive prévaut sur les statuts historiques. Les étapes 01–11 sont déclarées validées documentairement sous réserves dans les discussions de préparation ; 15 guides, 3 contrats (Data V1.1, IA/API V1.2), index V1.1 et 38 décisions. C01 déclaré clos documentairement dans le contexte de reprise ; contrôle du G04 local et clauses exactes des contrats/audit non réexécutés ici. Les journaux détaillés des étapes 7–11 ne sont pas présents dans le registre transmis : les récupérer sans réécrire l'historique. Aucun accord individuel des autres membres présumé.

### Configuration personnelle

| Étape | Preuve rapportée par la porteuse |
|---|---|
| J1.1–3 | Python 3.13.15, pip 26.3, venv isolé, Git 2.55.0.windows.3, dépôt privé initialisé et push initial 047408c |
| J1.4–5 | torch 2.14.0+cu126, torchvision 0.29.0+cu126, SHA256 officiels OK ; CUDA 12.6, NVIDIA T1200 4 Gio ; multiplication CUDA, pont NumPy, NMS CUDA, DenseNet121 weights=None sur entrée synthétique [1,3,224,224] -> [1,3], sorties finies |
| J1.6 | Imports Data/API/tests et pip check OK ; inventaire figé, réinstallation non testée |
| J1.7–8 | Node 24.22.3, npm 11.19.1 ; Docker engine 29.8.1, Compose 5.5.1, WSL2 ; hello-world et Compose temporaire réussis |
| J1.9 | Audit partiel ; réserves ci-dessous et validation finale attendue |

CPU i7-11850H 8 coeurs/16 threads, RAM 31,67 Gio, pilote NVIDIA 595.95. VS Code et extensions présentes ; sélection IDE de .venv à confirmer. Interpréteur PowerShell vérifié. Aucun entraînement, téléchargement de poids préentraînés, benchmark, test API applicatif, test externe ou déploiement applicatif effectué. Aucun résultat clinique.

### Données et stockage

RSNA acquis via Kaggle : ZIP 3 932 287 530 octets, CRC OK, SHA-256 calculé localement `133acacf95aa68c4d219124b17937f31cec073052096b9f9b122180df9d9af18` (pas une empreinte fournisseur vérifiée). Archive déplacée dans data/bronze/archives ; stage_2 : 26 684 DICOM train et deux CSV originaux, 26 686 fichiers extraits. 3 000 images test du challenge non extraites, non assimilées à un externe indépendant. Conditions RSNA applicables au compte et droits par usage non confirmés explicitement : ne pas exploiter avant confirmation. CheXpert complet hors budget, Small non confirmé ; VinDr accès en attente, référent académique sollicité ; PadChest à examiner. Colab/Kaggle accessibles, quotas GPU et droits cloud non testés.

Mesures rapportées : data 6,976 Gio ; venv 4,623 Gio ; docs 0,002 Gio ; wheels 2,430 Gio ; artefacts 0 ; sous-total 14,031 Gio. Cache pip global 3448 MB, Docker global (images 14,27 GB, conteneurs 994,1 MB, volumes 926,2 MB, cache build 6,754 GB) non imputés intégralement au projet ; espace libre C 692,45 Gio avant acquisition. Enveloppe Python 8 Go proche du plafond (venv+wheels environ 7,57 Go décimaux) avant cache attribuable ; arbitrage/nettoyage ciblé à vérifier. Pas de purge globale. Budget financier annoncé 0 DH, aucun coût signalé.

### Fichiers et prochaines actions

- Modifications locales attestées : .gitignore, requirements/locks/windows-research-serve-cu126.txt ; quatre fichiers .in demandés, présence à vérifier. Arborescence publique et privée créée ; 7 exclusions Git testées. Aucun fichier médical à committer.
- README et configurations de base proposés pour revue ; pas de configuration scientifique fictive. CPU/Linux, sécurité des dépendances, reproductibilité, C01 local, documents manquants, droits, budget attribuable et revue équipe restent ouverts.
- Valider et intégrer les ajouts aux registres sans écrasement, inspecter git diff et fichiers indexés, commit/push explicites. Reprendre les journaux 7–11 originaux dès disponibilité.
- Prochaine action : R01 / G01 théorie et exercices synthétiques ; données RSNA réelles uniquement après preuve des droits. Audit labels, mapping, groupes, codecs et plan A/B/C avant entraînement. Aucun niveau limited_demo ou complete_mvp atteint.


<!-- academic_local_real_v1_success -->
### R01 — Gold réel académique local (exécution 2026-12-08)
La commande `prepare` a produit le profil `academic_local_real_v1` après vérification des déclarations locales, des manifestes et du prétraitement, puis un smoke test réel Train/Validation (RSNA et CheXpert, échantillon de chaque source et un batch par split). Train : 17 882 ; validation : 3 831 ; tests réservés : 3 831 internes et 131 externes. `training_ready: true` pour ce profil local uniquement ; pas de release canonique, pas de nouveau parcours exhaustif, pas de modèle entraîné, pas de résultat externe. Les 5 429 batches précédemment contrôlés appartenaient au pipeline candidat. Le code est à synchroniser ; les fichiers privés restent locaux. Prochaine action : entraînement expérimental M2 dans son environnement autorisé.

# G02 — Accès, licences et acquisition des datasets

**Projet :** PneumoVision AI | **Version :** V1.0 — finale validée explicitement sur le plan documentaire

**Chemin canonique :** `docs/guides/G02_acces_licences_datasets.md`  
**Phase :** préparation, étape 6, S6.2 ; M1 pilote, M2 revue scientifique, M3 revue sécurité et diffusion.  
**Références internes :** index 06 V1.1 validé, G01 V1.0 validé, catalogue 03 V1.1, architecture 02 et structure 05 V1.1 (chemins repris de l'index), 38 décisions consolidées, STATUS courant.  
**Statut :** validation documentaire définitive reçue le 27 novembre 2026 ; documentaire seulement ; aucun compte créé, aucune demande déposée, aucune donnée téléchargée, aucun programme installé, aucun code applicatif ni test technique exécuté. Les exemples sont fictifs. Les droits réels restent à établir.

> Prototype de recherche non clinique. [E] indispensable au MVP ; [A] approfondissement facultatif. Une licence publique, une page lisible ou une formation suivie ne prouvent pas une autorisation effective. Un droit inconnu ne permet pas l'action concernée. Ce guide ne constitue pas un avis juridique.

## 1. Objectifs et résultats d'apprentissage

À la fin de la future session, savoir :

- [E] retrouver le producteur et la release exacte, distinguer source officielle, miroir et dérivé ; retrouver la filiation RSNA/NIH.
- [E] identifier licence, DUA (Data Use Agreement), conditions de plateforme, attribution, autorisation individuelle et restrictions par usage.
- [E] établir un dossier de preuves et une matrice de droits par source, release, utilisateur et environnement ; ne jamais confondre un statut publié avec un accès accordé.
- [E] planifier l'acquisition sélective, calculer le pic disque et la durée théorique, vérifier les fichiers et leur provenance, conserver une seule copie physique des originaux.
- [E] choisir A/B/C seulement après les gates ; protéger l'externe, savoir arrêter une acquisition non autorisée ou trop volumineuse.
- [A] analyser conditions de publication de dérivés, révocation, changement de licence, stockage distant et stratégie de reprise par lots.

Preuve future : produire une fiche de droits fictive et un calcul de budget sans aide, expliquer les critères d'arrêt à l'équipe, puis constituer le dossier réel seulement après autorisations et validation de la préparation. Aucun acquis évalué aujourd'hui.

## 2. Prérequis et dépendances

G01 est validé : les notions DICOM, JPEG/PNG, AP/PA et mémoire des pixels y sont expliquées. Le catalogue 03 sélectionne et compare les collections, documente leurs labels et les scénarios ; G02 décrit comment opérer cette sélection, sans refaire le benchmark. Bases requises : fichiers/dossiers, unités octet/Go, tableau, lecture d'une page web et CSV. Aucun outil n'est nécessaire pour apprendre les procédures aujourd'hui.

Le contrat Data vient **après validation de G02**, puis G03 (qualité, preprocessing, harmonisation) et G04 (splits, Dataset Builder). Les propositions de champs ci-dessous ne sont pas un schéma contractuel définitif. G08 consommera le protocole externe gelé, G10/G14 les droits des artefacts et de la démo. Le responsable M2 coordonne les revues, mais chaque membre doit disposer de ses propres autorisations quand exigé.

## 3. Concepts théoriques, du plus simple au plus pratique

### 3.1 [E] Les quatre couches de permission

1. **Provenance** : qui a fourni les fichiers, quelle version, quelle collection parente ? Un miroir Kaggle n'efface pas les conditions de la source.
2. **Licence / DUA** : ce que l'on peut faire avec ces fichiers et les obligations (recherche, confidentialité, citation, durée, dérivés). Un DUA est un accord d'utilisation, souvent personnel ; ce n'est pas un mot de passe partagé.
3. **Accès technique** : compte, authentification, credentialing, acceptation et disponibilité des objets. Un HTTP 200 sur une page descriptive n'est pas un accès aux images.
4. **Autorisation opérationnelle** : l'action précise (copier sur tel ordinateur, entraîner, évaluer, publier un poids, transférer vers un cloud) est permise et les conditions de sécurité/budget sont remplies.

Exemple : une étudiante peut lire la description de VinDr sans être autorisée à lire ses fichiers. Même après accès personnel, un autre étudiant ne peut utiliser son compte. Un modèle entraîné n'est pas automatiquement un objet librement publiable. Une citation ne remplace jamais une autorisation.

### 3.2 [E] Statuts et gates distincts

Le registre distingue `access_status` (not_requested/requested/approved/denied ; expiration à vérifier) de la preuve réellement observée (`not_verified` tant qu'aucune preuve d'accès n'est disponible). Ces noms sont des exemples à réconcilier dans le contrat Data. Pour chaque usage : allowed / forbidden / unknown ; allowed seulement avec clause ou accord applicable et conditions satisfaites. Une demande déposée n'est pas approved ; même approved ne signifie pas que tous les usages sont allowed.

Go pour **une action** = accès applicable + droits explicites + budget + sécurité + critères scientifiques propres à l'action + validation requise. Conditionnel = preuve manquante, aucune exécution de cette action ; No-Go = interdiction, plafond impossible ou incompatibilité non résolue. Aujourd'hui toutes les sources sont non vérifiées pour l'équipe ; aucun plan Go opérationnel. La consultation publique des conditions ne constitue ni acquisition ni audit scientifique.

### 3.3 [E] Registre des usages à contrôler

| Usage | Question à poser | Preuve attendue |
|---|---|---|
| Recherche locale | Étude pédagogique non clinique autorisée ? | Clause exacte et release |
| Acquisition et conservation | Sélection, extraction, copie, durée, suppression autorisées ? | Inventaire, conditions, politique de conservation |
| Partage M1/M2/M3 | Chaque utilisateur est-il habilité ? | Accord individuel/institutionnel applicable ; aucun secret |
| Prétraitement et dérivés | Recettes, conversions et manifestes dérivés permis ? | Clause ou clarification écrite |
| Colab/Kaggle/disque distant | Transfert vers ce fournisseur, région et stockage permis ? | Autorisation couvrant le service concret |
| Modèle et résultats | Entraîner, évaluer, publier métriques/poids/code permis ? | Vérification distincte de chaque objet |
| Démonstration | Images, exemples, API et exposition publique autorisés ? | Liste blanche, droits et revue sécurité |

Les restrictions de toutes les sources utilisées et des poids préentraînés s'appliquent au bundle final. La règle la plus restrictive applicable à un usage bloque cet usage tant qu'elle n'est pas résolue ; ne pas supposer qu'une licence de code couvre des images. Les données de test ne sont pas entraînées, mais les résultats produits avec elles restent soumis aux conditions de cette source.

### 3.4 [A] Évolution et révocation

Conserver référence/date/version du texte et preuve autorisée en zone privée. Recontrôler au changement de release, de fournisseur, d'utilisateur et avant publication. En cas de révocation : suspendre accès et traitements, isoler les produits concernés, alerter M1/M2/M3 et encadrant, appliquer les obligations de conservation/suppression, tracer la décision. Ne pas effacer une preuve obligatoire ni redistribuer pour contourner la restriction. Les produits dérivés doivent être analysés selon leurs conditions, pas automatiquement détruits ou publiés.

## 4. Fondements mathématiques utiles

### 4.1 [E] Estimation et pic de stockage

En Go décimaux : 1 Go = 10^9 octets ; 1 Gio = 2^30 octets. Ne pas mélanger les unités de l'OS et celles du budget. Pour des groupes de fichiers de taille moyenne s_i (octets), N_i objets :

`S_images = somme(N_i × s_i)`. Préférer la somme des tailles d'un inventaire réel ; une moyenne ne prouve pas la taille maximale et un échantillon peut être biaisé.

`Pic_Bronze = max_t(B_existants(t) + A_archives(t) + E_extraits_nouveaux(t) + T_transit(t))`.

Compter chaque fichier physique une seule fois dans le poste correspondant, notamment les téléchargements partiels. Un temporaire de décodage relève du cache, pas simultanément de Bronze. La taille finale peut être faible alors que le pic d'extraction dépasse le plafond. Le total projet doit respecter 100 Go et chaque enveloppe, sans consommer la réserve sans accord.

Exemple fictif : 18 Go d'originaux existants, archive 20 Go, extraction nouvelle 22 Go, 1 Go d'autre transit = 61 Go Bronze au pic. Si 8 Go d'autres archives existent, 69 Go : No-Go sans réduction. Aucun de ces chiffres n'est une taille fournisseur mesurée.

### 4.2 [E] Débit, durée et reprise

`durée_s = 8 × volume_octets / débit_bits_par_seconde`. Pour 6 Go et 20 Mbit/s effectifs : 48 × 10^9 / (20 × 10^6) = 2400 s = 40 min théoriques. Avec débit moitié moindre, 80 min. Les pauses, quotas, vérification et extraction s'ajoutent ; pas de garantie.

Si fichier partiel 3 Go et archive attendue 8 Go : reprise valide sur le même objet/version → 5 Go supplémentaires. Si reprise impossible et ancien partiel conservé, il faut compter les 3 + 8 Go au pic. Ne pas supposer que le serveur accepte Range/reprise ; vérifier le canal et l'intégrité.

### 4.3 [E] Contrôle de couverture et SHA-256

`couverture = objets vérifiés / objets attendus` pour une liste blanche autorisée. 980/1000 = 98 % : acquisition incomplète, non prête pour le gel. Le nombre de lignes d'annotations peut différer du nombre d'images (plusieurs boîtes par image) ; utiliser des identifiants uniques, pas la longueur brute du CSV.

SHA-256 donne 256 bits = 32 octets = 64 caractères hexadécimaux. Comparer le hash fournisseur lorsqu'il existe ; sinon le hash local atteste seulement l'intégrité ultérieure par rapport à la copie observée. Il ne démontre ni provenance authentique ni absence de doublons proches. G03/G04 traitent les pixels et doublons/groupes. Ne pas publier les hashes ou chemins privés sans revue.

## 5. Dimensions, types et capacité

Les calculs de pixels/tenseurs sont dans G01 ; ici les dimensions sont celles des fichiers et des tables, pas une nouvelle forme de réseau.

| Objet | Forme logique | Exemple fictif / implication |
|---|---|---|
| Inventaire | N objets × k champs | 1000 × 12 champs candidats ; 1000 lignes si une ligne par objet ; schéma définitif au contrat |
| Annotations originales | M lignes × colonnes source | 1600 lignes pour 1000 images : conserver les relations, ne pas effacer les boîtes |
| SHA-256 | chaîne hexadécimale 64 caractères | 10 000 hashes × 64 octets ASCII = 640 000 octets de caractères hors overhead |
| Taille fichier | entier non négatif en octets | Utiliser un entier 64 bits pour éviter overflow au-delà de 2 Go |
| Données en RAM | lot d'objets, non collection complète | 1000 images de 2 Mio décodés ≈ 2000 Mio, contre 16 images ≈ 32 Mio hors overhead (voir G01) |

Un manifeste Parquet n'a pas une taille égale à N×k×8 : chaînes variables, nulls, encodage et compression changent l'empreinte. Mesurer plus tard, lire par colonnes/lots. Ne pas stocker les pixels dans Parquet. Aucune dimension nouvelle imposée au contrat Data.

## 6. Technologies et solutions déjà sélectionnées

| Solution | Usage G02 | Limite / moment |
|---|---|---|
| Python 3.12, NumPy/Pandas/PyArrow | inventaire, métadonnées et Parquet | profil research ; résolution et tests étape 10 |
| pydicom 3.x, Pillow, codecs ciblés | contrôle technique futur des objets autorisés | G01/G03 ; OpenCV seulement si justifié |
| SHA-256, outils système | contrôle d'intégrité | aucune preuve d'origine par le hash seul |
| Canaux officiels RSNA/Kaggle, Stanford, PhysioNet, BIMCV | acquisition selon permissions | pas de miroir ni de contournement |
| Windows local ; GPU local puis Colab/Kaggle autorisés ; CPU secours | travail futur | pas d'upload sans droit ; coût 0 DH |
| Git / monorepository | code et documents autorisés | données, DUA signés, secrets, manifestes privés hors Git |

Conserver les familles de versions de 04 et profils/locks de 05 ; torch/torchvision 2.14/0.29 candidats, secours CPU même paire puis 2.13/0.28 après preuve d'incompatibilité ; aucune installation ici. Pas de nouveau service, DVC, cloud payant ou infrastructure imposée. L'accès navigateur officiel est préférable à une nouvelle dépendance d'acquisition lorsque suffisant ; tout outil optionnel est à vérifier à l'étape 10.

## 7. Entrées, sorties et contrats concernés

| Étape | Entrée | Sortie future | Consommateur |
|---|---|---|---|
| Revue d'accès | page officielle, DUA, version, projet | état de droit par usage et preuve privée | M1/M2/M3 |
| Inventaire prévisionnel | liste des lots, tailles, index autorisé | liste blanche et budget de pic | M1 |
| Acquisition autorisée | liste blanche approuvée, destination privée | fichiers Bronze, journal et hash | M1 |
| Contrôle | objets acquis, index et hashes | inventaire typé, exclusions provisoires | G03 |
| Transmission | registre, provenance, règles d'accès | contrat Data à formaliser | M1/M2 ; M3 restrictions |

Fiche conceptuelle **fictive**, non schéma validé : source `rsna`, release `example_release`, utilisateur `member_1`, `access_status=not_requested`, preuve `not_verified`, droits recherche locale/cloud/poids `unknown`, date de revue à renseigner, lien public officiel, référence privée de preuve nullable, coût et taille inconnus. Le chemin image est relatif à DATA_ROOT privé ; aucun jeton, identifiant patient nominatif ou URL signée dans cette fiche. Le registre devra permettre plusieurs utilisateurs/usages par source sans confondre permission et annotation. Le contrat Data réconciliera noms, types, nullabilité, versions, intégrité, accès et champs Bronze/Silver/Gold ; aucune colonne synonymique définitive ici.

M1 remet à M2 des références et manifestes via un canal expressément autorisé ; M3 reçoit uniquement des agrégats et exemples autorisés, jamais Bronze/Gold. G02 ne livre pas un mapping, un split ni un dataset constitué.

## 8. Fichiers et chemins exacts du repository

Chemins canoniques repris de 05/index V1.1 ; cibles futures, non créées par G02 hormis le document et la mise à jour de STATUS :

```text
docs/guides/G02_acces_licences_datasets.md
docs/guides/G01_imagerie_dicom.md
docs/preparation/03_catalogue_datasets.md
docs/preparation/06_index_guides.md
docs/management/DECISIONS.md
docs/management/STATUS.md
docs/contracts/data_schema.md                    # futur S6.3
configs/data.yaml                               # paramètres, sans secrets
src/pneumovision/data/ingest.py                 # futur inventaire
scripts/prepare_data.py                         # futur CLI fine
data/bronze/rsna/<source_release>/
data/bronze/chexpert/<source_release>/            # conditionnel
data/bronze/vindr_cxr/<source_release>/           # externe exclusivement
data/bronze/padchest/<source_release>/            # alternative approuvée
data/bronze/archives/
data/metadata/bronze_inventory.parquet
data/metadata/access_register.parquet
data/metadata/storage_budget.csv
data/metadata/audits/
data/tmp/
data/cache/
data/silver/manifests/<revision>/manifest.parquet
data/gold/<dataset_release_id>/external_manifest.parquet
requirements/research.in
requirements/locks/
tests/data/test_manifest.py
tests/data/test_splits.py
docs/dataset_card.md
```

Les preuves privées restent dans un stockage contrôlé (référence dans `data/metadata/audits/` si autorisé) ; pas de DUA signé dans docs/references ni de duplication des registres à la racine. Le répertoire externe n'est pas une frontière de sécurité suffisante : contrôle des comptes/permissions et accès évaluateur distinct. Ne pas recopier les originaux dans Silver/Gold. La structure exacte du registre sera contractualisée, sans nouveau fichier canonique concurrent.

## 9. Procédure future de réalisation (ne rien exécuter maintenant)

### 9.1 Gate initiale et dossier d'autorisation

M1 prépare une description du projet (trois étudiants, recherche non commerciale, CXR adultes AP/PA, classification radiologique non clinique, environnement prévu, volume maximal, publication éventuelle et durée). M2 précise séparation développement/externe et produits dérivés ; M3 précise emplacement de stockage, services cloud potentiels et exposition publique. Tous vérifient exigences d'établissement et encadrement. M1 note la release, URL, date, clauses, permission par utilisateur/usage, expiration, attribution, preuve privée et prochaine action. Aucun secret dans le registre. Les démarches administratives préliminaires sont permises par le projet sur instruction, mais cette session n'en déclenche aucune.

### 9.2 RSNA — source principale [R1–R4]

1. Ouvrir la page officielle RSNA [R1] et son document de conditions [R2] ; lire les règles de la plateforme retenue [R3]. RSNA propose aussi ses propres liens d'images, annotations et correspondance NIH ; ne pas mélanger deux distributions sans preuve de correspondance.
2. Pour Kaggle, utiliser un compte personnel, examiner/valider les règles effectivement présentées, puis vérifier l'accès au panneau Data [R4]. Le texte complet de règles n'a pas été rendu lisible dans cette session : recontrôle obligatoire. Ne pas considérer un challenge ancien comme une permission actuelle du compte.
3. Relever les objets et leurs tailles sans acquisition : fichiers d'annotations de la release retenue (p. ex. noms candidats `stage_2_train_labels.csv`, `stage_2_detailed_class_info.csv` à confirmer), lots d'images, correspondances IDs et partition officielle. Les fichiers de challenge sans vérité terrain accessible ne servent pas à calculer des métriques. Une ligne par boîte n'est pas une image distincte.
4. Prévoir une sélection d'images étiquetées, après autorisation de lire les métadonnées ; vérifier si téléchargement par objet ou archive seulement. Si archive indivisible, calculer son pic réel avant décision. Ne pas utiliser NIH comme test externe : RSNA en dérive.
5. Attribution : prévoir les liens de distribution NIH/RSNA, citer Wang et al. (CVPR 2017) et Shih et al. (Radiology: AI 2019, DOI 10.1148/ryai.2019180041), reconnaître NIH Clinical Center comme fournisseur selon [R2]. Vérifier également les conditions de la distribution effectivement utilisée ; aucune réidentification ni prise de contact avec les sujets. Le projet n'exploite pas de permission commerciale.
6. Go seulement lorsque droits et inventaire sont documentés ; déposer les originaux dans `data/bronze/rsna/<source_release>/` en réalisation, pas maintenant.

### 9.3 CheXpert — complément candidat [R5–R7]

1. Partir de la fiche Stanford AIMI [R5], relever DOI/release et le bouton de téléchargement ; le catalogue général AIMI [R6] indique son canal Redivis, tandis que le bouton spécifique observé pointe vers un portail historique Azure [R7] dont le texte authentifié n'est pas lisible ici. Vérifier le parcours réellement proposé, sans substituer CheXpert Plus ou une version Hugging Face.
2. Lire l'accord spécifique avant acceptation ; confirmer droits de sélection, transformations nécessaires, entraînement, conservation, partage interne, cloud et diffusion des poids. La déclaration générale de gratuité pour recherche non commerciale ne suffit pas pour ces usages. Demander une clarification écrite si une clause sur dérivés ou transfert est ambiguë.
3. Après approbation, inventorier formats, tables de métadonnées/labels, identifiants patient/étude et tailles réelles. Chercher un sous-ensemble adulte frontal autorisé et une méthode officielle de sélection ; ne pas supposer accès par fichier. Les collections complètes et rapports ne sont pas indispensables au MVP.
4. Ne pas télécharger un lot complet si le pic dépasse les plafonds. En réalisation, transmettre les annotations originales à G03 pour audit : existence d'un libellé `Lung Opacity` ne démontre pas équivalence à RSNA ; cas incertains/non mentionnés ne deviennent pas normaux.
5. Consigner attribution DOI et reconnaissance institutionnelle exigée par AIMI [R5–R6]. Si accès/droits ou compatibilité échouent, retirer le complément selon A→B, sans abandonner automatiquement l'externe.

### 9.4 VinDr-CXR — source externe réservée [R8–R12]

1. Ouvrir la release de référence 1.0.0 [R8] (DOI 10.13026/3akn-b287) ; ne pas changer de version silencieusement. Vérifier la politique d'accès, licence [R9] et DUA [R10].
2. Chaque personne appelée à accéder aux fichiers ouvre son propre compte PhysioNet, complète son profil et la procédure de credentialing. Fournir les renseignements légitimes demandés, sans partager d'identifiants.
3. Suivre le parcours CITI officiel [R11] pour `Data or Specimens Only Research`, en utilisant l'affiliation prévue par PhysioNet pour éviter les frais d'apprenant indépendant lorsque disponible. Compléter les modules demandés, transmettre le rapport de formation (pas seulement le certificat) ; attendre les approbations. Aucun frais accepté sans arbitrage 0 DH.
4. Une fois habilité, lire et signer personnellement le DUA applicable à VinDr ; vérifier que l'accès aux fichiers est réellement autorisé. Conserver la preuve privée et contrôler la validité de la formation. Le DUA impose recherche scientifique, sécurité, non-réidentification, non-partage d'accès et prévoit publication du code associé si les résultats sont diffusés publiquement [R9–R10]. Cela ne vaut pas permission générale de publier les fichiers ou poids. En cas d'information potentiellement identifiante, utiliser le canal de signalement du DUA sans diffusion inutile.
5. Réserver **tout VinDr hors développement**. Seul le test officiel consensus (3 000 candidats avant exclusions) est envisagé pour l'évaluation externe. Le train officiel VinDr n'est pas une réserve de validation, ni de pseudo-labels. M1/évaluateur autorisé peut vérifier éligibilité et métadonnées selon protocole préspécifié sans communiquer de résultats de modèle au développement. Ne pas acquérir le train VinDr pour le MVP.
6. Vérifier inventaire et tailles du test, annotations consensus, identité de la release et limites des groupes patient. Ne pas supposer que 3 000 cas sont tous admissibles. Si l'accès au test est impossible ou l'indépendance/compatibilité insuffisante, documenter la limite ; PadChest uniquement comme alternative approuvée, sinon plan C.
7. Les images et manifeste externe sont sous contrôle distinct ; le compte d'entraînement ne les lit pas. Le protocole sera gelé par G04/G08 avant toute évaluation. Citer la release, article et PhysioNet conformément à la fiche [R8].

### 9.5 PadChest — remplacement externe conditionnel [R13–R14]

1. Lire la page BIMCV et son accord. La collection complète est annoncée à 1,02 TB, hors enveloppe Bronze de 65 Go ; une petite collection d'exemple est indiquée mais n'est pas automatiquement un externe valide.
2. Demander formellement l'accès via le canal officiel, préciser recherche non clinique, sous-ensemble frontal adulte, volumes, règles de sélection préspécifiées, stockage local et éventuels produits dérivés. Demander index des lots, tailles, possibilité de sélection et droits de transformation/évaluation. Ne pas partager lien privé.
3. L'accord permet la recherche, restreint la redistribution et prévoit des conditions particulières pour les dérivés ; la suggestion de partager code/poids des modèles publiquement référencés ne supprime pas ces contraintes. Clarifier l'usage exact prévu, surtout transformation et cloud. Ne pas interpréter le lien de demande ou l'exemple Kaggle comme une autorisation de diffusion.
4. Attendre réponse et revue M1/M2/M3 ; aucune substitution automatique à VinDr. Ne pas employer PadChest/PadChest-GR simultanément pour entraîner et comme externe. Si PadChest est utilisé uniquement pour évaluer, vérifier indépendance et éligibilité avant gel. Citer l'article indiqué par BIMCV. En cas de refus ou lot hors budget, plan C si aucune alternative admissible à temps.

### 9.6 Sélection, prévision, approbation avant acquisition

Dans un futur environnement autorisé, inventorier les objets accessibles sans les récupérer si possible (nom, taille annoncée, version, partition, référence d'autorisation), puis seulement les petites métadonnées permises. Préspécifier critères de sélection (source, projection, âge si vérifiable, présence d'annotation, exclusions), sans figer les trois classes. Établir une liste blanche et un ordre de lots ; réserver l'externe avant développement. Évaluer pic Bronze, total, marge disque réelle, coût et délai ; M1/M2 valident faisabilité scientifique et M3 stockage/sécurité. Si inventaire inaccessible, demander confirmation ou suspendre ; ne pas lancer un téléchargement aveugle.

### 9.7 Acquisition et intégrité — uniquement en réalisation après autorisations

Utiliser le canal officiel et la destination privée. Désactiver synchronisation automatique vers services non autorisés. Un lot à la fois, vérifier quota et espace avant démarrage et extraction. Garder les objets partiels en transit contrôlé, reprendre seulement si version et mécanisme vérifiés. Vérifier chemins d'archive (refuser chemins absolus, `..`, liens sortants), tailles décompressées, nombre de membres, absence de collisions ; extraire les membres sélectionnés si permis, sans écraser un original. Calculer SHA-256 des fichiers, comparer aux valeurs officielles disponibles, isoler erreurs et écart d'inventaire. Ne pas déclarer un fichier sain par son extension. Une archive n'est supprimée qu'après preuve d'intégrité, contrôle de conservation et accord ; ne jamais effacer un original requis. Garder journal de lots, nombre attendu/obtenu/rejeté et raison. Les tests de qualité pixels sont G03.

### 9.8 Livraison et passage G03/G04

M1 renseigne inventaire Bronze et registre des droits, `storage_budget.csv`, restrictions et exclusions provisoires. Remet à M2 seulement les données autorisées ; conserver les cas externes dans la zone évaluateur. G03/G04 appliquent contrat Data validé, audits scientifiques et gel ; un lot complet techniquement ne prouve pas des labels compatibles. Revue commune avant toute utilisation. Si aucune source admissible : pas d'entraînement, fixtures synthétiques pour vérifier les interfaces uniquement. Le choix opérationnel de plan reste à valider.

## 10. Exemples et exercices de compréhension (fictifs, corrections incluses)

**E1 — Permission.** Un collègue a un compte PhysioNet approuvé et propose son token. Que faire ? **Correction :** refuser ; chaque utilisateur habilité suit son propre accès, même en équipe. Aucun partage de secret, même par message privé.

**E2 — Licence.** Un article est CC BY mais les fichiers sont soumis à DUA. Peut-on déposer les images sur GitHub ? **Correction :** non sur cette seule base ; licence de l'article ≠ licence des données. Vérifier usage et autorisation spécifiques ; unknown bloque la diffusion.

**E3 — Pic disque.** 24 Go Bronze existants + 18 Go archive + 25 Go nouveaux originaux extraits + 2 Go autres temporaires Bronze. **Correction :** 69 Go ; dépassement 4 Go, même si archive supprimée ensuite. Réduire le lot ou changer de plan avec autorisation ; ne pas toucher à la réserve pour masquer le dépassement.

**E4 — Débit.** 9 Go à 30 Mbit/s effectifs. **Correction :** 9×8×1000/30 = 2400 s, 40 min théoriques, hors extraction et interruptions.

**E5 — Couverture.** 1200 lignes de boîtes, 900 images distinctes attendues, 855 fichiers vérifiés. **Correction :** 855/900 = 95 % ; 45 manquantes. Ne pas diviser par 1200. Vérifier les IDs manquants, pas de duplication arbitraire.

**E6 — Plans.** CheXpert refusé, VinDr admissible et RSNA autorisé. **Correction :** plan B, pas C. RSNA seul avec externe indépendant ; pas de comparaison multisource. Si externe non admissible à temps, plan C et aucune revendication externe.

**E7 — Cloud.** Recherche locale autorisée, transfert Kaggle inconnu, GPU local lent. **Correction :** ne pas envoyer les données. GPU local admissible ou CPU et réduction raisonnée, demander clarification si besoin ; aucun abonnement sans accord.

**E8 — Intégrité.** Deux fichiers ont même hash, un nom différent. **Correction :** probabilité très forte de contenu octet identique ; vérifier provenance et exactitude du hash, conserver l'inventaire des références et éviter une seconde copie inutile. Ne pas déduire deux patients distincts. Deux hashes différents ne prouvent pas l'indépendance ; G03/G04 auditent.

**E9 — Cas de publication.** Le code peut être publié, poids et exemples unknown. **Correction :** revue du code et suppression des informations privées ; ne publier ni poids ni exemples ; démo locale autorisée seulement si droits applicables. Ne pas déclarer le MVP en ligne réussi.

## 11. Questions de validation des connaissances

Sans regarder les corrections :

1. Quelle différence entre licence d'un article, DUA et autorisation de compte ?
2. Que signifie `not_verified` par rapport à `approved` ?
3. Pourquoi un seul accord de M1 ne suffit-il pas pour trois utilisateurs ?
4. Pourquoi NIH n'est-il pas externe à RSNA ?
5. Quel rôle exact de VinDr train et test dans notre protocole ?
6. Quelles quatre conditions vérifier avant un transfert cloud ?
7. Calculer le pic Bronze si 15 + 25 + 28 Go coexistent ; décider.
8. Un hash local prouve-t-il la provenance ? Pourquoi ?
9. Quand A devient-il B, et quand B devient-il C ?
10. Pourquoi une archive de 70 Go est-elle bloquante même si 10 Go d'images seront conservées ?
11. Peut-on publier une Grad-CAM ou des poids parce que le code est libre ?
12. Quelles preuves transmettre à M2 et lesquelles ne doivent jamais entrer dans Git ?

**Auto-correction :** 1–3 : §3 ; 4–5 : §9.2/9.4 ; 6 : droits explicites, sécurité/accès, coût/quota et destination précise ; 7 : 68 Go >65, arrêt ; 8 : non, §4.3 ; 9 : §18 ; 10 : pic de transit ; 11 : non, droits distincts ; 12 : registre et provenance autorisés, jamais secrets/images/DUA privés. Proposition pédagogique non normative : refaire toute question ratée, en particulier 1, 3, 5, 6 et 9, avant manipulation réelle. La validation du document n'atteste pas la maîtrise.

## 12. Commandes futures et environnements (exemples, ne pas exécuter)

Les commandes suivantes supposent un environnement vérifié à l'étape 10, un chemin privé réel et l'autorisation de l'action. Elles ne déclenchent aucun téléchargement ici. Les chemins EXEMPLE sont fictifs. Ne pas créer un nouveau dépôt, ni exécuter de commandes d'installation maintenant.

**Windows CMD** — à la racine réelle du dépôt existant, contrôle du contexte et inventaire local futur :

```bat
cd /d "C:\chemin\vers\PneumoVision-AI"
git rev-parse --show-toplevel
git status --short
dir /-c "data\bronze\rsna\EXEMPLE"
certutil -hashfile "data\bronze\rsna\EXEMPLE\image_fictive.dcm" SHA256
git check-ignore "data/bronze/rsna/EXEMPLE/image_fictive.dcm"
```

`dir` montre des tailles de fichiers mais pas l'empreinte totale de Docker/WSL ; `certutil` ne vérifie que le hash calculé, à comparer avec une référence ; `git check-ignore` vérifie une exclusion, pas un contrôle d'accès. Vérifier disque disponible et taille récursive des dossiers par outil système à l'étape 10. Aucun original à déplacer pour le test.

**Kaggle — canal RSNA seulement si autorisé** : ouvrir le panneau Data dans le navigateur, vérifier tailles et droits, sélectionner un objet autorisé si le canal le permet. Un éventuel CLI officiel déjà disponible dans un environnement validé peut être examiné via `kaggle --help` puis `kaggle competitions files --help` ; syntaxe de listing/acquisition à reconfirmer avant usage. Ne pas exécuter une commande de téléchargement global ; ne pas intégrer de token à un notebook, Git ou ChatGPT. Si l'outil n'est pas disponible, rester sur le canal web officiel, sans installation nouvelle.

**Colab/Kaggle runtime Linux — seulement si transfert autorisé** : exemples de contrôles locaux (aucun montage ni accès réseau automatique) :

```bash
pwd
df -h
du -sh /chemin/prive/autorise
sha256sum /chemin/prive/autorise/image_fictive.dcm
```

Dans un notebook, ces commandes shell sont précédées de `!` si approprié ; elles ne sont pas destinées à être exécutées aujourd'hui. Vérifier disponibilité, persistance, quota, accès au notebook et suppression selon DUA. Ne pas faire de dataset Kaggle public ni synchroniser Drive sans droit. Une session privée n'établit pas à elle seule la conformité du cloud. Pour PhysioNet utiliser le canal authentifié officiel après credentialing ; PadChest uniquement le lien délivré par BIMCV ; Stanford uniquement le canal confirmé. Aucun lien signé ni secret dans le document. Docker n'intervient pas dans l'acquisition : pas de données Bronze dans ses images ou volumes runtime.

## 13. Tests unitaires et d'intégration futurs

Tous les tests ci-dessous restent **non exécutés**. Employer fixtures synthétiques non médicales et métadonnées fictives ; les vérifications réelles nécessitent accès/autorisation. Les résultats sont attendus, jamais observés.

| ID | Scénario | Résultat attendu | Emplacement / revue |
|---|---|---|---|
| T01 | droit unknown pour cloud | action bloquée | revue manuelle M1/M3, contrat Data |
| T02 | utilisateur non autorisé / preuve expirée | refus, aucune copie | revue accès M1 |
| T03 | lot prévu 66 Go Bronze | arrêt avant acquisition | contrôle budget M1 |
| T04 | archive partielle / taille incohérente | état incomplet, pas de promotion | `tests/data/test_manifest.py` futur |
| T05 | hash différent de référence | isoler, journaliser, refuser admission | même fichier de tests |
| T06 | chemin absolu, `../`, lien sortant | refuser extraction | même fichier de tests, fixture inoffensive |
| T07 | deux références même fichier / ID en conflit | pas de copie inutile, conflit tracé | même fichier de tests |
| T08 | 2 annotations pour 1 image | conserver relation ; compteur images distinctes | même fichier de tests |
| T09 | image manquante ou label absent | état incomplet, pas de normal implicite | G03 + test_manifest |
| T10 | source VinDr dans train/val | échec du contrôle, accès entraînement interdit | `tests/data/test_splits.py` G04 |
| T11 | manifestes ou secrets dans diff Git | revue refuse commit ; contrôler exclusions | revue M1/M3, CI future |
| T12 | transfert M1→M2/M3 | seuls objets explicitement autorisés ; aucune fuite externe | revue d'intégration, `tests/integration/test_pipeline.py` futur |

Tests de droit et sécurité incluent une revue humaine et preuves : un test automatisé de champ ne valide pas un contrat juridique. La recette future enregistrera commande, environnement, date, attendu/observé, preuve autorisée et statut. Pas de données réelles dans CI. G03/G04 approfondiront les tests de pixels, mapping, groupes et fuites ; G13 la sécurité intégrée.

## 14. Erreurs possibles et résolution

| Symptôme | Cause plausible (à vérifier) | Action |
|---|---|---|
| 401/403 accès refusé | compte, DUA, credentialing ou droit insuffisant | vérifier canal et statut ; demander support officiel ; pas de contournement |
| Portail Stanford illisible | redirection, migration ou authentification | revenir à AIMI, confirmer release et accord, demander canal officiel |
| CITI demande paiement | parcours d'inscription inadapté ou conditions modifiées | relire instructions PhysioNet, contacter support ; ne pas payer sans accord |
| 404/lot manquant | release changée / lien expiré | reconfirmer inventaire officiel et identité ; ne pas remplacer par miroir |
| 429/quota | limite fournisseur | respecter délai et règles, réduire lot ; pas de comptes multiples pour contourner |
| ZIP corrompu | interruption, contenu incomplet | isoler partiel, comparer taille/hash, reprendre seulement si permis |
| Disque saturé | pic archive/extraction ignoré | arrêter, mesurer, réduire ; ne pas purger globalement Docker ou supprimer originaux requis |
| Identifiants du CSV sans image | lot incomplet, release différente | réconcilier inventaires, tracer exclusion, pas de classe inventée |
| Hash inattendu | corruption ou autre version | ne pas écraser ; vérifier source et réacquisition autorisée |
| DUA interdit un dérivé ou transfert | usage non couvert | suspendre action, clarification écrite, plan de secours |
| Information potentiellement identifiante | anomalie de désidentification | isoler, signaler via procédure fournisseur, ne pas copier vers ChatGPT ou logs |

Aucun message d'erreur réel n'a été observé dans un environnement projet ; cette table est un guide de diagnostic futur.

## 15. Optimisation du stockage, RAM, CPU et GPU

| Poste | Plafond cible |
|---|---:|
| Bronze et archives | 65 Go |
| Manifestes et audits | 3 Go |
| Cache | 7 Go |
| Artefacts IA | 7 Go |
| Environnements Python | 8 Go |
| Docker | 7 Go |
| Réserve | 3 Go |
| **Total** | **100 Go** |

Budget financier **0 DH**, aucune dépense sans validation. Inventorier les tailles avant acquisition, mesurer les pics d'archive/extraction, contrôler les plafonds individuellement et le total. À 80 Go revue/réduction ; 90 Go blocage des copies non essentielles ; 100 Go arrêt des ajouts. Réserve non consommée sans arbitrage. Le fichier `data/metadata/storage_budget.csv` contiendra poste, limite, mesure, date, preuve, responsable, action ; détails à confirmer dans les documents techniques. Aucun chiffre réel mesuré.

- **Disque :** un original physique autorisé ; Silver/Gold référencent Bronze. Archives et extraction comptées simultanément. Aucun binaire image dans Parquet. Éviter copies notebook, caches du navigateur et synchronisation automatique ; tenir compte de Node/build, Docker/WSL et couches partagées sans double comptage ; soumettre arbitrage si empreinte non couverte. Ne jamais supprimer les preuves ou originaux requis.
- **RAM :** inventaire et SHA-256 par flux/lots, pas de lecture de toutes les images. Métadonnées Parquet par colonnes/batches ; bornage des temporaires. Décodage paresseux G03/G04 ; limites à mesurer étape 10.
- **CPU :** acquisition et hash surtout I/O ; un lot à la fois pour maîtriser pics, limiter concurrence après mesure. Ne pas convertir systématiquement les images pour gagner du disque ; garder intégrité et recette auditée.
- **GPU :** aucun GPU nécessaire pour les démarches ou inventaires ; réserver les ressources IA aux guides G05–G09. GPU local admissible puis cloud autorisé, sinon CPU et sous-ensemble raisonné. Aucune promesse de quota gratuit.

Exemple de décision fictive : 61 Go Bronze au pic + 2 Go manifestes + 4 Go cache + 5 Go artefacts + 6 Go Python + 5 Go Docker = 83 Go utilisés hors réserve, donc revue à 80 Go ; marge de 17 Go totale mais seulement 4 Go Bronze. Ne pas transférer arbitrairement le solde d'une enveloppe à Bronze.

## 16. Sécurité, confidentialité, licences et limites scientifiques

D01/D10/P3-4 : aucun diagnostic, aucun patient réel en démonstration publique, aucune réidentification, aucune diffusion non autorisée. Une image désidentifiée reste potentiellement sensible. Chaque source/version/utilisateur/usage requiert sa preuve. L'équipe doit vérifier les règles institutionnelles et applicables à l'environnement concret ; ce guide ne certifie aucune conformité réglementaire au Maroc ou ailleurs.

Stockage privé avec accès minimal, permissions vérifiées, chiffrement approprié lorsque requis, sauvegarde uniquement si permise et comptée dans le budget. Pas de partage de comptes, tokens, URL privées, DUA signés, données ou poids restreints via Git/ChatGPT. Pas de copie dans Docker runtime, pas de log sensible. Révocation ou anomalie identifiante : interrompre, protéger, signaler au fournisseur selon conditions, demander à l'encadrant. Ne pas utiliser un service d'IA externe pour inspecter des fichiers restreints.

La licence de l'article, du code ou des poids ImageNet ne remplace pas les conditions des données utilisées. Avant diffusion, M3/M2 examinent séparément poids, métriques agrégées, figures, exemples, code et service d'inférence ; M1 vérifie les sources. Si droit unknown : ne pas diffuser. Docker local reste obligatoire, mais local ne veut pas dire autorisé par défaut.

Limites scientifiques : disponibilité et licence ne prouvent pas qualité, représentation adulte/frontal, compatibilité des annotations ni indépendance. RSNA dérive de NIH ; VinDr est entièrement réservé ; PadChest uniquement remplacement approuvé. Pas de mapping final, pas de calibration/choix de seuil sur externe, pas de résultat inventé. Les audits préspécifiés de G03/G04 et l'évaluation G08 sont nécessaires. Les différences de domaine peuvent subsister même en respectant les droits.

## 17. Livrables et critères d'acceptation

**Actuel :** G02 V1.0, 20 rubriques, sources officielles contrôlées et limites explicites, procédure par source, exercices fictifs, commandes futures. G01 final et STATUS sont mis à jour séparément ; DECISIONS inchangé. Aucun registre réel d'autorisations ni inventaire de données constitué.

Checklist documentaire (validation explicite attendue) :

- [ ] Les quatre canaux officiels et limites de vérification sont correctement distingués.
- [ ] Les démarches individuelles, licence/DUA, attribution, droits cloud/dérivés/poids sont expliqués sans supposer d'accord.
- [ ] Les étapes de sélection, acquisition, intégrité, contrôle des archives et stockage sont praticables et conditionnelles.
- [ ] Les calculs de pic, unités, débit, couverture et exercices sont vérifiables.
- [ ] Les plans A/B/C, indépendance de VinDr, filiation NIH et 0 DH/100 Go sont préservés.
- [ ] Les chemins V1.1, Parquet, originaux uniques et interfaces M1/M2/M3 sont respectés ; aucun contrat anticipé comme définitif.
- [ ] Les tests attendus, erreurs, responsabilités, restrictions et solutions de secours sont documentés ; aucune exécution revendiquée.
- [ ] G02 V1.0 approuvé explicitement avant S6.3 contrat Data.

**Futurs livrables de réalisation :** registre Parquet avec preuves par source/usage/utilisateur, inventaire Bronze et hashes, journal de lots/exclusions, budget mesuré et contrôlé, preuve de droits, décision de plan, procédure d'accès externe, remise autorisée et Dataset Card alimentée. Acceptation technique : seulement après preuves des droits, inventaire complet pour la liste retenue, contrôle d'intégrité, absence de duplication non nécessaire, plafonds respectés et audits G03/G04 ; aucune revendication de performance.

## 18. Solutions de secours et distinction MVP/extensions

| Plan | Développement | Évaluation | Condition / conclusion autorisée |
|---|---|---|---|
| A prioritaire | RSNA + complément CheXpert compatible (autre seulement approuvé) | interne + externe indépendant (VinDr réservé de préférence) | droits, taille, labels, indépendance établis ; comparaison mono/multisource seulement si mesurée |
| B | RSNA seul | interne + externe admissible | complément bloqué ; transfert externe mono-source seulement ; E4 reportée |
| C | RSNA seul | interne groupé | externe non admissible à temps ; E4/E5 reportées, aucune généralisation externe évaluée |

A→B si complément incompatible, inaccessible ou hors ressources mais externe admissible. A/B→C uniquement si aucun externe admissible à temps. PadChest alternative externe conditionnelle, jamais automatique. Si RSNA non admissible : arrêt expérimental et fixtures synthétiques pour test technique, MVP IA incomplet. Ne pas réduire le test pour obtenir un meilleur score ; toute sélection externe est préspécifiée avant gel. Le choix opérationnel n'est pas encore établi. Après gel, modification exige analyse d'impact, version et nouvelle évaluation vierge si nécessaire.

P0 : droit, provenance, budget, inventaire et séparation des accès ; DICOM côté Data si nécessaire, PNG/JPEG et zoom simple côté UI. P1 : import DICOM UI et réglages avancés, seulement si P0 stable ; P2 : autres sources/tâches, multimodal, infrastructure avancée après MVP. Hébergement en ligne conditionnel indépendant du plan de données ; Docker local reproductible obligatoire. DVC/MLflow ne sont pas nécessaires. Toute modification de décision requiert justification et approbation explicite.

## 19. Ressources officielles vérifiées et limites

Consultation publique durant cette session. Les dates de publication des pages ne sont pas des dates d'autorisation de l'équipe. Les URL ci-dessous pointent vers les pages documentaires, pas vers des fichiers médicaux ou liens privés. [E] à lire en priorité, [A] complément. Durées d'étude détaillées à l'étape 8.

| Réf. | Source officielle et lien | Partie / résultat de vérification |
|---|---|---|
| R1 E | [RSNA challenge 2018](https://www.rsna.org/artificial-intelligence/ai-image-challenge/rsna-pneumonia-detection-challenge-2018) | Download the datasets, Terms of use ; provenance NIH et canaux officiels visibles |
| R2 E | [RSNA Terms of Use and Attribution](https://www.rsna.org/-/media/files/rsna/education/ai-resources-and-training/ai-image-challenge/pneumonia-detection-challenge-terms-of-use-and-attribution.pdf?hash=03B32453B8646245DE131339F09282D1&rev=db1621c90e7d4814b070161153cc600b) | Document d'une page inspecté visuellement ; clauses d'attribution, non-réidentification et usages |
| R3 E | [Kaggle rules RSNA](https://www.kaggle.com/c/rsna-pneumonia-detection-challenge/rules) | Référence officielle retrouvée, page ouverte mais texte complet non lisible ; relecture authentifiée indispensable |
| R4 E | [Kaggle Data RSNA](https://www.kaggle.com/c/rsna-pneumonia-detection-challenge/data) | Panneau officiel retrouvé ; inventaire réel, accès et tailles non vérifiés |
| R5 E | [Stanford AIMI CheXpert](https://aimi.stanford.edu/datasets/chexpert-chest-x-rays) | DOI 10.71718/y7pj-4v93, description et lien d'accès ; section licence spécifique non renseignée dans le rendu |
| R6 E | [Stanford AIMI Shared Datasets](https://aimi.stanford.edu/data) | politique générale de recherche non commerciale gratuite, attribution, canal de distribution ; ne vaut pas DUA CheXpert |
| R7 E | [Portail lié depuis la fiche CheXpert](https://stanfordaimi.azurewebsites.net/datasets/8cbd9ed4-2eb9-4565-affc-111cf4f7ebe2) | lien suivi, aucun texte authentifié exploitable ; vérifier canal effectif et accord au moment de la demande |
| R8 E | [PhysioNet VinDr-CXR 1.0.0](https://physionet.org/content/vindr-cxr/1.0.0/) | Access, Files, citations et Data Description ; release et exigences confirmées |
| R9 E | [Licence VinDr](https://physionet.org/content/vindr-cxr/view-license/1.0.0/) | Credentialed Health Data License 1.5.0, clauses 1–9 |
| R10 E | [DUA VinDr](https://physionet.org/content/vindr-cxr/view-dua/1.0.0/) | Credentialed Health Data Use Agreement 1.5.0, clauses 1–10 |
| R11 E | [PhysioNet CITI instructions](https://physionet.org/about/citi-course/) | Étapes 1–7, affiliation prévue, rapport de formation |
| R12 A | [PhysioNet FAQ](https://physionet.org/about/faqs/) | Credentialed data ; page officielle retrouvée, compléter procédure personnelle |
| R13 E | [BIMCV PadChest](https://bimcv.cipf.es/bimcv-projects/padchest/) | Disponibilidad de los datos, demande formelle, volume publié et conditions |
| R14 E | [PadChest Research Use Agreement](https://bimcv.cipf.es/bimcv-projects/padchest/padchest-dataset-research-use-agreement/) | Clauses 1–12, recherche, dérivés, non-partage, révocation |

Ordre d'étude : R1–R4 pour RSNA ; R5–R7 pour CheXpert ; R8–R11 pour externe ; R13–R14 pour secours. R1/R2/R5–R11/R13–R14 ont fourni du contenu public consulté (R7 page sans texte utile, à recontrôler), R3/R4/R12 sont des références retrouvées avec limites ci-dessus. Aucun compte, licence signée ni accès effectif vérifié. Le catalogue 03 contient la comparaison des labels et les articles scientifiques : ne pas recopier ce benchmark ici. Les règles peuvent évoluer ; réexaminer au moment de l'usage et avant publication.

## 20. Prompt de la future session d'apprentissage et réalisation G02

> Nous sommes en phase réalisation de PneumoVision AI après validation de la préparation, reconfirmation J1 et autorisations applicables. Utilise G02 validé, G01, le catalogue 03 V1.1 et les contrats approuvés. Explique-moi les droits d'accès et fais-moi résoudre les exercices de pic disque et de couverture avant correction. Guide-moi source par source pour vérifier le canal officiel, l'accord, les droits individuels et la destination ; attends mes preuves non sensibles avant de qualifier un usage d'autorisé. Établis avec moi le registre et l'inventaire en utilisant les chemins V1.1, sans partager de secrets ni de données privées. Ne lance aucune acquisition avant validation du lot, du budget et du droit. Travaille par petits blocs, distingue commandes Windows/Colab/Kaggle et résultats réellement exécutés. Maintiens VinDr hors développement, respecte A/B/C et arrête toute action non admissible. À la fin, donne fichiers, décisions, tests exécutés/non exécutés, blocages et prochaine action ; attends ma validation.

---

### Bilan S6.2 et limites

G01 V1.0 validé explicitement ; G02 V1.0 proposé ; index V1.1 validé. 2/15 guides rédigés, 1/15 validé, 0/3 contrats ; total 3/19 rédigés, 2/19 validés ; 5/11 étapes de préparation validées (45,5 %). Aucun avancement d'implémentation. 38 décisions inchangées ; aucune nouvelle décision technique. STATUS actualisé additivement, DECISIONS non modifié. Vérification documentaire des références disponibles, des permissions publiées et des chemins ; accès authentifiés et capacités non établis. Le texte spécifique CheXpert et les règles Kaggle réellement applicables restent à examiner. Les propositions de champs, exercices, commandes et tests ne constituent ni un contrat ni une exécution. Git courant non inspecté, accords individuels non attestés. Aucun téléchargement de données, installation, demande d'accès effectuée ou développement.

### Prompt suivant — S6.3 contrat Data (après validation explicite G02)

> Je valide définitivement `docs/guides/G02_acces_licences_datasets.md` V1.0 sur le plan documentaire. Fournis sa version finale et prépare uniquement `docs/contracts/data_schema.md` conformément à S05-07, à l'index 06 V1.1, aux 38 décisions et aux documents 01–05, G01 et G02. Définis intégralement les schémas Parquet Bronze/Silver/Gold, champs, types, nullabilité, règles de validation, provenance, chemins relatifs, identifiants, checksums, annotations originales/harmonisées, incertitudes et exclusions, groupes patient, partitions et accès séparé au test externe, versions et interface Dataset PyTorch. Réconcilie explicitement les variantes de noms sans synonymes inutiles ; ne fige pas le mapping avant audit. Respecte les plans A/B/C, les droits, les originaux uniques, 0 DH et les enveloppes 100 Go. Fournis des exemples fictifs, tests contractuels non exécutés, critères d'acceptation, limites, fichier Markdown téléchargeable et STATUS actualisé ; DECISIONS inchangé sauf décision approuvée. Attends ma validation explicite du contrat Data avant G03. N'effectue ni installation, acquisition, développement ni test technique.


### Validation finale — 27 novembre 2026

La porteuse du projet a validé définitivement G02 V1.0 sur le plan documentaire et autorisé S6.3 (contrat Data). Le contenu pédagogique est conservé ; le bilan et le prompt précédents décrivent la session historique. La validation ne constitue pas une preuve de maîtrise, de droits, d’accès ni d’acquisition. Aucune nouvelle décision technique.

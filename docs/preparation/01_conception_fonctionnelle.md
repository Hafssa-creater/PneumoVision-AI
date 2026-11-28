# 01 — Conception fonctionnelle | PneumoVision AI

**Version documentaire :** 1.1 — version finale validée, avec clarification des objectifs nominaux  
**Date :** 27 novembre 2026  
**Statut :** **Validée explicitement par la porteuse du projet le 27 novembre 2026** ; accord individuel des autres membres non attesté  
**Emplacement cible du dépôt :** `docs/preparation/01_conception_fonctionnelle.md`  
**Documents de référence :** `PROJECT_INSTRUCTIONS.md`, `PneumoVision_AI_Dossier_de_conception_V3.pdf`, `DECISIONS.md`, `STATUS.md`, `00_roadmap.md`, version initiale de ce fichier.  
**Portée :** conception fonctionnelle seulement. Aucun jeu de données téléchargé, aucun modèle entraîné, aucun test technique exécuté, aucun service déployé.

> **Convention de lecture.** **[RÉF]** = repris des décisions/dossier V3 ; **[PROP]** = précision issue de la proposition V1.1 désormais approuvée, sauf point explicitement ouvert ; **[OUVERT]** = point dépendant de vérifications. Les décisions D01–D10 restent en vigueur selon le registre actualisé ; les vérifications techniques et les accords individuels non attestés restent ouverts.

## 1. Objectif et critères de l'étape

**Objectif :** formaliser ce que le prototype doit permettre à ses utilisateurs, avec des limites médicales et juridiques explicites, un périmètre P0/P1/P2 réaliste, des scénarios de recette observables et un repli en cas d'échec des prérequis. **Cette étape ne choisit pas définitivement les labels, les datasets, les seuils ou les contrats techniques** : ces décisions seront établies aux étapes correspondantes.

**Critères de validation de l'étape 1 :** (1) vision et non-usage clinique approuvés ; (2) utilisateurs et parcours approuvés ; (3) arbitrages P0/P1 explicites ; (4) cible trois classes reconnue provisoire ; (5) plan nominal/de secours approuvé ; (6) critères de recette observables et responsabilités identifiés ; (7) questions bloquantes listées avec responsables. La validation de l'étape 1 ne signifie pas validation des accès, des étiquettes ou du fonctionnement logiciel.

## 2. Vision, problématique et hypothèse scientifique

### 2.1 Problème [RÉF, reformulé]

Les radiographies thoraciques présentent des observations variées. Leur interprétation clinique requiert des professionnels compétents et un contexte clinique ; des modèles d'apprentissage profond peuvent être étudiés pour classifier certaines **annotations radiologiques** sur des données de recherche, mais une bonne performance sur une source ne garantit pas une performance sur un autre hôpital, dispositif, protocole ou groupe de patients. La coexistence de formats, définitions de labels et politiques d'accès hétérogènes complique une comparaison reproductible.

**Problème de recherche ciblé :** comment construire, documenter et évaluer de manière reproductible un pipeline de classification CXR, et comment la performance change-t-elle lorsqu'on entraîne sur plusieurs sources hospitalières compatibles puis qu'on évalue sur une source indépendante ?

### 2.2 Question et hypothèse [RÉF]

**Question :** « L'entraînement multisource améliore-t-il la généralisation sur une source hospitalière indépendante, par rapport à l'entraînement mono-source, à protocole d'évaluation comparable ? »

**Hypothèse à tester, et non résultat acquis :** un apprentissage multisource, si les labels et populations sont comparables, pourrait améliorer certaines mesures sur un jeu externe. Une absence d'amélioration, une dégradation ou l'impossibilité de comparer constituent également des résultats de recherche valables et à rapporter.

**Comparabilité requise :** même définition de la tâche, mêmes règles d'exclusion, partitions indépendantes, prétraitement cohérent, métriques compatibles, sélection de modèles sur validation uniquement ; ne jamais exploiter le test externe pour ajuster le mapping, les hyperparamètres ou choisir le meilleur modèle.

### 2.3 Proposition de valeur [PROP]

Une seule démonstration combine : provenance des données, comparaison CNN/DenseNet121, inférence sur des exemples autorisés, visualisation Grad-CAM, indicateurs réellement mesurés et documentation des erreurs. Cette **intégration recherche + application** est l'apport du projet ; aucune supériorité clinique ou commerciale n'est revendiquée.

### 2.4 Nature du livrable et langage de sécurité [RÉF]

**Prototype de recherche et d'enseignement uniquement.** Interdits dans le MVP : diagnostic médical, dépistage opérationnel, triage de patients, priorisation de soins, décision thérapeutique, compte rendu médical automatisé, intégration à un PACS hospitalier réel, stockage de dossiers patients. Les scores reflètent des sorties du modèle (non des probabilités de maladie validées cliniquement) ; une carte Grad-CAM **n'est pas une segmentation ni une preuve de localisation pathologique**. Utiliser « observation/annotation radiologique cible », jamais « pneumonie confirmée » sur la base du seul label opacité.

## 3. Parties prenantes et utilisateurs

| Acteur | Priorité | Objectif | Droits / frontière |
|---|---|---|---|
| Étudiant·e ingénieur·e, équipe projet | Immédiat | Construire, comprendre, auditer, présenter | Accès de développement aux ressources autorisées ; pas de partage de données restreintes |
| Encadrant·e / jury | Immédiat | Vérifier démarche et résultats, rejouer une démonstration | Exemple autorisé, chiffres sourcés, limites visibles |
| Chercheur·e IA / imagerie | Immédiat | Comparer modèles et stratégies de validation | Rapports de métriques et configuration, pas de promesse diagnostique |
| Partenaire médical / radiologue | Futur, consultatif | Donner un avis sur libellés, erreurs et pertinence | Aucun usage clinique dans cette version |
| Administrateur hospitalier / patient | Hors périmètre MVP | — | Aucun workflow patient, comptes cliniques ou décisions de soins |

**Contexte d'utilisation [PROP] :** démonstration en ligne comme objectif nominal, sous réserve des ressources, droits et contrôles de sécurité ; démonstration locale comme secours, dans les deux cas sur des exemples dont l'usage et la diffusion sont explicitement permis ; possibilité d'importer des images de recherche contrôlées dans un environnement non public si la licence et la confidentialité le permettent. L'ouverture au public d'un upload arbitraire d'images médicales n'est **pas** un prérequis du MVP.

## 4. Parcours utilisateurs et règles métier

### UC-01 — Consulter une démonstration explicable (P0)

1. Le visiteur ouvre la page d'accueil ; l'avertissement « recherche, pas de diagnostic » est immédiatement visible.
2. Il choisit un exemple autorisé ou charge un fichier admissible dans le périmètre de la démonstration.
3. Le système valide type, taille, décodabilité et contraintes vérifiables du fichier. Une validation de format n'établit **pas** la conformité médicale, l'âge, ni la qualité diagnostique.
4. L'image est prévisualisée ; l'utilisateur peut zoomer. Les réglages d'affichage, s'ils sont présents, n'altèrent pas silencieusement le tenseur du modèle.
5. Après lancement explicite, l'API appelle le modèle réel et présente la catégorie produite, les scores, la version, les avertissements et le statut.
6. Si la carte Grad-CAM est disponible, l'utilisateur affiche/masque la superposition et règle son opacité ; la légende indique « visualisation explicative non validée comme localisation ».
7. En cas d'erreur de fichier/modèle/traitement, aucune prédiction fictive n'est affichée.

**Variantes :** entrée invalide → erreur compréhensible ; modèle indisponible → indisponibilité explicite ; sortie inconnue → ne pas présenter comme normale ; mock éventuel pendant le développement → étiqueté et interdit dans la livraison finale.

### UC-02 — Examiner les performances (P0)

L'utilisateur ouvre « Performances », sélectionne éventuellement un modèle ou une source **si des résultats comparables existent**, et voit les métriques calculées avec modèle/version, dataset, split, protocole, date et nombre d'exemples. Les métriques indisponibles sont indiquées « non mesuré » ; pas de graphiques fictifs présentés comme résultats.

### UC-03 — Comprendre les données et les limites (P0)

L'utilisateur accède à « Données / À propos », consulte provenance, descriptions de sources, statut des licences, définition provisoire/finale des catégories, exclusions, limites et mention de non-usage clinique ; aucun lien de téléchargement non autorisé n'est fourni.

### UC-04 — Utiliser des améliorations (P1)

Si le temps le permet : lecture DICOM frontal **fiable**, réglages avancés luminosité/contraste, abstention sur seuil étudié et couverture mesurée, statistiques descriptives, export PDF de *résultat de recherche* explicitement non clinique, comparaison interactive. Chaque fonction P1 doit avoir son propre test avant activation.

### Règles métier transversales [PROP]

- **RM-01 :** aucun examen réel de patient ne doit entrer dans une démonstration publique ; aucune donnée non autorisée ne doit être utilisée.
- **RM-02 :** les prédictions s'appuient sur un checkpoint et un prétraitement identifiés, jamais sur des valeurs simulées non signalées.
- **RM-03 :** aucune entrée ne doit être réinjectée automatiquement dans l'entraînement.
- **RM-04 :** si les labels sont incertains, non comparables ou multi-étiquettes incompatibles avec la cible exclusive, les cas sont exclus, marqués ou traités dans une extension ; jamais convertis silencieusement en « normal ».
- **RM-05 :** test final et test externe sont réservés et ne guident pas les itérations.
- **RM-06 :** l'absence d'anomalie **annotée** ne signifie pas absence médicale de pathologie.
- **RM-07 :** les réglages de visualisation ne modifient pas le prétraitement algorithmique à l'insu de l'utilisateur.
- **RM-08 :** l'interface distingue « modèle indisponible », « entrée refusée », « classe produite » et, si activé, « abstention ».

## 5. Benchmark fonctionnel : solutions existantes et différenciation

**Méthode :** comparaison des usages décrits dans la documentation officielle, et non audit expérimental des logiciels. Aucun produit n'a été installé ni testé. Ce tableau **ne constitue pas une étude de marché commerciale** ni une comparaison de performance clinique.

| Solution / catégorie | Capacité pertinente attestée | Ce qu'on peut en apprendre | Pourquoi ne remplace pas à lui seul notre MVP |
|---|---|---|---|
| **OHIF Viewer** — visionneuse web open source | Visualisation médicale web, intégration DICOMweb | Navigation, ergonomie et modes d'affichage | Une visionneuse générique ne fournit pas notre protocole de formation/évaluation CNN multisource ni nos propres résultats |
| **3D Slicer** — logiciel d'analyse d'images | Visualisation, segmentation, traitement et analyse | Ergonomie imagerie et exploration de données | Périmètre plus général, principalement application de recherche ; ne résout pas nos contrats et expérience web ciblée |
| **MONAI Label** — annotation assistée par IA | Assistance à l'annotation et interaction avec outils d'imagerie | Flux de labellisation et supervision | Notre P0 ne vise pas la création interactive d'annotations ni l'entraînement continu |
| **CheXpert** — dataset / benchmark de recherche | Radiographies annotées à partir de rapports, labels avec incertitude | Protocoles et complexité de l'étiquetage | Fournit des ressources de recherche, non notre application intégrée et notre validation |
| **PACS / IA radiologique clinique** — famille de solutions | Archivage et workflows hospitaliers selon produit | Contraintes d'interopérabilité et de sécurité | Intégration hospitalière, actes cliniques et conformité explicitement hors MVP ; aucune équivalence revendiquée |

**Positionnement [PROP] :** prototype pédagogique et scientifique d'une chaîne CXR *de bout en bout*, à périmètre volontairement restreint et avec transparence des données, des métriques et des limites. **Non-objectif :** concurrencer un PACS ou un logiciel radiologique autorisé à l'usage clinique.

Sources officielles : [OHIF](https://docs.ohif.org/), [3D Slicer](https://slicer.org/), [MONAI Label](https://project-monai.github.io/label.html), [Stanford CheXpert](https://aimi.stanford.edu/datasets/chexpert-chest-x-rays). Vérification des sources : 27 novembre 2026.

## 6. Fonctionnalités et priorités (matrice validée)

**Convention de priorité :** P0 = nécessaire à la recette du MVP ; P1 = amélioration livrable si P0 stable et testée ; P2 = après livraison. Les choix ci-dessous réconcilient la page 3 du dossier V3 et le brouillon plus récent. Le numéro F est un identifiant documentaire de cette version, **sans créer encore un contrat API**.

| ID | Fonction | Priorité validée | Définition d'acceptation vérifiable |
|---|---|---|---|
| F01 | Import PNG/JPEG **autorisés** | **P0** | Fichier valide pris en charge ; contenu illisible/trop gros/refusé déclenche erreur explicite ; aucune image non autorisée distribuée |
| F02 | Prévisualisation + zoom simple | **P0** | Image correctement orientée visible ; zoom réversible ; aucune altération silencieuse de l'entrée IA |
| F03 | Contrôle serveur de l'upload | **P0** | Type réellement décodé, taille, dimensions, limites de traitement vérifiés ; aucun traitement si refus |
| F04 | Classification du **label final audité** | **P0 conditionnel** | Sortie du vrai modèle avec libellé, scores, version et limites ; 3 classes seulement si mapping validé |
| F05 | Grad-CAM explicative | **P0** | Carte rattachée à la même image, modèle et classe ; superposition alignée, ajustable ou affichée/masquée ; avertissement visible |
| F06 | Page « Performances » | **P0** | Métriques réellement mesurées, contexte et provenance visibles ; valeurs manquantes non inventées |
| F07 | Exemples autorisés + avertissements | **P0** | Démonstration reproductible sans donnée privée ; mention non clinique sur parcours et résultats |
| F08 | « Données / À propos » | **P0** | Sources, périmètre, versions, méthodologie et limites consultables |
| F09 | Parcours de bout en bout avec FastAPI et React | **P0** | Une requête d'exemple passe par l'API vers le vrai modèle ; pas de mock actif en recette |
| F10 | Démarrage reproductible Docker | **P0** | Procédure locale testée sur environnement identifié ; erreurs de configuration explicites |
| F11 | Lecture DICOM frontal dé-identifié | **P1** | Décodage/orientation/photométrie vérifiés sur exemples autorisés ; sinon fonctionnalité désactivée |
| F12 | Contraste/luminosité avancés | **P1** | Modification de l'affichage isolée du tenseur d'inférence |
| F13 | Abstention avec seuil | **P1** | Seuil fixé **sur validation**, couverture et erreurs mesurées ; non décrite comme sécurité clinique |
| F14 | Export PDF « recherche » | **P1** | Document clairement non clinique, sans identité, indiquant modèle et limites |
| F15 | Comparaisons interactives et statistiques par source | **P1** | Affichage seulement si données effectivement mesurées et comparables |
| F17 | Déploiement en ligne de démonstration | **Objectif nominal conditionnel** | Instance HTTPS accessible, parcours P0 réel testé, droits et ressources vérifiés ; sinon repli local documenté |
| F16 | Localisation supervisée, multipathologie, multimodal, PACS | **P2** | Spécifications et validation propres après MVP |

**Arbitrage approuvé :** F01 PNG/JPEG P0 et F11 DICOM P1 suivent le dossier V3 ; le brouillon proposait DICOM P0. F02 zoom simple P0 et F12 réglages avancés P1 suivent le même principe. Des contraintes médicales de sécurité restent P0, même si le support DICOM est facultatif.

## 7. Tâche IA et données : engagements et inconnues

### 7.1 Population et entrée [RÉF]

Radiographies thoraciques **adultes frontales AP/PA**, provenant de sources hospitalières réelles, avec droits vérifiés ; exclusions de profil ou qualité à documenter. Les PNG/JPEG sont destinés à l'interface MVP ; les DICOM peuvent intervenir dans la préparation du dataset et éventuellement dans l'upload P1, selon accès et décodage. Les images de recherche ne doivent pas être envoyées à un hébergement tiers sans droits explicites.

### 7.2 Catégories scientifiques provisoires [D04 — OUVERT]

| ID provisoire | Libellé prudent | Condition requise |
|---|---|---|
| `0` | Absence d'anomalie **annotée** | Source fournit explicitement un état comparable, et non simple manque de label |
| `1` | Opacité pulmonaire cible | Annotation d'opacité compatible avec définition du protocole, cooccurrences auditées |
| `2` | Autres anomalies annotées | Anomalie explicitement décrite et règles d'exclusivité vérifiées |

L'exemple RSNA (« Normal », « Lung Opacity », « No Lung Opacity / Not Normal ») est une **hypothèse de mapping**, pas une équivalence prouvée pour d'autres sources. Des exemples CheXpert peuvent être multilabel, incertains ou dérivés de rapports : **ne pas assimiler négatif, inconnu, non mentionné et normal**. Les règles pour cas multiples, ambigus et incertains doivent être figées après audit avant tout entraînement. Si la définition exclusive à trois classes ne tient pas, **proposer une décision D04 motivée** et un repli de tâche scientifiquement défendable plutôt que forcer un mapping faux.

### 7.3 Sources pressenties [D03 — OUVERT]

- **RSNA** : candidat de base pour entraîner ; vérifier fichiers effectivement étiquetés, licence et liens historiques NIH.
- **CheXpert** : candidat complémentaire, seulement si labels, accès et conditions compatibles.
- **VinDr-CXR** : candidat à réserver à un test externe si les droits et protocoles le permettent ; ne pas utiliser pour l'entraînement et le test externe simultanément.
- **Autres collections du dossier V3** : alternatives à évaluer à l'étape 3, non engagées pour le MVP.

**Indépendance :** séparer patients au sein de chaque source si identifiants fiables ; contrôler doublons exacts/proches et filiations entre collections (RSNA/NIH, notamment). Une origine hospitalière différente ou un nom de dataset différent **ne suffisent pas à démontrer l'indépendance**. Conserver le test externe intact, avec accès contrôlé et évaluation finale unique après gel des choix.

### 7.4 Versionnement et livrables de données [D05]

Architecture légère **Bronze → Silver → Gold**, provenance, manifestes, checksums, mapping et exclusions documentés. `PneumoVision-CXR v1.0` reste le nom **cible** du jeu interne, non un dataset déjà constitué. Manifestes par image, description des sources, Dataset Card, partitions et preuves de droits seront précisés à l'étape 3 et dans les contrats des étapes 2 et 5.

## 8. Cahier des charges non fonctionnel

| ID | Domaine | Exigence fonctionnelle de qualité | Preuve future attendue |
|---|---|---|---|
| NF01 | Confidentialité | Aucune image de patient réelle/non autorisée en public ; aucune métadonnée identifiante dans logs ou rendus | Inspection des données de démo et du flux de logs |
| NF02 | Sécurité des entrées | Contrôle serveur, limites de taille, décodage, durée de traitement ; pas de confiance au seul suffixe | Tests fichier malformé, contenu incorrect, taille excessive |
| NF03 | Gestion des données | Traitement temporaire, nettoyage des fichiers d'upload, pas de réentraînement automatique | Revue de code + tests temporaires et politique de rétention |
| NF04 | Reproductibilité IA | Seed, configuration, versions, splits, provenance, métriques, checkpoint identifiables | Commandes de reproduction et manifeste contrôlé |
| NF05 | Validation correcte | Groupement patient si possible, contrôle doublons intersources, test final isolé | Rapport d'audit de splits et protocole |
| NF06 | Transparence | Scores non diagnostiques, modèle/limites toujours visibles, Grad-CAM correctement qualifiée | Recette UI sur succès, erreur et manque de mesures |
| NF07 | Compatibilité | Démarrage local Docker documenté, navigateurs de démonstration précisés | Test réel sur environnement déclaré |
| NF08 | Latence et ressources | Mesurer latence d'inférence CPU **chaude**, temps de chargement, RAM et erreurs ; objectif indicatif **< 5 s** selon dossier V3, sans garantie | Mesures sur machine, taille d'image et modèle consignés |
| NF09 | Ergonomie | Interface responsive, lisible au clavier autant que possible, contraste et messages compréhensibles, information non fondée uniquement sur la couleur | Scénarios d'accessibilité et revue manuelle |
| NF10 | Maintenabilité | Documentation, modules séparés, contrats versionnés, erreurs standardisées | Revue repository, tests et commandes d'installation **ultérieure** |
| NF11 | Gestion des droits | Pas de publication d'images, poids, liens directs ou artefacts sans licence applicable ; cloud autorisé seulement après contrôle | Matrice de licences et décision de publication |
| NF12 | Exactitude affichage | Même preprocessing pour validation et inférence selon protocole ; image affichée/heatmap géométriquement cohérentes | Tests transformations et superposition |

**HTTPS [PROP] :** obligatoire si une instance distante autorisée est exposée. Pour une démonstration isolée en local, la présence d'HTTPS n'est pas une condition de recette, mais l'absence d'exposition publique doit être vérifiable. Aucune authentification clinique, audit de soin ou gestion de dossiers patients n'est envisagée.

## 9. Périmètre du MVP et scénarios de livraison

### Plan A — objectifs nominaux scientifique et applicatif [RÉF + validation]

1. Construction du dataset interne PneumoVision-CXR multisource comme objectif principal : RSNA + complément compatible si accessible ; source indépendante réservée.
2. CNN baseline, DenseNet121 avec extraction de caractéristiques et fine-tuning ; modèles sélectionnés sur validation et **pas** sur test final.
3. Mesures réelles et comparaison honnête ; évaluation externe seulement si accès, compatibilité et indépendance démontrés.
4. Application React/TypeScript + FastAPI, Grad-CAM, pages de transparence, exemples autorisés, démarrage Docker local testé et déploiement en ligne visé sous réserve des ressources, autorisations et contrôles de sécurité.
5. Démonstration, documentation technique et soutenance.

### Plan B — secours de livraison [RÉF + PROP]

Les deux replis sont indépendants : un blocage de données peut conduire au mono-source tout en conservant le déploiement en ligne si autorisé ; un blocage d’hébergement peut conduire au local tout en conservant le multisource. Chaque écart doit être motivé et documenté. Le local reste un socle de reproductibilité dans tous les cas.

Si licences, compatibilité de labels, GPU, stockage ou délai bloquent : **source unique RSNA admissible**, sous-ensemble dimensionné, même discipline de splits, baseline et DenseNet121 dans la mesure des ressources ; comparaison interne honnête. Garder les trois classes uniquement si elles sont réellement disponibles et défendables. Si pas de test externe : afficher **« généralisation externe non évaluée »**, jamais « validée ». Une démo avec **vrai modèle**, données autorisées, tests, Docker et documentation reste prioritaire ; ne pas présenter un mock comme un moteur IA opérationnel.

**Seuil minimal d'honnêteté [PROP] :** si l'accès à toute source réelle autorisée échoue ou si aucun checkpoint fonctionnel ne peut être produit, ne pas qualifier la livraison de « MVP IA fonctionnel » ; livrer plutôt un prototype d'interface/test technique clairement étiqueté **incomplet**, avec blocages et travaux restant à faire.

### Hors périmètre P2

Détection/localisation supervisée, métriques IoU/mAP, multi-pathologie, OCR/rapports, génération de comptes rendus, connexion PACS/DICOMweb, comptes patients, monitoring clinique, calibration à visée diagnostique, validation clinique, commercialisation, déploiement de dispositifs médicaux. EfficientNet-B0, MLflow, DVC, Cornerstone3D et supervision avancée restent des bonus techniques, non nécessaires à la recette.

## 10. Critères d'acceptation globaux (« Definition of Done »)

| Code | Scénario de recette | Résultat exigé | Responsable pilote |
|---|---|---|---|
| AC01 | Ouvrir l'application locale documentée | Accueil, analyse, performances et informations accessibles | M3 |
| AC02 | Soumettre PNG/JPEG autorisé | Prévisualisation puis inférence réelle ; classe, scores et modèle identifiables | M2 + M3 |
| AC03 | Fournir faux fichier image, taille excessive, format non prévu | Rejet côté serveur, message explicite, aucune prédiction fictive | M3 |
| AC04 | Désactiver/retirer le checkpoint | Erreur de modèle indisponible et aucune réponse simulée | M2 + M3 |
| AC05 | Générer une Grad-CAM | Carte du même cas et modèle, superposition contrôlable, disclaimer visible | M2 + M3 |
| AC06 | Consulter les métriques | Résultats réels datés, source/split/configuration, absence de valeurs inventées | M2 |
| AC07 | Auditer labels/splits | Règles, exclusions, nombre d'exemples, contrôle de fuite et limites tracés | M1 + M2 |
| AC08 | Comparer modèles | Protocole et splits de comparaison cohérents, erreurs analysées | M2 |
| AC09 | Utiliser une image de démonstration | Source, droits et absence de données privées documentés | M1 + M3 |
| AC10 | Démarrer via procédure Docker | Démarrage local reproductible attesté sur machine précisée | M3 |
| AC11 | Lire « À propos » et avertissements | Pas de promesse clinique ; scores et Grad-CAM contextualisés | Tous |
| AC12 | Vérifier fin de livraison | Documentation, tests exécutés et non exécutés, bugs connus, version et demo accessibles | Tous |
| AC13 | (Conditionnel) tester sur source externe | Dataset réellement indépendant, protocole préfigé, mesures rapportées — sinon « non réalisé » | M1 + M2 |
| AC14 | (Objectif nominal conditionnel) ouvrir l’instance en ligne | HTTPS, accès et droits vérifiés, parcours P0 réel testé à distance ; sinon repli local motivé | M3 + tous |

**Critère d'acceptation quantitatif :** ne fixer aucun minimum d'accuracy/F1 comme preuve d'aptitude clinique. Définir à l'étape 4 des attentes de comparaison et des conditions de validité statistique ; rapporter nombres de cas par classe, métriques pertinentes et limites. **Cible latence** indicative du dossier : CPU chaud < 5 s, évaluée et non promise.

## 11. Équipe, responsabilités et risques de planning

| Membre | Périmètre principal | Livrables fonctionnels | Dépendances |
|---|---|---|---|
| M1 — Data | accès, licences, EDA, DICOM des sources si pertinent, Bronze/Silver/Gold, labels, splits | dataset et manifestes traçables, Dataset Card, état des droits | D04, données disponibles |
| M2 — IA / coordination légère | CNN, DenseNet121, fine-tuning, métriques, Grad-CAM, packaging du modèle | checkpoint autorisé, configuration et mesures réelles | contrats M1, GPU, mapping |
| M3 — Full Stack / déploiement | React, FastAPI, mock **temporaire**, validation entrées, intégration, Docker et tests | interface + API + procédure de lancement | contrat réponse IA, exemple autorisé |

Les trois membres participent à la définition des contrats, à la revue de sécurité et à la recette. **La coordination légère M2 reste une proposition du dossier V3, non une affectation obligatoire**. Tous les membres doivent comprendre le cycle complet ; la répartition du code reste spécialisée.

**Contrainte temps :** le dossier V3 et `00_roadmap.md` décrivent une livraison à J14 et indiquent que **la préparation compte dans les 14 jours si le délai commence dès le démarrage officiel**. **[OUVERT]** Date effective de début du décompte et niveau de préparation préalable à confirmer. Aucun plan ne peut garantir la réussite en l'absence des autorisations, ressources et temps disponibles. Ne pas commencer développement/installation tant que la préparation documentaire n'est pas validée.

## 12. Matrice risques et portes de décision

| Risque | Conséquence | Action de préparation | Repli / critère d'arrêt |
|---|---|---|---|
| R1 — accès/licences | données indisponibles ou inutilisables en démo | vérification officielle source par source (étape 3) | RSNA autorisé seul ; sinon livraison IA incomplète |
| R2 — labels incompatibles | classe artificielle/fausses conclusions | audit sémantique, cooccurrences et incertitude | tâche réduite **après modification D04 justifiée** |
| R3 — chevauchement sources/patients | fuite et test externe non valide | filiation collections, checksums, regroupement | retirer source externe non indépendante |
| R4 — GPU/stockage/temps | pas de modèles intégrés à J12 | capacité et sous-ensemble réaliste | modèle compact, réduire expériences ; documenter limites |
| R5 — droits de publication | risque de divulgation | liste d'artefacts et licences | démo locale, données synthétiques de test technique ou cas autorisés |
| R6 — interprétation médicale erronée | confiance injustifiée | disclaimers, libellés prudents, erreurs visibles | aucun affichage ambigu ou diagnostic |
| R7 — intégration tardive | frontend factice | contrats tôt, mock temporaire clairement étiqueté | réduire P1, intégrer un vrai checkpoint avant J12 |
| R8 — Grad-CAM trompeuse | fausse localisation | alignement, avertissement, exemples de limites | désactiver la carte non fiable et déclarer P0 non satisfait plutôt que simuler |
| R9 — hébergement distant | données exposées/performance non tenue | revue licences, HTTPS, mémoire/CPU | Docker local comme mode de recette |

**Gates de sécurité :** G1 accès/usage légal prouvés avant collecte ; G2 mapping et splits validés avant entraînement ; G3 protocole et modèle gelés avant test final ; G4 droit de diffusion et absence de données sensibles avant mise en ligne ; G5 P0 testés avant la présentation « MVP fonctionnel ».

## 13. Incohérences relevées et arbitrages validés

| Référence | Constat | Arbitrage motivé | Décision affectée |
|---|---|---|---|
| Dossier V3 p.3 vs brouillon F01 | DICOM P1 dans V3, P0 dans brouillon | PNG/JPEG P0 ; DICOM P1, pour réduire le risque de décodage | Précision fonctionnelle ; ne modifie pas D07 |
| Dossier V3 p.3 vs brouillon F02 | zoom P0, contraste/luminosité plutôt P1 dans V3 | zoom P0, réglages avancés P1 | Priorité P0/P1 |
| D04 et V3 p.5 | trois catégories et correspondances intersources non auditées | conserver la cible **provisoire** et interdire le mapping automatique des incertains | D04 ouvert |
| D03 et V3 pp.4–5 | multisource souhaité mais accès et compatibilité non démontrés | Plan A / Plan B, source indépendante réservée et jamais réutilisée | D03 ouvert |
| V3 pp.3 et 11 | cible CPU chaud < 5 s sans environnement mesuré | objectif indicatif, mesurer en recette ; ne pas contractualiser une garantie | NF08 |
| V3 p.9 et roadmap | jalons de réalisation dans 14 jours, phase préparation obligatoire | clarifier point de départ du compte à rebours | D02 ouvert à précision |
| Contrats V3 p.10 | mapping 0/1/2 et tenseur sont des propositions | conserver comme hypothèses jusqu'à audit et contrats | D04, futurs contrats |

**Procédure de changement :** tout changement substantiel à D01–D10 requiert un enregistrement daté dans `DECISIONS.md` : ID, motif, alternatives, impact sur contrats/planning, accord équipe. L’accord explicite de la porteuse du projet est enregistré ; ne pas présumer les accords individuels des autres membres.

## 14. Éléments à vérifier (sans installation ni développement)

| Point | Responsable proposé | Étape de vérification | Critère de clôture |
|---|---|---|---|
| Validation du périmètre P0/P1 et DICOM | Tous | **1** | accord de la porteuse consigné ; confirmation individuelle des autres membres non attestée |
| Statut exact des trois catégories et du protocole en cas d'incompatibilité | M1+M2 | **3** | audit des labels et décision D04 |
| Accès, licence, publication d'exemples et checkpoints | M1 | **3** | tableau des droits avec sources |
| Indépendance patient / source du jeu externe | M1+M2 | **3**, puis réalisation | protocole de déduplication + rapport |
| Disponibilité GPU/stockage/CPU | Tous | **10** | capacités constatées, tests non supposés |
| Début réel du délai J1–J14, disponibilité de chacun | Tous | **8** | calendrier, charge réaliste |
| Contrats modèle/API et statut DICOM | M2+M3 | **2**, **5** | schémas approuvés |
| Faisabilité du déploiement en ligne nominal (local en secours) | Tous | **2**, **3**, **10** | décision tenant compte des droits |
| Possibilité de revue par un professionnel de santé | Tous | avant livraison si possible | avis consultatif documenté, sans revendication clinique |

## 15. Traçabilité des décisions et progression

### 15.1 État D01–D10

- **D01, D02 :** prototype CXR, 14 jours, 3 membres — repris, non changés.
- **D03 :** RSNA principal ; CheXpert/VinDr candidats ; source indépendante — **dépend des vérifications**.
- **D04 :** trois classes — **cible provisoire**, nécessite audit.
- **D05 :** Bronze/Silver/Gold léger et manifestes — repris.
- **D06 :** CNN, DenseNet121, fine-tuning, Grad-CAM — repris.
- **D07 :** React/Vite/TypeScript/Tailwind, FastAPI, Docker — repris.
- **D08 :** DVC, MLflow, Cornerstone3D facultatifs — repris.
- **D09 :** M1 Data, M2 IA, M3 Full Stack, mocks transitoires — repris.
- **D10 :** restriction sur données privées/non autorisées et non-clinique — repris, précisé.

### 15.2 État de l'étape

- Étape 0 : structure documentaire préparée selon la déclaration de la porteuse du projet.
- Étape 1 : V1.1 validée explicitement le 27 novembre 2026 ; objectifs nominaux multisource et déploiement en ligne confirmés.
- Étapes 2–11 : non commencées dans cette session.
- Aucun téléchargement, installation, entraînement, test technique ni déploiement effectué.

### 15.3 Traçabilité

Les fichiers `DECISIONS.md` et `STATUS.md` actualisés accompagnent cette version. Le dépôt local reste la source de vérité ; les copies doivent y être enregistrées puis réimportées dans le projet ChatGPT. Les accords individuels M1/M2/M3 et la date de départ des 14 jours ne sont pas attestés.

## 16. Validation enregistrée

- [x] Positionnement recherche uniquement, utilisateurs et parcours.
- [x] Priorités P0/P1, PNG/JPEG P0, DICOM P1, zoom simple P0 et réglages avancés P1.
- [x] Trois classes provisoires, audit obligatoire avant entraînement.
- [x] Multisource et mise en ligne comme objectifs nominaux conditionnels ; mono-source et local comme secours indépendants.
- [x] Scénarios AC01–AC12 et AC13 conditionnel approuvés ; AC14 formalise la mise en ligne demandée.
- [ ] Confirmation individuelle des autres membres et calendrier effectif des 14 jours à consigner.

Validation explicite de la porteuse du projet : 27 novembre 2026. Cette validation est documentaire, non technique ou clinique.

## 17. Prochaine étape — prompt pour une nouvelle discussion

> Je valide l'étape 1 — Conception fonctionnelle V1.1 finale. Consulte PROJECT_INSTRUCTIONS.md, le dossier de conception V3, DECISIONS.md et STATUS.md actualisés, 00_roadmap.md et 01_conception_fonctionnelle.md validé. Réalise uniquement l'étape 2 — Architecture technique. Conserve le dataset multisource et le déploiement en ligne comme objectifs nominaux conditionnels ; mono-source et déploiement local en secours indépendants. Compare les architectures pertinentes, définis les flux Data → IA → FastAPI → React, les frontières de sécurité, les échanges et contrats provisoires, les erreurs, Docker local reproductible et les options de déploiement distant autorisé, la stratégie d'intégration avec mocks temporaires et les critères de recette. Identifie les dépendances bloquantes sans inventer de tests. Fournis docs/preparation/02_architecture_technique.md téléchargeable, les mises à jour proposées de DECISIONS.md et STATUS.md, les limites, les critères d'acceptation et le prompt de l'étape 3. N'installe rien, ne développe rien et attends ma validation avant l'étape 3.

## 18. Références consultées et périmètre de leur usage

**Sources internes (références de décision, non preuves d'exécution)** : dossier de conception V3 (notamment pp.2–5, 7–11, 13) ; `01_conception_fonctionnelle.md` initial ; `PROJECT_INSTRUCTIONS.md` ; `DECISIONS.md` ; `STATUS.md` ; `00_roadmap.md`.

**Sources externes officielles (documentation de solutions / prudence réglementaire, consultées le 27 novembre 2026)** :

1. OHIF — https://docs.ohif.org/ (viewer médical web et DICOMweb).
2. 3D Slicer — https://slicer.org/ (analyse et visualisation d'imagerie).
3. MONAI Label — https://project-monai.github.io/label.html (annotation assistée par IA).
4. Stanford AIMI / CheXpert — https://aimi.stanford.edu/datasets/chexpert-chest-x-rays (description du dataset) et https://stanfordmlgroup.github.io/competitions/chexpert/ (incertitude des annotations).
5. RSNA — https://www.rsna.org/artificial-intelligence/ai-image-challenge/rsna-pneumonia-detection-challenge-2018 (contexte du challenge ; accès/licences à auditer à l'étape 3).
6. FDA, *Clinical Decision Support Software* — https://www.fda.gov/regulatory-information/search-fda-guidance-documents/clinical-decision-support-software (source indicative illustrant que l'analyse de l'imagerie peut soulever des exigences réglementaires ; **ne constitue pas une analyse de droit marocain ni une classification réglementaire de PneumoVision AI**).

**Limites de cette étude :** ces sources n'établissent ni la disponibilité effective des datasets, ni l'autorisation de publier images ou poids, ni les performances comparées des logiciels. Ce sont des questions à traiter séparément et avec preuves.

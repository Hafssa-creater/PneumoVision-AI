# L06A — Admission et préparation du pipeline réel

Date : 5 décembre 2026. Statut : proposition à valider ; aucune admission opérationnelle.
Références : contrat Data V1.1 §§5, 6, 7, 8, 9 ; DECISIONS.md D03/D04, P3-1–6, T04-05.

## Bilan L05
Archive utilisateur : 50 entrées, CRC valide ; les 20 fichiers prévus sont présents. Réexécution locale de la suite de tests sur copie isolée : 34 réussis en 9,31 s. Exécution utilisateur : 34 réussis en 8,77 s. Aucun test sur images médicales exécuté dans cette session. Les fichiers .pyc sont exclus de la copie de travail.

## Décisions à ratifier
- DQ01 : seuil adulte 18 ans proposé ; intervalle 0–120 ans comme filtre de plausibilité proposé ; unité des âges RSNA numériques non prouvée. Conserver âge brut en zone privée, ne pas promouvoir les inconnus. Simulation précédente : 25 403 adultes potentiels, 1 276 mineurs potentiels, 5 hors intervalle.
- DQ02 : deux images RSNA de mêmes pixels rapportées ; comparer localement classes, Target, boîtes, provenance et groupe avant arbitrage ; quarantaine des deux si conflit ou ambiguïté. PatientId de challenge n'est pas une preuve suffisante de groupe patient ; vérifier provenance et méthode, ne pas utiliser l'unicité d'un ID comme preuve. Aucune exception train sans protocole approuvé et contrôles de chevauchement.
- DQ03 : proposition RSNA Normal -> no_annotated_abnormality ; Lung Opacity -> target_lung_opacity ; No Lung Opacity / Not Normal -> other_annotated_abnormalities. Ordre proposé 0,1,2 dans cet ordre, à ratifier par M1/M2. CheXpert : 182 correspondances simulées, non admises ; ChestDR : mapping en attente.
- DQ04 : A prioritaire si complément compatible et externe admissible ; B si RSNA seul + externe admissible ; C si RSNA seul et externe non admissible à temps. Si RSNA non admissible, arrêt expérimental. VinBigData : vérifier identité/version, partition officielle et indépendance ; ne pas utiliser pour développement. Plan C candidat de secours seulement.
- Recette : 224x224, float32 CHW et 3 canaux contractuels ; paramètres L01 synthétiques non ratifiés pour DICOM ; vérifier photométrie, rescale/VOI, padding, orientation, limites et géométrie, puis approbation commune avec M2.

## Preuves privées à consigner localement
Pour chaque source/release et membre/environnement : référence de licence, preuve administrative, vérification effective horodatée, référence de preuve, date de revue, échéance, politique par usage et conditions satisfaites. Les 14 usages et champs exacts sont définis au §5.1 du contrat. Ne pas transmettre les preuves privées, identifiants ou données au chat. Transmettre uniquement état agrégé et références non sensibles si autorisées. Déclaration utilisateur : droits confirmés pour quatre sources ; preuves non inspectées, pas de promotion automatique.

## Exécution
Depuis la racine : `python scripts/check_real_readiness.py`. Le script lit uniquement les trois YAML et détecte les dépendances disponibles. Un champ renseigné ne prouve pas son exactitude. Aucun registre d'accès généré, aucune activation du mode réel, aucune écriture de données.

## Critères de clôture L06
Preuves d'accès et droits par action vérifiés ; population et mapping ratifiés ; groupes patients et doublons auditables ; plan approuvé ; recette réelle commune validée ; lecteurs réels, schémas Parquet, contrôle d'accès et tests d'intégration implémentés. L06A ne clôture aucun de ces critères à lui seul.

## Registres
Proposition d'ajout à STATUS.md : L01–L05 validés techniquement, 34 tests réussis ; L06A diagnostic de préparation livré ; L06 réel ouvert. DECISIONS.md : conserver les 38 décisions, ajouter les arbitrages uniquement après ratification. Ne pas écraser les copies locales.

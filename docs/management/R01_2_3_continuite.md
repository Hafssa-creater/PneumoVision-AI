# PneumoVision AI — R01.2/R01.3, préparation du notebook Data Quality
Date : 2026-12-05. Chemin cible proposé : `docs/management/R01_2_3_continuite.md`.

## État
L'utilisatrice autorise le passage au deuxième notebook après EDA V1.3, sous réserves (âges sans unité, doublon rapporté, droits, compatibilité des labels, groupes patients, plan A/B/C). Les repères EDA sont 26 684 RSNA, 1 542 références CheXpert jointes (575 identifiants patients renseignés), 600 ChestDR. Aucun de ces effectifs ne prouve une admissibilité Gold.

## Livraison
`notebooks/02_data_quality.ipynb` V1.0 : reconstruction des jointures, audit en-têtes et géométrie, états des annotations, contrôles optionnels SHA-256 et pixels, nettoyage logique et simulations de mapping, agrégats facultatifs privés. Les fonctions sont des prototypes pédagogiques ; aucun module Python canonique, Bronze/Silver/Gold, config labels validée ou split produit. Aucun accès au test externe. ChestDR reste hors sources canoniques tant qu'un avenant n'est pas approuvé.

## Vérifications réalisées
Validation nbformat et syntaxe Python. Exécution du flux bloqué par droits et des assertions synthétiques ; essai synthétique sur CSV/PNG et doubles de lecteurs DICOM/Parquet, incluant 2 RSNA, 2 CheXpert, 600 ChestDR, sans données réelles. Lecteurs natifs pydicom/pyarrow absents du conteneur : non testés. Aucune exécution sur le PC utilisateur.

## Décisions et suite
38 décisions et trois contrats conservés ; seuil adulte 18 ans et scénario CheXpert strict sont des propositions non ratifiées. Âge RSNA DD reste inconnu sans preuve d'unité. Aucun mapping opérationnel ni plan A/B/C arrêté. Vérifier droits par action, preuves des anciens audits, groupement patient, provenance et indépendance, exclusions et mapping avec M2. Les hashes d'octets ne remplacent pas les rapprochements de pixels ou patients. Ne pas passer au builder opérationnel sans revue et approbation des gates contractuels.

## Proposition d'ajout à STATUS.md (après comparaison Git, sans écraser historique)
EDA V1.3 : validé sous réserves par passage autorisé au notebook suivant. R01.2/R01.3 : notebook complet préparé, tests synthétiques limités réussis ; exécution locale et revue scientifique à faire. DECISIONS.md inchangé. Aucun entraînement ni traitement de test externe. Prochaine action M1 : configurer droits et exécuter le notebook, communiquer seulement agrégats autorisés des sections 8–10 ; revue M2 avant validation du mapping.

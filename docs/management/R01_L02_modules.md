# R01 — L02, première extraction des fonctions Data

L01 : lecture YAML réussie localement, selon les sorties CMD transmises. L02 : quatre modules, tests ciblés sur tables et tableaux synthétiques exécutés dans le conteneur. Pas de lecture de données médicales, pas de production de manifeste.

Les fonctions reprennent les règles candidates du notebook 02 V2.0, avec les symboles de labels.yaml. Les droits déclarés ne remplacent pas le registre par usage. Les décisions DQ01–DQ04 restent ouvertes. Aucun changement de DECISIONS.md ; ajouter ce bilan à STATUS.md après validation locale.

Limites : ingestion en mémoire seulement ; adaptateurs CSV/DICOM/Parquet/ChestDR et registre d'accès effectif restent à intégrer avant le pipeline réel. Les fonctions pures ne sont pas un contrôle d'accès ; l'orchestrateur devra appeler les gates avant toute lecture réelle. Aucun mapping confirmé ni ordre médical numérique. Les tests exhaustifs sont prévus dans L05. Les fichiers ne sont pas une implémentation complète du contrat Bronze/Silver.

Prochaine action : tester les imports locaux puis préparer L03 sous réserve de validation du périmètre L02.

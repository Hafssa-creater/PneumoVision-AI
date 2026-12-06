# R01 — L05 : tests automatisés

## Objectif et périmètre
Sept fichiers de tests pour L01–L04, exclusivement sur fixtures synthétiques. Aucune donnée médicale lue, aucun entraînement.

## Validation
- Exécution avec PyTorch 2.10.0+cpu et pytest 9.0.2 : 34 tests réussis.
- Intégration dans une copie temporaire : préparation, gel, vérification, reproductibilité, détection de modification du manifeste.
- Validation locale Windows restante : `python -m pytest tests/data tests/integration/test_data_pipeline.py -q` avec PYTHONPATH pointant vers src.

## Limites et décisions
Aucun contrat ni décision scientifique modifié. Les tests portent sur les fonctions existantes, pas sur les lecteurs réels, la conformité Parquet, le registre d'accès, les ACL ou l'admission scientifique. Les effectifs synthétiques de L04 ne sont pas des résultats médicaux. Les droits déclarés doivent être documentés par usage. DQ01–DQ04 restent ouverts.

## Suivi
Après validation locale, consigner L05 dans STATUS.md sans écraser l'historique. Prochaine action : passage du pipeline synthétique au pipeline réel avec ratification des règles, ingestion des sources admises, contrôles contractuels et tests réels autorisés. Aucun Gold réel produit.

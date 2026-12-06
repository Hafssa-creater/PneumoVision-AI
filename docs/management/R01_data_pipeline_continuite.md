# R01 — Continuité : Dataset et DataLoader

Date : 5 décembre 2026. Prototype de recherche, non clinique.

## État et fichiers
- Notebook 06 : 12 cellules code exécutées sans erreur enregistrée dans `06_dataset_builder(1).ipynb` ; validation utilisateur conditionnelle au périmètre synthétique.
- Nouveau fichier `notebooks/07_data_pipeline.ipynb` : 20 cellules, dont 9 code ; autonome, fixtures uniquement. À intégrer localement.
- Aucun changement des 38 décisions ni des contrats Data V1.1 et IA V1.2. Aucun changement du dépôt local attesté.

## Tests exécutés
Structure nbformat et compilation des 9 cellules ; exécution séquentielle CPU PyTorch 2.10.0. 22 PNG artificiels : train 17, val 5 ; lots train [4,4,4,4,1], val [4,1]. Formes/dtypes CPU, sept métadonnées, finitude, couverture et absence de chevauchement des identifiants fictifs, déterminisme val, augmentation train et 7 rejets testés avec succès. Exécution Windows utilisateur non réalisée par l'assistant.

## Limites
Constructeur pédagogique en mémoire, pas le constructeur contractuel de production. Aucun accès médical, aucun Gold réel, aucun entraînement, aucune ACL réelle ni attestation authentifiée testée. Les 22 fixtures sont indépendantes de celles du notebook 06. Taille de batch 4, seed 42 et recette PNG héritée du notebook 06 : démonstration uniquement. DQ01–DQ04 restent ouverts ; admission réelle bloquée tant que les preuves requises manquent.

## Prochaine action
Exécuter et valider 07 localement. Finaliser les décisions d'admission, implémenter les modules/configurations/scripts contractuels, vérifier les droits et l'isolation effective, construire et geler les manifestes admissibles puis tester la livraison train/val à M2. Tests interne/externe réservés. Reprendre ce bilan dans STATUS.md sans écraser l'historique ; conserver DECISIONS.md inchangé jusqu'à ratification explicite des arbitrages. Ne pas committer de données privées.

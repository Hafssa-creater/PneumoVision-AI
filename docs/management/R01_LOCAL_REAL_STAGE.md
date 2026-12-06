# L07–L09 — construction réelle progressive

## État vérifié
Archive Code_Final : 181 entrées. Le constructeur existant impose trois admissions via read_configs et RSNA + CheXpert via enrich. Le nouvel utilitaire réutilise rsna_rows, reconcile, validate_silver, Rights et les schémas canoniques, sans modifier les anciens scripts. Cinq tests de garde-fous réussis dans l'environnement de revue ; pas de pydicom ni pyarrow ici. Pas de construction réelle exécutée, pas de test intégral ajouté, pas de Gold ni livraison L09 finale.

## Intégration
Copier scripts/build_local_rsna_stage.py, tests/data/test_local_rsna_stage.py et les deux documents dans les mêmes chemins du dépôt. Le profil local est une proposition limitée au staging, pas une autorisation de lancer le pipeline existant sans ses contrôles.

## Utilisation lorsque les preuves sont disponibles
Le registre `data/metadata/access_register.parquet` doit être compilé avec `l07_local_inputs.py registry` à partir des véritables fiches revues. Le brouillon documentaire actuel n'est pas ce registre. Préparer localement `local_rsna_review.json` en reprenant les champs de `admission.pending.json` (ne pas modifier le modèle). Garder uniquement les assets classes, targets, nih_mapping, nih_metadata, rsna_pixels. Renseigner `purpose=local_rsna_stage`, `status=approved` seulement après revue réelle ; `account`, `data_root`, `member_ref`, `environment_ref`, `mapping_version`, `silver_revision`, `rsna_rule_id=rsna_challenge_class_target_v1`, `rsna_numeric_age_unit=years` seulement si établie ; les huit références de revue énumérées dans REVIEWS du script ; empreintes SHA256 du registre, worklist et HMAC privé ; pour chaque asset, source, source_release, access_ref, license_ref, source_ref, acquired_at, et pour les annotations path, sha256, annotation_release. Aucun champ ne doit être rempli avec une preuve inventée. Le HMAC privé reste local. Les preuves et ce JSON restent hors Git et ne sont pas envoyés dans ChatGPT. Les droits acquisition, retention, local_research, derived_data, training et evaluation sont requis par cette implémentation conservatrice.

Commande après revue et acceptation de l'avenant :

```powershell
python scripts/build_local_rsna_stage.py --review "$Inputs\local_rsna_review.json"
```

Sorties privées `data/metadata/audits/l07/local_rsna_stage/<silver_revision>/` : bronze.parquet, silver.parquet, receipt.json (statut rsna_staged_not_frozen). Aucun écrasement. L'outil ne lit pas les pixels CheXpert ou VinBigData ; il consulte la worklist privée existante pour conserver sa vérification d'intégrité. Il ne permet pas l'entraînement.

## Blocages et prochaine action
Confirmer la revue RSNA/NIH locale (accès individuel, droit des fichiers NIH et RSNA, provenance, mapping, âge, groupes, doublons, stockage). CheXpert article 6 et distribution exacte : non résolus. VinBigData groupement patient et avenant externe : non résolus. Aucun choix de repli mono-source imposé. Après preuve RSNA, construire son Silver ; après admission CheXpert et externe, consolider et geler Plan A, tester loaders réels, documenter L08 et L09. Si le délai impose une réduction du périmètre, proposer un avenant distinct et explicite, sans inventer un test externe.

## Journal à consolider dans DECISIONS.md et STATUS.md
2026-12-06 : périmètre académique local accepté ; proposition de staging RSNA sans signature ni comptes distincts, sans changement du Plan A. 93 tests antérieurs rapportés réussis par lots ; pipeline synthétique 120 images exécuté localement ; 5 tests de garde-fous du complément réussis ici. Aucun test réel ni registre opérationnel confirmé. Ne pas déclarer L07–L09 clôturés. Aucun ancien fichier modifié par ce complément.

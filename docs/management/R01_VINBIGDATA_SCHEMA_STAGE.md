# R01 — Enrichissement du manifeste VinBigData V2

## Intégration et exécution

Extraire les cinq fichiers du lot aux chemins indiqués, sans remplacer le code existant. Depuis la racine, environnement virtuel actif et DATA_ROOT défini :

```powershell
python scripts/finalize_vinbigdata_manifest.py --confirm-vinbigdata-private-local
```

L'option confirme uniquement l'accès Kaggle autorisé et le périmètre privé local, non commercial, sans partage non autorisé. La commande réutilise le manifeste V2 d'empreinte `09983c62aa8875acb6c4e9b16ffa9291ff9ac91d78ec1d5c05303f4fa3e479ec`. Elle ne décode pas les pixels : elle vérifie les empreintes des originaux, la sélection, les annotations et les en-têtes, reconstruit la provenance, les labels bruts et les boîtes, contrôle les collisions exactes par rapport à la worklist et conserve les exclusions. Aucun traitement CheXpert ou RSNA.

Sorties sous `DATA_ROOT/metadata/audits/l07/vinbigdata_scientific_stage_v3/` : `bronze_stage.parquet`, `silver_stage.parquet`, `stage_access_register.parquet`, `local_review.json`, `receipt.json`. Attendus : 300 occurrences, 131 candidats scientifiques, classes 10/61/60, 0 admissible opérationnel. Ne pas publier les fichiers privés ; transmettre uniquement le bilan agrégé. Refus d'écrasement. Si erreur, ne pas supprimer ou modifier les sources.

Ce n'est pas un Silver canonique admis : la date d'acquisition n'est pas connue, et le chemin source et les gates externes ne sont pas encore adaptés à Gold. Le module `vinbig_profile_v2.py` réutilise l'algorithme V2 et la transformation déterministe existante ; il n'ouvre pas de fichier, ne délivre pas de droit et n'est pas branché au lecteur Gold. Le lecteur V1 reste intact.

## Tests et suivi

Dans le conteneur : 8 tests synthétiques du profil pixel réussis, syntaxe Python et import du script réussis. Aucun test de construction DICOM/Parquet réelle ici : pydicom, PyArrow et données absents. Les 98 tests précédemment rapportés sur le PC ne sont pas rejoués. Tests locaux facultatifs pour ce module : `python -m pytest tests/data/test_vinbig_profile_v2.py -q`.

Décision à reporter dans DECISIONS.md local : protocole V2 accepté par l'utilisatrice, 131 candidats externes, niveau image, projection individuelle inconnue, profil stocké V2, pas de modification du Plan A. À reporter dans STATUS.md local après exécution : fichiers réellement produits, résultats et réserves. Les documents de suivi disponibles dans l'archive ne sont pas nécessairement synchronisés ; ne pas les écraser.

Blocages de livraison L07–L09 : CheXpert (article 6 et portée des droits des distributions, pas de Silver), RSNA droits finaux/dates, consolidation et revue intersources, Gold, intégration du lecteur, contrôle réel de l'isolation et DataLoaders. Pas d'entraînement ni livraison complète déclarée. Si l'autorisation CheXpert ne peut être établie, le Plan A exact ne peut pas être terminé ; ne pas changer de périmètre sans accord explicite. Le frontend peut utiliser les contrats et fixtures autorisées mais aucune performance médicale réelle n'est démontrée.

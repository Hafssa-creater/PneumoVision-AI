# L07 — Ecriture des manifestes et lecture des vues autorisées

## Etat
59 tests précédemment réussis sur Windows. Nouveau lot : 63 réussis, 2 ignorés (PyArrow absent) dans l'environnement de préparation. Aucun test sur données réelles effectué pour ce lot.

## Fichiers
- `src/pneumovision/data/release_io.py` : contrôle de schéma, écriture exclusive de fixtures, SHA-256 et vérification.
- `src/pneumovision/data/real_dataset.py` : consommateur d'une projection train/val attestée (Data V1.1 §8.2.1), chargement CPU, batchs et métadonnées. Pas de lecteur global Gold ou de test.
- `tests/data/test_release_io.py` : six tests supplémentaires, dont un conditionné par PyArrow.

## Limites et acceptation
Le writer ne produit pas de Silver/Gold réel. Les lignes de worklist ne comportent pas toutes les informations Bronze/Silver : version exacte, dates, source_ref, access_ref, licence, usages, provenance des annotations, et chemins individuels CheXpert. Ne pas les fabriquer. Le lecteur réel exige une autorité externe authentifiée (fonction authorize non fournie), une vue projetée exacte et attestée, des configurations approuvées et hashées, des originaux vérifiés et des ACL effectives. Un callback retournant True sans contrôle indépendant ne constitue pas une autorisation. Le profil de recette SUPPORTED_RECIPE est proposé, non ratifié. CheXpert nécessite une matérialisation licite des octets PNG/JPEG en fichiers individuels; aucun fichier n'est matérialisé ici. Aucun décodeur réel ni roundtrip Parquet de bout en bout n'a été exécuté dans ce lot. L'isolation est une propriété de l'environnement et non du filtre Python.

## Action groupée locale indispensable
Compléter `docs/management/R01_L07_validation_groupée.md` (déjà livré) avec les preuves privées et les revues des responsables. Choisir un seul plan conforme : A multisource + externe admissible avec avenant VinBigData si nécessaire; B RSNA + externe admissible; C RSNA, externe différé. Multisource sans externe exige un avenant. Si droits RSNA non établis, arrêt expérimental. Ne pas partager les preuves, données, worklists ou clé.

## Mise à jour proposée des registres locaux
DECISIONS.md : conserver les 38 décisions; consigner la préférence multisource conditionnelle et la livraison unique sans déclarer les admissions ratifiées.
STATUS.md : 25 544 candidats, preview 17 882 / 3 831 / 3 831, 59 tests Windows avant lot; nouveau lot 63 réussis / 2 ignorés dans environnement de préparation. Writer fixtures et consommateur conditionnel ajoutés; Silver/Gold réels, gel, autorité et intégration L08/L09 ouverts. Aucune activation réelle ni entraînement. Ne pas écraser l'historique.

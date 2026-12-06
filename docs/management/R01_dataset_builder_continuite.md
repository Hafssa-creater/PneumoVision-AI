# R01 — Dataset Builder : bilan de continuité

Date : 5 décembre 2026. Notebook 3/4, V1.0.

## État et décisions
- Notebook 01 validé sous réserves selon l'historique de la discussion.
- Notebook 02 V2.0 : clôture technique sous réserves acceptée par l'utilisatrice ; inspection du fichier `02_data_quality(6).ipynb` : 74 cellules de code avec compteur d'exécution, aucune sortie d'erreur. Les labels restent non opérationnels.
- Les 38 décisions et contrats Data V1.1 / Model V1.2 restent inchangés. Ratios 70/15/15, letterbox 224, normalisation ImageNet, luminosité ±5 % : paramètres de démonstration, non approuvés pour les données réelles.

## Fichiers
- Nouveau : `notebooks/06_dataset_builder.ipynb` (25 cellules, dont 12 code).
- Ce bilan : chemin proposé `docs/management/R01_dataset_builder_continuite.md`.
- Aucun changement effectué sur le dépôt Git de l'équipe, DECISIONS.md ou STATUS.md. Ajouter ce bilan au journal STATUS local après validation, sans écraser l'historique.

## Tests réellement exécutés
Structure nbformat validée ; les 12 cellules Python compilées et exécutées séquentiellement dans un même espace Python 3.13.5 / PyTorch 2.10.0 CPU. 120 PNG artificiels en mémoire, 6 exclusions, 114 occurrences utilisables fictives, 79 train, 17 val, 18 test interne fictif. Assertions : aucune fuite connue selon les clés du jeu fictif, reproductibilité sur ordre permuté, présence des trois classes fictives dans chaque split, forme/dtype/valeurs finies, égalité des transformations d'évaluation sur une même fixture, augmentation train et rejets attendus. Aucune sortie ancienne conservée dans le notebook livré.

## Blocages et limites
Aucun vrai manifeste Bronze/Silver/Gold, Parquet, décodeur DICOM, test de permission système, attestation, audit d'indépendance externe ou entraînement exécuté. PyArrow absent dans l'environnement de vérification. Les tables en mémoire sont des projections pédagogiques et ne satisfont pas le schéma complet Data V1.1. Aucun accès aux données réelles. Avant réalisation opérationnelle : droits par usage, âge, groupes et doublons, mapping exclusif, admission ChestDR si souhaitée, plan A/B/C, ratios/recette, export contractuel et isolation effective. Ne pas entraîner sur les fixtures.

## Critères d'acceptation et prochaine action
Exécuter Run All localement ; vérifier les 12 cellules sans erreur, 120 occurrences fictives et 6 exclusions, 114 admises fictives, 79/17/18, contrôles anti-fuite, forme float32 [3,224,224], augmentation uniquement train, tests de rejet. Accepter uniquement la démonstration pédagogique si ces critères sont remplis. Puis préparer `07_data_pipeline.ipynb` en mode fixture si les gates réelles restent ouvertes. La réalisation du Data Engineering n'est pas clôturée.

Prompt suivant : « Je valide 06_dataset_builder.ipynb sur fixtures sous réserves. Prépare 07_data_pipeline.ipynb, code clair et cellules nécessaires, conformément aux contrats Data/Model ; aucune promotion réelle avant levée des gates. »

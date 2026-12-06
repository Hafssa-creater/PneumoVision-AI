# R01 — L03 : splitting, preprocessing, Dataset

Objectif : extraction des fonctions des notebooks 3–4, sur fixtures exclusivement.
L01 et L02 validés techniquement d'après sorties PowerShell communiquées.
Références : Data V1.1 §8–9, DECISIONS.md (A02-05, P3-2, P3-6, T04-03–05), configurations L01 et modules L02, notebooks 06 et 07.

Fichiers ajoutés : `src/pneumovision/data/split.py`, `src/pneumovision/data/dataset.py`, `src/pneumovision/inference/__init__.py`, `src/pneumovision/inference/preprocessing.py`.

Recette de démonstration : L01 fait autorité pour ce lot (min-max par image, interpolation bilinéaire PyTorch avec antialias, luminosité 0.9–1.1) au lieu de /255, Pillow et 0.95–1.05 des notebooks. Cette divergence est explicitée, aucune recette réelle ratifiée. Ratios 70/15/15 candidats ; partitionnement glouton par composantes connexes, non optimal garanti. Entrées en mémoire, PNG gris synthétique borné, workers=0, pas de suppression du dernier batch. Aucun DICOM réel, manifeste Parquet, attestation, contrôle d'accès système ni release réelle. Le code ne prouve pas la nature synthétique des octets fournis : utiliser exclusivement des fixtures générées.

Tests exécutés sur CPU, PyTorch 2.10.0 : 120 PNG générés, 84/18/18, reproductibilité après mélange, dimensions et types, sept clés, dernier batch de 2, équivalence validation/inférence, augmentation train, rejet mode réel, vue contenant test, index négatif et fuite patient. Tests locaux Windows non encore exécutés. Aucun entraînement. Aucun changement aux 38 décisions ni aux contrats. Droits déclarés par la porteuse, preuves par usage non examinées. DQ01–04 restent ouverts. Prochaine action : validation locale puis L04 (orchestration et gel de démonstration) ; compléter intégration réelle après admission et audit. Ajouter le présent bilan à STATUS local après revue ; ne pas écraser le registre canonique.

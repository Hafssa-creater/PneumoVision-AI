# R01 — Continuité Medical Data Engineering (proposition, 05/12/2026)
Chemin proposé : `docs/management/R01_data_continuity.md`. Ne remplace pas STATUS ni DECISIONS.

## Référence
Archive cafd394 : CRC vérifié, 15 guides présents, aucun notebook dans cette archive. État local actuel non inspecté. Data V1.1, IA/API V1.2, 38 décisions conservées. R00.2 reste acquisition. Résultats rapportés : RSNA 26684 DICOM décodés, 9555 boîtes valides, un doublon exact, âges à résoudre ; CheXpert 1542 images, 575 patients, 880 candidates simulées non validées ; ChestDR 384/600 ; VinBigData 116/300 réservé ; Kermany extension séparée. Droits par usage non attestés ici. Plans A/B/C selon DECISIONS, pas selon formulation divergente du programme 08. Sources nouvelles soumises à approbation, pas de mapping définitif.

## Organisation proposée (à valider)
- 01_data_eda.ipynb : inventaire et exploration développement autorisé, statistiques, preuves antérieures.
- 02_data_quality.ipynb : contrôle, nettoyage logique, mapping, Silver.
- 06_dataset_builder.ipynb : construction et splits candidats, recette, augmentation train seule, gel Gold après validation.
- 07_data_pipeline.ipynb : Dataset/DataLoader, tests, livraison.
Les deux derniers noms sont des extensions proposées ; 03–05 restent réservés IA. Modules canoniques ingest.py, validate.py, harmonize.py, split.py, dataset.py sous src/pneumovision/data ; preprocessing.py sous inference en co-revue M2. Scripts prepare_data.py, freeze_splits.py. Aucun pixel dans Parquet. Aucun original écrasé. Tests réservés hors développement avec contrôle d'accès effectif.

## Session 01.1
Créer seulement la première section du notebook EDA : objectif, imports, racine, chemins publics, état du kernel. Aucun accès aux images. Critères : racine correcte, imports réussis, versions affichées, aucune écriture de données. Notebook fourni non exécuté sur poste utilisateur. Pas de nouveau choix scientifique ni de modification des registres canoniques.

## Suite et livraison
M1 remet à M2 code, configs approuvées, vue train/val autorisée et attestation Data §8.2.1, tests, documentation et procédure de reproduction. M3 reçoit uniquement code/contrats utiles, agrégats et exemples autorisés, jamais manifestes privés. Nettoyer les sorties notebook avant commit. Ajouter le bilan à STATUS après preuve locale et comparaison Git ; DECISIONS inchangé sauf approbation d'un avenant. Prochaine action : valider organisation et exécuter section 01.1, puis transmettre sorties non sensibles.

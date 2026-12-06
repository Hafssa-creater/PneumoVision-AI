# PneumoVision AI — Bilan consolidé Data Engineering

Date : 6 décembre 2026. Destination proposée : `docs/management/R01_BILAN_CONSOLIDE_L07_L09_2026-12-06.md`.

## 1. Périmètre et décisions utilisateur

- Plan A intégral maintenu : RSNA + CheXpert en développement ; VinBigData réservé à l'évaluation externe.
- Prototype académique local, temporaire, non commercial, non clinique, sans déploiement, transfert cloud ni redistribution non autorisée.
- Pas d'entraînement provisoire mono-source. La préparation du code et les tests synthétiques ne constituent pas un entraînement médical.
- Population de développement : adultes, AP/PA, patients groupés ; mapping radiologique à trois classes. Splitting cible 70/15/15, seed 42, tolérance de deux points absolus.
- Exception externe validée par l'utilisatrice : VinBigData V2, 131 candidats adultes, projection individuelle inconnue (PA documentée au niveau de la source), évaluation au niveau image, indépendance patient non vérifiable. Pas de revendication de validation au niveau patient.
- Interprétation interne de l'usage académique CheXpert acceptée par l'utilisatrice ; ne vaut pas autorisation supplémentaire du fournisseur, ni avis de l'encadrant réellement reçu.

## 2. Résultats attestés par les sorties locales communiquées

| Source | Inventaire | Candidats scientifiques | Exclusions | Classe 0 | Classe 1 | Classe 2 |
|---|---:|---:|---:|---:|---:|---:|
| RSNA | 26 684 | 25 362 | 1 322 | 8 369 | 5 615 | 11 378 |
| CheXpert | 1 803 | 182 | 1 621 | 136 | 33 | 13 |
| VinBigData (externe) | 300 | 131 | 169 | 10 | 61 | 60 |
| Total potentiel | 28 787 | 25 675 | 3 112 | 8 515 | 5 709 | 11 451 |

Développement potentiel : 25 544 images (classes 0/1/2 : 8 505 / 5 648 / 11 391). Externe potentiel : 131 images, dont seulement 10 de classe 0. Groupes patients admissibles par source : RSNA 10 909, CheXpert 151 ; ne pas les présenter comme un décompte intersources vérifié. VinBigData : 300/300 pixels décodés dans V2. Les classes sont des catégories radiologiques annotées, pas des diagnostics médicaux.

**Statut effectif :** 0 image admise pour l'entraînement ; 0 image admise pour l'évaluation externe. Pas de Gold définitif, pas d'entraînement, pas de métriques médicales. Les effectifs peuvent diminuer après admission et déduplication finale.

## 3. Manifestes privés de référence

Chemins relatifs à `DATA_ROOT`, à conserver uniquement localement. Les empreintes ci-dessous proviennent des sorties terminal communiquées ; elles n'ont pas été recalculées ici sur les données privées.

| Source | Manifeste scientifique de référence | SHA-256 rapporté |
|---|---|---|
| RSNA | `metadata/audits/l07/local_rsna_candidate/rsna-scientific-v1/silver_scientific.parquet` | `3568a38bb56f79f16cb107a8e49d76f7c1358c7faadf45a990dd6e1907f92772` |
| CheXpert | `metadata/audits/l07/chexpert_scientific_candidate_v1/silver_scientific_candidate.parquet` | `cd6a2ef5e3aef6cb3bd63e375bbf0d237b7577da11bb20762a09aaf94d7c3d6a` |
| VinBigData | `metadata/audits/l07/vinbigdata_scientific_stage_v3/silver_stage.parquet` | `131d77d09908eee635d3192affdc4ff6fdceeb4ea408911f50ab7faffc9f160d` |

Les chemins sont ceux des scripts effectivement inspectés. CheXpert : les images restent dans les shards originaux ; le schéma candidat n'est pas le Silver canonique. Les champs opérationnels et les exclusions de droits doivent rester intacts tant que les gates ne sont pas satisfaites. VinBigData : le schéma intermédiaire n'est pas une release externe.

## 4. Derniers critères obligatoires — pas de nouvel audit répétitif

1. **Admission des sources** : confirmer les droits actuels applicables à l'entraînement et à l'évaluation, y compris les transformations nécessaires et les dépendances NIH / CheXpert Plus ; établir les preuves et les dates réelles de provenance. La clause 6 Stanford reste ambiguë : usage local et recherche autorisés ne constituent pas à eux seuls une preuve que toutes les transformations et les dérivés sont permis. Les exemples publics du fournisseur confortent l'interprétation de recherche, sans créer de droits supplémentaires.
2. **Consolidation / Gold** : réutiliser les manifestes existants ; mettre au schéma canonique CheXpert, harmoniser les versions de mapping, appliquer l'exception externe approuvée avec une intégration réelle du lecteur V2, vérifier les collisions intersources (identités, pixels, représentations normalisées lorsque permis), préserver les exclusions et la séparation des tests. Appliquer l'algorithme de splitting groupé existant une fois sur la population admise. Vérifier l'absence de fuites ; aucun accès au test pendant la sélection du modèle. Une séparation logique ne prouve pas une isolation effective.
3. **L08/L09** : valider les DataLoaders réels et leurs interfaces, relancer la suite de tests d'intégration, vérifier le gel et la reproductibilité, mettre à jour les contrats et registres, fournir la documentation de reprise. Le code et les exemples synthétiques peuvent être remis séparément aux collègues ; pas de données, labels individuels, identifiants privés, secrets ni poids non autorisés sur GitHub. Chaque membre accédant aux sources doit avoir les droits correspondants. Le frontend ne doit pas dépendre des manifestes privés.

## 5. Tests et limites

- 83 tests puis 10 tests externes réussis localement, puis 5 tests du constructeur RSNA local (98 réussites rapportées par lots, pas un décompte de suite finale unique).
- Exécution synthétique de bout en bout réussie sur 120 images artificielles (84 train, 18 val, 18 test interne ; 21 et 5 batches train/val ; forme du premier batch [4,3,224,224]).
- Exécutions locales réelles des stages RSNA, CheXpert et VinBigData rapportées avec succès. L'éligibilité scientifique est distincte des droits opérationnels.
- Pas d'exécution médicale réelle dans l'environnement assistant. Les résultats cités viennent des sorties locales de l'utilisatrice. Le dernier test intégral du dépôt après les ajouts n'a pas été exécuté.
- Risques restants : droits CheXpert (Hugging Face + Redivis), droits opérationnels RSNA/NIH et VinBigData à formaliser, provenance/dates, déduplication intersources finale, intégration et isolation. Le Plan A ne doit pas être déclaré complet avant résolution.

## 6. Entrées à ajouter aux registres (sans écraser l'historique)

### DECISIONS.md — entrée proposée

2026-12-06 — Périmètre local académique simplifié validé ; Plan A intégral maintenu ; pas de repli RSNA seul ni de déploiement ; exception externe VinBigData V2 au niveau image avec limites ; mapping et critères scientifiques de population validés. Interprétation académique CheXpert acceptée en interne sans confirmation supplémentaire du fournisseur. Aucune promotion automatique des droits, aucun changement implicite des gates Gold. Les avenants locaux doivent être intégrés et les contradictions des contrats traitées avant release opérationnelle.

### STATUS.md — entrée proposée

2026-12-06 — L07 scientifique : trois stages candidats construits, 25 544 candidats développement et 131 candidats externe ; L07 opérationnel non terminé, Gold non généré, L08 synthétique réussi mais validation réelle non réalisée, L09 final non réalisé. Prochaine action : admission documentée des trois sources, puis construction et validation Gold dans un lot unique. Aucun entraînement ou résultat clinique. Les versions locales des registres n'ont pas été modifiées par ce document ; les ajouts doivent être intégrés sans écraser l'historique.

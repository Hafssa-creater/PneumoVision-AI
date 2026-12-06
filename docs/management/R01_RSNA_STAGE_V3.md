# R01 — Staging réel RSNA simplifié

**Objectif :** construire sur le PC les manifestes réels Bronze et Silver intermédiaires, sans les assimiler à Gold ou à un dataset d'entraînement. Plan A conservé.

## Installation du complément

Depuis l'archive Code_Final et les trois modules transmis par PowerShell, les versions originales ont été comparées (contenu normalisé identique). Remplacer uniquement `src/pneumovision/data/plan_a_builder.py`, `plan_a_enrich.py`, `manifest_schema.py` par les versions incluses. Ajouter `scripts/build_local_rsna_stage_v3.py`, `tests/data/test_local_rsna_stage_v3.py`, `docs/contracts/AV_DATA_LOCAL_STAGE_03.md` et ce guide. Aucune suppression. Les anciennes interfaces gardent leur comportement par défaut ; les schémas canoniques ne changent pas.

Depuis le dépôt, environnement virtuel actif, DATA_ROOT existant :

```powershell
python scripts/build_local_rsna_stage_v3.py --confirm-private-local
```

Le drapeau confirme que les données RSNA/NIH acquises légalement sont utilisées en local privé, non synchronisé, sans réidentification ni partage, que les conditions des sources s'appliquent toujours et que l'avenant de staging est accepté. Ne pas l'utiliser si ce n'est pas vrai. `--acquired-at` permet de préciser le véritable timestamp UTC d'acquisition du lot d'images si connu ; ne rien inventer. Les dates inconnues sont null dans le profil de staging. La commande utilise les empreintes vérifiées dans `local_rsna_review.pending.json`. Elle n'approuve pas ce fichier, ne touche pas le registre canonique ni les originaux. Elle n'ouvre pas les images CheXpert et VinBigData.

## Sorties

Dossier privé `data/metadata/audits/l07/local_rsna_candidate/rsna-candidate-v3/` :

- `bronze.parquet` : inventaire réel des occurrences, avec provenance, chemin privé, taille, hash.
- `silver.parquet` : lignes réconciliées avec la worklist, métadonnées et annotations réelles, contrôle de pixels, groupes NIH pseudonymisés, exclusions, symboles candidats ; aucun label numérique opérationnel.
- `stage_access_register.parquet` : droits limités à cette préparation locale. Pas le registre canonique.
- `local_review.json` : revue locale et provenance, références réelles créées lors de la réussite du lot.
- `receipt.json` : résultats agrégés et empreintes des sorties.

Seul le bilan terminal agrégé est à transmettre. Ne pas transmettre les Parquet, la revue privée, les données, la worklist ou la clé HMAC. Le constructeur affiche une progression tous les 2 000 objets et ne publie le dossier final qu'après réussite. Aucune sortie existante n'est écrasée ; une nouvelle révision n'est utile que si une reconstruction justifiée est nécessaire.

## Critères d'acceptation et état des preuves

La worklist contient 26 684 occurrences RSNA et 25 362 candidats rapportés auparavant ; le nouveau total admissible techniquement peut différer, notamment après contrôle des géométries. Les valeurs de `counts` et `candidate_classes` du résultat réel priment. `training_eligible=0`, `training_ready=false`, `real_data_admitted=false`, `external_evaluation=false` sont intentionnels. Le pipeline réutilise les fonctions existantes sans confondre validation technique et scientifique. Les données sources ne sont pas copiées. Il vérifie les empreintes en plusieurs passages, ce qui prend du temps sur les DICOM réels ; aucune durée promise. Le stockage total reste à mesurer si nécessaire.

Tests : suite locale de revue exécutée sur archive complétée, 105 réussis et 5 ignorés faute de pyarrow/pydicom. Six tests nouveaux : cinq réussis, un ignoré ici. Aucun traitement de vraies images effectué dans l'environnement de revue ; exécution Windows et Parquet réels non encore validés. Les tests des anciens lots rapportés par l'utilisatrice restent acquis, sans additionner des exécutions qui se recouvrent.

## Journal à intégrer sans écraser les registres existants

DECISIONS : 2026-12-06 — périmètre académique local confirmé, AV-DATA-LOCAL-STAGE-02 validé par l'utilisatrice ; AV-DATA-LOCAL-STAGE-03 additif, préparation RSNA candidate sans permission d'entraînement, schémas de staging distincts. Plan A inchangé. Choix techniques de staging sous délégation ; D04 et autres réserves scientifiques restent ouvertes.

STATUS : 2026-12-06 — 4 dépendances, worklist et clé HMAC contrôlées sur le PC selon sortie terminal ; 5 tests du précédent constructeur réussis sur le PC ; pipeline synthétique de 120 images vérifié. Correction v3 préparée et testée sur fixtures ; construction réelle v3 non exécutée ici. Après succès, consigner les effectifs et hash du reçu local ; L07–L09 réels non clôturés tant que Gold et loaders réels ne sont pas validés. Aucun entraînement, aucun test externe. Ne pas écraser les versions Git locales des deux registres.

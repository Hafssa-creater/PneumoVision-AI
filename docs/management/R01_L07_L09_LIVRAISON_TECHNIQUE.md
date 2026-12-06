# R01 — L07–L09 : livraison technique conditionnelle

Date : 6 décembre 2026. Destination : `docs/management/R01_L07_L09_LIVRAISON_TECHNIQUE.md`.

## État vérifié par les sorties terminal communiquées
- Installation du complément : 0 fichier à copier, 12 fichiers déjà conformes au manifeste ; test exit code 0.
- Suite ciblée : 39 tests réussis en 2,30 s, aucun ignoré dans cette exécution locale. Suite précédente : 118 tests réussis en 23,64 s, avant ce complément. Ces nombres ne sont pas additionnés, les suites peuvent se recouvrir. Suite complète après complément non attestée.
- Arborescence : présence des modules external_protocol.py, normalized_review.py, pixel_readers.py, plan_a_builder.py, plan_a_external.py, plan_a_release.py, real_dataset.py, du script promote_vinbigdata_v2.py et du test test_plan_a_completion_v2.py. Le statut Git montre des fichiers non suivis ; aucun commit/push de cette livraison n'est attesté.
- Pas de données réelles admises, pas de Gold écrit, pas d'entraînement ni d'évaluation externe. Les quatre indicateurs correspondants restent false.

## Population candidate (non gelée)
RSNA : 25 362 ; CheXpert : 182 ; VinBigData : 131 (10/61/60 par classe). Développement 25 544 ; simulation train/val/test interne 17 882/3 831/3 831. Aucun chevauchement détecté par les contrôles antérieurs de hash fichier, hash pixel brut, identifiant et cluster connu. Le contrôle normalisé réel n'est pas exécuté ; l'indépendance patient intersources n'est pas démontrée.

## Handoff M2/M3 : code et contrat, pas de données patient
- M2 : utiliser le profil artificiel `academic_local_synthetic_v1` (`python scripts/l07_l09_local.py`, depuis le dépôt et son venv) pour apprendre et tester les architectures CNN/DenseNet, les formes de tenseurs et la boucle d'entraînement logicielle. Aucune métrique médicale. L'interface synthétique `build_loaders(release, batch_size=4)` fournit train/val ; batch `(X, y, metadata)` avec X `[B,3,224,224]` float32 CPU et y `[B]` int64. B est au plus 4 dans la configuration validée. Le lecteur réel reste soumis à l'admission et aux accès autorisés.
- M3 : utiliser `docs/contracts/api_contract.md` et `model_contract.md`, avec des fixtures artificielles et des prédictions simulées explicitement identifiées ; aucun service clinique, aucun exemple patient.
- Partager exclusivement code et documentation examinés, via le dépôt privé ; aucun manifest médical, annotation source, image, archive de données, jeton, clé ou poids non autorisé. Ne pas utiliser `git add .`. Vérifier la liste et le contenu indexés avant commit et push. Les scripts d'installation temporaires à la racine ne sont pas nécessaires à la livraison du code intégré.

## Conditions de clôture réelle
Maintien du Plan A. Accord Stanford supplémentaire supposé pour la conception uniquement, non reçu. Compléter le registre des droits et preuves réelles pour chaque source et dépendance, puis admission et matérialisation autorisées, contrôle normalisé et revue des similitudes, gel Gold/isolation, DataLoaders réels train/val. Test externe seulement après gel du modèle. En cas de refus Stanford, retirer CheXpert et produire une nouvelle version sans cette source ; invalider les artefacts dépendants, respecter les obligations de suppression. Aucun résultat de généralisation n'est revendiqué.

## Entrées à ajouter localement aux registres (sans remplacer l'historique)
**DECISIONS.md** : Plan A maintenu, hypothèse d'accord Stanford utilisée uniquement pour le développement technique ; protocole externe V2 validé au niveau image, PA au niveau source seulement, indépendance patient non démontrée. Comparaison normalisée exacte implémentée, ne couvrant pas toutes les quasi-copies. Pas de promotion réelle par hypothèse.

**STATUS.md** : 6 décembre 2026 : complément L07–L09 installé (12 fichiers déjà conformes), 39 tests ciblés réussis ; 118 tests précédents conservés sans addition. Livraison de code conditionnelle disponible pour M2/M3 sur fixtures. Commit/push non attestés. L07 Gold réel, L08 DataLoaders médicaux, L09 livraison des données restent ouverts. Prochaine action : sécuriser et versionner le code, transmettre le contrat et le profil artificiel aux collègues, compléter les droits et l'admission en parallèle. Aucun fichier local du PC n'a été modifié par la création de ce document.

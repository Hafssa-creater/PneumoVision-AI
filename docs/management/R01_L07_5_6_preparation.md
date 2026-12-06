# L07.5–L07.6 — Préparation des manifestes et du preprocessing

Statut : implémentation partielle non opérationnelle. Contrat Data V1.1 §§3–9. Aucun changement canonique approuvé. Livraison unique après L08–L09.

## Résultats acquis sur le PC de M1
55 tests réussis (9,26 s). Simulation privée : 25 362 RSNA + 182 CheXpert, 11 060 composantes, 17 882 / 3 831 / 3 831. Aucun doublon exact intersource détecté ; limite pour transformations et recompressions. 1 803 occurrences RGB à canaux égaux. La table v2 reste privée, non admise, sans labels numériques opérationnels. Ne pas envoyer table, clé, chemins individuels ni preuves privées.

## Nouveaux fichiers
- `src/pneumovision/data/manifest_schema.py` : types Arrow et ordre des champs Bronze, Silver, Gold et registre des droits ; ne crée pas de fichier Parquet réel. Ce module définit les types, pas l'intégralité des validations sémantiques.
- `src/pneumovision/inference/candidate_transform.py` : fonction pure sur tableaux de pixels entiers, profil gris/RGB à canaux identiques, min-max, bilinéaire antialias, letterbox zéro, ImageNet, facteur luminosité train uniquement (générateur explicite). Retour tenseur CPU float32 et géométrie ; aucune lecture de fichier, pas de recette réelle approuvée, pas de test externe. La limite 4096 est provisoire. Pas de gestion des transformations DICOM supplémentaires, orientation ou profils web hors périmètre.
- `tests/data/test_l07_final_candidate.py` : trois tests de transformation et un test Arrow. Exécution ici : 58 pass, 1 skip (PyArrow absent), 7,56 s. Les anciens 55 tests sont conservés. Exécuter localement `python -m pytest tests/data tests/integration/test_data_pipeline.py -q` avec PYTHONPATH=src.

## Pourquoi le gel reste bloqué
Le manifeste Bronze exige provenance/release, taille réelle, date d'acquisition, format, licence, politique par usage et référence de revue. Silver exige en plus les champs DICOM, labels originaux et provenance, confiance du groupe, statut QC, mapping et motifs contractuels. La worklist n'a pas ces champs tous établis. CheXpert stocke les images dans des conteneurs Parquet : le contrat prévoit un chemin privé vers un objet image et son hash/taille, pas un chemin de shard et un hash d'image embarquée. Matérialisation licite des objets nécessaires ou avenant requis ; vérifier rétention et budget. Il ne faut pas inventer les dates/versions, transformer les symboles en labels confirmés, ni promouvoir la simulation au rang de release.

## Revue unique à réaliser avant L07 réel
Remplir la fiche `R01_L07_validation_groupée.md` localement. Répondre uniquement avec états agrégés et références non sensibles si partage autorisé. Les références ne remplacent pas les preuves. Si une source n'est pas admissible, l'écarter avant la livraison. Aucun entraînement avant gel, attestation train/val, ACL et vérification des droits courants.

## Étapes techniques après revue
1. Construire registre d'accès append-only et Bronze depuis les preuves locales et les objets effectivement acquis. Vérifier hashes et tailles ; aucun dérivé non autorisé.
2. Construire Silver depuis les sources et audits, avec provenance des annotations, règles de mapping, exclusions triées, et révision immuable. Contrôler les champs et relations, pas seulement les types Arrow.
3. Réappliquer les contraintes de groupes/filiations et déduplication sur le périmètre admis ; figer une seule allocation et le protocole. Gold interne/externe selon contrat et plan, avec release.json et checksums. Aucun externe pour C. Pas d'usage des résultats des tests pour sélection.
4. M1/évaluateur produisent la vue train/val attestée. M3 vérifie les ACL réelles (pas simplement gitignore) et les originaux/annotations/caches/test non accessibles au compte M2. M2 vérifie intégrité et droits avant chargement. Dataset réel et DataLoader restent à implémenter et tester sur cette vue autorisée ; ne pas réutiliser FixtureDataset comme loader réel.

## Registres à actualiser localement (ajouts proposés, sans écrasement)
STATUS.md : consigner la simulation et les résultats des tests ci-dessus, L07.5–6 partiellement préparées, blocage admission et provenance/ACL, aucune release ni entraînement.
DECISIONS.md : ne pas inscrire de ratification fictive. Propositions : livraison unique ; ChestDR écarté ; plan A conditionnel, B/C de secours ; recette candidate ; avenant nécessaire pour sélection Kaggle externe ou multisource interne seulement. Consigner les approbateurs et références lors de la revue réelle.

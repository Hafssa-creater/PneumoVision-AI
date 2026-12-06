# L06B.3 — Ingestion et QA candidats RSNA

Date : 2026-12-06. Statut : implémentation partielle, à vérifier localement. Prototype recherche non clinique.

## Référentiel
Data V1.1 §§5–7, décisions P3-1/2/4/6 et T04-04. Choix délégués : population adulte, plan B conditionnel / C secours, mapping candidat Normal=0, Lung Opacity=1, No Lung Opacity / Not Normal=2. Aucun changement canonique aux 38 décisions. NIH Patient ID est la méthode de regroupement candidate ; la correspondance locale rapportée couvre 26 684 images, 11 452 patients, 4 355 avec plusieurs images ; 25 368 images adultes candidates, 1 316 mineures. Ces statistiques ont été exécutées par la porteuse, pas indépendamment reproduites ici.

## Livrables
- src/pneumovision/data/rsna.py : jointure exacte et contrôles candidats.
- src/pneumovision/inference/preprocessing.py : ajout d'un décodeur QA RSNA limité au profil observé, conservation du code L03.
- scripts/audit_rsna_candidates.py : statistiques agrégées, lecture locale seulement ; confirmation explicite de droits nécessaire.
- tests/data/test_rsna_candidates.py : jointure fictive et âges.

## Vérification
PYTHONPATH=src python -m pytest tests/data tests/integration/test_data_pipeline.py -q : 36 passed (34 anciens + 2 nouveaux), 9.42 s, sur archive L05 augmentée. pydicom et pyarrow absents de cet environnement ; pas de test réel DICOM ni Parquet. Aucun accès aux données réelles. Aucun entraînement. Le script n'écrit aucun résultat individuel, ne touche pas aux originaux ni au test externe.

## Exécution locale
Sous PowerShell, depuis la racine :

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m pytest tests/data tests/integration/test_data_pipeline.py -q
python scripts/audit_rsna_candidates.py --confirm-local-audit
```

N'exécuter le dernier script que si les droits applicables à la lecture/décodage et aux métadonnées NIH sont documentés localement. Ne transmettre que le JSON agrégé. Mode réel opérationnel reste bloqué. La limite 4096 pixels est un garde technique candidat, pas un seuil approuvé. Audit exhaustif = sans --limit. Une limite non nulle est un échantillon technique, pas un résultat exhaustif.

## Critères et limites
Couverture complète, échecs explicites, aucune fuite d'identifiant individuel ; comparer les âges NIH et DICOM sans supposer l'unité DICOM ; examiner les doublons et leurs conflits. La cohérence Target/classe n'est pas une validation radiologique ni géométrique des boîtes. Aucun label opérationnel. Aucun manifeste contractuel ni partition réelle. Le script n'établit pas la validité des droits ; le registre par usage et les preuves restent à vérifier. Ne pas activer real_execution_enabled. Les décisions d'admission, mapping, recette, règles QC, gestion des doublons et cloisonnement restent à formaliser avant Silver/Gold et entraînement. L'archive n'écrase pas DECISIONS.md ni STATUS.md locaux non synchronisés ; y consigner cette session après vérification locale.

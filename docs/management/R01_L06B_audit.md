# L06B — Audit ciblé avant admission RSNA

État : 26 684 DICOM et deux CSV présents selon le terminal local. L01–L05 : 34 tests locaux réussis. Choix de conception délégués : RSNA principale, B conditionnel/C de secours, adulte >=18, ordre candidat normal/opacité/autres, 70/15/15 seed 42. Aucun accès réel opérationnel ni Gold autorisé.

## Sources documentaires
- https://www.rsna.org/artificial-intelligence/ai-image-challenge/rsna-pneumonia-detection-challenge-2018 : lien officiel vers le mapping RSNA/NIH.
- https://www.kaggle.com/competitions/rsna-pneumonia-detection-challenge/data : patientId correspond à une image unique.

## Exécution
Depuis la racine, après vérification privée des droits de lecture locale : `python scripts/audit_rsna_headers.py --confirm-local-audit`.
Le script ne décode pas les pixels, ne produit pas de manifeste et affiche seulement des agrégats. Les identifiants sont conservés temporairement en mémoire pour le comptage. Ne pas transmettre de fichiers de correspondance ni de métadonnées individuelles. Le paramètre de confirmation ne constitue pas une preuve juridique.

## Acceptation et limites
Vérifier effectifs et erreurs, couverture des tags, profils DICOM et présence des transformations. Les identifiants uniques ne prouvent pas un groupement patient. Obtenir le mapping officiel et les métadonnées NIH applicables, vérifier droits et jointure exacte avant admission. Aucun âge sans unité confirmé par cet audit. Aucun changement aux contrats, configurations ou modules existants. Le test avec lecteur simulé ne valide pas pydicom ni les fichiers réels.

Prochaine action : examiner agrégats et provenance du mapping, puis compléter les lecteurs et les manifestes contractuels. STATUS.md et DECISIONS.md locaux à actualiser après revue, sans écraser leur historique.

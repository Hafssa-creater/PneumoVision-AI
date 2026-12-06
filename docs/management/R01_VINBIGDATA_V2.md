# R01 — VinBigData V2 : revue candidate locale

Chemin du guide : `docs/management/R01_VINBIGDATA_V2.md`.
Script : `scripts/review_vinbigdata_v2.py`.

## Exécution
Depuis le dépôt, environnement virtuel actif :

```powershell
python scripts/review_vinbigdata_v2.py --confirm-vinbigdata-private-local
```

Confirmer uniquement si l'acquisition Kaggle est autorisée et l'usage reste local, privé et non commercial. Aucun fichier existant modifié. Sortie : `data/metadata/audits/l07/vinbigdata_candidate_v2/` sous DATA_ROOT, contenant le manifeste candidat et le reçu agrégé. Ne pas publier les manifestes ni les données privées.

## Proposition scientifique (non encore approuvée)
- Conserver le seuil adulte, les exclusions existantes non résolues et le consensus à trois lecteurs. Les images sans âge vérifiable restent exclues.
- Kaggle décrit sa distribution comme PA : https://www.kaggle.com/competitions/vinbigdata-chest-xray-abnormalities-detection/data. Le champ individuel reste `unknown`; la justification est seulement au niveau source. Cette règle nécessite une validation explicite avant admission.
- Autoriser le JPEG 2000 lossless et les deux polarités; garder les limites de dimensions et le contrôle des valeurs. Min-max des pixels stockés, sans fenêtrage VOI, masque de padding si présent, inversion MONOCHROME1 une seule fois. Refuser les LUT non prises en charge. Ce profil est un candidat de recherche, pas un rendu diagnostique. Voir https://pydicom.github.io/pydicom/stable/guides/user/working_with_pixel_data.html.
- Hash des pixels bruts et contrôles de doublons exacts conservés; pas de garantie contre les réencodages ni de preuve d'indépendance patient. Évaluation future au niveau image, sur échantillon du train Kaggle, sans optimisation du modèle sur cette source.
- Le manifeste ne constitue ni un Silver canonique admis ni un Gold. Le futur lecteur devra réutiliser exactement le profil V2, après validation. CheXpert n'est pas relu ni transformé; ses droits restent non résolus.

## Critères et tests
Intégrité de l'ancien Silver, de la sélection, des annotations et des fichiers d'origine; 300 occurrences; contrôle des classes, exclusions, doublons et aller-retour Parquet. Vérifier les effectifs et la couverture des trois classes avant validation du protocole. Aucun entraînement autorisé. Syntaxe et six contrôles synthétiques du traitement de polarité réussis dans le conteneur; exécution DICOM/Parquet réelle non effectuée ici (dépendances et données absentes).

## Suivi de session
Ajout proposé de deux fichiers (script et guide); aucun changement des contrats ou décisions existants. À reporter dans DECISIONS.md et STATUS.md locaux après validation du protocole et exécution. Prochaine action : exécuter le script et conserver le reçu. Les droits CheXpert, les droits finaux RSNA, la consolidation, le gel et les contrôles d'accès restent ouverts.

# R01 — L07–L09 : livraison académique locale simplifiée

6 décembre 2026 — bilan de session et handoff M1 → M2. Portée : prototype personnel non clinique, sans déploiement. Plan A maintenu, pas d'admission réelle accordée.

## Installation et exécution unique

À la racine du dépôt Windows, environnement `.venv` déjà activé, extraire les quatre fichiers du complément en conservant leur arborescence. Aucun fichier existant ne doit être écrasé. Puis :

```powershell
python scripts/l07_l09_local.py
```

La première exécution crée `data/tmp/academic_local_synthetic_v1/` ; les suivantes vérifient les fichiers sans les écraser. Les fichiers médicaux existants ne sont ni lus ni déplacés. Les configurations de référence du dépôt doivent rester synthétiques (`mode: synthetic`, `real_execution_enabled: false`). Une configuration réelle est refusée. Le dossier de données est ignoré par Git. Ne pas versionner les sorties, clés, données, journaux privés ou poids.

## Résultat et remise à M2

```python
from pathlib import Path
from scripts.l07_l09_local import build_loaders

loaders = build_loaders(Path('data/tmp/academic_local_synthetic_v1'), batch_size=4)
train_loader, val_loader = loaders['train'], loaders['val']
X, y, metadata = next(iter(train_loader))
print(X.shape, y.shape)
```

Exécuter depuis la racine du dépôt. Le destinataire peut régénérer les mêmes fixtures localement, sans recevoir de données médicales. Les labels fictifs ne représentent pas de pathologie et ne permettent pas d'évaluer un modèle médical. La vue M2 ne lit pas le manifeste global ; le test interne synthétique n'est pas chargé. Ce n'est pas une séparation de comptes ni une évaluation externe.

## Résultats réellement obtenus dans l'environnement de création du complément

- Commande `python scripts/l07_l09_local.py` réussie sur la reconstruction des archives disponibles. 120 images artificielles : train 84 (21 batches), val 18 (5 batches), test interne 18 (non chargé). Les deux premiers batches ont forme `[4,3,224,224]` ; tous les batches train/val ont été parcourus et contrôlés.
- `python -m pytest tests/data/test_l07_l09_local.py -q -rs` : 6 passed in 2.12s. Cas : bout en bout et refus d'écrasement, consommateur sans manifeste global et val déterministe, altération du manifeste projeté, altération de configuration, altération de pixels, refus du mode réel.
- 93 tests précédents réussis par lots rapportés par la porteuse ; non rejoués ici. Ne pas additionner les résultats comme une suite complète testée sur un seul commit. PyArrow et pydicom absents de cet environnement de création ; le complément synthétique ne les requiert pas. Tests du mode réel, exécution Windows du complément, contrôles ACL effectifs, construction réelle et entraînement réel : non exécutés.

## État et décisions à reporter dans les registres canoniques (sans écrasement)

DECISIONS.md — Ajouter une entrée datée : « AV-DATA-IA-LOCAL-01 : périmètre académique local sans déploiement approuvé par la porteuse. Profil synthétique simplifié sans signature ni comptes dédiés. Plan A réel maintenu ; contrôles réels existants conservés jusqu'à adaptation cohérente revue et admission. Les 38 décisions historiques sont préservées. »

STATUS.md — Ajouter après exécution locale : « L07–L09 : complément synthétique livré ; reporter ici la sortie réelle du terminal. L07 réel ouvert ; 25 844 candidats non admis globalement ; CheXpert droits dérivés/entraînement à clarifier, VinBigData groupement patient à résoudre, accès individuels, revue scientifique et séparation des tests à finaliser. Aucun Gold réel, aucun entraînement réel, aucune évaluation externe. M2 peut commencer son développement avec les DataLoaders synthétiques. »

Fichiers ajoutés : `scripts/l07_l09_local.py`, `tests/data/test_l07_l09_local.py`, `docs/contracts/AV_DATA_IA_LOCAL_01.md`, `docs/management/R01_L07_L09_LOCAL.md`. Aucun remplacement des anciens scripts ou contrats. L'avenant s'applique immédiatement au profil synthétique ; adaptation du mode réel reste à faire.

## Prochain travail utile, sans nouvelle boucle de diagnostics

M2 peut commencer immédiatement le CNN de référence, la boucle PyTorch et les tests de formes sur fixtures. Pour terminer L07–L09 réels, traiter en parallèle et uniquement les preuves manquantes : clarification écrite de Stanford sur l'utilisation des images et annotations CheXpert dans un pipeline de preprocessing/ML académique ; preuve de groupement patient autorisée pour VinBigData (ou arbitrage scientifique explicite si indisponible) ; consolidation des accès individuels et des règles de mapping/prétraitement. Après ces preuves, un lot réel de construction et de validation pourra être exécuté. Pas de faux registre, signature fictive, changement silencieux de plan ou métrique inventée.

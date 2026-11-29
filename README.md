# PneumoVision AI

Prototype de recherche sur la classification de radiographies thoraciques. Aucun diagnostic clinique.

## Démarrage local (Windows)

Dans PowerShell, depuis la racine du dépôt :

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip check
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

Profil personnel testé : Python 3.13.15, torch 2.14.0+cu126, torchvision 0.29.0+cu126. Inventaire : `requirements/locks/windows-research-serve-cu126.txt` (réinstallation non validée).

## Documentation

- [Suivi](docs/management/STATUS.md) et [décisions](docs/management/DECISIONS.md)
- [Structure](docs/preparation/05_structure_repository.md)
- [Index des guides](docs/preparation/06_index_guides.md)
- Contrats : `docs/contracts/`

## Données et réalisation

RSNA est préparé localement dans `data/bronze/` ; droits par usage à confirmer avant exploitation. Aucun fichier médical, secret ou poids non autorisé dans Git. Les trois classes restent provisoires. CheXpert et externe conditionnels. Aucun modèle entraîné ni application fonctionnelle à ce stade. Budget 0 DH / 100 Go.

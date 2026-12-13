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

## Application web (R03 — API et viewer)

API FastAPI (six routes du contrat V1.2) et viewer React. Sans release promue, `/ready` répond 503 :
c'est le comportement attendu. Pour une démonstration locale, un stub marqué MOCK/FIXTURE fournit des
scores factices (jamais en release).

```powershell
$env:PNEUMOVISION_DEV_MOCK = "true"
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --workers 1
# autre terminal
cd frontend; npm ci; npm run dev   # http://localhost:5173
```

Tests : `python -m pytest tests/api -q` puis `npm test` dans `frontend/`. Docker, sécurité et limites :
[docs/deployment.md](docs/deployment.md).

## Documentation

- [Suivi](docs/management/STATUS.md) et [décisions](docs/management/DECISIONS.md)
- [API, viewer et déploiement local](docs/deployment.md)
- [Structure](docs/preparation/05_structure_repository.md)
- [Index des guides](docs/preparation/06_index_guides.md)
- Contrats : `docs/contracts/`

## Données et réalisation

RSNA est préparé localement dans `data/bronze/` ; droits par usage à confirmer avant exploitation. Aucun fichier médical, secret ou poids non autorisé dans Git. Les trois classes restent provisoires. CheXpert et externe conditionnels. Aucun modèle entraîné ni application fonctionnelle à ce stade. Budget 0 DH / 100 Go.

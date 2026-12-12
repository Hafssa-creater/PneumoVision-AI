# PneumoVision AI — API, viewer et déploiement local (R03 / M3)

Prototype de recherche **non clinique**. Ce document décrit ce que la partie Full Stack
réalise, comment la lancer et ce qui reste conditionné aux validations de l'équipe.
Références normatives : `docs/contracts/api_contract.md` (V1.2), guides G11 à G15.

## 1. Ce qui est livré

| Bloc | Fichiers | Rôle |
|---|---|---|
| G11 API | `backend/app/` | Les six routes du contrat, validation multipart, erreurs normalisées, orchestration du moteur |
| G11 tests | `tests/api/` | 75 tests : routes, readiness, uploads, statuts XAI, transport sans perte, concurrence, adaptateur du vrai modèle |
| G12 viewer | `frontend/` | React + TypeScript + Tailwind, contrôle strict des réponses, viewer aligné pixel à pixel |
| G14 Docker | `backend/Dockerfile`, `frontend/Dockerfile`, `frontend/nginx.conf`, `docker-compose*.yml` | Deux conteneurs non-root, proxy même origine, API non publiée |
| Lock | `requirements/locks/linux-api-cpu.txt` | Dépendances API Linux figées avec empreintes SHA-256 |

Les six opérations : `GET /health`, `GET /ready`, `GET /api/v1/model-info`,
`GET /api/v1/metrics`, `GET /api/v1/examples`, `POST /api/v1/predict`. Aucune autre route métier.

## 2. Trois modes de service

| Mode | Activation | Comportement |
|---|---|---|
| Aucun modèle | défaut | `/ready` 503 `MODEL_UNAVAILABLE`, `/predict` 503, métriques `not_available` |
| Release | `MODEL_RELEASE_DIR` | Contrôle des six fichiers et de `provenance.json`. Le brouillon `local-draft-1` (`release_approved=false`) reste 503. Une release approuvée reste 503 `CANONICAL_INTERFACE_PENDING` tant que le moteur M2 n'expose pas l'interface IA V1.2 (`load_engine`, `CanonicalDisplay`). |
| Brouillon local R02 (vrai modèle) | `MODEL_DRAFT_DIR` + `MODEL_DRAFT_MANIFEST_SHA256` + `MODEL_TEAM_APPROVAL_REF` | DenseNet121 de M2 chargé par son chargeur (`load_local_draft` : six fichiers, empreintes, chargement strict). Accord d'équipe pour un usage **local** : `/ready` 200, niveau `limited_demo`, plan A, E4/E5 reportées. `/model-info` 503 (schéma brouillon ≠ release 1.1) et métriques non diffusées (`metrics_disclosure` non vérifié). |
| Stub de développement | `PNEUMOVISION_DEV_MOCK=true` | Faux moteur **MOCK/FIXTURE** : scores factices dérivés d'une empreinte SHA-256, carte gaussienne synthétique, identités `toy-*`, aucune promotion, `/ready` reste 503, en-tête `X-PneumoVision-Dev-Mock: true` et bandeau dans l'interface. Interdit si `APP_ENV=release` : le service refuse de démarrer. |

Le stub existe pour développer et démontrer l'API et le viewer pendant que la release réelle n'est
pas promue (API §9.3). Il ne lit aucune donnée et n'exécute aucun réseau de neurones.

## 3. Lancer en développement (Windows, PowerShell)

```powershell
cd "$HOME\Desktop\PneumoVision-AI"
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install fastapi "pydantic>=2,<3" uvicorn python-multipart numpy pillow pytest httpx2

# Terminal 1 — API avec le stub marqué
$env:PNEUMOVISION_DEV_MOCK = "true"
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --workers 1

# Terminal 2 — viewer (proxy Vite vers l'API, même origine)
cd frontend
npm ci
npm run dev        # http://localhost:5173
```

Documentation OpenAPI interactive (développement uniquement) : http://127.0.0.1:8000/docs

### Avec le vrai modèle (brouillon local approuvé par l'équipe)

Le dossier `densenet121-finetuned-local-draft-01` (six fichiers, `model.pth` inclus) se place dans
`artifacts/private/`, ignoré par Git. L'empreinte du manifeste est celle de `checksums.sha256`,
confirmée par M2. Dépendances supplémentaires : `torch==2.14.0`, `torchvision==0.29.0` (CPU),
`pandas`, `pyyaml`, puis `pip install --no-deps -e .` pour le paquet `pneumovision`.

```powershell
$env:MODEL_DRAFT_DIR = "$PWD\artifacts\private\densenet121-finetuned-local-draft-01"
$env:MODEL_DRAFT_MANIFEST_SHA256 = "<empreinte SHA-256 de checksums.sha256>"
$env:MODEL_TEAM_APPROVAL_REF = "Accord equipe PneumoVision du 12/12/2026"
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

L'adaptateur `backend/app/services/local_engine.py` appelle uniquement le code M2 (décodeur,
`prepare_local_pixels`, `LocalPredictor.predict_pixels`, Grad-CAM) ; il classe les refus en codes IA
et produit l'image canonique (min-max puis `floor(255·v + 0,5)`, IA §7.1.2) à partir des mêmes
pixels décodés. Les codes M2 `CAM_PARITY` et `CAM_COMPUTATION` deviennent `CAM_FAILED`.

## 4. Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests/api -q    # backend : 75 tests
cd frontend; npm test; npm run build                  # viewer : tests Vitest, typecheck, build
```

Les tests utilisent des fixtures synthétiques (rasters asymétriques non médicaux) et un double
de moteur. Ils vérifient des propriétés logicielles, jamais une performance scientifique.

## 5. Docker Compose (démonstration locale)

```powershell
docker compose up --build                                                  # profil release honnête
docker compose -f docker-compose.yml -f docker-compose.mock.yml up --build # démo avec le stub
```

Interface : http://127.0.0.1:8080. Choix de sécurité :

- API sur un réseau interne sans accès sortant, jamais publiée ; seul Nginx écoute, sur 127.0.0.1.
- Conteneurs non-root, système de fichiers en lecture seule, `tmpfs` borné, `cap_drop: ALL`,
  `no-new-privileges`, limites mémoire et CPU.
- Nginx : `/api/...` inconnu renvoyé à l'API (404 JSON, jamais la page du SPA), `proxy_intercept_errors off`
  pour conserver les erreurs JSON et la 503 de `/ready`, CSP stricte, `/docs` et `/openapi.json` bloqués.
- Aucune image, aucun poids, aucune donnée dans les images Docker.

## 6. Garanties du transport (API §4)

- **Image canonique** : octets PNG exacts du moteur, en-tête vérifié (dimensions = `geometry.canonical_hw`,
  8 bits, L ou RGB, aucun chunk de métadonnées).
- **Carte Grad-CAM** : float32 IEEE 754 petit-boutiste, ordre C, Base64 standard ; aller-retour bit à bit testé.
- **Masque** : un octet par pixel, 0 ou 1 ; hors couverture la carte vaut 0 et reste transparente à l'écran.
- **Statuts** : `ok`, `partial` (carte indisponible, prédiction conservée), `not_requested`, `not_applicable`.
  Un `CONTEXT_MISMATCH` ou un résultat incohérent donne une erreur 500 entière, sans score.
- **Concurrence** : un verrou par instance de modèle couvre toute la séquence prédiction puis Grad-CAM ;
  l'admission est bornée (429 au-delà).

## 7. Ce qui reste à valider avant une vraie release

1. M2 : relire l'adaptateur `local_engine.py` (en particulier le rendu canonique) puis exposer l'interface IA V1.2 (`load_engine`, `decode_image`, `prepare_image` avec `CanonicalDisplay`,
   `predict`, `generate_gradcam`) et les codes d'erreur IA §9 (le prototype actuel renvoie `CAM_PARITY`,
   `CAM_COMPUTATION`, hors catalogue).
2. Équipe : approuver la release G10, ses droits de diffusion et le mapping des classes.
3. Mesurer puis approuver les bornes provisoires : 16 Mio par fichier, 40 Mio par réponse,
   2 requêtes admises, tolérance de somme des scores 1e-4.
4. Ajouter torch, pandas et pyyaml au lock Linux pour servir le vrai modèle dans Docker (le lock actuel couvre l'API seule ; la démo du vrai modèle se lance en local).
5. Analyseur JSON strict côté navigateur (détection des clés dupliquées), à revoir en G13.

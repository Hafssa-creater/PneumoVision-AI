# Étape 10 — Environnement | PneumoVision AI
**Version :** proposition documentaire du 28/11/2026 • **État :** prête pour revue globale, non exécutée • **Budget :** 0 DH, 100 Go cumulés maximum (à mesurer localement/cloud).

## Objectif et responsabilité
Préparer les trois postes et un secours cloud **sans installation, téléchargement de données ni entraînement à cette étape**. M1 données : accès, droits, volume, formats. M2 IA : Python/PyTorch, CPU/GPU, mémoire. M3 Full Stack : Node/React/FastAPI, WSL/Docker, ports. Références : DECISIONS D01–D10 visibles et dossier V3 ; les décisions D11–D38/contrats finaux doivent être réconciliés à l'étape 11.

## 1. Fiche de capacité à remplir et signer par chacun
| Contrôle | Windows PowerShell (lecture seule ; commande future à exécuter par l'équipe) | Preuve attendue |
|---|---|---|
| OS, CPU, RAM | `Get-ComputerInfo | Select-Object WindowsProductName,WindowsVersion,CsTotalPhysicalMemory,CsProcessors` | OS/version, CPU, RAM en octets |
| GPU/VRAM | `Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM,DriverVersion` ; si NVIDIA : `nvidia-smi` | modèle, VRAM réelle vérifiée, driver ; `AdapterRAM` peut être inexact |
| Disques | `Get-PSDrive -PSProvider FileSystem` ; `Get-Volume` | espace libre et emplacements ciblés |
| Python/Node/Git | `py -0p`; `python --version`; `node -v`; `npm -v`; `git --version` | versions effectivement installées (commande absente = « non installé ») |
| WSL/Docker | `wsl --status`; `docker version`; `docker compose version` | statut WSL2, moteur Docker effectivement démarré ou indisponible |
| Accès | navigateur : compte Kaggle/Colab/PhysioNet/Stanford et conditions applicables | confirmation nominative **sans** captures de secrets, documents d'identité ni données privées |

Évaluer **l'espace disponible au même instant** sur chaque volume et les quotas cloud ; ne jamais additionner des capacités hypothétiques. **Cibles pratiques non garanties** : poste M1 ≥8 Go RAM ; M2 16 Go RAM conseillés, GPU facultatif (CPU/Colab de secours) ; M3 ≥8 Go RAM pour Docker Desktop selon documentation. Un poste inférieur n'est pas exclu sans essai réel adapté.

## 2. Choix logiciels et compatibilité à contrôler
| Élément | Référence de préparation (pas installation constatée) | Condition / arbitrage |
|---|---|---|
| Python | **3.11 ou 3.12, 64 bits**, candidat commun conservateur | version finale figée dans lock après test ; éviter l'installation implicite de 3.13/3.14 |
| PyTorch / torchvision | **torch 2.9.1 / torchvision 0.24.1** : couple de référence documenté ; pas nécessairement le plus récent | comparer la matrice officielle et choisir CPU ou CUDA selon OS/GPU/driver ; aucun CUDA supposé |
| Node.js | **22 LTS**, version ≥22.12 selon Vite, à contrôler le jour de création du projet | ne pas mélanger npm lockfiles et versions non vérifiées |
| React / Vite / TypeScript / Tailwind | versions compatibles **résolues ensemble lors de la réalisation**, puis `package-lock.json` figé | pas de versions exactes inventées ; suivre `react.dev`, `vite.dev`, `tailwindcss.com` |
| FastAPI / Pydantic / Uvicorn | version `fastapi[standard]` compatible Python cible, puis lock | valider schémas réels du contrat API ; `python-multipart` pour uploads si non inclus |
| Docker Desktop / Compose | version disponible compatible Windows + WSL2, **8 Go de RAM système requis** selon documentation | licences Docker Desktop applicables à l'organisation ; alternatives : Python/Node natifs, Docker Engine Linux autorisé |
| Data | pydicom, pandas, pyarrow, Pillow, scikit-learn, numpy ; décodeur DICOM selon transfer syntax | versions figées après tests ; pydicom seul ne garantit pas tous les encodages DICOM |
| IA | torch/torchvision, matplotlib, tqdm, Captum **optionnel** | Grad-CAM peut être implémenté sans gros outils facultatifs |
| Tests | pytest, httpx, ruff ; frontend TypeScript/Vitest si retenu | limiter les outils non indispensables |

**Sources officielles vérifiées au 28/11/2026 :** [compatibilité torchvision](https://github.com/pytorch/vision#installation), [versions PyTorch](https://github.com/pytorch/pytorch/wiki/PyTorch-Versions), [installateur PyTorch CPU/CUDA](https://pytorch.org/get-started/locally/), [Vite](https://vite.dev/guide/), [FastAPI](https://fastapi.tiangolo.com/), [Docker Windows](https://docs.docker.com/desktop/setup/install/windows-install/), [Colab FAQ](https://research.google.com/colaboratory/faq.html), [Kaggle notebooks](https://www.kaggle.com/docs/notebooks). Les exigences peuvent évoluer ; les vérifier à l'installation.

## 3. Recette future (commandes NON exécutées)
**Windows, après Go de démarrage :**
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
# Générer la commande torch + torchvision avec le sélecteur officiel OS/CPU/CUDA :
# https://pytorch.org/get-started/locally/ ; ne pas appliquer une commande GPU générique
python -m pip install "fastapi[standard]" pydicom pillow pandas pyarrow scikit-learn pytest httpx
python -m pip check
python -c "import torch,torchvision; print(torch.__version__,torchvision.__version__); print('CUDA',torch.cuda.is_available())"
python -c "import torch; print(torch.zeros(1,3,224,224).shape)"
# Dans le dossier frontend, après création contrôlée du projet et du lockfile :
node -v; npm -v
npm ci
npm run build
# Docker uniquement si WSL2/ressources disponibles :
docker version
docker compose config
```
Pour test d'inférence : entrée factice `[1,3,224,224]` ; résultat attendu **à définir d'après le contrat IA final**, pas de prédiction clinique. Exécuter ensuite `pytest`, contrôle API `/health`, import invalide, puis smoke test frontend/backend. Les fichiers de dépendances finaux et les chemins doivent être confrontés au dépôt réel avant toute commande.

**Colab/Kaggle, après Go et autorisation dataset/cloud :** sélectionner GPU uniquement si accessible ; exécuter `import torch; print(torch.__version__,torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')` et `!nvidia-smi` (si GPU NVIDIA), mesurer disque et RAM disponibles ; vérifier clauses cloud/redistribution avant tout transfert. Colab gratuit et Kaggle ne garantissent ni GPU ni quota constant : sauvegarder checkpoints autorisés et métadonnées légères hors runtime éphémère, jamais via lien public.

## 4. Budget des 100 Go : enveloppe indicative, à ajuster à la mesure
| Poste | Plafond de planification |
|---|---:|
| Raw autorisés (sous-ensemble, un format de référence) | 40 Go |
| Silver/Gold + manifests, cache transitoire | 25 Go |
| Environnement, dépendances, modèles et checkpoints | 15 Go |
| Logs, résultats, exports et démo autorisée | 5 Go |
| Marge de sécurité | 15 Go |
| **Total** | **100 Go** |

Ce tableau est une **répartition de budget, pas une consommation mesurée**. Suivre tailles réelles et pics temporaires (DICOM compressés/décompressés, caches Colab/Kaggle), éviter la duplication raw/processed, purger uniquement les dérivés régénérables, versionner manifestes et checksums sans pousser les images sur Git. Ne télécharger que métadonnées/échantillons une fois les droits confirmés.

## 5. Datasets et contrôle des droits avant accès
- **RSNA :** [dataset Kaggle](https://www.kaggle.com/competitions/rsna-pneumonia-detection-challenge/data), [règles](https://www.kaggle.com/c/rsna-pneumonia-detection-challenge/rules), [conditions RSNA](https://www.rsna.org/-/media/Files/RSNA/Education/AI-resources-and-training/AI-image-challenge/pneumonia-detection-challenge-terms-of-use-and-attribution.ashx?hash=FF7A635F6DFFAD31A30C8715DFA3B8FC21131543&la=en). Vérifier compte, acceptation, fichiers label accessibles, attribution, droits d'usage et de publication des dérivés.
- **VinDr-CXR :** [PhysioNet](https://physionet.org/content/vindr-cxr/1.0.0/) ; licence **Credentialed Health Data** / accord d'utilisation, accréditation et formation potentiellement requises ; **ne pas partager** identifiants ou données restreintes ; réserver source externe si disponible.
- **CheXpert :** [Stanford AIMI](https://aimi.stanford.edu/datasets/chexpert-chest-x-rays) ; vérifier procédure d'accès, droits de recherche, cloud et redistribution, incertitudes, identité des patients et projections.
- Conserver une source indépendante non utilisée en sélection/tuning ; **NIH et RSNA ne sont pas indépendants**. Aucune permission effective établie ici, aucun mapping 3 classes approuvé par ces liens.

## 6. Replis et critères d'acceptation
Si GPU indisponible : CNN réduit/mini-lot CPU, DenseNet gelé sur sous-ensemble autorisé, exécution Colab/Kaggle seulement si la licence cloud le permet. Si données multisources bloquées : **RSNA mono-source documentée**, externe reporté, **pas de revendication de généralisation**. Si Docker impossible : exécution locale FastAPI+Vite et procédure Docker non vérifiée ; ne pas marquer le livrable Docker réussi. Si droit de montrer les images absent : démo avec exemples explicitement autorisés ou données synthétiques marquées, sans présenter une performance médicale.

**Acceptation S10 (documentaire) :** procédure, responsabilité, budget, repli et sources présents. **Acceptation technique (ultérieure) :** les trois fiches signées, couple torch/vision importé, vrai test CPU/GPU/disque, Docker ou repli testé, droits vérifiés ; aucune preuve jointe aujourd'hui. **Progression :** document préparé ; 0 test matériel exécuté par l'assistant. **Prochaine action :** audit S11 et décision globale ; aucune réalisation avant Go explicite.

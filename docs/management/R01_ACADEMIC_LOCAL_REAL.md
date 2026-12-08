# R01 — Mise en service du Gold réel académique local

Référence : Plan A, base Git utilisateur `01a456f` (push confirmé par le terminal), recette réelle renseignée ensuite. Profil approuvé par la porteuse. Ce correctif n'est pas une release canonique ; il est destiné à l'entraînement expérimental local dans un environnement autorisé.

## 1. Installation sur Windows

Depuis la racine du dépôt, `.venv` activé. L'archive ne contient que les fichiers source et les documents listés ci-dessous. Vérifier l'absence de changements locaux dans les deux fichiers remplacés (`git diff HEAD -- scripts/data_ai.py src/pneumovision/inference/preprocessing.py`) avant d'extraire. Si le résultat est non vide, conserver les modifications et fusionner plutôt qu'écraser.

```powershell
Expand-Archive -Path "$HOME\Downloads\PneumoVision_Academic_Local_Real_V1.zip" -DestinationPath (Get-Location).Path -Force
```

Fichiers : `scripts/academic_local_real.py` (nouveau), `scripts/data_ai.py` (nouveau mode explicite), `src/pneumovision/inference/preprocessing.py` (isolation de la recette synthétique), `tests/data/test_academic_local_real.py`, `docs/contracts/AV_DATA_IA_LOCAL_02.md`, `docs/management/R01_ACADEMIC_LOCAL_REAL.md`. Les autres scripts et les manifestes existants ne sont pas remplacés. Conserver `configs/preprocess.yaml` tel que renseigné à l'étape précédente.

## 2. Déclaration locale (une seule fois par opérateur/machine)

```powershell
$env:DATA_ROOT = Join-Path (Get-Location).Path 'data'
git check-ignore -- data/gold/academic_local_real_v1/train.parquet data/metadata/academic_local_real_v1_rights.json
python scripts/academic_local_real.py init-rights
notepad "$env:DATA_ROOT\metadata\academic_local_real_v1_rights.json"
```

Les deux chemins doivent être ignorés par Git. Sinon, ajouter les règles correspondantes dans `.git/info/exclude` avant de créer les fichiers. Ne jamais les ajouter de force à Git. Le modèle de déclaration contient quatre dépendances et les champs `allowed` (false par défaut), `evidence_ref` (référence réelle des conditions/autorisation consultées), `valid_until` (date ISO AAAA-MM-JJ ou null uniquement si pas d'échéance connue et autorisation toujours valide). Renseigner true uniquement si les droits pour l'ensemble de l'usage indiqué sont réellement établis, y compris le preprocessing et l'entraînement local non commercial. Ne pas inventer les références ni copier le fichier d'un collègue. Si CheXpert ou une dépendance reste incertaine, conserver false : la préparation réelle doit rester bloquée. Ce fichier n'est pas une autorisation de la part du fournisseur. Aucun justificatif ne doit être téléversé ici.

## 3. Construire et vérifier en une seule commande

```powershell
python scripts/academic_local_real.py prepare
```

Cette commande vérifie les déclarations, les SHA-256 des manifestes et QC, l'allocation et la recette. Elle joint les lignes Train/Validation aux manifestes Silver, écrit puis relit les deux Parquet, récupère les octets CheXpert sélectionnés (plafond 128 Mio, aucune extraction sur disque), vérifie un échantillon de chaque source par split et un batch par split, puis publie atomiquement la release si tout passe. Pas de nouvelle acquisition, ni EDA, ni allocation, ni entraînement, ni décodage des images de test. Le preprocessing est appliqué à la volée par le Dataset comme auparavant.

Arborescence cible :

```text
data/gold/
  candidate_v1/                 # intact
  academic_local_real_v1/
    train.parquet               # 17 882
    val.parquet                 # 3 831
    release.json                # reçu et empreintes
```

Statut cible : `local_real_train_val_smoke_pass`, `training_ready: true`, shape `[4,3,224,224]` pour les deux splits. `canonical_gold_written: false` reste normal pour le profil local. Si le dossier est déjà créé, la commande ne l'écrase pas ; utiliser `python scripts/academic_local_real.py check` pour recharger depuis les Parquet persistants et refaire uniquement le smoke test. En cas d'erreur, aucun changement d'indicateur à la main. Les 5 429 batches de contrôle candidat sont conservés, pas rejoués.

## 4. Interface pour M2

```python
from scripts.data_ai import build_loaders

loaders = build_loaders(mode="real", profile="academic_local_real_v1")
train_loader = loaders["train"]
val_loader = loaders["val"]
X, y, metadata = next(iter(train_loader))
```

Le mode réel exige les fichiers locaux de cette release, le même inventaire et les originaux autorisés. Un simple clone Git ne contient pas les datasets. Pour reproduire exactement la release, disposer des mêmes entrées privées autorisées et des empreintes attendues ; les manifestes reconstruits avec d'autres données ne seront pas acceptés. Le code d'entraînement peut être exécuté par M1 dans son environnement autorisé et M2 peut développer le code sur fixtures. Le test interne et VinBigData sont réservés à une future évaluation après gel du modèle ; pas de DataLoader de test dans ce profil.

## 5. Tests et documentation

```powershell
python -m pytest tests/data/test_academic_local_real.py tests/data/test_data_ai.py -q
```

Tests ciblés : déclarations absentes/expirées, recette, intégrité et corruption, dimensions et métadonnées, augmentation, séparation des tests, lecture de PNG artificiels depuis un Parquet artificiel, dispatch. Le test RSNA simule le décodeur ; le smoke réel de l'étape 3 vérifie le décodeur réel sur le PC. Les tests ici ne prouvent pas que des images médicales ont été chargées. Dans l'environnement de préparation, 34 tests ont passé et 1 est ignoré (PyArrow absent), y compris les tests de régression du Dataset, de preprocessing et de l'interface synthétique avec la recette réelle configurée. Aucun dataset médical disponible ici.

Après succès de `prepare` :

```powershell
python scripts/academic_local_real.py record
```

Cette commande ajoute un bilan agrégé à `docs/management/STATUS.md` et un avenant à `docs/management/DECISIONS.md`, sans remplacer l'historique ni écrire de références privées. Synchroniser exclusivement les fichiers de code et documents ci-dessous :

```powershell
git add -- scripts/academic_local_real.py scripts/data_ai.py src/pneumovision/inference/preprocessing.py tests/data/test_academic_local_real.py configs/preprocess.yaml docs/contracts/AV_DATA_IA_LOCAL_02.md docs/management/R01_ACADEMIC_LOCAL_REAL.md docs/management/DECISIONS.md docs/management/STATUS.md
git diff --cached --check
git diff --cached --stat
git commit -m "feat(data): enable verified academic local real training profile"
git push
```

**Limites :** pas de garantie d'indépendance patient intersource ni d'absence de quasi-doublons ; pas d'isolement physique des fichiers de test ; contrôle des droits par déclaration de l'opérateur, non authentification juridique ; smoke test ciblé, pas de parcours complet du nouveau DataLoader ; pas de validation clinique. L'ancienne procédure canonique et ses garde-fous restent inchangés. Aucune métrique de modèle ou d'évaluation externe n'a été produite.

# R01 — Chargeurs Test interne / Test externe

Base : correctif académique local V1 publié au commit `2a3397a` selon le terminal utilisateur. Le correctif ci-dessous s'appuie sur l'archive V1 et les scripts de référence disponibles ; il ne remplace ni les fichiers de l'équipe IA ni les données.

## 1. Installer (Windows, PowerShell, racine du dépôt, .venv)

Vérifier que les trois fichiers à remplacer sont inchangés depuis HEAD. Si le diff contient des modifications personnelles, les sauvegarder et fusionner avant de remplacer.

```powershell
git --no-pager diff HEAD -- scripts/academic_local_real.py scripts/data_ai.py tests/data/test_academic_local_real.py
Expand-Archive -Path "$HOME\Downloads\PneumoVision_Test_Loaders.zip" -DestinationPath (Get-Location).Path -Force
python -m pytest tests/data/test_academic_local_real.py tests/data/test_data_ai.py -q
```

Ne pas relancer `prepare` (Train/Val). Conserver `configs/preprocess.yaml`, les droits locaux déjà déclarés et le Gold actuel.

## 2. Préparer uniquement les manifestes de test (dès maintenant)

```powershell
$env:DATA_ROOT = Join-Path (Get-Location).Path "data"
git check-ignore -- data/gold/academic_local_real_v1_evaluation/test_internal.parquet data/gold/academic_local_real_v1_evaluation/test_external.parquet data/gold/academic_local_real_v1_evaluation/release.json
python scripts/academic_local_real.py prepare-tests --confirm-authorized-test-metadata
```

Les trois chemins doivent être ignorés par Git avant de continuer. L'option confirme que l'opérateur est autorisé à traiter les métadonnées de test. Elle ne confirme pas l'accès aux pixels pour l'évaluation finale. La commande n'écrase pas une release déjà présente. Si elle indique `test_release_exists`, ne pas supprimer le dossier à l'aveugle : vérifier son contenu et son reçu localement. Aucune image de test n'est décodée à cette étape.

Résultat attendu : `local_test_manifests_prepared`, 3831/131, `test_pixels_checked: false`, `external_evaluation: false`. Le Gold Train/Val ne change pas.

```text
data/gold/
  academic_local_real_v1/             # intact
    train.parquet
    val.parquet
    release.json
  academic_local_real_v1_evaluation/  # privé
    test_internal.parquet
    test_external.parquet
    release.json
```

## 3. Après gel des modèles et du protocole — évaluateur autorisé uniquement

Confirmer que l'évaluation locale est effectivement autorisée pour RSNA, NIH, CheXpert HF, CheXpert Redivis et VinBigData. L'option suivante atteste de ces conditions et du gel ; ce n'est pas un mécanisme d'ACL. Ne pas utiliser les tests pour régler des hyperparamètres ou choisir un checkpoint.

```powershell
python scripts/academic_local_real.py check-tests --confirm-final-evaluation
```

Résultat attendu du smoke test : `local_test_loader_smoke_pass`, shapes `[4,3,224,224]`, interne RSNA + CheXpert, externe VinBigData. Le smoke ne vérifie qu'un échantillon de chaque source et un batch par split ; pas d'évaluation modèle ni de parcours exhaustif.

```python
from scripts.data_ai import build_test_loaders

loaders = build_test_loaders(confirm_final_evaluation=True)
test_internal_loader = loaders['test_internal']
test_external_loader = loaders['test_external']
# Dans le code d'évaluation final : for X, y, metadata in loader: ...
# model.eval(), torch.inference_mode(), aucune mise à jour de poids.
```

| Split | Images attendues | Batches (4) | Dernier lot |
|---|---:|---:|---:|
| Test interne | 3831 | 958 | 3 |
| Test externe | 131 | 33 | 3 |

Le train et la validation s'utilisent exactement comme avant. Si le nouveau lecteur signale une erreur, conserver les entrées et communiquer seulement le code d'erreur, pas les données privées. Aucun repli silencieux vers un autre dataset.

## 4. Documentation et publication

Après préparation locale réussie, ajouter à `docs/management/DECISIONS.md` : « AV-DATA-IA-LOCAL-03 — interface d'évaluation locale distincte, Plan A et partitions inchangés, tests exclusivement après gel, limitations canoniques inchangées. » Ajouter à `docs/management/STATUS.md` le statut effectivement obtenu : nombre de tests passés, préparation 3831/131 si réussie, smoke test réel effectué ou différé. Ne pas annoncer d'évaluation de modèle avant exécution.

```powershell
git add -- scripts/academic_local_real.py scripts/data_ai.py tests/data/test_academic_local_real.py docs/contracts/AV_DATA_IA_LOCAL_03.md docs/management/R01_EVALUATION_LOADERS.md docs/management/DECISIONS.md docs/management/STATUS.md
git diff --cached --check
git diff --cached --stat
git commit -m "feat(data): add isolated local final evaluation loaders"
git push
```

Tests exécutés lors de la préparation du correctif : 30 réussis, 2 ignorés sur la suite ciblée ; 42 réussis, 2 ignorés en ajoutant les régressions Dataset, preprocessing et VinBigData V2. Les deux tests Parquet sont ignorés car PyArrow est absent ici. Le décodeur DICOM d'intégration est simulé dans les fixtures. Aucune donnée médicale ni modèle n'a été exécuté ici. Le dépôt réel de l'utilisateur peut contenir des changements ultérieurs à la base disponible. Les tests ne sont pas cumulables. Les manifestes restent locaux ; ne pas les joindre à GitHub.

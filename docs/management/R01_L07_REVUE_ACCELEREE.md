# L07 — Revue accélérée Plan A (06/12/2026)
Statut : assistance à la revue, aucun droit, aucune admission, aucun gel accordé. 83 tests Windows réussis en 20,71 s selon le terminal fourni, avant ajout de cet assistant. Python 3.13.15, PyArrow 26.0.1, cryptography 51.0.1, cffi 2.1.1, pycparser 3.12. Ne pas écraser les registres existants. Plan A exclusivement.

## 1. Installer le complément
Copier `scripts/l07_review_batch.py` et ce guide aux chemins correspondants du dépôt (aucun remplacement). Depuis PowerShell à la racine, venv activé :
```powershell
$Repo = (Get-Location).Path
$env:DATA_ROOT = Join-Path $Repo 'data'
$Inputs = Join-Path $env:DATA_ROOT 'metadata\audits\l07\local_inputs'
$Configs = Join-Path $Inputs 'configs'
python scripts/l07_review_batch.py --inputs $Inputs init
code "$Inputs\review_batch.pending.json"
```
Ne pas relancer init si le fichier existe. Ce fichier privé est une revue unique, pas un reçu signé. Ne pas le publier. Il reprend les valeurs proposées réelles et laisse toutes les approbations pending. Renseigner uniquement après revue effective ; reviewed_by et evidence_ref doivent référencer les vrais relecteurs et preuves locales. Ne pas envoyer de preuves confidentielles dans ChatGPT.

## 2. Revue groupée des droits (M1/M3, évaluateur pour externe)
- RSNA : https://www.rsna.org/artificial-intelligence/ai-image-challenge/RSNA-Pneumonia-Detection-Challenge-2018 et https://www.kaggle.com/c/rsna-pneumonia-detection-challenge/rules . Rechercher les termes applicables au lot téléchargé, obligations d'attribution, droits sur annotations et dépendances NIH (CSV et mapping). La recherche académique sous conditions est prévue publiquement ; cela ne prouve pas l'accord du compte ni tous les usages.
- CheXpert : https://aimi.stanford.edu/datasets/chexpert-plus . Identifier l'URL exacte, le fournisseur et le snapshot des cinq shards, CSV et JSON d'annotations depuis l'historique de téléchargement. Ne pas substituer la licence d'une autre distribution ou version. Vérifier unité d'âge et jointure.
- VinBigData : https://www.kaggle.com/competitions/vinbigdata-chest-xray-abnormalities-detection/data et https://www.kaggle.com/competitions/vinbigdata-chest-xray-abnormalities-detection/rules . Le corpus Kaggle n'est pas le test consensus officiel : https://www.physionet.org/content/vindr-cxr/1.0.0/ . Les identifiants patients ont été retirés dans le processus décrit pour VinDr ; il faut établir une preuve de groupement fiable pour le lot Kaggle, jamais utiliser image_id comme patient_id. Vérifier adulte, projection, indépendance, agrégation des trois lecteurs, droits d'évaluation. La sélection équilibrée n'est pas représentative de la prévalence. Si la preuve patient manque, maintenir Plan A bloqué et soumettre un avenant explicite, sans relâcher le code.
- Pour chaque périmètre membre/source/release/environnement réellement vérifié, compléter une copie du modèle `access_record_template.json` dans la liste `access_records.json`. Les 14 usages restent séparés ; evidence_ref et conditions_status=satisfied requis pour allowed. Les usages inconnus restent unknown. Les autorisations de partage, cloud, publication et poids ne sont jamais héritées. Les preuves privées restent hors Git. Le constructeur impose local_research, retention, derived_data et pour les lignes utilisables de développement training+evaluation, externe evaluation ; vérifier acquisition des lots et droits des dépendances également.
```powershell
code "$Inputs\access_records.json"
# Seulement après revue réelle de toutes les lignes, et si le registre n'existe pas :
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT registry --records "$Inputs\access_records.json" --confirm-reviewed
```
La compilation ne vérifie pas la réalité des licences. Ne pas fabriquer de dates, preuves, références ou autorisations.

## 3. Revue technique M1/M2 (sans refaire EDA)
- Mapping candidat : indices 0 absence d'anomalie annotée, 1 opacité cible, 2 autres anomalies. RSNA règles exactes `rsna_challenge_class_target_v1`; CheXpert `chexpert_candidate_ignore_support_devices_v1`. Vérifier règles exactes dans rsna.py, chexpert.py et plan_a_enrich.py ; ne pas assimiler consolidation/pneumonie à opacité, ni absence de mention à négatif. Support Devices seul est traité séparément ; vérifier équivalence et conflits. Exclusions antérieures maintenues.
- Recette exacte : `proposed_values.json`, candidate_transform_v1, minmax, letterbox, bilinéaire, 224x224, gris répété, ImageNet, brightness train [0.9,1.1], profils spécifiques aux sources. Vérifier parité Data/inférence et pas d'augmentation val/test. Ne pas transposer le profil RSNA à VinBigData.
- Split : 70/15/15, seed 42, groupes patient/étude/doublons. Proposition de tolérance 0.02 (2 points de pourcentage absolus), à approuver AVANT allocation. Aucune optimisation sur le test. Proposer mapping-v1, preprocess-v1, split-v1, à vérifier contre l'historique avant utilisation.
- Revue Ed25519 par l'équipe : intégrité/authenticité des fiches, pas preuve juridique ; clé privée séparée, autorité distincte et compte évaluateur. M3+évaluateur vérifient ACL réelles et refus de lecture du test avec compte M2. Ne pas partager de manifestes ni de clés privées. Les preuves d'indépendance et de droits individuels restent obligatoires.
```powershell
python scripts/l07_review_batch.py --inputs $Inputs status
# Une fois les trois revues techniques documentées (mapping/preprocess/split) :
python scripts/l07_review_batch.py --inputs $Inputs stage
```
Produit `technical_reviewed_draft/` sans écraser les snapshots actuels. Les YAML restent synthetic, real_execution_enabled=false, admissions externes et sources inchangées. Ce dossier n'est PAS une configuration prête à construire ; comparer et fusionner les champs approuvés dans les snapshots privés après revue. Le code n'atteste aucune preuve référencée.

## 4. Exécution après levée des réserves
Suivre le guide existant `docs/management/R01_L07_IMPLEMENTATION.md` sections 3–4 (commandes exactes et rôles) : finaliser les sources/releases/access_ref et provenance des assets, références et dates réelles, plafond stockage, avenant externe, versions, recette externe, commit propre et signatures. L07 exige approbation externe même pour la construction interne. Ne pas contourner. Les commandes de gel ne sont exécutables qu'après préparation des Silver interne/externe, revue indépendante et isolation effective. Le lecteur externe et le constructeur Silver externe automatique restent à développer : leur recette et les preuves patient doivent d'abord être établies. Le lot précédent sait importer 300 lignes Silver revues, pas les produire automatiquement.

## 5. Suivi et livraison
Ajouter au STATUS.md existant les preuves du terminal (83/83, versions et durée), revue en attente, aucun gel, aucun entraînement. Ajouter au DECISIONS.md la proposition Ed25519 et la tolérance seulement avec leur vrai statut, sans les déclarer validées par l'équipe. Ne pas pousser les fichiers privés. Après L07 complet : L08 validation réelle, puis L09 livraison unique. Ce complément n'est pas une livraison définitive.

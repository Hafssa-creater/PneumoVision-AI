# L07 — Lot technique Plan A multisource | 6 décembre 2026

**Statut : code d'intégration préparé, testé partiellement sur fixtures ; admission et gel réels NON acquis.** Ce document et le lot ne remplacent pas les contrats Data V1.1 / IA et API V1.2. Ils n'attribuent aucun droit, aucun diagnostic ni aucune validation scientifique. Plan A retenu, ChestDR exclu ; aucun repli B/C dans les scripts ajoutés.

## 1. Intégrer le lot (M1)

Depuis le dépôt Windows existant. Le ZIP est un **patch de code**, pas le dépôt complet ni un dataset. Aucun fichier existant n'est volontairement remplacé. Extraire hors dépôt, puis utiliser le script d'application qui refuse une base incompatible et toute collision différente. L'archive ne contient aucune radiographie, annotation individuelle, worklist, clé, preuve privée ni poids.

```powershell
# Depuis la racine de TON dépôt PneumoVision-AI
$Repo = (Get-Location).Path
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "$Repo\src"
$env:DATA_ROOT = "$Repo\data" # adapter seulement si ta racine privée est ailleurs
$Zip = "$HOME\Downloads\PneumoVision_L07_PlanA_Technical.zip"
$Lot = "$HOME\Downloads\PneumoVision_L07_PlanA_Technical"
Expand-Archive -LiteralPath $Zip -DestinationPath $Lot
powershell -NoProfile -ExecutionPolicy Bypass -File "$Lot\Apply-L07.ps1" -RepositoryRoot $Repo
python -m pytest tests/data tests/integration/test_data_pipeline.py -q
```

`Apply-L07.ps1` est à lire avant exécution. Le `Bypass` ne concerne que ce processus et ne modifie pas la politique système. Si le script refuse une empreinte, ne pas forcer : comparer le fichier à la copie de continuité et fusionner avec Git. Si le ZIP est ailleurs, adapter `$Zip`. Aucun téléchargement de données, réinstallation de PyTorch, EDA ou notebook supplémentaire.

### Fichiers ajoutés (pas de remplacement)

| Chemin dans le dépôt | Rôle |
|---|---|
| `src/pneumovision/data/plan_a_builder.py` | Contrôles droits, identité, schéma, allocations, écriture Parquet exclusive |
| `src/pneumovision/data/plan_a_enrich.py` | Enrichissement automatique RSNA/CheXpert à partir de worklist, annotations, métadonnées et preuves approuvées ; matérialisation des octets CheXpert |
| `src/pneumovision/data/plan_a_release.py` | Configs, registre, Gold candidat, gel, projection train/val |
| `src/pneumovision/data/plan_a_authority.py` | Vérification Ed25519, compte courant, expiration, refus après retrait de l'autorisation |
| `scripts/l07_local_inputs.py` | Modèles de fiches privées, compilation du registre réel, empreintes |
| `scripts/l07_sign_review.py` | Génération d'une clé d'autorité et signature après revue humaine réelle |
| `scripts/build_l07_plan_a.py` | Construction interne Bronze/Silver préparatoire |
| `scripts/import_l07_external.py` | Import contrôlé des 300 lignes Silver canoniques examinées par l'évaluateur |
| `scripts/freeze_plan_a.py` | `prepare`, `freeze`, `issue-view` (zone réservée uniquement) |
| `scripts/l07_train_val_loader.py` | Constructeur train/val et essai des formes, sans entraînement |
| `configs/evaluation.yaml` | Protocole candidat, reste pending |
| `tests/data/test_plan_a_l07.py` | Tests supplémentaires sur fixtures uniquement |
| `docs/management/R01_L07_IMPLEMENTATION.md` | Présente procédure |

Les modules `manifest_schema.py`, `release_io.py`, `final_allocation.py`, `real_dataset.py`, `candidate_transform.py`, `preprocessing.py`, les anciens scripts et les quatre notebooks restent inchangés. Les trois YAML historiques du dépôt restent en mode de travail. Les configurations opérationnelles sont des **snapshots privés**, à renseigner et approuver, pas des remplacements automatiques. Leur contenu versionné et hashé est lié à la release.

## 2. Installer uniquement le mécanisme d'autorité si nécessaire

Le choix technique Ed25519 est **une proposition de ce lot**, pas une décision d'équipe déjà ratifiée. Il évite `authorize=lambda ...: True`. Il utilise la bibliothèque `cryptography`, qui n'est pas attestée dans le lock Windows fourni. Vérifier sans réinstaller les autres dépendances :

```powershell
python -c "import cryptography; print(cryptography.__version__)"
```

Si le module manque, obtenir l'accord de l'équipe pour cette dépendance supplémentaire puis, uniquement dans la venv existante :

```powershell
python -m pip install cryptography
python -m pip check
python -m pytest tests/data/test_plan_a_l07.py -q
```

Vérifier/consigner la version réellement résolue dans le profil de dépendances de l'équipe ; ce lot ne modifie pas le lock. Une autre autorité indépendante peut être intégrée après revue. Le compte M2 ne doit jamais détenir la clé de signature. L'empreinte de la clé publique doit être obtenue et fixée via un canal de confiance distinct de la vue. Le dossier de publication des grants doit être protégé contre l'écriture de M2 ; retrait/expiration/révocation effectifs requis. Aucune signature ne prouve à elle seule la véracité des preuves ou l'isolation. Le code suppose le compte, la configuration et le canal d'autorité réellement maîtrisés ; il n'est pas un système d'identité institutionnel complet.

## 3. Une seule revue d'admission, avec les preuves réelles (local, hors Git)

Reprendre la fiche `docs/management/handoff_2026-12-06/03_REVUE_EQUIPE.md` déjà disponible dans l'archive de continuité. Ne pas refaire les audits précédents. M1/M2/M3 et l'évaluateur examinent les points encore ouverts. La sélection Kaggle VinBigData est issue de train et **n'est pas** le test consensus officiel VinDr : avenant explicite avant usage, données/labels externes jamais communiqués au développeur. Le protocole fourni impose patient vérifié et adulte AP/PA par prudence ; aucune exception exploratoire n'est implémentée. Si cette condition ne peut être établie pour VinBigData, Plan A reste bloqué ; l'avenant ne peut pas être fabriqué par le script.

Créer les modèles privés :

```powershell
$Inputs = Join-Path $env:DATA_ROOT 'metadata\audits\l07\local_inputs'
$Configs = Join-Path $Inputs 'configs'
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT init
notepad "$Inputs\access_record_template.json"
notepad "$Inputs\access_records.json"
notepad "$Inputs\admission.pending.json"
notepad "$Inputs\configs\data.yaml"
notepad "$Inputs\configs\labels.yaml"
notepad "$Inputs\configs\preprocess.yaml"
notepad "$Inputs\configs\evaluation.yaml"
```

Le fichier `access_records.json` est une liste vide à compléter avec des copies du modèle, une ligne par revue membre/source/release/environnement/périmètre. Documenter les 14 usages, les preuves et conditions. Une autorisation d'acquisition n'implique ni training, ni partage, ni diffusion. Inclure les dépendances RSNA, mapping NIH, CSV, les shards et annotations CheXpert, l'externe, les revues du compte réservé et du destinataire. Le script ne sait pas vérifier un DUA, ni vérifier une preuve extérieure par sa simple référence. `unknown` demeure bloqué. Ne pas remplacer un registre existant ; intégrer les nouvelles revues dans son historique selon le contrat avant de signer le digest de la version courante.

Si le registre n'existe pas et les lignes ont effectivement été revues :

```powershell
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT registry --records "$Inputs\access_records.json" --confirm-reviewed
```

Renseigner les snapshots privés avec les **valeurs approuvées** : `mode: real` et `real_execution_enabled: true` seulement après revue ; `plan: A`; sources RSNA/CheXpert/VinBigData admises avec release et access_ref, ChestDR excluded ; version et approval du split, tolérance numérique approuvée (jamais déduite des résultats test) ; `labels.approval`, `approval_ref`, ordre des classes et version de mapping ; `sources.rsna.approved_rule_id: rsna_challenge_class_target_v1`, `sources.chexpert.approved_rule_id: chexpert_candidate_ignore_support_devices_v1` uniquement si les règles de code exactes sont approuvées. Conserver états/incertitudes de CheXpert et règle Support Devices. `proposed_values.json` contient l'ordre et `SUPPORTED_RECIPE` exacts, pas une approbation. Reporter le profil interne approuvé dans `preprocess.real_recipe` ; `evaluation` doit décrire le profil externe réellement examiné, protocole, version, avenant et réserve. Ne pas présumer que le profil de décodage VinBigData égale RSNA. L'approbation externe et sa recette restent indispensables pour toute release A.

Dans `admission.pending.json` : toutes les références d'audit, versions, rôle/compte/environnement, plafond de matérialisation **total** (octets incluant objets CheXpert déjà extraits), preuves et refs de stockage, dates réelles d'acquisition. `assets` décrit chaque fichier de provenance et chaque shard, avec droits indépendants, `source_ref`, release exacte et `annotation_release` pour les annotations. `rsna_pixels` décrit le lot d'originaux. Le helper calcule les empreintes sans les inventer. Pour une exclusion supplémentaire justifiée, `extra_exclusions` mappe un `image_id` privé vers `{"reasons":["..."],"audit_ref":"..."}` ; ne pas retirer un ancien motif. Aucune liste privée à envoyer dans ChatGPT. La simulation et ses effectifs restent des candidats. Le code préserve les exclusions et rejette des divergences au lieu de les transformer en admission.

### Commit technique local avant la signature

La release doit référencer le commit réel du code. Ne pas pousser GitHub ici (L09). Inspecter l'état local et les fichiers ajoutés ; ajouter explicitement les chemins du lot, jamais `git add .` :

```powershell
git status --short
git add -- src/pneumovision/data/plan_a_builder.py src/pneumovision/data/plan_a_enrich.py src/pneumovision/data/plan_a_release.py src/pneumovision/data/plan_a_authority.py scripts/l07_local_inputs.py scripts/l07_sign_review.py scripts/build_l07_plan_a.py scripts/import_l07_external.py scripts/freeze_plan_a.py scripts/l07_train_val_loader.py configs/evaluation.yaml tests/data/test_plan_a_l07.py docs/management/R01_L07_IMPLEMENTATION.md
git diff --cached --stat
git diff --cached --name-only
git commit -m "Implement conditional Plan A L07 assembly and authorization"
git rev-parse HEAD
```

Si des modifications antérieures dans `src`, `scripts` ou `configs` existent encore, les revoir et les committer séparément avant de signer. Les scripts d'assemblage refusent du code non committé dans ces chemins. Pas de commit de données, d'annotations, de clé, de manifeste ou de fichier privé. Le snapshot de configurations doit rester sous `DATA_ROOT` privé.

## 4. Autorité indépendante : signatures et commandes d'assemblage

Toutes les commandes ci-dessous sont à exécuter par les rôles habilités, dans les zones appropriées, **après** obtention des preuves. Les étapes produisent des états intermédiaires privés, pas des livraisons multiples. Le choix de la release et des versions est à consigner dans les fiches ; par exemple, une chaîne de version non clinique cohérente peut être proposée, mais aucune version n'est ratifiée par ce fichier. Ne pas signer des modèles vides ou inventer `approved`, `issued_at`, `expires_at`, `audit_refs`. Les références doivent être vérifiables localement. Les approbations sont émises pour le compte qui exécute la commande, vérifié par le code. L'évaluateur doit garder tous les accès externes et la zone Gold globale séparés de M2.

**Évaluateur/autorité :** provisionner un dossier privé hors dépôt, ACL restrictives ; si aucune autorité Ed25519 n'existe, créer une paire une seule fois sous ce compte. Les variables de chemin ci-dessous sont à adapter à cette zone réellement protégée (ne pas créer de clé dans Downloads, Git ou un dossier partagé ouvert). Le script demande une phrase secrète.

```powershell
# Dans la session de l'autorité, remplacer par SES chemins privés réels.
$AuthorityDir = Read-Host 'Dossier privé de l autorité (hors dépôt, ACL vérifiées)'
$PrivateKey = Join-Path $AuthorityDir 'l07_authority_private.pem'
$PublicKey = Join-Path $AuthorityDir 'l07_authority_public.pem'
python scripts/l07_sign_review.py keygen --private $PrivateKey --public $PublicKey
(Get-FileHash -Algorithm SHA256 -LiteralPath $PublicKey).Hash.ToLowerInvariant()
```

La clé publique et son empreinte sont remises au compte autorisé par un canal indépendant. La clé privée reste chez l'autorité. Dans les sessions M1/évaluateur/M2, renseigner `$PublicKey` avec le chemin de la clé publique de confiance et `$Fingerprint` avec son empreinte vérifiée indépendamment, pas avec un hash calculé sur un fichier reçu sans vérification d'identité. Les `receipt` signés restent dans la zone privée. Renseigner `$Inputs` et `$Configs` en fonction de la zone réservée réelle. Le registre doit inclure des revues courantes du compte exécutant chaque commande ; si la zone réservée diffère, utiliser les montages et références approuvés, ne pas recopier les données.

### A. Construction interne M1

Après revue et avant signature, calcul des empreintes (aucune preuve d'autorisation n'est créée par cette commande) :

```powershell
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT fingerprint --input "$Inputs\admission.pending.json" --output "$Inputs\admission.review.json" --config-dir $Configs --confirm-authorized-read
```

L'autorité examine les champs et empreintes, finalise **uniquement** les états réellement approuvés, dates UTC et références, puis signe :

```powershell
notepad "$Inputs\admission.review.json"
python scripts/l07_sign_review.py sign --private $PrivateKey --input "$Inputs\admission.review.json" --output "$Inputs\admission.signed.json" --confirm-reviewed
```

M1 reçoit la fiche signée puis :

```powershell
python scripts/build_l07_plan_a.py --data-root $env:DATA_ROOT --approval "$Inputs\admission.signed.json" --public-key $PublicKey --fingerprint $Fingerprint --config-dir $Configs
```

Utilise la worklist v2 attendue SHA-256 `e7813c7a10708ee174b33215bebe98df7279f1adabd6554776202f09586fd63d` et sa clé HMAC originale. 26 684 + 1 803 occurrences attendues. Lecture des sources et contrôles de provenance obligatoires. Les pixels RSNA sont relus seulement pour les champs canoniques absents et la vérification de l'empreinte, non pour refaire une sélection EDA. Les octets CheXpert sont extraits en petits lots, avec HMAC, clé train, hash de l'objet, vérification du profil, conservation sans réencodage, pas d'écrasement. Les images déjà matérialisées sont revérifiées ; aucune suppression automatique. Les 25 544 candidats ne deviennent pas nécessairement 25 544 admissibles. Les tableaux internes sont écrits dans `metadata/audits/l07/<release>/internal_bronze.parquet`, `internal_silver.parquet` et `internal_build.json`. Ces artefacts sont privés et ne constituent pas Gold.

### B. Admission externe par l'évaluateur (pas par M2)

**Limite importante de ce lot :** il n'existe pas dans l'archive de métadonnées individuelles/annotations externes ni de mapping, de recette et d'avenant authentifiés. Le constructeur automatique de Silver externe à partir de VinBigData n'est donc pas livré comme une transformation confirmée. Le script `import_l07_external.py` accepte une liste JSON de **300 lignes Silver canoniques examinées par l'évaluateur**, champs exacts Data V1.1 ; il contrôle la sélection d'origine, les 300 noms d'objets, les versions, droits, preuves, identité, tailles et hashes. Les champs manquants doivent être établis ou les cas exclus, jamais inventés. L'évaluateur doit produire ce fichier privé depuis les annotations et métadonnées réelles en suivant l'avenant, renseigner `acquired_at` en UTC, `source: vinbigdata` seulement si l'avenant autorise cet identifiant, les 300 occurrences y compris les exclusions. Les images doivent être placées, sans copie inutile, sous `bronze/vinbigdata/<source_release>/` après revue de droits/rétention ; le script n'effectue pas ce déplacement. Il ne doit pas y avoir de correspondances externes accessibles à M2. Utiliser le contrat `data_schema.md` §§4–8 et `manifest_schema.schemas()['silver']` pour la structure. Les patients non vérifiables restent exclus ; si cela empêche les trois classes externes, arrêt. Aucun test externe évalué sur un modèle ici.

Dans la session évaluateur, adapter `$ExternalInput` au vrai fichier JSON privé, compléter la fiche `plan_a_external_import.pending.json`, l'horodater et la signer uniquement après la revue :

```powershell
$ExternalInput = Read-Host 'Chemin du fichier Silver externe réellement revu (privé)'
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT fingerprint --input "$Inputs\plan_a_external_import.pending.json" --output "$Inputs\external.review.json" --config-dir $Configs --external-input $ExternalInput --confirm-authorized-read
notepad "$Inputs\external.review.json"
python scripts/l07_sign_review.py sign --private $PrivateKey --input "$Inputs\external.review.json" --output "$Inputs\external.signed.json" --confirm-reviewed
python scripts/import_l07_external.py --data-root $env:DATA_ROOT --approval "$Inputs\external.signed.json" --public-key $PublicKey --fingerprint $Fingerprint --config-dir $Configs --reviewed-input $ExternalInput
```

Le résultat `external_silver.parquet` est en zone réservée. Ne pas envoyer de fichier, de statistiques externes par classe, de chemin individuel ou de hash du test au développement. Le gel n'est pas autorisé si la preuve d'indépendance, les groupes, les droits ou la recette externe manquent. Le lot ne fournit pas le lecteur de test externe (la recette reste à confirmer et l'autorisation d'évaluation doit être émise après gel du modèle).

### C. Construction définitive des manifestes et du splitting (évaluateur habilité)

Compléter chaque fiche avec **les mêmes versions**, les preuves et le compte de la zone réservée. Chaque signature lie les fichiers exacts au contrôle. Le rôle d'autorité est distinct du rôle consommateur. Préparer une seule allocation réelle, sans utiliser les performances test. La tolérance 70/15/15 doit être approuvée avant allocation. Le code impose 42, groupes patient/étude/doublon/hash, couverture de classes et des deux sources dans les trois partitions internes, test externe séparé. La politique est volontairement conservatrice : une collision interne/externe même exclue bloque et nécessite une décision d'audit indépendante ; aucune exclusion automatique d'un cas réservé en fonction du label test.

```powershell
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT fingerprint --input "$Inputs\plan_a_prepare_release.pending.json" --output "$Inputs\prepare.review.json" --config-dir $Configs --confirm-authorized-read
notepad "$Inputs\prepare.review.json"
python scripts/l07_sign_review.py sign --private $PrivateKey --input "$Inputs\prepare.review.json" --output "$Inputs\prepare.signed.json" --confirm-reviewed
python scripts/freeze_plan_a.py prepare --data-root $env:DATA_ROOT --approval "$Inputs\prepare.signed.json" --public-key $PublicKey --fingerprint $Fingerprint --config-dir $Configs
```

Crée les tables canoniques globales privées `metadata/bronze_inventory.parquet`, `silver/manifests/<silver_revision>/manifest.parquet` et le Gold `candidate_gold` dans `metadata/audits/l07/<release>/`, **status draft**. N'écrase aucune table existante. L'évaluateur vérifie intégrité, isolation, droits et rapprochements réellement effectués, et attribue le contrôle final à l'allocation exacte. Le groupe de développement ne reçoit ni ces manifestes ni les effectifs réservés. Si les fichiers existent déjà ou le système s'arrête pendant une publication, ne pas effacer manuellement des originaux ; examiner l'audit et restaurer la cohérence des seuls artefacts non gelés après revue. Le writer utilise des liens durs exclusifs sur un système de fichiers local compatible (NTFS attendu sous Windows), pas un partage réseau non approuvé. Pas de garantie d'atomicité multi-fichiers en cas de coupure brutale de la machine ; le lot refuse ensuite les collisions.

### D. Gel effectif (évaluateur)

Les ACL de la zone Gold, des pixels réservés, des inventaires, caches, annotations et logs doivent être réellement configurées et testées **avec le compte M2**. `gitignore`, un hash ou `external_test_locked` ne sont pas une ACL. Ne pas appliquer des ACL Windows génériques sans connaître les comptes, les héritages, la politique locale et le propriétaire ; cela pourrait verrouiller l'accès légitime. M3 documente la procédure effective, refus d'accès et droits du destinataire. Les preuves ne sont pas dans cette archive. En cas de doute, ne pas signer le gel. Les approbations finales doivent être authentiques.

```powershell
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT fingerprint --input "$Inputs\plan_a_freeze.pending.json" --output "$Inputs\freeze.review.json" --config-dir $Configs --confirm-authorized-read
notepad "$Inputs\freeze.review.json"
python scripts/l07_sign_review.py sign --private $PrivateKey --input "$Inputs\freeze.review.json" --output "$Inputs\freeze.signed.json" --confirm-reviewed
python scripts/freeze_plan_a.py freeze --data-root $env:DATA_ROOT --approval "$Inputs\freeze.signed.json" --public-key $PublicKey --fingerprint $Fingerprint --config-dir $Configs
```

Produit `gold/<dataset_release_id>/manifest.parquet`, `external_manifest.parquet`, `release.json` et `checksums.sha256`. `status=frozen` uniquement à cette étape, si contrôles et revue indépendants passent. Le code vérifie les données sources et les snapshots, et contrôle la réallocation déterministe. La lecture seule applicative n'est pas une garantie d'immuabilité contre un administrateur. Préserver les fichiers privés et les configurations exactes ; aucune réécriture de la release. Un gel ne suffit pas à autoriser le compte M2 ni une évaluation finale du modèle.

### E. Vue train/validation et autorisation de M2

L'évaluateur vérifie les empreintes globales, l'appartenance et l'exhaustivité. Avec la preuve de droits individuels et les ACL effectives, compléter la fiche d'émission ; utiliser un `view_id` versionné et une référence d'autorisation réelle :

```powershell
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT fingerprint --input "$Inputs\plan_a_issue_view.pending.json" --output "$Inputs\view.review.json" --config-dir $Configs --confirm-authorized-read
notepad "$Inputs\view.review.json"
python scripts/l07_sign_review.py sign --private $PrivateKey --input "$Inputs\view.review.json" --output "$Inputs\view.signed.json" --confirm-reviewed
python scripts/freeze_plan_a.py issue-view --data-root $env:DATA_ROOT --approval "$Inputs\view.signed.json" --public-key $PublicKey --fingerprint $Fingerprint --config-dir $Configs
```

La vue est écrite sous `metadata/audits/l07/<release>/views/<view_id>/train_val.parquet` et `attestation.json`. Elle ne contient ni hash global, ni test, ni patient/study ID, ni label brut. Le compte d'entraînement ne reçoit que cette vue, l'attestation et les configurations labels/preprocess autorisées, ainsi que les accès nécessaires aux seuls originaux train/val. Le chemin de la vue peut être monté en lecture seule sur le compte M2. L'attestation est liée à un **grant** signé distinct, scoped au compte M2, à l'environnement, au membre, à la release, aux deux splits et à une date d'expiration réelle. L'autorité renseigne la fiche `train_view_access.pending.json`, pas M2 :

```powershell
$ReleaseId = Read-Host 'Identifiant réel de la release gelée'
$ViewId = Read-Host 'Identifiant réel de la vue émise'
$View = Join-Path $env:DATA_ROOT "metadata\audits\l07\$ReleaseId\views\$ViewId"
python scripts/l07_local_inputs.py --data-root $env:DATA_ROOT fingerprint --input "$Inputs\train_view_access.pending.json" --output "$Inputs\grant.review.json" --attestation "$View\attestation.json" --confirm-authorized-read
notepad "$Inputs\grant.review.json"
python scripts/l07_sign_review.py sign --private $PrivateKey --input "$Inputs\grant.review.json" --output "$AuthorityDir\train_view_access.signed.json" --confirm-reviewed
```

Le grant est publié dans un canal/dossier autorisé en lecture seule pour M2 et contrôlé en écriture par l'autorité. Ne jamais remettre la clé privée. L'autorité retire immédiatement le grant courant en cas de révocation ; l'ancien grant ne doit pas rester accessible comme chemin de substitution. La date limite est vérifiée à chaque échantillon. En environnement compromis, ces garde-fous applicatifs ne remplacent pas la sécurité de l'hôte. Les droits sont à revalider au renouvellement ; les ACL effectives doivent toujours s'appliquer.

### F. Dataset et DataLoaders (M2, uniquement après émission autorisée)

Dans la session M2, les variables suivantes désignent les vrais chemins/identifiants autorisés, **pas** le dossier réservé de l'évaluateur :

```powershell
$View = Read-Host 'Dossier de la vue train-val autorisée'
$Mapping = Read-Host 'Snapshot labels.yaml autorisé'
$Preprocess = Read-Host 'Snapshot preprocess.yaml autorisé'
$Grant = Read-Host 'Grant signé courant (lecture seule)'
$EnvironmentRef = Read-Host 'Référence exacte de l environnement autorisé'
python scripts/l07_train_val_loader.py --view-dir $View --mapping-path $Mapping --preprocess-path $Preprocess --data-root $env:DATA_ROOT --public-key $PublicKey --fingerprint $Fingerprint --grant-path $Grant --environment-ref $EnvironmentRef --batch-size 4
```

Exercice opérationnel de forme seulement ; aucun forward, loss, entraînement ni évaluation de test. Le loader existant vérifie chaque original au chargement. Sortie attendue par contrat, non mesurée ici : `images [B,3,224,224] float32 CPU`, `targets [B] int64 CPU`, sept clés metadata ; B=4 au maximum dans cet essai. Train mélangé et luminosité uniquement train ; val déterministe, pas de drop_last. Cette commande ne constitue pas L08 complet.

## 5. Résultats de vérification de ce lot et limites

- Archive fournie : 127 fichiers, CRC sans erreur ; 126 empreintes de l'inventaire conformes. Aucun original ni registre privé dans l'archive. Les quatre notebooks présents, aucune sortie de cellule enregistrée. Les effectifs et les 69 tests Windows sont des preuves rapportées dans le dossier de continuité, pas réexécutées sur données réelles ici.
- Suite consolidée dans l'environnement de préparation : **80 passed, 3 skipped** (PyArrow absent, pydicom absent pour les parcours DICOM). 83 tests collectés au total, dont 14 ajoutés. Les 13 nouveaux cas exécutés incluent allocation groupée, absence de repli, collisions, couverture externe, motifs, chemins, droits et signature/révocation. Le test Arrow ajouté et deux anciens tests conditionnels sont ignorés. Aucune exécution réelle de l'enrichissement, du gel, des ACL Windows, de la matérialisation ou du loader réel. Les tests synthétiques ne certifient pas la validité juridique, médicale ou opérationnelle.
- Ce lot **n'est pas une release finale** : la production automatique de Silver externe à partir des annotations privées et le lecteur de test externe ne sont pas achevés ; importateur conditionnel livré. L'avenant VinBigData et les vrais droits, dates, approbations, provenance, indépendance et ACL manquent. Les éventuels profils externes non supportés ne sont pas admis automatiquement. Les références et les signatures ne remplacent pas les preuves. L'absence de doublons exacts observée précédemment ne prouve pas l'absence de doublons proches ni l'indépendance patient.
- Certaines fonctions ont des branches I/O non testées ici, notamment le roundtrip complet Parquet et les chemins Windows ; exécuter localement les tests et corriger toute divergence avant promotion. Les politiques sont conservatrices : pas de cas patient non vérifié, pas de collision externe même exclue, pas de remplacement d'inventaire existant. Le plafond 100 Go et les permissions sont à établir localement ; le budget signé de matérialisation ne mesure pas tout le PC.
- L07 code préparé sous réserves ; L07 opérationnel **non validé**. L08 et L09 non commencés par ce lot. Aucun entraînement. Ne pas donner aux collègues une release annoncée comme définitive avant validation.

## 6. Ajouts à fusionner dans les registres locaux après vérification

**DECISIONS.md :** décision de la porteuse du 06/12/2026, Plan A exclusivement et livraison unique ; ChestDR exclu ; aucune bascule implicite ; 38 décisions historiques préservées. Nouvelle proposition à ratifier : autorité Ed25519 locale à clé privée séparée et grant signé expirant, snapshot de configs privées, publication exclusive des tables. Cette proposition ne modifie pas l'ordre des classes ou les contrats. Avenant externe et admission toujours ouverts.

**STATUS.md :** code L07 partiel : constructeur interne, contrôles de droits, import externe conditionnel, Gold/gel/vues et intégration du lecteur. Test dans environnement de préparation 80 réussis, 3 ignorés ; tests Windows du lot non attestés. Aucune donnée réelle lue, aucune release ni entraînement. L07 bloqué sur preuves authentiques, externe canonique et ACL, puis exécution locale. Ne pas écraser les registres actuels ; conserver l'historique, intégrer ces ajouts une fois comparés au dépôt. L09 fera le commit/push de livraison finale après validation opérationnelle.

**Prochaine action immédiate :** appliquer le lot, lancer une seule suite de tests, puis transmettre seulement le résultat agrégé (PASS/FAIL/SKIP et erreur expurgée). Ne pas envoyer d'image, de worklist, de clé, de registre signé ni de fichier externe. Valider ce lot avant d'enchaîner L08. L09 n'est pas autorisé à publier des données non approuvées.

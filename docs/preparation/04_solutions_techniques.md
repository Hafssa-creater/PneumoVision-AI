# 04 — Comparaison et sélection des solutions techniques | PneumoVision AI

**Version :** V1.1 finale — validée sur le plan documentaire le 27 novembre 2026  
**Date de veille :** 27 novembre 2026  
**Chemin cible Git :** `docs/preparation/04_solutions_techniques.md`  
**Phase :** préparation — étape 4 sur 11 (étape 0 initiale exclue du décompte).  
**Statut de preuve :** recherche documentaire et comparaison ; aucune installation, vérification de machine, téléchargement, exécution, entraînement ni déploiement.

## 0. Lecture prioritaire : documents, versions et contradictions

| Référence demandée | Document effectivement consulté | État / limite |
|---|---|---|
| `PROJECT_INSTRUCTIONS.md` | Fichier fourni | Disponible ; méthode et sécurité conservées |
| `PneumoVision_AI_Dossier_de_conception_V3.pdf` | PDF V3 du 27/11/2026, 13 pages | Disponible ; référence d'intention, pas preuve de réalisation |
| `DECISIONS.md` | Copie fournie | **Ancienne** : D01–D10 indiquées « retenu en discussion », sans A02-01–07 ni décisions étape 3 |
| `STATUS.md` | Copie fournie | **Ancienne** : présente l'étape 1 comme non validée |
| `00_roadmap.md` | Copie fournie | Disponible ; critère étape 4 « modèles, versions, coûts, ressources justifiés » |
| `docs/preparation/01_conception_fonctionnelle.md` | Copie `01_conception_fonctionnelle.md` fournie | **Ancienne** : « proposition à valider » ; **V1.1 finale Git non accessible** |
| `docs/preparation/02_architecture_technique.md` | **V1.1 finale** retrouvée et lue dans la bibliothèque ChatGPT | Validée explicitement le 27/11 ; non présente comme fichier local monté |
| `docs/preparation/03_catalogue_datasets.md` | **V1.1 finale** retrouvée et lue dans la bibliothèque ChatGPT | Validée documentairement le 27/11 ; non présente comme fichier local monté |

**Écarts sans arbitrage silencieux :** (a) l'ancien F01 exige DICOM UI P0 et F02 réglages d'affichage P0 ; l'architecture V1.1 précise **PNG/JPEG P0, zoom/prévisualisation P0, DICOM UI P1 et réglages avancés P1**, tandis que le **décodage DICOM pipeline Data demeure nécessaire**. Si la vraie conception V1.1 conserve les anciennes priorités, un avenant validé est requis. (b) L'ancien registre d'état ne reflète pas les validations explicites ; **ne pas écraser les versions Git**. (c) Le dossier V3 décrit Gold comme « images préparées » ; l'architecture V1.1 fait autorité pour le budget : **Gold logique, manifestes et transformations à la demande**, pas de duplication systématique. (d) Le dossier V3 associe parfois 14 jours à l'ensemble de l'effort ; la date exacte de démarrage de ces 14 jours reste à statuer à l'étape 8. (e) Certaines annotations et droits restent inconclusifs, sans modification des décisions précédentes.

**Action de synchronisation** (hors arbitrage de cette étape) : demander les copies Git authentiques `01_conception_fonctionnelle.md` V1.1, `DECISIONS.md` et `STATUS.md`, puis comparer et fusionner sous contrôle. Les fichiers bibliothèque V1.1 doivent également être replacés dans le dépôt si absents. Aucun document validé n'est recréé ici.

### 0.1 Décisions antérieures conservées

- **D01–D10** : prototype CXR non clinique ; 3 personnes/14 jours ; RSNA principal ; 3 catégories **provisoires** ; Bronze/Silver/Gold léger ; CNN et DenseNet121/fine-tuning/Grad-CAM ; React/Vite/TypeScript/Tailwind/FastAPI/Docker ; MLflow/DVC/Cornerstone3D facultatifs ; responsabilités Data/IA/Full Stack ; confidentialité et droits impératifs.
- **A02-01** monolithe modulaire avec pipeline Data/entraînement/évaluation hors ligne ; **A02-02** frontend statique/proxy + FastAPI/PyTorch avec inférence synchrone bornée, sans queue ni base MVP ; **A02-03** artefact IA immuable, configuration/preprocessing/métriques/provenance/hashes ; **A02-04** mise en ligne prioritaire *conditionnelle*, secours Docker local obligatoire ; **A02-05** externe indépendant gelé, non utilisé pour l'optimisation ; **A02-06** mocks visibles en développement, interdits en release et aucune métrique fictive ; **A02-07** contrats Data/IA/API provisoires, version finale à définir ultérieurement.
- **Étape 3 V1.1, sans attribuer de nouveaux identifiants** : **Plan A** RSNA + sous-ensemble CheXpert compatible en développement, VinDr-CXR v1.0.0 **entièrement réservé**, partition test consensus envisagée ; **Plan B** RSNA seul en développement avec VinDr entièrement réservé pour une éventuelle validation externe, si CheXpert échoue mais VinDr est accessible et compatible ; les autres alternatives (notamment PadChest-GR) exigent une décision distincte après audit, sans réaffecter VinDr ; **Plan C** mono-source RSNA si blocage, généralisation externe **non démontrée** et validation externe différée. Le repli Plan C n'autorise pas à renommer arbitrairement les catégories. Des sources alternatives ne deviennent jamais automatiquement le test externe.
- **Priorités opérationnelles de l'architecture** : 100 Go **plafond cible local total**, une copie Bronze des originaux admissibles ; Silver/Gold sous forme de références/manifestes Parquet ; prétraitement à la lecture ; image web PNG/JPEG et zoom simple P0 ; DICOM UI et réglages avancés P1 ; première mise en ligne seulement si droits/sécurité/ressources le permettent.

**Légende :** **[OFF]** capacité ou règle vérifiée dans une documentation officielle référencée au 27/11/2026 ; **[REC]** recommandation d’ingénierie ; les orientations T04 sont validées documentairement, les détails techniques restent à vérifier ; **[COND]** dépendance à l'accès/à un test/à une autorisation ; **[EST]** budget ou ordre de grandeur calculé non mesuré ; **[TEST]** vérification explicitement reportée ; **[OPT]** extension. **« Version documentée » ne veut pas dire version installée ni paire testée.**

## 1. Objectifs et méthode de sélection

Choisir une pile **sobre, reproductible, apprenable par trois personnes et suffisamment modulaire** pour Data → IA → API → UI → Docker, sans complexité industrielle prématurée. Priorités dans l'ordre : conformité et validité scientifique > cohérence des contrats > faisabilité 14 jours/100 Go > documentation officielle > ergonomie et coût > nouveautés. Le code sera gelé ultérieurement avec lockfiles et hashes ; **ce document n'installe ni ne gèle des dépendances réellement résolues**.

Dans les tableaux : **charge** indique surtout RAM/CPU/VRAM/disque ; **coût logiciel** signifie tarif de licence ou d'usage, et n'inclut pas le cloud ; les **licences indicatives** sont celles des projets logiciels et doivent être revérifiées sur la release exacte (dépendances transitives comprises). Tous les composants destinés à traiter des données médicales restent privés sauf autorisation par source et usage. Référence générale [R01–R09].

## 2. A — Medical Data Engineering (M1)

| Solution / rôle | Alternatives comparées, avantages et limites | Charge / coût / licence indicative | Recommandation et statut | Vérification future |
|---|---|---|---|---|
| **Python 3.12.x** pour ingestion et IA | 3.11 mature ; 3.13/3.14 plus récentes mais wheels/codec spécifiques à confirmer. 3.12 équilibre compatibilité et maintenance ; ne pas employer le Python système global. | CPU/RAM faibles pour langage ; gratuit, PSF | **[REC] 3.12**, branche patch stable et commune Data/IA/API, choisie pour réduire les incompatibilités, pas parce qu'elle est la plus récente [R01,R02] | Vérifier wheels Windows/Linux des *versions exactes*, surtout PyTorch, GDAL éventuel et codecs |
| **NumPy** tableau pixels et calcul | PyTorch tensors (calculs modèles) ; pas de remplaçant complet pour métadonnées. Interop coûte parfois copie RAM. | Faible à modérée ; BSD | **MVP** ; version compatible avec codec, PyTorch et pandas | dtype 8/16 bits, endianness, copies, 1/3 canaux |
| **Pandas** EDA et tables de petite/moyenne taille | Polars plus rapide/lazy, complexité supplémentaire ; SQL/DB inutile MVP. | RAM peut grimper sur très grands tableaux ; BSD | **MVP** pour QA et statistiques de manifestes, sans images binaires | mémoire sur corpus et types nullable |
| **PyArrow + Apache Parquet** manifestes Bronze/Silver/Gold | CSV universel mais sans schéma typé, JSONL souple mais lourd ; DuckDB peut interroger des Parquet en complément [OPT]. | Données colonnes compactes ; Apache-2.0 (PyArrow), Parquet standard ouvert | **MVP** Parquet pour métadonnées et splits, CSV pour inspection autorisée ; pas de pixels en Parquet [R03] | types listes/nullable, compatibilité chemin relatif, lecture inter-OS, hash et schéma |
| **pydicom 3.0.x**, métadonnées et décodage | SimpleITK/GDCM moins simple et peuvent ajouter binaires. `pixel_array` exige des plugins selon la Transfer Syntax. | Décodage 16-bit mémoire ; gratuit, MIT (pydicom) | **MVP Data** ; **pas automatiquement DICOM UI P0** [R04,R05] | inventaire TransferSyntaxUID ; MONOCHROME1/2, rescale/window, inversion, multiframe, pixels et anonymisation séparée |
| **Pillow** JPEG/PNG, resize contrôlé | **OpenCV** offre CLAHE/traitements avancés, mais dépendances plus lourdes et comportement BGR ; scikit-image pour métriques [OPT]. | Pillow léger ; OpenCV plus lourd ; licences open source à vérifier par build | **MVP Pillow + NumPy**, **OpenCV headless [COND]** pour algorithme QA/affichage vraiment nécessaire ; ne pas transformer librement la dynamique des pixels | mêmes interpolations, profondeur de bits, orientation, affichage ≠ entrée modèle |
| **Codecs DICOM** `pylibjpeg`, `pylibjpeg-libjpeg`, `pylibjpeg-openjpeg`, `pyjpegls`, Pillow ; **GDCM** en secours | Chaque plugin ne couvre qu'un sous-ensemble JPEG, JPEG-LS, JPEG2000, RLE ; GDCM peut être difficile sous Windows. | Binaires supplémentaires, RAM/ABI et licences propres aux projets | **[COND]** ne retenir que les plugins requis par l'inventaire des syntaxes, pas une installation aveugle ; voir table pydicom [R05] | matrice codec × syntaxe × OS × version × image autorisée ; refus explicite si décodage impossible |
| **QA/EDA** `hashlib` SHA-256, Pandas, matplotlib, perceptual hash (`ImageHash` [COND]) | SHA-256 détecte identiques octet-à-octet ; hashes pixels détectent conversions exactes ; pHash signale proches **sans prouver** même patient ; revue humaine nécessaire. Pandera ou Great Expectations lourds pour 14 j. | Hash CPU/I/O linéaire ; hachage perceptuel et paires coûteux ; outils OSS | **MVP** SHA-256 + manifeste de contrôles de schéma/types/groupes ; pHash sélectif en audit si justifié ; pas de déduplication silencieuse | faux positifs, collisions organisationnelles, contrôles cross-source sans fuite, absence d'ID patient et journal de décisions |
| **Stockage léger** fichiers privés + Parquet + Git pour schémas/config | Base PostgreSQL, MinIO, DVC : gestion additionnelle injustifiée ici. Stockage objet [COND] uniquement si autorisé. | 100 Go local cible ; aucun logiciel payant requis | **MVP** Bronze original unique ; Silver/Gold logiques ; `source_sha256`, `mapping_version`, `split_version`, manifestes hashés ; cache limité | compte d'espace y compris ZIP, Docker, environnements, droits, cache et séparation des sources |

**DICOM — garde-fou scientifique :** transformer correctement valeurs brutes et VOI window/photométrie avant l'entrée au modèle ; fixer la recette, ne pas conclure qu'un aperçu visuellement correct implique pixels corrects. La suppression de tags ne prouve pas l'absence de données identifiantes dans l'image. Aucune donnée de patients ne doit être jointe à ChatGPT. [R04,R05]

## 3. B — Medical Artificial Intelligence (M2)

| Solution / rôle | Comparaison et compromis | Charge / licence et coût logiciel | Décision proposée / test |
|---|---|---|---|
| **PyTorch + torchvision** réseau, datasets, poids et transforms | TensorFlow/Keras : alternative crédible mais rupture du contrat et double apprentissage ; MONAI spécialisé en imagerie médicale mais dépendances et abstractions supplémentaires. | CPU et GPU CUDA selon build ; open source BSD-like ; GPU payant si loué | **MVP [REC]**, couple release explicitement compatible ; **ne pas choisir indépendamment les numéros** [R02,R06] |
| **CNN baseline maison**, 3 blocs Conv/ReLU/Pool, pooling global, sortie 3 logits conditionnelle | Classifieur linéaire seul trop faible comme comparaison CNN ; ResNet18 baseline possible mais confond analyse architecture/transfert. | Moins de VRAM que DenseNet en principe, à mesurer | **MVP** témoin, mêmes splits/critères, architecture/dimensions à spécifier en G05 |
| **DenseNet121 préentraîné ImageNet** + tête `Linear(1024,3)` | ResNet18 plus légère ; EfficientNet-B0 alternative P2 ; DenseNet répond au dossier V3 ; préentraînement ImageNet ≠ preuve de transfert médical. | ~8 M paramètres pour modèle de classification original selon torchvision ; VRAM entraînement dépend batch/activations | **MVP**, `DenseNet121_Weights.IMAGENET1K_V1` **nommé explicitement** et provenance des poids ; ne pas utiliser `DEFAULT` implicitement [R06] |
| **Extraction gelée puis fine-tuning du dernier bloc** | Fine-tuning complet plus souple mais coûteux ; modèle gelé seul peut sous-adapter. | Gel réduit gradients mémoire ; dernier bloc demande VRAM | **MVP** E2 puis E3 ; apprentissage différencié, choix sur validation seulement |
| **Transforms `torchvision` + `Dataset`/`DataLoader`** | Albumentations pratique mais compatibilité/version additionnelles ; MONAI transforms médicales très utiles mais [OPT]. | `num_workers` Windows implique processus et duplication mémoire potentielle ; caches bornés | **MVP** conversion DICOM contrôlée, resize 224², canal gris → 3, normalisation explicitement versionnée, batch variable ; éviter flip horizontal automatique (latéralité, marqueurs) [R07] |
| **Loss `CrossEntropyLoss`, AdamW** | BCEWithLogitsLoss si multilabel **uniquement après nouvelle validation** ; SGD/momentum en étude secondaire ; Focal loss [OPT] complexifie l'interprétation. | GPU/CPU natifs ; coût nul | **MVP conditionnel** à exclusivité vérifiée des trois catégories ; démarrer LR tête `1e-3`, dernier bloc `1e-4`, batch 16 **hypothèses à tuner sur validation**, pas hyperparamètres validés |
| **Déséquilibre** pondération CE **ou** WeightedRandomSampler / sous-échantillonnage train | Combiner les deux sans analyse amplifie des rares labels ; mixup/cutmix discutable pour images médicales. | Sampler peu coûteux ; déséquilibre risque biais | **MVP** mesurer distribution d'abord ; choisir une seule stratégie selon train ; validation/test à prévalences intactes ; métriques macro et par classe |
| **scikit-learn** métriques, matrice confusion, F1 macro, ROC-AUC OvR si possible, calibration | TorchMetrics utile mais dépendance de plus ; confusion matrix manuelle favorise bugs. | CPU/RAM modérés ; BSD | **MVP**, provenance des résultats, effectifs, IC patient si faisable ; ne pas calculer AUC si classe absente [R08] |
| **Grad-CAM** par autograd et hooks sur couche convolutionnelle DenseNet | Captum ou `pytorch-grad-cam` simplifient mais ajoutent dépendances ; intégration native réduit dépendances, augmente exigence de tests. | Backward nécessaire, latence et RAM supérieures à prédiction simple | **MVP** implémentation minimale expliquée et testée, ou librairie spécialisée **après revue licence et sortie** ; alignement avec crop/resize, carte non validée comme localisation [R09] |
| **Checkpoint `state_dict` + JSON config**, hashes SHA-256 | Sérialiser objet Python complet est fragile et chargé en risques de désérialisation ; TorchScript/ONNX pas nécessaire pour MVP. `safetensors` [OPT] si risques/compatibilité. | Artefact dizaines de Mo par modèle (non mesuré), plus état optimiseur pour reprise | **MVP** artefacts immuables `model.pth`, `model_config.json`, `metrics.json`, hashes/versions/splits ; `torch.load(weights_only=True)` si compatible, jamais poids non fiables ; séparer poids partageables et privés [R10] |

**Dimensions/protocole prévus, non implémentés :** CXR décodée `H×W` mono-canal → recette figée → tenseur `[B,3,224,224]` → logits `[B,3]` **uniquement si 3 classes mutuellement exclusives validées**. DenseNet121 tête 1024→3 (vérifier dans la release retenue) : `(1024×3)+3 = 3 075` paramètres de tête. Softmax fournit des scores mathématiques **non probabilités cliniquement calibrées**. Les augmentations géométriques doivent respecter sémantique et projection. Les statistiques de normalisation / poids de classe proviennent exclusivement du développement/train approprié, jamais du test externe.

**Ordre des expérimentations futures :** E1 CNN RSNA → E2 DenseNet tête gelée RSNA → E3 fine-tuning RSNA → E4 multisource **si mapping et accès compatibles** → E5 test externe gelé, **une seule évaluation finale après sélection**. Renseigner écart mono/multi et ne pas revendiquer généralisation si E5 indisponible. Critère scientifique avant CrossEntropyLoss : mapping C0/C1/C2 exclusif, audité, et `unknown/uncertain/conflict/non_comparable` exclus sans les assimiler à C0.

## 4. C — Backend, moteur d'inférence et sécurité (M3 + M2)

| Technologie | Alternatives, avantages et limites | Charge / licence / coût | Choix / validation ultérieure |
|---|---|---|---|
| **FastAPI** API HTTP Python | Flask simple mais validation/OpenAPI additionnelle ; Django surdimensionné avec DB. FastAPI fournit schémas et documentation. | ASGI léger hors poids PyTorch ; MIT | **MVP retenu D07/A02** [R11] |
| **Pydantic v2** validation entrée/sortie/config | Dataclasses plus légères mais validation manuelle ; v1 incompatible avec certaines APIs v2. | CPU faible, MIT | **MVP**, définir modèles JSON sans dépendre de métadonnées identifiantes ; `pydantic-settings` seulement si nécessaire |
| **Uvicorn** service ASGI, `python-multipart` pour upload | Gunicorn multiworkers multiplie les poids en RAM ; single process synchrone borné préférable MVP. | CPU/RAM de modèle par process ; BSD (Uvicorn) et Apache-2.0 (`python-multipart`, à revalider) | **MVP**, **1 worker initial**, concurrence/timeout bornés et readiness après chargement [R11] |
| **Validation uploads** signatures, MIME effectif, extensions et taille cumulée, contrôle pixels/format | Se fier à `Content-Type` client ou extension seule est dangereux ; antivirus externe [COND] si exposition publique. | I/O, décodage et protection contre bombe de décompression | **MVP** allowlist PNG/JPEG P0, DICOM UI P1, limites de taille et dimensions/configurables, réencodage contrôlé **pour aperçu** seulement ; rejeter noms chemins et archiver nulle part [R12] |
| **Service PyTorch interne** checkpoint figé, prétraitement canonique, Grad-CAM | Séparer service ML : réseau et opérations supplémentaires contraires A02-01/02. | CPU mémoire du modèle + image + gradients ; GPU facultatif, risques cold start | **MVP** singleton de modèle contrôlé en lecture seule, `inference_mode` pour prédiction, gradients activés séparément pour Grad-CAM ; validation de modèle/hash [R10] |
| **Gestion erreurs et ressources** codes structurés, journalisation non sensible, limites de concurrence | Queue Redis/Celery ou DB : [OPT] après besoin confirmé ; ne jamais retourner scores fictifs en cas d'échec. | overhead faible ; HTTPS et reverse proxy en ligne | **MVP**, 400 contenu invalide, 413 trop gros, 415 media type, 422 données/projection non prises en charge, 429 quota, 503 modèle indisponible (conventions exactes à geler au contrat) |

**Contrat opérationnel provisoire A02-07** : `POST /api/v1/predict` multipart, `GET /health`, `GET /api/v1/model-info`. Réponse associée à `model_version`, `mapping_version`, `preprocess_version`, scores/abstention seulement si protocole validé ; heatmap image ou format normalisé dont l'alignement est testé. Aucun entraînement dans le serveur. **L'API ne doit pas devenir un endpoint clinique ou d'upload de patients.** À la réalisation : tests fichiers polyglottes, DICOM malformé, ZIP déguisé, dimensions massives, erreur codec, inversion photométrie et charge concurrente ; pas de log image ni tag DICOM sensible. [R11,R12]

## 5. D — Frontend et visualisation (M3)

| Technologie | Alternative et compromis | Coût/charge/licence | Choix |
|---|---|---|---|
| **React** interface composants | Vue/Svelte possibles, mais rompraient D07 ; Streamlit plus rapide mais expérience web limitée et contraire dossier. | Gratuit, MIT ; charge navigateur modérée | **MVP retenu** [R13] |
| **TypeScript** contrats et garde-fous | JS brut plus rapide au départ mais erreurs de typage API ; schémas runtime encore nécessaires. | Gratuit, Apache-2.0 | **MVP retenu**, types alignés avec OpenAPI sans en déduire sécurité serveur |
| **Vite** développement/build statique | Next.js apporte SSR/server runtime inutile A02 ; CRA obsolète pour ce type de projet. | Gratuit, MIT, nécessite Node adapté | **MVP retenu**, build statique derrière proxy [R14] |
| **Tailwind CSS v4** design utilitaire | CSS Modules plus léger mais mise en page plus lente ; bibliothèque UI lourde non indispensable. v4 change configuration/plug-in vs v3. | Gratuit, MIT, build CSS | **MVP [REC] v4** avec plugin Vite correspondant, vérifier compatibilité Node/Vite [R15] |
| **Recharts** graphiques métriques, ou graphiques SVG/PNG générés hors ligne | Chart.js + React wrapper alternative ; Recharts interactif, dépendance React ; pour 14 j, pré-calculer données réelles. | Gratuit, MIT ; mémoire navigateur selon points | **[REC]** Recharts *si* interactions nécessaires, sinon images SVG statiques (moins de JS) ; jamais graphiques fictifs |
| **Viewer `<img>` + CSS canvas/SVG pour Grad-CAM** | Cornerstone3D facilite DICOM/WADO, VOI, mesures mais setup WebGL/codage complexe et DICOM UI P1. | Légère solution simple ; licence navigateur standard | **MVP** image autorisée PNG/JPEG, zoom simple, superposition avec même cadrage, alpha et contrôles clavier ; contrôle contraste avancé [P1] |
| **API fetch native et gestion d'état locale** | Axios apporte interceptors mais dépendance additionnelle ; TanStack Query [OPT] pour cache/retry complexe. | Gratuit, APIs navigateur natives | **MVP**, AbortController/timeout raisonnable, messages d'erreur explicites, ne pas rejouer automatiquement uploads privés |
| **Cornerstone3D** | Référence pour vrai viewer DICOM ; plus lourd, validation codec/fichiers et interface plus coûteuse. | MIT, WebGL/CPU/VRAM navigateur | **[OPT]**, pas un prérequis P0 ; si ajouté plus tard : vérifier licéité des DICOM et spécifications [R16] |

**Pages P0** : accueil/avertissement ; analyse/upload admissible + preview/zoom, scores et Grad-CAM ; performances issues d'un artefact de métriques validé ; méthodologie/données/limites. Vue de la carte au niveau exact du prétraitement : éviter une heatmap décalée si crop/rotation/letterbox. Aucune couche UI ne peut transformer l'entrée IA sans être enregistrée dans le contrat. Les exemples doivent être autorisés et non identifiants.

## 6. E — Tests, collaboration, DevOps et déploiement

| Outil / fonction | Comparaison / risque | Coût et licence | Verdict |
|---|---|---|---|
| **pytest** tests Python Data/IA/API ; `httpx` pour endpoints | unittest intégré mais fixtures et paramétrisation moins ergonomiques | OSS MIT ; ressources CPU variables | **MVP** test DICOM/pixels/types/splits/mapping/shape/artefacts/uploads, même si datasets non disponibles via fixtures synthétiques |
| **Vitest + React Testing Library** composants ; **Playwright** E2E ciblés | Jest alternative ; Playwright ajoute navigateurs lourds | OSS, ressources CI/downloads ; E2E plus lent | **MVP** Vitest/RTL et 1–2 parcours E2E [COND] selon capacité ; jamais capturer images restreintes |
| **Git + GitHub** codes et revues | GitLab alternative valable ; rester sur GitHub choix D07 | Git OSS GPL-2.0 ; GitHub Free/plan variable | **MVP**, dépôt privé au départ, main/develop/feature, PR, exclusions des données et artefacts non publiables |
| **GitHub Actions** CI CPU | GitLab CI équivalent ; runners public gratuits mais **repo public peut révéler** métadonnées, logs et artefacts ; quotas repo privé [R17] | Coût dépend plan/minutes/artifacts | **MVP** lint/tests sans dataset/poids secrets ; jamais uploader des données restreintes à Actions |
| **Docker + Docker Compose** `web` statique/proxy et `api` PyTorch | Exécuter local sans Docker moins portable ; Kubernetes surdimensionné | Docker Engine/Compose OSS ; Docker Desktop gratuit éducation et usages éligibles, licence à vérifier [R18] | **MVP et secours local obligatoire A02-04**, build multistage, `dockerignore`, secrets, poids autorisés read-only ; pas de dataset brut dans image |
| **Hébergement en ligne** VM CPU Docker ou PaaS conteneurisé ; UI statique seule si API privée | VM : maîtrise HTTPS/RAM/capacité mais exploitation ; PaaS : simplicité mais cold start/limites uploads/coûts ; GPU cloud : coûts élevés et droits plus stricts ; serverless déconseillé | **Tarifs non fixés** avant choix région/CPU/RAM/stockage, taxes, frais d'egress et plan ; se référer calculateurs [R19] | **[COND] priorité à l'URL** seulement après autorisations, benchmark et tests sûreté ; sinon **Docker localhost** sans qualifier ceci d'échec du MVP |
| **MLflow / DVC** gestion expériences et versionnement data | Excel/CSV+JSON+Git+hash plus simples ; MLflow ajoute DB/serveur, DVC remote et stockage | OSS, mais charge ops/stockage possible | **[OPT]** seulement si le suivi manuel versionné devient insuffisant ; pas de dépendance MVP |

**Choix minimal de release** : serveur web statique/proxy (p. ex. Nginx) → API FastAPI (process unique au départ) → modèle CPU et artefacts approuvés en lecture seule ; HTTPS + protections côté reverse proxy si en ligne. Docker local utilisable hors internet sauf installation et téléchargement initial ultérieurs autorisés. Pas de DB, broker, plateforme MLOps ni service séparé d'entraînement.

## 7. F — Environnements, GPU, confidentialité et coûts

| Environnement | Intérêt | Limites/quotas et confidentialité | Verdict |
|---|---|---|---|
| **Windows local**, Python isolé et Docker Desktop/WSL2 | Accès immédiat à l'IDE ; contrôle du stockage et des données sous réserve de leur autorisation locale ; CPU fonctionne | RAM, espace WSL/Docker, pilotes, virtualisation, absence potentielle de GPU ; appareils réels non inventoriés | **MVP développement + inférence CPU de secours**, 100 Go *cible* à auditer ; aucun GPU présumé |
| **Google Colab gratuit / payant** | Notebook GPU pratique, CUDA préconfiguré | GPU non garanti, quotas/idle et types variables ; sessions éphémères, Drive non égal à stockage conforme ; licences/DUA peuvent interdire l'upload [R20] | **[COND] entraînement** uniquement sur données explicitement autorisées cloud, avec sauvegarde checkpoints autorisée ; pas de quota promis |
| **Kaggle Notebooks** | GPU accessible pour usages admis, intégration challenge RSNA potentielle | Limites de temps/GPU à consulter en compte, modalités Kaggle distinctes de droits dataset ; ne pas envoyer de VinDr/CheXpert non autorisés [R21] | **[COND] alternative** après revue conditions et quotas effectifs |
| **Machine locale NVIDIA CUDA** | Aucun transfert externe, meilleur contrôle | Pilote, GPU compatible, VRAM et alimentation inconnus | **[COND]** si machine le permet ; vérifier `torch.cuda.is_available()` seulement en réalisation |
| **Cloud GPU loué** (VM GCP/AWS/Azure / prestataire académique) | Ressources réservables et reproductibles | Prix par heure, stockage, egress, régions, quotas, contrat et DUA ; risque d'exposer images / poids | **Secours payant conditionnel**, ne pas faire de souscription sans vérification écrite ; estimation par devis réel |
| **CPU cloud** pour inférence | Pas de GPU nécessaire si latence acceptable | RAM par worker, cold start, charges concurrentes et coût récurrent | **[COND]** benchmark local requis avant dimensionnement |

### 7.1 Dimensionnement et unités : hypothèses, pas de matériel testé

- **RAM ordinateur cible indicative [EST]** : 16 Go souhaitables pour travail de développement Data + Docker ; 8 Go peuvent suffire pour périmètre réduit mais exigent tests et cache minimal. Aucun état machine certifié.
- **VRAM indicative [EST]** : 8–12 Go **pour tenter** fine-tuning DenseNet121 à 224², batch adapté, mixed precision si GPU pris en charge ; 4–6 Go peuvent nécessiter batch très faible, accumulation, backbone gelé et CPU plus lent ; **ce ne sont pas des minima ni garanties**.
- **Disque validé documentairement comme enveloppe, pas consommation réelle** : Bronze/archives **65 Go**, manifestes/audits **3 Go**, cache **7 Go**, checkpoints/expériences **7 Go**, Python/environnements **8 Go**, Docker **7 Go**, réserve **3 Go** = **100 Go**. Les deux copies ZIP/extraction comptent deux fois ; aucun stock Silver/Gold d'images en double. L'externe réservé peut rendre le Plan A impossible si les DICOM dépassent l'enveloppe. Risque déjà évalué par l'étape 3.
- **Ordre de grandeur d'un tenseur batch** : `[16,3,224,224]` float32 occupe `16×3×224×224×4 / 2^20 ≈ 9,19 MiB` **pour ce tenseur seulement**, sans gradients, activations, paramètres, buffers, décodage et cache. 16-bit peut réduire certaines activations mais pas garantir division par deux de la mémoire totale.
- **Coût logiciel nominal [EST]** : Python, PyTorch, bibliothèques OSS, Git, Docker d'usage éducatif éligible = **0 € de licence directe envisagé**, **hors énergie, hardware, internet, cloud et restrictions logicielles**. **Coût total = h_GPU×prix_gpu/h + h_CPU×prix_cpu/h + Go_mois_stockage×prix/Go_mois + egress + taxes + éventuelle licence**. Sans région, machine, conditions de compte et durée, **aucun tarif ni total fiable**. Une option payante ne doit pas devenir implicitement nécessaire au MVP.
- **Budget scientifique** : la taille indicative 15–25k images n'est pas un engagement ; aucune allocation cloud ne permet de contourner la DUA. Si taille, droits ou RAM bloquent, réduire d’abord les ressources sans changer de protocole, puis appliquer les gates A → B → C de la section 7.4.

**Gates GO cloud** : DUA autorise cloud/provider/région, équipe a droit d'y transférer **cette** source, stockage/chiffrement/confidentialité en place, GPU/quota réellement disponibles, coûts plafonnés et moyen de sauvegarde autorisé. **Si inconnue = NO-GO cloud avec cette donnée.**

### 7.2 Stratégie unique Windows / Colab / Kaggle / Docker

| Milieu | Rôle et contenu minimal | Règle anti-duplication |
|---|---|---|
| Windows | Code Git, IDE, QA locale autorisée, un venv research commun Data/IA, Node pour M3 | Pas de second venv par notebook ; un seul stockage Bronze de référence par poste habilité ; chemins relatifs configurables |
| Colab | Entraînement GPU conditionnel, notebook mince appelant modules du dépôt | Réutiliser runtime si compatible ; transférer seulement sous-ensemble autorisé, manifeste, config et commit ; conserver uniquement checkpoints autorisés nécessaires |
| Kaggle | Alternative GPU, particulièrement si RSNA accessible dans le challenge et usage permis | Attacher entrée autorisée en lecture seule plutôt que recopier ; compte individuel ; notebook privé et sorties privées, sans partage de credentials |
| Docker | Démo et tests runtime CPU : web statique + API | Ne pas monter Bronze/Gold ; seulement artefact de release et exemples autorisés en lecture seule ; pas de dépendances entraînement dans image |

M1 maintient manifeste, provenance et registre de droits ; M2 choisit **un** lieu d'entraînement par expérience, consigne commit, seed, versions, split, config, device et durée ; M3 consomme uniquement le bundle approuvé. Aucun transfert automatique de données entre Windows, Colab, Kaggle, Drive et GitHub. Une copie cloud temporaire peut être nécessaire mais seulement si explicitement autorisée, comptabilisée séparément et supprimée selon politique applicable après vérification des sauvegardes. Le test externe reste dans un environnement autorisé séparé du développement. Aucun notebook n'est le référentiel du code : Git est la source de vérité. Ne pas exposer les notebooks gratuits comme serveur de production ; Colab a des restrictions de type d'usage [R20].

### 7.3 Hébergement gratuit ou économique — comparaison au 27/11/2026

| Option | Ressources / prix public | Limites et verdict |
|---|---|---|
| Docker Compose local | 0 abonnement supplémentaire si matériel et licence éducative éligibles | CPU/RAM réels inconnus ; obligatoire et démonstration sans cloud |
| Render Free | 0 USD/mois, 512 Mo RAM, 0,1 CPU [R37] | Mise en veille après inactivité, système de fichiers éphémère, quotas ; RAM/CPU très contraints pour torch + Grad-CAM, ne pas retenir sans mesure ; site statique gratuit possible |
| Hugging Face Docker Spaces | CPU Basic 2 vCPU/16 Go, calcul annoncé gratuit ; **création d'un Space de calcul Docker/Gradio exige désormais un plan payant** selon docs [R38] | Ne pas confondre prix du matériel et accès au service ; visibilité, poids, stockage éphémère et droits à contrôler ; pas de migration Gradio ; statique seul ne fournit pas l'API |
| Google Cloud Run | facturation à la requête : franchise publiée 180 000 vCPU-s et 360 000 Gio-s, 2 M requêtes/mois (conditions de région et facturation) [R39] | Profil d'essai 1 vCPU/2 Gio, concurrence 1, min 0, max 1 instance proposés ; cold start, registre images, logs, réseau et dépassements facturables ; compte de facturation et accord préalables ; possible coût zéro mais non garanti |
| Render Standard | 1 CPU / 2 Go, 25 USD/mois affichés [R40] | Option payante seulement après benchmark et accord ; vérifier prorata, stockage et taxes ; pas un choix obligatoire |
| VM institutionnelle | coût marginal potentiellement nul si mise à disposition | CPU/RAM, réseau/HTTPS, administration, accès et licence inconnus ; demander à l'encadrant avant location |

**Ordre recommandé :** solliciter une VM académique autorisée ; mesurer Docker local ; étudier Cloud Run si un compte de facturation et un risque de dépense sont acceptés, ou Render Free uniquement si le modèle tient réellement ; HF Docker uniquement si plan déjà éligible/financé. Pour Cloud Run, adapter le packaging à un service HTTP (frontend statique et API même origine via proxy ou montage statique) sans modifier les contrats ; Compose local reste la référence. Un budget cloud de 0 est une cible, pas un plafond technique : alertes budgétaires ne coupent pas automatiquement les dépenses. Exemple analytique : 1 000 requêtes × 10 s × 1 vCPU et 2 Gio = 10 000 vCPU-s et 20 000 Gio-s, hors démarrages, build, stockage et réseau ; ce n'est ni un benchmark ni une facture. Aucun paiement, compte, crédit ou abonnement activé. GitHub Actions privé : vérifier quota du compte, jobs CPU courts, pas de données/poids restreints ; arrêter la CI payante si quota épuisé [R41].

### 7.4 Ordre obligatoire des plans datasets et optimisation scientifique

| Plan (étape 3 V1.1 §5) | Condition et résultat |
|---|---|
| A | RSNA + CheXpert ou complément approuvé et compatible ; test interne + externe indépendant réservé (VinDr de préférence). Comparaison mono/multisource uniquement après mesures. |
| B | RSNA seul si complément non admissible ; conserver test interne **et externe** si admissible (VinDr ou autre source approuvée). E4 reportée, E5 possible pour modèle mono-source. |
| C | RSNA seul, test interne groupé ; externe impossible à temps ou non admissible après examen des alternatives. E4/E5 reportées ; aucune généralisation démontrée. |

Si RSNA non admissible, arrêt expérimental ; fixtures synthétiques uniquement pour tests techniques, jamais modèle validé. Avant C, documenter examen des alternatives indépendantes (PadChest sous conditions notamment), sans réaffecter VinDr automatiquement. Toute bascule exige preuves G1–G7 de l'étape 3, accord équipe, date, raison et impact E1–E5 ; aucune bascule à partir des performances du test externe. CPU/GPU insuffisant n'est pas en soi preuve d'incompatibilité de l'externe : réduire le train, évaluer externe par petits lots, garder le mapping et les partitions gelés. Si un test a déjà été évalué, ne pas le réutiliser pour ajuster le protocole.

### 7.5 Optimisations et mesures futures (non exécutées)

| Ressource | Action proposée | Contrôle / secours |
|---|---|---|
| Disque | 65/3/7/7/8/7/3 Go selon enveloppes validées ; alertes 80/90/100 Go ; compter archives et extraction simultanées, WSL et couches Docker | Mesurer pic, empêcher ingestion au-delà de 65 Go Bronze et 100 Go total ; nettoyer uniquement caches propres au projet ; conserver preuves et originaux requis |
| RAM Data | Lire Parquet par colonnes/lots, dtypes adaptés, décodeur à la demande ; pas de tableau global d'images | Départ `num_workers=0` Windows, tester 2 puis 4 si RAM/I/O le permettent ; mesurer RSS et débit ; pas de cache illimité |
| GPU | Batch 8–16 initial proposé, 4/2/1 si OOM ; accumulation de gradients si utile, AMP si supportée, backbone gelé puis fine-tuning | Mesurer VRAM et stabilité loss ; consigner batch effectif et politique BatchNorm (accumulation ≠ grand batch identique) ; mêmes critères de comparaison |
| CPU | Une instance modèle/worker API, concurrence initiale 1, threads bornés après mesure ; eval/no-grad prédiction, gradients uniquement XAI | Mesurer latence froide/chaude, p50/p95, RSS et erreurs ; objectif indicatif <5 s chaud, non garanti ; pas d'abandon silencieux Grad-CAM P0 |
| Expériences | Meilleur checkpoint selon validation + dernier de reprise si utile, early stopping, pas de grille massive | Réduire nombre de runs avant de réduire qualité ; comparer à protocole équivalent, préserver test et couverture ; archiver uniquement selon droits |

## 8. Matrice globale des versions — profils principal et secours (27/11/2026)

**[DOC]** = compatibilité explicitement annoncée dans une matrice éditeur ; **[REC]** = combinaison proposée à résoudre ; **[NT]** = non testée par l'équipe. Toutes les lignes ci-dessous sont [NT], y compris celles [DOC]. Les plages désignent des familles candidates et non des locks. Ne retenir aucun correctif vulnérable ou non maintenu sans revue. Les références précises de version de V1.0 non reconfirmées ne sont pas des pins obligatoires.

| Composant | Principal P | Secours S | Preuve / contrôle restant |
|---|---|---|---|
| Python | 3.12.x | 3.12.x ; 3.11.x seulement si blocage | [DOC] torch 2.14 supporte Python ≥3.10 selon matrice ; wheels Windows/Linux à contrôler [R01,R33] |
| torch / torchvision | 2.14.x / 0.29.x (0.29.1 release repérée) | mêmes versions CPU ; si blocage de version 2.13.x / 0.28.x | [DOC] couples éditeur [R33,R34] ; patch, index et architecture à résoudre |
| Accélération | build CUDA 12.6 candidate si GPU/pilote admis | CPU uniquement | [DOC] CUDA 12.6 figure dans matrice torch 2.14 ; disponibilité wheel et pilote à confirmer [R33] |
| NumPy | 2.x (cible 2.4–2.5) | 2.x compatible, même version si possible | [REC] ABI, SciPy, codecs ; ne pas revenir à 1.x sans preuve [R23] |
| Pandas | 2.3.x | même branche ou 3.x après adaptation | [REC] dépendances NumPy, types nullable [R24] |
| PyArrow | 25.0.x | même branche, 26.0.x si blocage résolu | [DOC] Python 3.12 annoncé pour 25.0.1 ; [REC] interop [R35] |
| pydicom | 3.0.x | même branche | [REC] pixels et plugins selon inventaire [R04,R05] |
| Pillow / OpenCV | Pillow 12.x ; OpenCV headless 4.x uniquement si nécessaire | Pillow seul ; mêmes transformations | [REC] wheels/ABI, profondeur, interpolation [R26] |
| Codecs | pylibjpeg 2.x + plugins ciblés selon syntaxe | plugin alternatif documenté ou GDCM si nécessaire | [REC] versions exactes selon matrice pydicom ; aucun codec installé [R05] |
| scikit-learn / SciPy | 1.x / 1.x, branches stables compatibles | mêmes versions si possible | [REC] résolution NumPy/SciPy, tests métriques [R08] |
| FastAPI / Starlette | FastAPI 0.x stable, Starlette résolue par FastAPI | même lock compatible | [REC] ne pas imposer Starlette indépendamment [R11] |
| Pydantic | 2.x | même version | [REC] pydantic-core résolu transitivement [R27] |
| Uvicorn / python-multipart / httpx | branches stables compatibles, patch à fixer | mêmes versions | [REC] tests ASGI, sécurité upload et TestClient [R11] |
| Node | 24 LTS | 22 LTS (≥22.12) | [DOC] calendrier Node ; contrôler moteur Vite [R36] |
| React / react-dom | 19.x, versions alignées | 19.x mêmes versions | [REC] peers Recharts/RTL [R13] |
| Vite | 8.x | 7.x si plugin bloque | [REC] moteurs Node et plugins [R14,R29] |
| TypeScript | 5.9.x | même branche | [REC] types React, Vite, Vitest [R30] |
| Tailwind / plugin Vite | 4.x alignés | même branche | [REC] peer Vite ; pas de mélange v3/v4 [R15] |
| Recharts / Vitest / RTL | 3.x / 4.x / 16.x candidats | tableau HTML si graphes bloqués ; Vitest/RTL compatibles | [REC] vérifier peers ; pas de suppression des métriques P0 [R31] |
| pytest / Playwright | pytest 8–9.x ; Playwright 1.x si retenu | pytest compatible ; E2E manuel documenté si nécessaire | [REC] CI et navigateur à vérifier |
| Docker | Desktop supporté, WSL2, Compose v2 ou branche supportée | Engine Linux + Compose sur machine autorisée | [REC] virtualisation, licence, RAM, disque [R18] |
| Proxy / outils optionnels | Nginx stable ; MLflow/DVC/Cornerstone3D non verrouillés | même proxy ; extensions absentes | [REC] image supportée et digest à fixer |

**Gel ultérieur :** résoudre une base de contraintes partagée, deux locks binaires CPU/CUDA seulement si nécessaire, lock npm, digests Docker ; pas de copie intégrale du venv entre OS. Le profil CPU est obligatoire même si entraînement GPU réussi. Le passage 2.14→2.13 est un changement contrôlé : recharger les poids, vérifier sorties sur fixtures non sensibles, Grad-CAM et stabilité ; si échec, conserver la version productrice de l'artefact. Aucun downgrade pour contourner une correction de sécurité. Colab/Kaggle peuvent fournir une autre version préinstallée : comparer l'inventaire avant de décider si le runtime est admissible, sans remplacer aveuglément tout son environnement.

**Limite documentaire :** les familles FastAPI, codecs et plusieurs bibliothèques restent sans patch exact vérifié ; cette matrice ne prétend pas être une résolution complète ni un inventaire exhaustif des dernières releases. Les métadonnées éditeur, `Requires-Python`, `peerDependencies`, advisories et disponibilité des wheels seront revérifiées avant gel. Aucun test de compatibilité n'a été exécuté.

## 9. Dépendances inter-composants et contrats minimaux

```mermaid
flowchart LR
  ACCESS[Accès et droits par source] --> DATA[Data: pydicom + QA + Parquet]
  DATA --> GOLD[Gold: manifeste versionné + splits]
  GOLD --> TRAIN[PyTorch: modèles + validation]
  TRAIN --> ART[Artefact immuable: poids/config/mapping/hashes]
  ART --> API[FastAPI: validation + inférence/Grad-CAM]
  API --> UI[React/Vite: viewer + métriques réelles]
  API --> DEP[Docker local / cloud conditionnel]
  EXT[Test externe verrouillé] --> FINAL[Évaluation finale uniquement]
  ART --> FINAL
```

| Contrat provisoire | Producteur → consommateur | Invariants à définir à l'étape 5/contrats |
|---|---|---|
| **Data** | M1 → M2 | schéma Parquet, `source`, `patient_group_id` nullable, projection, `source_sha256`, `original_labels`, `label_status`, `harmonized_label_candidate`, `mapping_version`, `split`, `external_test_locked`, URI **privée**, politique de lecture DICOM |
| **Modèle** | M2 → M3 | tenseur `[B,3,224,224]`, sortie `[B,3]` conditionnelle, preprocessing bit-for-bit spécifié, `state_dict`, `model_config.json`, hash, version mapping, fichiers métriques effectivement obtenus |
| **API** | M3 avec M2 → UI | routes `POST /api/v1/predict`, `GET /health`, `GET /ready`, `GET /api/v1/model-info`, `GET /api/v1/metrics`, `GET /api/v1/examples` ; erreurs et alignement/format heatmap ; mock explicitement signalé et **désactivé en release** |
| **Droits** | M1 + équipe → tous | usage local/cloud/public, licence spécifique à *chaque* source/release, restriction sur images, exemples et poids ; `unknown` interdit la diffusion |

### 9.1 Harmonisation des artefacts et endpoints (architecture V1.1 §§6.2, 8.2–8.3)

| Fichier canonique IA → API | Contenu minimal proposé conforme à l'architecture |
|---|---|
| `model.pth` | state_dict sélectionné sur validation, approuvé ; pas d'objet Python complet ni d'état optimiseur dans la release |
| `model_config.json` | architecture, version, nombre et ordre des classes après audit, mapping_version, poids de départ |
| `preprocess.json` | version, décodage, photométrie, résolution, interpolation, normalisation et géométrie |
| `metrics.json` | mesures réellement obtenues, source/split/protocole/date/version ; indisponibilité explicite sans chiffres fictifs |
| `provenance.json` | commit, release dataset, mapping, split, entraînement, droits de diffusion et versions |
| `checksums.sha256` | intégrité des fichiers du bundle, contrôlée avant chargement ; hash ne prouve pas à lui seul l'origine |

`best_model.pth` (nom historique du dossier V3 et de V1.0) ne désigne plus un second artefact de release : le checkpoint expérimental sélectionné est exporté sous `model.pth` selon architecture V1.1. Pas de copie permanente superflue. `predict(image)` et `generate_gradcam(image,class_index)` partagent le prétraitement canonique ; backend en lecture seule. Contrat provisoire `[1,3,224,224] → [1,3]`, seulement si exclusivité des labels validée.

| Route | Convention de l'architecture |
|---|---|
| GET /health | état processus sans secrets |
| GET /ready | modèle disponible, utile au déploiement |
| GET /api/v1/model-info | modèle/version/classes/limites/disponibilité |
| POST /api/v1/predict | multipart champ `file`, option Grad-CAM ; `request_id`, `status`, `predicted_class`, `scores`, `model_version`, `mapping_version`, `heatmap`, `warning` |
| GET /api/v1/metrics | métriques réelles avec provenance ou `not_available` |
| GET /api/v1/examples | exemples explicitement autorisés |

Erreurs proposées 400/413/415/422/429/503/500, enveloppe `{error:{code,message}, request_id}` ; pas de trace Python publique. `heatmap` facultative en cas d'échec explicite, géométrie et opacité contrôlées ; statut partiel sans fausse carte. OpenAPI et types TS alignés, pas de nouveaux endpoints imposés. Les variantes de champs du catalogue datasets (`image_uri_private`, `source_sha256`, `original_labels`, `harmonized_label_candidate`) et de l'architecture (`image_path`, `checksum_sha256`, `original_label`, `harmonized_label`) seront réconciliées dans `data_schema.md` sans double colonne systématique ni changement de contrat tacite. Les labels et schémas définitifs restent provisoires selon A02-07.

### 9.2 Dépendances complémentaires strictement nécessaires

- `python-multipart` pour multipart FastAPI ; `httpx` pour tests HTTP ; serveur statique/reverse proxy (Nginx proposé) pour même origine et limites upload ; outils standard `hashlib`, `pathlib`, `json`, `logging` sans ajout de package.
- SciPy transitif via scikit-learn, `pydantic-core` et Starlette via résolution ; plugins codecs uniquement sur preuve de syntaxe ; `@tailwindcss/vite` avec Tailwind v4. Pas de package XAI supplémentaire si autograd suffit.
- Pas de Redis, DB, Celery, Kubernetes, PACS, MONAI, ONNX, DVC, MLflow, Cornerstone3D imposés. `psutil` facultatif pour mesure RSS si outils OS insuffisants, pas runtime obligatoire.

**Risque transversal critique** : si label mapping de RSNA/CheXpert/VinDr non compatible, ni le fait que les outils soient techniquement compatibles ni trois logits ne rendent le modèle scientifique. La validation d'une architecture d'apprentissage ne remplace jamais celle du protocole de labels.

## 10. Risques, compromis, secours et responsables

| Risque | Déclencheur / impact | Mesure et plan de secours | Responsable |
|---|---|---|---|
| DICOM codec/photométrie | transfert JPEG-LS/J2K non pris en charge, image inversée | inventaire des syntaxes ; plugins nécessaires uniquement ; refuser échantillon incompatible ; DICOM UI reste P1 | M1/M3 |
| PyTorch / NumPy ABI / CUDA | import ou opérateur TorchVision incompatible | lock d'une paire officielle, Python 3.12, profil CPU ; ne pas prétendre GPU | M2 |
| Label mismatch | CheXpert Lung Opacity ≠ cible RSNA garantie | revue, exclusion du complément et **Plan B** si externe admissible ; C seulement si externe non admissible ; aucune fusion forcée | M1/M2 |
| Fuite patients/sources | doublons et patient IDs manquants | hash + similarité, groups quand possible, limites honnêtes ; source externe verrouillée | M1/M2 |
| 100 Go dépassés | archives DICOM VinDr et Docker dépassent limites | quota Bronze 65 Go, cache 7 Go ; réduire sous-ensemble, ne pas recopier Silver/Gold ; stockage extérieur **autorisé**, puis A → B → C selon gates, pas automatiquement C | Tous |
| GPU absent / quota épuisé | échec sessions cloud | gel partiel, batch plus petit, moins d'expériences, sauvegarde autorisée, CPU de secours | M2 |
| Service RAM/CPU insuffisant | démarrage ou Grad-CAM long | 1 worker, bornes de concurrence, mesures, UX erreur honnête ; Docker local | M2/M3 |
| Upload hostile ou sensible | fuite/décompression énorme/RCE | contrôles OWASP, allowlist/size/pixels, logs nettoyés, pas de conservation, aucun upload de patient pour démo publique | M3 |
| Poids soumis à conditions | diffusion contredit DUA | poids privés, revue écrite ; ne pas publier API/artefacts si incertain | Tous |
| UI heatmap trompeuse | masque décalé ou preuve de localisation sous-entendue | tests géométriques, avertissements ; afficher seulement carte vérifiée, jamais diagnostic | M2/M3 |
| Mocks/indicateurs fictifs | soutenance trompeuse | test de release refusant mock et métriques sans provenance | M3 |
| Hébergement non faisable | prix, quota, conformité | démo Docker locale reproductible ; ne jamais contourner droits | M3 |

## 11. Plan de vérifications ultérieures (aucun test exécuté)

**Étape 5/6 (documentation et guides)** : fixer arborescence et ownership M1/M2/M3, contrat Data/Model/API, noms d'artefacts et vérifications unité/intégration ; rédiger processus d'évaluation sans rendre les labels définitifs.  
**Étape 8 (planning)** : vérifier disponibilité équipe et date de départ, budget réaliste, jalons et arbitrage de Plan A/B/C.  
**Étape 10 (environnement, puis réalisation uniquement après validation de préparation)** : inventaire réel CPU/RAM/GPU/NVIDIA driver/CUDA, WSL, disque et quotas ; résoudre versions sous Windows Linux, empreinte des conteneurs, décodage DICOM test autorisé, `torchvision.ops`/DenseNet, prétraitement et DataLoader, charge CPU de FastAPI, Grad-CAM, API upload, verrouillage des dépendances ; consigner commandes, preuves et échecs. Les éventuels *smoke tests matériels* anticipés admis dans la préparation doivent rester purement diagnostics, sans dataset ni entraînement, et être attestés séparément ; **aucun n'a été lancé ici**.  
**Avant publication** : audit de licences source et poids, consentements/instructions institutionnelles, transfert cloud, HTTPS/limits, démonstration sur exemples autorisés. Ne pas réutiliser les images de test externe pour mettre au point un bug ou un paramètre du modèle.

## 12. Critères d'acceptation documentaire de l'étape 4

- [ ] D01–D10, A02-01–A02-07 et plans A/B/C conservés ; écarts de fichiers et F01/F02 tracés, pas de remplacement silencieux.
- [ ] Rôle/alternatives/complexité/ressources/licence/coût de toutes les familles A–F documentés.
- [ ] Pile Data/IA/API/UI/tests/Docker, profils principal et secours, compatibilités documentées vs non testées clairement séparés.
- [ ] Stratégie Windows/Colab/Kaggle/Docker, coût zéro cible, comparatif hébergeurs et gates de bascule A→B→C approuvés.
- [ ] Six artefacts et six endpoints conformes à architecture V1.1 ; aucune dépendance facultative imposée.
- [ ] DICOM pipeline distingué de DICOM navigateur P1 ; détection doublons et incertitude de patients documentées.
- [ ] Trois catégories conditionnelles ; AUC/calibration/Grad-CAM non déclarées validées.
- [ ] Plans A/B/C et VinDr externe intouchable ; pas d'affirmation de généralisation sans test indépendant.
- [ ] 100 Go total et enveloppes identiques à l'architecture ; hypothèses matérielles et cloud non prises pour des mesures.
- [ ] Docker local obligatoire ; mise en ligne seulement après autorisations/tests ; droits sur poids/exemples traités.
- [ ] Documentation officielle datée et liste de vérifications restantes disponibles.
- [ ] Aucune installation, téléchargement, code, entraînement, benchmark ni déploiement exécuté.
- [x] **Validation documentaire explicite de la responsable** le 27/11/2026, T04-01 à T04-08 incluses. Accord individuel des autres membres non attesté ; gel technique et exécution restent à vérifier.

## 13. Décisions T04 ratifiées sur le plan documentaire

**Validation explicite du 27 novembre 2026 :** `T04-01` à `T04-08` sont approuvées par la responsable, sous réserve des vérifications techniques prévues. Leurs identifiants et libellés sont conservés. La fusion dans le registre Git reste à effectuer après réception de sa dernière version.

| ID ratifié | Décision | Condition et motif |
|---|---|---|
| **T04-01** | Python **3.12** comme référence commune ; Node **24 LTS** frontend | Compatibilité wheels et plugins ; stabilité avant nouveauté |
| **T04-02** | Couple principal 2.14/0.29 ; secours CPU sur la même paire, puis 2.13/0.28 si incompatibilité de version démontrée ; figer après résolution et revue sécurité | Vérification Windows/Linux/CUDA, correctifs de sécurité |
| **T04-03** | Data minimal Python/NumPy/Pandas/PyArrow/pydicom/Pillow + codecs ciblés ; OpenCV si justifié | Budget et déterminisme des pixels |
| **T04-04** | Dataset logique sous Parquet + fichiers originaux uniques, SHA-256, cache contrôlé ; pas de DVC au MVP | Application de D05/A02, 100 Go |
| **T04-05** | PyTorch/CNN/DenseNet/Grad-CAM avec CE seulement si labels exclusifs ; scikit-learn pour évaluation ; artefacts immuables | Aucun label ni score figé avant audit |
| **T04-06** | FastAPI/Pydantic v2/Uvicorn process initial unique, upload contrôlé, React/Vite/TS/Tailwind + viewer léger | Conforme architecture, CPU/mémoire à mesurer ; Cornerstone3D différé |
| **T04-07** | pytest/Vitest/CI sans données privées, Docker Compose `web`+`api` local et hébergement conditionnel | Sécurité, coût et droit sur poids préalables |
| **T04-08** | Priorité calcul : GPU local admissible, puis Colab/Kaggle **si autorisé**, sinon CPU et réduction raisonnée en respectant A → B → C ; budget cible zéro, aucune dépense sans accord | Quotas/Droits non garantis |

**Validation acquise :** T04-01 à T04-08, **sans modifier D01–D10, A02-01–07 ni décisions datasets**. Un éventuel changement de cible radiologique, de source externe ou de priorité P0/P1 requiert un *avenant séparé* et une analyse d'impact.

**Objectifs confirmés lors de la validation :** budget financier cible de 0 DH (aucune dépense sans accord), stockage cible de 100 Go, optimisation CPU/RAM/GPU, multisource prioritaire selon A → B → C, mise en ligne conditionnelle avec Docker local obligatoire et dépendances minimales. Aucune compatibilité réelle ni autorisation de données n’est réputée acquise.

## 14. Progression du projet et bilan de session

| Phase | État vérifiable documentaire |
|---|---|
| Étape 0 — organisation | Kit initial disponible |
| Étape 1 — conception V1.1 | **Validée par la responsable** ; copie Git V1.1 absente, fichier fourni ancien |
| Étape 2 — architecture V1.1 | **Validée**, version retrouvée en bibliothèque |
| Étape 3 — datasets V1.1 | **Validée documentairement**, version retrouvée en bibliothèque ; accès/labels/droits toujours non testés |
| **Étape 4 — solutions techniques** | **V1.1 finale validée documentairement ; T04-01 à T04-08 ratifiées sous réserves techniques** |
| Étapes 5 à 11 | **Non commencées** |
| Réalisation du MVP | **Non commencée** |

**Fichier finalisé pendant cette session :** `docs/preparation/04_solutions_techniques.md` V1.1 finale validée ; non synchronisé automatiquement avec Git.  
**Autres fichiers existants modifiés :** aucun — `DECISIONS.md`, `STATUS.md`, documents validés et architecture/datasets conservés sans écrasement ; mise à jour **à fusionner localement après validation**.  
**Décisions ratifiées cette session :** T04-01 à T04-08, le 27/11/2026, sous réserve des vérifications techniques prévues. Objectifs confirmés : 0 DH cible, 100 Go cible, optimisation CPU/RAM/GPU, multisource prioritaire, mise en ligne conditionnelle, dépendances minimales.  
**Vérifications effectivement réalisées (V1.0 puis révision V1.1) :** lecture de références fournies et versions V1.1 bibliothèque ; consultation de documentations publiques officielles (liens ci-dessous), comparaison et calcul analytique de taille d'un tenseur.  
**Tests exécutés :** aucun ; **tests non exécutés** : installations, downloads, compatibilité binaire, décodeurs, GPU, quotas cloud, mesures stockage, HTTP, frontend, sécurité, entraînement, évaluation et déploiement.  
**Blocages :** copie Git authentique V1.1 conception, registres actualisés, licences/autorisations, mapping d'annotations, inventaire matériel, taille réelle des fichiers et coûts de fournisseur.  
**Prochaine action** : obtenir les dernières versions Git de DECISIONS.md et STATUS.md, les actualiser sans perdre leur historique, synchroniser les références, puis ouvrir l’étape 5 sur instruction expresse. **Ne pas démarrer l'étape 5 avant instruction expresse.**

### Notes à fusionner dans les registres Git après réception des dernières versions

- `DECISIONS.md` : conserver les entrées D01–D10 et A02-01–07 ainsi que celles de l'étape 3 ; ajouter T04-01 à T04-08 avec date du 27/11/2026, état « validé documentairement sous réserves techniques », motif, alternatives, implications. Ne pas réattribuer d'ID.
- `STATUS.md` : étapes 1–4 documentairement validées ; pas d'accès dataset/GPU ni tests attestés ; prochaine étape 5 seulement après validation. Résoudre auparavant les divergences entre copies anciennes et dépôt.

## 15. Prompt complet de l'étape 5 — **à utiliser dans une nouvelle discussion après synchronisation, sur instruction expresse**

> Nous lançons uniquement l'étape 5 — Structure du repository de PneumoVision AI. Je valide explicitement l'étape 4 « Comparaison et sélection des solutions techniques » dans sa version V1.1 finale, avec T04-01 à T04-08 ratifiées sous réserve des vérifications techniques. Consulte impérativement `PROJECT_INSTRUCTIONS.md`, le dossier de conception V3, `DECISIONS.md`, `STATUS.md`, `00_roadmap.md` et les documents **Git validés** `docs/preparation/01_conception_fonctionnelle.md` V1.1, `02_architecture_technique.md` V1.1, `03_catalogue_datasets.md` V1.1 et `04_solutions_techniques.md` final. Si une copie manque ou si les registres ne reflètent pas les validations, signale-le et propose une réconciliation sans effacer ni réattribuer D01–D10, A02-01–A02-07, décisions dataset et T04-*. Ne change aucune décision sans avenant approuvé.
>
> Prépare **uniquement la structure du dépôt**, sans installer ni créer le code applicatif. Établis une arborescence concrète et suffisamment détaillée des dossiers `docs/preparation`, `docs/contracts`, `docs/guides`, `data` (Bronze/Silver/Gold **logiques**, originaux uniques hors Git), `src/data`, `src/models`, `src/training`, `src/evaluation`, `src/inference`, `src/explainability`, `backend`, `frontend`, `tests`, `artifacts`, `reports`, déploiement Docker et CI. Pour chaque fichier/dossier prévu : objectif, propriétaire M1/M2/M3, statut MVP/P1/extension, entrées/sorties, dépendances et données autorisées dans Git. Propose conventions de nommage, imports, configuration, versionnage des manifestes, configs modèles/hashes, lockfiles, `.gitignore`, fichiers `.env.example` sans secrets, règles PR/branches et méthode de transfert Windows↔Colab/Kaggle compatible DUA. Définis les points de jonction et l'emplacement des contrats `data_schema.md`, `model_contract.md`, `api_contract.md`, sans figer les labels avant audit. Organise une structure adaptée au budget financier cible de 0 DH et au budget local de 100 Go, à Docker local de secours et à l'hébergement conditionnel ; ne télécharge aucune donnée ni poids. Distingue fichiers à préparer plus tard des fichiers réellement créés. Compare les options d'arborescence, justifie le choix, documente risques, limites, critères d'acceptation, état du projet, bilan de session et prompt de l'étape 6. Fournis un fichier Markdown téléchargeable à `docs/preparation/05_structure_repository.md` et attends explicitement ma validation avant d'aller plus loin.

## 16. Références officielles et audit de veille

Références V1.0 conservées ; vérification ciblée V1.1 le **27/11/2026** (R33–R41 ci-dessous). Les autres pages n’ont pas toutes été rouvertes durant cette révision. Pages officielles référencées le **27/11/2026** ; dates de publication explicitement connues signalées. **Une page courante est susceptible d'être mise à jour après ce jour : recontrôler la release/requirements et le commit lors de l'étape 10.** Les références [Rxx] concernent les fonctionnalités et compatibilités annoncées par les éditeurs, **pas** la preuve de compatibilité opérationnelle de notre pile.

- **[R01]** Python 3.12, documentation : https://docs.python.org/3.12/ (branche 3.12, publication initiale 2023, maintenance 2026).
- **[R02]** PyTorch installateur officiel (Python / OS / CUDA) : https://pytorch.org/get-started/locally/ (consulté 27/11/2026) ; matrice de release : https://github.com/pytorch/pytorch/blob/main/RELEASE.md ; releases : https://github.com/pytorch/pytorch/releases.
- **[R03]** Apache Parquet, vue d'ensemble : https://parquet.apache.org/docs/overview/.
- **[R04]** pydicom, documentation stable, introduction pixels : https://pydicom.github.io/pydicom/stable/tutorials/pixel_data/introduction.html.
- **[R05]** pydicom, codec/transfer syntax : https://pydicom.github.io/pydicom/stable/guides/plugin_table.html ; https://pydicom.github.io/pydicom/stable/guides/user/image_data_handlers.html.
- **[R06]** torchvision 0.29, DenseNet121/poids/transforms : https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.densenet121.html ; releases : https://github.com/pytorch/vision/releases ; PyTorch previous versions : https://pytorch.org/get-started/previous-versions/.
- **[R07]** PyTorch DataLoader : https://docs.pytorch.org/docs/stable/data.html ; tuning : https://docs.pytorch.org/tutorials/recipes/recipes/tuning_guide.html.
- **[R08]** scikit-learn 1.9.1 évaluation : https://scikit-learn.org/stable/modules/model_evaluation.html.
- **[R09]** Grad-CAM, article fondateur (2016/2017, *recherche*, pas licence de logiciel) : https://arxiv.org/abs/1610.02391.
- **[R10]** PyTorch serialization notes : https://docs.pytorch.org/docs/stable/notes/serialization.html.
- **[R11]** FastAPI UploadFile et documentation : https://fastapi.tiangolo.com/tutorial/request-files/ ; https://fastapi.tiangolo.com/deployment/docker/ ; https://www.uvicorn.org/.
- **[R12]** OWASP File Upload Cheat Sheet : https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html.
- **[R13]** React : https://react.dev/ ; https://react.dev/learn/build-a-react-app-from-scratch.
- **[R14]** Vite guide et exigence Node : https://vite.dev/guide/.
- **[R15]** Tailwind CSS, Vite : https://tailwindcss.com/docs/installation/using-vite.
- **[R16]** Cornerstone3D MIT, dépôt officiel : https://github.com/cornerstonejs/cornerstone3D ; https://www.cornerstonejs.org/.
- **[R17]** GitHub Actions billing/quotas : https://docs.github.com/en/billing/concepts/product-billing/github-actions.
- **[R18]** Docker Desktop education et licence : https://docs.docker.com/desktop/setup/install/windows-install/ ; Docker Compose : https://docs.docker.com/compose/.
- **[R19]** Calculateurs officiels à consulter avec configuration/région réelle : https://cloud.google.com/products/calculator ; https://calculator.aws/ ; https://azure.microsoft.com/pricing/calculator/.
- **[R20]** Google Colab FAQ, quotas non garantis : https://research.google.com/colaboratory/faq.html.
- **[R21]** Kaggle Notebook guide : https://www.kaggle.com/docs/notebooks.
- **[R22]** TorchVision releases et couple torch 2.14/vision 0.29 documenté : https://github.com/pytorch/vision/releases.
- **[R23]** NumPy releases/documentation : https://numpy.org/doc/stable/release.html.
- **[R24]** Pandas install/compat : https://pandas.pydata.org/docs/getting_started/install.html.
- **[R25]** PyArrow : https://arrow.apache.org/docs/python/.
- **[R26]** Pillow : https://pillow.readthedocs.io/ ; OpenCV : https://docs.opencv.org/.
- **[R27]** Pydantic v2 : https://docs.pydantic.dev/latest/.
- **[R28]** Node 24.22.1 LTS, **21/10/2026** : https://nodejs.org/en/blog/release/v24.22.1/ ; calendrier Node : https://nodejs.org/en/about/previous-releases.
- **[R29]** Vite 8 (annonce 2026), exigence Node : https://vite.dev/blog/announcing-vite8.
- **[R30]** TypeScript : https://www.typescriptlang.org/docs/.
- **[R31]** Recharts : https://recharts.org/ ; Vitest : https://vitest.dev/ ; React Testing Library : https://testing-library.com/docs/react-testing-library/intro/ ; Playwright : https://playwright.dev/.
- **[R32]** MLflow : https://mlflow.org/docs/latest/ ; DVC : https://dvc.org/doc ; MONAI : https://monai.io/.

**Sources des contraintes propres au projet :** `02_architecture_technique.md` V1.1 finale et `03_catalogue_datasets.md` V1.1 finale (bibliothèque du projet, consultées ce jour), dossier V3 pages 2–11 et fichiers projet énumérés en section 0. Leurs prescriptions ont préséance sur les choix nouveaux proposés ici, sous réserve du dépôt Git authentique.

### Sources supplémentaires V1.1 (consultation publique 27/11/2026)

- [R33] PyTorch release compatibility matrix : https://github.com/pytorch/pytorch/blob/main/RELEASE.md ; releases : https://github.com/pytorch/pytorch/releases.
- [R34] TorchVision matrice et releases : https://github.com/pytorch/vision/blob/main/README.md ; https://github.com/pytorch/vision/releases.
- [R35] PyArrow 25.0.1, métadonnées éditeur sur PyPI : https://pypi.org/project/pyarrow/25.0.1/.
- [R36] Calendrier Node : https://nodejs.org/en/about/previous-releases.
- [R37] Render : https://render.com/docs/free ; https://render.com/docs/compute-plans ; https://render.com/pricing.
- [R38] Hugging Face : https://huggingface.co/docs/hub/spaces-overview ; https://huggingface.co/docs/hub/spaces-gpus ; https://huggingface.co/pricing.
- [R39] Cloud Run : https://cloud.google.com/run/pricing ; https://docs.cloud.google.com/run/docs/configuring/instances/memory-limits.
- [R40] Render Standard : https://render.com/articles/set-up-self-hosted-github-actions-runners-on-render ; https://render.com/pricing.
- [R41] GitHub Actions : https://docs.github.com/en/actions/concepts/billing-and-usage.
- Colab et Kaggle : R20/R21 reconfirmées ; quotas effectifs non accessibles sans compte.

**Journal V1.1 :** neuf demandes de correction intégrées (§7.2–7.5, §8, §9.1–9.2, risques et T04-02/T04-08). Les orientations T04-01 à T04-08 sont ratifiées documentairement le 27/11/2026 ; versions correctives, compatibilité effective et choix définitif de fournisseur restent conditionnels. Synchroniser conception V1.1 Git, DECISIONS et STATUS ; vérifier également que les V1.1 architecture/datasets de bibliothèque correspondent au dépôt. Aucun autre fichier écrasé.

# G05 — PyTorch et CNN de référence | PneumoVision AI

**Version : V1.0 — finale validée explicitement sur le plan documentaire**  
**Séquence :** S6.6 — Medical AI Engineering · **Date :** 28 novembre 2026  
**Chemin canonique :** `docs/guides/G05_pytorch_cnn_baseline.md`  
**Pilote :** M2 (Medical AI Engineer) ; **revue :** M1 (formes et autorisations Data), M3 (futur consommateur du modèle).  
**Statut :** préparation exclusivement ; aucun code développé, modèle exécuté, résultat mesuré ou droit vérifié opérationnellement. Toutes les valeurs numériques d'exercice sont **synthétiques**.  
**Références :** index `docs/preparation/06_index_guides.md` V1.1 ; contrat `docs/contracts/data_schema.md` V1.1 ; G01–G04 V1.0 ; étapes 01–05 validées ; 38 décisions consolidées (D01–D10, A02-01–07, P3-1–6, T04-01–08, S05-01–07). Le contrat IA sera rédigé **après G06**, jamais présupposé comme validé.  
**Légende :** **[E/P0]** indispensable pour le CNN de recherche ; **[A/P1]** approfondissement utile mais facultatif ; **[P2]** hors MVP. Les architectures et canaux des exercices ne figent aucun hyperparamètre de réalisation.

## 1. Objectifs et acquis mesurables

À la fin de la **future formation**, expliquer la structure de tenseurs `[B,C,H,W]`, calculer sans logiciel toutes les dimensions d'un CNN à trois blocs, compter ses paramètres, dériver une convolution et une rétropropagation simple, distinguer logits/probabilités/perte, justifier le flux des gradients et prévoir les besoins mémoire. Reconnaître les invariants de l'interface Data et les risques d'une classification exclusive non auditée. **Critères d'apprentissage futurs :** exercice de dimensions et de paramètres sans erreur ; chaîne de dérivation annotée ; cohérence forme/dtype des exemples ; diagnostic correct d'au moins quatre erreurs-types. Aucun de ces acquis n'est encore attesté.

## 2. Prérequis et dépendances

**[E]** Algèbre : somme, produit, matrice, dérivée, logarithme, exponentielle, arrondi inférieur. Python : fonction, classe, boucles et dictionnaires (comprendre sans programmer maintenant). G01 explique les pixels/DICOM, G03 le prétraitement ; **G04 est propriétaire de la construction Dataset, des splits et de la livraison de vues autorisées**. Ici, uniquement leur consommation par M2. Contrat Data V1.1 §§8–9 obligatoire ; aucune vue de test réservée ne doit être accessible au compte entraînement. La sortie de G05 alimente G06, puis le contrat IA ; G07 développera réellement l'entraînement et les optimisations, G08 l'évaluation, G09 Grad-CAM et G10 l'inférence.

## 3. Concepts théoriques progressifs

### 3.1 [E] Un tenseur PyTorch, c'est quoi ?

Un scalaire est d'ordre 0, une suite d'ordre 1, une matrice d'ordre 2. Une image à plusieurs canaux est généralement un tenseur d'ordre 3 ; un **lot** d'images est d'ordre 4 : `NCHW = [batch, canaux, hauteur, largeur]`. Exemple fictif : `[16,3,224,224]` = 16 images, chacune avec 3 plans de 224×224 valeurs. `shape` décrit la géométrie, `dtype` la représentation (ex. `float32`), `device` CPU/GPU, `requires_grad` l'enregistrement des opérations différentiables. `numel` = produit des dimensions, `element_size` = octets par valeur. `reshape/view` réorganisent les dimensions sans apprendre ; `permute` change l'ordre des axes et peut changer la contiguïté. **Broadcasting** applique une opération à des dimensions compatibles : une moyenne de forme `[1,3,1,1]` se soustrait à tout le batch, canal par canal ; ce n'est pas la même chose qu'une moyenne scalaire sur tous les pixels. La distinction copies/vues et strides mémoire est [A].

**Dtypes et cibles.** Images du contrat : `torch.float32`; cibles exclusives confirmées : scalaires `torch.int64` par exemple, donc `[B]` après collation. Les logits seront `float` de forme `[B,K]`, avec `K=3` **seulement si l'audit confirme trois classes exclusives, exhaustives sur le périmètre admissible, et le mapping**. Une image trois canaux n'implique pas trois informations physiques indépendantes : G03 décrit les recettes candidates de conversion ; la recette définitive de preprocessing dépend des audits réels de la population, des pixels, des formats, de la géométrie et de la compatibilité du modèle, ainsi que de la revue M1/M2 avant gel. Un `long` pour image n'est pas une entrée appropriée à une convolution flottante ; des labels `float` d'indices ne correspondent pas au cas CE par indices.

**Indexation :** `x[0]` = première image `[3,H,W]` ; `x[:,0,:,:]` = premier canal de chaque image `[B,H,W]` ; `x[0,1,10,20]` = une valeur. `x.shape[0]` n'est pas le nombre de classes mais la taille effective du lot (le dernier peut être plus petit).

### 3.2 [E] D'une image aux caractéristiques

La **convolution 2D** fait glisser un petit noyau sur une région, multiplie pixel par poids, additionne et ajoute un biais. Chaque filtre observe **tous les canaux entrants d'un groupe** et produit un canal de sortie. Des poids sont partagés sur les positions : le même détecteur peut répondre à différentes zones. PyTorch `Conv2d` applique mathématiquement une *corrélation croisée* (noyau non inversé) ; l'usage courant l'appelle convolution. Le filtre n'est pas une preuve de caractéristique médicale, et les cartes peuvent apprendre des raccourcis de source.

- `kernel_size` : largeur/hauteur de fenêtre ; `stride` : pas de déplacement ; `padding` : ajout de bord, souvent zéro ; `dilation` : espacement entre éléments du noyau ; `groups` : partitions de canaux, par défaut 1.
- **ReLU** introduit une non-linéarité, sans laquelle des couches linéaires superposées restent globalement linéaires.
- **MaxPool2d** conserve la valeur maximale d'une fenêtre ; **AvgPool2d** la moyenne. Ils réduisent généralement les dimensions spatiales mais pas les canaux et n'ont **aucun poids entraînable**.
- **Global Average Pooling (GAP)** transforme chaque carte de taille `H×W` en sa moyenne, soit `[B,C,H,W] → [B,C,1,1] → [B,C]`. Le GAP n'est pas une couche dense : aucun poids d'apprentissage ; il réduit le besoin d'une grosse tête de classification.
- **Linear** forme des combinaisons `z = aWᵀ + b`, transformant `F` caractéristiques en `K` logits.

### 3.3 [E] Fonctions d'activation

`ReLU(z)=max(0,z)` ; dérivée 1 si `z>0`, 0 si `z<0`, une sous-dérivée choisie au point 0. Un neurone souvent dans la région négative peut recevoir zéro gradient via ReLU (« dying ReLU »). **LeakyReLU** garde une petite pente négative [A] ; **Sigmoid** traduit un scalaire en (0,1), utile à certaines tâches binaires/multilabel mais pas à insérer avant CE multiclasse à logits. **Softmax** normalise le vecteur final des scores de classes exclusives ; une ReLU à la sortie des logits limiterait inutilement leur plage. **Attention :** une tâche multilabel demande un autre contrat d'étiquettes/perte, pas seulement de remplacer arbitrairement la dernière couche.

### 3.4 [E] Propagation avant, perte, rétropropagation

**Forward propagation** : image → blocs conv/activation/pooling → GAP → Linear → logits → perte comparée à la cible. **Backpropagation** : partir de la dérivée de la perte puis remonter le graphe par la **règle de chaîne**, pour connaître l'effet d'un petit changement de chaque poids. `autograd` mémorise le graphe nécessaire pendant le forward et accumule les gradients dans `.grad` lors de `backward()` ; cela **ne met pas à jour les poids**. Plus tard, un optimiseur appliquera un pas, puis les gradients seront remis à zéro selon la boucle choisie (G07). `model.train()` et `model.eval()` contrôlent notamment certaines couches stochastiques ou à statistiques ; **`eval()` n'éteint pas autograd**, contrairement à `torch.no_grad()`/`torch.inference_mode()` [A : détails].

## 4. Mathématiques utiles — relations et démonstrations

### 4.1 [E] Pourquoi la formule de taille d'une convolution ?

Sur un axe de longueur `H`, le padding ajoute `P` éléments de chaque côté : longueur disponible `H+2P`. Un noyau de largeur `K`, avec dilation `D`, occupe une largeur **effective** `K_eff=D(K−1)+1` (entre les `K` points il y a `K−1` intervalles de longueur D, plus le premier point). La dernière position de départ est `H+2P−K_eff`. Avec pas `S`, les départs admis sont `0,S,2S,…`, donc **nombre de départs = floor((H+2P−K_eff)/S)+1**. Ainsi :

`H_out = floor((H + 2P_h − D_h(K_h−1) − 1)/S_h + 1)` et formule analogue pour `W_out`. Valable pour padding symétrique entier, sans mode `same` asymétrique ; sortie positive requise. `B` inchangé, canaux en sortie = `C_out`.

**Exemple :** `H=7,K=3,P=1,S=2,D=1` → `floor((7+2−3)/2)+1=floor(3)+1=4`. Les départs sur l'axe paddé sont 0,2,4,6 : quatre positions. Cas `H=8` avec mêmes paramètres → `floor(7/2)+1=4`. `padding='same'` n'est pas une formule universelle pour stride arbitraire : vérifier API et version ; préférer paramètres explicites dans le raisonnement.

### 4.2 [E] D'où viennent les paramètres de convolution ?

Chaque filtre possède `K_h × K_w × (C_in/groups)` poids. Il existe `C_out` filtres, plus un biais par filtre **si `bias=True`** :

`P_conv = C_out × [(C_in/groups) × K_h × K_w + (1 si biais, sinon 0)]`.

`groups` doit diviser `C_in` et `C_out`. Exemple `Conv2d(3,16,3,bias=True)` → `16×(3×3×3+1)=448`. Le poids a forme `[16,3,3,3]`; le biais `[16]`. Aucun facteur `H_out×W_out` : mêmes poids réutilisés dans l'image. Avec `groups=3`, `C_in=3,C_out=6,K=3` → `6×(1×9+1)=60` [A].

**Linear :** `P_linear=F_in×F_out+F_out` avec biais. Pour `64→3` : `64×3+3=195`. **ReLU/MaxPool/AvgPool/GAP/Flatten : 0 paramètre entraînable**. BatchNorm, si ajoutée plus tard, possède éventuellement poids/biais entraînables **et** statistiques buffers non entraînables ; elle ne fait pas partie de la version pédagogique minimale proposée ici.

### 4.3 [E] Mathématiques du pooling et de sa dérivée

Pour fenêtre synthétique `[[1,4],[3,2]]` : MaxPool = 4 ; AvgPool = `(1+4+3+2)/4=2,5`. Si le gradient aval de la sortie vaut 6 : MaxPool transmet `[0,6;0,0]` vers l'élément maximal unique ; AvgPool transmet `6/4=1,5` à chacun. Pourquoi ? Pour `m=max(x_i)`, au maximum unique, une faible variation d'un autre élément ne change pas `m`, alors qu'une variation du maximum le change de même amplitude. Pour `a=(1/n)Σx_i`, `∂a/∂x_i=1/n`. En cas d'égalité des maxima, l'implémentation choisit un chemin de gradient ; ne pas présumer d'une répartition uniforme. Avec padding, `AvgPool2d` possède des règles de dénominateur (`count_include_pad`) : vérifier la configuration avant de calculer. Pour `AdaptiveAvgPool2d((1,1))`, chaque canal est moyenné sur ses `H×W` positions et reçoit un gradient aval partagé `1/(H×W)` fois par position.

### 4.4 [E] Dériver la règle de chaîne

Si `u=f(x)`, puis `L=g(u)`, une petite variation `dx` produit `du≈f'(x)dx`, puis `dL≈g'(u)du`. Donc `dL/dx = (dL/du)(du/dx)`. Pour un neurone `z=wx+b`, `a=ReLU(z)`, `L=1/2(a−y)²` :

`dL/da=(a−y)` ; `da/dz=1[z>0]` ; `dz/dw=x`, `dz/db=1`, `dz/dx=w`. D'où `dL/dw=(a−y)1[z>0]x`, `dL/db=(a−y)1[z>0]`, `dL/dx=(a−y)1[z>0]w`. **Exemple corrigé :** `x=2,w=3,b=−1,y=4` → `z=5`, `a=5`, `L=0,5`, `dL/dw=2`, `dL/db=1`, `dL/dx=3`. Le gradient est une **sensibilité locale**, pas le changement de poids déjà effectué. Si `z<0`, la branche ReLU vaut zéro et les dérivées correspondantes sont nulles.

**Cas convolution mono-canal à une position :** `z = w1*x1+w2*x2+b`, donc `∂z/∂w1=x1`, `∂z/∂w2=x2`, `∂z/∂b=1`. Avec plusieurs positions `t`, un poids partagé intervient partout : `∂L/∂w1=Σ_t (∂L/∂z_t)x_{t,1}`. Voilà l'origine du **somme des gradients sur positions et exemples** pour un filtre convolutionnel, en tenant compte du padding/stride/dilation. La rétropropagation vers un pixel additionne les contributions de toutes les fenêtres qui le traversent. [A] Le produit jacobien-vecteur formalise les couches à plusieurs sorties.

### 4.5 [E] Logits, Softmax et CrossEntropyLoss dérivés

Les logits `z=(z_1,…,z_K)` sont des scores réels non bornés, **pas des probabilités**. Pour classes exclusives : `p_j=exp(z_j)/Σ_k exp(z_k)` ; chaque `p_j>0`, `Σp_j=1`. Pour stabilité numérique, remplacer `z_j` par `z_j−max(z)` : les facteurs `exp(−max(z))` se simplifient au numérateur et dénominateur, donc la probabilité reste identique. Un exemple `z=[2,1,0]` donne approximativement `[0,6652;0,2447;0,0900]` (arrondis).

Pour cible index `y`, la vraisemblance attribuée à la bonne classe est `p_y`. Minimiser la surprise `−log(p_y)` donne `L=−z_y+log(Σ_j exp(z_j))`, version stable via log-sum-exp. La dérivée est : `∂L/∂z_j = (exp(z_j)/Σ_k exp(z_k)) − 1[j=y] = p_j−1[j=y]`, puisque `∂log(U)/∂z_j=(1/U)∂U/∂z_j`. Avec **moyenne simple** sur un batch de B observations et **sans pondération, masquage ni label smoothing** :

`∂L_batch/∂z_{i,j} = (p_{i,j} − 1[j=y_i])/B`.

Exemple fictif B=1, z=[0,0,0], y=1 : `p=[1/3,1/3,1/3]`, `L=ln(3)≈1,0986`, gradient logits `[1/3,−2/3,1/3]`. Avec B=2 et moyenne, chaque contribution est divisée par 2. **PyTorch `CrossEntropyLoss` attend les logits bruts**, ne pas passer `softmax(logits)` avant la perte. Pour cibles par indices, `target.shape=[B]` et `dtype=int64`; la sortie modèle `[B,K]`. La variante « distribution de probabilités » possède un autre format de cible et doit être contractualisée séparément. CE n'est pas applicable par défaut si les catégories se recouvrent ou sont incertaines ; audit préalable G03/contrat Data.

## 5. Dimensions et paramètres — trois blocs complets

### 5.1 [E] Architecture pédagogique **candidate**, non décision irrévocable

Pour rendre les formules vérifiables, on **illustre** trois blocs `Conv2d(3,16,3,padding=1) → ReLU → MaxPool2d(2,2)` ; puis `Conv2d(16,32,3,padding=1) → ReLU → MaxPool2d(2,2)` ; puis `Conv2d(32,64,3,padding=1) → ReLU → MaxPool2d(2,2)` ; `AdaptiveAvgPool2d(1)` → `Flatten` → `Linear(64,K)` **sans Softmax interne**. Stride des convolutions 1, dilation 1, groups 1, biais vrais. **Ce choix 16/32/64, MaxPool et les autres valeurs ne sont qu'un exemple reproductible sur papier** ; un arbitrage du futur contrat IA sera requis pour en faire l'architecture finale. Aucun BatchNorm, Dropout ni augmentation ajouté implicitement. Entrée illustrative RGB `[16,3,224,224]`, K=3 conditionnel.

| Couche | Dimensions de sortie | Calcul spatial | Paramètres (biais compris) |
|---|---|---|---:|
| Entrée | `[16,3,224,224]` | — | 0 |
| Conv1 3→16, k3 p1 s1 | `[16,16,224,224]` | `(224+2−3)/1+1=224` | 16×(3×9+1)=**448** |
| ReLU1 | `[16,16,224,224]` | inchangé | 0 |
| MaxPool1 k2 s2 | `[16,16,112,112]` | `(224−2)/2+1=112` | 0 |
| Conv2 16→32 k3 p1 s1 | `[16,32,112,112]` | 112 | 32×(16×9+1)=**4 640** |
| ReLU2 | `[16,32,112,112]` | inchangé | 0 |
| MaxPool2 | `[16,32,56,56]` | 56 | 0 |
| Conv3 32→64 k3 p1 s1 | `[16,64,56,56]` | 56 | 64×(32×9+1)=**18 496** |
| ReLU3 | `[16,64,56,56]` | inchangé | 0 |
| MaxPool3 | `[16,64,28,28]` | 28 | 0 |
| GAP 1×1 | `[16,64,1,1]` | moyenne 28×28 | 0 |
| Flatten | `[16,64]` | 64 caractéristiques | 0 |
| Linear 64→3 (conditionnel) | `[16,3]` | — | 64×3+3=**195** |
| **Total** | **[16,3]** | — | **23 779** |

**Vérification :** 448+4 640+18 496+195 = 23 779 paramètres. Si toutes ces couches sont dégelées, **trainables=23 779**, et le nombre de tenseurs de paramètres n'est pas leur nombre d'éléments. Le dernier batch de taille 7 donne `[7,3]`, pas `[16,3]`. Pour K générique : `P_total=23 584 + 65K` (les trois convs totalisent 23 584 ; tête 65K). Ainsi **la sortie à trois logits n'est pas une approbation du mapping 0/1/2**. Recompter dans le runtime futur, car toute modification de couche/biais change le total.

### 5.2 [A] Exemple supplémentaire avec stride et dimensions non divisibles

Entrée `[4,3,225,221]`, conv k3 p1 s2 vers `H=floor((225+2−3)/2)+1=113`, `W=floor((221+2−3)/2)+1=111`, canaux C_out=8 → `[4,8,113,111]`. MaxPool k2 s2 par défaut `floor((113−2)/2)+1=56`, `floor((111−2)/2)+1=55` → `[4,8,56,55]`. Ne pas arrondir à 112/110 avant de compter ; ne pas croire que pool conserve les canaux par accident : il les conserve par définition dans ce cas.

## 6. Technologies sélectionnées et statut

**[E]** Python **3.12** de référence ; PyTorch et torchvision en **paire candidate 2.14.x / 0.29.x**, repli contrôlé 2.13.x / 0.28.x après vérification de compatibilité (pas de lock résolu). `torch`, `torch.nn`, `torch.autograd`, `Dataset/DataLoader` (G04), `pytest` ; CPU ou GPU après contrôle de capacité. PyTorch/torchvision restent **non installés et non testés dans ce projet**. Toutes les pages officielles consultées en rubrique 19 sont des documentations publiques, éventuellement de version `stable` différente de la paire candidate : revalidation nécessaire étape 10 et lors du lock. **[A]** profiler, AMP, activation checkpointing, `torch.compile` après mesures ; non requis ni activés dans G05. G07 prendra en charge AdamW, scheduler, précision mixte et politique d'arrêt.

## 7. Entrées/sorties, contrats et frontières

**[E] Entrée autorisée :** M2 reçoit uniquement la **vue train/val attestée** selon contrat Data V1.1 §§8.2.1–9 et G04. M2 ne reçoit pas les manifestes globaux, les données ni les chemins et hashes des tests interne/externe, les noms de patients ou les caches réservés. Les chemins relatifs privés, tailles et hashes des originaux train/val autorisés restent accessibles uniquement au périmètre Data/IA habilité, conformément au contrat Data §8.2.1. Ils ne figurent jamais dans les métadonnées retournées par le Dataset, les logs exposés ou les sorties API. L'interface future `Dataset.__getitem__(i)` est **exactement** `(image,target,metadata)` : image `[3,224,224]` `torch.float32` si recette retenue et approuvée ; target scalaire `torch.int64` seulement pour classes exclusives confirmées ; metadata limitée à `image_id`, `source`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `split` (strings). Collation → images `[B,3,224,224]`, cibles `[B]`, métadonnées par champ. Une forme différente exige adaptation **explicite** du contrat et du modèle, jamais un `reshape` silencieux. **Pas de conversion DICOM, de normalisation additionnelle ou de changement de classe dans G05** : G03 fournit la démarche et les recettes candidates ; la recette définitive de preprocessing dépend des audits réels, des preuves de compatibilité et de la validation avant gel. Elle sera versionnée et appliquée sans divergence à la validation, au test et à l’inférence (G10). Aucune normalisation, interpolation ou géométrie définitive n’est fixée ici.

**[E] Sortie de la baseline :** logits `[B,K]`, `K=3` uniquement après audits. Softmax **hors modèle** pour l'affichage futur ; la loss reçoit logits. Futures traces : version de dataset, `view_id`, mapping/preprocess/split, configuration de modèle, seed, version logiciel et checkpoint autorisé. `model_config.json`, interface d'export et bundle seront contractés S6.8 puis traités G10, pas inventés maintenant. Pas de retour de données réelles ni de scores vers l'interface à ce stade.

## 8. Chemins exacts du repository V1.1

| Chemin canonique | Responsabilité future | Action **aujourd'hui** |
|---|---|---|
| `docs/guides/G05_pytorch_cnn_baseline.md` | Guide pédagogique | **CONSERVER** après remplacement par cette version finale |
| `src/pneumovision/models/baseline.py` | Architecture CNN | **CONSERVER comme cible**, ne pas créer |
| `src/pneumovision/training/train.py` | Boucle réutilisée G07 | **CONSERVER comme cible**, ne pas créer |
| `configs/train_baseline.yaml` | Config modèle / entraînement | **CONSERVER comme cible**, ne pas créer |
| `tests/models/test_shapes.py` | Tests formes/params | **CONSERVER comme cible**, ne pas créer |
| `src/pneumovision/data/dataset.py` | M1 et G04 | **CONSERVER**, non dupliqué |
| `configs/labels.yaml`, `configs/preprocess.yaml` | Contrat Data / G03 | **CONSERVER**, aucun mapping modifié |
| `docs/contracts/data_schema.md` | Contrat V1.1 normatif | **CONSERVER** |
| `docs/contracts/model_contract.md` | Futur S6.8 | **NE PAS CRÉER** |
| `docs/management/DECISIONS.md` | Décisions consolidées | **CONSERVER inchangé** |
| `docs/management/STATUS.md` | Historique et état | Ajouter uniquement la session S6.6 |

La nomenclature `docs/management/` du dépôt V1.1 prévaut sur les copies `STATUS.md`/`DECISIONS.md` présentes à la racine de certaines archives historiques. Aucun chemin de code existant n'est déclaré écrit ou exécuté.

## 9. Réalisation future en petites sous-étapes (**non effectuée**)

**Gates avant tout travail :** validation intégrale de préparation (étapes 6–11), revue des contrats, accès autorisés, isolation des tests, environnement contrôlé. Puis : (1) lecture de batchs **synthétiques** et formes/dtypes ; (2) sur papier, calcul de chaque conv/pool ; (3) création de `baseline.py` par bloc et tests de formes ; (4) contrôle du comptage de paramètres et de gradients sur petites fixtures ; (5) forward et CE sur labels **fictifs** ; (6) backprop et assertions numériques sur petits tenseurs ; (7) raccordement train/val autorisé, seulement après audit et recette ; (8) boucle d'entraînement, checkpoints et expériences en G07. **Ne pas coller ici un script complet opérationnel.** Chaque bloc comporte explication entrée/sortie, tests et preuve de validation avant le suivant.

## 10. Exemples fictifs et exercices corrigés

### Exercice E1 [E] — formes et paramètres

**Énoncé :** `[8,3,64,64]` → Conv(3→10,k5,p2,s1) → ReLU → MaxPool(k2,s2) → Conv(10→20,k3,p1,s2) → GAP → Linear(20→3), biais activés. Calculer toutes les formes et paramètres.

**Correction :** conv1 : `(64+4−5)+1=64`, sortie `[8,10,64,64]`, poids `10×(3×25+1)=760`. Pool : `[8,10,32,32]`. Conv2 : `floor((32+2−3)/2)+1=16`, `[8,20,16,16]`, poids `20×(10×9+1)=1820`. GAP `[8,20,1,1]`, Flatten `[8,20]`, Linear `[8,3]`, poids `20×3+3=63`. **Total = 760+1820+63 = 2643**, tout entraînable dans cette architecture fictive.

### Exercice E2 [E] — forward et backward scalarisés

**Énoncé :** `z=wx+b`, `a=ReLU(z)`, `L=1/2(a−y)^2` pour `w=−1`, `x=3`, `b=5`, `y=1`. Déduire gradients et pas SGD fictif `η=0,1`.

**Correction :** `z=−3+5=2`; `a=2`, `L=0,5`. Dérivées : `dL/da=1`, `da/dz=1`, `dL/dw=3`, `dL/db=1`, `dL/dx=−1`. Pas : `w_new=−1−0,1×3=−1,3`, `b_new=5−0,1×1=4,9`. Le calcul ne représente pas un entraînement réel.

### Exercice E3 [E] — softmax/CE

**Énoncé :** logits `[0,0,0]`, cible index 2, B=1. Trouver `p`, CE, gradient. **Correction :** `p=(1/3,1/3,1/3)`, `L=ln3≈1,0986`, `dL/dz=(1/3,1/3,−2/3)`. Un softmax préalable à la CE PyTorch serait incorrect ; la dérivée simple résulte de la combinaison CE-logits.

### Exercice E4 [E] — mémoire

**Énoncé :** calculer le coût d'un batch `[16,3,224,224]` float32 et de Conv1 `[16,16,224,224]` float32. **Correction :** entrée `16×3×224×224×4=9 633 792` octets = **9,1875 Mio** ; sortie `16×16×224×224×4=51 380 224` octets = **49 Mio**. Ce sont des volumes de tenseurs, pas le pic GPU mesuré. Poids de 23 779 float32 = **95 116 octets** (≈92,89 KiB) uniquement pour les paramètres.

### Exercice E5 [A] — pooling backward

Fenêtre 2×2 `[1,4;3,2]`, gradient aval 8. MaxPool distribue `[0,8;0,0]` ; AvgPool distribue `[2,2;2,2]`. Vérifier que la somme des contributions vaut 8 dans chaque cas. Cette égalité ne signifie pas que les dérivées sont identiques spatialement.

## 11. Questions de maîtrise (répondre **avant** de consulter les réponses)

1. Pourquoi `[B,3,H,W]` et non `[B,H,W,3]` pour `Conv2d` standard ? **Réponse :** la convention PyTorch est NCHW.
2. Pourquoi les paramètres d'une conv ne sont-ils pas multipliés par H×W ? **Réponse :** partage des poids.
3. Si stride augmente, les paramètres changent-ils ? **Réponse :** non à canaux, groupes et noyau fixés ; la sortie spatiale change.
4. Quelle différence entre AvgPool local et GAP ? **Réponse :** fenêtre locale vs moyenne spatiale complète par canal.
5. Où passe le gradient d'un MaxPool unique ? **Réponse :** à l'argmax de la fenêtre.
6. `model.eval()` supprime-t-il les gradients ? **Réponse :** non.
7. Pourquoi faut-il conserver les logits avant CE ? **Réponse :** CE intègre log-softmax pour stabilité et dérivée correcte.
8. La somme des scores Softmax prouve-t-elle leur calibration clinique ? **Réponse :** non, seulement une normalisation mathématique.
9. Une cible de trois labels peut-elle automatiquement utiliser CE ? **Réponse :** non, vérifier exclusivité, incertitudes et mapping.
10. Un batch de 16 images occupe-t-il seulement 9,1875 Mio de GPU pendant apprentissage ? **Réponse :** non, activations, gradients, états et espaces temporaires s'ajoutent.

## 12. Commandes futures (documentées, **jamais exécutées ici**)

**Après validation et installation à l'étape 10**, depuis la racine du dépôt, avec environnement déjà activé et profil de dépendances verrouillé :

| Plateforme | Commande future | Entrée / sortie / utilité / erreur possible |
|---|---|---|
| Windows CMD | `python -c "import torch; print(torch.__version__)"` | Version effective ; échec `ModuleNotFoundError` si profil non installé ; **ne pas installer ici** |
| Windows CMD | `python -m pytest tests/models/test_shapes.py -q` | Tests synthétiques créés plus tard ; `file not found` tant que non développé |
| Colab, cellule Python | `import torch; print(torch.__version__, torch.cuda.is_available())` | Lecture environnement, `True` n'est pas garantie de VRAM suffisante ; aucun upload patient |
| Kaggle, cellule Python | `import torch; print(torch.__version__)` | Lecture d'environnement future uniquement si données et cloud autorisés |
| Docker local | **Aucune commande G05** | Packaging/ressources/health appartiennent à G14 après tests et contrats |

**Extraits de code pédagogiques non exécutés** (ne constituent pas une implémentation) :

```python
# FUTUR : démonstration sur tenseurs purement synthétiques, après les gates.
import torch
import torch.nn as nn
x = torch.zeros(2, 3, 32, 32, dtype=torch.float32)
conv = nn.Conv2d(3, 16, kernel_size=3, stride=1, padding=1)
y = conv(x)                 # forme attendue : [2, 16, 32, 32]
n = sum(p.numel() for p in conv.parameters() if p.requires_grad)  # 448
```

```python
# FUTUR : l'entrée de CrossEntropyLoss est le logit, pas un softmax.
logits = torch.zeros(2, 3, requires_grad=True)
target = torch.tensor([0, 2], dtype=torch.long)
loss = nn.CrossEntropyLoss()(logits, target)
# loss.backward() sera étudié avec contrôle des gradients, sans faire d'optimisation ici.
```

## 13. Tests unitaires et intégration **futurs**, assertions et preuves

| ID | Test prévu sur fixtures synthétiques | Assertion attendue | Preuve future |
|---|---|---|---|
| G05-T01 | batch images/cibles | images float32 `[B,3,224,224]`, cibles long `[B]`, fini | log pytest sans données privées |
| G05-T02 | Conv1/Pools/Conv2/Conv3 | formes égales au tableau §5 | test automatique |
| G05-T03 | paramètres | 23 779 **pour l'exemple exact §5**, 448 Conv1 | comptage reproductible |
| G05-T04 | batch variable, B=1 et 7 | logits `[B,K]`, jamais `squeeze` supprimant B | pytest |
| G05-T05 | forward puis CE | perte scalaire finie, classes dans `[0,K−1]` | pytest |
| G05-T06 | backward | gradients `.grad` définis, formes identiques aux poids, finis | pytest |
| G05-T07 | dérivée numérique petit cas | différences finies ≈ autograd dans tolérance justifiée | rapport erreur/tolérance |
| G05-T08 | maxpool/avgpool | forward et répartition du gradient pour maximum unique | pytest |
| G05-T09 | zero_grad | pas d'accumulation entre pas lorsque remise à zéro | pytest |
| G05-T10 | intégration Data→IA autorisée | attestation + version/mapping cohérents ; test inaccessible | contrôle ACL par personnes habilitées, pas de contenu réservé |
| G05-T11 | erreurs de dtype/formes/NaN | rejet explicite, pas de correction silencieuse | pytest |
| G05-T12 | mémoire | mesure CPU/GPU de la configuration réellement retenue, sous environnement attesté | rapport de mesure **futur**, non un seuil inventé |

Les tests d'intégration réels attendent les contrats, l'environnement, les permissions et les audits ; **aucun test du tableau n'a été exécuté**. Une réussite de test synthétique ne prouve ni absence de biais médical ni validité du modèle.

## 14. Erreurs fréquentes, causes et correctifs

| Symptôme | Cause probable | Correctif futur |
|---|---|---|
| `expected input... to have 3 channels` | NCHW erroné ou recette 1 canal | auditer shape et configuration, ne pas tripler en silence |
| erreur de multiplication de matrices | Flatten/tête n'ont pas `F_in` attendu | calculer couche par couche ; utiliser GAP contractuel |
| `expected Long target` | cibles float d'indices | contrat Data : int64, contrôler à l'interface |
| perte aberrante avec CE | softmax appliqué avant CE ou labels mal mappés | utiliser logits bruts, audit mapping |
| `grad is None` | graphe coupé par `detach`, `no_grad`, gel ou pas de `backward()` | vérifier graphe et paramètres ; ne pas activer gradients sur tests réservés |
| accumulation excessive des gradients | absence de remise à zéro | procédure G07 `zero_grad` au bon moment |
| OOM CPU/GPU | activations, batch, workers, copies ou optimiseur | mesurer, réduire lot/workers, revoir profil sans modifier test |
| `NaN` | overflow, données non finies, learning rate | contrôler entrées/logits/gradients et config ; CE stable |
| shape `[K]` au lieu de `[1,K]` | `squeeze()` trop général | conserver axe batch, `flatten(start_dim=1)` |
| fausse classe « normale » | annotation absente prise comme négative | arrêt, retour audit G03/contrat Data |

## 15. Optimisation stockage, RAM, CPU et GPU — prévision non mesurée

**[E]** Pour un tenseur dense contigu : `octets = B×C×H×W×bytes(dtype)`. Une image `[3,224,224]` float32 = **602 112 octets**, soit **0,57421875 Mio** (≈588 KiB). 16 images = 9,1875 Mio, 32 = 18,375 Mio. `float16` pourrait diviser *ce seul tenseur* par deux, mais ne divise pas automatiquement la VRAM d'entraînement par deux et n'est pas le contrat Data. Le poids seul de la baseline fictive 23 779 float32 = 95 116 octets ; gradients de poids peuvent ajouter autant, état d'optimiseur AdamW de deux moments encore ~2×, hors états maîtres, buffers, padding et allocation. Ordre de grandeur naïf poids+grads+2 états AdamW = `4×95 116=380 464 octets` ; **ce n'est pas le pic mémoire**, et les états peuvent être créés paresseusement. L'architecture et l'optimiseur ne sont pas finalisés.

**Activations théoriques principales, B=16 float32, sans copies additionnelles :** sortie Conv1 `[16,16,224,224]` = 49 Mio ; Pool1 `[16,16,112,112]` = 12,25 Mio ; Conv2 `[16,32,112,112]` = 24,5 Mio ; Pool2 `[16,32,56,56]` = 6,125 Mio ; Conv3 `[16,64,56,56]` = 12,25 Mio ; Pool3 `[16,64,28,28]` = 3,0625 Mio. Leur somme ≈ **107,1875 Mio**, plus entrée 9,1875 Mio ; **addition illustrative de tailles logiques**, pas mémoire réellement retenue simultanément. Autograd peut sauvegarder d'autres buffers, indices MaxPool, espaces de travail convolution, gradients d'activations, transferts CPU↔GPU, caches CUDA, workers et mémoire réservée de l'allocateur. En inférence, autograd désactivé économise potentiellement des activations, mais le coût réel dépend du runtime. **Mémoire GPU pic observée >?** Inconnue ; ne jamais promettre qu'une machine passe sans mesure.

**[E] Politique :** évaluer plus tard mémoire et débit pour batch candidats, taille du dernier batch, latence CPU et capacité réelle, selon profils autorisés. Ne pas dépasser les postes de l'index V1.1 : Bronze/archives 65 Go, manifestes/audits 3 Go, cache 7 Go, artefacts IA 7 Go, env Python 8 Go, Docker 7 Go, réserve 3 Go = **100 Go cible, 0 DH cible** (non mesurés). Éviter logs, caches ou artefacts contenant le test réservé ; pas de copies physiques inutiles. **[A]** accumulation de gradient, AMP, `torch.profiler`, checkpointing activations : comparer bénéfices et risques uniquement après mesures G07/étape 10 ; le profil de secours CPU peut imposer un batch plus petit et un modèle léger.

## 16. Sécurité, droits, biais et limites scientifiques

**[E]** Le prototype n'est ni un dispositif clinique ni une aide à la décision diagnostique validée. Une opacité radiologique n'est pas une pneumonie confirmée. Les classes et leur ordre restent **non audités/non figés** ; si exclusivité impossible, ne pas maquiller une tâche multilabel en CE exclusive. Respecter le **gate d'accès par usage** du contrat Data, les vues train/val attestées, l'indépendance patient/source et le gel des tests ; ne jamais faire de sélection, de normalisation ajustée, d'analyse d'erreur de développement ou de réglage à partir du test final. Les résultats synthétiques ne permettent aucune revendication médicale. Vérifier, pendant la réalisation, biais AP/PA, appareils/sites, artefacts, annotations, groupes, fuite de domaine, métriques par source et restrictions de publication. Pas d'images, secrets, identifiants ou poids restreints dans Git, prompts, captures ou démo publique. Grad-CAM (G09) **n'est pas une preuve de localisation anatomique**. Les scores Softmax ne sont pas des probabilités cliniquement calibrées (G08).

## 17. Livrables et critères d'acceptation

**Livrable actuel unique :** ce guide Markdown complet et une entrée append-only de suivi S6.6. Pas d'artefacts Python/YAML/poids ou essais. **Acceptation documentaire G05** : (1) trame 1–20 complète ; (2) limites et rôles définis ; (3) interface Data V1.1 exacte ; (4) dérivation conv/dimensions/params/CE/chaîne ; (5) trois blocs dimensionnés et total vérifiable sur papier ; (6) pooling/GAP/activations/gradients expliqués ; (7) exercices corrigés et contrôle de maîtrise ; (8) mémoire en octets/Mio sans prétendre mesurer ; (9) tests futurs, erreurs et commandes **non exécutées** ; (10) ressources officielles consultées ; (11) conventions futures IA laissées à S6.8 ; (12) validation **explicite** de la porteuse, revue M1/M3 encore à obtenir. Conformité documentaire ≠ recette opérationnelle ; G05 n'est pas validé simplement parce qu'il est rédigé.

## 18. Replis A/B/C, priorités P0/P1/P2

**Plan A (prioritaire)** = RSNA + sous-ensemble CheXpert compatible **ou autre complément compatible explicitement approuvé**, avec test interne et source externe indépendante réservée (VinDr de préférence, intégralement hors développement, seul test officiel consensus candidat). **B** = RSNA seul pour développement + source indépendante admissible, sans revendication multisource ; **C** = RSNA seul avec test interne groupé, externe différé et limite explicitée. Les alternatives d'étude de 03 V1.1 sont conservées : PadChest (complément ou externe, jamais les deux), PadChest-GR (priorité d'étude si CheXpert échoue ; parent PadChest non indépendant), REFLACX (exploratoire, images parentes MIMIC-CXR nécessaires), MIMIC-CXR-JPG (faible priorité sans réannotation), CANDID-PTX (réserve exploratoire, cible différente), Shenzhen/Montgomery (No-Go pour la cible généraliste sans nouveau protocole). PadChest externe est un remplacement conditionnel après audit et approbation ; MIMIC-CXR-JPG comme externe exige une nouvelle décision. Toutes ces pistes restent soumises aux gates d'accès, droits, labels, population, groupes, indépendance et budget ; elles ne sont pas des sources sélectionnées. VinDr ne pourrait devenir complément qu'après nouvelle approbation explicite et réservation préalable d'un autre externe compatible, jamais automatiquement ; NIH/RSNA et corpus parents/dérivés ne sont pas indépendants. A→B si complément non admissible et externe admissible ; A/B→C uniquement si aucun externe admissible à temps après examen des alternatives. Toute bascule nécessite preuves et accord avant gel. Le CNN est étudié avec le même code et le protocole propre à chaque plan ; aucun changement de plan déduit d'un score de test. **Si RSNA non admissible : arrêt expérimental**, exercices/fixtures synthétiques techniques uniquement. La baseline sur papier n'engage aucune acquisition et ne présume aucune autorisation VinDr.

**P0 :** tenseurs, conv/pool, dimensions, paramètres, GAP, logits/CE sous exclusivité confirmée, forward/backward et formes + tests de base. **P1 [A] :** grouped/dilated conv, LeakyReLU, variations de pooling, contrôle numérique avancé des gradients, profilage, comparaison mémoire CPU/GPU. **P2 :** nouvelles architectures, segmentation, détecteurs et diagnostics cliniques : hors G05/MVP. Une calibration ou pondération de classe appartient à G08/G07, pas à une décision G05. Aucune valeur de learning rate/batch/époques n'est fixée définitivement ici.

## 19. Ressources officielles vérifiées — consultation du 28 novembre 2026

Les ressources ci-dessous ont été recherchées et leurs pages/résumés de référence vérifiés **sur les sites officiels PyTorch** le 28/11/2026 ; la documentation `stable` peut afficher une version postérieure à la paire candidate. Les lectures détaillées et durées d'étude seront planifiées à l'étape 7/8. **Ne pas confondre vérification documentaire de page avec test d'une API installée.**

| Priorité | Source officielle (lien direct) | Passage/objectif à étudier | État |
|---|---|---|---|
| P0 | [PyTorch — Tensors](https://docs.pytorch.org/tutorials/beginner/basics/tensorqs_tutorial.html) | création, attributs `shape`, `dtype`, `device`, opérations | Page confirmée |
| P0 | [PyTorch — Conv2d](https://docs.pytorch.org/docs/stable/generated/torch.nn.Conv2d.html) | paramètres de construction, forme de poids, formule sortie, groups/dilation | Page confirmée via documentation officielle de la famille Conv2d |
| P0 | [PyTorch — MaxPool2d](https://docs.pytorch.org/docs/stable/generated/torch.nn.MaxPool2d.html) | formes, fenêtre, stride, indices maximum | Référence officielle identifiée ; vérifier passage précis avant apprentissage |
| P0 | [PyTorch — AvgPool2d](https://docs.pytorch.org/docs/stable/generated/torch.nn.AvgPool2d.html) | moyenne, `count_include_pad`, `ceil_mode` | Page confirmée |
| P0 | [PyTorch — AdaptiveAvgPool2d](https://docs.pytorch.org/docs/stable/generated/torch.nn.AdaptiveAvgPool2d.html) | sortie spatiale forcée à 1×1 | Page confirmée |
| P0 | [PyTorch — CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html) | logits bruts, cible par indices, réduction | Page confirmée |
| P0 | [PyTorch — Autograd tutorial](https://docs.pytorch.org/tutorials/beginner/basics/autogradqs_tutorial.html) | graphe, `requires_grad`, `backward`, accumulateurs | Page confirmée |
| P0 | [PyTorch — Automatic differentiation mechanics](https://docs.pytorch.org/docs/stable/notes/autograd.html) | règle de chaîne, graphe et nuances de gradient | Référence officielle ; version à revalider |
| P1 | [PyTorch — Building Models](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html) | `nn.Module`, `forward`, séquences | Parcours officiel identifié |
| P1 | [PyTorch — ReLU](https://docs.pytorch.org/docs/stable/generated/torch.nn.ReLU.html) | activation non linéaire | Référence officielle identifiée |
| P1 | [PyTorch — Linear](https://docs.pytorch.org/docs/stable/generated/torch.nn.Linear.html) | dimension entrée/sortie, poids/biais | Référence officielle identifiée |

**Contrôle de source** : la page `Conv2d` documente forme `[out_channels,in_channels/groups,kH,kW]`; la page `CrossEntropyLoss` indique l'entrée logits ; `AdaptiveAvgPool2d` impose la forme spatiale demandée et `autograd` fournit différentiation automatique. Certains liens non ouverts individuellement sont marqués « identifiés », **pas entièrement vérifiés**. Aucun article médical, cours ou vidéo ne remplace le contrat Data et ses gates.

## 20. Prompt exact pour la future session d'apprentissage et de réalisation

> Après validation de **toute** la préparation (étapes 6–11), vérification réelle des accès/droits et de l'environnement, ouvre la session d'apprentissage G05. Consulte index V1.1, contrat Data V1.1, G04, G05 approuvé, les décisions et le contrat IA finalement approuvé. Commence par tenseurs NCHW/dtypes et calculs de dimensions sur papier ; explique chaque relation à partir de son origine, puis pose-moi des questions et un exercice corrigé **après ma réponse**. Poursuis bloc par bloc : convolution, pooling, GAP, paramètres, forward, softmax/CE, règle de chaîne, gradients et mémoire. N'écris le code d'une sous-étape qu'après compréhension et validation ; n'installe rien sans autorisation. Utilise d'abord des tenseurs synthétiques ; passe aux vues train/val autorisées uniquement après contrôles. Produis commandes adaptées Windows CMD/Colab/Kaggle, assertions et preuves réellement obtenues, journal des fichiers/décisions/tests, sans accès au test final ni revendication clinique. Ne fige pas le mapping et n'invente ni mesures ni résultats.

---

### Bilan documentaire de rédaction S6.6 — historique conservé

- **Rédigé :** G05 V1.0, **validation en attente**. Index 1/1 validé ; guides 5/15 rédigés, **4/15 validés** ; contrats 1/3 rédigé et validé ; **7/19 livrables rédigés, 6/19 validés**. Étapes de préparation validées : 5/11 (45,5 %, étape 6 non clôturée).
- **Décisions :** 38 conservées, **aucun nouvel arbitrage** ; la configuration 16/32/64 est un exemple non normatif. `DECISIONS.md` inchangé.
- **Vérifications faites :** relecture documentaire index V1.1 / contrat Data V1.1 / G04 ; consultation Web de documentation officielle PyTorch, calculs manuels présentés. **Tests techniques exécutés : aucun.** Git réel, imports, calculs sur machine, mémoire CPU/GPU, licences, accès, implémentation et déploiement : **non vérifiés / non réalisés**.
- **Blocages :** audits mapping/recette/droits, plan A/B/C opérationnel, isolation des tests, capacité et locks, validation M1/M3 et synchro Git. Vérifications étapes 10/11 et confirmation J1 à venir.
- **Prochaine action :** validation explicite de G05 ; **puis seulement** préparer S6.7/G06. Contrat IA après G06, pas avant.

## Journal de validation finale — 28 novembre 2026

La porteuse a explicitement validé G05 V1.0 sur le plan documentaire. Les deux précisions demandées sont intégrées aux §§3.1, 7 et 18 : maintien de toutes les alternatives de l’étape 03 V1.1 dans le Plan A et dépendance de la recette définitive de preprocessing aux audits réels. Aucun nouvel arbitrage, aucune modification de DECISIONS.md, aucun mapping ou hyperparamètre figé. Les autres contenus et exercices de G05 sont conservés. La revue individuelle M1/M3 et les preuves opérationnelles restent à obtenir. Le statut historique ci-dessus décrit la rédaction initiale et ne prévaut pas sur cette validation. À cet instant, index 1/1, guides 5/15, contrat 1/3 validés ; 7/19 livrables validés, 5/11 étapes de préparation validées. G06 est la prochaine sous-étape documentaire autorisée ; le contrat IA attend la validation de G06.

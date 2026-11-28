# G06 — DenseNet121 et Transfer Learning | PneumoVision AI

**Version : V1.0 — finale validée explicitement sur le plan documentaire**  
**Séquence :** S6.7 — Medical AI Engineering · 28 novembre 2026  
**Chemin canonique :** `docs/guides/G06_densenet121_transfer_learning.md`  
**Pilote :** M2 ; **revue :** M1 (interface Data, recette, droits), M3 (future intégration).  
**Références normatives :** index 06 V1.1, contrat Data V1.1 §§8–9, étapes 01–05 V1.1, G01–G05 V1.0 validés par la porteuse, 38 décisions (D01–D10, A02-01–07, P3-1–6, T04-01–08, S05-01–07). Le contrat IA sera préparé à S6.8 après validation G06 ; ce guide ne le remplace pas.  
**Portée :** préparation documentaire seulement. Aucun poids acquis, aucun code exécuté, aucune installation, donnée clinique, performance ou mesure matérielle. Les résultats numériques sont des calculs sur papier ou des spécifications publiées. **[E/P0]** essentiel ; **[A/P1]** approfondissement facultatif ; **[P2]** hors MVP. Les paramètres de structure officiels de DenseNet121 ne sont pas des hyperparamètres d'entraînement figés pour le projet.

## 1. Objectifs et acquis mesurables

À la fin de la future session de réalisation, savoir expliquer la différence entre CNN séquentiel, réseau résiduel et DenseNet ; suivre la concaténation et le growth rate ; calculer toutes les dimensions et tous les paramètres de DenseNet121 ; distinguer backbone, tête, poids préentraînés, buffers et gradients ; expliquer pourquoi `requires_grad=False` ne suffit pas à figer BatchNorm ; préparer un extracteur fixe et une tête entraînable sur des fixtures ; vérifier la compatibilité du preprocessing sans dégrader les informations radiologiques. Savoir interpréter les API torchvision sans entraîner maintenant.

Acquis attendus : reconstruire de mémoire les quatre blocs 6/12/24/16 ; obtenir 1024 caractéristiques ; retrouver le total des paramètres et des trainables ; résoudre les exercices de §10 et les questions de §11 ; proposer les assertions de §13. Aucun acquis pratique n'est attesté aujourd'hui.

## 2. Prérequis et dépendances

G01 : pixels et formats ; G02 : droits ; G03 : qualité et recettes candidates ; G04 : groupes/splits, livraison de vues train/val attestées, Dataset/DataLoader ; G05 : NCHW, convolution, pooling, paramètres, dérivation, GAP, logits et CE. G06 ne répète pas leurs démonstrations. Notions Python utiles : attribut d'objet, module, liste, itération et appel de fonction. Mathématiques : somme arithmétique, matrice, moyenne/variance, règle de chaîne. Réalisation seulement après préparation complète, revue des contrats, droits et contrôles étapes 10/11 et J1.

Ordre maintenu : G05 validé → G06 → contrat IA → G07 (optimisation, fine-tuning et multisource) → G08 (métriques) → G09 (Grad-CAM) → G10 (inférence). La future expérience E2 reprend le backbone gelé sur RSNA ; E3/E4 dépendent du protocole de G07. Aucune sélection sur test.

## 3. Concepts théoriques progressifs

### 3.1 [E] Pourquoi un modèle plus profond que notre CNN de référence ?

G05 fournit un témoin simple, entraîné à partir d'une initialisation non préentraînée. Il est utile pour vérifier le pipeline, comprendre l'apprentissage et disposer d'une comparaison expérimentale. DenseNet121 offre une représentation plus profonde et réutilise explicitement les caractéristiques à l'intérieur de chaque bloc. Les poids ImageNet peuvent donner un point de départ plus informatif que des poids aléatoires. Cette stratégie est cohérente avec le temps et le volume de données conditionnels du projet. Ce sont des motivations scientifiques, pas une preuve que DenseNet sera meilleur sur les CXR.

| Modèle | Transmission de l'information | Avantage recherché | Limite / place dans le projet |
|---|---|---|---|
| CNN classique séquentiel (G05) | x_l = H_l(x_{l-1}) | simplicité et témoin interprétable | réutilisation indirecte ; référence retenue |
| ResNet | x_l = F_l(x_{l-1}) + raccourci(x_{l-1}) | chemin résiduel facilitant l'optimisation profonde | addition exige formes compatibles ou projection ; comparateur conceptuel, pas nouveau modèle MVP |
| DenseNet | x_l = H_l([x_0,x_1,…,x_{l-1}]) | accès direct aux cartes antérieures du bloc et nouveaux canaux | accumulation de cartes et mémoire ; modèle de transfert retenu |

`H_l` représente une transformation apprise. Les crochets représentent une concaténation, pas une somme. ResNet et DenseNet sont eux-mêmes des familles de CNN : ce n'est pas CNN contre réseau non convolutionnel. Un bloc résiduel usuel additionne les cartes ; un Dense Block préserve les cartes en les juxtaposant. Il n'y a pas de concaténation directe de toutes les cartes de toutes les résolutions du réseau : une transition transforme la sortie d'un bloc avant d'entrer dans le suivant. Source historique : Huang et al., CVPR 2017 ; He et al., CVPR 2016 (voir §19).

### 3.2 [E] Connexions denses : la concaténation

Supposons une entrée x0 de 4 canaux, et trois couches produisant chacune 2 nouveaux canaux. La première reçoit 4 et produit x1 de 2 ; la deuxième reçoit [x0,x1] de 6 et produit x2 de 2 ; la troisième reçoit [x0,x1,x2] de 8 et produit x3 de 2. La sortie du bloc [x0,x1,x2,x3] comporte 10 canaux. Les cartes initiales restent accessibles sans devoir être recréées. La concaténation ne possède aucun poids. Avec NCHW, l'axe concerné est `dim=1`, et B,H,W doivent être égaux.

```text
x0 (4) ───────────────┬─────────────┬──────────────┐
       H1(x0) → x1(2) ┴─────────────┼──────────────┤
       H2([x0,x1]) → x2(2) ─────────┴──────────────┤
       H3([x0,x1,x2]) → x3(2) ─────────────────────┤
                     concat(x0,x1,x2,x3) → 10 canaux
```

Un exemple avec deux vecteurs [1,2] et [3,4] : addition = [4,6] (2 valeurs), concaténation = [1,2,3,4] (4 valeurs). En image, ce sont les axes canaux qu'on juxtapose, pas des morceaux d'image côte à côte. La somme de gradients vers une carte réutilisée provient des différents chemins de calcul (règle de chaîne G05). [A] Pour concaténation y=[a,b] et gradient aval g, le gradient vers a est la tranche correspondant à a, et celui vers b la tranche correspondant à b ; si a alimente d'autres branches, autograd additionne leurs contributions. Ce mécanisme facilite la circulation du signal, sans garantir l'absence de gradient faible.

### 3.3 [E] Dense Layer, Growth Rate et Bottleneck

Dans la variante DenseNet-BC de torchvision, chaque Dense Layer utilise :

```text
concaténation des cartes précédentes [B,C,H,W]
  → BatchNorm(C) → ReLU → Conv 1×1 (C → 128, sans biais)
  → BatchNorm(128) → ReLU → Conv 3×3 (128 → 32, stride 1, padding 1, sans biais)
  → nouvelles cartes [B,32,H,W]
  → ajout à la liste des cartes du bloc
```

Le **growth rate k=32** est le nombre de nouveaux canaux produits par chaque Dense Layer, pas le nombre de canaux totaux de sa sortie concaténée. Le multiplicateur `bn_size=4` fixe la largeur intermédiaire `4k=128`. La convolution 1×1 combine les canaux à chaque position et limite le coût de la convolution spatiale 3×3 quand l'entrée contient beaucoup de canaux. Elle ne réduit pas toujours les canaux : une entrée de 64 devient 128 dans la première couche. Le terme bottleneck désigne ici la structure intermédiaire de largeur contrôlée. La convolution 3×3 ajoute les nouvelles caractéristiques locales. Les couches suivantes concatènent ces 32 nouvelles cartes avec toutes les cartes antérieures du même bloc. La configuration officielle utilise `drop_rate=0` par défaut ; aucune modification imposée.

### 3.4 [E] Dense Blocks et Transition Layers

DenseNet121 possède 4 Dense Blocks contenant respectivement 6, 12, 24 et 16 Dense Layers. Dans un bloc, H,W restent constants et C augmente de 32 par couche. Une Transition Layer entre deux blocs réalise BN → ReLU → conv 1×1 sans biais → AvgPool 2×2 de stride 2. Le 1×1 réduit les canaux à `floor(C/2)` dans l'architecture torchvision ; le pooling divise approximativement la taille spatiale par deux. Les valeurs exactes de la structure originale sont conservées pour charger les poids.

Pourquoi « 121 » ? Selon la convention de comptage de l'architecture : 1 convolution initiale + 2 convolutions par Dense Layer × (6+12+24+16) + 3 convolutions de transition + 1 couche de classification = 1+116+3+1=121. BN, ReLU, pooling, concat et Flatten ne sont pas comptés comme couches pondérées dans cette convention. Ce n'est pas le nombre de modules retournés par `model.modules()`.

### 3.5 [E] Backbone, Feature Extraction et Transfer Learning

Un backbone est la partie qui transforme l'image en représentation. Ici `model.features` produit une carte `[B,1024,7,7]` pour une entrée 224² ; puis ReLU, GAP et Flatten donnent `[B,1024]`. La tête `model.classifier` combine ces 1024 valeurs en logits. Les poids officiels `DenseNet121_Weights.IMAGENET1K_V1` ont été préentraînés sur ImageNet-1K (catégories d'images naturelles, pas radiologiques). Les premières couches peuvent capturer des motifs visuels généraux et les couches profondes des combinaisons de motifs ; la transférabilité vers CXR doit être mesurée. Les 1000 catégories originales n'ont pas de correspondance directe avec les catégories médicales.

Trois scénarios à distinguer : (1) entraînement depuis zéro : poids aléatoires dans tout le réseau ; (2) **Feature Extraction** E2 : backbone préentraîné gelé, nouvelle tête aléatoire entraînable ; (3) fine-tuning E3/E4 : une partie des couches préentraînées devient entraînable selon protocole, à G07. Dans E2, le réseau calcule toujours les activations du backbone ; gel ne veut pas dire supprimer les couches. La tête de classification n'est pas un extracteur de localisation. Un poids préentraîné n'est pas un modèle clinique validé.

### 3.6 [E] Gel des paramètres et comportement de BatchNorm

Un paramètre est un tenseur enregistré dans le modèle, par exemple convolution ou poids/biais de BN et Linear. Le gel met `requires_grad=False`, exclut les paramètres du futur optimiseur et exige l'absence de mise à jour. La BN standard torchvision utilise des paramètres affines gamma/beta et des **buffers** `running_mean`, `running_var`, `num_batches_tracked`. Les buffers ne sont pas des paramètres entraînables et sont présents dans `state_dict`. En mode `train()`, BN calcule les statistiques du lot et actualise ses buffers même quand les paramètres sont gelés et même sous `no_grad`. En mode `eval()`, BN standard avec `track_running_stats=True` utilise ses statistiques accumulées sans les modifier. L'absence de gradients n'est donc pas une preuve que le backbone reste fixe.

Pour E2, la proposition de mise en œuvre cohérente avec « extracteur fixe » est : geler tous les paramètres du backbone, maintenir `features.eval()` pendant l'entraînement de la tête, appeler `classifier.train()` pour celle-ci ; exclure les paramètres gelés de l'optimiseur. Après chaque `model.train()` global, réappliquer `features.eval()` (le mode train se propage récursivement). Pendant la validation, `model.eval()` sur tout le modèle, autograd désactivé pour la prédiction. Le mode `eval` ne bloque pas les gradients à lui seul. G07 précisera la politique BN en cas de dégel et les choix d'optimiseur. Une BN recalibrée sur train serait une variante expérimentale distincte, non autorisée implicitement dans E2.

| Action | Paramètres | Buffers BN standard | Graphe autograd |
|---|---|---|---|
| `requires_grad_(False)` | pas de gradient paramètre | peuvent évoluer en train | possible si d'autres entrées requièrent grad |
| `features.eval()` | ne change pas requires_grad | pas de mise à jour | possible |
| `torch.no_grad()` | pas de graphe pendant le bloc | peuvent évoluer en train | désactivé localement |
| `model.eval()` | ne gèle pas | pas de mise à jour | possible |
| E2 : gel + eval backbone + tête train | tête seule entraînable | backbone stable attendu | tête avec graphe ; backbone normalement sans graphe pour entrée ordinaire |

Ne pas entourer toute la passe de train par `no_grad` : la tête ne pourrait plus apprendre. Un extracteur explicitement sous `no_grad` est possible, mais pas obligatoire si entrées et paramètres sont gelés. `inference_mode` n'est pas à substituer aveuglément pendant la formation d'une tête : des tenseurs d'inférence peuvent être incompatibles avec autograd ultérieur. Grad-CAM nécessite un chemin différentiable même sur modèle gelé : G09 définira la passe dédiée ; ne pas imposer un `no_grad` permanent dans `forward`.

### 3.7 [E] Prétraitement des poids ImageNet et adaptation médicale

La référence officielle du poids IMAGENET1K_V1 propose pour les images naturelles : resize du petit côté à 256 (bilinéaire, aspect conservé), crop central 224×224, mise à l'échelle des intensités vers [0,1] puis normalisation RGB par moyenne `(0.485,0.456,0.406)` et écart type `(0.229,0.224,0.225)`. L'objet `weights.transforms()` représente la recette d'inférence de référence des poids ; il ne valide pas le contenu médical de nos images. La documentation indique PIL ou Tensor CHW/NCHW compatible ; un float déjà en [0,1] ne doit pas être divisé une deuxième fois par 255. Le preset ne remplace pas le décodage DICOM, les LUT/polarité ou l'audit G03.

**Décision existante vs proposition conditionnelle :** poids ImageNet explicitement nommés et entrée 3×224×224 selon 04/05/contrat Data. Le passage à 3 canaux (souvent réplication du gris, pas colorisation) et les statistiques ImageNet constituent une référence candidate pour ces poids. La recette médicale finale dépend des audits réels (formats, intensités, âge, AP/PA, anatomie préservée, marqueurs, géométrie, compatibilité avec poids) et de la revue M1/M2 avant gel. Il ne faut pas appliquer automatiquement le center crop ImageNet s'il coupe une région utile des poumons, ni imposer un étirement anisotrope. Étudier resize direct, resize avec aspect conservé et padding, ou crop uniquement justifié par audit ; ne sélectionner que sur développement. Enregistrer interpolation, antialias, taille, pad, domaine d'intensité, ordre canaux, mean/std et version. Pour le modèle CNN, une recette différente de normalisation ne serait admissible que si déclarée, justifiée et versionnée ; la comparaison doit expliciter ce facteur, conserver les mêmes partitions et objectifs. Les statistiques apprises éventuelles viennent du train seul. Toute divergence avec le contrat Data ou une décision est soumise à avenant avant changement.

Chaîne conceptuelle : original autorisé → recette G03 (décodage, polarité et QA) → géométrie auditée → mise en plage et adaptation de canaux selon ordre versionné → normalisation exactement une fois → tenseur float32 CHW → DataLoader G04 → modèle. Même transformation déterministe val/test/inférence ; augmentation train seulement, pas de flip horizontal automatique sans justification. Affichage/zoom ne modifie pas l'entrée. Ne pas normaliser de nouveau dans `densenet.py`. Si géométrie modifiée, garder les paramètres nécessaires à G09/G10 sans ajouter des champs non contractuels. La validation des poids et de la recette sera formalisée au contrat IA, puis contrôlée en environnement réel.

## 4. Mathématiques utiles — démonstrations

### 4.1 [E] Croissance des canaux

Dans un Dense Block avec C0 canaux initiaux et L Dense Layers, chacune ajoute k cartes et ne retire pas les précédentes. Après l couche(s) : C_l = C0 + l k. Démonstration par récurrence : C_0 est donné ; si C_(l-1)=C0+(l-1)k, alors C_l=C_(l-1)+k=C0+lk. L'entrée de la l-ième couche (numérotation 1…L) possède C0+(l-1)k canaux. La sortie nouvelle de cette couche possède k canaux ; la sortie accumulée du bloc en possède C_l. Pour le premier bloc DenseNet121 : 64+6×32=256. Sa 6e couche reçoit 224 canaux, crée 32, et l'ensemble final compte 256. Les 128 du bottleneck ne sont pas ajoutés à la liste : seules les 32 cartes finales le sont.

[A] Dans un bloc de L couches denses, chaque couche l reçoit l sources (entrée initiale + l-1 sorties) ; le nombre de liaisons directes de ce type est 1+2+…+L = L(L+1)/2. Par exemple 6 donne 21. Ces liaisons logiques ne sont pas autant de matrices de paramètres distinctes ; elles définissent le flux des cartes.

### 4.2 [E] Pourquoi une convolution 1×1 peut réduire le coût ?

Rappel G05 : conv sans biais P=C_in×C_out×Kh×Kw. Pour créer k cartes directement depuis C canaux en 3×3 : P_direct=9Ck. Avec bottleneck m=4k : P_B=Cm+9mk = 4Ck+36k². Pour k=32, C=512 : direct = 512×32×9=147456, bottleneck = 512×128+128×32×9=65536+36864=102400. Économie 45056 poids conv, soit environ 30,6 %. Les BN ajoutent des paramètres, non inclus dans cette comparaison. Seuil sans BN : P_B<P_direct si 36k²<5Ck, soit C>7,2k (=230,4 pour k=32). Pour C=64, direct=18432 alors que B=8192+36864=45056 : le bottleneck n'est pas systématiquement moins coûteux. Le bénéfice augmente lorsque la concaténation élargit l'entrée. Calculs de poids, pas de garantie de débit réel.

### 4.3 [E] Dériver la taille des cartes

Utiliser la relation G05 H_out=floor((H+2P-D(K-1)-1)/S+1). Stem conv 7, stride 2, pad 3, dilation 1 : floor((224+6-7)/2)+1=112. MaxPool 3, stride 2, pad 1 : floor((112+2-3)/2)+1=56. Dans les blocs : 1×1 stride 1 pad 0 conserve H,W ; 3×3 stride 1 pad 1 conserve H,W. Transition AvgPool2d(2,2) : floor((H-2)/2)+1=floor(H/2) ; 56→28→14→7. Pour H=7 et GAP adaptatif 1×1, la moyenne prend les 49 positions de chaque canal. Si taille impaire en transition, arrondi inférieur (ex. 15→7), jamais arrondi au supérieur par défaut. Le contrat cible reste 224².

### 4.4 [E] BatchNorm : origine des paramètres et des buffers

Pour un canal c avec n=B×H×W valeurs x_i, moyenne mu=(1/n)Σx_i ; variance du lot v=(1/n)Σ(x_i-mu)² ; normalisation x_hat=(x-mu)/sqrt(v+eps) ; affine y=gamma_c x_hat+beta_c. Deux scalaires gamma,beta par canal, soit P_BN=2C si `affine=True` standard. Les running_mean/var sont des estimations persistantes, pas des poids optimisés ; PyTorch utilise la variance biaisée pour la normalisation en train et une estimation non biaisée pour la mise à jour de la variance courante. Le momentum BN de la mise à jour courante est distinct du momentum d'un optimiseur. Schématiquement m_new=(1-a)m_old+a m_batch avec a=0,1 par défaut ; aucune valeur à régler ici. Si running_mean=0,5 et mu_batch=1,5 : m_new=0,6 même avec gamma/beta gelés en train. En eval, running_mean reste 0,5. Ce changement de représentation peut fausser une comparaison « extracteur fixe ». Pour n insuffisant, notamment un seul élément par canal en train, BN peut échouer ; ne pas changer le mode sur validation pour contourner silencieusement.

### 4.5 [E] Normalisation ImageNet, exemple numérique

Pour une valeur grise fictive t=0,5 répétée dans R,G,B après adaptation de la plage : z_R=(0,5-0,485)/0,229≈0,0655 ; z_G=(0,5-0,456)/0,224≈0,1964 ; z_B=(0,5-0,406)/0,225≈0,4178. Trois valeurs différentes après normalisation ne créent pas de nouvelles informations physiques : les trois canaux partagent le signal d'origine. Ne pas limiter artificiellement z à [0,1] après standardisation. La normalisation est distincte de BatchNorm : elle est appliquée à l'entrée selon une recette fixe ; BN agit sur les cartes internes, avec statistiques et coefficients propres.

### 4.6 [E] Tête et dérivée de Feature Extraction

Pour chaque image, vecteur a de 1024 caractéristiques ; W de forme `[K,1024]`, b `[K]` ; z=a W^T+b avec a traité comme ligne, donc logits `[B,K]`. Pour K=3 sous hypothèse validée, CE moyenne sur indices de classes donne G=(p-y)/B (G05, cas non pondéré). Dérivation : z_bj=Σ_i W_ji a_bi+b_j ; ∂z_bj/∂W_ji=a_bi et ∂z_bj/∂b_j=1. En sommant les contributions du batch : dW=G^T A `[K,1024]`, db=Σ_b G_b `[K]`, dA=G W `[B,1024]` si demandé. En E2, A est une représentation fixe vis-à-vis de l'optimisation : seules W,b sont mises à jour ; pas de gradient de paramètre backbone. Même avec A constante, dW est généralement non nul. La dérivée dA existe mathématiquement ; le graphe n'a pas nécessairement besoin de la calculer lors de l'entraînement gelé. G07 traitera les pertes pondérées, l'optimiseur et le pas d'apprentissage.

## 5. Dimensions et paramètres — DenseNet121 complet

### 5.1 [E] Traçage complet de la structure torchvision

Notation `[B,C,H,W]`. La colonne B est constante, non fixée ; H=W pour l'entrée contractuelle.

| Étape | Opération | Entrée C×H×W | Sortie C×H×W |
|---|---|---|---|
| Input | recette Data auditée | — | 3×224×224 |
| `features.conv0` | 7×7, s2,p3,bias=False | 3×224² | 64×112² |
| `features.norm0` | BN64 | 64×112² | 64×112² |
| `features.relu0` | ReLU | 64×112² | 64×112² |
| `features.pool0` | MaxPool 3, s2,p1 | 64×112² | 64×56² |
| `denseblock1` | 6 Dense Layers, k32 | 64×56² | 256×56² |
| `transition1.norm/relu` | BN256 + ReLU | 256×56² | 256×56² |
| `transition1.conv` | 1×1, 256→128 | 256×56² | 128×56² |
| `transition1.pool` | AvgPool 2,s2 | 128×56² | 128×28² |
| `denseblock2` | 12 Dense Layers | 128×28² | 512×28² |
| `transition2.norm/relu` | BN512 + ReLU | 512×28² | 512×28² |
| `transition2.conv` | 1×1, 512→256 | 512×28² | 256×28² |
| `transition2.pool` | AvgPool 2,s2 | 256×28² | 256×14² |
| `denseblock3` | 24 Dense Layers | 256×14² | 1024×14² |
| `transition3.norm/relu` | BN1024 + ReLU | 1024×14² | 1024×14² |
| `transition3.conv` | 1×1, 1024→512 | 1024×14² | 512×14² |
| `transition3.pool` | AvgPool 2,s2 | 512×14² | 512×7² |
| `denseblock4` | 16 Dense Layers | 512×7² | 1024×7² |
| `features.norm5` | BN1024 | 1024×7² | 1024×7² |
| ReLU finale (fonctionnelle) | ReLU | 1024×7² | 1024×7² |
| GAP | AdaptiveAvgPool (1,1) | 1024×7² | 1024×1×1 |
| Flatten (start_dim=1) | vectorisation | 1024×1×1 | [B,1024] |
| Tête originale | Linear 1024→1000 | [B,1024] | [B,1000] |
| Tête PneumoVision, en remplacement | Linear 1024→K | [B,1024] | [B,K], K=3 conditionnel |

Les deux dernières lignes sont alternatives, non deux couches en série. Le forward réel torchvision inclut la ReLU après `features`, puis GAP et Flatten ; appeler directement `features` ne donne pas un vecteur 1024.

### 5.2 [E] Dimensions de chacune des 58 Dense Layers

Pour toutes les lignes ci-dessous, C_in est le nombre de canaux après concat des cartes déjà produites ; BN1/ReLU1 conservent C_in ; conv1/BN2/ReLU2 produisent/conservent 128 ; conv2 crée 32 ; concat final de cette étape donne C_out=C_in+32. Chaque ligne conserve la taille spatiale du bloc. Cela explicite toutes les couches internes sans recopier 58 fois les mêmes sous-opérations.

| Dense Layer l | Bloc 1 (56²), C_in→C_out | Bloc 2 (28²) | Bloc 3 (14²) | Bloc 4 (7²) |
|---:|---:|---:|---:|---:|
| 1 | 64→96 | 128→160 | 256→288 | 512→544 |
| 2 | 96→128 | 160→192 | 288→320 | 544→576 |
| 3 | 128→160 | 192→224 | 320→352 | 576→608 |
| 4 | 160→192 | 224→256 | 352→384 | 608→640 |
| 5 | 192→224 | 256→288 | 384→416 | 640→672 |
| 6 | 224→256 | 288→320 | 416→448 | 672→704 |
| 7 | — | 320→352 | 448→480 | 704→736 |
| 8 | — | 352→384 | 480→512 | 736→768 |
| 9 | — | 384→416 | 512→544 | 768→800 |
| 10 | — | 416→448 | 544→576 | 800→832 |
| 11 | — | 448→480 | 576→608 | 832→864 |
| 12 | — | 480→512 | 608→640 | 864→896 |
| 13 | — | — | 640→672 | 896→928 |
| 14 | — | — | 672→704 | 928→960 |
| 15 | — | — | 704→736 | 960→992 |
| 16 | — | — | 736→768 | 992→1024 |
| 17 | — | — | 768→800 | — |
| 18 | — | — | 800→832 | — |
| 19 | — | — | 832→864 | — |
| 20 | — | — | 864→896 | — |
| 21 | — | — | 896→928 | — |
| 22 | — | — | 928→960 | — |
| 23 | — | — | 960→992 | — |
| 24 | — | — | 992→1024 | — |

### 5.3 [E] Comptage des paramètres de chaque groupe

Les convolutions torchvision de ce modèle n'ont pas de biais ; BN affine standard a 2C paramètres ; ReLU, concat, pooling et Flatten n'en ont pas. Une Dense Layer recevant C canaux : BN1=2C ; conv1=C×128 ; BN2=256 ; conv2=128×32×3×3=36864. Donc P_DL(C)=130C+37120. Pour la première (C=64) : 128+8192+256+36864=45440. Pour la deuxième (C=96) : 49600. Chaque nouvelle couche augmente les paramètres de 130×32=4160 par rapport à la précédente du même bloc.

Pour un bloc de L couches : somme C_in=L C0+32×L(L-1)/2, car les entrées sont C0,C0+32,…,C0+(L-1)32. Ainsi P_DB=130[L C0+32L(L-1)/2]+37120L. Pour bloc1 : somme C_in=6×64+32×15=864 ; P_DB=130×864+37120×6=335040. Pour transition C→C/2 : P_T=2C+C×floor(C/2). Pour le stem : 3×64×7²+2×64=9536. Norm finale : 2×1024=2048. Le décompte suivant inclut les paramètres affines BN, jamais les buffers.

| Groupe | Calcul | Paramètres | Cumul backbone |
|---|---|---:|---:|
| Stem | 9408+128 | 9 536 | 9 536 |
| Dense Block 1 | 130×864+37120×6 | 335 040 | 344 576 |
| Transition 1 | 512+256×128 | 33 280 | 377 856 |
| Dense Block 2 | 130×3648+37120×12 | 919 680 | 1 297 536 |
| Transition 2 | 1024+512×256 | 132 096 | 1 429 632 |
| Dense Block 3 | 130×14976+37120×24 | 2 837 760 | 4 267 392 |
| Transition 3 | 2048+1024×512 | 526 336 | 4 793 728 |
| Dense Block 4 | 130×12032+37120×16 | 2 158 080 | 6 951 808 |
| Norm5 | 2048 | 2 048 | **6 953 856** |
| ReLU/GAP/Flatten | 0 | 0 | 6 953 856 |

Original ImageNet : tête 1024×1000+1000=1 025 000 ; total=7 978 856, concordant avec la fiche officielle. Tête candidate K=3 : 1024×3+3=3075 ; total=6 956 931. Pour K quelconque, total=6 953 856+1025K. Les valeurs sont théoriques, à contrôler avec la version retenue lors des tests futurs.

| Scénario théorique, K=3 | Total | Trainables | Gelés |
|---|---:|---:|---:|
| Nouveau modèle sans gel | 6 956 931 | 6 956 931 | 0 |
| E2 backbone fixe | 6 956 931 | 3 075 | 6 953 856 |
| Illustration dégel bloc4 seul + tête, norm5 encore gelée | 6 956 931 | 2 161 155 | 4 795 776 |
| Illustration dégel bloc4 + norm5 + tête | 6 956 931 | 2 163 203 | 4 793 728 |

Les deux derniers cas expliquent le comptage seulement, sans arbitrer la politique G07. Le ratio trainable E2 = 3075/6956931×100 ≈0,0442 %. Cela ne signifie pas 0,0442 % du temps de calcul ni de la mémoire. Un modèle original préentraîné n'est pas automatiquement gelé par torchvision : cette action est à faire explicitement.

[A] Le backbone contient 121 modules BN (1 stem + 2×58 + 3 transitions + 1 finale), représentant 41824 canaux BN au total. Les buffers running_mean/var comptent donc 83648 valeurs float et 121 compteurs scalaires int64 dans la structure standard. Ils sont à considérer dans la sérialisation et les vérifications de gel, mais jamais ajouter au nombre de paramètres. Cette estimation dépend de l'implémentation effective.

## 6. Technologies déjà sélectionnées, versions et état

| Élément | Choix validé / candidat | Statut |
|---|---|---|
| Python | 3.12 référence ; 3.11 repli contrôlé si nécessaire | non installé/testé ici |
| PyTorch / torchvision | 2.14.x / 0.29.x candidat ; 2.13.x / 0.28.x repli contrôlé | locks et compatibilité à étape 10 |
| Modèle | `torchvision.models.densenet121` | structure source consultée ; pas instancié |
| Poids | `DenseNet121_Weights.IMAGENET1K_V1` nommé explicitement | fiche officielle consultée ; aucun fichier téléchargé |
| Perte | CE à logits si exclusivité validée (T04-05) | aucun mapping fixé |
| Tests | pytest, environnement CPU minimal et GPU autorisé si disponible | non exécutés |

La documentation stable ouverte a notamment servi des pages 0.28 / 2.13 alors que des résultats de recherche indiquaient 0.29 / 2.15 ; aucune version ne remplace automatiquement la paire candidate de 04/05. Vérifier la documentation exacte, les wheels et les API à l'étape 10. Ne pas ajouter MONAI, Captum ou autre framework sans besoin approuvé. `DEFAULT` n'est pas le nom de poids retenu dans le projet, même si la documentation consultée l'associe actuellement à V1.

## 7. Entrées/sorties et liens aux contrats

| Interface | Convention / condition |
|---|---|
| Provenance | M2 reçoit seulement la vue train/val attestée, autorisation et versions vérifiées selon Data §§8.2.1–9 et G04. Évaluateur distinct pour tests réservés. |
| Image Dataset | `[3,224,224]` float32, finie, après recette versionnée auditée |
| Cible | scalaire int64 pour catégorie confirmée exclusive, index de `class_order` approuvé ; sinon ne pas lancer CE |
| Métadonnées | exactement `image_id`, `source`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `split` (strings) ; pas de champ nouveau |
| Batch | x `[B,3,224,224]`, y `[B]` int64, métadonnées par champ ; B effectif peut varier |
| Backbone | `[B,1024,7,7]` puis `[B,1024]` après ReLU/GAP/Flatten |
| Modèle | logits `[B,K]` flottants, K=3 conditionnel à audit ; aucun Softmax ajouté avant CE |
| Tête | `Linear(1024,K)` avec biais ; classifier d'origine remplacé après chargement des poids |
| Scores | G08/G10 définiront interprétation et sortie selon contrat IA ; scores non cliniquement calibrés par défaut |

Les formes ci-dessus ne figent pas l'ordre des classes. Exemples A/B/C ou indices synthétiques ne désignent jamais les trois observations réelles. M2 n'accède ni au manifeste global ni aux originaux/références/caches de test ; l'isolation est effective, pas un filtre logique. Erreur de forme, dtype, version, droit, hash ou cible : arrêt sûr et audit, pas de conversion silencieuse ou substitution de donnée. Le preprocessing est partagé avec l'inférence selon Data §9, pas réimplémenté dans le modèle. L'entrée normalisée peut être hors [0,1], finie obligatoire. Aucune définition concurrente de Data ou du futur contrat IA.

## 8. Chemins V1.1 exacts

| Chemin canonique | Rôle | Action actuelle |
|---|---|---|
| `docs/guides/G06_densenet121_transfer_learning.md` | présent guide | AJOUTER |
| `docs/guides/G05_pytorch_cnn_baseline.md` | guide final validé | REMPLACER par version finale |
| `docs/management/STATUS.md` | suivi complet | REMPLACER après comparaison |
| `docs/management/DECISIONS.md` | registre 38 décisions | CONSERVER |
| `src/pneumovision/models/densenet.py` | modèle et préparation du gel | cible future, ne pas créer |
| `configs/train_densenet.yaml` | configuration des expériences E2/E3/E4 | cible future, ne pas créer |
| `notebooks/04_densenet_transfer.ipynb` | progression pédagogique, vérifications | cible future, ne pas créer |
| `src/pneumovision/data/dataset.py` | interface G04 | cible déjà prévue |
| `src/pneumovision/inference/preprocessing.py` | recette partagée, G03/G10 | cible déjà prévue |
| `configs/preprocess.yaml` | recette auditée | cible déjà prévue |
| `configs/labels.yaml` | mapping audité | cible déjà prévue |
| `src/pneumovision/training/train.py` | boucle future G07 | cible déjà prévue |
| `tests/models/test_shapes.py` | assertions modèle et gel | cible future, ne pas créer |
| `tests/models/test_preprocessing.py` | tests recette commune | cible future, ne pas créer |
| `artifacts/runs/<run_id>/` | traces futures des expériences | ne rien produire maintenant |
| `docs/contracts/model_contract.md` | prochain contrat S6.8 | NE PAS COMMENCER |

Les fichiers Python/YAML, notebooks et artefacts sont des cibles d'arborescence uniquement. Les champs du futur `model_config.json` et `preprocess.json`, et la structure de release six fichiers, seront formalisés dans le contrat IA ; aucune nouvelle nomenclature normative ici.

## 9. Réalisation future en petites sous-étapes

### 9.1 [E] Séquence pédagogique

| Sous-étape future | Travail autorisé seulement après gates | Preuve avant de poursuivre |
|---|---|---|
| 1 | calcul concat et dimensions à la main | exercices corrigés |
| 2 | comprendre le modèle officiel et lire sa structure | décompte prévu des blocs et canaux |
| 3 | instancier sans poids sur fixtures synthétiques après environnement validé | formes et paramètres exacts, aucun accès réseau |
| 4 | contrôler provenance/droits des poids nommés ; acquisition seulement autorisée et nécessaire | version, source, hash de confiance si disponible, registre local |
| 5 | remplacer tête et geler le backbone | total/gel/trainables et BN invariants |
| 6 | vérifier preprocessing sur fixtures, puis échantillon autorisé | forme, finitude, géométrie et cohérence recette |
| 7 | tester une passe avant/arrière synthétique de la tête | gradients, buffers et poids gelés inchangés |
| 8 | brancher une vue train/val autorisée | contrôles Data, versions et absence de test accessible |
| 9 | préparer E2 puis entraînement de G07 | contrat IA approuvé, protocole et preuves réelles |

### 9.2 [E] Lecture progressive des appels PyTorch (extraits illustratifs non exécutés)

Les fragments ci-dessous ne sont pas une implémentation de projet. Ils sont des exemples de signatures à expliquer un par un ; aucun fichier Python n'est produit. Ne pas exécuter durant la préparation. La création du modèle sans poids ne remplace pas le chargement contrôlé des poids pour E2.

**Fragment A — distinguer builder et poids.** `torchvision.models.densenet121(weights=None)` construit la structure à initialisation non préentraînée, utile pour tests synthétiques sans téléchargement. `torchvision.models.DenseNet121_Weights.IMAGENET1K_V1` identifie les poids choisis ; `densenet121(weights=...)` peut déclencher un téléchargement si cache absent, donc réservé à la réalisation après autorisation. Aucun usage de `pretrained=True` implicite. Une fois les poids chargés, examiner `model.classifier.in_features` attendu 1024 et `model.classifier.out_features` attendu 1000. Ne pas créer une tête à K classes avant de charger un state_dict ImageNet de 1000 sorties ; le chargement strict échouerait par forme incompatible.

**Fragment B — comprendre le remplacement.** La future opération `model.classifier = nn.Linear(model.classifier.in_features, K)` remplace l'ancienne tête, et non ajoute une seconde tête. La nouvelle couche reçoit par défaut des paramètres entraînables ; l'ordre logique est chargement contrôlé → gel des anciens paramètres → remplacement ou gel explicite du seul `features` → contrôle des paramètres de la tête. `K` n'est issu que de la configuration/mapping audité pour données réelles ; dans une fixture, K=3 est une hypothèse purement technique.

**Fragment C — distinguer mode et gel.** `model.features.requires_grad_(False)` marque les paramètres du backbone non différentiables ; `model.classifier.requires_grad_(True)` garantit la tête entraînable ; `model.features.eval()` fixe le comportement BN standard. `model.train()` global réactive le mode train dans le backbone, donc une future boucle doit rétablir `features.eval()` après cet appel. Ne pas confondre `requires_grad` et `training`. La liste des paramètres à transmettre à l'optimiseur (G07) se limite aux paramètres dont `requires_grad=True`.

**Fragment D — comprendre la propagation avant.** `model(x)` appelle son `forward` et renvoie des logits ; le forward officiel réalise `features(x)` → ReLU → adaptive average pooling → flatten à partir de dim 1 → classifier. `model.features(x)` seul renvoie la carte 4D, pas les logits. `CrossEntropyLoss(logits, y)` reçoit des indices longs confirmés, sans Softmax intermédiaire. Pour une passe de validation, `model.eval()` et un contexte `torch.no_grad()` distinct sont complémentaires. Pour une future passe Grad-CAM on conserve les gradients nécessaires selon G09, sans réentraînement.

**Fragment E — lire des comptages.** `sum(p.numel() for p in model.parameters())` compte tous les paramètres ; `sum(p.numel() for p in model.parameters() if p.requires_grad)` compte les trainables ; différence = gelés. `model.named_buffers()` identifie les statistiques BN ; comparer copie avant/après, pas des références partageant le même stockage. `model.state_dict()` inclut les paramètres et buffers ; une vérification de stabilité compare les valeurs effectives, pas seulement les flags. Aucun état ni poids n'est enregistré ici.

## 10. Exemples fictifs et exercices corrigés

### Exercice 1 [E] — concaténation et gradient

Deux cartes a=[[[1,2],[3,4]]] et b=[[[5,6],[7,8]]] de forme `[1,2,2]` (sans batch). Que donnent addition et concaténation ? Correction : addition `[1,2,2]` contenant [[6,8],[10,12]] ; concat sur axe canal 0 (CHW) : `[2,2,2]`, première carte a et seconde b. Avec batch, axe canal 1. Si gradient de sortie concat par canal est respectivement [[1,2],[3,4]] et [[5,6],[7,8]], les gradients vers a,b sont exactement leurs tranches. Aucun paramètre.

### Exercice 2 [E] — croissance

Bloc fictif C0=48, k=16, L=5, entrée `[4,48,28,28]`. Calculer les entrées de chaque couche, la sortie du bloc et la transition (compression moitié). Correction : entrées 48,64,80,96,112 ; chacune produit 16 ; sortie 128 canaux `[4,128,28,28]`. Transition conv 128→64, puis pool 2/2 donne `[4,64,14,14]`. Connexions directes logiques = 5×6/2=15. Ce bloc n'est pas un choix de modèle du MVP.

### Exercice 3 [E] — dimensions de DenseNet121

Pour `[8,3,224,224]`, retrouver la forme après stem, chaque bloc/transition, GAP et tête. Correction : `[8,64,56,56]` → `[8,256,56,56]` → `[8,128,28,28]` → `[8,512,28,28]` → `[8,256,14,14]` → `[8,1024,14,14]` → `[8,512,7,7]` → `[8,1024,7,7]` → `[8,1024,1,1]` → `[8,1024]` → `[8,3]` pour K=3 fictif. Une forme `[8,50176]` signale un Flatten sans GAP (1024×49). Aucun résultat d'exécution.

### Exercice 4 [E] — compter un bloc à partir de zéro

Dans le bloc 2 (C0=128,L=12,k=32), retrouver les paramètres. Correction : entrées 128 à 480 par pas de 32 ; somme = 12(128+480)/2=3648 ; BN1 totale =7296 ; conv1 totale=466944 ; BN2 totale=3072 ; conv2 totale=442368 ; total=919680. Transition 2 = 2×512+512×256=132096. Vérification avec §5.3. Pour C_in=128, comparer la première Dense Layer 53760 paramètres avec sa suivante 57920, écart 4160.

### Exercice 5 [E] — nouvelle tête et paramètres gelés

Partir du total officiel 7 978 856 et remplacer 1000 sorties par 3. Correction : ancienne tête 1 025 000 ; backbone 6 953 856 ; nouvelle tête 3075 ; total 6 956 931 ; E2 trainables=3075, gelés=6 953 856. Si K=5 fictif, tête=5125, total=6 958 981 ; ne pas considérer K=5 comme changement autorisé du projet. Décompte des paramètres indépendant du batch. Buffers non comptés.

### Exercice 6 [E] — BatchNorm gelée ?

Un étudiant utilise `requires_grad_(False)` puis `model.train()`, et observe que la moyenne courante d'une BN passe de 0,2 à 0,25 avec moyenne de lot 0,7 et momentum 0,1. Est-ce possible ? Correction : oui, (0,9×0,2+0,1×0,7)=0,25 ; les buffers peuvent changer indépendamment du gradient. Il faut conserver `features.eval()` en E2 après tout `model.train()`, et vérifier les buffers. `no_grad()` seul ne résout pas le problème. L'exemple est fictif, pas une observation réelle.

### Exercice 7 [E] — tête et gradient sur caractéristiques fixes

Mini-modèle fictif 2 caractéristiques, 3 classes. A=[1,2] ; W initiale nulle `[3,2]`, b=[0,0,0] ; cible classe abstraite 1 (index milieu, aucun mapping médical). Logits=[0,0,0] ; Softmax=(1/3,1/3,1/3) ; L=ln(3)≈1,0986 ; gradient G=(1/3,-2/3,1/3). Donc dW=[[1/3,2/3],[-2/3,-4/3],[1/3,2/3]] et db=G. Même si A reste fixe, la tête reçoit des gradients. dA=G W=0 ici car W est initialement nulle. Pas de pas d'optimiseur dans cet exercice (G07).

### Exercice 8 [E] — preprocessing et géométrie

Image synthétique 400×800 (H×W). Resize du petit côté à 256 produit 256×512, puis crop centré 224² retire 16 px haut/bas et 144 px gauche/droite à l'échelle redimensionnée. Est-ce automatiquement acceptable pour CXR ? Correction : non, risque de coupe latérale importante ; comparer géométrie conservant l'anatomie et audit G03, sans regarder les tests. Une alternative illustrative resize aspect conservé au plus grand côté 224 donne 112×224 puis padding haut/bas 56/56 ; la valeur de padding et son domaine doivent être audités. Pour pixel t=0,5, les z ImageNet sont ceux de §4.5. Ne pas appeler un crop sur une entrée déjà transformée au risque de double géométrie. Aucun choix final ici.

### Exercice 9 [A] — mémoire d'activations

Avec B=16 et float32, comparer carte de sortie bloc1 `[16,256,56,56]` à bloc4 `[16,1024,7,7]`. Correction : bloc1=16×256×56²×4=51 380 224 octets=49 Mio ; bloc4=16×1024×49×4=3 211 264 octets=3,0625 Mio. La première représente 16 fois la seconde. Ce sont seulement deux cartes, pas un pic mémoire. Une carte accumulée et des intermédiaires de concat peuvent coexister.

## 11. Questions de maîtrise — auto-évaluation future

Ne pas répondre à ces questions en copiant §10 ; produire une justification autonome, puis demander correction pendant la future formation.

1. Pourquoi les 121 couches n'incluent-elles pas tous les modules BN et ReLU ?
2. Comparer addition résiduelle et concaténation avec `[2,64,28,28]` et `[2,32,28,28]` : quelles opérations sont possibles, avec quelles conditions ?
3. Quelle est l'entrée de la 17e Dense Layer du bloc3 ? Quelle est sa sortie nouvelle ? Et sa sortie accumulée ?
4. Calculer sans tableau les paramètres de transition3, puis de la tête conditionnelle K=3.
5. Pourquoi le 1×1 peut augmenter les canaux au début et réduire le coût plus tard ?
6. Pourquoi `weights=...` ne garantit-il ni gel ni compatibilité radiologique ?
7. Que devient une BN gelée en mode train ? Comment prouver l'absence de changement de ses buffers ?
8. Pourquoi ne doit-on pas appliquer `weights.transforms()` sans vérifier la recette G03 ?
9. Expliquer pourquoi les trainables diminuent fortement, mais le forward demeure nécessaire.
10. Pourquoi un `no_grad` permanent dans `forward` gênerait G09 ?
11. Que faire si le mapping exclusif n'est pas prouvé ou une source externe est indisponible ?
12. Comment vérifier la forme de la dernière couche sans effacer le batch ?

Critère pédagogique proposé (non décision de recette scientifique) : répondre correctement à au moins 10/12, et obligatoirement aux questions 3,4,7,8,11 ; refaire les calculs mal maîtrisés avant le code. Aucun seuil de performance clinique.

## 12. Commandes futures Windows CMD / Colab / Kaggle / Docker

**Aucune commande ci-dessous exécutée.** Préconditions : préparation achevée, environnement et locks validés étape 10, audit 11, contrat IA approuvé et accès autorisé selon usage. Pas de commande d'installation, de téléchargement de poids, de montage de données ou de lancement d'entraînement proposée comme action immédiate.

| Contexte | Commande future illustrative (depuis la racine du dépôt, environnement validé) | Entrée / résultat attendu | Erreur possible |
|---|---|---|---|
| Windows CMD | `cd /d "<chemin_du_depot>"` puis `python -m pytest tests/models/test_shapes.py -q` | fixtures synthétiques et futur code ; rapport réel pytest | chemin/env absent, import, test absent |
| Colab / Kaggle | après ouverture d'un checkout autorisé, `%cd <racine_du_depot>` puis `!python -m pytest tests/models/test_shapes.py -q` | mêmes fixtures non médicales, environnement compatible | chemin, quota, import ; pas de transfert de données sans droit |
| CPU sur Windows/Notebook | `python -c "import torch, torchvision; print(torch.__version__, torchvision.__version__)"` (préfixe `!` en notebook) | versions effectives dans environnement approuvé | incompatibilité binaire, module absent |
| Prétraitement | `python -m pytest tests/models/test_preprocessing.py -q` | fixture et future recette ; assertions versionnées | shape, double normalisation, géométrie |

Le test CPU de base ne doit pas télécharger des poids ni dépendre du réseau. Les tests avec poids officiels seront séparés et conditionnés à leur présence vérifiée. Docker d'inférence appartient à G14, pas nécessaire pour étudier G06 ; pas de service lancé. Consigner les sorties réelles seulement lors de l'exécution autorisée.

## 13. Tests unitaires/intégration — futurs, jamais exécutés ici

Les IDs ci-dessous sont des identifiants de tests proposés dans ce guide, pas des décisions supplémentaires. Tolérances numériques à documenter selon dtype/version ; ne pas inventer de valeurs mesurées. Fixtures de formes/poids aléatoires synthétiques pour la majorité des tests ; fixtures préentraînées uniquement si poids autorisés et présents, accès réseau désactivé. BatchNorm vérifiée en mode réel, et en test de gel ne pas réutiliser la même référence mutable comme copie de départ.

| ID | Fichier cible | Cas / action future | Assertion et preuve attendue |
|---|---|---|---|
| G06-T01 | test_shapes.py | structure weights=None | stem, blocs 6/12/24/16, growth32, norm finale, in_features=1024 ; rapport structure |
| G06-T02 | idem | forward B=1 puis B=2, fixture 224² | `[B,K]` fini, B conservé, pas softmax forcée ; shapes/trace |
| G06-T03 | idem | hooks temporaires sur blocs/transitions | formes du tableau §5.1, hooks retirés ensuite |
| G06-T04 | idem | compte paramètres modèle original et tête K=3 fictive | 7 978 856 puis 6 956 931 ; tête 3075, sinon audit version |
| G06-T05 | idem | config E2 gel | trainables exactement tête, 3075 ; noms et comptes gelés ; optimiseur futur exclut backbone |
| G06-T06 | idem | passe synthétique avec CE indices longs | gradient de tête fini, au moins un non nul sur fixture non dégénérée ; gradients de paramètres gelés absents |
| G06-T07 | idem | une mise à jour synthétique de la tête après gel | au moins un paramètre de tête modifié ; paramètres backbone égaux aux copies avant ; pas de performance mesurée |
| G06-T08 | idem | comparer running_mean/var et num_batches_tracked avant/après E2 | buffers identiques, features.training=False, classifier.training=True, après appel global train corrigé |
| G06-T09 | idem | contre-exemple BN train sous `no_grad` sur fixture adaptée | au moins un buffer évolue attendu ; montre que mode est indépendant du gel, test isolé sans modifier modèle E2 |
| G06-T10 | test_preprocessing.py | fixture grise, recette auditée | `[3,224,224]` float32 finie ; normalisation une fois, expected valeurs synthétiques selon snapshot |
| G06-T11 | idem | val et inférence même fixture | équivalence dans tolérance approuvée, géométrie identique et aucune augmentation |
| G06-T12 | test_shapes.py | cible hors range / wrong dtype, mauvaise entrée/version | rejet explicite avant optimisation, pas de réparation silencieuse |
| G06-T13 | idem | test conditionnel poids nommés disponibles | provenance/nom/version/hash, état des couches compatible avant remplacement, aucun téléchargement caché |
| G06-T14 | idem + revue Data G04 | intégration sur vue autorisée ou fixture attestée | versions/formes exactes, aucun accès au test, arrêt sûr si attestation invalide |
| G06-T15 [A] | test_shapes.py | évaluation répétée sur même fixture | sorties stables à tolérance justifiée avec modèle eval ; pas d'inférence clinique ni promesse bit-à-bit intermatériel |

Une CE finie sur fixture ne démontre aucune capacité à classifier des CXR. Les essais devront reporter environnement, commit, IDs, assertions et sorties réelles. Tout échec de compte des paramètres ou changement inattendu de buffers bloque la suite jusqu'à analyse. G09 testera les gradients Grad-CAM séparément.

## 14. Erreurs, causes et correctifs

| Symptôme futur | Cause possible | Diagnostic/correctif proposé |
|---|---|---|
| `size mismatch for classifier` | tête modifiée avant chargement du state_dict ImageNet 1000 | charger poids originaux contrôlés puis remplacer tête ; ne pas ignorer toute incompatibilité |
| `mat1 and mat2 shapes cannot be multiplied` | GAP manquant, ou Flatten incorrect | vérifier `[B,1024]` avant Linear |
| entrée 1 canal alors que modèle attend 3 | recette non conforme | examiner Data/G03 ; aucune modification du stem en silence |
| erreur concaténation tailles différentes | dimensions spatiales incompatibles ou axe incorrect | retrouver bloc, utiliser C uniquement, ne pas concaténer across transitions |
| `element 0 ... does not require grad` | toute la passe sous no_grad ou tête gelée | contrôler requires_grad et portée de contexte |
| gradients absents de la tête | mauvaise sélection d'optimiseur/graphe ; oubli de backward | vérifier les paramètres nommés, contexte, perte ; G07 pour boucle |
| BN évolue malgré gel | `model.train()` propage train | réappliquer features.eval, comparer buffers |
| mauvais dtype cible / CE index hors range | mapping ou conversion erronés | arrêter, auditer class_order et labels confirmés |
| scores incohérents | double normalisation/crop ou mauvais ordre de classe | inspecter version, géométrie, dtype ; pas de recalibrage sur test |
| `CUDA out of memory` | batch/activations/cache, pas seulement poids | réduire batch, profilage autorisé ; G07 pour AMP/accumulation |
| poids non présents ou téléchargement imprévu | constructeur pretrained avec cache absent | stopper, utiliser weights=None pour tests synthétiques ; droits et provenance avant acquisition |
| import torchvision impossible | incompatibilité wheels | revenir au profil validé/repli contrôlé, ne pas installer pendant étape 6 |
| carte Grad-CAM nulle/gradient absent | gel et contexte no_grad inadéquat | reporter à G09 ; passe dédiée et contrôle de cible, pas de modification du modèle sur test |

## 15. Optimisation stockage/RAM/CPU/GPU

### 15.1 [E] Mémoire des poids et états (théorie)

M=P×octets/dtype. DenseNet121 K=3 : 6 956 931×4=27 827 724 octets≈26,54 Mio float32 pour les seuls paramètres ; tête=3075×4=12 300 octets≈12,01 Kio ; backbone=27 815 424 octets≈26,53 Mio. Les paramètres gelés restent en mémoire et sur disque. Les buffers BN standard ajoutent environ 83648×4+121×8=335560 octets, hors métadonnées et format du fichier. Le poids officiel ImageNet est annoncé par torchvision à environ 30,8 MB ; ne pas assimiler taille de téléchargement publiée au calcul exact des tenseurs ou à la future taille d'un checkpoint. Aucune mesure locale.

E2 : gradients de tête float32 théoriques 12 300 octets ; si AdamW est utilisé en G07, deux moments float32 de tête ≈24 600 octets hors compteurs et autres overhead. Tous les paramètres float32 en full train : gradients ≈26,54 Mio et deux moments ≈53,08 Mio ; illustratif, pas une estimation totale de VRAM. `requires_grad=False` ne libère pas le stockage des poids. L'optimiseur, les états, copies, précision et allocations dépendent de l'implémentation ; G07 définira le protocole.

### 15.2 [E] Activations et batch

Pour B=16, float32, quelques cartes prises isolément (octets / 2^20 en Mio) :

| Carte | Forme | Mémoire théorique |
|---|---|---:|
| Entrée | [16,3,224,224] | 9,1875 Mio |
| Conv stem | [16,64,112,112] | 49 Mio |
| Sortie MaxPool stem | [16,64,56,56] | 12,25 Mio |
| Une nouvelle carte de bloc1 (32 canaux) | [16,32,56,56] | 6,125 Mio |
| Bottleneck bloc1 | [16,128,56,56] | 24,5 Mio |
| Sortie DB1 | [16,256,56,56] | 49 Mio |
| Sortie DB2 | [16,512,28,28] | 24,5 Mio |
| Sortie DB3 | [16,1024,14,14] | 12,25 Mio |
| Sortie DB4 | [16,1024,7,7] | 3,0625 Mio |
| GAP/flatten | [16,1024] | 0,0625 Mio |

Multiplier environ par deux si B=32 à dtype identique pour chaque tenseur, mais pas nécessairement le pic global. Dans un bloc dense, les anciennes cartes restent référencées et les concaténations intermédiaires peuvent nécessiter des allocations ; le coût de concat augmente avec les canaux. En E2, pas de stockage de toutes les activations pour calculer des gradients des poids gelés (si entrée sans gradient), mais certaines activations restent nécessaires au forward et à la tête. En fine-tuning, autograd conserve des activations, gradients et états supplémentaires. Un calcul de somme des cartes de ce tableau ne donne ni borne sûre ni mesure de pic. Ajouter workspace convolution, allocations temporaires, runtime CUDA, fragmentation, transferts et caches. RAM et VRAM sont différentes ; le compteur réservé d'un allocateur n'est pas forcément égal au compteur utilisé.

### 15.3 [A] Garde-fous de capacité

Budget local validé comme enveloppe : 100 Go décimaux, Bronze 65 / manifestes-audits 3 / cache 7 / artefacts IA 7 / environnements Python 8 / Docker 7 / réserve 3 ; cible 0 DH. Aucun nouvel arbitrage. Les poids préentraînés et copies/checkpoints/runs doivent être comptés ; éviter duplication, cache non maîtrisé et versions inutiles. Ne pas précharger toutes les images. Stockage d'éventuelles caractéristiques pré-extraites seulement en variante facultative approuvée, limitée à train/val autorisés, clé dataset/preprocess/poids, invalidation, budget et droit ; pas de cache test partagé, et cette variante empêche certaines augmentations dynamiques. Par défaut extraction à la volée. Réduire batch ou travailler CPU sur fixtures si besoin ; GPU local, Colab/Kaggle uniquement autorisés. `memory_efficient=True` (checkpointing DenseNet) est une piste de G07, pas activée ni mesurée ici ; compromis calcul/mémoire à tester et vérifier avec BN et autograd. Aucun GPU minimum garanti, aucun coût ou temps mesuré. Ne pas déplacer des données médicales sur cloud sans droits.

## 16. Sécurité, droits, biais et limites scientifiques

- Prototype de recherche, non dispositif clinique. Les logits/Softmax ne prouvent ni diagnostic de pneumonie ni absence réelle de pathologie. Grad-CAM n'est pas une localisation validée.
- Les poids ImageNet représentent un transfert depuis des images naturelles, avec décalage de domaine ; le préentraînement ne garantit pas la pertinence des caractéristiques, la calibration ni la généralisation hospitalière. Raccourcis possibles : projection AP/PA, dispositifs, texte, site, protocole, bordures et contrastes. Les audits G03/G04 et analyses G08 sont indispensables.
- Vérifier droits des poids, code et données par version et usage, incluant cache, cloud, entraînement, dérivés, redistribution et démo. Les licences du code ne prouvent pas les droits sur toutes les données ni sur les poids issus du projet. Documenter la provenance des poids nommés, le canal officiel, la version, l’URL et l’empreinte SHA-256 complète des octets vérifiée lors de l’acquisition autorisée, conformément au contrat IA §5.2. Conserver l’empreinte du fournisseur si elle est disponible. En l’absence de preuves suffisantes de provenance et d’intégrité, ne pas promouvoir une expérience de transfert d’apprentissage. Seules les fixtures techniques utilisant `weights=None` restent possibles. Aucun fichier arbitraire non fiable. Chargement et export sûr selon futur contrat IA/G10 ; ne pas accepter des poids utilisateur ni désérialiser des objets non fiables.
- M2 ne consulte que train/val attestés ; choix d'architecture, hyperparamètres et recette sur développement. Ne pas recalibrer BN sur validation/test. Aucune sélection à partir de test réservé, même si non labellisé. Évaluateur habilité seulement après gel. Si fuite, suspendre la revendication et traiter selon contrat Data. Ne pas utiliser de données sensibles ou de poids à diffusion interdite dans Git ou ChatGPT.
- Les droits, accès, mapping, population, performances, ressources, disponibilité et accords individuels ne sont pas attestés. Dossier de conception historique V3 ne prévaut pas sur décisions 01–05/contrat Data. Les calculs de ce guide ne remplacent pas des mesures ni une validation clinique.

## 17. Livrables et critères d'acceptation

Livrables documentaires : G06 V1.0 (ce fichier), G05 final validé avec les deux précisions demandées, STATUS complet récupéré et augmenté ; DECISIONS conservé. Pas de code de projet, checkpoint, résultats, nouvelles configurations ni contrat IA. M1 contrôle formes et recette candidate ; M2 explique structure/gel/comptes ; M3 contrôle la future interface et confidentialité. Validation de la porteuse distincte de la revue collective.

| Critère documentaire | Vérification attendue |
|---|---|
| G06-AC01 | les 20 rubriques présentes, version et chemin exacts |
| G06-AC02 | CNN/ResNet/DenseNet justifiés sans nouveau modèle MVP |
| G06-AC03 | concat, growth rate, bottleneck, transition et origine des formules |
| G06-AC04 | dimensions stem/58 couches/blocs/transitions/GAP/tête cohérentes |
| G06-AC05 | décompte total 7 978 856 d'origine, 6 956 931 avec K=3 ; 3075 trainables E2 ; buffers distincts |
| G06-AC06 | poids nommés et provenance conditionnelle ; tête remplacée correctement |
| G06-AC07 | gel distinct de train/eval/no_grad, politique extracteur fixe et tests BN |
| G06-AC08 | transformation officielle ImageNet distincte de recette médicale à auditer ; aucune double transformation |
| G06-AC09 | exercices corrigés, questions, fragments non exécutés, tests avec assertions |
| G06-AC10 | conformité Data V1.1, plans A/B/C et alternatives, aucun mapping figé ni test accessible au train |
| G06-AC11 | calculs mémoire sans prétention de mesure, budget préservé et limites non cliniques |
| G06-AC12 | ressources officielles vérifiées avec limites de consultation et versions ; aucun test exécuté |
| G06-AC13 | G05 final, suivi historique et prochaine validation ; contrat IA non commencé |

Acceptation actuelle à décider par la porteuse après lecture ; aucune preuve technique ne peut être cochée. Critères de future réalisation : tests §13 passants avec preuves, droits et contrats validés, mapping/preprocessing audités, gel vérifié, protocole G07 préparé et aucune fuite. Ne pas fixer de score minimal médical ni promettre performance supérieure.

## 18. Replis A/B/C et priorités

Plan A prioritaire : RSNA + CheXpert compatible ou autre complément compatible **explicitement approuvé**, test interne et externe indépendant réservé (VinDr de préférence, intégralement hors développement ; test officiel consensus candidat). Le catalogue 03 V1.1 conserve les pistes : PadChest (complément ou externe, pas les deux), PadChest-GR (étude prioritaire si CheXpert échoue, même corpus parent), REFLACX (exploratoire avec accès MIMIC-CXR parent), MIMIC-CXR-JPG (faible priorité sans réannotation), CANDID-PTX (exploratoire, cible spécifique), Shenzhen/Montgomery (No-Go cible généraliste sans nouveau protocole). Aucune alternative n'est sélectionnée automatiquement. PadChest externe conditionnel ; MIMIC-CXR-JPG externe exige nouvelle décision. VinDr complément seulement avec réservation préalable d'un autre externe indépendant compatible et approbation explicite, jamais réaffecté implicitement. NIH/RSNA et les jeux parents/dérivés ne sont pas indépendants. Respecter accès, droits, population, labels, provenance, groupes, volumes et gates documentées avant bascule.

Plan B : développement RSNA seul si complément inaccessible, incompatible ou hors budget, avec externe admissible. Plan C : RSNA seul, test interne groupé, validation externe différée uniquement si aucun externe admissible à temps après étude des alternatives. Pas de revendication multisource ou externe non mesurée. RSNA non admissible : arrêt expérimental, fixtures synthétiques uniquement pour vérifications techniques. Aucun plan opérationnel Go, aucune bascule sur scores de test. Dégradation de capacité : batch adapté, expérience de référence et feature extraction prioritaires ; si pas de poids autorisés, tests d'architecture synthétiques `weights=None` uniquement, ne pas présenter comme transfert préentraîné. Toute modification de périmètre du MVP et repli nécessite accord et traçabilité.

P0 : comprendre la structure, calculs, poids nommés, feature extraction et BN, tête, preprocessing candidat et tests synthétiques/contrats. P1 : comparaisons avancées de coût, gradient des branches, cache de caractéristiques justifié, BN approfondie et profilage. P2 : nouvelles architectures (EfficientNet-B0 en option historique), apprentissage auto-supervisé médical, segmentation et multilabel sans avenant, hors G06/MVP. Le fine-tuning détaillé, pondération, AdamW, scheduler, AMP et expérience multisource appartiennent à G07.

## 19. Ressources officielles vérifiées (28 novembre 2026)

Consultation documentaire sur le Web, sans téléchargement des poids, exécution des notebooks ni installation. Les passages ci-dessous servent de références précises ; indexation/durée d'étude prévue aux étapes 7/8. Les sources des architectures sont distinguées de la spécification Data du projet. Ne pas utiliser les métriques ImageNet publiées comme métriques CXR.

| Réf. / priorité | Source et URL directe | Passage / objectif | Vérification |
|---|---|---|---|
| R1 P0 | [Torchvision — densenet121](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.densenet121.html) | `DenseNet121_Weights.IMAGENET1K_V1`, num_params=7978856, transforms et statistiques | contenu officiel ouvert, version servie 0.28 |
| R2 P0 | [Torchvision — source densenet](https://docs.pytorch.org/vision/stable/_modules/torchvision/models/densenet.html) | `_DenseLayer`, `_DenseBlock`, `_Transition`, constructeur `DenseNet`, `forward`, builder densenet121 | code source consulté (lecture seule), version servie 0.28 |
| R3 P0 | [PyTorch — Transfer Learning for Computer Vision Tutorial](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html) | scénarios fine-tuning et fixed feature extractor, section ConvNet as fixed feature extractor | contenu officiel consulté ; exemple ResNet à adapter conceptuellement, ne pas exécuter |
| R4 P0 | [PyTorch — BatchNorm2d](https://docs.pytorch.org/docs/2.13/generated/torch.nn.BatchNorm2d.html) | affine, running_mean/var, train/eval, momentum, variance | page ouverte après redirection stable vers 2.13 ; extrait officiel consulté |
| R5 P0 | [PyTorch — Autograd mechanics](https://docs.pytorch.org/docs/stable/notes/autograd.html) | `requires_grad`, grad modes, distinction evaluation mode, BatchNorm | extrait officiel vérifié ; revalider version installée |
| R6 P0 | [Torchvision — Normalize](https://docs.pytorch.org/vision/stable/generated/torchvision.transforms.Normalize.html) | normalisation Tensor par canal | extrait officiel vérifié |
| R7 P0 | [Torchvision — Transforming images, videos, boxes and more](https://docs.pytorch.org/vision/stable/transforms.html) | dtype et plage attendue, ToDtype, resize | extraits officiels vérifiés, version 0.29 annoncée dans résultats |
| R8 P0 | [Huang et al. — Densely Connected Convolutional Networks, CVPR 2017](https://openaccess.thecvf.com/content_cvpr_2017/html/Huang_Densely_Connected_Convolutional_CVPR_2017_paper.html) ; [prépublication arXiv 1608.06993](https://arxiv.org/abs/1608.06993) | connexions denses, croissance des canaux, réutilisation des features ; compléter la lecture de l'article à l'étape 7 | titre/résumé et référence officielle identifiés ; page CVF HTML ouverture 403, non prétendue intégralement lue |
| R9 P1 | [He et al. — Deep Residual Learning for Image Recognition, CVPR 2016](https://openaccess.thecvf.com/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html) | concept résiduel et comparaison avec concat | référence officielle identifiée dans index CVF ; page HTML ouverture 403, non prétendue intégralement lue |
| R10 P1 | [Torchvision — Models and pre-trained weights](https://docs.pytorch.org/vision/stable/models.html) | choix explicite des poids, métadonnées et limites de leurs benchmarks | extrait officiel consulté |

La page source 0.29 directe n'a pas été accessible au moment de la recherche ; les résultats de recherche 0.29 et la source ouverte 0.28 sont compatibles sur les points étudiés, à revérifier dans la paire réellement installée. Aucun PDF scientifique analysé intégralement ici. Les formules et exercices sont des dérivations pédagogiques originales à partir de la structure publiée ; aucune statistique médicale inventée.

## 20. Prompt exact pour la future session d'apprentissage et réalisation G06

> Après clôture et validation de la préparation, droits et environnement vérifiés, contrat IA approuvé/reconfirmé et G05 compris, accompagne-moi dans G06 en petites sous-étapes. Commence par CNN classique, ResNet, DenseNet et concaténation avec des tenseurs fictifs, puis démontre les formules growth rate/bottleneck/transitions, les dimensions et le décompte des paramètres. Pose des questions de maîtrise et attends mes réponses avant correction. Explique l'architecture torchvision officielle et les poids IMAGENET1K_V1 sans les acquérir sans autorisation. Sur fixtures synthétiques, vérifie d'abord le modèle weights=None, la nouvelle tête, le gel et la stabilité BN ; distingue train/eval/no_grad et conserve la future passe Grad-CAM différentiable. Explique chaque fragment PyTorch, sa forme, son rôle, les commandes Windows/Colab/Kaggle et les erreurs possibles. Ne connecte les données train/val autorisées qu'après audit, attestation et recette versionnée ; jamais les tests réservés. Ne lance pas le fine-tuning approfondi avant G07. Consigne uniquement preuves et résultats réels, fichiers et tests, risques et décisions ; n'invente aucune performance ni revendication clinique. Fais valider chaque sous-étape avant de poursuivre.

---

### Bilan de session S6.7 — préparation exclusivement

- G05 V1.0 : validé explicitement et finalisé ; précisions plan A (toutes les alternatives de 03) et preprocessing dépendant des audits. G06 V1.0 rédigé, validation attendue. Index 1/1, guides 6/15 rédigés et 5/15 validés, contrats 1/3 rédigé et validé. Total 8/19 rédigés, 7/19 validés (36,8 %), préparation globale 5/11 (45,5 %). Revue individuelle M1/M3 non attestée.
- Vérification documentaire : index, contrat Data, registre consolidé et références 03–05 consultés, G05 relu, continuité G01–G04 via statuts validés et références pertinentes ; documentation torchvision, PyTorch et publications recherchées, limites de consultation au §19. Calculs théoriques. Aucun test technique, aucune exécution d'un modèle, installation, acquisition, code applicatif, mesure ou déploiement.
- Décisions : 38 inchangées ; aucune décision sur mapping, hyperparamètres, plan opérationnel ou recette définitive. La politique de maintien BN en eval découle de l'exigence d'extracteur fixe et reste à spécifier formellement au contrat IA ; le dégel illustratif n'est pas un choix G07.
- Blocages : droits et provenance, audit exclusivité/recette et indépendance, isolation des tests, budget et ressources, compatibilité réelle, revue commune et Git non inspecté. STATUS reconstruit depuis la dernière copie complète textuelle retrouvée (27/11 23:59) et le journal S6.6 disponible ; export brut inaccessible, comparaison avec le dépôt nécessaire avant remplacement.

### Prompt de préparation suivant — à envoyer uniquement après validation explicite de G06

> Je valide explicitement `docs/guides/G06_densenet121_transfer_learning.md` V1.0 sur le plan documentaire. Fournis sa version finale validée et prépare uniquement S6.8 — `docs/contracts/model_contract.md` (contrat IA). Consulte les 38 décisions, STATUS complet, les étapes 01–05 V1.1, l'index V1.1, le contrat Data V1.1 et G01–G06 validés. Formalise les interfaces Data→IA et IA→API, entrées/dtypes/NCHW, logits conditionnels, architectures CNN/DenseNet121, poids nommés, politique de gel/BN, provenance et preprocessing partagé versionné avec géométrie, class_order et mapping conditionnels, rôles des partitions et accès, signatures predict/generate_gradcam, erreurs et scores ordonnés non cliniques, reproductibilité, chargement sûr et bundle immuable exactement six fichiers (model.pth, model_config.json, preprocess.json, metrics.json, provenance.json, checksums.sha256). Définis conventions et tests futurs, champs/types et exemples fictifs, critères de validation M1/M2/M3, points ouverts et compatibilité G04–G06. Ne fige pas les paramètres conditionnés à l'audit. Soumets toute divergence à avenant avant modification ; ne change pas DECISIONS sans accord. Fournis le contrat Markdown, STATUS complet avec historique, limites et progression. Aucune installation, acquisition, implémentation ou exécution technique. Attends ma validation explicite du contrat IA, puis effectue la revue de conformité des guides avant G07. Ne commence pas G07 maintenant.


### Validation finale consignée — S6.8 (28 novembre 2026)

La porteuse valide définitivement G06 V1.0 sur le plan documentaire. Le contenu pédagogique, les exercices et références de la rédaction initiale sont conservés ; les mentions de validation attendue dans le bilan et les actions historiques décrivent S6.7. Aucun poids acquis, code exécuté ni résultat expérimental. Les caractéristiques standard de DenseNet121 sont distinctes des paramètres d’entraînement et recettes conditionnels aux audits. Les 38 décisions et le contrat Data V1.1 sont inchangés. Revue individuelle M1/M3 et synchronisation Git à confirmer. La prochaine sous-étape autorisée est S6.8 — proposition de contrat IA ; après sa validation explicite, une revue de conformité G04–G06 est obligatoire avant G07.

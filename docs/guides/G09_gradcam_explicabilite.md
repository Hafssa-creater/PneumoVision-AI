# G09 — Grad-CAM et explicabilité | PneumoVision AI

**Version : V1.0 — finale validée sur le plan documentaire** · S6.11 · 28 novembre 2026  
**Chemin :** `docs/guides/G09_gradcam_explicabilite.md`  
**Pilote :** M2 (algorithme et invariants du modèle) ; M1 (décodage, recette commune, droits et repère canonique) ; M3 (isolation, intégration et affichage fidèle).  
**Référentiel :** 38 décisions D01–D10, A02-01–07, P3-1–6, T04-01–08, S05-01–07 ; préparation 01–05 ; index V1.1 ; Data V1.1 §§5–9 ; IA V1.1 §§5–7, 9, 10.2–10.3, 12–14 ; G01–G08 validés ; revue G04–G06 validée. C01 approuvée, report annoncé mais G04 corrigé non accessible ; vérification ouverte, non bloquante pour cette rédaction.  
**Statut :** préparation uniquement. [E/P0] indispensable, [C] conditionnel aux preuves, [A/P1] approfondissement facultatif, [P2] hors MVP. Les fragments sont des supports de lecture et ne sont pas un moteur applicatif. Aucune installation, acquisition, import de bibliothèque, exécution de modèle, entraînement, test technique ou mesure. Tous les nombres, matrices et images décrites sont fictifs. Les conventions nouvelles proposées ici restent à vérifier et approuver dans le cadre des contrats, sans nouveau choix scientifique imposé. **Prototype de recherche non clinique : Grad-CAM n'est ni une segmentation, ni une détection validée, ni une preuve de localisation clinique.**

## 1. Objectifs et acquis mesurables

À la fin de l'apprentissage futur, savoir expliquer pourquoi un CNN peut être difficile à interpréter, distinguer CAM/Grad-CAM/Grad-CAM++, calculer à la main les coefficients alpha et la carte brute, vérifier les formes de chaque tenseur, choisir et tester une activation spatiale connectée au logit, et expliquer pourquoi le mode eval ne désactive pas les gradients. Savoir reprojeter une carte dans le repère canonique après resize/crop/pad, produire un masque de couverture et refuser les cas dégénérés. Savoir relier la carte à la même requête, au modèle et à la classe explicite, nettoyer les hooks et ne jamais changer les poids ou buffers. [A] Comprendre la pondération Grad-CAM++ et les tests de sensibilité des explications. Les preuves futures sont les exercices corrigés §10, les assertions §13 et les critères §17 ; aucune compétence pratique ni performance n'est attestée aujourd'hui.

## 2. Prérequis et dépendances

- G01 et G03 : décodage DICOM/PNG/JPEG, orientation, photométrie et recette commune auditée ; G02 : droits d'accès et dérivés ; G04 : partitions et absence de fuite. Ne pas répéter leurs algorithmes.
- G05 : convolution, ReLU, pooling, GAP, logits, dérivation de base ; G06 : DenseNet121, concaténation, shapes et gel ; G07 : modes train/eval et paramètres/buffers BN ; G08 : scores, calibration, sélection et test final.
- IA V1.1 : `PreparedImage`, `Geometry`, `GradCAMConfig`, `GradCAMResult`, `IAError` et contrôle de parité ; Data V1.1 : triplet Dataset inchangé, aucune géométrie supplémentaire obligatoire dans ses métadonnées. Ne pas inventer de schéma parallèle.
- Bases mathématiques : produit scalaire, somme/moyenne, dérivée partielle et règle de chaîne, coordonnées homogènes, interpolation linéaire. En réalisation : préparation complète validée, vérifications étape 10, audit 11, reconfirmation J1 et droits effectifs. Les tests synthétiques initiaux n'ont pas besoin d'un modèle entraîné ni d'un dataset réel.
- G09 fournit le calcul et les conventions de projection à G10 ; G11/contrat API définiront le transport, G12 la superposition, G13 les tests croisés, G15 les limites et preuves. Pas de dépendance inverse à G10, pas de rédaction de ces guides aujourd'hui.

## 3. Concepts théoriques progressifs

### 3.1 [E] XAI : ce que nous cherchons à expliquer

Une prédiction fournit une classe et des scores, pas une justification vérifiée. L'explicabilité (Explainable AI, XAI) cherche une représentation compréhensible d'un comportement du modèle. Une explication locale concerne une entrée et une sortie cibles ; une analyse globale étudie le modèle sur un ensemble de cas. Une explication post-hoc est construite après le calcul du modèle, contrairement à une architecture interprétable par construction. Grad-CAM est locale, post-hoc, dépendante de la classe, de la couche et du modèle, et utilise les activations internes et gradients. Elle ne fournit pas un raisonnement clinique ni une cause prouvée. Un modèle peut apprendre les marqueurs, bordures, traitements ou caractéristiques d'un site plutôt que la structure d'intérêt : voir G03 et G08. Une carte plausible n'est pas une preuve de fidélité, de correction de prédiction ni de généralisation.

### 3.2 [E] Feature Maps : canal, position et profondeur

Une activation spatiale A de forme [B,C,h,w] contient C cartes, chacune définie sur une grille h×w. Une valeur A[b,k,i,j] est une réponse apprise à une position de cette grille, pas un pixel brut ni une probabilité d'anomalie. Les couches profondes combinent les motifs de couches précédentes ; leur champ réceptif couvre généralement une région plus large. Le stride et le pooling réduisent la résolution. Une carte 7×7 interpolée en 224×224 reste issue de 49 positions spatiales, ne devient pas une mesure de contours fins. Un canal peut participer à plusieurs classes ; une activation élevée seule ne démontre pas qu'elle augmente le score de la classe cible. Les gradients ajoutent une information de sensibilité locale.

### 3.3 [E] CAM, Grad-CAM, Grad-CAM++

| Méthode | Information utilisée | Hypothèse / portée | Place projet |
|---|---|---|---|
| CAM (Zhou et al., 2016) | Poids du classifier linéaire après GAP | Architecture spatiale → GAP → Linear ; pondération directe par canal | comparaison pédagogique |
| Grad-CAM (Selvaraju et al., 2017) | Gradients du score cible par rapport à une activation spatiale | Graphe différentiable, couche spatiale connectée ; moyenne des gradients par canal | **P0 retenu** |
| Grad-CAM++ (Chattopadhay et al., 2018) | Pondérations spatiales utilisant dérivées d'ordre supérieur du score choisi, gradients positifs | variante visant notamment plusieurs occurrences ; formulation et stabilité dépendent du score/implémentation | [A] théorie seulement, pas nouvelle dépendance ni algorithme de livraison |

CAM nécessite un lien direct entre la grille spatiale moyenne et les poids du classifier. Grad-CAM fonctionne aussi pour une couche antérieure et une tête plus complexe, tant qu'une dérivée pertinente existe. Sur un réseau GAP + Linear et la carte réellement consommée par GAP, les deux cartes pondérées sont proportionnelles avant ReLU (démonstration §4.3). Grad-CAM++ n'est pas « Grad-CAM mais plus précise » par définition ; ses résultats ne sont pas validés ici, et elle n'est pas exigée. La comparaison ne change pas `algorithm:"gradcam"` du contrat.

### 3.4 [E] Le choix de la classe et du score cible

Utiliser le logit brut z[0,c] de la même passe différentiable, avec c entier dans [0,K−1], bool refusé. Ne pas prendre la loss, la classe vraie arbitraire, la somme des logits, le maximum sur un batch ou le score Softmax comme cible du calcul P0. La dérivée de Softmax dépend des autres classes ; elle peut être très petite en saturation. La température éventuelle (G08) change les scores affichés, pas la cible Grad-CAM contractuelle. `class_label=class_order[c]` ; pas de tri par score ni d'index numérique figé avant audit. Le moteur accepte une classe explicite, la politique de sélection côté API reste à définir. Si prédiction abstained, pas de classe prédite automatique ; une classe explicitement autorisée seulement si le futur contrat API le prévoit. Une carte d'une classe non prédite doit être identifiée comme telle.

### 3.5 [E] Couches candidates, sans choix définitif

| Architecture / point de capture candidat | Forme pour profil pédagogique, B=1 | Avantage / limite |
|---|---|---|
| CNN : dernière convolution bloc 3 avant ReLU/pool | [1,64,56,56] | résolution supérieure à la sortie pool ; influence du pooling et de ReLU, attention aux mutations in-place |
| CNN : sortie ReLU bloc 3 avant pool | [1,64,56,56] | activation post-ReLU explicite ; module exact et graphe à vérifier |
| CNN : sortie pool bloc 3 avant GAP | [1,64,28,28] | lien direct GAP/Linear, grille plus grossière ; comparaison pédagogique, candidature soumise au contrat |
| DenseNet121 : sortie spatiale finale Norm5 suivie de ReLU | [1,1024,7,7] | ensemble des canaux concaténés ; lien GAP, grille grossière ; ReLU fonctionnelle in-place dans forward torchvision à vérifier |
| DenseNet121 : dernière conv2 de la dernière Dense Layer | [1,32,7,7] | sous-ensemble de nouveaux canaux seulement, ne représente pas toute la concaténation ; comparatif de développement |

Les 16/32/64 canaux CNN sont le profil fictif G05, pas une architecture finale. Pour DenseNet121, `features.norm5` est un nom candidat exact dans l'architecture de référence ; un hook module_output est pré-ReLU si la sortie est effectivement capturée avant transformation. Le point post_relu exige une capture réellement post-ReLU dans le même forward (voir §9). Ne jamais annoncer qu'une copie pré-ReLU représente la sortie post-ReLU. Aucun hook sur classifier [1,K] comme carte spatiale, aucun module fourni dynamiquement par l'utilisateur. Résolution plus grande ne signifie pas explication plus fiable. Vérifier formes, gradients non déconnectés, états inchangés, stabilité numérique, géométrie, coût et sensibilité sur fixtures et développement autorisé. Choisir, documenter et versionner avant évaluation finale ; pas de sélection visuelle sur tests réservés ni promesse de localisation clinique.

### 3.6 [E] Eval, gel et autograd : trois notions indépendantes

| Mécanisme | Effet sur BN/Dropout | Effet sur graphe/gradients |
|---|---|---|
| `model.eval()` | active comportement évaluation des modules concernés | ne désactive pas autograd |
| `requires_grad_(False)` sur paramètres | ne modifie pas le mode module | pas de dérivée demandée pour ces paramètres ; dérivée entrée possible |
| `torch.no_grad()` | aucun changement de mode | désactive enregistrement autograd dans ce contexte |
| `torch.inference_mode()` | aucun changement de mode | désactive autograd et d'autres suivis ; tenseurs inference soumis à restrictions pour les futurs graphes |
| `torch.enable_grad()` | aucun changement de mode | réactive grad dans un contexte no_grad ; ne suffit pas à annuler inference_mode |

Pour prédiction classique : eval + no_grad ou inference_mode. Pour XAI : eval + passe distincte hors inference_mode, gradients nécessaires uniquement. Même si tous les paramètres et BN sont gelés, faire partir le graphe d'un tenseur d'entrée ordinaire différentiable. Une sortie calculée dans no_grad ne retrouve pas son historique en appelant requires_grad après coup. L'activation doit être une véritable ancêtre de z_c. Ne pas dégeler les poids, ne pas appeler optimizer.step, ne pas mettre BN en train, ne pas accumuler les grads paramètres. `torch.autograd.grad(z_c,A)` retourne une dérivée ciblée ; `A.grad` n'est pas automatiquement renseigné pour un non-leaf. `retain_grad()` et hooks de tenseur sont des alternatives de compréhension, non nécessaires au chemin P0 proposé. Aucune mise à jour des running_mean, running_var, num_batches_tracked ni des gradients préexistants. Comparer état avant/après en tests futurs.

### 3.7 [E] Une explication appartient à une requête

Un PreparedImage est immuable pour la durée de la requête. La prédiction et la passe XAI utilisent ce même tenseur préparé, la même géométrie, la même release et le même ordre de classes. Les logits de la passe XAI servent uniquement au contrôle de parité avec PredictionResult ; ne pas remplacer les scores de prédiction, ni tirer un nouveau score de la heatmap. Aucun cache global de feature maps, même pour deux images visuellement similaires. La carte est une représentation sur le repère canonique affiché, accompagnée d'un masque de couverture. Une heatmap indisponible ne signifie pas absence d'anomalie.

## 4. Mathématiques utiles — démonstrations

### 4.1 [E] Du forward au gradient spatial

Pour une image préparée x, soit A=f_l(x) la sortie spatiale d'un point l et z=g_l(A,...) le vecteur des logits. Les « ... » représentent d'autres branches éventuelles (concaténation DenseNet). Fixer c ; g_{kij}^c = ∂z_c/∂A_{kij}, en maintenant le graphe de la même passe. Le développement de Taylor local de z_c autour de A est :

$$z_c(A+\Delta A)\approx z_c(A)+\sum_{k=1}^{C}\sum_{i=0}^{h-1}\sum_{j=0}^{w-1}g^c_{kij}\Delta A_{kij}.$$

Il s'agit d'une approximation locale, pas une décomposition causale exacte. Un gradient positif indique une augmentation locale du logit si cette activation augmente et les autres variables de la dérivée sont maintenues ; gradient négatif = influence locale opposée. Les interactions non linéaires, saturations, branches et changements importants d'entrée ne sont pas capturés par cette approximation seule. Pour une perte CE, ∂L/∂z_c dépend de la cible vraie et de tous les logits (G05/G07) ; ce n'est pas la dérivée demandée ici.

### 4.2 [E] Dérivation pédagogique des coefficients alpha

Posons Z=h×w. Grad-CAM résume les gradients de chaque canal par un scalaire :

$$\alpha_k^c=\frac{1}{Z}\sum_{i,j}\frac{\partial z_c}{\partial A^k_{ij}}.$$

Deux lectures complémentaires : (1) une petite perturbation constante δ dans tout le canal produit localement Δz_c≈δΣg ; α est la sensibilité moyenne par position ; (2) la constante a qui minimise Σ_{ij}(g_{kij}−a)^2 vérifie d/da=2Za−2Σg=0, donc a=Σg/Z (seconde dérivée 2Z>0). Cette seconde lecture explique la compression du gradient en une moyenne ; ce n'est pas une preuve que Grad-CAM est une solution optimale de localisation, ni la dérivation historique revendiquée par l'article. La compression peut annuler des influences opposées spatialement.

$$S^c_{ij}=\sum_k\alpha_k^c A^k_{ij},\qquad L^c_{ij}=\max(0,S^c_{ij}).$$

La ReLU est appliquée après la somme, pas séparément à chaque gradient ou canal : elle retient les contributions positives selon cette approximation. Les contributions négatives ne sont pas visibles dans la carte P0. Une somme nulle ou constante ne constitue pas une preuve d'absence d'évidence. La normalisation min-max est effectuée après projection géométrique sur la seule région valide (§4.7), jamais sur le padding.

### 4.3 [E] Relation exacte CAM / Grad-CAM pour GAP + Linear

Si A est directement consommée par GAP, f_k=(1/Z)ΣA^k_{ij} et z_c=b_c+Σw_ck f_k. Par chaîne : ∂z_c/∂A^k_{ij}=w_ck/Z. La moyenne spatiale donne α_k^c=w_ck/Z. Ainsi S_GradCAM=(1/Z)Σw_ck A^k = S_CAM/Z. Comme Z>0, ReLU commute avec ce facteur positif. Une normalisation non dégénérée sur même couverture donne la même carte normalisée (hors arrondis/tolérance). Cette relation n'est valable que pour la carte effectivement consommée par GAP et le classifier linéaire correspondant, pas pour la conv avant pooling ou avant ReLU. Le biais b_c n'apparaît pas dans la carte ; ce fait limite l'explication du logit entier.

### 4.4 [E] Exemple complet calculé à la main — aucune image patient

Deux canaux, h=w=2. On omet B=1 dans l'écriture matricielle.

| | Canal 1 | Canal 2 |
|---|---|---|
| Activation A | [[1,2],[3,4]] | [[4,3],[2,1]] |
| Gradient G | [[0.2,0.4],[0.6,0.8]] | [[−0.2,−0.4],[−0.6,−0.8]] |

Pour rendre cet exemple mathématiquement cohérent, un logit jouet possible est z_c=Σ_{ij}(G¹_ij A¹_ij+G²_ij A²_ij), sans biais. Il vaut (0.2+0.8+1.8+3.2)−(0.8+1.2+1.2+0.8)=2 ; les dérivées par rapport à A sont précisément les coefficients G donnés. Ce logit jouet n'est pas une tête GAP de PneumoVision et n'est pas une mesure de réseau réel.

1. Z=4. α₁=(0.2+0.4+0.6+0.8)/4=0.5 ; α₂=(−0.2−0.4−0.6−0.8)/4=−0.5. Forme [1,2,1,1] après moyenne en gardant axes.
2. α₁A¹=[[0.5,1],[1.5,2]], α₂A²=[[-2,−1.5],[−1,−0.5]]. Addition S=[[-1.5,−0.5],[0.5,1.5]]. Forme [1,1,2,2] après somme sur canal avec keepdim.
3. ReLU L=[[0,0],[0.5,1.5]]. Les valeurs négatives deviennent zéro, le gradient négatif n'a pas été supprimé avant addition.
4. Si repère canonique identique à la carte et couverture totale (exercice simplifié), min=0, max=1.5, plage=1.5. Normalisation L_norm=[[0,0],[1/3,1]]. Une valeur 1 signifie maximum relatif de cette carte, pas 100 % de probabilité ni taille d'une anomalie.
5. Si le repère canonique change, ne pas utiliser directement cette dernière matrice comme sortie : repartir de L non normalisée, interpoler et projeter, construire masque, puis normaliser. Dans le cas réel l'entrée modèle reste 224².

### 4.5 [A] Principe Grad-CAM++

L'article Grad-CAM++ propose une pondération par position plutôt qu'une moyenne uniforme. Pour un score différentiable Y^c et une activation A, la formulation publiée utilise des coefficients spatiaux (notation a^c_{kij} distincte du scalaire alpha Grad-CAM) de type :

$$a^c_{kij}=\frac{\partial^2Y^c/(\partial A^k_{ij})^2}{2\partial^2Y^c/(\partial A^k_{ij})^2+\sum_{u,v} A^k_{uv}\,\partial^3Y^c/(\partial A^k_{ij})^3},\quad w_k^c=\sum_{i,j}a^c_{kij}\max(0,\partial Y^c/\partial A^k_{ij}).$$

La carte reprend ReLU(Σw_k A^k). Le choix de score lisse (article et dérivation, par exemple exponentielle du logit), les hypothèses et les dénominateurs sont essentiels : prendre un logit localement linéaire peut rendre les dérivées supérieures nulles et le quotient indéfini. Les approximations pratiques ne sont pas automatiquement équivalentes à cette formule. Ne pas substituer des puissances du gradient du logit sans justifier les hypothèses. Étude théorique, aucune implémentation, aucune modification du champ `algorithm` ni revendication de supériorité.

### 4.6 [E] Interpolation bilinéaire et coordonnées

Pour une carte de h×w, on veut une grille H×W. Avec la convention des centres de pixels et `align_corners=False` proposée par IA §6.3, la coordonnée d'indice source (centre pixel 0 à indice 0) associée au pixel destination (i,j) est u=(j+0.5)w/W−0.5, v=(i+0.5)h/H−0.5. Pour une position interne, i0=floor(v), j0=floor(u), a=u−j0, b=v−i0. La valeur interpolée est :

$$I(u,v)=(1-a)(1-b)L_{i0,j0}+a(1-b)L_{i0,j0+1}+(1-a)bL_{i0+1,j0}+abL_{i0+1,j0+1}.$$

Les quatre coefficients sont positifs ou nuls et totalisent 1. En bordure, une politique explicite est nécessaire ; le candidat G09 utilise extension par la valeur du pixel de bord pour resize et une projection tenant compte du masque valide (ci-dessous). Vérifier les comportements exacts PyTorch à l'étape 10. Exemple L=[[0,2],[4,6]], u=.25,v=.75 : 0×.1875+2×.0625+4×.5625+6×.1875=3.5. Pour redimensionnement 2→4, centre de la destination j=1, i=2 : u=.25,v=.75, même résultat. Ne pas mélanger cette convention avec `align_corners=True` (extrémités des centres alignées, autre formule). `align_corners=False` est proposé ici comme profil cohérent à valider, pas une modification des contrats ; si une autre convention est approuvée, versionner, dériver les coordonnées et prouver parité.

### 4.7 [E] Géométrie inverse : repères, couverture et normalisation

Le contrat IA §6.3 définit trois repères : raw (décodage), canonical (orientation/photométrie approuvées avant géométrie modèle, image affichable), model (224×224). x horizontal, y vertical, origine coin supérieur gauche ; coordonnées de bords, centre du pixel (i,j) = (j+.5,i+.5). Tailles [H,W], rectangles [x0,y0,x1,y1] demi-ouverts, vecteur colonne [x,y,1]^T. Matrices affines homogènes 3×3, finies et inversibles. R=raw_to_canonical, M=canonical_to_model. Si deux opérations T1 puis T2, M=T2·T1. Les arrondis réalisés et offsets exacts sont dans operations, pas une approximation reconstruite à partir du seul 224.

Resize : S=diag(Wr/Wc,Hr/Hc,1). Padding : P=[[1,0,left],[0,1,top],[0,0,1]]. Crop : C=[[1,0,−left],[0,1,−top],[0,0,1]]. M=P·S ou C·S selon stratégie. L'inverse M⁻¹ permet de localiser un point modèle dans canonical. Pour remplir la grille de sortie canonique, utiliser l'échantillonnage inverse (pull) : pour chaque centre canonique q, calculer m=Mq, échantillonner la carte modèle à cette coordonnée. Le choix de M plutôt que M⁻¹ pour ce parcours est volontaire : destination→source. Ne pas projeter par arrondi naïf de chaque pixel modèle vers canonical (trous, collisions). Si l'interface affiche le raw, il faut d'abord obtenir le canonical selon R, et non appliquer M à un raw différent. Aucun pixel retiré par crop ne peut être reconstruit.

**Candidat algorithmique de projection P0 (compatible avec le contrat, à tester et versionner).**

1. Vérifier chaîne, dimensions, rectangles et matrices ; composition et inversibilité dans une tolérance numérique approuvée. Refuser opérations non représentables ou alignement impossible. Les opérations autorisées ici sont orientation, resize, crop, pad ; pas de warp arbitraire. Déterminer V_m sur grille modèle par appartenance du centre au model_valid_rect. V_c sur grille canonique par appartenance du centre au canonical_valid_rect et de Mq au model_valid_rect. Aucun masque clinique ni nouveau champ contractuel ; V_m est intermédiaire privé, valid_mask est V_c final (éventuellement réduit seulement si support mathématique absent, à traiter comme géométrie invalide si incohérent).
2. Interpoler la carte brute ReLU [1,1,h,w] vers [1,1,224,224] en bilinéaire, sans normalisation préalable, align_corners cohérent. Cette interpolation ne récupère pas d'information spatiale perdue ; le champ réceptif peut déjà inclure du padding.
3. Exclure le padding de l'échantillonnage de projection. Proposition : échantillonner séparément L_m·V_m et V_m avec le même grid bilinéaire et la même politique de bord ; diviser par le poids de couverture s quand s>0 dans V_c (contrôle finitude/tolérance de support numérique préspécifiée). Cette interpolation masquée évite que des valeurs de padding hors région contribuent ou diluent artificiellement les pixels de bord. Si support inexistant dans une région censée être couverte, refuser `CAM_GEOMETRY`, pas de valeur inventée. Pour align_corners=False, grid_sample utilise coordonnées normalisées g_x=2m_x/Wm−1, g_y=2m_y/Hm−1 (m en coordonnées de bords) ; tester orientation et convention exactes. Pour resize seul couverture totale, ce calcul se réduit à l'interpolation ordinaire avec bord explicite. La politique est une précision d'implémentation proposée, à documenter via implementation_version, pas un nouveau champ du contrat.
4. Calculer min et max sur V_c vrai uniquement après projection. Si masque vide/incohérent → `CAM_GEOMETRY`. Si valeurs non finies → indisponible (classification §14). Si plage d=max−min ≤ `constant_tolerance` (float≥0, fini, technique et préspécifié, pas seuil clinique) → `CAM_CONSTANT`, carte/masque null. Sinon heatmap=(L_c−min)/d sur V_c, clamp [0,1] seulement pour corriger arrondis documentés, hors V_c=0 pour stockage. Rejeter une incohérence importante au lieu de la masquer. Renvoyer float32 CPU [Hc,Wc], bool CPU [Hc,Wc]. Le masque ne peut pas être inféré des valeurs zéro de la carte.
5. Contrôle de parité avec prédiction : mêmes versions, contexte, classe explicitement demandée et logits cohérents ; sinon aucune carte. Ne pas afficher la carte même si le calcul de projection a réussi, si le lien de requête est invalide.

### 4.8 [E] Exemples géométriques complets

**Letterbox du contrat IA.** Canonical [100,200], resize [112,224], pad top=56,bottom=56,left=right=0, modèle [224,224]. sx=sy=1.12. R=I si aucune orientation. M=[[1.12,0,0],[0,1.12,56],[0,0,1]]. M⁻¹=[[1/1.12,0,0],[0,1/1.12,−56/1.12],[0,0,1]]. Le bord (x=100,y=50) va vers (112,112) ; le centre canonique (x=.5,y=.5) vers (.56,56.56). model_valid_rect=[0,56,224,168], canonical_valid_rect=[0,0,200,100]. Un point modèle (112,30) est hors région valide et ne représente pas un pixel canonique. La carte canonique contient 100×200=20 000 valeurs, masque totalement vrai ; on exclut le padding dans la projection, pas en coloriant simplement cette bande en bleu. Les gradients peuvent néanmoins être influencés par le padding : la projection ne corrige pas ce biais.

**Resize + crop central (exercice, non recette retenue).** Canonical [100,200] → resize [256,512] (facteur 2.56), crop [224,224] offset left=144,top=16. M=[[2.56,0,−144],[0,2.56,−16],[0,0,1]]. model_valid_rect=[0,0,224,224]. canonical_valid_rect=[56.25,6.25,143.75,93.75]. Le point canonique (100,50) va vers (112,112), (20,50) vers (−92.8,112) donc hors crop. Avec centres demi-entiers, j=56…143 (88 colonnes), i=6…93 (88 lignes), soit 7 744 centres couverts sur 20 000. La couverture de l'image ne vaut pas couverture anatomique ni performance. Les autres pixels ont valid_mask=false et heatmap=0 de stockage ; affichage transparent. Un rectangle fractionnaire ne doit pas être arrondi arbitrairement avant construction du masque.

**Resize direct (distorsion candidate).** Canonical [100,200] → [224,224] : sx=1.12, sy=2.24, M=diag(1.12,2.24,1), couverture entière. L'alignement géométrique reste possible avec facteurs distincts, mais la déformation de l'anatomie doit être auditée (G03) ; pas de garantie de qualité. **Orientation** : raw [3,5] tourné de 90° horaire donne canonical [5,3], R=[[0,−1,3],[1,0,0],[0,0,1]] ; centre raw (.5,.5)→(2.5,.5). L'orientation n'est pas un choix libre de l'utilisateur, elle est issue de la politique auditée ; ne pas réorienter un DICOM à partir du seul AP/PA.

### 4.9 [E] Superposition et limites de la couleur

Pour un pixel canonique d'affichage D∈[0,1]^3 et une couleur C(h) issue d'une palette documentée, alpha utilisateur a∈[0,1] : O=(1−a·V)D+a·V·C(h), V∈{0,1}. Cette formule décrit un blend simple dans un espace de couleur choisi et documenté, pas un traitement clinique. Si V=0, O=D même si heatmap stockée zéro. Si a=0, image seule ; a=1 sur zone valide, couleur seule. Avec D=(.4,.4,.4), C=(1,0,0), a=.3, V=1, O=(.58,.28,.28). V=0 → (.4,.4,.4). La palette et l'opacité sont indépendantes de la recette IA, et l'utilisateur peut masquer la carte. Pas d'assimilation rouge = anomalie certaine, bleu = sain. Une couleur peut créer un contraste visuel trompeur ; fournir légende de valeurs relatives et avertissement contractuel. Les détails de transport/alpha UI sont réservés au contrat API et G12.

## 5. Dimensions et paramètres — fil rouge

| Étape | Forme | Type / mémoire théorique |
|---|---|---|
| PreparedImage.tensor | [1,3,224,224] | float32 CPU, 602 112 octets |
| Forward | [1,K] | logits flottants, convertir float32 CPU pour parité |
| Sélection z[0,c] | [] | scalaire différentiable |
| A CNN avant pool (profil G05) | [1,64,56,56] | 200 704 valeurs ; 802 816 octets float32 |
| G = ∂z/∂A CNN | [1,64,56,56] | même forme et taille que A |
| A DenseNet finale | [1,1024,7,7] | 50 176 valeurs ; 200 704 octets float32 |
| G DenseNet finale | [1,1024,7,7] | idem |
| alpha | [1,C,1,1] | 64 ou 1024 valeurs pour candidats ci-dessus |
| alpha*A (si matérialisé) | [1,C,h,w] | broadcasting, même forme A |
| somme puis ReLU | [1,1,h,w] | 3136 ou 49 valeurs, pas de squeeze implicite |
| interpolation modèle | [1,1,224,224] | 50 176 valeurs ; 200 704 octets float32 |
| grid de projection (si matérialisé) | [1,Hc,Wc,2] | coordonnées x,y float32, mémoire 8·Hc·Wc octets |
| projection et masque | [Hc,Wc] chacun | float32 CPU (4·Hc·Wc) et bool CPU (ordre de grandeur 1·Hc·Wc octets) |
| couleur / overlay affichage | [Hc,Wc,3] | rendu séparé, type dépendant API/UI futur |

CNN prépool A+G ≈1.53125 Mio (1 605 632 octets), DenseNet finale A+G ≈.3828125 Mio (401 408 octets). Ceci ne compte ni toutes les activations nécessaires à autograd, ni concaténations, ni copies/transferts et workspaces. DenseNet peut consommer davantage malgré sa carte finale plus petite. Le nombre de paramètres reste inchangé : CNN 23 584+65K dans profil G05, DenseNet backbone 6 953 856 + 1025K. Grad-CAM n'ajoute aucun poids entraînable, aucun classifier supplémentaire. La sortie `pass_logits` est une liste de K valeurs, pas la heatmap. K=3 uniquement après validation D04 de la tâche exclusive ; fixtures A/B/C ne ratifient pas les classes.

## 6. Technologies, versions et choix candidats

Pile retenue : Python 3.12, PyTorch/torchvision candidats 2.14/0.29, secours 2.13/0.28 si incompatibilité prouvée selon 04, CPU de référence obligatoire ; profil GPU autorisé seulement après vérifications. Se référer aux locks de l'étape 10, aucune version installée ni testée ici. PyTorch autograd, `nn.Module.register_forward_hook`, `torch.nn.functional.interpolate` et éventuellement `grid_sample` suffisent ; aucune bibliothèque XAI supplémentaire imposée. NumPy/Pillow déjà envisagés pour opérations autorisées, ne pas y détacher l'activation avant gradient. Garder float32 à la frontière et proposer XAI float32 (sans AMP) pour simplicité/parité/stabilité, coût à mesurer. La configuration de prédiction peut différer en précision interne uniquement si parité prouvée ; pas de changement silencieux. `align_corners=False`, extension bord et interpolation masquée sont des candidats techniques de G09 compatibles avec Geometry V1.1. Déterminer tolérances de comparaison des logits, matrices, support et carte constante sur fixtures/développement, versionner et approuver avant usage. Pas de tolérance universelle, aucun seuil de pathologie.

## 7. Entrées, sorties et contrats

Références IA §§6.3, 7.1–7.4, 9, 10.2–10.3. Les signatures suivantes sont reprises, non une API nouvelle :

```text
load_engine(release_dir: AuthorizedLocalPath, device: ApprovedDevice) -> Engine
engine.decode_image(content: BoundedBytes, format: ValidatedFormat) -> DecodedImage
engine.prepare_image(image: DecodedImage) -> PreparedImage
engine.predict(image: PreparedImage) -> PredictionResult
engine.generate_gradcam(image: PreparedImage, class_index: int) -> GradCAMResult
```

G09 réalise conceptuellement le dernier calcul ; G10 assemble le moteur. `PreparedImage.tensor` : float32 CPU [1,3,224,224], fini ; `geometry`, `model_version`, `preprocess_version`, `context_id` opaque éphémère ; `canonical_hw` dérivé, pas une seconde taille indépendante. Aucun pré-normalisé provenant de HTTP ; M3 délègue au preprocessing commun. `DecodedImage` et `DecodeContext` restent strictement IA §7.1.1, pas recopiés en variante. Le Dataset conserve `(image,target,metadata)` et ses 7 chaînes ; aucune obligation de retourner Geometry au train. Data et web ont limites de décodage distinctes et même recette sur domaine commun admissible. Le rendu canonique doit partager orientation/photométrie réellement appliquées.

### 7.1 Geometry et GeometryOp : rappel normatif

| Champ Geometry | Type / invariant |
|---|---|
| raw_hw, canonical_hw, model_hw | tuple[int,int] positifs [H,W], model_hw=(224,224) |
| raw_to_canonical, canonical_to_model | matrice float[3,3] affine finie, inversible sur région valide |
| model_valid_rect, canonical_valid_rect | tuple[float,float,float,float], [x0,y0,x1,y1] demi-ouvert, borné au cadre |
| operations | liste ordonnée de GeometryOp |
| interpolation | string, cohérent avec GradCAMConfig (bilinear) |
| align_corners | bool, cohérent avec GradCAMConfig |

GeometryOp : `kind` orientation/resize/crop/pad, `input_hw`/`output_hw` paires positives, `matrix` 3×3, `rect_xyxy` tuple de 4 flottants ou null ; rect crop dans entrée, rect contenu pour pad dans sortie. Orientation seule compose R, puis autres opérations composent M ; identités omissibles si cohérentes ; pas d'opérations photométriques dans cette liste. Pas d'identifiants patients, chemins, tags bruts ni EXIF. `preprocess.json` porte la stratégie et les conventions déterministes, pas les matrices particulières de chaque image ; voir IA §10.3. Les tableaux JSON ci-dessous sont une représentation pédagogique d'objets internes, pas transport HTTP.

### 7.2 GradCAMResult — champs obligatoires inchangés

| Champ | Type / règle |
|---|---|
| status | enum ok/unavailable ; entrée invalide lève IAError |
| class_index, class_label | int non bool, dans [0,K−1] ; string exactement class_order[index] |
| model_version, mapping_version, preprocess_version, context_id | strings, mêmes que PredictionResult |
| pass_logits | list[float] longueur K ou null ; finie et non null si ok, null possible si échec avant forward |
| heatmap | float32 CPU tensor [Hc,Wc] fini [0,1] si ok ; null si unavailable |
| valid_mask | bool CPU tensor [Hc,Wc] si ok ; null si unavailable ; hors masque heatmap=0 de stockage, transparent en affichage |
| geometry | Geometry de PreparedImage |
| error_code | string ou null ; null si ok, code XAI si unavailable |
| warning | string : « Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation. » |

Parité : vérifier aussi le contexte et les versions avec PredictionResult. Si sortie XAI ok, comparer pass_logits aux logits prédiction avec la tolérance approuvée, et classe explicite avec demande validée. Ne pas exiger que la classe demandée soit argmax si le futur API autorise une autre classe. En cas de mismatch, ne pas exposer de carte ; erreur typée si contexte invalide ; échec XAI isolé si différence inexpliquée dans une passe valide (voir §14). Une prédiction valide reste disponible si seule la carte échoue, selon IA §7.3 ; aucun statut HTTP définitif ici.

### 7.3 Exemple fictif complet (indisponibilité, conforme à IA §7.4)

```json
{
  "status":"unavailable",
  "class_index":1,
  "class_label":"classe_B",
  "model_version":"toy-model-v1",
  "mapping_version":"toy-map-v1",
  "preprocess_version":"toy-pre-v1",
  "context_id":"toy-request-01",
  "pass_logits":[0.0,1.0,0.0],
  "heatmap":null,
  "valid_mask":null,
  "geometry":{
    "raw_hw":[100,200],"canonical_hw":[100,200],"model_hw":[224,224],
    "raw_to_canonical":[[1,0,0],[0,1,0],[0,0,1]],
    "canonical_to_model":[[1.12,0,0],[0,1.12,56],[0,0,1]],
    "model_valid_rect":[0,56,224,168],"canonical_valid_rect":[0,0,200,100],
    "operations":[
      {"kind":"resize","input_hw":[100,200],"output_hw":[112,224],"matrix":[[1.12,0,0],[0,1.12,0],[0,0,1]],"rect_xyxy":null},
      {"kind":"pad","input_hw":[112,224],"output_hw":[224,224],"matrix":[[1,0,0],[0,1,56],[0,0,1]],"rect_xyxy":[0,56,224,168]}
    ],"interpolation":"bilinear","align_corners":false
  },
  "error_code":"CAM_CONSTANT",
  "warning":"Grad-CAM : visualisation explicative, pas une localisation pathologique validée ni une segmentation."
}
```

Variante succès entièrement définie sur papier : mêmes champs et Geometry, status=ok, error_code=null, heatmap H[i,j]=j/199 pour 0≤i<100, 0≤j<200, valid_mask entièrement true. Il s'agit d'une fixture de contrat et non d'une explication obtenue par un réseau ; pas d'image générée. Cette formule définit un tenseur CPU float32 dans le futur objet interne, non une liste JSON réellement livrée au client.

### 7.4 GradCAMConfig dans model_config.json

Reprendre exclusivement `target_layer:string` (nom module local exact), `activation_point:module_output|post_relu`, `algorithm:"gradcam"`, `implementation_version:string`, `interpolation:"bilinear"`, `align_corners:bool`, `constant_tolerance:float>=0` fini. Aucune nouvelle clé. Exemple du contrat IA : target_layer `features.norm5`, activation_point `post_relu`, align_corners=false, constant_tolerance=0.000001 ; valeurs **toy**, pas couche ni seuil opérationnels. Le mode de capture doit effectivement correspondre au point déclaré ; l'implémentation versionnée décrit projection, bord, contrôles et règle de parité. Une modification de la couche ou de la méthode effective après publication requiert une release versionnée, jamais une réécriture silencieuse du bundle. G10 consommera les six fichiers existants, pas de septième fichier Grad-CAM obligatoire.

## 8. Chemins exacts du repository

| Chemin | Usage futur / propriétaire |
|---|---|
| `docs/guides/G09_gradcam_explicabilite.md` | présent guide documentaire, M2 |
| `docs/contracts/model_contract.md`, `docs/contracts/data_schema.md` | exigences normatives, conserver |
| `src/pneumovision/explainability/gradcam.py` | calcul XAI, M2 |
| `src/pneumovision/models/baseline.py`, `src/pneumovision/models/densenet.py` | architectures locales validées, M2 |
| `src/pneumovision/inference/preprocessing.py` | recette et Geometry communs, M2/M1 |
| `src/pneumovision/inference/predictor.py`, `src/pneumovision/inference/loader.py` | prédiction/parité et chargement, G10, M2 |
| `configs/preprocess.yaml` | recette auditée, M1/M2 |
| `tests/models/test_gradcam.py`, `tests/models/test_preprocessing.py` | assertions futures XAI/géométrie |
| `tests/integration/test_pipeline.py` | cohérence inter-composants, M1/M2/M3 |
| `artifacts/releases/<model_version>/model_config.json`, `preprocess.json` | config et snapshot immuables, G10 |
| `frontend/src/components/Heatmap.tsx` | superposition future, G12, M3 |

G09 ne crée aucun des fichiers applicatifs, ni nouvel endpoint, ni notebook imposé. Pas de modification du plan de repo 05 V1.1. G10 précisera export/loader ; le contrat API, le transport, les contrôles HTTP et le composant UI seront formalisés séparément.

## 9. Compréhension progressive du futur code — fragments non exécutés

### 9.1 [E] Ordre des sous-étapes futures

1. Calcul à la main et fixtures d'activation/gradient, sans données ni poids. Implémenter ultérieurement le noyau alpha/somme/ReLU par sous-étape, valider formes et cas dégénérés.
2. Construire une architecture synthétique locale avec initialisation aléatoire uniquement pour tester shapes, pas modèle de transfert validé. Tester CAM vs Grad-CAM pour GAP+Linear et la connexion des couches candidates. Examiner la version réellement installée ; confirmer activation_point exact. Vérifier toutes les BN et état des paramètres.
3. Tester préparation et Geometry sur grilles synthétiques rectangulaires, motifs asymétriques, padding/crop/orientation. Comparer aux calculs §4.8. Pas d'images patients. Fixer politique et tolérances techniques avec preuves.
4. Relier une passe XAI au même PreparedImage que la prédiction (versions/context). Valider la parité des logits avant autoriser l'affichage. Tests de concurrence, nettoyage et coût. Aucun modèle opérationnel avant mapping, droits, audit et évaluation selon contrats.
5. Après validation complète, M2/M1 préparent les preuves, M3 contrôle leur intégration. G10 consomme le résultat, G12 affichera, G13 vérifiera pipeline complet. Ne pas contourner erreur pour obtenir une carte spectaculaire.

### 9.2 [E] Forward hook et graphe : lecture d'un fragment

Le hook de module reçoit (module, inputs, output) pendant le forward. Il sert à obtenir la sortie d'une couche effectivement exécutée ; le hook ne doit ni remplacer la sortie, ni enregistrer une copie détachée comme cible du gradient. Un handle permet sa suppression. Fragment conceptuel limité au cas d'un module dont la sortie tensorielle n'est pas mutée ensuite, appelé une seule fois, sous verrou/requête isolée et hors inference_mode. Variables préparées par l'adaptateur autorisé ; ce n'est pas une fonction de production complète.

```python
# Lecture uniquement — non exécuté ; model déjà chargé, eval, point validé.
activations = []
def capture(module, inputs, output):
    activations.append(output)  # conserver le vrai lien au graphe

handle = target_module.register_forward_hook(capture)
try:
    with torch.enable_grad():
        # x doit être un tenseur ordinaire créé hors inference_mode.
        x = prepared_image.tensor.to(device).detach().clone()
        x.requires_grad_(True)
        logits = model(x)
        # Avant la suite : contrôler type, shape [1,K], finitude,
        # classe autorisée, une seule activation et connexion au graphe.
        A = activations[0]
        z = logits[0, class_index]
        G, = torch.autograd.grad(z, A, create_graph=False,
                                 retain_graph=False, allow_unused=False)
        # A/G: [1,C,h,w] ; contrôler finitude et dimensions.
        A_value = A.detach().float()
        G_value = G.detach().float()
        alpha = G_value.mean(dim=(2, 3), keepdim=True)
        L = (alpha * A_value).sum(dim=1, keepdim=True).relu()
        # L: [1,1,h,w]. Garder logits détachés pour contrôle de parité.
finally:
    handle.remove()
    activations.clear()
# Le scope réel doit aussi libérer toutes les références au graphe.
```

`x.requires_grad_(True)` fait exister un chemin différentiable même pour modèle gelé. `.detach()` de x est avant nouveau forward ; ne pas faire de `.detach()` de A avant autograd.grad. `autograd.grad` renvoie le gradient sans écrire dans `.grad` des paramètres. `keepdim` conserve les axes pour broadcasting ; somme sur dim=1 (canaux), pas sur le batch. Le fragment montre une seule couche compatible, pas un traitement d'exceptions complet : contrôles, conversions IAError, limites, scope de vie de A/G/logits et orchestrateur doivent être construits et testés plus tard. Une exception pendant forward ou gradient doit retirer le hook. Ne jamais retourner A ou G au client, ni retenir le graphe au-delà du calcul.

### 9.3 [E] Cas DenseNet et opérations in-place

Dans torchvision de référence, le forward fait `features = self.features(x)` puis ReLU fonctionnelle `F.relu(features, inplace=True)`, GAP et classifier. Le hook sur norm5 ou features peut voir le même objet tensor modifié après l'appel. Un `output.clone()` enregistré dans le hook sans être consommé par le reste du forward n'est généralement pas un ancêtre de z ; autograd.grad(z, copie) peut échouer. Une copie détachée peut servir à la comparaison numérique, pas au gradient. Pour un véritable point post_relu, candidat : adaptateur local approuvé exposant la sortie de la ReLU effectivement utilisée par GAP, sans altérer l'architecture/poids ; si adaptation fonctionnelle (par exemple version non in-place), démontrer équivalence des logits, des buffers et de l'état, et déclarer exactement activation_point. Un hook sur une conv candidate non mutée reste une alternative à tester. Ne pas patcher globalement `torch.nn.functional.relu` ni faire de hook de sortie qui remplace arbitrairement un tensor. Une capture pré-ReLU requiert un chemin dont le graphe conserve cette valeur et une preuve de non-mutation. Si aucune solution compatible avec l'architecture et config approuvées, demander revue motivée avant changement. Ne pas fixer la couche maintenant.

### 9.4 [E] Prédiction séparée et contexte d'inférence

Concept de scopes : `predict` sous `model.eval()` et no_grad/inference_mode ; terminer entièrement ce contexte. `generate_gradcam` sous eval et autograd. PreparedImage créé avec tenseur ordinaire ; si issu d'inference_mode, recréer une copie ordinaire hors de celui-ci avant requires_grad (vérification future avec API de version). `enable_grad` imbriqué seul dans inference_mode n'est pas un correctif. Ne pas faire passer un graphe conservé de predict vers generate_gradcam. L'adaptateur conserve la référence immuable au modèle et à l'image, vérifie class_index et versions, compare les logits bruts de la passe XAI à ceux de predict (tolérance et précision approuvées), libère les graphes. Préserver les `.grad` éventuellement existants dans fixtures de test ; pas d'optimizer.zero_grad qui les effacerait. Mode de service déjà eval ; ne pas alterner train/eval entre requêtes. Aucun calcul de loss nécessaire.

### 9.5 [E] Projection : lecture de petites opérations

```python
# Lecture uniquement — hypothèse align_corners=False, convention §4.7.
L_model = torch.nn.functional.interpolate(
    L, size=(224, 224), mode="bilinear", align_corners=False
)
# Pour chaque centre canonique q, m = M @ q ; grid[...,0]=2*m_x/224-1,
# grid[...,1]=2*m_y/224-1. grid shape [1,Hc,Wc,2], ordre x puis y.
# mask_model: [1,1,224,224] bool obtenu de model_valid_rect.
V = mask_model.to(dtype=L_model.dtype)
num = torch.nn.functional.grid_sample(
    L_model * V, grid, mode="bilinear", padding_mode="border",
    align_corners=False
)
den = torch.nn.functional.grid_sample(
    V, grid, mode="bilinear", padding_mode="border",
    align_corners=False
)
# Contrôler finitude, valid_mask géométrique et dénominateurs > 0
# sur région attendue ; sinon CAM_GEOMETRY. Ne pas diviser hors masque.
# Puis quotient seulement aux positions valides, min-max sur ces positions.
```

Ce fragment n'est pas l'algorithme complet : validation de la chaîne affine, masques de centres, bornes avant allocations, cas vides, tolérances, indices batch et channel, normalization et conversion CPU sont indispensables. `grid_sample` travaille en coordonnées normalisées et son dernier axe est (x,y), non (ligne,colonne). La politique border ne doit pas rendre valide une zone hors crop/padding : le masque géométrique reste autoritaire. Une grille complète peut coûter beaucoup de mémoire ; calcul par tuiles/lignes candidat après mesure, avec résultats et min/max global sur région valide identiques. Ne pas normaliser tuile par tuile. G09 ne fixe pas l'implémentation réelle.

### 9.6 [E] Nettoyage et concurrence

Les hooks sont attachés au module et non à un thread/requête. Deux forwards simultanés sur un module portant un hook peuvent mélanger les captures. P0 candidat simple : sérialiser tous les forwards sur une même instance lorsqu'un hook XAI est actif, y compris `predict` concurrent, via verrou interne et capture locale, handle supprimé dans finally avant libération ; pas de verrou seulement autour des appels XAI si predict partage l'instance. Alternative après mesure : instance XAI séparée de même état/version, isolation stricte et parité prouvée, coût mémoire à justifier. Aucun stockage global des cartes/activations, aucun hook permanent de debug. En cas d'annulation/timeout, le travail peut continuer dans le worker : garder le verrou jusqu'à la fin effective et nettoyage, éviter que la requête suivante ne récupère l'état précédent ; limites et stratégie M3 à formaliser. Ne pas promettre une interruption immédiate d'un kernel GPU. Erreur OOM : libérer références et ressources, ne pas boucler automatiquement sur de nouvelles allocations ni changer device/config sans politique approuvée. Pas de trace brute ni d'image dans logs.

## 10. Exercices corrigés — papier, valeurs fictives

**1 — Shapes et réduction.** A et G de forme [1,32,7,7]. Après mean(2,3,keepdim=True), alpha [1,32,1,1] ; produit [1,32,7,7] ; somme(dim=1,keepdim=True) [1,1,7,7] ; interpolation [1,1,224,224]. 32×49=1568 valeurs pour A, soit 6272 octets float32. Une moyenne incluant dim=1 perd les poids distincts par canal.

**2 — Moyenne et signe.** G¹=[[1,−1],[1,−1]], G²=[[2,0],[0,2]]. α₁=0, α₂=1. A¹ peut être très élevée et ne contribuer à cette approximation que par zéro ; ne pas conclure qu'elle n'influence jamais le modèle. Moyenne de ReLU(G¹)=.5 n'est pas le coefficient Grad-CAM.

**3 — Calcul complet.** Refaire §4.4 sans aide : α=(.5,−.5), S=[[-1.5,−.5],[.5,1.5]], L=[[0,0],[.5,1.5]], normalisée [[0,0],[1/3,1]] sous couverture complète sans transformation. La valeur négative du canal 2 doit participer avant ReLU.

**4 — Dérivée GAP.** h=w=7, poids classifier w_ck=2.45. ∂z/∂A=2.45/49=.05 à chaque position ; α=.05. Pour deux canaux de poids 2.45 et −.98, α=(.05,−.02). S_GradCAM=S_CAM/49. Si capture avant une ReLU, la dérivée n'est plus forcément constante (dépend du masque ReLU).

**5 — Logit ou Softmax.** Deux logits [a,b]=[2,1], p_a≈.7311. ∂a/∂a=1 ; ∂p_a/∂a=p_a(1−p_a)≈.1966 ; ∂p_a/∂b=−.1966. La dérivée Softmax combine les deux logits et peut saturer ; utiliser logit cible selon contrat, indépendamment de T.

**6 — Couche gelée.** Tous paramètres requires_grad=False, x sans requires_grad. La passe ne construit pas nécessairement de graphe exploitable. Correction : x ordinaire requires_grad=True, forward en eval hors inference_mode, autograd.grad vers A réelle ; aucun paramètre dégelé ni BN changée.

**7 — Hook déconnecté.** Le hook stocke `output.detach()` ; z est calculé à partir de output. Autograd vers la copie détachée ne donne pas le gradient recherché. Correction : conserver le véritable tensor connecté, obtenir G puis détacher pour calcul de carte. Un clone non utilisé par le forward ne suffit pas non plus.

**8 — Interpolation.** L=[[0,2],[4,6]], (u,v)=(.25,.75). Poids (.1875,.0625,.5625,.1875) ; somme=3.5. Pour 2→4, j=1,i=2 correspond à ces coordonnées avec align_corners=false. Avec j=0,i=0 on obtient indices −.25,−.25, extension par bord proposée → 0. Ne pas extrapoler linéairement en dehors sans politique.

**9 — Letterbox.** Refaire [100,200]→[112,224]→[224,224], offsets 56 vertical. M(x,y)=(1.12x,1.12y+56). M⁻¹(112,112)=(100,50). (112,20) hors contenu. Masque modèle vrai pour y centres de lignes 56…167, faux ailleurs. Masque canonique tout vrai si aucune autre perte.

**10 — Arrondi.** Canonical H=101,W=203 ; resize letterbox côté long 224, règle floor fictive : Hr=floor(101×224/203)=111, Wr=224, top=floor((224−111)/2)=56, bottom=57. sx=224/203≈1.10345 ; sy=111/101≈1.09901. M doit employer sy réel, non sx pour les deux. model_valid_rect=[0,56,224,167]. Règle arrondi/offset définitive à auditer, pas fixée par exercice.

**11 — Crop.** §4.8 : canonical_valid_rect=[56.25,6.25,143.75,93.75], j=56…143 et i=6…93. 7744 centres valides, couverture=.3872. Un pixel de centre (143.5,93.5) valide ; (144.5,93.5) hors crop. Le masque décrit couverture de transformation, pas segmentation.

**12 — Orientation et composition.** Raw [3,5], R rotation horaire §4.8, point raw (.5,.5)→(2.5,.5) canonical. Puis resize direct canonical [5,3]→[224,224], x_m=(224/3)×2.5≈186.667, y_m=(224/5)×.5=22.4. M·R et non R·M. Le modèle et l'affichage doivent partager le canonical.

**13 — Masque et interpolation pondérée.** Un échantillon bilinéaire donne poids .5 à une valeur valide 2 et .5 à une valeur padding 100. Num=.5×2+.5×0=1 ; den=.5 ; quotient=2. La moyenne naïve 51 utilise le padding ; mise à zéro seule sans correction donne 1 et dilue le signal. Proposition masquée §4.7. Si den=0 sur région attendue, CAM_GEOMETRY.

**14 — Normalisation sur valide uniquement.** Carte projetée [[5,7],[100,3]], V=[[true,true],[false,true]]. Min valide=3, max valide=7, sortie [[.5,1],[0,0]]. Le 100 invalide n'influence pas l'échelle. V distingue les deux zéros (pixel exclu vs valeur minimale). Aucun calcul sur masque vide.

**15 — Constante et NaN.** Carte valide [2,2,2,2] : plage=0 → CAM_CONSTANT, heatmap/valid_mask=null. Carte [0,1,NaN,2] invalide → indisponible ; si NaN provient du gradient CAM_GRADIENT, sinon échec XAI CAM_FAILED (ou CAM_GEOMETRY si origine géométrique prouvée). Ne pas remplacer NaN par zéro. Une carte toute nulle est constante aussi.

**16 — Overlay.** D=(.4,.4,.4), C=(1,0,0), a=.3. O=(.58,.28,.28) sur masque vrai ; sur masque faux image seule. Changer a ne doit pas relancer modèle ni preprocessing. Une valeur 1 de carte indique maximum relatif, non certitude médicale.

**17 — Mémoire.** Canonical [3000,3000] : 9 000 000 pixels, heatmap float32 36 Mo décimaux, masque bool ~9 Mo, grid float32 XY 72 Mo ; total de ces trois buffers ~117 Mo, hors copies et graphe. Estimation pas mesure. Limiter dimensions et concurrence avant allocation, projection par blocs seulement si parité et min/max globaux prouvés.

**18 — Parité et concurrence.** A et B utilisent même release mais contexts différents ; un hook partagé a capturé A lors de la passe B. Correction : aucun mélange, CONTEXT_MISMATCH pour rattachement invalide, isoler/sérialiser toutes passes ; ne pas simplement comparer shapes. Si context correct mais logits XAI diffèrent inexplicablement, carte indisponible CAM_FAILED proposé, diagnostic privé. Garder prédiction valide si échec XAI isolé.

**19 — Sensibilité de la méthode.** Une carte visuellement plausible reste presque identique après randomisation des poids d'une fixture. Conclusion : signal d'alerte sur la dépendance de la carte au modèle, pas preuve automatique d'invalidité clinique ni seuil universel. Documenter protocole sur copies non livrées, seed et métrique candidate, ne jamais randomiser modèle servi ou choisir sur test réservé.

**20 — Grad-CAM++ et division.** Si Y est un logit localement linéaire en A, dérivées seconde et troisième nulles ; a=0/0 dans formule §4.5. Ne pas remplacer arbitrairement par 1. La variante nécessite un choix de score et des hypothèses spécifiques ; rester Grad-CAM classique P0.

## 11. Questions de maîtrise

1) Qu'est-ce qu'une explication locale post-hoc ? 2) Une Feature Map est-elle une probabilité ? 3) Pourquoi une grille 7×7 interpolée reste grossière ? 4) Quelles hypothèses CAM ? 5) Pourquoi moyenne des gradients ? 6) Quelle perte d'information induit-elle ? 7) Pourquoi ReLU après somme ? 8) Pourquoi logit plutôt que Softmax ? 9) Démontrer relation CAM/Grad-CAM pour GAP+Linear. 10) Quelles formes de A/G/alpha/L ? 11) Pourquoi classe explicite et ordre validé ? 12) Différence eval/no_grad/inference_mode ? 13) Peut-on calculer un gradient avec paramètres gelés ? 14) Pourquoi detach et clone de A peuvent être incorrects ? 15) Comment capturer post_relu DenseNet sans mutation ambiguë ? 16) Pourquoi autograd.grad ? 17) Pourquoi retirer les hooks dans finally ? 18) Pourquoi verrou aussi predict ? 19) Différence raw/canonical/model ? 20) Pourquoi M et non M⁻¹ pour pull de sortie canonique ? 21) Effet de align_corners ? 22) Pourquoi exclure padding et conserver masque hors crop ? 23) Quand normaliser ? 24) Comment traiter constante/NaN ? 25) Comment lier deux passes ? 26) Que signifie une heatmap indisponible ? 27) Pourquoi Grad-CAM++ facultative ? 28) Pourquoi une carte ne prouve pas de localisation clinique ? 29) Pourquoi choisir couche sur développement et non test ? 30) Quels éléments publier sans données privées ? Savoir expliquer sans notes puis résoudre §10 ; pas de seuil pédagogique imposé.

## 12. Commandes futures — Windows CMD, Colab/Kaggle et Docker

Après validation de la préparation, droits, environnement et implémentation effective des fichiers cibles, depuis racine du dépôt privé sous Windows CMD : `cd /d C:\chemin\PneumoVision-AI`, `python --version`, puis `python -m pytest tests/models/test_gradcam.py` ; selon sous-étape `python -m pytest tests/models/test_preprocessing.py tests/integration/test_pipeline.py`. Arguments exacts et fixtures à définir en réalisation, pas de fichiers de tests créés ici. Sur Colab/Kaggle autorisé et isolé : mêmes commandes depuis dépôt monté, préfixe `!` si cellule notebook ; aucune donnée réservée, aucun poids non autorisé ni affichage patient public. GPU non garanti ; CPU avec fixtures petites obligatoire. Docker runtime plus tard G14/G13, aucun montage Data de recherche ni poids téléchargés au démarrage ; mêmes versions et fixtures de parité dans environnement approuvé. Ces commandes ne sont pas à exécuter aujourd'hui. Pas de commande pip, download, entraînement ou évaluation réelle dans cette étape.

## 13. Tests futurs — assertions et preuves attendues

Tous les scénarios ci-dessous sont des tests **à implémenter et exécuter ultérieurement**, initialement avec fixtures synthétiques. MC23–MC26 du contrat IA restent les exigences de base ; ces scénarios les détaillent sans créer de nouveau registre de décisions. Noms de fichiers canoniques existants dans 05 ; aucune exécution aujourd'hui.

| ID | Cible future | Fixture / assertion |
|---|---|---|
| X01 | test_gradcam | A/G mêmes shapes [1,C,h,w], alpha [1,C,1,1], sortie [1,1,h,w] |
| X02 | test_gradcam | calcul manuel §4.4 exact à tolérance approuvée |
| X03 | test_gradcam | moyenne de gradients signés, ReLU après somme, pas de ReLU par canal |
| X04 | test_gradcam | fixture GAP+Linear, relation CAM/Grad-CAM à facteur Z |
| X05 | test_gradcam | cible logit, changement classe change gradient si fixture discriminante ; pas de Softmax ni loss |
| X06 | test_gradcam | indices −1,K,float,bool refusés CLASS_INDEX_INVALID |
| X07 | test_gradcam | couche absente/non spatiale/config non compatible rejetée, pas de module utilisateur |
| X08 | test_gradcam | CNN profil G05 : candidates 64×56² et 64×28² cohérentes |
| X09 | test_gradcam | DenseNet121 fixture weights=None : forme 1024×7² et 32×7², vérifier version réelle |
| X10 | test_gradcam | capture post_relu réellement connectée, comparaison mutation pré/post in-place et logits |
| X11 | test_gradcam | activation détachée/unused → CAM_GRADIENT, pas de carte |
| X12 | test_gradcam | tous paramètres gelés, x différentiable, gradients présents si fixture non dégénérée |
| X13 | test_gradcam | modèle eval, buffers BN, paramètres, .grad préexistants inchangés après XAI |
| X14 | test_gradcam | no_grad vs eval et passe XAI hors inference_mode, aucun graphe de predict réutilisé |
| X15 | test_gradcam | carte zéro/constante/plage ≤ tolérance → CAM_CONSTANT, nulls |
| X16 | test_gradcam | gradient NaN/Inf → CAM_GRADIENT ; activation/carte non finie → indisponible, code selon origine |
| X17 | test_preprocessing | Geometry shapes, ordre opérations, matrices finies et inversibles, rectangles bornés |
| X18 | test_gradcam | interpolation 2→4, valeurs §4.6, centres/bordures, align_corners versionné |
| X19 | test_gradcam | letterbox [100,200] → valid_mask canonique entier et padding exclu |
| X20 | test_gradcam | arrondi non uniforme §10 ex.10, matrice sx/sy et offsets effectivement réalisés |
| X21 | test_gradcam | crop §4.8 : 7744 centres couverts, autres transparents ; min/max sur valide |
| X22 | test_gradcam | resize direct anisotrope, repère x/y non transposé, motif asymétrique |
| X23 | test_preprocessing | rotation/orientation et composition R puis M, même canonical pour affichage |
| X24 | test_gradcam | interpolation masquée : valeurs arbitraires padding ne modifient pas projection valide |
| X25 | test_gradcam | masque vide, matrices singulières, couverture incohérente → CAM_GEOMETRY |
| X26 | test_gradcam | shape CPU float32 heatmap et bool valid_mask, [0,1], hors masque zéro |
| X27 | test_pipeline | même PreparedImage, versions/context_id/classe, logits passe XAI vs predict à tolérance approuvée |
| X28 | test_pipeline | mismatch contexte → IAError CONTEXT_MISMATCH ; différence logits inexpliquée → pas de carte |
| X29 | test_pipeline | prédiction ok + XAI indisponible → prédiction préservée et avertissement, aucun faux résultat |
| X30 | test_gradcam | handle retiré sur succès, exception forward, gradient/projection ; pas de référence persistante au graphe |
| X31 | test_pipeline | deux requêtes et predict concurrent : aucun mélange capture, état modèle invariant |
| X32 | test_pipeline | annulation/timeout/OOM simulé, cleanup et isolement jusqu'à fin effective ; erreur sûre |
| X33 | test_preprocessing | profils Data/web distincts mais parité pixels/tensor/Geometry sur entrées communes admissibles |
| X34 | test_pipeline | overlay futur G12 : même repère canonique, alpha 0/1, hors masque transparent, légende non clinique |
| X35 | test_pipeline | aucun log image/tensor/patient/chemin/secret, aucun cache de requêtes, couche choisie localement |
| X36 | test_gradcam | [A] randomisation contrôlée de copie synthétique, protocole de sensibilité documenté, aucun seuil inventé |

Preuves futures : commit, versions/lock, OS/device/dtype, seed pour fixtures, config/implementation_version, formes, tolérance justifiée, résultat réel pytest et erreurs nettoyées. Tests de stabilité mémoire et concurrence sur machine autorisée après étape 10 ; aucun benchmark déclaré. Tester parité numérique plutôt que supposer bitwise identique entre matériels. M1 valide transformations, M2 gradients/algorithme, M3 orchestration/affichage ; revue commune avant promotion. Tests de contrat API et UI détaillés G13, pas implémentés ici.

## 14. Erreurs fréquentes et comportements contractuels

| Situation | Cause possible | Comportement / correction future |
|---|---|---|
| Classe type bool, float, hors bornes | indices non validés | IAError CLASS_INDEX_INVALID, pas de carte |
| PreparedImage autre requête/release | mélange d'état | IAError CONTEXT_MISMATCH, aucun mélange |
| Bundle/couche config non pris en charge | artefact incohérent | IAError CONFIG_UNSUPPORTED / ARTIFACT_INTEGRITY selon cause, moteur non prêt ; G10 |
| Entrée prétraitée invalide | shape/dtype/non-fini | IAError INPUT_PREPROCESS ; ne pas réparer arbitrairement |
| Logits predict invalides | shape ou NaN | MODEL_OUTPUT_INVALID ; aucune prédiction |
| Gradient absent, forme inattendue, NaN/Inf gradient | no_grad, inference_mode, détachement, hook mauvais, overflow | CAM_GRADIENT, status unavailable ; revoir graphe et précision |
| Carte brute/projetée constante | contributions nulles ou plage ≤ tolérance | CAM_CONSTANT, heatmap/valid_mask null |
| NaN/Inf dans activation/carte | calcul XAI non fini | CAM_FAILED proposé si hors gradient/géométrie ; aucune carte ; ne pas nan_to_num |
| Matrice singulière, rect incohérent, masque vide | chaîne incompatible | CAM_GEOMETRY, aucun faux alignement |
| Carte décalée ou miroir | repères, H/W, x/y, EXIF, offsets, align_corners | CAM_GEOMETRY si non alignable ; vérifier fixtures et canonical |
| Logits XAI incompatibles avec prédiction | précision, état, mauvais forward | CAM_FAILED proposé pour échec isolé, CONTEXT_MISMATCH si rattachement invalide ; aucune carte |
| OOM, temps ou capacité | grande image, graphe, concurrence | RESOURCE_EXHAUSTED selon IA §9 ; libération ressources ; si prédiction valide et échec XAI isolé, résultat partiel selon contrat ; adaptation HTTP future |
| Autre erreur XAI isolée | hook/module/calcul | CAM_FAILED et nettoyage ; prédiction valide conservée |

`IAError` conserve `code`, `message` nettoyé non clinique, `retryable` bool et `stage` enum contractuel (gradcam pour ce calcul). Codes CAM_* dans GradCAMResult unavailable pour impossibilité de carte ; entrée/contrat invalide lève IAError. Aucun nouveau code inventé, aucune correspondance HTTP ratifiée. Les distinctions CAM_FAILED pour carte non finie non issue du gradient et mismatch numérique isolé sont des précisions proposées cohérentes avec le code générique existant, à vérifier en intégration. `pass_logits` non null si ok, null possible si échec avant forward ; jamais inventer logits. Ne jamais remplir carte/masque par zéros pour simuler succès. Si contexte/geometry invalide ne peut être représenté honnêtement, lever IAError appropriée plutôt que fabriquer Geometry. Aucune trace Python, détail de couche privée, tag patient, image ou hash privé en réponse publique. Voir IA §§7.3,9 ; transport G11/contrat API.

## 15. Optimisation mémoire, CPU/GPU et stockage

Budget 0 DH, 100 Go cible locale : 65 Bronze/archives, 3 manifestes/audits, 7 cache, 7 artefacts IA, 8 environnements Python, 7 Docker, 3 réserve. Alertes 80/90/100 Go, pas de réallocation implicite. Aucun nouveau stockage systématique des cartes, graphes, activations ou images d'upload ; temporaires bornés, purge même en erreur. Aucun cache partagé entre requêtes, pas de second Bronze. Le bundle reste exactement six fichiers. Fixtures et rapports autorisés seulement dans enveloppes existantes. Aucun abonnement GPU ni coût non approuvé.

Coût XAI ≈ un forward différentiable supplémentaire + dérivée ciblée + projection, pas simplement un forward normal. Gel des paramètres ne supprime pas les activations nécessaires au gradient d'entrée. `retain_graph=False`, `create_graph=False`, A/G détachés après gradient, pas de référence persistante dans closures/hooks, pas de backward d'entraînement. Mesurer pic RSS/VRAM, temps froid/chaud, coût séparé predict/Grad-CAM, résolution canonique et concurrence, même device/profil/dtype. CPU obligatoire de référence ; GPU local ou cloud seulement si droits/capacité, quotas non garantis. Float32 candidat, AMP pour XAI non imposée ; comparer parité et finitude si envisagée. Limiter B=1 pour API, plafonds decoded bytes/pixels du web avant allocation, masque/grille en mémoire bornée. Projection par blocs possible si validation mathématique et min/max global ; deux passes sur blocs ou buffers contrôlés, pas de normalisation locale. Budget et limites transport restent à mesurer avec M3 ; aucune limite numérique web définitive ajoutée. Ne pas réduire les tests scientifiques réservés pour faire tenir XAI : optimiser runtime indépendamment des plans Data.

## 16. Sécurité, droits, reproductibilité et limites scientifiques

### 16.1 [E] Sécurité et confidentialité

Charger uniquement une release locale approuvée et vérifiée, aucune couche/poids/URL dynamique venant d'une requête. Aucun pickle utilisateur. Décoder via recette commune et profils data/web autorisés, vérifier format réel, bornes, codecs et dimensions avant allocations, purger temporaires. Le seul décodage ne garantit pas anonymisation. Une carte est un dérivé potentiellement sensible, même sans l'image : droits de création, stockage, partage et publication à vérifier (G02). Aucune radiographie patient ni heatmap dérivée non autorisée dans Git, logs, notebook partagé ou démo publique. M3 ne lit pas les données de recherche, M2 entraînement n'accède pas aux tests réservés. Aucun exemple téléchargé ou acquis aujourd'hui.

### 16.2 [E] Reproductibilité

Documenter release, classe demandée/ordre, preprocessing et géométrie effective, target_layer/activation_point, algorithm/implementation_version, interpolation et align_corners, tolérances justifiées, dtype/device/versions, stratégie de concurrence et preuve de parité. Ne pas écrire un identifiant patient dans context_id. Le commit d'entraînement et d'export restent distincts selon IA V1.1 ; preuves de parité si commits diffèrent. Aucun changement silencieux de couche ou méthode après gel ; nouvelle release si nécessaire. Les fixtures et rapports ne sont pas un septième fichier de livraison. La représentation palette/opacity ne change pas la carte scientifique ; trace UI séparée dans futur contrat API. Vérifier stabilité et effets de bord avec les tests §13.

### 16.3 [E] Ce que Grad-CAM ne démontre pas

- Elle explique un logit via une approximation locale, pas le mécanisme causal complet ; elle peut être insensible à certains changements, dépendre du point de capture et omettre les contributions négatives. Une grille grossière interpolée peut sembler plus précise qu'elle n'est. Chaque carte est normalisée relativement à elle-même ; rouge d'une image n'est pas quantitativement comparable à rouge d'une autre, même classe.
- Une carte peut refléter marqueur, appareil, bordure, projection, texte, preprocessing ou biais de source ; une prédiction erronée peut avoir une carte plausible et une bonne prédiction une carte surprenante. Pas de garantie de fidélité, robustesse, équité ni utilité clinique.
- Aucun ground truth de localisation n'est nécessaire pour produire Grad-CAM, donc aucune validation de localisation n'en découle. Les boîtes éventuellement disponibles côté Data ne sont pas automatiquement des annotations de segmentation. Une vraie tâche de détection/segmentation et IoU/mAP nécessiterait un protocole distinct, données compatibles, métriques et validation ; hors MVP. Ne pas créer de score IoU fictif ni de seuil de carte clinique. Ne pas présenter une carte indisponible ou bleue comme absence d'anomalie.
- Le masque exprime la région observable après géométrie, pas la localisation d'une lésion. Exclure padding de la projection n'efface pas son influence sur le réseau. Ne pas reconstruire crop perdu.
- G08 mesure performance sur tests réservés selon E1–E5. Aucun choix de couche/couleur/normalisation en observant les tests finals ; s'il faut modifier les choix scientifiques après accès, audit, nouvelle version et nouveau test vierge si nécessaire. A/B/C et niveaux de promotion inchangés. Aucun résultat réel ni généralisation affirmée.

### 16.4 [A] Tests critiques d'explicabilité

Les sanity checks de la littérature invitent notamment à examiner la sensibilité des cartes aux paramètres appris et à la tâche ; sur copies de modèles/fixtures autorisées, comparer avant/après randomisation contrôlée, avec protocole, métrique et limites explicités. Contrôler aussi transformations géométriques connues (échantillonnage, motifs asymétriques), cas à gradients nuls et stabilité sur répétitions. Ces analyses ne constituent pas des preuves cliniques et ne sont pas des critères numériques nouveaux. Ne pas randomiser le modèle servi, ne pas utiliser le test final pour optimiser la méthode. Les études en radiographie thoracique signalent des limites des méthodes de saillance ; elles ne fournissent aucune performance de PneumoVision. Les articles de CAM, Grad-CAM et Grad-CAM++ ne justifient pas à eux seuls la qualité des cartes de notre dataset.

## 17. Livrables et critères d'acceptation

Documentaire : guide G09 vingt rubriques, calculs complets, fragments de compréhension, références, 20 exercices corrigés, 30 questions, 36 tests futurs, conventions proposées et limites. Aucune implémentation ni preuve de fonctionnement. Validation de ce guide par la porteuse distincte des accords M1/M2/M3 à consigner et du Go opérationnel.

| ID | Responsable | Critère futur / documentaire |
|---|---|---|
| A01 | M2 | expliquer XAI et CAM/Grad-CAM/Grad-CAM++ sans confusion clinique |
| A02 | M2 | dériver alpha, somme, ReLU et exemple §4.4 avec formes correctes |
| A03 | M2 | sélectionner couche exacte localement autorisée et activation_point testé sur développement/fixtures, sans choix final prématuré |
| A04 | M2 | même forward, gradient logit cible, eval, modèle gelé, aucune modification poids/BN/grads |
| A05 | M1/M2 | Geometry conforme au contrat, orientation/photométrie/recette commune Data/web, parité sur entrées communes |
| A06 | M1/M2 | resize/crop/pad exacts, masque de couverture, padding exclu, projection et min-max sur valide |
| A07 | M2/M3 | GradCAMResult exact, même contexte/release/classe, pass_logits cohérents, aucun champ divergent |
| A08 | M2/M3 | cartes dégénérées/non finies/erreurs → indisponibilité ou IAError selon contrat, jamais carte fausse |
| A09 | M2/M3 | hooks nettoyés, graphe libéré, concurrence isolée y compris predict, limites mesurées |
| A10 | M3 | affichage canonique fidèle, hors masque transparent, avertissement visible et possibilité masquer carte ; preuve future G12/G13 |
| A11 | M1/M2/M3 | droits et confidentialité, aucun test réservé pour choix, aucune prétention localisation clinique |
| A12 | M2 | configuration versionnée et compatible avec six fichiers G10, tests futurs documentés, budget conservé |

À ce jour A01/A02 et l'organisation des exigences sont documentés, pas attestés comme acquis individuels ; A03–A12 exigent preuves ultérieures. Aucun seuil de performance ou de localisation. Le choix couche/activation, tolérances numériques, politique projection/bord/align_corners et ressources sont candidats à valider avant exécution. Si une convention exige de changer IA/Data, proposer un avenant motivé avant modification ; ce guide ne modifie pas ces contrats.

## 18. Plans A/B/C, replis et priorités

P0 : Grad-CAM classique, modèle eval et passe gradients distincte, couche spatiale validée localement, classe logit, calcul formes/alpha/somme/ReLU, Geometry canonique et masque, normalisation sûre, indisponibilité explicite, parité, sécurité/concurrence, tests synthétiques puis autorisés et avertissement. Le P0 est une fonctionnalité du MVP, pas une promesse que chaque image produit une carte informative. P1/A : Grad-CAM++ en théorie, comparaison de couches sur développement, sanity checks approfondis, optimisation par blocs/instance séparée après mesure ; pas de nouvelle dépendance imposée. P2 : détection/localisation/segmentation supervisée, validation clinique, métriques de localisation et extension non affine — hors MVP, nécessitent protocole/avenant.

Plans scientifiques conservés : A RSNA + CheXpert compatible ou complément approuvé, externe indépendant réservé (VinDr préféré entièrement hors développement, même train officiel) ; B RSNA seul + externe admissible ; C RSNA seul, test interne, externe différé et aucune généralisation externe démontrée. PadChest externe de remplacement seulement selon gates/accord, jamais complément et externe simultanément ; NIH non indépendant de RSNA. Toutes les alternatives conditionnelles et conditions de 03 restent applicables ; pas de réaffectation automatique de VinDr. Bascule selon gates d'accès, compatibilité, indépendance, budget, sécurité et accord avant gel, jamais selon performances ni uniquement manque GPU. RSNA non admissible → arrêt expérimental, fixtures techniques seulement, pas de modèle validé. E1–E4 selon plan, E5 évaluation finale de G08 ; G09 ne touche pas au test pour choisir la couche. limited_demo/complete_mvp restent IA §12.1.1, pas de nouvelle catégorie de livraison. Si carte indisponible sur une requête, résultat partiel selon IA ; si fonctionnalité XAI structurellement non opérationnelle, ne pas déclarer le MVP complet conforme sans revue des exigences P0. Repli CPU/limites de concurrence avant ajout d'infrastructure. Aucune dépense ni nouveau chemin canonique.

## 19. Ressources officielles et scientifiques — références reprises de S6.11

Les références ci-dessous sont celles déjà recensées lors de la précédente réponse S6.11. Conformément à la demande de reprise, aucune nouvelle recherche bibliographique n'est lancée ; les titres/liens et passages sont repris comme sources à étudier, pas comme une nouvelle vérification de disponibilité ou de compatibilité de version aujourd'hui. Les formules et exemples de ce guide sont une synthèse pédagogique, distinguée des résultats publiés.

| Priorité | Référence directe | Passage/objectif de lecture |
|---|---|---|
| E | [Zhou et al., Learning Deep Features for Discriminative Localization, CVPR 2016](https://openaccess.thecvf.com/content_cvpr_2016/html/Zhou_Learning_Deep_Features_CVPR_2016_paper.html) | GAP, poids du classifier et class activation maps |
| E | [Selvaraju et al., Grad-CAM: Visual Explanations from Deep Networks via Gradient-Based Localization, ICCV 2017](https://openaccess.thecvf.com/content_iccv_2017/html/Selvaraju_Grad-CAM_Visual_Explanations_ICCV_2017_paper.html) | section Grad-CAM : moyenne des gradients, pondération, ReLU et relation CAM |
| A | [Chattopadhay et al., Grad-CAM++: Generalized Gradient-Based Visual Explanations for Deep Convolutional Networks, WACV 2018](https://arxiv.org/abs/1710.11063) | pondération spatiale, dérivées supérieures et hypothèses de score |
| E | [PyTorch — Autograd mechanics](https://docs.pytorch.org/docs/stable/notes/autograd.html) | requires_grad, grad modes, eval indépendant, opérations in-place |
| E | [PyTorch — nn.Module](https://docs.pytorch.org/docs/stable/generated/torch.nn.Module.html) | register_forward_hook, handle.remove, train/eval |
| E | [PyTorch — grid_sample](https://docs.pytorch.org/docs/main/generated/torch.nn.functional.grid_sample.html) | grid normalisée, ordre x/y, padding_mode, align_corners et limites numériques |
| E | [Torchvision — source DenseNet](https://docs.pytorch.org/vision/stable/_modules/torchvision/models/densenet.html) | forward features → ReLU in-place → GAP → flatten → classifier ; vérifier version installée |
| A | [Adebayo et al., Sanity Checks for Saliency Maps, NeurIPS 2018](https://papers.nips.cc/paper_files/paper/2018/hash/294a8ed24b1ad22ec2e7efea049b8737-Abstract.html) | tests de dépendance des cartes aux paramètres et aux données |
| E/A | [Assessing the Trustworthiness of Saliency Maps for Localizing Abnormalities in Medical Imaging](https://pmc.ncbi.nlm.nih.gov/articles/PMC8637231/) | limites des méthodes de saillance en imagerie médicale et nécessité d'évaluation critique |

La référence autograd et la documentation des modules complètent G05–G07 ; les règles de Geometry restent celles du contrat IA V1.1, pas d'une bibliothèque externe. Vérifier la version précise des fonctions de gradient/interpolation, mode inference et code DenseNet à l'étape 10. L'étape 7 consolidera les ressources d'apprentissage ; aucune installation, acquisition d'article/dataset/poids ou test d'API ici.

## 20. Prompt de future session d'apprentissage et réalisation G09

> Après validation complète de la préparation, des droits et de l'environnement, accompagne M2, M1 et M3 dans G09 en petites sous-étapes. Reprends IA V1.1 §§5–7,9,10 et Data V1.1, G05–G08. Commence par XAI/CAM/Grad-CAM, dérive les gradients et alpha et fais résoudre §4.4/§10 sans code. Vérifie les acquis avant de montrer les fragments et de construire les fonctions sur fixtures synthétiques autorisées. Implémente progressivement noyau de carte, capture réelle connectée au logit, eval/gel, projection canonique et masque, normalisation et erreurs, parité et concurrence ; explique chaque entrée/sortie, dimension, commande et erreur. Fais valider le point de capture exact (CNN/DenseNet et ReLU in-place), les conventions et tolérances sur développement autorisé avant gel ; ne choisis jamais sur test réservé. Ne modifie pas poids, buffers, paramètres ou contrats silencieusement. Exécute seulement les tests autorisés, conserve preuves réelles, droits et limites ; aucune carte inventée. Grad-CAM n'est ni segmentation ni détection/localisation clinique validée. Valide l'intégration avec M1/M3 et documente fichiers modifiés, tests exécutés/non exécutés, blocages et suite G10.

---

## Bilan documentaire S6.11 et prompt suivant

G08 V1.0 définitivement validé et finalisé sans changement pédagogique ; G09 V1.0 rédigé et soumis à validation. Index 1/1 validé, guides 9/15 rédigés et 8/15 validés, contrats 2/3 rédigés et validés : 12/19 rédigés (63,2 %), 11/19 validés (57,9 %). Préparation globale 5/11 (45,5 %, hors étape 0). C01 G04 reste ouverte (version corrigée inaccessible), G05/G06 corrigés et G07 conservés. Contrats et 38 décisions inchangés. Les choix proposés sont capture/couche, align_corners=False, interpolation masquée et bord, tolérances/traitement erreurs, stratégie de sérialisation et float32, tous soumis à preuves et validation avant usage. Aucun nouveau champ ni fichier obligatoire. Les références sont reprises du travail précédent sans nouvelle recherche, compatibilité effective non vérifiée. Aucun test technique, entraînement, installation, acquisition, exécution de code applicatif, inférence ni mesure. Git réel et accords individuels non inspectés. STATUS actualisé avec historique. G10 non commencé.

### Prompt suivant — à envoyer après validation définitive de G09

> Je valide définitivement `docs/guides/G09_gradcam_explicabilite.md` V1.0 sur le plan documentaire. Fournis sa version finale validée et prépare uniquement S6.12 — G10 : Inférence, export et artefacts (`docs/guides/G10_inference_export_artefacts.md`). Consulte les 38 décisions, étapes 01–05, index V1.1, contrats Data/IA V1.1, G01–G09, revue G04–G06 et STATUS.md. Approfondis construction du moteur, chargement local strict et sécurisé du state_dict sans téléchargement, provenance et commits entraînement/export, vérification des six fichiers obligatoires et checksums, cohérence cross-file, `DecodedImage`, `DecodeContext`, `PreparedImage`, profils Data/Web et recette partagée, logits et scores brut/calibré, erreurs, `PredictionResult`, réutilisation de GradCAMResult et Geometry G09, contrôle de parité de logits, immutabilité, concurrence, mémoire, latence à mesurer, export du meilleur checkpoint choisi sur val, promotion limited_demo/complete_mvp et plans A/B/C, fragments PyTorch, exemples fictifs, exercices et tests futurs. Respecte les signatures et schémas IA V1.1 sans créer de fichier obligatoire supplémentaire ; ne fige pas les choix dépendant des audits, n'introduis pas de contrat API prématuré. Respecte les 20 rubriques, évite répétitions, conserve 0 DH/100 Go. Fournis Markdown complet, ressources officielles vérifiées, critères, limites, STATUS complet avec historique et prompt suivant pour contrat API S6.13. Vérifie C01 seulement si copie corrigée accessible. Contrats et DECISIONS.md inchangés. Attends ma validation de G10 avant contrat API. Aucune installation, acquisition, implémentation, exécution technique, entraînement ou mesure.


### Journal de validation finale — 28 novembre 2026

Validation définitive explicite de G09 V1.0 par la porteuse. Contenu pédagogique inchangé ; choix de couche, tolérances et preuves opérationnelles restent conditionnels. Aucune exécution technique. G10 autorisé en préparation documentaire uniquement.

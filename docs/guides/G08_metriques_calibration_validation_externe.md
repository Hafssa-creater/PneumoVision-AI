# G08 — Métriques, calibration et validation externe | PneumoVision AI

**Version : V1.0 — finale validée explicitement sur le plan documentaire** · S6.10 · 28 novembre 2026  
**Chemin :** `docs/guides/G08_metriques_calibration_validation_externe.md`  
**Pilote :** M2 ; M1 contrôle données, indépendance et autorisations ; M3 contrôle intégration, communicabilité et présentation honnête des résultats. L'évaluateur habilité est distinct du compte d'entraînement, même si une personne cumule des rôles avec séparation effective des accès.  
**Référentiel :** 01–05 V1.1, index 06 V1.1 §§2–5, Data V1.1 §§5–9, IA V1.1 §§3–4, 6–8, 10.2/10.4/10.5, 12–14, G01–G07 et revue G04–G06. 38 décisions D01–D10, A02-01–07, P3-1–6, T04-01–08, S05-01–07 inchangées. C01 approuvée, application locale annoncée mais copie corrigée non accessible ; G05/G06 corrigés conservés. G07 validé avec précision §4.6 sur scheduler et pas sauté par GradScaler.  
**Statut :** préparation exclusivement. [E/P0] indispensable ; [C] conditionnel au plan ou à l'admissibilité mathématique ; [A/P1] approfondissement facultatif ; [P2] hors MVP. Tout chiffre d'exercice est fictif, sans résultat médical ni preuve d'exécution. Les exemples de code sont des fragments de lecture, pas des fichiers applicatifs. Aucune installation, acquisition, import de bibliothèque, inférence, entraînement ou test technique. Aucun seuil de performance, mapping, température, seuil d'abstention ou plan opérationnel ratifié.

## 1. Objectifs et acquis mesurables

[E] Savoir transformer les prédictions d'un modèle gelé en matrice de confusion ordonnée, déduire chaque métrique et son dénominateur, identifier les cas indéfinis, choisir des comparaisons honnêtes et produire un futur rapport compatible avec le contrat. Savoir distinguer discrimination, calibration, généralisation, indépendance et utilité clinique (non démontrée ici). [C] Savoir expliquer ROC-AUC OvR, PR, différences par source, et les limites d'une classe absente. [A] Comprendre IC par bootstrap de groupes, diagrammes de fiabilité, ECE, Brier, température et abstention. Preuves futures : résoudre les exercices §10, expliquer le protocole sans fuite et construire un rapport fictif conforme avant toute évaluation réelle. Aucun acquis pratique attesté aujourd'hui.

## 2. Prérequis et dépendances

G04 fournit partitions, groupes et attestation ; G05 logits/CE ; G06 DenseNet ; G07 entraînement, choix du checkpoint et comparaison E1–E4. Ne pas répéter la convolution ni les formules AdamW. G01–G03 établissent photométrie, qualité, droits et harmonisation. Le contrat IA fixe le schéma de livraison ; G08 spécifie les conventions mathématiques proposées et les preuves, non une variante de schéma. G09 traitera Grad-CAM, G10 assemblera la release, G15 communiquera les mesures réellement autorisées. G07 peut sélectionner sur CE non pondérée de validation (candidat) ou macro-F1 défini selon protocole approuvé ; ne pas modifier rétrospectivement le critère. Prérequis : fractions, somme, logarithme, exponentielle, tri, moyenne et notion de groupe patient. En réalisation, gates préparation 10/11, J1 et droits effectifs avant manipulation.

## 3. Concepts théoriques progressifs

### 3.1 [E] Qu'évalue-t-on ?

Une image admissible reçoit un seul label radiologique de référence si la tâche exclusive est validée. Le modèle produit des logits puis des scores ordonnés ; l'argmax donne une prédiction. La référence est une annotation auditée, pas une vérité clinique universelle. Une erreur de label et une erreur de modèle ne sont pas synonymes. Un score élevé ne prouve pas une maladie ; aucune utilisation pour triage, diagnostic ou traitement. Les catégories restent provisoires ; les exemples A/B/C sont abstraits et ne constituent pas le mapping numérique médical. Les cas incertains/conflictuels/non comparables ne deviennent jamais une classe négative par défaut.

### 3.2 [E] Quatre questions différentes

| Question | Outil | Ce que l'outil ne garantit pas |
|---|---|---|
| Les classes sont-elles correctement attribuées ? | confusion, accuracy, F1, rappels, spécificités | fiabilité des scores |
| Les scores ordonnent-ils les positifs avant les négatifs ? | ROC-AUC, PR/AP par classe | bon seuil, calibration |
| Les scores correspondent-ils aux fréquences observées ? | fiabilité, ECE, Brier, NLL | validité clinique, transport vers autre source |
| Le résultat se maintient-il sur une source indépendante ? | test externe gelé, IC et analyse de source | généralisation universelle |

### 3.3 [E] Matrice de confusion multiclasse

Convention normative IA §10.4 : ligne = vraie classe, colonne = classe prédite, ordre `class_order` constant. Diagonale = bonnes prédictions. Une matrice 3×3 contient neuf effectifs, non neuf probabilités. La normalisation par ligne répond à « parmi les vrais A, que prédit-on ? » ; celle par colonne à « parmi les prédits A, quels vrais labels ? ». Une ligne vide reste non définie pour la normalisation, pas une ligne de taux zéro présentée comme mesure. Conserver la matrice brute dans metrics.json. L'abstention n'ajoute pas une quatrième classe à cette matrice : évaluation argmax sur tous les cas admissibles avant abstention, mesures sélectives à part.

### 3.4 [E] One-vs-Rest (OvR) et moyennes

Pour une classe c, tous les autres labels confirmés forment le négatif de c. Ce négatif n'est pas synonyme d'absence d'anomalie. Un faux positif pour A est une image vraie B/C classée A ; un faux négatif A est un vrai A classé ailleurs. Sensibilité = rappel de la classe c. Spécificité = proportion des vrais non-c correctement reconnus comme non-c. Macro donne même poids à chaque classe, weighted pondère par support vrai, micro agrège les comptes. Une accuracy élevée peut masquer une classe rare mal reconnue ; toujours montrer supports et confusion.

### 3.5 [C] ROC et Precision-Recall

La ROC balaye un seuil sur le score d'une classe, en séparant c vs reste. Elle compare TPR et FPR ; la PR compare précision et rappel. Ces décisions binaires à seuil variable ne remplacent pas l'argmax multiclasse et peuvent donner plusieurs classes positives ou aucune. AUC mesure le classement, pas une accuracy. AP dépend fortement de la prévalence et la PR est informative pour une classe rare. Ne pas comparer des AP de populations différentes sans supports/prévalences. Les courbes et points de seuil ne servent pas à choisir sur test. Préspécifier méthode et population ; ROC/AUC calculables uniquement avec positifs et négatifs. AP et courbes PR facultatives si faisables, convention stricte de comparaison §4.4.

### 3.6 [E] Validation interne, test interne, test externe

| Partition | Fonction | Autorité |
|---|---|---|
| train | poids, statistiques apprises, échantillonnage | M2 habilité |
| val | checkpoint, hyperparamètres, calibration/seuil P1, choix pré-gel | M2 habilité |
| test_internal | estimation finale sur développement, groupes réservés | évaluateur habilité après gel |
| test_external | estimation finale sur source indépendante admissible | évaluateur habilité après gel |

Validation interne au sens large inclut des méthodes internes de sélection et d'évaluation ; ne jamais appeler val un test indépendant. Test interne partage le contexte de développement mais pas les groupes réservés. Externe = provenance indépendante vérifiée, mêmes définitions cibles et critères préspécifiés, jamais un nouveau dossier pris au hasard. Source externe complète hors développement (y compris train officiel VinDr). M2 ne lit que vues train/val attestées : pas de manifestes globaux, originaux, hashes, effectifs ni logs réservés. Les chemins et hashes train/val autorisés restent utilisables uniquement dans le domaine habilité. Le test n'est pas une boucle de correction : cycle final unique selon protocole gelé pour tous les modèles requis ; résultats agrégés après gel, pas de seconde sélection.

### 3.7 [E] Domain Shift et biais

Un changement de source peut modifier P(X) (appareils, projection, traitement), P(Y) (prévalence), ou P(Y|X) (contexte ou convention d'annotation). Ces catégories sont des hypothèses d'analyse, pas des mécanismes identifiés par un seul score. Contrôler harmonisation et cooccurrences G03 ; même recette partagée selon IA §6, limites Data/Web distinctes, parité sur entrées communes. Rapporter par source, classe, projection AP/PA et sous-groupes autorisés si effectifs et confidentialité suffisants ; ne pas inventer âge/sexe/ethnie. Écart de performance = signal, non preuve de causalité ou d'équité. Les sources à classes très différentes peuvent créer un raccourci d'identification du site. Pas de tuning sur externe, même non supervisé. Une source nommée différemment n'est pas indépendante automatiquement (NIH/RSNA). L'incertitude de groupement interdit d'affirmer indépendance patient ; voir Data §8.1.1, exploration distincte seulement si approuvée, ne remplace pas un test externe admissible.

### 3.8 [A/P1] Calibration et abstention

Un modèle peut avoir la même accuracy avec des confiances très différentes. Calibration top-label : parmi les prédictions annoncées à confiance proche de 0,8, quelle proportion est correcte ? Calibration par classe : parmi les scores de c proches de 0,8, quelle proportion appartient réellement à c ? Ce sont deux notions différentes. ECE top-label agrège les écarts par bins ; Brier évalue les vecteurs probabilistes, pas uniquement la calibration. Temperature Scaling ajuste un scalaire positif sur logits val d'un checkpoint fixe ; ne change pas l'argmax en arithmétique exacte avec même départage, mais peut modifier les rangs OvR entre images en multiclasse. Abstention : seuil de confiance choisi sur val seulement, couverture et risque sélectif séparés. Ne pas présenter abstention comme sécurité clinique ni confiance comme probabilité de maladie.

## 4. Mathématiques utiles — démonstrations et conventions candidates

### 4.1 [E] Comptes et identités

Pour C matrice K×K, N=ΣᵢΣⱼ Cᵢⱼ, support n_c=Σⱼ C_cj, prédits m_c=Σᵢ C_ic. TP_c=C_cc, FN_c=n_c−TP_c, FP_c=m_c−TP_c, TN_c=N−TP_c−FN_c−FP_c. Preuve : les quatre ensembles (vrai c/non-c × prédit c/non-c) forment une partition de N. Chaque erreur hors diagonale est un FP pour la classe prédite et un FN pour la classe vraie.

Accuracy=Σ_c TP_c/N ; précision=TP/(TP+FP) ; rappel=sensibilité=TP/(TP+FN) ; spécificité=TN/(TN+FP) ; FPR=FP/(FP+TN)=1−spécificité ; FNR=FN/(FN+TP)=1−rappel. Ces identités requièrent dénominateur non nul. F1=2PR/(P+R) quand défini ; forme par comptes 2TP/(2TP+FP+FN) évite le 0/0 de P+R lorsque TP=0 mais erreurs existent. F1=0 dans ce dernier cas est mathématiquement valide, pas une imputation de précision/rappel. Si 2TP+FP+FN=0, F1 indéfini. TN n'entre pas dans F1. FPR n'est pas 1−précision (celui-ci vaut FP/(TP+FP)).

### 4.2 [E] Exemple fil rouge fictif, N=100

| Vrai / prédit | A | B | C | Support |
|---|---:|---:|---:|---:|
| A | 45 | 10 | 5 | 60 |
| B | 6 | 20 | 4 | 30 |
| C | 2 | 3 | 5 | 10 |
| Total | 53 | 33 | 14 | 100 |

| Classe | TP | FP | FN | TN | Précision | Rappel | Spécificité | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 45 | 8 | 15 | 32 | 45/53=.8491 | .7500 | .8000 | 90/113=.7965 |
| B | 20 | 13 | 10 | 57 | 20/33=.6061 | .6667 | .8143 | 40/63=.6349 |
| C | 5 | 9 | 5 | 81 | 5/14=.3571 | .5000 | .9000 | 10/24=.4167 |

Accuracy=.70. FPR de C=.10 ; FNR de C=.50. Le modèle fictif a donc 90 % de spécificité pour C mais manque la moitié des vrais C. Macro-F1=(90/113+40/63+10/24)/3≈.6160 ; weighted-F1=.6×90/113+.3×40/63+.1×10/24≈.7100. Macro-rappel=(.75+2/3+.5)/3≈.6389. Les valeurs affichées sont arrondies seulement pour lecture ; calculer sur valeurs exactes.

### 4.3 [E] Macro, micro, weighted et métriques indéfinies

Pour une métrique M_c : macro=(1/K)Σ M_c ; weighted=Σ n_c M_c/N ; micro-précision=ΣTP/(ΣTP+ΣFP), micro-rappel analogue ; micro-F1=2ΣTP/(2ΣTP+ΣFP+ΣFN). Pour classification exclusive complète sans abstention : ΣFP=ΣFN=N−ΣTP, donc micro-P=micro-R=micro-F1=accuracy. Ne pas utiliser cette identité pour multilabel ou sous-ensemble sélectif mélangé. Weighted-F1 n'est pas F1 des précision/rappel weighted.

Convention G08 proposée à validation puis gel : ordre global K maintenu, chaque rapport calcule les ratios seulement si dénominateur non nul ; macro contractuelle stricte sur toutes les K classes, `null` si au moins une composante indéfinie ; AUC macro `null` si une classe n'a pas à la fois positifs et négatifs. Pour weighted (annexe), les classes à support zéro ne contribuent pas ; si un support positif a une valeur indéfinie, weighted=null. Une macro sur classes définies seulement peut être exploratoire, nommée distinctement, avec liste des classes et dénominateur, jamais substituée à macro_f1/roc_auc_ovr_macro. L'absence de vrais c n'empêche pas forcément F1=0 si FP>0, mais rappel et AUC restent indéfinis. Même si macro-F1 est mathématiquement défini, couverture scientifique des K classes doit être revue séparément. Si une classe est absente du train, arrêter et revoir tâche/admissibilité ; val/test absents : ne pas compléter artificiellement ni changer la population après résultats. Un split vide n'est pas `measured`.

### 4.4 [C] ROC, PR, AUC et AP : calcul sur scores

Pour seuil t et score s_i,c, prédire positif si s_i,c≥t. Balayer groupes d'ex æquo ensemble. ROC : (FPR(t),TPR(t)) ; PR : (R(t),P(t)). AUC trapézoïdale = Σ (FPR_j−FPR_{j−1})(TPR_j+TPR_{j−1})/2, points ordonnés du seuil haut au bas. Équivalence de rangs : AUC = [Σ_{i positif,j négatif}(1[s_i>s_j]+.5·1[s_i=s_j])]/(n_+ n_-). Cela explique 0,5 pour scores constants, 1 pour séparation parfaite et 0 pour ordre inverse. Pas de score AUC à partir de l'argmax/confusion seule. Exemple positif scores .9,.4 ; négatif .8,.2 : trois paires gagnées sur quatre, AUC=.75. Seuils .9,.8,.4,.2 donnent ROC (0,.5),(.5,.5),(.5,1),(1,1), précédés de (0,0). PR : (.5,1),(.5,.5),(1,2/3),(1,.5). AP=Σ (R_j−R_{j−1})P_j=.5×1+.5×2/3=5/6≈.8333. AP n'est pas l'aire trapézoïdale PR. En absence de positifs ou négatifs, ne pas publier AP comme comparaison informative ; convention G08 stricte null motivée. ROC-AUC OvR multiclasses : binariser chaque cible en 1[y=c], scores p[:,c], calculer K AUC et moyenne stricte ; class_order : ordre des colonnes exact. AUC micro/weighted facultatives, étiquetées ; AUC macro ne nécessite pas de moyenne des courbes interpolées. Comparer même méthode de scoring et population. Les scores probabilistes multiclasse après température peuvent changer les rangs OvR ; recalculer AUC si méthode différente, sans sélectionner sur test.

### 4.5 [A] Incertitude : IC par bootstrap patient/groupe

Une estimation ponctuelle ne décrit pas la variabilité d'échantillonnage. Si les patients étaient indépendants et une observation chacun, SE naïve accuracy≈sqrt(p(1−p)/N) ; avec plusieurs images par patient, ce calcul image-iid peut être trop optimiste. Le bootstrap par patient tire G groupes avec remise parmi G groupes admissibles, reprend toutes leurs images et recalcule la métrique. Si un groupe est tiré deux fois, toutes ses images comptent deux fois ; ne pas dédupliquer. Utiliser les composantes de fuite si elles regroupent plusieurs patients et constituent l'unité indépendante, annoncer unité et nombre de groupes. Estimand par image conservé : les groupes plus grands ont plus de poids en images ; un estimand patient-level exigerait une règle d'agrégation distincte préspécifiée, non imposée ici. Pour analyses par source, définir plan stratifié si approprié sans briser les groupes intersources. Pour différence de deux modèles évalués sur les mêmes cas, mêmes tirages groupés et différence par réplication (bootstrap apparié). Ne pas tirer des images indépendamment ni réentraîner le modèle à chaque réplique. IC percentile candidat [quantile α/2, quantile 1−α/2] ; 95 % et 1000–2000 réplications sont des exemples méthodologiques à approuver selon précision/coût, pas des seuils de performance. Rapporter seed, méthode de quantile, G, nombre demandé/valide/indéfini, limites et règle de suppression préspécifiée ; si trop peu de groupes, indépendance non attestée ou répliques dégénérées, ne pas fournir d'IC trompeur. Ne pas masquer les réplications indéfinies ; une règle excluant celles-ci modifie l'interprétation et nécessite justification. IC conditionnel au modèle et à l'échantillonnage, pas preuve de généralisation à de nouveaux hôpitaux ni probabilité que le paramètre fixe soit dans un intervalle particulier. Aucun IC patient si les groupes ne sont pas connus de façon fiable. M1/évaluateur manipule les IDs privés dans zone autorisée ; aucun ajout au triplet Dataset ou JSON public.

### 4.6 [A/P1] Calibration top-label, ECE, Brier

Pour p_i=softmax(z_i), confiance q_i=max_c p_ic, exactitude a_i=1[argmax p_i=y_i]. Partition de [0,1] en M bins préspécifiés, par exemple intervalles fermés à gauche et ouverts à droite, dernier fermé à droite. Pour B_m non vide, acc_m=Σa_i/|B_m|, conf_m=Σq_i/|B_m|. ECE=Σ |B_m|/N·|acc_m−conf_m|. Bins vides omis du calcul, signalés sur diagramme, jamais point 0 artificiel. ECE dépend de M et stratégie de bins ; ne pas comparer des ECE de conventions différentes. Reliability Diagram : abscisse conf moyenne, ordonnée accuracy empirique, diagonale idéale ; histogramme des effectifs. Une calibration top-label n'établit pas calibration par classe. Exemple deux bins de 2 images, confiances [.6,.7] correctes [1,0], [.8,.9] correctes [1,1] : acc=.5,1 ; conf=.65,.85 ; ECE=.5×.15+.5×.15=.15. Ne pas interpréter ces chiffres comme mesures réelles.

Brier multiclasse proposé non divisé par 2 ni par K : BS=(1/N)Σ_iΣ_c(p_ic−1[y_i=c])², plage [0,2] pour probabilités valides. Preuve : somme carrés p ≤1, et BS par exemple=Σp²+1−2p_y≤2. Exemple p=(.7,.2,.1), y=A : .09+.04+.01=.14 ; p=(.2,.5,.3), y=C : .04+.25+.49=.78 ; moyenne .46. Brier binaire classique utilise un seul score (le multiclasses K=2 non divisé vaut deux fois le binaire). Vérifier `scale_by_half`/support multiclasses de scikit-learn réellement installé ; calcul direct par somme est transparent. NLL=−Σ log p_i,y/N : utiliser CE stable en logits (non pondérée pour calibration), éviter log(0) et arrondis ; protocole explicite. NLL et Brier incluent discrimination, incertitude et calibration ; diminution de l'un ne garantit pas amélioration de toutes les autres mesures.

### 4.7 [A/P1] Temperature Scaling : dérivation

p_ic(T)=exp(z_ic/T)/Σ_j exp(z_ij/T), T>0. Optimiser sur val uniquement, poids/buffers du réseau gelés, logits collectés en eval. Poser u=log T, T=exp(u) pour garantir positivité ; NLL(u)=1/N Σ_i[logsumexp(z_i exp(−u))−z_i,y exp(−u)]. Dérivée par rapport à u : (1/N)Σ_i (z_i,y−Σ_c p_ic z_ic)/T. Ne pas propager au réseau, optimiser seulement u avec méthode et bornes/finitude documentées. T=1 brut ; T>1 adoucit, T<1 accentue. Exemple z=(2,1,0) : T=1 → (.6652,.2447,.0900) ; T=2 → (.5065,.3072,.1863) ; même argmax. Pour y=A, NLL passe ≈.4076 à .6803 dans cet exemple ; pour y=C, ≈2.4076 à 1.6803. Le fit doit considérer tous les cas val, non un exemple. Sélection du checkpoint avant calibration ; utiliser sous-vue val groupée distincte pour calibration si faisable et préspécifiée, jamais test. Si même val sert aux deux, mentionner réutilisation et optimisme ; scores val ajustés ne sont pas indépendants. Ne pas activer P1 si fit instable ou preuves insuffisantes ; décision avant gel final. Une seule calibration par bundle ; autre T nécessite version. Aucune température par source improvisée au runtime.

### 4.8 [A/P1] Abstention et couverture

Avec méthode déclarée et seuil τ préspécifié sur val, accepter q_i≥τ (convention normative IA §10.2 : abstention si max<seuil). Coverage=N_accept/N ; selective accuracy=Σ_correct_accept/N_accept ; selective risk=1−selective accuracy. Si aucun accepté, coverage=0 pour N>0 et risque/accuracy sélectifs=null. Exemple q=(.95,.8,.65,.6), exactitude=(1,0,1,0), τ fictif .75 : couverture=.5, risque=.5 ; τ=.9 : couverture=.25, risque=0 sur un seul exemple. Un risque nul sur petit sous-ensemble n'est pas preuve de sécurité. Ne pas optimiser τ sur test. Choisir avant gel une règle de compromis sur val et justifier limitations ; aucun seuil opérationnel ici. Rapporter coverage par source/classe si autorisé ; risque sélectif supplémentaire en rapport séparé, ne pas modifier la confusion argmax ni les champs de metrics.json.

## 5. Dimensions, types et mémoire des résultats

| Élément | Shape | Type / règle |
|---|---|---|
| image batch | [B,3,224,224] | float32 NCHW, Data V1.1 |
| cible batch | [B] | int64, 0≤y<K |
| logits | [B,K] | flottant fini, conversion float32 pour calcul de scores selon protocole |
| scores | [B,K] | float32 frontière IA, somme ligne≈1 ; tolérance à vérifier |
| argmax | [B] | entier, départage contractuel : plus petit indice en cas d’égalité exacte, avant arrondi |
| cible concaténée | [N] | int64 |
| scores concaténés | [N,K] | colonnes ordre contractuel |
| indicateur OvR c | [N] | bool/int |
| matrice confusion | [K,K] | comptes int64, labels fixes |
| supports | [K] | int64 |
| indices groupes | [N] privé | identifiants/groupes vérifiés, pas métadonnées Dataset additionnelles |

Exemple B=16,K=3 : 48 scores float32=192 octets ; images 9,1875 Mio (G04/G07). N=10 000,K=3 : scores 120 000 octets ; logits même volume ; y et prédictions 80 000 chacun ; confusion 72 octets ; hors overhead, IDs, copies, décodage, activations. Collecter uniquement sorties nécessaires, pas d'images ni activations en mémoire pour métriques. AUC nécessite rangs sur population entière ; moyenne des AUC par batch n'est pas AUC globale. ROC/PR tri O(N log N) par classe ; confusion incrémentale O(K²) mémoire possible, ECE bins et Brier sommes ; pas besoin de garder courbes complètes en RAM GPU. IC répéter sur scores stockés dans espace autorisé, CPU, pas sur pixels.

## 6. Technologies et versions — état documentaire

Python 3.12 référence ; PyTorch/torchvision 2.14.x/0.29.x candidats historiques et secours 2.13.x/0.28.x selon 04 et vérification étape 10 ; pas de changement de lock. NumPy pour tableaux, scikit-learn pour confusion/ROC/PR, pytest futur. Bootstrap de groupes peut être expliqué avec NumPy, SciPy documentation méthodologique seulement (pas nouvelle dépendance obligatoire). Matplotlib si déjà autorisé pour figures ; aucun service MLflow/DVC imposé. Les pages stable consultées correspondent parfois à scikit-learn 1.9.1/PyTorch 2.15, ne prouvent pas la disponibilité dans notre lock. Contrôler signatures `labels`, `zero_division`, `scale_by_half`, `multi_class` sur version réelle ; refuser fallback silencieux de convention.

| Décision candidate à ratifier avant gel | Justification |
|---|---|
| Macro stricte et null explicite | comparabilité, absence de substitution |
| CE val non pondérée pour sélection (G07 candidat) | comparabilité des expériences, métrique distincte de CE train pondérée |
| ROC-AUC OvR sur scores déclarés | classement par classe si positif/négatif |
| ECE top-label bins fixes ou quantiles préspécifiés | sensibilité aux bins, comparaison brute/calibrée identique |
| Brier somme multiclasse non divisée | transparence et reproductibilité |
| IC percentile par groupe si admissible | corrélation intra-patient, budget |
| Température et seuil optionnels | activation uniquement avec preuve val et protocole |

Aucun seuil de performance clinique ou scientifique inventé ; critères d'évaluation et exigences de couverture à ratifier avant gel, en lien avec encadrant et équipe.

## 7. Entrées, sorties et contrats

### 7.1 Entrées et autorisations

M2 reçoit vues train/val attestées conformes à Data §8.2.1, recette approuvée, class_order et mapping_version, checkpoint sélectionné sur val, config et versions, protocole préspécifié. Évaluateur habilité reçoit seulement après gel des modèles/règles l'autorisation d'accès aux tests ; vérifie release globale, intégrité, ACL, indépendance, mapping, provenance et protocole. Ne pas communiquer au compte entraînement les IDs/groupes/chemins/hashes/effectifs réservés. Le contrôle M2 sur la vue ne prétend pas être audit global. `metadata` reste exactement image_id, source, dataset_release_id, mapping_version, split_version, preprocess_version, split. Les groupes nécessaires aux IC sont joints en zone évaluateur via table autorisée, non ajoutés au triplet. Entrées non conformes → arrêt/audit, pas de suppression de cas en fonction des prédictions.

### 7.2 Sortie normative metrics.json (IA §10.4)

Le bundle immuable contient exactement model.pth, model_config.json, preprocess.json, metrics.json, provenance.json, checksums.sha256. G08 produit les agrégats autorisés et leurs preuves ; G10 exporte, ne réécrit pas une release publiée. Ne pas créer de septième fichier. `artifact_schema_version`, `model_version`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `class_order`, `evaluation_protocol_ref`, `evaluation_protocol_sha256` (nullable, seulement protocole autorisé), `entries`, `calibration`, `abstention`, `limitations` : champs du contrat, pas de synonymes. Chaque entrée unique par (split,scope,source,scoring.method), `scope=aggregate` implique source=null ; `scope=source` source autorisée. Entrée agrégée val/test_internal/test_external pour méthode déployée obligatoire même non mesurée. Train facultatif. Source-level et détails seulement si communicables. `scoring` brut {method:softmax,temperature:null,calibration_ref:null} ; calibré {method:temperature_softmax,temperature:T,calibration_ref:référence réelle val}. Méthodes liées à ScoringConfig, CalibrationReport et SelectionTrace, pas déduites d'un affichage. `metric_input` de sélection explicite : logits pour CE, argmax pour F1, scores pour probabiliste ; sélection brute avant calibration. CE privée de sélection ne devient pas nouveau champ metrics.json.

`MetricEntry`: split, scope, source, scoring, status, evaluated_at, n_examples, n_patients, confusion_matrix, accuracy, macro_f1, roc_auc_ovr_macro, per_class, latency, reason. `PerClassMetric`: class_label, support, precision, recall, specificity, f1, roc_auc_ovr. Dates UTC réelles, nombres finis, fractions [0,1], pas de NaN/Infinity ; `null` et raison explicite si indéfini. measured implique n_examples>0, matrice K×K de somme N, per_class K ordonnés, supports sommes lignes, date réelle ; n_patients nullable si non attesté/autorisé ; latency null si non mesurée (G10/G13). Non measured : date, effectifs, matrice, métriques, per_class et latency tous null, reason obligatoire. `not_evaluated` = pas encore évalué ; `deferred` = report documenté ; `not_applicable` = non applicable selon protocole ; `withheld` = non communicable ; `invalidated` = invalide. A/B externe non évalué avant cycle final ; C externe toujours deferred y compris rapports P1. Ne pas transformer withheld en not_evaluated pour masquer la situation.

`CalibrationReport` nullable si aucune calibration ; sinon method, calibration_ref, fit_split=val, temperature, protocol_ref, evaluations. Chaque `CalibrationEvaluation`: split, scope, source, scoring, status, ece, brier, reason ; clé et statut communicable cohérents avec MetricEntry, measured seulement si liée measured. Si service calibré, val brut+calibré mesurés pour promotion, comparaison brute/calibrée sur mêmes cas/logits ; pour complet, même exigence sur tests obligatoires, cycle final gelé. Si calibration non définie, ne pas inventer T. `AbstentionReport`: scoring, threshold, abstention_ref, fit_split=val, evaluations avec split,scope,source,status,coverage,reason ; référence et seuil égaux au service ; clé liée à MetricEntry. Non measured => mesures null et reason. Val couverture obligatoire si activée ; tests obligatoires pour complet. Calibration/abstention non activées => null. Les IC, FPR/FNR, micro/weighted, PR/AP, diagrammes et risque sélectif supplémentaires restent dans rapports autorisés et protocole (ex. reports/results_summary.md lors de G15), pas de nouveaux champs sans avenant. L'évaluateur conserve détails privés hors bundle et ne publie pas d'IDs.

### 7.3 Exemple fictif de structure complète non évaluée

Exemple de plan C fictif (aucun modèle ni preuve, non promouvable). La version de schéma `1.1` reprend exactement l’exemple §11.3 du contrat IA. Toutes références `toy` sont pédagogiques. Trois classes abstraites.

```json
{
  "artifact_schema_version": "1.1",
  "model_version": "toy-model",
  "dataset_release_id": "toy-data",
  "mapping_version": "toy-mapping",
  "split_version": "toy-split",
  "preprocess_version": "toy-preprocess",
  "class_order": ["A", "B", "C"],
  "evaluation_protocol_ref": "toy-protocol",
  "evaluation_protocol_sha256": null,
  "entries": [
    {"split":"val","scope":"aggregate","source":null,"scoring":{"method":"softmax","temperature":null,"calibration_ref":null},"status":"not_evaluated","evaluated_at":null,"n_examples":null,"n_patients":null,"confusion_matrix":null,"accuracy":null,"macro_f1":null,"roc_auc_ovr_macro":null,"per_class":null,"latency":null,"reason":"Exemple fictif sans évaluation."},
    {"split":"test_internal","scope":"aggregate","source":null,"scoring":{"method":"softmax","temperature":null,"calibration_ref":null},"status":"not_evaluated","evaluated_at":null,"n_examples":null,"n_patients":null,"confusion_matrix":null,"accuracy":null,"macro_f1":null,"roc_auc_ovr_macro":null,"per_class":null,"latency":null,"reason":"Test fictif non réalisé."},
    {"split":"test_external","scope":"aggregate","source":null,"scoring":{"method":"softmax","temperature":null,"calibration_ref":null},"status":"deferred","evaluated_at":null,"n_examples":null,"n_patients":null,"confusion_matrix":null,"accuracy":null,"macro_f1":null,"roc_auc_ovr_macro":null,"per_class":null,"latency":null,"reason":"Plan C fictif, externe différé."}
  ],
  "calibration": null,
  "abstention": null,
  "limitations": ["Exemple pédagogique uniquement, aucun résultat mesuré."]
}
```

Une future entrée measured suivra le schéma identique avec valeurs réelles vérifiées ; l'exemple de confusion §4.2 donne les calculs attendus sur papier mais n'est pas inséré comme mesure. Ne pas utiliser une date fictive pour simuler une évaluation. Exemple conditionnel de reporting : classe C absente et aucun prédit C => support=0, precision/recall/f1/auc=null, specificity=1 si N>0 ; reason précise classe absente et dénominateurs ; macro_f1 et AUC macro null. Accuracy reste définie. La preuve de couverture des classes reste à examiner.

## 8. Chemins exacts et responsabilités

| Chemin canonique existant dans la structure prévue | Action future / responsable |
|---|---|
| `configs/evaluation.yaml` | protocole gelé, méthodes, populations et critères ; M2/M1 |
| `src/pneumovision/evaluation/metrics.py` | fonctions métriques pures ; M2 |
| `src/pneumovision/evaluation/evaluate.py` | évaluation hors ligne et contrôle ; M2/évaluateur |
| `scripts/evaluate_model.py` | orchestration fine, autorisation séparée ; évaluateur |
| `tests/models/test_metrics.py` | fixtures et règles de calcul ; M2 |
| `tests/integration/test_pipeline.py` | isolation et conformité inter-composants ; M1/M2/M3 |
| `artifacts/runs/<run_id>/` | preuves autorisées du run et sélection val ; M2 |
| `artifacts/releases/<model_version>/metrics.json` | agrégats immuables, export G10 ; M2 |
| `docs/dataset_card.md`, `docs/model_card.md`, `reports/results_summary.md` | limites et résultats autorisés, G15 ; équipe |
| `docs/contracts/data_schema.md`, `docs/contracts/model_contract.md` | normatifs, inchangés |

Aucun chemin applicatif créé ici, aucun nouveau fichier obligatoire. Données et preuves réservées sous domaine privé autorisé, selon Data §8.2, pas dans repo public. M3 n'accède pas aux données de recherche ; consomme uniquement release vérifiée et agrégats autorisés.

## 9. Procédure future et lecture progressive du code (non exécuté)

### 9.1 Préspécifier le protocole

Avant accès réservé, M1/M2 et évaluateur fixent release, admissibilité, classes et ordre, groupes, populations communes, modèles E1–E4 requis, checkpoint et critère val, règle de départage, méthode de scoring, conventions de null/macro/AUC, niveau d'agrégation, méthodes d'IC et sous-groupes, calibration/abstention éventuelles, droit de communication, critères de succès scientifiques et limites. Documenter date, version, références/hashes autorisés et signatures. M3 vérifie contraintes d'affichage. Ne pas choisir sur test les métriques à mettre en avant. G07 choisit le checkpoint, G08 ne relance pas l'entraînement. Sélection val brute, ajustement P1 val seulement après checkpoint fixé ; geler ensemble modèle, recette, T, seuil, protocole et comparaisons avant accès réservé.

### 9.2 E1–E5 et plans A/B/C

| Expérience | Développement | Évaluation finale |
|---|---|---|
| E1 CNN | RSNA, initialisation aléatoire | population interne commune selon protocole |
| E2 DenseNet Feature Extraction | RSNA, poids nommés vérifiés | idem |
| E3 dernier bloc fine-tuning | RSNA, meilleur E2 val | idem |
| E4 multisource conditionnel | RSNA + complément compatible approuvé | même référence interne et comparaison préspécifiée |
| E5 externe | aucun entraînement | source indépendante réservée, tous modèles requis gelés |

Pour A, comparer mono/multi sur mêmes cas de référence (p. ex. sous-périmètre RSNA commun préspécifié dans interne) et expliciter taille, mélange, étapes d'optimisation et initialisation ; ensemble interne global et résultats par source peuvent être complémentaires. Ne pas attribuer causalement gain à la source si budget ou exposition différents. Tous les modèles nécessaires et critères gelés avant première consultation des tests ; cycle final unique peut inclure plusieurs modèles et méthodes P1 prévus, sans retour pour sélectionner le gagnant. Test externe pas un tuning inter-site. B : E1–E3 + E5, E4 reportée. C : E1–E3 et test interne, E4/E5 différés, aucun score externe. A→B si complément non admissible mais externe possible ; A/B→C seulement si aucune alternative externe admissible à temps, preuves et accord avant gel ; GPU faible seul ne suffit pas (petits lots, réduire train). VinDr préféré entièrement hors développement ; PadChest externe conditionnel, pas simultanément complément et externe ; alternatives étudiées dans 03 sous décision et audits, NIH non indépendant de RSNA. RSNA non admissible => arrêt expérimental, fixtures techniques seulement. Aucun plan choisi ici.

### 9.3 Lire une boucle de collecte (extrait conceptuel)

Les variables `model`, `loader`, `device`, `K`, `expected_n` désignent des objets futurs déjà vérifiés et autorisés. Ce fragment ne constitue pas un programme prêt à lancer.

```python
# Lecture seulement : évaluateur habilité pour les splits réservés.
model.eval()
all_y, all_z = [], []
with torch.inference_mode():
    for images, targets, metadata in loader:
        # Contrôles contractuels préalables : versions, droits, forme, dtype, split.
        assert images.ndim == 4 and images.shape[1:] == (3, 224, 224)
        assert images.dtype == torch.float32 and targets.dtype == torch.int64
        assert targets.shape == (images.shape[0],)
        assert torch.isfinite(images).all() and ((targets >= 0) & (targets < K)).all()
        z = model(images.to(device)).float()
        assert z.shape == (len(targets), K) and torch.isfinite(z).all()
        all_y.append(targets.cpu())
        all_z.append(z.cpu())
# Vérifier liste non vide avant concaténation, sinon arrêter.
y = torch.cat(all_y)
z = torch.cat(all_z)
assert len(y) == expected_n
```

Explication : eval fixe comportement BN/dropout, inference_mode supprime autograd ; aucune loss.backward ni optimizer.step. Ne pas utiliser inference_mode pour Grad-CAM (G09). Loader parcours exhaustif, déterministe, drop_last=False, sans sampler pondéré ; `expected_n` vient du périmètre autorisé. Un même N ne prouve pas absence de doublon/omission : auditer `image_id`, versions et correspondance exactes dans zone privée. Assurer agrégation source alignée sur chaque ligne ; aucune publication des arrays. Toute exception/valeur non finie invalide la collecte jusqu'à audit ; les `assert` illustrent les invariants, en réalisation validation explicite non désactivable.

### 9.4 Scores puis confusion et métriques

```python
# T vient du protocole et du fit val autorisé, jamais d'un test.
p = torch.softmax(z, dim=1)  # brut
# p_cal = torch.softmax(z / T, dim=1)  # seulement si P1 approuvée
pred = p.argmax(dim=1)
labels = list(range(K))
C = confusion_matrix(y.numpy(), pred.numpy(), labels=labels)
```

`dim=1` normalise par image, pas sur le batch. Les scores non arrondis sont utilisés ; vérifier tolérance somme=1, ordre contractuel et départage. `labels` maintient K lignes même si classes absentes. Avant scikit-learn vérifier forme/range/ids, types, et `N>0` ; aucun `argmax` sur cibles déjà int64. Les comptes peuvent être accumulés par lots ; le code illustratif concatène sur CPU pour les rangs.

```python
# Calcul transparent, indépendant des options zero_division de la version.
def ratio(a, b):
    return None if b == 0 else float(a / b)

N = int(C.sum())
per_class = []
for c in range(K):
    tp = int(C[c, c])
    fn = int(C[c, :].sum()) - tp
    fp = int(C[:, c].sum()) - tp
    tn = N - tp - fn - fp
    per_class.append({
        "class_label": class_order[c], "support": tp + fn,
        "precision": ratio(tp, tp + fp), "recall": ratio(tp, tp + fn),
        "specificity": ratio(tn, tn + fp),
        "f1": ratio(2 * tp, 2 * tp + fp + fn),
        "roc_auc_ovr": None  # à calculer seulement si défini
    })
# Macro stricte proposée.
f1s = [r["f1"] for r in per_class]
macro_f1 = None if any(v is None for v in f1s) else sum(f1s) / K
accuracy = ratio(int(C.trace()), N)
```

Ce fragment n'écrit pas metrics.json et n'affecte pas un statut measured. `precision_recall_fscore_support(..., labels=labels, average=None)` permet contrôle croisé sur fixtures ; vérifier `zero_division` version réelle et rétablir null selon dénominateurs, ne pas accepter l'agrégation automatique qui ignore des NaN. F1 par comptes peut être défini même précision indéfinie. Accuracy globale calculée par sommes, pas moyenne des ratios batch.

### 9.5 ROC/PR OvR

```python
for c in range(K):
    binary = (y.numpy() == c).astype(int)
    score = p[:, c].numpy()
    if binary.sum() == 0 or binary.sum() == len(binary):
        continue  # la valeur reste null ; consigner le motif, pas de skip de cas
    auc_c = roc_auc_score(binary, score)
    per_class[c]["roc_auc_ovr"] = float(auc_c)
    fpr, tpr, thresholds_roc = roc_curve(binary, score)
    precision, recall, thresholds_pr = precision_recall_curve(binary, score)
    ap = average_precision_score(binary, score)
    # Courbes/AP autorisées dans rapport séparé, jamais nouveau champ obligatoire.
```

Dans l'API multiclasse `roc_auc_score(y,p,multi_class='ovr',average='macro',labels=labels)` contrôler ordre des colonnes et présence de toutes classes ; exemple explicite binaire par classe évite les ambiguïtés du cas K=2 et permet null. ROC/PR endpoints et ordre des seuils propres à API, ne pas supposer mêmes longueurs que seuils. Les courbes sur test ne déterminent aucun seuil. Pour méthode calibrée répéter sur mêmes logits et mêmes cas selon protocole, sans relecture/choix du modèle.

### 9.6 Calibration et bootstrap : algorithmes de lecture

Température : extraire logits val avec inference_mode, puis créer des tenseurs ordinaires utilisables en autograd pour fit du scalaire (copie/clonage hors inference_mode selon API vérifiée). Poser u initial 0, loss CE(z*exp(-u),y), gradients uniquement pour u, optimiser sur val, vérifier T finie positive et convergence ; comparer à brut sur val selon critères préspécifiés. Stocker référence de calibration, pas des logits privés dans bundle. Ne pas réutiliser optimizer du réseau. Si échec, P1 désactivée avant gel. Pour ECE, calculer q et exactitude, affecter bins, compter, sommer différences pondérées ; pour Brier, construire indicateur [N,K] uniquement pour la métrique (pas cible d'entraînement), sommer erreurs² par ligne. Pour bootstrap, construire table groupe→indices autorisés, tirer G groupes avec remise, concaténer indices (multiplicités conservées), recalculer métrique et noter répliques indéfinies ; même tirage pour modèles appariés. Aucun fichier ni code exécuté.

### 9.7 Produire la preuve et promouvoir

Évaluateur vérifie mesures, supports, méthode, périmètre et communicabilité, signe référence d'évaluation. M2 assemble agrégats selon §7, vérifie cohérence avec config/provenance et sélection ; M3 affiche limites, version et niveau. `limited_demo` exige au moins vrai E1/E2/E3 (E4 seulement A après dépendances), val mesurée communicable, gates communs et recette périmètre démontré ; reports explicites et aucun résultat final inventé. `complete_mvp` A : E1–E4 + test interne et E5 mesurés pour modèles requis ; B : E1–E3 + interne et E5, E4 différée ; C : E1–E3 + interne, E4/E5 différées, externe deferred, repli approuvé. Les statuts non measured ne satisfont pas test obligatoire ; métrique individuelle indéfinie motivée nécessite revue du critère scientifique. Si P1 active, exigences supplémentaires IA §10.4, notamment comparaison brute/calibrée val et tests obligatoires et couverture. Niveau IA ne valide pas à lui seul le MVP logiciel global, droits public/cloud indépendants. Passage limitée→complète par nouvelle release immuable et preuves, pas édition de metrics.json. Si fuite/erreur d'intégrité, suspendre, audit et nouvelle version/nouveau test vierge si nécessaire ; ne pas masquer par repli.

## 10. Exercices numériques corrigés (sur papier)

1. **Confusion.** À partir de §4.2, classe B : TP=20, FN=10, FP=13, TN=57. Sensibilité=20/30=.6667 ; FNR=10/30=.3333 ; FPR=13/70=.1857 ; spécificité=.8143. Vérifier que les quatre comptes font 100.
2. **Erreur d'interprétation.** Pour C, 9 faux positifs sur 14 prédits C : 1−precision=9/14=.6429 ; FPR=9/90=.1. Ces deux taux ont des dénominateurs différents.
3. **Micro.** Dans §4.2, 70 vrais positifs agrégés, 30 FP et 30 FN ; micro-F1=140/200=.7. Macro donne .6160, weighted ≈.7100. La classe rare C compte autant que A dans macro, mais seulement 10 % dans weighted.
4. **Modèle majoritaire.** 90 A, 8 B, 2 C ; prédire A partout : accuracy=.90, F1 A=180/190=.9474, F1 B=C=0 (FN positifs), macro-F1=.3158. Precision B/C indéfinie, pas zéro imputé. L'accuracy seule cache l'échec des deux classes.
5. **Classe absente.** C vraie absente, 0 prédits C, N=20 : rappel, précision, F1, AUC C indéfinis ; spécificité=1. Macro stricte F1 et AUC null. Si deux prédits C, F1=0 et précision=0, rappel/AUC toujours indéfinis, spécificité=.9. Revoir couverture scientifique, pas de changement de split après résultat.
6. **AUC et ex æquo.** Positifs .8,.4, négatifs .8,.1 : .5+1+0+1=2.5 victoires équivalentes, /4=.625. Ne pas départager ex æquo arbitrairement pour AUC.
7. **PR.** Exemple §4.4 : à seuil .8, TP=1, FP=1, FN=1, TN=1 ; précision=.5, recall=.5. À seuil .4 : TP=2, FP=1 ; précision=2/3, recall=1 ; AP=.8333. Le seuil est une illustration, pas une recommandation médicale.
8. **OvR.** AUC A=.9, B=.7, C=null (aucun positif) : moyenne des deux définies=.8 uniquement exploratoire explicitement nommée ; AUC macro contractuelle stricte=null. Ne pas reporter .8 comme macro sur K=3.
9. **Dernier batch.** Deux lots de 16 et 4, 12 et 4 corrects : accuracy=(12+4)/20=.8 ; moyenne des accuracies (.75+1)/2=.875 erronée. Pour AUC, la moyenne des lots est aussi erronée car les paires entre lots manquent.
10. **Bootstrap.** Trois groupes fictifs : P1 deux images correctes, P2 une incorrecte, P3 trois dont deux correctes. Accuracy totale=4/6 ; tirage P1,P1,P2 : 4 correctes/5=.8 ; tirage P2,P3,P3 : 4/7≈.5714. La répétition du groupe est obligatoire. Ce ne sont que deux répliques illustratives, pas un IC.
11. **IC naïf.** p=.8 sur N=100 images indépendantes : SE=.04 ; approximation normale 95 % .8±1.96×.04≈[.7216,.8784]. Si 100 images issues de 20 patients, cette hypothèse ne tient pas nécessairement ; utiliser groupes et rapporter méthode, ou renoncer à IC fiable.
12. **Biais source.** Source X : 90/100 correctes ; Y : 5/10 correctes. Accuracy globale=95/110=.8636 ; moyenne des deux sources=.7 (estimand distinct). Écart .4 ne prouve pas causalité ; examiner supports, classes, prévalence, groupes et incertitude.
13. **ECE.** Quatre confiances .6,.7,.8,.9 et correct [1,0,1,1], deux bins de deux : ECE=.15 comme §4.6. Un seul bin : accuracy=.75, confiance=.75, ECE=0 ; montre sensibilité du binning et compensation des écarts.
14. **Brier.** Deux distributions (.7,.2,.1) vraie A et (.2,.5,.3) vraie C : .14 et .78, moyenne .46. Un modèle uniforme K=3 : BS= (2/3)^2+2(1/3)^2=2/3 ; prédiction certaine erronée BS=2. Pas de division implicite par K.
15. **Température.** Pour z=(2,1,0), T=2, dénominateur exp(1)+exp(.5)+1≈5.367 ; p≈(.5065,.3072,.1863). T positive ne modifie pas l'ordre des logits d'une image. Les scores de classes entre images peuvent se réordonner : comparer AUC à méthode explicitée.
16. **Abstention.** Quatre cas comme §4.8, τ=.99 : coverage=0, accuracy sélective et risque null ; confusion argmax conserve quatre cas. Ne pas présenter zéro erreur comme succès.
17. **Promotion.** Plan B, val et interne mesurés mais externe not_evaluated : pas de complete_mvp B. Démo limitée possible si gates communs et autorisation ; ne pas renommer plan C à partir des scores du test. Plan C approuvé avant gel, interne mesuré et E1–E3 réalisés : complet réduit seulement si tous autres gates satisfaits.
18. **Confidentialité.** Test mesuré mais agrégat non communicable : status=withheld, date/effectifs/matrice/métriques/per_class/latency null, motif autorisé. Ne pas publier de courbe ou IC qui révèle indirectement l'effectif ; ne pas présenter livraison complète à ce destinataire.
19. **Protocole.** E4 meilleure sur externe que E3 : peut-on la choisir maintenant ? Non, choix gelé sur val avant test. Comparaison finale prévue peut être rapportée comme observation sans promotion fondée sur test ; modification scientifique requiert nouveau protocole et test vierge lorsque nécessaire.
20. **Traçabilité.** Service calibré T=1.8 mais metrics.json test brut seul : incohérence, gate complet refusé. Si P1 activée avant gel, évaluer méthodes prévues sur mêmes cas ; ne pas inventer T ou réajuster sur test.

## 11. Questions de maîtrise

1) Pourquoi matrice vraie en ligne ? 2) Différence FPR/1−precision ? 3) Pourquoi TN absent de F1 ? 4) Quand F1=0 et quand null ? 5) Démontrer micro-F1=accuracy sous exclusivité. 6) Pourquoi macro sensible aux classes rares ? 7) Pourquoi conserver ordre fixe ? 8) AUC à partir d'argmax possible ? 9) AP vs aire PR trapézoïdale ? 10) Effet prévalence sur PR ? 11) Classe absente et AUC ? 12) Pourquoi pas moyenne batch AUC ? 13) Bootstrap patient vs image ? 14) Pourquoi IC apparié ? 15) Pourquoi ECE dépend des bins ? 16) Brier mesure-t-il uniquement calibration ? 17) T change-t-il l'argmax ? 18) Pourquoi calibration val non indépendante si même val ? 19) Que signifie coverage=0 ? 20) Quel rôle joue l'évaluateur ? 21) Pourquoi VinDr train aussi réservé ? 22) Différence limitée/complète selon A/B/C ? 23) Quand withheld ? 24) Comment prouver cohérence méthode de service/metrics ? 25) Pourquoi performance externe ne prouve pas généralisation universelle ? Expliquer à un équipier avant exercices futurs ; aucune note seuil imposée.

## 12. Commandes futures — Windows, Colab/Kaggle et Docker

Après validation de toute préparation, droits et environnement, depuis racine du dépôt Windows CMD : `cd /d C:\chemin\PneumoVision-AI` ; `python --version` ; `python -m pytest tests/models/test_metrics.py` puis `python -m pytest tests/integration/test_pipeline.py` sur fixtures autorisées. `python scripts/evaluate_model.py --help` uniquement après implémentation et contrôle des arguments ; ne pas inventer CLI. Les commandes d'évaluation finale seront réservées à l'identité habilitée, sans chemin test dans notebook train. Colab/Kaggle : mêmes tests synthétiques après autorisation, commandes shell préfixées `!` si approprié ; aucun transfert de données sans droits, isolation vérifiée ; si impossible, arrêt. Docker runtime ne contient pas les tests ni les données de recherche ; le contrôle de lecture du bundle autorisé appartient à G10/G13/G14. Aucun de ces exemples n'a été exécuté.

## 13. Tests futurs et assertions (non exécutés)

| ID | Cible | Assertion future |
|---|---|---|
| V01 | test_metrics | confusion §4.2 exacte, vrai ligne/prédit colonne |
| V02 | test_metrics | ordre labels conservé si classe absente |
| V03 | test_metrics | somme matrice=N et supports lignes |
| V04 | test_metrics | TP/FP/FN/TN et ratios exacts |
| V05 | test_metrics | FPR/FNR compléments si définis |
| V06 | test_metrics | F1 zéro légitime vs null |
| V07 | test_metrics | macro stricte et weighted selon convention |
| V08 | test_metrics | micro-F1=accuracy exclusif exhaustif |
| V09 | test_metrics | ROC AUC §4.4 et ex æquo |
| V10 | test_metrics | AP §4.4 et endpoints ROC/PR |
| V11 | test_metrics | classe sans positif/négatif AUC null motivé |
| V12 | test_metrics | scores permutés/ordre K incohérent rejetés |
| V13 | test_metrics | NaN/Inf, score hors plage, somme invalide rejetés |
| V14 | test_metrics | ECE bins frontières et vides, valeurs §4.6 |
| V15 | test_metrics | Brier non divisé, .46 exemple |
| V16 | test_metrics | T>0 finie, argmax stable hors arrondis, AUC recalculée |
| V17 | test_metrics | couverture 0 et risque sélectif null |
| V18 | test_metrics | bootstrap conserve multiplicité et groupes entiers |
| V19 | test_metrics | bootstrap apparié, réplications indéfinies journalisées |
| V20 | test_pipeline | val/test exhaustifs dernier batch conservé, IDs exacts |
| V21 | test_pipeline | eval sans gradients et buffers inchangés |
| V22 | test_pipeline | accès test refusé au compte train, aucune fuite logs |
| V23 | test_pipeline | modèle/protocole/T/seuil gelés avant accès |
| V24 | test_metrics | source agrégée et globale cohérentes sur mêmes cas |
| V25 | test_metrics | non measured tous champs valeur/date null et motif |
| V26 | test_metrics | measured matrice/supports/ordre/date et finite JSON |
| V27 | test_metrics | unicité clé split/scope/source/scoring.method |
| V28 | test_metrics | calibration/abstention liées à entrée et config |
| V29 | test_metrics | A/B/C et gates promotion, C externe deferred |
| V30 | test_pipeline | withheld/invalidated ne divulguent rien via annexes |
| V31 | test_pipeline | nouveaux agrégats → nouvelle release, jamais réécriture |
| V32 | test_metrics | calcul direct et scikit-learn concordants sur fixtures admissibles |

Les chemins sont ceux du dépôt prévu ; identifiants de tests documentaires, pas de fonctions déjà écrites. Preuves futures : commande réelle, commit, environnement, date, sortie et échec assaini ; contrôle isolation réel par personne habilitée distinct des fixtures. Aucun test passé affirmé.

## 14. Erreurs fréquentes et résolution

| Symptôme | Cause possible | Réponse |
|---|---|---|
| accuracy haute, macro basse | déséquilibre | supports/confusion, pas sélection test |
| matrice inversée | arguments inversés | vérifier vrai en ligne |
| AUC incohérente | argmax au lieu de scores, colonnes permutées | contrôle class_order et rangs |
| division zéro | classe absente | null motivé, couverture à revoir |
| calibration parfaite avec ECE 0 | bins trop larges, effectifs faibles | préciser bins, diagramme, Brier, limites |
| T négative ou inf | fit instable | parametrisation positive, contrôle val, désactivation avant gel |
| IC trop étroit | bootstrap image iid | groupes fiables, pas d'IC trompeur |
| score externe disponible avant gel | fuite | arrêt, audit, nouveau protocole/test vierge si besoin |
| métrique non communicable | droit insuffisant | withheld, aucune annexe révélatrice |
| N incohérent | drop_last, duplication ou échec lecture | arrêt, audit IDs, pas skip |
| JSON NaN | bibliothèque retourne NaN | convertir seulement indéfini justifié en null, rejeter anomalie non expliquée |
| service calibré, métriques brutes | scoring non lié | refuser promotion, revoir preuve avant gel ou nouvelle release conforme |

## 15. Optimisation RAM, CPU/GPU et stockage

Budget cible 0 DH, 100 Go : Bronze/archives 65, manifestes/audits 3, cache 7, artefacts/runs 7, environnements 8, Docker 7, réserve 3. Respecter alertes 80/90/100 Go et limites par poste ; mesurer pics plus tard. Pas de copie d'images Gold ni sauvegarde des activations pour métriques. Utiliser batch CPU/GPU petit si nécessaire, inference_mode, accumulateur CPU pour sorties et confusion ; profil CPU obligatoire. Les scores privés de N×K tiennent généralement mieux que les pixels, mais compter IDs, logs, copies et temporaires. Bootstrap séquentiel sur groupes et sorties, conserver seulement statistiques nécessaires ; pas de réinférence de chaque réplication. Si budget insuffisant, réduire train/artefacts/cache et optimiser exécution, préserver test admissible ; tout sous-ensemble test relève de critères préspécifiés avant gel, jamais de résultats. Aucun cloud payant, quota gratuit non garanti. Si données non autorisées en cloud, exécution locale uniquement ; si isolation impossible, arrêt. Aucune consommation mesurée.

## 16. Sécurité, droits, biais et limites scientifiques

PneumoVision est recherche/enseignement, non dispositif clinique. Scores ≠ probabilités de maladie validées, Grad-CAM ≠ localisation validée. G01–G04 : qualité technique et label auditée ne prouvent pas représentativité clinique. M1 vérifie licences et DUA par usage, évaluation, dérivés, métriques, poids et publication ; unknown bloque action. Respecter confidentialité des petites cellules, risque de réidentification, combinaisons de sous-groupes et inférence indirecte par soustraction d'agrégats ; seuil de suppression à définir avec encadrant et droits, pas de valeur arbitraire. Si agrégat withheld, annexes et graphiques cohérents. Aucun patient ID, hash réservé, chemin, logits par cas, image réelle privée dans Git/UI/logs publics. Comparaisons multiples exploratoires signalées, aucun choix de sous-groupe après test présenté comme confirmatoire. Rapporter population, exclusions, sources, qualité, biais, méthodes, limites, indépendance attestée ou incertaine. Aucune conclusion causale, clinique ou universelle. Test indépendant ne garantit pas transport à d'autres hôpitaux ; plan C ne démontre aucune généralisation externe.

## 17. Livrables et critères d'acceptation

Documentaire aujourd'hui : ce guide, exercices, références, tests futurs, conventions candidates, bilan STATUS. Futur : protocole versionné, preuves privées sélection/gel/autorisation, évaluation agrégée autorisée, rapport source/classes, IC si admissible et P1 éventuelle, metrics.json conforme lors de G10, limites Model Card/G15. Pas de septième fichier de release. Revue :

| ID | Responsable | Critère futur / documentaire |
|---|---|---|
| A01 | M2 | formules et exercices corrects, axes/ordre fixes |
| A02 | M1/M2 | mapping/exclusivité et supports audités, aucune classe inventée |
| A03 | M2 | règle macro/null/AUC et scoring explicites avant gel |
| A04 | M1/évaluateur | isolation et indépendance prouvées, cycle final préspécifié |
| A05 | M2 | sélection val uniquement, comparaison E1–E4 équitable |
| A06 | M2 | collecte exhaustive et déterministe, aucun buffer modifié |
| A07 | M1/M2 | biais et incertitude rapportés, IC patient seulement admissible |
| A08 | M2 | calibration/abstention P1 val seulement, sinon null |
| A09 | M2/M3 | metrics.json conforme IA, statuts et scoring liés |
| A10 | M1/M3 | communicabilité et confidentialité des agrégats |
| A11 | équipe | promotion conforme plan, limites et preuves honnêtes |
| A12 | équipe | budget, chemins et décisions conservés, aucune exécution anticipée |

Acceptation documentaire par la porteuse distincte de validation individuelle M1/M2/M3 et opérationnelle. Aucun seuil de performance fixé ; critères scientifiques à approuver avant gel. Les mesures obligatoires ne peuvent être remplacées par des promesses. G08 validé ne vaut pas acceptation du MVP.

## 18. Replis et extensions

P0 : confusion, accuracy, macro-F1, précision/rappel/spécificité par classe, ROC-AUC OvR si définie, supports, null motivés, sélection val, test interne réservé, rapports autorisés et metrics.json. Externe conditionnel mais obligatoire pour niveau complet A/B. P1 : PR/AP approfondies, IC groupés si faisables, calibration T/ECE/Brier, abstention, analyses supplémentaires par sous-groupe autorisé. Analyse source et biais élémentaire indispensable ; incertitude et détails selon preuves/budget. P2 : validation clinique, localisation supervisée, multilabel, seuils médicaux, adaptation de domaine sur externe — hors MVP, exigeraient nouveau protocole/avenant et indépendance. Si P1 non démontrée, désactiver avant gel ; ne pas ajuster après test. Plans A/B/C et alternatives de 03 inchangés ; RSNA non admissible → arrêt expérimental, mock technique seulement. Aucun seuil de réussite fixé par ce guide.

## 19. Ressources officielles vérifiées — consultation documentaire du 28 novembre 2026

Pages/extraits officiels retrouvés via recherche web ; aucune installation ni vérification d'API réelle. Les passages sont résumés, versions stables évolutives. Sources scientifiques et documentations externes complètent les contrats sans les remplacer.

| Priorité | Ressource | Passage à étudier |
|---|---|---|
| E | [scikit-learn — Metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html) | classification, moyennes, F-measure, confusion, ROC |
| E | [precision_recall_fscore_support](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html) | labels, average, zero_division ; vérifier version |
| E/C | [roc_auc_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.roc_auc_score.html?highlight=roc) | multiclass OvR, ordre colonnes, average |
| A | [average_precision_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html) | AP pondéré par incréments de rappel |
| E | [sklearn.metrics API](https://scikit-learn.org/stable/api/sklearn.metrics.html) | confusion, roc_curve, precision_recall_curve |
| A | [Probability calibration](https://scikit-learn.org/stable/modules/calibration) | reliability, calibration, scoring rules et température |
| A | [calibration_curve](https://scikit-learn.org/stable/modules/generated/sklearn.calibration.calibration_curve.html) | courbe binaire ; ne pas appliquer directement au multiclasses top-label |
| A | [brier_score_loss](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html) | convention de scale_by_half et multiclasses |
| A | [Guo et al., On Calibration of Modern Neural Networks, ICML 2017](https://proceedings.mlr.press/v70/guo17a.html) | Temperature Scaling et calibration ; résultat général de recherche, pas preuve PneumoVision |
| A | [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) | intervalles et rééchantillonnage ; adaptation par groupes à concevoir, pas bootstrap patient automatique |
| E (G07) | [PyTorch AMP examples](https://docs.pytorch.org/docs/stable/notes/amp_examples.html) | skip optimizer.step en présence de gradients non finis, clarification G07 |

Les formules, exemples numériques et règles candidates sont une synthèse pédagogique propre au projet ; aucune performance des articles n'est transférée au modèle. Les références de G05–G07 sur eval/autograd/CE restent applicables. Étape 7 indexera les ressources de formation, étape 10 vérifiera les versions effectives.

## 20. Prompt de future session d'apprentissage et réalisation G08

> Après validation complète de la préparation, droits et environnement, accompagne M2 et M1 dans G08 bloc par bloc. Commence avec la confusion fictive §4.2, fais dériver les ratios et les moyennes, propose questions/exercices puis fixtures autorisées. Vérifie ordre, formes, null et scoring avant toute implémentation. Explique chaque fragment PyTorch/scikit-learn et les commandes adaptées, teste les fonctions pures et l'intégration avec données synthétiques, consigne résultats réels. Préspécifie le protocole, choisis uniquement sur val, traite calibration P1 et bootstrap seulement si admissibles. N'accède aux tests qu'en rôle évaluateur autorisé après gel de tous les modèles et règles, cycle final unique. Fournis agrégats autorisés et preuves sans divulguer données réservées. Ne change jamais seuils, modèle ou plan après test pour améliorer résultats. Applique IA §10.4/12 et valide avec M1/M3. Documente limites, fichiers modifiés, tests exécutés/non exécutés et blocages.

---

## Bilan documentaire S6.10 et prompt suivant

G07 V1.0 validé, précision §4.6 apportée ; G08 V1.0 proposé. Index 1/1 validé, guides 8/15 rédigés et 7/15 validés, contrats 2/3 rédigés et validés ; 11/19 rédigés (57,9 %), 10/19 validés (52,6 %). Préparation globale 5/11 validées (45,5 %), hors étape 0. C01 report local annoncé, fichier corrigé non accessible, contrôle ouvert. G05/G06 conservés. Contrats et DECISIONS inchangés. Aucun test technique, installation, acquisition, code applicatif, entraînement, inférence ni mesure. Git réel non inspecté. Ressources officielles vérifiées par extraits, compatibilité effective non testée. Conventions macro stricte, Brier, bins, IC et critères de sélection/activation P1 à approuver avant gel ; aucune décision opérationnelle ratifiée. G09 non commencé.

> Je valide explicitement `docs/guides/G08_metriques_calibration_validation_externe.md` V1.0 sur le plan documentaire. Fournis sa version finale validée. Confirme C01 si G04 corrigé est accessible. Prépare uniquement S6.11 — G09 `docs/guides/G09_gradcam_explicabilite.md`. Consulte les 38 décisions, étapes 01–05, index V1.1, contrats Data/IA V1.1 et G01–G08. Respecte les 20 rubriques ; approfondis cartes d'activation, couche cible CNN/DenseNet, gradients du logit cible, moyenne spatiale, pondération, ReLU, normalisation, cartes dégénérées, dimensions et calculs corrigés, hooks et nettoyage, eval avec gradients, parité preprocessing, géométrie resize/crop/padding et superposition dans repère original, sécurité/concurrence et limites (pas segmentation ni localisation clinique). Respecte les signatures et Geometry du contrat IA ; ne fige pas couche définitive sans preuve. G10 consommera la carte, ne le commence pas. Fournis ressources officielles vérifiées, critères, tests futurs, Markdown complet, STATUS complet avec historique et prompt G10. Contrats et DECISIONS inchangés. Aucune réalisation technique ; attends validation G09.


### Journal de validation finale — S6.10 / S6.11, 28 novembre 2026

Validation documentaire définitive de G08 V1.0 reçue explicitement de la porteuse du projet. Le contenu pédagogique, les calculs, les exercices, les schémas contractuels, les références et les tests futurs sont conservés à l’identique. Le bilan et le prompt précédents constituent l’historique de rédaction. Cette validation ne fige pas le mapping, les seuils, les paramètres de calibration, le protocole scientifique opérationnel ni les hyperparamètres ; leurs preuves et approbations restent nécessaires avant gel. Aucun test technique ni résultat réel. C01 G04 reste une vérification ouverte, sans empêcher la rédaction de G09. Les contrats Data et IA V1.1, les 38 décisions et G05–G07 sont conservés. G09 doit faire l’objet d’une validation distincte.

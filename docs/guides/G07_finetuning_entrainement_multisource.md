# G07 — Fine-tuning et entraînement multisource | PneumoVision AI

**Version : V1.0 — finale validée explicitement sur le plan documentaire**  
**Séquence :** S6.9 · Medical AI Engineering · 28 novembre 2026  
**Chemin canonique :** `docs/guides/G07_finetuning_entrainement_multisource.md`  
**Pilote :** M2 ; **co-revue :** M1 (admissibilité, splits, labels, biais et droits), M3 (consommateur des artefacts autorisés, intégrité et capacité runtime).  
**Référentiel :** étapes 01–05 V1.1, index 06 V1.1, contrat Data V1.1 §§5–9 et contrat IA V1.1 §§3–6, 8, 10.2–10.5, 12–14, G01–G06, revue G04–G06 validée et corrections C01–C03 approuvées, registre consolidé D01–D10, A02-01–07, P3-1–6, T04-01–08, S05-01–07 (38 décisions). Le contrat IA est normatif ; ce guide ne crée pas de nouveaux champs de release ni de nouvelle décision technique. Le texte original G04 a été lu mais son fichier brut n'est pas exportable dans cette session ; C01 approuvée doit être reportée dans la copie locale sans autre modification. G05/G06 corrigés sont fournis séparément.

**Portée :** préparation exclusivement. Aucun entraînement, import PyTorch, installation, acquisition, création de code applicatif, test technique, modèle ou benchmark. Les fragments sont du support de lecture pour la future formation ; ne pas les exécuter maintenant. Toutes les valeurs d'exercices et traces illustratives sont fictives ou calculées sur papier. [E/P0] essentiel ; [C] conditionnel au plan et aux preuves ; [A/P1] approfondissement/optimisation facultative ; [P2] hors MVP. Une technique facultative peut devenir nécessaire pour la faisabilité après mesure, sans modifier les contraintes scientifiques. G08 possède l'évaluation approfondie, la calibration et les métriques ; G09 Grad-CAM ; G10 export et inférence.

## 1. Objectifs et acquis mesurables

[E] Comprendre comment un modèle préentraîné évolue d'une extraction fixe vers un fine-tuning du dernier bloc sans effacer inutilement ses représentations ; prévoir les paramètres entraînables et les gradients ; expliquer les quatre leviers indépendants (requires_grad, mode train/eval, groupes d'optimiseur, mode autograd) ; dériver SGD, AdamW, CE pondérée et moyenne d'époque ; choisir des candidats de LR/weight decay, scheduler et arrêt justifiés par validation. Savoir décrire et vérifier les frontières Dataset → IA, gérer le dernier batch, la perte non finie et la reprise ; proposer une expérience mono-source puis multisource comparable et auditable sans fuite. [A] comprendre AMP et accumulation exacte, budgets d'activation et analyses de sensibilité. Critères pédagogiques futurs : résoudre les exercices §10, reconstruire une boucle de validation et justifier son dénominateur, expliquer les effets d'une politique BN, construire une fiche E1–E4 avec comparaison valide et anticiper les tests §13. Aucun acquis pratique n'est encore attesté.

## 2. Prérequis et dépendances

G01–G03 : pixels, droits, QC, audit du mapping et recette candidate ; G04 : vues train/val attestées, Dataset, groupement et collation ; G05 : chaînes de dérivées, CNN, logits et CE ; G06 : DenseNet121, 1024 features, nombres de paramètres, initialisation ImageNet nommée. Ne pas refaire leur théorie. Revoir dérivée partielle, produit matriciel, somme pondérée, exponentielle/log, variance, racine carrée, notation indicielle, objets Python et dictionnaires. Les contrats Data et IA V1.1 fixent les interfaces ; G07 précise le protocole pédagogique candidat sans les amender.

**Gate réalisation :** préparation intégrale validée, étape 10 (profil et locks contrôlés), audit étape 11 et reconfirmation J1 ; accès et droits actuels, intégrité et groupes, mapping exclusif et ordre de classes approuvés, recette versionnée et attestation de vue train/val conforme. M1/évaluateur habilité conserve les tests réservés ; compte entraînement ne lit pas leurs métadonnées, images, labels, caches, audits, effectifs ou digests. Même un test sans label ne sert pas à adapter les features. Les fixtures synthétiques initiales pourront vérifier les propriétés techniques après autorisation, jamais attester le transfert ou produire un résultat scientifique. Aucun Go opérationnel aujourd'hui.

## 3. Concepts théoriques progressifs

### 3.1 [E] Feature Extraction, Fine-tuning et stratégie du projet

Feature Extraction = apprendre une tête sur un extracteur fixe ; Fine-tuning = adapter une partie ou la totalité des paramètres préentraînés à la nouvelle tâche. Le transfert peut apporter un point de départ utile, pas une garantie de meilleure performance CXR. Des LR trop importants peuvent dégrader des caractéristiques acquises ; trop petits, ralentir l'adaptation. E2 puis E3 réduit le nombre de paramètres à adapter initialement et permet une comparaison. E1 constitue le témoin CNN sans préentraînement ; G06 justifie les architectures. Un « dégel progressif » n'est pas obligé de traverser tous les blocs : le MVP prévoit le passage tête seule → dernier Dense Block, pas le dégel complet.

| Phase candidate | Entrée d'initialisation | Paramètres entraînables | Modes en phase train | Limite |
|---|---|---|---|---|
| E1 | Initialisation aléatoire CNN | tous du profil CNN approuvé | CNN train | témoin, mêmes critères |
| E2 | DenseNet121_Weights.IMAGENET1K_V1 authentifiés, puis nouvelle tête | classifier seul | features eval, classifier train | contrat IA §5.2 |
| E3 [E] | meilleur checkpoint E2 retenu uniquement sur val | classifier + partie approuvée de denseblock4 | blocs gelés eval ; dernier bloc et BN selon politique ci-dessous | choix de norm5 et politique BN à approuver avant exécution |
| E4 [C] | parent autorisé, tracé, protocole comparable à E3 | politique définie avant test | idem, adaptée selon train/val et revue | seulement plan A |
| Dégel additionnel [A] | candidat E3 retenu, si justification sur val | éventuellement autres blocs | politique et budget distincts | pas d'extension silencieuse du MVP, accord préalable |

**Démarche E3 proposée (pas arbitrage définitif) :** charger exactement le checkpoint E2 sélectionné, vérifier identité de la tâche et de la recette, repartir avec un optimiseur neuf, ouvrir `features.denseblock4` (convolutions), garder BN affine et buffers gelés au premier essai, `features.norm5` gelée. Tête entraînable, LR plus bas pour le bloc préentraîné que pour la tête. Variante documentée : ouvrir aussi les paramètres affines BN et/ou norm5 avec buffers fixes ; autre variante : adapter les statistiques du dernier bloc uniquement sur train, si batch et diversité permettent une estimation stable. Comparer sur validation selon protocole et budget, pas en fonction des scores réservés. Le choix effectif est enregistré avant chaque run, la politique finale est approuvée avant exécution. Les couches antérieures restent fixes. Une modification de tâche exige avenant, pas simple nouveau classifier.

### 3.2 [E] Paramètres, buffers et gradients : quatre commandes distinctes

| Levier | Effet | N'agit pas automatiquement sur |
|---|---|---|
| `p.requires_grad_(False)` | ne calcule pas de gradient de ce paramètre | buffers BN, mode train/eval, ancien `p.grad` |
| `module.eval()` | modifie comportement BN/Dropout | requires_grad, calcul du graphe |
| `torch.no_grad()` | ne construit pas le graphe dans sa portée | mode du module |
| groupes de l'optimiseur | sélectionnent les paramètres mis à jour et leurs hyperparamètres | mode BN, existence d'un gradient |

Un paramètre gelé peut encore porter un gradient ancien ; nettoyer `p.grad=None` à la transition et reconstruire les groupes. Ne jamais mettre un paramètre gelé avec gradient résiduel dans l'optimiseur. Un gradient nul (tenseur 0) et `None` ne sont pas équivalents pour AdamW : un paramètre avec gradient nul peut être modifié par moments/decay, celui sans gradient est ignoré par le pas standard. Vérifier absence de doublons dans les groupes, couverture exacte des trainables, dtype/device cohérents. En E2 le backbone peut ne pas nécessiter de graphe si x ne nécessite pas de gradient et tous ses paramètres sont gelés ; en E3 ne pas englober tout le backbone dans no_grad, sinon le dernier bloc ne reçoit rien. En validation `eval` + `no_grad` ; Grad-CAM ultérieure : eval et gradients nécessaires, passe séparée, sans optimizer.step.

### 3.3 [E] BatchNorm : politique explicite

BN transforme un canal selon `(x - mu)/sqrt(var + eps) * gamma + beta`. gamma/beta sont des paramètres ; `running_mean`, `running_var`, `num_batches_tracked` des buffers du state_dict. En train, BN standard utilise des statistiques de batch et actualise les buffers ; en eval, utilise les statistiques accumulées (track_running_stats=True). Le momentum BN n'est pas le momentum Adam : `running_new=(1-m)*running_old+m*stat_batch`. G06 et contrat IA §5.2 imposent E2 backbone/BN eval, affine gelée, buffers invariants. Un appel global `model.train()` remet récursivement tous les enfants en train : réappliquer la politique **à chaque entrée en phase train**, après ce dernier appel.

| Politique E3 candidate | Affine BN du bloc4 | Buffers BN du bloc4 | Remarque |
|---|---|---|---|
| Fixer complètement [E, proposition initiale] | gelée | invariants (eval) | prudente en petits batches ; les convolutions du bloc restent entraînables |
| Adapter affine [A] | trainable | invariants (eval) | gradient gamma/beta possible en eval, adaptation limitée |
| Adapter affine + stats [A] | trainable | mis à jour sur train seulement | risque bruit/domain shift si micro-batch petit ; norm5 explicitement traitée |

BN des blocs antérieurs gelée dans tous les cas ; val/test/inférence toutes les BN eval et aucun recalcul sur ces données. Avec B=1 et H=W=7, BN2d dispose de 49 valeurs spatiales par canal mais elles sont corrélées ; cela ne garantit pas des statistiques robustes. Un seul élément par canal en mode train peut échouer. L'accumulation de gradients ne reconstitue pas les statistiques BN d'un grand batch. Pas de conversion automatique SyncBN/GroupNorm, qui changerait les conventions. Tests de buffers par comparaison exacte quand fixés, snapshots distincts des paramètres ; ne pas appeler un tenseur buffer « paramètre ».

### 3.4 [E] Un pas d'entraînement et un pas de validation

1. Charger le triplet autorisé CPU, vérifier version, labels, shape, dtype, finitude et split ; transférer x/y vers device dans la boucle (pas dans Dataset).
2. Mettre mode train avec politique de gel ; remettre gradients à zéro au début de la fenêtre d'update.
3. Forward x → logits [B,K], calculer CE scalaire ; vérifier finitude.
4. `backward` calcule et accumule les dérivées des paramètres entraînables ; il ne modifie pas directement les poids. `optimizer.step()` applique l'update. Scheduler au moment correspondant à sa politique ; jamais avant le premier vrai pas de l'optimiseur.
5. En fin d'époque, parcourir val entièrement en eval sans gradient, aucun optimizer.step, aucune adaptation BN ; calculer somme des pertes/dénominateur avec protocole fixé. Sélection et early stopping sur val seulement. L'époque est le parcours du sampler, pas forcément de chaque image si tirage avec remise.
6. Journaliser nombres de batches et updates réellement effectués, loss et LR, politique, anomalies et trace du meilleur checkpoint. Ne pas confondre loss online de train (poids changent) et mesure de val (poids fixes).

### 3.5 [E] Optimiseur, LR et régularisation

SGD pas constant selon gradient ; momentum lisse les directions ; Adam estime premier et second moments des gradients, avec corrections de biais ; AdamW découple la décroissance des poids du gradient adaptatif (voir §4). LR = amplitude du pas, weight decay = facteur multiplicatif de contraction ; ce sont deux leviers liés par le produit LR×decay, non interchangeables. Le LR différencié préserve davantage les features préentraînées. Weight decay ne change pas les buffers BN, qui ne sont pas des paramètres. Une exclusion de biais/BN du decay peut être étudiée mais doit être explicite par groupe, pas présumée par l'API. N'appliquer aucune pénalité L2 additionnelle par défaut si AdamW choisi. P0 AdamW selon T04-05 ; SGD comme démonstration et éventuelle comparaison non nécessaire au MVP. Focal loss ou autre tâche/loss non imposée ; passage à multilabel requiert avenant D04 et nouveaux contrats si affectés.

### 3.6 [E] Scheduler et Early Stopping

Scheduler ajuste le LR pendant le run, Early Stopping arrête lorsque la valeur de validation n'améliore plus le meilleur état selon règle préspécifiée. Ce sont deux mécanismes différents : baisse du LR peut permettre une reprise de progrès avant arrêt ; patience d'arrêt doit laisser le temps à une baisse d'avoir effet si on combine les deux.

| Politique | Entrée / unité | Avantage | Limite |
|---|---|---|---|
| LR constant [E, référence initiale] | LR par groupe | simple, isoler effet du transfert | ne s'adapte pas |
| ReduceLROnPlateau [C] | valeur val après époque | réagit au plateau | définir mode, factor, patience et threshold ; état à sauvegarder |
| StepLR [A] | nombre d'époques défini | prévisible | saut même si modèle progresse |
| CosineAnnealingLR [A] | T_max dans unité choisie | variation régulière | horizon à fixer, pas dépendant de val |

Candidat de sélection : minimiser une CE non pondérée de validation en logits, identique pour E1–E4, sur population de référence et ordre des classes fixés ; règle déterministe en cas d'égalité (premier checkpoint qui atteint le meilleur critère, marge d'amélioration et direction préspécifiées). Ce n'est pas un nouveau critère ratifié : M1/M2 revoient avec G08 avant gel du protocole ; un critère macro-F1 sur argmax peut être choisi si validé et si défini sur la population, avec gestion des classes absentes. Le critère de scheduler peut être distinct mais doit être écrit ; ne pas changer de métrique en cours de run après observation. Le contrat IA `SelectionTrace` impose `split=val`, `metric_input=logits|scores|argmax`, méthode scoring brute pour la sélection avant calibration, `direction`, référence, epoch et date réelles. Ne jamais optimiser sur test final. Une validation pondérée peut être journalisée séparément si le même vecteur de poids figé train est utilisé, sans remplacer silencieusement le critère commun. Si val vide, non admissible, non finie ou métrique primaire indéfinie, arrêter et revoir le protocole avant gel, pas de meilleur checkpoint fictif.

### 3.7 [E] Déséquilibre des classes et de sources

G04 fixe l'accès et le groupement ; ici M2 ajuste uniquement le train. Options : CE non pondérée, CE pondérée par fréquence, sampler pondéré train. Pondérer la loss change l'importance du gradient par classe ; sampler change la fréquence de présentation des exemples. Les deux ne sont pas interchangeables avec stratifier les splits. Pour un class_weight inverse `N/(K n_c)`, les rares contribuent davantage ; risque de surpondérer des annotations incertaines (déjà exclues) ou quelques patients répétés. Si `n_c=0`, ne pas fabriquer poids/label ni ajouter d'exemples du test ; revoir admissibilité avec M1. Choisir après audit des effectifs, rapporter distribution de train d'origine et de tirages, et ne pas combiner aveuglément sampler et poids inverse (double correction). Ne jamais rééquilibrer val/test ni modifier leurs distributions. Le sampler à remise peut répéter un patient ; limiter selon protocole, journaliser nombre de tirages S et couverture. Pas de flip horizontal automatique ; transformations anatomiquement plausibles seulement après G03, train uniquement.

### 3.8 [E/C] Multisource : plus d'images n'est pas automatiquement plus d'information

Le domaine hospitalier change (appareils, projections AP/PA, résolution, compression, âge, dispositifs, marqueurs, critères d'annotation). Un réseau peut apprendre à reconnaître la source plutôt que l'observation cible. Exemple fictif : 90% des C1 viennent de source B, 90% des C0 de A ; un marqueur propre à B devient un raccourci. Une matrice classe×source, des cas ambigus et des performances stratifiées (G08) aident à caractériser le risque ; jamais tirer de conclusion causale sur un simple score. Avant E4 : M1/M2 prouvent définitions compatibles et exclusivité, droits et groupes, absence de chevauchement connu, population, différences photométriques ; comparer sur train/val seulement. Le label Lung Opacity CheXpert ne signifie pas automatiquement la cible RSNA. Ne pas considérer l'absence de mention comme classe normale. Réserver VinDr intégralement, y compris son train officiel.

| Candidat de mélange train E4 | Intérêt | Risque / condition |
|---|---|---|
| Concaténation logique des vues autorisées puis shuffle [E/C] | simple, sans recopier pixels | source majoritaire domine ; respecter groupes et éligibilité |
| Sampler par source [A] | réduire domination | réutilisation excessive des petites sources, changement de distribution |
| Sampler par source×classe [A] | viser couverture des strates | cellules absentes/rares, surajustement, poids conjoints à documenter |
| Réduction d'un sous-ensemble train [C] | comparaison à taille/budget comparable | risque de perte de couverture, sélectionner sans regarder test |

Aucune fusion automatique. Ne pas utiliser l'identifiant source comme entrée du classifieur ; metadata sert à l'audit autorisé. Recette déterministe commune par version, conditions de décodage Data/web distinctes (contrat IA §6.2.1) ; pas de transformations implicites par source qui redéfinissent la cible ou encodent un raccourci. Une politique conditionnelle par format prévue et auditée peut être indispensable ; sa version et ses différences doivent être documentées et testées sur domaine commun. Pas de statistics fit sur val/test, pas de adaptation BN sur externe.

### 3.9 [E/C] Protocole E1–E5 : comparaison et gel

| ID | Expérience | Comparaison prévue / preuve |
|---|---|---|
| E1 | CNN baseline sur RSNA | témoin, initialisation random, même population/critère de référence |
| E2 | DenseNet121 ImageNet + tête sur RSNA | transfert fixe ; identifier précisément poids, droits, digest et state |
| E3 | fine-tuning du dernier bloc à partir du meilleur E2 | comparaison avec E2 sur même population et protocole ; trace parent |
| E4 | DenseNet multisource, uniquement A et si complément admissible | comparaison avec mono-source, protocole préspécifié et parent traçable |
| E5 | évaluation externe finale (G08) | pas d'entraînement ; évaluateur habilité, modèles/protocole gelés, agrégats autorisés |

**Comparaison E1–E3 :** même mapping, splits RSNA et population val de référence, mêmes critères d'éligibilité et version de preprocessing ; différences nécessaires (p. ex. recette imposée par poids) documentées, mesurer plus tard leur impact. Même budget de recherche et règle de choix préspécifiés autant que possible ; indiquer tailles, nombre d'updates, seeds, arrêt réel et coût. E4 : choisir une comparaison à taille ou à nombre d'updates comparable si faisable, avec population de validation commune RSNA pour comparaison directe et éventuellement val multisource séparée, préspécifiée et autorisée. Préserver les groupes et la même partition de référence ; pas de nouvel échantillonnage d'un test pour obtenir une comparaison favorable.

**Point scientifique à expliciter :** partir pour E4 du meilleur E3 est une option de continuation compatible avec le contrat IA et pratique pour MVP, mais confond effet de la source ajoutée et entraînement supplémentaire. Pour isoler cet effet, candidat facultatif : deux branches depuis le même parent E2/E3 avec budget d'updates et politique de gel identiques, l'une RSNA seule, l'autre RSNA+complément. Préspécifier parent(s), règle de choix, population, nombre de tirages et protocole commun avant gel ; si comparaison non contrôlée, déclarer le biais de taille/continuation et limiter la conclusion à la performance observée sous deux protocoles. Ne pas prétendre isoler causalement l'effet de la multisource. Si les ressources ne permettent que le MVP, ne pas créer une sixième expérience obligatoire ; les branches supplémentaires sont analyses de sensibilité facultatives, et les expériences E1–E4 conservent leurs identifiants.

Avant le test, fixer tous les modèles requis par protocole, checkpoint et méthode de scoring brut P0, règles d'évaluation et critères ; calibration et abstention P1 sur val seulement (G08). Un seul cycle d'évaluation finale préspécifié pour les modèles gelés requis. Si une modification scientifique après lecture du test est nécessaire : invalider revendication, nouvelle version/protocole et nouveau test vierge si nécessaire ; pas de sélection de modèle sur les résultats réservés. L'accès test est accordé à l'évaluateur habilité seulement après gel ; M2 entraînement et M3 ne reçoivent aucun exemple brut. G08 approfondira le calcul des métriques et la calibration ; ici uniquement les règles de sélection et d'isolation.

## 4. Mathématiques utiles — démonstrations et calculs

### 4.1 [E] Gradient de la tête et propagation vers le bloc4

Notation : H∈R^(B×D), D=1024, W∈R^(K×D), b∈R^K ; logits Z=HW^T+1 b^T ∈R^(B×K). Cibles y indices entiers, Y indicatrice mathématique (pas d'entrée one-hot pour CE PyTorch). p_ik=exp(z_ik−m_i)/Σ_j exp(z_ij−m_i), m_i=max_j z_ij. CE individuelle ℓ_i=−log p_i,y_i=−z_i,y_i+logsumexp(z_i). Dériver la log-somme exponentielle : ∂ℓ_i/∂z_ik = p_ik−1[k=y_i]. Pour CE moyenne non pondérée, Δ=(P−Y)/B. En composantes ∂L/∂W_kd=Σ_i Δ_ik H_id, ∂L/∂b_k=Σ_i Δ_ik, ∂L/∂H_id=Σ_k Δ_ik W_kd. En matrices : dW=Δ^T H [K,D], db=Σ_iΔ_i [K], dH=ΔW [B,D]. `backward` applique la règle de chaîne ; pour un GAP U∈R^(B×D×7×7), H_id=Σ_hw U_idhw/49, donc dU_idhw=dH_id/49 si entrée U après ReLU. Si ReLU précède GAP, multiplier par indicatrice de son entrée positive ; gradients ensuite propagés par norm5 et bloc4 selon graphe et gel. Un paramètre BN gelé n'empêche pas le gradient de circuler vers les convolutions amont entraînables si la BN est dans le graphe. Pas de `detach` à la sortie du bloc4 en E3. En E2, dH n'a pas à produire de mise à jour backbone ; dW et db suffisent.

### 4.2 [E] CE pondérée et dénominateur exact

Avec cible index, K classes, poids strictement positifs w_k, sans smoothing ni ignore_index (entrées exclues avant Dataset) :

- `reduction='none'` : ℓ_i^w=w_yi ℓ_i ; vecteur [B].
- `reduction='sum'` : S=Σ_i w_yi ℓ_i ; scalaire.
- `reduction='mean'` : L=S/D, D=Σ_i w_yi ; pour w=1, D=B.

Donc Δ_ik=(w_yi/D)(p_ik−1[k=y_i]). Le gradient ne doit pas être divisé deux fois. Ce résultat suppose cibles entières, classe confirmée, aucun label ignoré ni smoothing ; les formules changent pour des cibles distribuées. CE PyTorch reçoit logits bruts (stable via logsumexp), aucun Softmax en amont. Poids float32 [K] sur device de la loss, même ordre que `class_order` audité ; ne pas utiliser ordre alphabétique implicite. La moyenne d'époque est Σ_batches S_b / Σ_batches D_b. Faire `mean(loss.item())` sur batches de tailles ou compositions variables est incorrect. En train, ce rapport décrit les losses observées pendant les updates ; pas la loss d'un modèle unique évalué à la fin.

Exemple fictif : 3 exemples, pertes individuelles 0,2 ; 1,0 ; 0,4, poids 1 ; 3 ; 1. S=0,2+3+0,4=3,6, D=5, L=0,72. Diviser par B donnerait 1,2 : autre objectif. Sans poids L=1,6/3≈0,5333. Avec n=(60,30,10), w=N/(K n)=(0,5556;1,1111;3,3333), total Σ_c n_c w_c=N. Les arrondis ici sont de présentation ; utiliser les valeurs calculées réelles après audit.

### 4.3 [E] De SGD à AdamW

Soit θ un poids, gradient g_t=∂L/∂θ_{t−1}, η_t LR. SGD : θ_t=θ_{t−1}−η_t g_t. Exemple θ=2, g=0,3, η=0,1 → 1,97. Avec régularisation L2, ajouter λ||θ||²/2 à L donne g'=g+λθ, puis SGD θ_t=(1−ηλ)θ_{t−1}−ηg. Pour un optimiseur adaptatif, inclure λθ dans le gradient change aussi les moments. AdamW sépare ce terme.

AdamW standard (sans AMSGrad/maximize, t compte les pas du paramètre) :

m_t=β1 m_{t−1}+(1−β1)g_t ; v_t=β2 v_{t−1}+(1−β2)g_t².

m_hat=m_t/(1−β1^t) ; v_hat=v_t/(1−β2^t).

θ_t=(1−η_t λ)θ_{t−1}−η_t m_hat/(sqrt(v_hat)+ε).

Tous les produits, carrés, racines sont élément par élément. m,v ont même forme que θ ; β1,β2 dans [0,1), epsilon>0. v approxime un moment d'ordre deux, pas exactement la variance centrée. Correction de biais évite moments artificiellement petits au départ (m0=v0=0). Le decay λ ne contribue pas à m/v. Pour LR par groupe, utiliser son η et λ. Le decay standard PyTorch est appliqué aux paramètres traités par le pas (gradient présent), pas aux buffers ; ni `grad=None` ni groupe exclu ne doit produire d'update. Le nouvel optimiseur d'E3 a de nouveaux états si choix de reset ; si reprise exacte d'un run, restaurer les états au lieu de les réinitialiser.

Exemple t=1, θ0=2, g1=0,4, η=0,01, λ=0,1, β1=0,9, β2=0,999, ε=1e−8. m1=0,04, v1=0,00016, m_hat=0,4, v_hat=0,16. Terme decay=(1−0,001)×2=1,998. Pas adaptatif≈0,01. θ1≈1,988. Si g2=−0,2, m2=0,016, v2=0,00019984 ; m_hat=0,016/0,19≈0,08421 ; v_hat=0,00019984/0,001999≈0,09997 ; pas≈0,002663 ; θ2≈1,988×0,999−0,002663=1,983349. Même signe de pas malgré g2 négatif : mémoire du premier moment. Chiffres fictifs, arrondis ; ne pas confondre exemples avec LR candidats du projet.

### 4.4 [E] LR différenciés, scheduler et arrêt

Candidat LR tête 10^-3, bloc4 10^-4 (étape 04), ratio 10:1. Pour gradient adaptatif normalisé similaire de 0,5, pas respectifs 0,0005 et 0,00005, hors decay ; la même valeur LR n'implique pas une même variation relative de poids. En plateau, candidat facteur f=0,5 : η_new=max(η_min, f η_old) pour chaque groupe (selon API et eps) ; tête 0,001→0,0005, bloc4 0,0001→0,00005. Définir minima et patience séparément si nécessaire. StepLR : η_e=η0 γ^floor(e/s) selon compteur de pas ; cosine (sans restart) dans horizon t∈[0,T] : η_t=η_min+(η0−η_min)(1+cos(π t/T))/2. Ne pas les empiler sans justification. Les compteurs exacts API et seuils doivent être vérifiés étape 10.

Early stopping : pour minimisation et δ≥0, amélioration stricte si v_e < best−δ ; sinon incrémenter wait, arrêter si wait≥P selon la convention d'exercice. Au premier score fini initialiser best. Exemple val fictive par époque [0,80;0,65;0,64;0,645;0,643], δ=0,01, P=2 ; avec valeurs décimales exactes l'époque 3 est égale à best−δ (0,64), donc non amélioration, époque 4 second échec : arrêt, meilleur 2 ; en pratique préciser tolérance flottante et départage. Si δ=0, meilleur 3 et arrêt après époque 5. Une convention réelle peut séparer sauvegarde de tout meilleur strict et patience sur gain significatif ; si ainsi choisi, le préciser dans `criterion_ref` et ne pas mélanger. `best_model_state=model.state_dict()` seul risque de référencer des tenseurs mutables ; snapshot indépendant (copie sérialisée contrôlée ou clones CPU) au moment de sélection. Un checkpoint « latest » de reprise n'est pas le checkpoint « best » de sélection.

### 4.5 [A] Gradient Accumulation : normalisation par fenêtre

Avec A micro-batches, S_j perte somme et D_j poids total (ou nombre d'exemples), le gradient du lot effectif est ∇(Σ_j S_j / Σ_j D_j). Comme les D_j sont indépendants des poids, on peut : connaître D_total avant backward et faire chaque S_j/D_total, ou accumuler ∇S_j puis diviser gradients une seule fois par D_total avant clipping et step. La deuxième option évite de garder les graphes mais requiert contrôle de finitude, gestion échelle AMP et dtype. Pour lots égaux sans poids, `loss_mean/A` est équivalent si fenêtre complète ; sinon incorrect. Exemple micro-batches B1=8,B2=3 sans poids : gradient moyen exact=(8g1+3g2)/11, pas (g1+g2)/2. Avec w, remplacer 8 et 3 par masses D1,D2. Fenêtre finale incomplète : utiliser D réel, faire l'update si admissible et non vide ; ne pas perdre la dernière observation de validation. Un `step` par fenêtre, pas par micro-batch ; ne pas cumuler les graphes via une somme de tensors attachés sans backward. Gradient Accumulation ne rend pas BN/Dropout ou arrondis identiques à un grand batch réel ; l'équivalence mathématique suppose indépendance entre exemples, mêmes paramètres et objectif, hors effets de batch/stochastiques. AdamW moments et decay ne s'appliquent qu'une fois par update effectif.

### 4.6 [A] AMP : échelle numérique, pas un changement d'objectif

Autocast sélectionne des dtypes internes compatibles par opération ; l'interface Data reste float32 et cible int64. Pour CUDA float16, GradScaler multiplie la perte par s>0, calcule s∇L puis divise gradients par s avant update. Si non-finite après contrôle, scaler peut sauter le pas et réduire l'échelle ; comptabiliser les updates effectifs. Si GradScaler saute le pas de l’optimiseur, le scheduler piloté par update ne doit pas avancer et le compteur des updates effectifs reste inchangé ; scaler.update() reste nécessaire. Avancer le scheduler uniquement après un pas effectivement exécuté. Ne pas déduire le succès de la valeur de retour de scaler.step() (un optimiseur peut retourner None même en cas de succès) ; la détection du skip doit être vérifiée sur la version et la configuration réelles. Un scheduler par époque suit son protocole distinct. BF16 peut être évalué si matériel/API compatibles ; ne pas supposer que scaling float16 est nécessaire pour BF16 ni que tous les appareils supportent AMP. Loss en précision adéquate (CE sous autocast selon version ; cast logits.float() si protocole le requiert), vérifier finitude. Pour accumulation, même échelle pendant toute fenêtre ; unscale une seule fois après la dernière backward, diviser par D_total si sommes, clip éventuel après unscale et normalisation, puis scaler.step/update. Contrôler aussi les non-finitudes introduites après normalisation/clipping ; ne pas laisser un step invalide. Pour anomalie répétée, arrêter, revoir LR/precision/data, pas de substitution silencieuse. Les exemples suivants ne fixent aucun type AMP opérationnel.

## 5. Dimensions et paramètres utiles au fine-tuning

| Objet | Forme / type | Commentaire |
|---|---|---|
| x CPU puis device | [B,3,224,224] float32 | frontière contractuelle, B variable |
| y | [B] int64 | classe confirmée, 0≤y<K |
| sortie transition3 | [B,512,7,7] | frontière du dernier bloc |
| sortie denseblock4/norm5 | [B,1024,7,7] | concaténations de G06 |
| h GAP/flatten | [B,1024] | classifier in_features |
| W,b | [K,1024], [K] | 1025K paramètres |
| logits z | [B,K] | flottants, pas de squeeze B=1 |
| poids classe | [K] flottant | même ordre que mapping |
| pertes non réduites | [B] | somme/mean scalaire [] |
| dW,db,m,v | mêmes formes que paramètres associés | gradient uniquement pour trainables, buffers non optimisés |

K=3 reste une hypothèse illustrative. Avec B=16 : transition3 16×512×7×7=401408 valeurs, 1 605 632 octets =1,53125 Mio fp32 ; sortie bloc4 802816 valeurs=3,0625 Mio ; GAP 16384 valeurs=65536 octets=64 Kio ; logits 48 valeurs=192 octets fp32 ; y 128 octets. Ces tailles de tenseurs isolés ne sont pas le pic d'activation. Entrée B=16=9,1875 Mio, B=8=4,59375 Mio, B=32=18,375 Mio (G04). Pour N=103 et B=16, 7 batches dont 7 exemples dans dernier ; A=3 donne 3 fenêtres d'updates (48,48,7 exemples) si pas d'updates sautés, aucun drop ; si sampler S≠N, remplacer N par S.

Paramètres : G06 donne backbone=6 953 856, bloc4=2 158 080 (BN affines inclus), norm5=2048 ; total K=3=6 956 931. Bloc4 a 16 couches, Σ C_in=12 032 ; BN affine bloc4 =2×12032+16×256=28 160 paramètres. Convolutions seules=2 129 920. Tableau théorique :

| Politique illustrative | Trainables | Gelés |
|---|---:|---:|
| E2 tête seule | 3 075 | 6 953 856 |
| E3 conv bloc4 + tête, toutes BN fixes | 2 132 995 | 4 823 936 |
| E3 bloc4 avec affines BN + tête, norm5 fixe | 2 161 155 | 4 795 776 |
| E3 bloc4 + norm5 affines + tête | 2 163 203 | 4 793 728 |
| Dégel complet [A, non MVP] | 6 956 931 | 0 |

Les modes BN train/eval ne changent pas le nombre de trainables tant que requires_grad est identique ; buffers exclus du total. Vérification future de ces nombres par version effective. CNN illustratif G05 : 23584+65K=23779 si K=3, tous entraînables E1, à recalculer pour profil approuvé. La faible proportion de trainables E2 ne veut pas dire que le calcul forward est négligeable.

## 6. Technologies, versions et candidats d'hyperparamètres

Python 3.12 de référence, torch/torchvision 2.14.x/0.29.x candidats historiques et repli contrôlé 2.13.x/0.28.x, Python 3.11 seulement si arbitrage approuvé. Aucun lock résolu, aucune garantie de compatibilité. `torch.nn.CrossEntropyLoss`, `torch.optim.AdamW`, `torch.optim.lr_scheduler`, `torch.amp` facultatif, `torch.utils.data` de G04, pytest futur ; pas de MLflow/DVC requis ni nouveau framework. Documentation stable peut être différente du lock futur. AdamW et CE conditionnelle = décisions antérieures ; les valeurs ci-dessous sont des propositions de travail, non gelées. Les statistiques, ratios et choix dépendent des audits et des mesures de capacité ; pas de recherche exhaustive sur val (risque de surajustement à val et délai 14 jours).

| Hyperparamètre / politique | Candidat initial, non imposé | Justification / alternative |
|---|---|---|
| LR E1 | 1e−3, comparer 3e−4 si instable | départ simple CNN random, surveiller courbe val |
| LR E2 tête | 1e−3 (étape 04) ; 3e−4 alternatif | tête aléatoire, plus d'adaptation |
| LR E3 bloc4 / tête | 1e−4 / 1e−3 (étape 04), ou baisser les deux | conserver représentation, nouvelle tête déjà adaptée : 3e−4 candidate |
| AdamW betas/epsilon | (0,9;0,999), 1e−8 (defaults usuels API) | limiter variables, vérifier version et stabilité |
| Weight decay | 1e−2 candidat (default AdamW), alternative 0 ou 1e−4 | contrôler norme et overfit ; à comparer sur val seulement, politique groupes explicite |
| Batch | 16 candidat historique ; 8/4 selon mémoire | taille réelle après mesure, aucun minimum GPU garanti |
| Epochs plafond | 5–15 tête, 5–15 bloc4 à discuter | limite de temps MVP, early stopping si progrès saturé ; ne pas promettre durée |
| Early stopping | patience 3–5 époques, min_delta à définir sur échelle critère | éviter entraînement inutile ; si scheduler, laisser une phase de récupération |
| Scheduler | constant initial ; plateau factor 0,5, patience 1–2 candidats | peu de variantes, documenter min_lr/threshold et ordre |
| Déséquilibre | CE non pondérée puis poids train si audit le justifie | une seule stratégie à la fois, pas de double correction |
| AMP / accumulation | off initial CPU/fixture ; CUDA AMP si compatible, A=2 ou 4 candidat | augmenter taille effective sans dépasser VRAM, vérifier stabilité et équivalence conditionnelle |
| Seed | 42 référence historique | enregistrer valeur réelle, seeds workers ; répétitions si ressources |
| Augmentations | aucune baseline ou liste minimale auditée G03 | ne pas introduire flip/crop destructeur, pas d'augmentation val/test |

Préspécifier budget de variantes par phase, métrique primaire/direction, taille d'échantillon train, règle de départage, seuils techniques et plafond de temps/stockage avec M1/M2 avant exécution. Les hyperparamètres pourront être arrêtés après audits et validation, pas aujourd'hui. Les seuils et méthodes de calibration/abstention sont réservés à G08. Le `TrainingTrace` du contrat IA §10.5 conserve les valeurs effectivement utilisées et la politique ; ne pas recopier ces candidats dans provenance comme résultats.

## 7. Entrées, sorties, contrats et frontière scientifique

| Entrée/Sortie | Règle normative (Data §9, IA §§3–6,8,10) |
|---|---|
| Vue autorisée | attestation train/val §8.2.1 Data authentifiée, hash des octets/row_count, mapping/preprocess/split/class_order, droits, ACL ; M2 ne lit pas manifests globaux |
| Dataset | exactement triplet `(image,target,metadata)` ; image float32 CHW [3,224,224] ; cible scalaire int64 confirmée |
| Metadata | `image_id`, `source`, `dataset_release_id`, `mapping_version`, `split_version`, `preprocess_version`, `split`, strings ; collation listes B ; aucun chemin/hash/patient dans sortie |
| Batch | x [B,3,224,224], y [B] ; B variable, val exhaustif drop_last=False ; y non one-hot |
| Contrôles | version, dtype, shape, finitude, cible dans [0,K), droits, intégrité ; erreur explicite et arrêt, jamais skip/substitution |
| Modèle | CNN / DenseNet121, logits [B,K] ; K=3 uniquement si exclusivité et mapping approuvés ; Softmax hors modèle/CE |
| Preprocessing | partagé `src/pneumovision/inference/preprocessing.py`, recette auditée Data, parité val/test/inférence sur domaine admissible commun ; limites Data/web distinctes ; augmentation train seule ; stats apprises train seule |
| Perte | CE exclusive, pondération candidat sur train, trace complète des choix ; val selon critère préspécifié |
| Résultat d'un run | config privée, état modèle/optimiseur/scheduler/scaler/RNG si reprise, trace best val, epochs/updates, limites ; sous `artifacts/runs/<run_id>/` autorisé |
| Transmission ultérieure M3 | uniquement bundle six fichiers immuable, contrôlé, autorisé G10 ; pas de checkpoint de reprise, données ni secrets |

L'accès aux `image_path`, `source_sha256`, `file_size_bytes` de la vue train/val est réservé à Data/IA habilités pour lecture et intégrité ; jamais exposé via metadata, API/logs publics. Le mapping, le nombre/ordre de classes et la recette restent conditionnels. Rejeter une vue/attestation non conforme plutôt que lire le manifeste global. G08/évaluateur consommera le modèle gelé et protocole d'évaluation ; G09 reçoit le modèle et géométrie autorisés ; G10 exporte avec les schémas du contrat IA, pas de septième fichier. Aucune modification de `release.json` pour ajouter métriques. Distinction entre `preprocess_sha256` (config de recherche) et checksum du snapshot `preprocess.json` exporté ; preuve de parité requise, pas de deuxième recette. Champs JSON normatifs uniquement dans contrats, aucun schéma concurrent ici.

## 8. Chemins exacts du repository et actions

| Chemin | Usage / propriétaire | Action actuelle |
|---|---|---|
| `docs/guides/G07_finetuning_entrainement_multisource.md` | ce guide M2 | AJOUTER |
| `docs/guides/G04_splits_dataset_builder.md` | guide M1 | C01 : appliquer remplacement ciblé local ; conserver le reste |
| `docs/guides/G05_pytorch_cnn_baseline.md` | guide M2 | REMPLACER par original corrigé C02 |
| `docs/guides/G06_densenet121_transfer_learning.md` | guide M2 | REMPLACER par original corrigé C03 |
| `docs/management/revue_conformite_G04_G06.md` | rapport de revue conservé (emplacement recommandé antérieurement) | CONSERVER ; validation consignée STATUS |
| `docs/management/STATUS.md` | suivi | REMPLACER après revue Git |
| `docs/management/DECISIONS.md`, `docs/contracts/data_schema.md`, `docs/contracts/model_contract.md` | références | CONSERVER inchangés |
| `src/pneumovision/training/train.py`, `scripts/train_model.py` | boucle commune E1–E4, orchestration fine M2 | cible future uniquement |
| `src/pneumovision/models/baseline.py`, `src/pneumovision/models/densenet.py` | architectures/gel | cibles G05/G06 |
| `configs/train_baseline.yaml`, `configs/train_densenet.yaml` | configs candidates versionnées | cibles futures |
| `configs/data.yaml`, `configs/labels.yaml`, `configs/preprocess.yaml`, `configs/evaluation.yaml` | références de protocole | cibles futures, aucun changement |
| `src/pneumovision/data/dataset.py`, `src/pneumovision/inference/preprocessing.py` | lecture/recette unique M1/M2 | cibles G03/G04/G10 |
| `notebooks/04_densenet_transfer.ipynb` | support pédagogique privé | cible future, ne pas créer |
| `artifacts/runs/<run_id>/` | entraînement hors ligne / checkpoints privés | ne rien créer maintenant |
| `artifacts/releases/<model_version>/` | bundle G10 | futur, six fichiers exacts |
| `src/pneumovision/evaluation/`, `scripts/evaluate_model.py` | G08, évaluation séparée | NE PAS commencer |
| `tests/models/test_shapes.py`, `tests/models/test_preprocessing.py`, `tests/models/test_artifact.py`, `tests/integration/test_pipeline.py` | tests futurs | ne pas créer |

Les noms « best/latest » désignent des rôles privés, pas de nouveau nom obligatoire de fichier ni remplacement du `model.pth` livré. Aucun ajout de dossier ou de code applicatif aujourd'hui ; le dossier `/mnt/data` contient uniquement des copies documentaires de livrables. Toutes les commandes §12 et fragments §9 sont des supports d'apprentissage, non exécutés.

## 9. Réalisation future en petites sous-étapes (aucune exécutée)

Les blocs ci-dessous sont des fragments explicatifs, avec symboles dépendant d'objets à créer en réalisation ; ils ne forment pas un programme exécutable. L'étudiante explique les entrées/sorties, réalise l'exercice, écrit elle-même une petite partie, puis valide par tests synthétiques avant la suivante. Ne pas importer torch ni créer de code aujourd'hui.

### 9.1 Étape 1 — admission et initialisation

M1 livre vue train/val attestée, mapping/split/preprocess approuvés, droits et identité release. Vérifier authentification, digest/colonnes/versions, ACL sur tests, intégrité des originaux autorisés, absence de fuite connue attestée par évaluateur ; pas de lecture globale. En cas d'échec, arrêt sûr et audit. G04 traite Dataset. M2 choisit la config approuvée E1/E2/E3/E4 et device, sans téléchargement implicite. E2 : G06, acquisition ultérieure autorisée des poids `DenseNet121_Weights.IMAGENET1K_V1`, preuve provenance/URL/version/digest SHA-256 complet vérifié ; aucun transfert revendiqué avec `weights=None`. E3 : charger checkpoint E2 sélectionné, contrôle strict des noms/formes et versions ; E4 parent approuvé. Pas de poids utilisateur ni désérialisation non fiable. Vérifier compatibilité du parent avec classe/recette et chaîne de poids, et créer un nouveau run_id.

### 9.2 Étape 2 — politique de gel et groupes AdamW

Fragment pédagogique pour **le candidat E3 convolutions du dernier bloc + tête, BN toutes gelées**. `model` est le modèle G06 déjà construit et initialisé par checkpoint approuvé ; `nn` désigne torch.nn ; `lr_backbone`, `lr_head` et `wd` sont la config effective validée ultérieurement. Ce fragment est volontairement limité à une politique ; toute variante doit changer explicitement les paramètres, buffers et modes et être vérifiée.

```python
# Fragment de lecture future, non exécuté.
for p in model.parameters():
    p.requires_grad_(False)
    p.grad = None

for module in model.features.denseblock4.modules():
    if isinstance(module, nn.Conv2d):
        for p in module.parameters(recurse=False):
            p.requires_grad_(True)
for p in model.classifier.parameters():
    p.requires_grad_(True)

backbone_params = [p for p in model.features.parameters() if p.requires_grad]
head_params = [p for p in model.classifier.parameters() if p.requires_grad]
# Vérifier liste non vide, couverture et unicité des ids avant construction.
optimizer = torch.optim.AdamW([
    {"params": backbone_params, "lr": lr_backbone},
    {"params": head_params, "lr": lr_head},
], weight_decay=wd)
```

Explication : l'itération initiale gèle tout et efface les anciens gradients ; le choix du dernier bloc ne dégèle pas implicitement norm5 ; la boucle conv ne touche pas les BN. `requires_grad` bool ne garantit pas mode BN. Pour E2, supprimer le dégel bloc4 et le groupe backbone ; pour E1, construire groupes du CNN (tous trainables). Optimiseur de nouveau stage reconstruit après ouverture des paramètres ; si choix de conserver des moments pour la tête, procédure de migration explicite et testée, pas nécessaire au MVP. Ne pas charger état d'optimiseur E2 dans E3 avec groupes incompatibles. Si reprise du même run, reconstruire exactement mêmes groupes dans même ordre avant restaurer l'état optimiseur, scheduler et scaler ; l'initialisation du scheduler doit précéder la restauration des LR selon la version vérifiée. Vérifier que les LR restaurés correspondent à la trace.

Fragment de mode E3, au début de **chaque** phase train :

```python
# Candidat E3 avec toutes les BN fixes : non exécuté.
model.train()
model.features.eval()
model.features.denseblock4.train()
for module in model.features.denseblock4.modules():
    if isinstance(module, nn.BatchNorm2d):
        module.eval()
model.classifier.train()
```

Les blocs antérieurs et norm5 restent eval. Les convolutions du bloc4 reçoivent leurs gradients même si BN eval ; affine gelée car choix de la première boucle, non grâce à eval. Pour E2 : `model.train(); model.features.eval(); model.classifier.train()` ; pas de dernière ligne de dégel. Pour toute validation : `model.eval()` sur modèle entier. Après validation, réappliquer politique train au prochain epoch. Vérifier snapshot des buffers/poids gelés avant et après pas synthétique (pas une mesure aujourd'hui).

### 9.3 Étape 3 — lecture d'un seul batch et loss

La boucle reçoit x `[B,3,224,224]`, y `[B]` et `metadata` dict de listes. Vérifier types et versions **avant** transfert ; pas de cast de labels float pour les faire accepter. `x = x.to(device)` et `y = y.to(device)` ne changent pas shape/dtype ; le modèle et vecteur de poids doivent être sur le même device. Utiliser `torch.nn.CrossEntropyLoss(weight=class_weights, reduction='sum')` pour S, puis D réel ; `class_weights=None` signifie pas de pondération. La validation utilise un critère préspécifié (ici CE non pondérée, candidat). Contrôler logits [B,K] et finitude ; no Softmax. `loss.backward()` reçoit un scalaire. En cas de NaN/Inf : arrêter le run ou appliquer uniquement le mécanisme AMP de skip prévu, journaliser et ne pas supprimer l'exemple. Pas de `loss.item()` avant backward sur l'objet loss lui-même ; `.item()` détache un scalaire de journal. Pour un mini-batch, `.zero_grad(set_to_none=True)` avant backward, pas après et avant step.

### 9.4 Étape 4 — lecture progressive de la boucle P0 (FP32, A=1)

**Fragment d'étude, pas d'implémentation.** Les fonctions de garde représentent les contrôles explicites à écrire/tester plus tard ; elles ne sont pas de nouvelles signatures contractuelles. `apply_training_policy()` applique exactement §9.2 pour le stage effectif. `ce_sum` est la loss somme déjà construite ; `class_weights` est None ou le vecteur vérifié. `check_batch` vérifie aussi split autorisé, versions, cibles et finitude. La somme des pertes est recueillie avant update ; `check_gradients` ne masque aucune non-finitude. Ne pas confondre ce schéma et le futur script `train.py` final.

```python
# Phase train, un epoch conceptuel
apply_training_policy()
num_train, den_train = 0.0, 0.0
for x, y, metadata in train_loader:
    check_batch(x, y, metadata, allowed_split="train")
    x, y = x.to(device), y.to(device)
    optimizer.zero_grad(set_to_none=True)
    z = model(x)
    check_logits(z, y)
    numerator = ce_sum(z, y)
    denominator = (y.numel() if class_weights is None
                   else class_weights[y].sum().item())
    check_finite_positive_denominator(numerator, denominator)
    loss = numerator / denominator
    loss.backward()
    check_gradients(optimizer)
    optimizer.step()
    num_train += numerator.detach().item()
    den_train += denominator
# loss_train = num_train / den_train si den_train > 0 ; sinon arrêt.
```

Compréhension : `num_train` accumule S, `den_train` accumule D, pas les moyennes par batch. La loss utilisée pour gradient correspond à moyenne pondérée sur ce batch ; chaque update optimise le lot courant, la moyenne d'époque n'est pas la dérivée d'un run entier à poids fixes. Sur dataset avec S tirages, dénominateur selon tirages effectivement traités. `optimizer.step()` ne doit jamais être appelé sur modèle en val. Un scheduler par update ne peut être avancé qu'après un update valide ; ici LR constant ou scheduler par époque après val. Si un clip de gradients est approuvé, il se fait avant step après contrôle de finitude, norme/threshold à journaliser et non fixés ici. La boucle valide y avant CE, pas de `ignore_index` pour résoudre des données non admissibles.

### 9.5 Étape 5 — validation exhaustive et sélection

```python
# Fragment de lecture, candidat CE val non pondérée ; non exécuté.
model.eval()
num_val, n_val = 0.0, 0
with torch.no_grad():
    for x, y, metadata in val_loader:
        check_batch(x, y, metadata, allowed_split="val")
        x, y = x.to(device), y.to(device)
        z = model(x)
        check_logits(z, y)
        s = nn.functional.cross_entropy(z.float(), y, reduction="sum")
        check_finite(s)
        num_val += s.item()
        n_val += y.numel()
# val_loss = num_val / n_val si n_val > 0 ; sinon arrêt.
```

La validation utilise `shuffle=False` (ou parcours déterministe équivalent), `drop_last=False`, aucun sampler pondéré, aucun fit de preprocessing, aucun update des buffers. Le dernier lot est compté intégralement. Les valeurs finies ne prouvent pas la validité scientifique. Comparer `n_val` avec le nombre autorisé attendu ; tout manque est erreur, pas skip. Ensuite, selon règle approuvée : décider si meilleur, sauvegarder snapshot indépendant si amélioration, incrémenter patience sinon ; appeler `scheduler.step(val_loss)` après val pour ReduceLROnPlateau seulement, ou scheduler par époque selon sa convention ; écrire le checkpoint de reprise après état scheduler/patience mis à jour. Enregistrer LR avant et après scheduler et epoch choisi, compteur d'updates. Early stopping arrête le run ; restaurer le best réellement sauvegardé (pas le dernier ni un modèle initial non sélectionné). Ne jamais consulter test dans cette boucle. G08 formalisera métriques et tests finaux ; `metric_input=logits`, `scoring=softmax` brut (temperature/calibration_ref null) pour la trace de sélection CE avant calibration. Si CE de validation non publiée dans metrics.json, conserver preuve privée authentifiée selon IA §10.5, sans inventer métrique publique.

### 9.6 Étape 6 [A] — AMP et accumulation (pseudocode précis)

Commencer par le chemin FP32 vérifié ; ne pas activer ces optimisations simultanément au premier test. Candidat accumulation de sommes et normalisation à la fin de fenêtre. Le dessin d'algorithme ci-dessous ne présume ni disponibilité CUDA ni API exacte ; vérifier lock. Les contrôles non-finite doivent empêcher une update invalide y compris après division/clipping. Les états scaler/scheduler sont propres au run et enregistrés.

```text
Pour chaque fenêtre de A micro-batches (dernier peut être plus court) :
  mettre gradients à None, S_total=0, D_total=0
  pour chaque micro-batch admissible :
    forward sous autocast si autorisé, CE en précision adéquate (somme S_j)
    vérifier forme, finitude de logits/perte, D_j positif
    scaler.scale(S_j).backward() si AMP float16, sinon S_j.backward()
    accumuler S_total et D_total détachés
  si fenêtre vide ou D_total invalide : arrêt sûr
  si AMP float16 : scaler.unscale_(optimizer) une seule fois
  contrôler gradients, diviser gradients présents par D_total
  vérifier finitude, clip éventuel et recontrôle
  effectuer pas valide (scaler.step/update si AMP, sinon optimizer.step)
  si non-finite AMP : skip prévu, adapter scaler, tracer, pas de step invalide
  avancer scheduler par update seulement si optimizer.step a effectivement eu lieu
  enregistrer compteurs, LR, pertes agrégées, anomalies
```

Pour AMP, distinguer overflow détecté par GradScaler après unscale (le pas peut être sauté par l'API) et nouvelle anomalie détectée après manipulation : arrêter proprement ou appliquer une procédure de skip validée qui maintient l'état du scaler, ne pas appeler step si gradient invalide. Ne pas déduire l'exécution d'optimizer.step de sa valeur de retour (souvent None) ; instrumenter un compteur de pas réel ou mécanisme compatible documenté et testé. Ne pas utiliser `scaler.update()` au milieu d'une fenêtre. En FP32 une anomalie non finie déclenche arrêt/audit ; jamais `nan_to_num` pour masquer l'erreur. Reporter fenêtres sautées et exemple tirés/updates effectifs ; ne pas dissimuler le problème par une simple moyenne de losses restantes. Val en FP32 candidat pour comparaison stable, sans autocast par défaut ; si protocole différent approuvé, documenter précision et preuve de parité. AMP ne change ni la frontière Data ni les logits runtime float32 du contrat.

### 9.7 Étape 7 — séquence, reprise et livraison future

Après tests de fixtures autorisés, E1 vrai modèle RSNA, E2 tête gelée, E3 dernier bloc, E4 si A admissible. Pas de passage E3 si E2 n'a pas de checkpoint val authentifié ; pas de prétention de transfert si poids indisponibles. Tracer chaque expérience séparément. En cas de dépassement budget, réduire variantes, train, batches, cache/artefacts selon §15 ; ne pas sacrifier test réservé sur scores. Reprendre un run sur même config/version/état (modèle, optimiseur, scheduler, scaler, epoch, patience, meilleurs scores, RNG, sampler, état de données) à frontière d'époque de préférence ; la reprise exacte mid-window est facultative et plus complexe, pas promesse d'identité bit-for-bit. Sauvegarder de façon atomique et contrôler droits/hashes, ne pas garder toutes les époques. Nouveau stage E3 est nouveau run avec parent, pas reprise du même run. Une modification substantielle d'optimiseur ou de données = nouveau run/config tracée. Sélection val puis gel et autorisation d'évaluateur, G08 ; pas de promotion finale en G07. G10 vérifiera parité, export, droits et six fichiers.

## 10. Exercices corrigés (calculs fictifs)

**Exercice 1 — Paramètres E3.** Bloc4=2 158 080 dont 28 160 affines BN, norm5=2048, tête 3075. Toutes BN fixes, quelles valeurs ? **Correction :** trainables=2 158 080−28 160+3075=2 132 995 ; gelés=6 956 931−2 132 995=4 823 936. Si ouvrir affines du bloc4, total trainable 2 161 155 ; ouvrir aussi norm5 donne 2 163 203. Passer BN de eval à train sans ouvrir affine ne change pas le nombre de trainables, mais change les buffers.

**Exercice 2 — Gradient de la tête.** B=2,D=1024,K=3. Donner forme de dZ, dW, db, dH, dU après GAP. **Correction :** [2,3], [3,1024], [3], [2,1024], [2,1024,7,7]. Si dH[0,4]=0,49, chaque position du canal après ReLU a gradient 0,01 avant dérivée ReLU. En E2 le backbone est fixe ; dH ne justifie pas une update.

**Exercice 3 — CE.** Logits fictifs [0,0,0] et cible index 1. **Correction :** p=(1/3,1/3,1/3), ℓ=log 3≈1,0986 ; dZ=(1/3,−2/3,1/3) pour B=1 et CE moyenne. Avec poids cible 5, S=5log3,D=5 donc même CE moyenne et gradient pour cet unique exemple ; le poids modifie le rapport entre exemples d'un lot, pas nécessairement la perte d'un exemple seul après mean.

**Exercice 4 — Perte pondérée par époque.** Lot 1: S1=3,6,D1=5 ; lot 2: S2=0,6,D2=1. **Correction :** moyenne des moyennes=(0,72+0,60)/2=0,66 (incorrect pour objectif global) ; vraie moyenne=(3,6+0,6)/(5+1)=0,70. Sans pondération, utiliser le nombre réel d'exemples par batch. Pour val critère non pondéré ne pas mélanger des S/D pondérés de train.

**Exercice 5 — Class weights.** n=(60,30,10). **Correction :** N=100,K=3, w=(0,5556;1,1111;3,3333). Si n_C=0, formule impossible ; arrêter/admissibilité à revoir, pas epsilon arbitraire pour inventer classe utilisable. `WeightedRandomSampler` utilise poids par **exemple** (pas directement un tableau de K poids), tirages à préciser ; ne pas ajouter CE pondérée sans justification.

**Exercice 6 — AdamW scalaire.** θ0=2, g=0,4, η=0,01, λ=0,1, β1=0,9, β2=0,999. **Correction :** m1=0,04 ; v1=0,00016 ; m_hat=0,4 ; v_hat=0,16 ; θ1≈1,988. Si λ=0, θ1≈1,99. Si g=0 au pas suivant, les moments précédents peuvent produire un update, contrairement à l'idée « gradient zéro = poids inchangé ». `grad=None` exclut le paramètre du pas standard.

**Exercice 7 — LR et scheduler.** η_head=1e−3, η_backbone=1e−4 ; facteur 0,5 appliqué deux fois sans atteindre minima. **Correction :** tête 2,5e−4, backbone 2,5e−5, ratio 10. Un scheduler plateau consomme critère val, pas test ni loss de batch par accident. Si tête et backbone ont des minima différents, ratio peut changer ; journaliser LR de chaque groupe.

**Exercice 8 — Early stopping.** Valeurs [0,80;0,65;0,64;0,645;0,643], δ=0, P=2. **Correction :** meilleur 3 (0,64), époques 4,5 sans amélioration, arrêt 5, restaurer checkpoint 3. Avec δ=0,01 strict, égalité à best−δ ne compte pas : selon convention définie §4.4, meilleur 2, arrêt 4. Valeurs fictives, marge et précision à définir avant réel.

**Exercice 9 — Accumulation.** B1=8, B2=3, gradients moyens scalaires g1=2,g2=−1. **Correction :** gradient fenêtre=(16−3)/11=13/11≈1,182. Moyenne des deux 0,5 incorrecte. Si poids D1=10,D2=6, mêmes gradients moyens, gradient=(20−6)/16=0,875. Diviser somme de gradients par D_total une seule fois. Le nombre d'updates n'est pas le nombre de micro-batches.

**Exercice 10 — Nombre de batches.** N=103, B=16, A=3. **Correction :** ceil(103/16)=7, dernier lot 7 ; 3 updates potentielles (48,48,7) hors skips ; cible dernier [7]. Si val, traiter 103 observations, pas seulement 96. Avec sampler 120 tirages, ceil(120/16)=8, dernier 8, 3 fenêtres ; un epoch représente 120 tirages pas 120 patients uniques.

**Exercice 11 — Mémoire.** B=8 images fp32 et E2 trainables 3075. **Correction :** entrée 4,59375 Mio ; gradients tête 12 300 octets, moments AdamW 24 600 octets (fp32), total gradients+moments 36 900 octets, hors poids, steps et overhead ; modèle total poids=27 827 724 octets (≈26,54 Mio). Activer AMP ne divise pas automatiquement tous ces postes par deux.

**Exercice 12 — BatchNorm.** Backbone `requires_grad=False`, appel `model.train()` et train batch. **Correction :** paramètres gelés mais running_mean/var et compteur peuvent évoluer ; réappliquer `features.eval()` E2 et vérifier invariants. E3 BN eval affine trainable possible si approuvée ; eval ne coupe pas autograd. Validation `no_grad()` sans eval n'empêche pas mise à jour BN.

**Exercice 13 — Multisource.** A=900, B=100, sampler uniforme images. **Correction :** proba B=10% ; pour une masse source 50/50, chaque image A a poids relatif 1/900, chaque B 1/100 (ratio B:A=9), avec remise répétitions possibles ; ne pas prétendre 50% par batch exact ni patient-indépendance améliorée. Vérifier distribution classe×source. Cette stratégie est facultative, pas un arbitrage.

**Exercice 14 — Comparaison E3/E4.** E3 RSNA 1 000 tirages, E4 reprise E3 et 2 000 supplémentaires mixtes, performance val supérieure. **Correction :** constat fictif, effet source non isolé : durée/parent/updates différents ; comparer branches depuis même parent et budget si possible, garder val de référence, rapporter limites. Ne pas consulter test pour choisir.

**Exercice 15 — Promotion.** Plan B, vrai E2 sélectionné sur val, aucun test final. **Correction :** possible demande limited_demo seulement si toutes gates communes et recette de périmètre, droits, intégrité, approbation satisfaits ; pas de complete_mvp B, E1–E3 et test interne/externe requis. Plan C approuvé E1–E3 + test interne mesuré et autres gates : complet périmètre réduit, E4/E5 différées, aucune généralisation externe. Aucune valeur de ces exercices n'est un résultat.

## 11. Questions de maîtrise (auto-évaluation future)

Répondre d'abord sans guide : (1) Pourquoi E2 avant E3 ? (2) Quelle différence entre paramètre et buffer ? (3) Pourquoi réappliquer modes après model.train ? (4) Pourquoi no_grad sur tout backbone bloque E3 ? (5) Donner les formes de dW/db/dH. (6) Dériver ∂CE/∂z pour cible index. (7) Dénominateur CE pondérée mean ? (8) Pourquoi moyenne des moyennes fausse ? (9) Quelles équations d'AdamW et différence Adam+L2 ? (10) Pourquoi LR backbone plus petit ? (11) Différence scheduler/early stopping ? (12) Que sauvegarder pour best et latest ? (13) Comment traiter dernier batch et accumulation partielle ? (14) Pourquoi AMP unscale une fois à la fin ? (15) Pourquoi BN ne simule pas grand batch avec accumulation ? (16) Quelle différence sampler/CE pondérée et stratification ? (17) Comment détecter biais source sans test ? (18) Quelles expériences selon plan ? (19) Qui peut lire test et quand ? (20) Pourquoi seed insuffisante ? (21) Pourquoi le commit export peut différer et comment le prouver ? (22) Pourquoi un poids ImageNet nommé sans preuve ne suffit pas ?

Critère de future maîtrise : résoudre exercices 1–12, expliquer correctement fuite et promotion, proposer une fiche de protocole mono/multi à M1/M2, et décrire sans erreur les propriétés des fragments §9. Correction orale par binôme, puis tests autorisés. Aucun score de maîtrise attesté aujourd'hui, pas de seuil chiffré imposé.

## 12. Commandes futures — Windows CMD, Colab/Kaggle et Docker

Uniquement après validation complète, environnement et droits contrôlés, et implémentation des cibles. Aucun téléchargement ni commande maintenant. Dans Windows CMD, depuis le dépôt réel, avec environnement approuvé actif :

| Commande future | Objectif / sortie attendue | Erreur possible |
|---|---|---|
| `cd /d C:\\chemin\\PneumoVision-AI` | racine réelle du dépôt (adapter chemin) | dossier absent → vérifier Git, pas en créer arbitrairement |
| `python --version` | version effective à comparer au profil approuvé | mauvais env/path → étape 10 |
| `python -m pytest tests/models/test_shapes.py` | tests synthétiques formes/gel/gradients | fichier absent avant réalisation ; versions incompatibles |
| `python -m pytest tests/models/test_preprocessing.py tests/integration/test_pipeline.py` | parité/interface autorisée synthétique | échec → revue recette/ACL, aucune substitution |
| `python scripts/train_model.py --help` | interface du script une fois implémenté ; arguments exacts à définir et documenter alors | script non créé ou config absente |

Ne pas inventer de CLI `--epochs`, `--dataset` ou `--resume` contractuelle avant réalisation. Colab/Kaggle : mêmes tests sur dépôt autorisé et lock/profil compatibles, commandes shell préfixées `!` si en notebook, pas d'upload de données restreintes sans droit spécifique, compte et montages isolés du test, quotas gratuits non garantis, pas de drive public. Ne pas lancer d'acquisition ou d'entraînement depuis ces instructions aujourd'hui. Windows `num_workers=0` point de départ, augmenter seulement sur preuve (G04). Docker Compose web/api est runtime, pas environnement de training ; aucun manifeste ni checkpoint de reprise dans image Docker. G14 traitera service. Ne pas exécuter de commande de test ou de formation à cette étape documentaire.

## 13. Tests futurs, assertions et preuves

Les ID G07-Txx sont identifiants de contrôle pédagogique, pas nouvelles décisions ni fichiers. Les chemins sont cibles existantes prévues ; pas de code ni exécution aujourd'hui. Commencer sur fixtures synthétiques avec `weights=None` seulement pour propriétés techniques après autorisation, puis vrais poids/données autorisés lors de la réalisation. Pour tests numériques, tolérances à fixer en fonction dtype/profil ; invariance des paramètres/buffers gelés exacte si même représentation. Rapports datés : commande réelle, commit, environnement, fixture/protocole, assertion, statut et preuve ou erreur expurgée. Aucun taux de réussite annoncé.

| ID | Fichier cible / responsable | Assertion future |
|---|---|---|
| G07-T01 | test_shapes / M1-M2 | triplet, métadonnées exactes, B=1 et B>1, dernier variable, dtype/shape et finitude |
| G07-T02 | test_shapes / M2 | logits [B,K] bruts, CE reçoit int64, rejet one-hot/float/hors K et mapping non approuvé |
| G07-T03 | test_pipeline / M1-M2 | vue/attestation non authentique, hash/version/permission expirée → arrêt, pas de manifeste global |
| G07-T04 | test_pipeline / M1 | refus ACL train sur tests internes/externes, originaux, caches, logs et audits réservés ; pas de preuve inventée |
| G07-T05 | test_preprocessing / M1-M2 | recette commune val/test/inférence sur domaine commun, deux profils limites distincts, augmentation train seule et contexte/géométrie cohérents |
| G07-T06 | test_shapes / M2 | E2 trainables exactement tête, buffers BN et poids backbone inchangés après pas synthétique |
| G07-T07 | test_shapes / M2 | appel model.train puis politique E2/E3, modules gelés eval, val tout eval ; grad actif uniquement en train |
| G07-T08 | test_shapes / M2 | E3 politique candidate : conv bloc4/tête trainables, norm5 et BN gelées, compte exact ; gradients atteignent dernier bloc sans `detach` |
| G07-T09 | test_shapes / M2 | BN affine trainable + eval variant si approuvé : gradients affines, buffers inchangés ; variant BN train seulement sur train |
| G07-T10 | test_shapes / M2 | aucun ancien grad dans gelés ; groupes disjoints, couverture exacte, LR/decay enregistrés ; optimiser step laisse gelés invariants |
| G07-T11 | test_shapes / M2 | gradient tête et GAP comparés à calcul papier ; AdamW scalaire 1/2 pas, moments/decay et `grad=None` |
| G07-T12 | test_shapes / M2 | CE pondérée sum/mean, dénominateur Σ w_y, valeurs fictives §10 ; rejeter poids invalides/ordre incohérent |
| G07-T13 | test_pipeline / M2 | moyenne d'époque ΣS/ΣD, batch final partiel, val exhaustive sans updates ni buffers modifiés |
| G07-T14 | test_pipeline / M2 | scheduler respecte ordre pas/époque et modes, plateau consomme val seulement ; LR par groupe et minima cohérents |
| G07-T15 | test_pipeline / M2 | early stopping sur série fictive, égalité/delta/patience et meilleur epoch ; snapshot indépendant |
| G07-T16 | test_pipeline / M2 | val vide/NaN/Inf/lecture invalide → arrêt documenté, aucun best fictif ni skip silencieux |
| G07-T17 | test_shapes / M2 [A] | accumulation de sommes, fenêtre incomplète, D_total exact avec poids, comparaison grand batch sur modèle sans effet batch/stochastique |
| G07-T18 | test_pipeline / M2 [A] | AMP compatible : unscale une fois, skip overflow contrôlé, compteur updates et scheduler alignés, pas invalidé après division/clipping |
| G07-T19 | test_pipeline / M1-M2 | sampler pondéré uniquement train, poids calculés train, source×classe autorisée, S réel tracé, val exhaustive |
| G07-T20 | test_pipeline / M1-M2 | E4 uniquement plan A admissible, même val de référence, parent et budget de comparaison tracés, pas de VinDr en développement |
| G07-T21 | test_artifact / M2 | checkpoint best val indépendant de latest, parent E2 vérifié pour E3, reprise états RNG/optim/scheduler/scaler sur frontière définie |
| G07-T22 | test_artifact / M2-M3 | traçabilité training_code_commit/export_code_commit et preuve parité future, droits, empreintes, six fichiers exacts à G10 |
| G07-T23 | test_pipeline / M1-M2 | gate promotion selon IA §12.1.1, E5 évaluation séparée, pas de prétention de complet A/B si externe non mesuré |
| G07-T24 | revue stockage/profil / tous | mesure future pic RAM/VRAM et temps, limites par poste, preuve CPU et GPU admissible, repli sans abandon automatique de test |

Les tests AMP conditionnels sont différés si environnement non compatible et AMP désactivé ; ne pas les marquer réussis par défaut. Tests d'intégration sécurité et preuve d'ACL doivent être réalisés sous identité réelle et séparée, pas avec un simple filtre. Renvoyer à MC01–MC38 du contrat IA, DC19–DC20 Data, S01–S28 G04 ; le présent tableau enrichit le futur plan pédagogique sans changer leurs exigences. G08 détaillera les tests de métriques, pas exécutés ici.

## 14. Erreurs fréquentes, causes et correctifs futurs

| Symptôme | Cause plausible | Action sûre |
|---|---|---|
| Loss n'évolue pas | LR, tous gelés, mauvais groupes, no_grad autour bloc4, labels incohérents | vérifier droits/labels et gradients, forme, groupes, LR sur train/val ; pas test |
| E2 BN modifiée | model.train a remis BN en train | réappliquer features.eval et tester buffers |
| Paramètre gelé change | ancien grad, optimiseur incorrect | nettoyer grad=None et reconstruire groupes ; invalider run si modification |
| E3 gradient None sur bloc4 | detach/no_grad ou pas de requires_grad | vérifier chemin autograd et paramètres, pas forcer gradients fictifs |
| CUDA OOM | activations, batch, états AdamW, copies/graphes retenus | réduire batch/worker, mesurer, AMP/accumulation si admissible, CPU en secours |
| RAM croît à chaque batch | append(logits) avec graphe, cache/worker | détacher agrégats, libérer références, borner cache et workers |
| Loss NaN/Inf | inputs invalides, dtype/AMP, LR, overflow | arrêt/audit ou skip AMP contrôlé, aucun nan_to_num/label de secours |
| Loss pondérée incohérente | D=B au lieu de somme poids, moyenne des batches | utiliser S/D, compte réel et comparaison commune |
| Loss différente avec accumulation | fenêtre partielle, double division, BN/stochastique | normalisation exacte, tester cas sans BN/stochastique |
| Val anormalement bonne | fuite patient/source ou test visible | arrêter revendication, audit M1 ; jamais optimiser sur score réservé |
| `load_state_dict` mismatch | mauvais K/architecture/version, groups différents | vérifier config/parent, refus strict ; pas `strict=False` silencieux |
| LR différent après reprise | scheduler/optim states mal ordonnés | restaurer état complet compatible et vérifier LR/compteur |
| Scaler skip avec scheduler avancé | confusion update/batch | compter steps réels, corriger politique, documenter anomalies |
| Temps très long | CPU/IO/VRAM, quotas | mesurer, réduire recherche et train raisonnablement, conserver externe admissible |
| Label absent | groupe rare, mapping ambigu | revoir audit/critères avant gel, ne pas importer test, pas de poids infini |

## 15. Optimisation stockage, RAM, CPU et GPU — estimations non mesurées

**0 DH cible, 100 Go maximum cible** ; enveloppes validées, pas des consommations : Bronze/archives 65 Go, manifestes/audits 3 Go, cache 7 Go, checkpoints/artefacts IA 7 Go, Python/environnements 8 Go, Docker 7 Go, réserve 3 Go. Respecter chaque poste ; pas de réallocation sans accord. 80 Go revue, 90 Go blocage copies non essentielles, 100 Go arrêt nouveaux ajouts. Mesurer pic extraction/temporaires, couches Docker, espace libre hors projet ; pas de duplication physique Silver/Gold, pas de duplication train/cloud automatique. G02/G04 contrôlent droit et cache. Les estimations ci-dessous utilisent Mio=2^20 octets, Go budget en décimal.

### 15.1 Paramètres et états AdamW

Pour P_total paramètres fp32, poids 4P_total octets. Pour P_trainables, gradients fp32 4P_trainables, deux moments AdamW 8P_trainables, hors steps/overhead, allocations intermédiaires, éventuelles copies master/optimizer flags et buffers. Exemple K=3, total 6 956 931 → poids 27 827 724 octets≈26,54 Mio. E2 3075 trainables : gradients+moments 36 900 octets≈0,0352 Mio ; E3 conv bloc4+tête 2 132 995 → 25 595 940 octets≈24,41 Mio ; tout dégelé → 83 483 172 octets≈79,61 Mio. Ces chiffres **ne sont pas VRAM totale**, ne comprennent pas les BN buffers, activations, graphes, workspace CUDA, allocator, données, transferts et cache. Optimiseur foreach/fused/precision peuvent modifier pics. E2 réduit gradients/activations gardées, forward backbone reste coûteux. Paramètres gelés doivent rester disponibles pour forward.

### 15.2 Choix progressif des ressources

- CPU d'abord pour fixtures/petit test autorisé, puis GPU local admissible après profil ; Colab/Kaggle seulement droits, quotas, isolation et environnement vérifiés. Pas de GPU payant ni abonnement sans accord. Pas de minimum VRAM garanti ; les estimations 8–12 Go pour tenter fine-tuning dans étape 04 ne sont pas des mesures ni exigence.
- Ajuster batch 16 candidat vers 8/4 si nécessaire, contrôler dernier lot ; réduire nombre de variantes et epochs plafond, choisir E2 puis E3 dernier bloc, éviter dégel complet. Ne pas réduire résolution 224² sans avenant interface. Pour faible VRAM, AMP ou accumulation conditionnelles ; distinguer effective batch des stats BN. Activation checkpointing [A] échange calcul contre mémoire, à étudier seulement après mesure (compatibilité avec BN/état et reproductibilité) ; pas imposé. Ne pas mettre les images GPU depuis DataLoader workers.
- Windows `num_workers=0` point de départ ; mesurer CPU/RAM/I/O, augmenter progressivement ; `pin_memory` GPU conditionnel ; ne pas précharger tous les pixels, cache déterministe borné à 7 Go (domaine d'accès, digest/version, pas augmentation cachée). Pas de cache features global obligatoire ; éventuel cache E2 sur train/val autorisés seulement si preuve de validité, droits et quota (augmentation/poids/recette/BN affectent identité), éviter duplication.
- Checkpoints : garder best val et dernier de reprise si utile, avec écritures temporaires comptées ; purger seulement après vérification et politique de conservation, préserver parent/provenance et artefacts requis. Pas de sauvegarde de chaque epoch par défaut ; pas de dataset dans `artifacts/runs`. Six fichiers de release immuables G10 ; aucune septième pièce imposée. Le cache de poids doit être comptabilisé dans le poste approprié selon revue budget. Ne pas lancer prune Docker global.

### 15.3 Plan de mesure futur

Relever OS, lock, device/driver/CUDA, profil, batch effectif et micro-batch, workers, modèle/politique BN, dtype et AMP, temps décodage/lot/epoch, débit images traitées, pic RSS, CUDA max_memory_allocated et reserved si disponible (différents), occupation stockage réelle incluant checkpoints temporaires, nombre updates et anomalies. Distinguer warm-up et mesure, synchronisation GPU si chronométrage ; documenter contexte, pas de comparaison de durée sans mêmes conditions. Mesurer budget avant lancement long. Toutes ces valeurs restent inconnues. Si insuffisance, d'abord adapter train, batch, modèle retenu dans cadre validé, diminuer variantes et cache ; conserver test externe admissible, le parcourir par petits lots si nécessaire. Tout repli A/B/C exige gates et accord ; voir §18, C01. Le CPU lent ne prouve pas une incompatibilité scientifique de l'externe.

## 16. Sécurité, droits, biais, reproductibilité et limites

[E] M1 vérifie droits source/release/action/utilisateur et conditions cloud/poids/dérivés ; M2 vérifie poids nommés authentifiés, URL/version/digest SHA-256 complet lors d'acquisition autorisée et empreinte fournisseur si disponible ; si preuve insuffisante, aucun vrai transfert. M3 ne reçoit que bundle et agrégats/exemples autorisés. Pas de données cliniques réelles, identifiants, chemins, secrets, images ou logs réservés dans Git, ChatGPT, notebook public ou Docker. Pas d'upload de poids utilisateur, chargement sûr state_dict et `weights_only=True` lorsque compatible selon IA ; hash ne prouve pas origine. Accès test effectif par ACL/montages distincts, aucun usage EDA, BN, calibrage, tuning ou préentraînement. Arrêt si suspicion de fuite, revue et nouvelle version/test vierge si nécessaire. Pas de diagnostic, pas de pneumonie confirmée via label cible, scores softmax non cliniques, Grad-CAM non localisation validée.

[E] Fiche privée de run (liste pédagogique, pas un nouveau schéma contractuel) :

| Champ à tracer | Raison / source |
|---|---|
| run_id, experiment_id E1–E4, plan, parent checkpoint et chaîne ImageNet | identité, comparaisons, IA §8/10.5 ; E5 jamais run d'entraînement |
| training_code_commit exact, état arbre et preuve si reconstruction, locks/env réel, device/OS/driver | reproductibilité ; export_code_commit et environnement export distincts au G10, preuve parité si différents |
| release Data, view_id et digest autorisés, attestation, versions mapping/split/preprocess et class_order | liaison aux vues approuvées, aucune empreinte globale/test |
| configs réelles et digests, architecture et init, trainables effectifs, modules et politique BN | reconstruire protocole, parents et buffers |
| seed Python/NumPy/torch, DataLoader generator et workers, ordre stable, sampler/augmentation, déterminisme | limiter variabilité ; ne pas promettre identité interversion/machine |
| optimiseur, groupes, LR/decay et scheduler, critères/epoch, batch et A, précision/scaler, nombre d'updates, compteurs skips | état effectif, reprise et coût ; choix validés avant exécution |
| loss train (S,D), val primaire/trace de sélection, epochs réalisées, meilleur et latest, date UTC, preuve intégrité | selection sur val ; préserver best indépendant et états de reprise |
| droits, approbations, limitations, mesures réelles ressources et anomalies | promotion future et limites de revendication |

La seed 42 est historique et candidate. `random.seed`, `numpy` RNG, `torch.manual_seed`, generator explicite et init workers (seed worker vers bibliothèques) sont notions à appliquer plus tard ; si NumPy Generator distinct, seed propre ; enregistrer versions, algorithmes déterministes et éventuelles erreurs/opérations non déterministes ; déterminisme peut coûter performance. Reprise : état RNG Python/NumPy/torch CPU/CUDA, generator/sampler, epoch, policy, optimizer/scheduler/scaler et patience ; sauvegarde fin d'époque préférable. Pas de garantie bit-à-bit interplateformes. Un commit Git seul ne suffit pas si arbre sale : tracer diff privé et rattacher exactement code exécuté avec preuve authentifiée/reconstruction approuvée selon IA §10.5, ne jamais remplacer rétroactivement commit réel par ultérieur. Les références de provenance de release doivent être opaques et partageables ; pas de view_row_count/digest test/global, patients ou chemins privés. `training_code_commit` et `export_code_commit` restent distincts même si égaux ; aucun export aujourd'hui.

[A] Risque surapprentissage validation par répétition de nombreux runs : limiter recherche, tracer toutes tentatives, protocole commun, variations préspécifiées. Résultats par source/projection et classes, calibration, IC/effets de distribution réservés à G08. Plus de données, plus de trainables ou plus de mémoire ne garantissent aucune amélioration. Les droits, indépendance patient, mapping, recettes, modèles, scores et ressources réelles restent non démontrés.

## 17. Livrables et critères d'acceptation

**Documentaire aujourd'hui :** guide complet 20 rubriques, calculs, exercices, fragments de lecture, ressources officielles vérifiées, tests futurs et prompt G08. **Opérationnel futur après gates :** M2 livre expériences admissibles E1–E3 (E4 si plan A), preuves de sélection uniquement val, configurations et checkpoints privés contrôlés, traces d'optimisation/ressources, protocole gelé pour évaluateur G08. M1 valide conformité Data/indépendance, M3 interface/artefacts autorisés et capacité. Le guide ne constitue ni un modèle livré ni un Go scientifique. Critères à vérifier lors de la revue documentaire, puis preuves techniques futures associées :

| ID | Critère documentaire | Responsable / preuve future |
|---|---|---|
| G07-AC01 | Respect Data V1.1, métadonnées, vues et séparation réservée | M1/M2, T01–T04 |
| G07-AC02 | Recette auditée, parité et deux profils, train seul augmenté | M1/M2, T05 |
| G07-AC03 | E2 gel complet backbone/BN et E3 dernier bloc traçable | M2, T06–T10 |
| G07-AC04 | Formules gradient, AdamW et dimensions exactes | M2, T11 |
| G07-AC05 | CE pondérée, poids sur train, agrégation exacte | M2/M1, T12–T13 |
| G07-AC06 | LR groupes, scheduler/arrêt et sélection val | M2, T14–T16 |
| G07-AC07 | AMP/accumulation conditionnels corrects | M2, T17–T18 si utilisés |
| G07-AC08 | Multisource comparable, biais et plans, aucun usage test | M1/M2, T19–T20 |
| G07-AC09 | Checkpoint best/latest, parent et reprise distincts | M2, T21 |
| G07-AC10 | Traçabilité commits, droits et promotion | M2/M3, T22–T23 |
| G07-AC11 | Budget, CPU/GPU et repli responsable | Tous, T24 |
| G07-AC12 | P0/P1, exercices corrigés, aucun choix scientifique figé, 20 rubriques | Porteuse / revue des documents |

Le guide est soumis à validation de la porteuse ; accord individuel des autres membres à consigner. La revue de G04–G06 a été validée, C01 approuvée mais intégration locale à confirmer (blocage d'export brut) ; C02/C03 fournies. Les deux contrats et décisions n'ont pas été modifiés. Pas de modification non approuvée d'un contrat ou changement de classe. En réalisation, une preuve réelle est indispensable pour chaque critère ; un exemple synthétique ne remplace ni accès ni audit de labels ni évaluation scientifique.

## 18. Plans A/B/C, replis et priorités

| Plan approuvé ultérieurement | Entraînement | Évaluations exigées pour complete_mvp selon IA §12.1.1 |
|---|---|---|
| A prioritaire [C] | RSNA + complément compatible approuvé (CheXpert candidat) ; E1–E3 RSNA puis E4 multisource | val réelle, test_internal et E5 externe indépendant admissible après gel, E1–E4 achevées ; comparaison préspécifiée |
| B [C] | RSNA seul si complément échoue mais externe admissible ; E1–E3 | val réelle, test interne et E5 externe requis, E4 reportée ; pas de revendication multisource |
| C repli [C] | RSNA seul, externe impossible à temps après alternatives, E1–E3 | val réelle, test_internal groupé ; E4/E5 différées, motif et approbation ; complet uniquement dans périmètre réduit accepté, généralisation externe non évaluée |

Plan A alternatives conservées selon 03 et IA §8 : PadChest (complément OU externe, jamais les deux), PadChest-GR priorité d'étude si CheXpert incompatible mais parent PadChest non indépendant ; REFLACX accès images parentes MIMIC-CXR obligatoire, MIMIC-CXR-JPG faible priorité sans réannotation, CANDID-PTX exploratoire, Shenzhen/Montgomery No-Go pour cible généraliste sans nouveau protocole. Externe VinDr de préférence et intégralement hors développement (test officiel consensus candidat), PadChest remplacement externe conditionnel ; MIMIC externe nécessite nouvelle décision. VinDr ne peut devenir complément qu'après nouvelle approbation explicite et réservation préalable d'un autre externe compatible. NIH non indépendant de RSNA ; dérivés et parents non indépendants. Aucun rôle ni volume garanti. Gates droits, mapping, groupes/indépendance, qualité, budget, capacité et sécurité vérifiés avant plan opérationnel. A→B si complément non admissible/irréalisable mais externe admissible ; A/B→C seulement si aucune externe admissible à temps après alternatives, preuves et accord d'équipe avant gel. Jamais sur résultats du test. RSNA non admissible → arrêt expérimental et fixtures techniques uniquement, MVP IA incomplet. Ne pas faire passer un mock pour un vrai modèle.

`limited_demo` : au moins un vrai modèle admissible entraîné et validation réelle selon protocole, toutes gates communes, droits et recette du périmètre réellement démontré ; tests finaux/expériences peuvent rester différés/non évalués selon contrat, limites visibles, pas de performance finale ni de MVP complet revendiqué. `complete_mvp` : exigences du plan ci-dessus + autres gates techniques, sécurité, provenance, droits, preuves et approbations. La promotion n'autorise pas à elle seule publication/cloud ; inconnus juridiques bloquent l'usage. Une nouvelle release immuable est nécessaire pour changer promotion/mesures, pas éditer fichiers gelés. Aucun niveau de promotion accordé aujourd'hui. Évaluation réservée à G08, export G10.

P0 : E1–E3, entraînement CE exclusive AdamW, gel contrôlé, sélection val, traçabilité, test interne futur, E4/E5 si plan admissible. P1/A : scheduler alternatif, analyse de sensibilité, sampler sophistiqué, répétitions seeds, AMP/accumulation/clip si utile ; calibration/abstention G08. P2 : fine-tuning complet extensif, architecture supplémentaire, MLflow/DVC non obligatoires, autre tâche/multilabel sans avenant interdite. Protéger délai 14 jours et budget sans masquer écart scientifique.

## 19. Ressources officielles vérifiées — 28 novembre 2026

Recherche documentaire sur sources PyTorch officielles, pages/résumés de référence consultés le 28/11/2026. Les extraits ont permis de vérifier les thèmes et comportements ci-dessous ; aucun test d'API, installation ni téléchargement de poids. Les pages stable consultées affichent parfois 2.15, main ou anciennes révisions ; cela ne modifie pas la paire candidate du projet et ne prouve pas disponibilité de versions. Vérifier la documentation de la version effectivement verrouillée à l'étape 10. Les durées et programme détaillé seront fixés aux étapes 7–8. Pour ne pas recopier G05/G06, lire seulement passages ciblés.

| Priorité | Ressource officielle et lien direct | Passage à étudier / vérifié documentairement |
|---|---|---|
| P0 | [Transfer Learning for Computer Vision — PyTorch](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html) | Finetuning et fixed feature extractor ; exemple ResNet, ne pas copier ses choix pour DenseNet ni télécharger maintenant |
| P0 | [Autograd mechanics](https://docs.pytorch.org/docs/stable/notes/autograd.html) | requires_grad, grad modes, indépendance eval/train, accumulation |
| P0 | [BatchNorm2d](https://docs.pytorch.org/docs/stable/generated/torch.nn.modules.batchnorm.BatchNorm2d.html) | affine, running statistics, track_running_stats ; comportement train/eval |
| P0 | [AdamW](https://docs.pytorch.org/docs/main/generated/torch.optim.AdamW.html) | algorithme, groupes, hyperparamètres et decay découplé ; main consulté, vérifier lock |
| P0 | [torch.optim](https://docs.pytorch.org/docs/stable/optim.html) | per-parameter options, scheduler après optimizer update, états |
| P0 | [CrossEntropyLoss](https://docs.pytorch.org/docs/stable/generated/torch.nn.CrossEntropyLoss.html) | logits, target indices, weight et réduction mean/sum |
| P0/C | [ReduceLROnPlateau](https://docs.pytorch.org/docs/stable/generated/torch.optim.lr_scheduler.ReduceLROnPlateau.html) | mode, factor, patience, minima de groupes et métrique val |
| A | [StepLR](https://docs.pytorch.org/docs/stable/generated/torch.optim.lr_scheduler.StepLR.html) | step_size/gamma et compteur |
| A | [CosineAnnealingLR](https://docs.pytorch.org/docs/stable/generated/torch.optim.lr_scheduler.CosineAnnealingLR.html) | T_max et eta_min, pas de restart implicite |
| A | [Automatic Mixed Precision examples](https://docs.pytorch.org/docs/stable/notes/amp_examples.html) | gradient scaling, unscale/clip et accumulation, échelle constante par fenêtre |
| A | [AMP recipe](https://docs.pytorch.org/tutorials/recipes/recipes/amp_recipe.html) | autocast/GradScaler, étape effective et limites de compatibilité |
| P0 | [torch.utils.data](https://docs.pytorch.org/docs/stable/data.html?highlight=weight) | DataLoader, WeightedRandomSampler, workers et RNG ; G04 reste référence Data |
| P0 | [Saving and Loading Models](https://docs.pytorch.org/tutorials/beginner/saving_loading_models.html) | state_dict, best_state indépendant, checkpoint de reprise ; appliquer règles de sûreté IA, pas l'exemple de désérialisation legacy |

La note [Reproducibility](https://docs.pytorch.org/docs/stable/notes/randomness.html) est un renvoi officiel utile à relire pour déterminisme et seeds ; aucune page de fond de cette note n'a été retournée par la recherche de cette session, donc ne pas compter comme vérifiée intégralement. Les comportements RNG des workers ont été confirmés via documentation DataLoader. Les références scientifiques de sources médicales et les droits sont ceux déjà vérifiés aux étapes 03/G02 ; aucune nouvelle autorisation réelle obtenue. Les formules et exercices sont développements pédagogiques originaux, pas résultats d'article ni benchmarks. G08 traitera ressources métriques/calibration/validation externe.

## 20. Prompt exact pour la future session d'apprentissage et réalisation G07

> Après validation complète de la préparation et des accès, accompagne M2 dans G07 avec M1 en co-revue Data et M3 pour l'intégration future. Respecte les 38 décisions, contrats Data et IA V1.1, G01–G06 corrigés, G07 et le profil environnement vérifié. Commence par des calculs papier sur gradients, CE pondérée, AdamW, gel/BN, LR et mémoire ; pose des questions de maîtrise et corrige mes exercices. Puis avance bloc par bloc : contrôles de la vue train/val attestée, politiques E2/E3 et groupes optimiseur, tests synthétiques autorisés, une boucle FP32 train/val et sélection, scheduler/early stopping, AMP/accumulation seulement si nécessaires et vérifiés, protocole E1–E4 approuvé et reproductibilité. Explique chaque variable, forme, commande Windows/Colab/Kaggle, erreur et test, ne donne pas tout le code d'un coup. Avant toute expérience réelle, vérifie audits, droit, mapping exclusif, ordre classes, recette, isolation test, capacité et accord. Aucun accès test réservé pour optimiser, aucun score inventé. Valide chaque sous-étape, enregistre les vraies preuves, checkpoints privés et traces. G08 évaluera selon protocole gelé ; ne modifie pas les contrats ou décisions sans accord. Termine par bilan fichiers, tests réellement exécutés/non exécutés, limites et prochaine action.

---

## Bilan documentaire S6.9 et progression

- Revue G04–G06 définitivement validée par la porteuse, C01–C03 approuvées. C02/C03 appliquées uniquement aux passages des fichiers originaux G05/G06 ; C01 fournie comme remplacement exact §15 à appliquer dans G04 local, fichier brut original non exportable malgré accès au texte. Ne pas écraser l'original par une reconstruction incomplète ; réimporter copie corrigée. Revue validée, réalisation de C01 locale non attestée.
- G07 V1.0 rédigé, en attente de validation. Index 1/1 validé ; guides 7/15 rédigés, 6/15 validés ; contrats 2/3 rédigés et validés ; total 10/19 rédigés, 9/19 validés. Préparation globale 5/11 validées hors étape 0. Revue n'est pas un vingtième livrable. G08 non commencé.
- Fichiers : G05/G06 corrigés, G07 ajouté, STATUS complet actualisé, fiche C01 de remplacement local. Contrats et DECISIONS inchangés ; aucun changement Git réel. Vérifications documentaires : copies sources, cohérence chemins/formules, recherche officielle PyTorch. Aucun test technique, installation, acquisition, implémentation, exécution PyTorch, mesure ou entraînement.
- Points ouverts : C01 locale et comparaison Git, accords individuels équipe, droits, mapping/exclusivité, recette, groupes et indépendance, isolation réelle, plan, capacité et locks, choix hyperparamètres, preuve d'empreinte poids, règles comparatives et critère val à ratifier avec G08 avant exécution. Aucun Go opérationnel. Contrôle étape 10, audit 11, confirmation J1.

### Prompt suivant — uniquement après validation explicite de G07

> Je valide explicitement `docs/guides/G07_finetuning_entrainement_multisource.md` V1.0 sur le plan documentaire. Confirme l'intégration de C01 dans G04 si je fournis la copie locale corrigée ; conserve G05/G06 corrigés et ne recrée pas les guides conformes. Fournis G07 final validé. Prépare uniquement S6.10 — `docs/guides/G08_metriques_calibration_validation_externe.md`. Consulte les 38 décisions, étapes 01–05, index V1.1, contrats Data et IA V1.1, G01–G07, revue G04–G06 et STATUS complet. Respecte les 20 rubriques. Approfondis confusion matrix, accuracy, précision, rappel, spécificité, macro/micro/weighted F1, ROC-AUC OVR si définissable, courbes, cas classes absentes, effectifs et IC/biais, métriques par source et comparabilité, scoring brut/calibré, température et abstention P1 ajustées sur val uniquement, protocole d'évaluation interne/externe gelé E5 et A/B/C, critères de sélection sur val sans optimisation des tests, niveaux de promotion IA, formes et exercices corrigés. Évite de répéter G07, ne fige pas seuils/calibration ni mapping sans preuves. Fournis ressources officielles vérifiées, guide complet téléchargeable, critères, limites, STATUS complet avec historique et prompt G09. DECISIONS et contrats inchangés sauf avenant explicitement approuvé. Aucune installation, acquisition, implémentation, exécution technique ou entraînement ; attends ma validation de G08 avant G09.


### Journal de validation finale — 28 novembre 2026

G07 V1.0 validé définitivement par la porteuse. Précision approuvée §4.6 : scheduler par update et compteur effectif ne progressent pas si GradScaler saute le pas ; scaler.update() reste requis. Aucun autre contenu pédagogique changé. C01 dans G04 : application annoncée par la porteuse, fichier corrigé non retrouvé parmi les sources accessibles, vérification ouverte. G05/G06 corrigés conservés. Aucun test technique exécuté.

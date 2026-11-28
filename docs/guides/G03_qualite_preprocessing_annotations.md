# G03 — Qualité des données, preprocessing et harmonisation des annotations

**Version : V1.0 — finale validée explicitement sur le plan documentaire**  
**Chemin :** `docs/guides/G03_qualite_preprocessing_annotations.md` · S6.4 · 27 novembre 2026.  
**Pilote :** M1 ; revue scientifique M2, sécurité M3. **Prérequis contractuel :** `docs/contracts/data_schema.md` V1.1 validé par la porteuse du projet ; revue individuelle de l'équipe encore à consigner.  
**Références :** index 06 V1.1, G01/G02 V1.0 validés, conception 01 V1.1, architecture 02, catalogue 03, solutions 04, structure 05, 38 décisions. Les conventions normatives sont celles du contrat Data §§3–9 ; ce guide ne les remplace pas. [E] essentiel ; [A] approfondissement facultatif. Toutes les valeurs d'exercice sont fictives et calculées sur papier. Aucun traitement réel, test, installation, téléchargement ni implémentation.

## 1. Objectifs et acquis mesurables

À la fin de la future session, savoir distinguer intégrité, admissibilité scientifique, qualité technique et validité d'un label ; lire une fiche QA ; expliquer les transformations de pixels et calculer leurs sorties ; identifier les risques de fuite ; produire conceptuellement une révision Silver conforme ; justifier une exclusion sans inventer de catégorie. Savoir expliquer à M2 la recette candidate et à M3 pourquoi l'affichage n'est pas le preprocessing. P0 : contrôles, traçabilité, mapping audité ; [A] comparaison de méthodes avancées seulement sur développement. Pas de diagnostic ni d'assurance de qualité clinique.

## 2. Prérequis et dépendances

G01 §§3–5 : format, AP/PA, bits, polarité, mémoire ; G02 §§3,9 : droits par usage, acquisition et inventaire ; contrat Data §§4–7 : champs, types et décisions d'admission. Prérequis mathématiques : moyenne, variance, matrice, coordonnées. G04 consommera Silver pour le groupement/split et Gold ; G05–G07 consommeront les tenseurs et le mapping audité ; G09/G10 réutiliseront la géométrie et la recette. Aucune nécessité d'un modèle entraîné ou d'un contrat IA déjà validé pour rédiger G03. Le contrat IA fixera ensuite les détails partagés. Aucun seuil qualité, recette finale, ratio de split, ordre de classe ou plan opérationnel décidé ici.

## 3. Concepts théoriques progressifs

### 3.1 [E] Quatre questions avant d'utiliser une image

1. Ai-je le droit de lire les pixels et les annotations pour cet usage, dans cet environnement ? (G02, contrat §5.) 2. Le fichier est-il intact et décodable sans dépasser les limites ? 3. Appartient-il à la population et au protocole définis ? 4. Son annotation permet-elle une cible comparable ? Une image techniquement lisible peut être inadmissible ; une image admissible peut ne pas avoir de label exploitable. Une image avec label confirmé peut avoir un défaut technique. Ne jamais confondre ces axes.

| Contrôle futur | Observation | Action / trace contractuelle |
|---|---|---|
| Droit actuel, taille, SHA-256, chemin | fichier modifié, droit expiré, traversal | arrêt avant lecture, audit privé ; `rights_not_established` si conservation autorisée |
| Format et décodage bornés | extension fausse, codec absent, tableau incohérent | `format_unsupported` / `decode_error`, `quality_status=fail` si échec établi |
| Dimensions, frames, canaux, bits | taille impossible, multiframe, mode inattendu | `invalid_dimensions` / `multiframe_unsupported` ; pas de conversion improvisée |
| Projection et population | AP/PA attestées, autre/inconnue, adulte/non adulte/inconnu | `projection_ineligible`, `age_ineligible`, `age_unknown` selon preuve ; pas d'inférence d'âge depuis pixels |
| Contenu | image constante, saturation, zones manquantes, orientation douteuse, artefacts, texte incrusté | revue autorisée, `quality_status=review` ou `fail` et `quality_failure` si établi |
| Annotations et clés | fichier sans correspondance, conflit, provenance absente | statut sémantique indépendant, label null, motif approprié |
| Doublons et groupe | hash partagé, rapprochement suspect | audit §7, cluster uniquement confirmé ; exclusion prudente si irrésolu |

### 3.2 [E] EDA et nettoyage non destructif

EDA = explorer les distributions avant de définir un traitement. Sur le développement autorisé, compter les occurrences, fichiers physiques distincts, formats, décodables, projections, âges, tailles H/W, ratios, types, dynamique, intensités, labels bruts, valeurs manquantes, groupes et exclusions. Présenter effectifs et dénominateurs par source/release ; distinguer image, étude, patient connu et annotation. Visualiser histogrammes de taille et intensité, quantiles, tableaux croisés source × vue et source × état de label. Un montage d'images n'est possible qu'en espace privé autorisé. Ne pas publier petites cellules sensibles. M1 et M2 examinent le biais de sélection, notamment si exclusion touche davantage une source ou une catégorie. Un échantillon de revue sur développement doit couvrir modes rares, cas limites et cas ordinaires ; critères, effectifs et seed à approuver. Les tests réservés sont contrôlés par évaluateur habilité selon protocole préspécifié, pas explorés par l'équipe d'entraînement.

Nettoyer = corriger les représentations de métadonnées de façon traçable, signaler erreurs et écarter les cas inadmissibles ; jamais effacer l'original Bronze ni remplacer les valeurs manquantes par un zéro. Conserver les observations rejetées dans Silver si la rétention est permise. Les anomalies peuvent se cumuler ; le nombre d'exclusions uniques n'est pas la somme brute des motifs.

### 3.3 [E] Contrôle pixels et chaîne candidate

G01 explique la lecture DICOM ; ici on l'applique : inspecter les métadonnées avant allocation, vérifier syntaxe de transfert, limites de dimensions/frames et mémoire, décoder avec codec autorisé, contrôler forme et dtype réels. Pour PNG/JPEG vérifier contenu véritable, orientation/mode et limites de décompression ; traiter orientation documentée, jamais inverser arbitrairement gauche/droite. Aucun `force=True` comme contournement d'une validation. Ne jamais prétendre qu'un fichier décodé est une radiographie valide.

Chaîne candidate à comparer sur développement : décodage → contrôle dimensions et masque de padding source → hash pixels avant transformations → transformation modality LUT/rescale si applicable → choix VOI ou dynamique documenté (pas les deux arbitrairement) → polarité cohérente selon DICOM et LUT de présentation applicable → conversion en float et plage définie → transformation géométrique → adaptation canaux → normalisation modèle → contrôle de forme/finitude. L'ordre exact des conversions et masques dépend de la source ; une inversion MONOCHROME1 ne doit pas être répétée si le rendu a déjà appliqué la polarité. Ne pas assimiler intensités CXR à unités Hounsfield. Pour JPEG/PNG déjà rendus, ne pas appliquer une LUT DICOM inexistante. Les marqueurs, bordures, dispositifs et textes peuvent devenir des raccourcis appris ; ne pas effacer les structures anatomiques pour masquer ces biais. Une image avec texte identifiant incrusté est un risque de confidentialité, pas un simple problème de contraste.

### 3.4 [E] Choix des transformations

| Méthode candidate | Avantage | Limite / décision future |
|---|---|---|
| Plage fixe documentée | reproductible, conserve différences relatives dans la plage | dépend du format, des LUT et des pixels utiles |
| Min-max par image | simple, indépendant de l'échelle brute | sensible aux extrêmes, supprime une partie des différences d'exposition, constante impossible |
| Clipping par quantiles puis mise à l'échelle | moins sensible à extrêmes | peut supprimer signal pertinent ; quantiles et masque à justifier |
| Resize direct | forme fixe, simple | distorsion du rapport d'aspect |
| Resize proportionnel + padding | conserve proportions | bordures artificielles, valeur de remplissage et géométrie à tracer |
| Crop | réduit bordures | risque de retirer une région informative ; pas de crop aveugle |

[A] CLAHE, égalisation, filtres de bruit, correction avancée : pas P0 ; peuvent créer ou effacer des textures, comparer uniquement sur développement si besoin. Aucun seuil ou algorithme médical de diagnostic. Les augmentations aléatoires (rotation légère, etc.) sont candidates train uniquement, à justifier ; pas de flip horizontal automatique (latéralité), crop agressif ou déformation non justifiée. Validation/test/inférence déterministes. Les paramètres ajustés à partir de données (moyenne globale, écarts types, seuils appris) viennent exclusivement du train autorisé après split ; ne pas ajuster sur l'ensemble Silver qui peut contenir les tests. Une transformation définie a priori par image est distincte d'un ajustement statistique global.

### 3.5 [E] Doublons : occurrence, fichier, pixels, patient

Respecter contrat §7 : hash d'octets détecte identité de fichier ; hash pixels canonique versionné (forme, dtype, ordre C, little-endian) détecte égalité de représentation décodée comparable ; une similarité perceptuelle ne prouve pas identité. Un patient peut avoir plusieurs examens légitimes. Un cluster confirmé est distinct de `patient_group_id`. Préserver chaque occurrence source/release, annotations, restrictions et provenance. Une seule copie physique d'octets identiques seulement si droits compatibles et même domaine d'accès ; mêmes pixels dans fichiers différents ne justifient pas destruction. Suspects : audit privé, revue, pas de seuil arbitraire ; si irrésolu `duplicate_unresolved`. Gold aura au plus un représentant par cluster confirmé ; si test impliqué, retirer les candidats développement et ne pas révéler les liens réservés. M1 audite les relations autorisées ; évaluateur habilité traite les croisements avec le test sans fournir d'identifiants ni de hashes réservés à M2. G04 gérera composantes transitives et allocation.

### 3.6 [E] Harmonisation : traduire sans inventer

Une observation n'est pas une classe exclusive. Distinguer texte brut, état source, candidat sémantique et label opérationnel. `original_labels` conserve les structs originaux, `label_provenance` les preuves, `harmonized_label_candidate` un symbole candidat nullable, `harmonized_label` reste null avant audit. `mapping_version` obligatoire si candidat ou label présent ; `label_status` suit les enums exacts du contrat. Aucun indice de classe final.

| Source | À examiner lors de l'audit | Interdit |
|---|---|---|
| RSNA | catégories natives, boîtes, définition d'opacité suspecte de pneumonie ; Not Normal peut contenir une autre opacité | assimiler absence d'opacité suspecte à absence de toute opacité ; confondre label et diagnostic |
| CheXpert | 1 positif, 0 négatif, -1 incertain, vide non mentionné selon documentation ; 14 observations, cooccurrences et méthode report_derived | convertir vide ou -1 en normal ; croire que Lung Opacity est automatiquement équivalent à RSNA |
| VinDr-CXR | consensus officiel test, observations locales/globales, provenance radiologues | utiliser train officiel pour développement ou calibrer avec consensus réservé |
| PadChest | synonymes, langue, annotations manuelles/automatiques, vues, taxonomie et provenance | traduire naïvement un terme en cible ou introduire source sans gate |

Les trois catégories de recherche restent provisoires : absence d'anomalie annotée, opacité pulmonaire cible, autres anomalies annotées. Pour proposer une correspondance, documenter définition de chaque observation, polarité, cooccurrences, population, lecteurs/méthode, absence de mention, comparabilité et règle d'exclusion. Sur développement : audit d'un échantillon autorisé, revue croisée M1/M2, avis expert si disponible, tableau de concordance et désaccords. Une règle d'exclusivité nécessite que chaque cas admissible ait exactement une classe justifiée ; sinon exclure ou proposer avenant D04 avant entraînement. Externe : appliquer règle préspécifiée dans espace habilité ; incompatibilité entraîne non-admission et repli, pas modification du mapping en fonction des résultats réservés.

| `label_status` | Signification | `harmonized_label` avant audit |
|---|---|---|
| pending | audit en attente | null |
| unknown | preuve manquante | null |
| uncertain | incertitude explicite | null |
| conflict | annotations discordantes | null |
| non_comparable | définition incompatible | null |
| excluded | hors tâche documenté | null |
| confirmed | seulement après audit et mapping exclusif approuvés | non applicable avant audit ; indice approuvé ensuite |

Un label négatif individuel n'établit pas normalité globale. `No Finding` positif accompagné d'une observation positive exige revue de la cohérence, sans priorité automatique. Ne pas voter entre annotateurs sans règle auditée. Conserver brut `raw_value` (null pour absence de cellule, chaîne vide si token original) et `state` distinct. Un tableau `original_labels=[]` n'est pas une preuve de normalité ; null = non disponible/non autorisé. Les boîtes restent optionnelles, référencées par `box_index` et `annotation_ref`, non utilisées comme cible de détection P0.

## 4. Mathématiques utiles

### 4.1 [E] Statistiques QA

Pour n pixels utiles x_i, moyenne μ=Σx_i/n, variance population σ²=Σ(x_i−μ)²/n, σ=√σ². Calculs hors padding selon masque documenté. Exemple [0, 2, 4, 6] : μ=3 ; variance=(9+1+1+9)/4=5 ; σ≈2,236. Une constante donne σ=0, déclenche revue, pas division par zéro. La proportion de saturation est n_pixels_aux_limites/n_pixels_utiles selon bornes documentées ; ce n'est pas un seuil clinique. Si n=0, statistique non calculable. [A] Entropie histogramme H=−Σ p_i log2(p_i) sur bins non vides, dépend du binning, pas score diagnostique.

Taux de décodage = n_décodables/n_essayés ; couverture annotation = n_avec_annotations_accessibles/n_audités ; couverture patient = n_verified_patient/n_périmètre. Toujours indiquer le dénominateur, ne pas compter les annotations comme images. Ex : 90/100 décodables =90 %, 72/90 annotées =80 % parmi décodables (72 % de 100 seulement si mêmes unités). Une baisse de qualité peut refléter un problème de codec plutôt qu'une qualité radiologique.

### 4.2 [E] Valeurs et normalisation

Rescale lorsque documenté : y=m x+b. Exemple x=[0,100,200], m=2, b=−100 → [−100,100,300]. Après choix de dynamique [L,U], U>L, t=clip((y−L)/(U−L),0,1). Avec L=−100,U=300 → [0,0,5,1] (trois valeurs : 0 ; 0,5 ; 1). Inversion pédagogique de cette plage t'=1−t → [1 ; 0,5 ; 0] si nécessaire et aucune autre inversion appliquée. Ce calcul n'est pas une définition universelle de VOI DICOM. G01 détaille la photométrie. Min-max par image prend L=min et U=max des pixels utiles ; si U=L, erreur/revue explicite, pas epsilon caché.

Standardisation canal c : z_c=(t_c−μ_c)/σ_c, σ_c>0. Ex : t=0,75, μ=0,5, σ=0,25 → z=1 ; t=0 → −2. Normaliser ne veut pas toujours dire ramener dans [0,1]. Pour DenseNet préentraîné, les conventions du poids choisi (dont moyenne/écart type) sont à vérifier en G06 ; pas de remplacement silencieux par une statistique CXR. Comparaison des modèles : recette cohérente, différences requises par poids documentées. Calcul float avant multiplication/soustraction pour éviter débordement uint16 ; convertir en float32 à la frontière. Si calcul de statistiques train, agréger pixels avec pondération explicitée (pixel ou image) et ne pas inclure padding artificiel sans justification.

### 4.3 [E] Interpolation et géométrie

Bilinéraire : pour position (u,v) entre quatre pixels a,b,c,d, t=(1−u)(1−v)a+u(1−v)b+(1−u)vc+uvd. Exemple a=0,b=10,c=20,d=30, u=0,25,v=0,5 → 12,5. Interpolation crée des valeurs nouvelles ; antialias à documenter pour réduction, pas de nearest pour intensité par défaut implicite. Les conventions de centre pixel varient selon bibliothèque : tester l'implémentation future, ne pas prétendre que formule d'exercice fixe tous les détails.

Resize direct H×W → H'×W' : s_x=W'/W, s_y=H'/H. Pour 1000×1600 vers 224² : s_x=0,14, s_y=0,224, proportions modifiées. Letterbox : s=min(224/H,224/W)=0,14 ; H_r=140,W_r=224 ; padding vertical 42+42, horizontal 0. Conserver dimensions réelles après arrondi, s_x=W_r/W,s_y=H_r/H, offsets p_x,p_y. Pour des coordonnées de bord demi-ouvertes x'=s_x x+p_x, y'=s_y y+p_y ; inverse x=(x'−p_x)/s_x. Boîte fictive [200,100,600,500] → [28,56,84,112] avec letterbox. Les centres pixels et l'interpolation de carte exigent une convention testée (G09/G10). Padding est exclu de la zone utile lors de la superposition ; un crop n'est pas entièrement inversible hors région conservée. Ne pas confondre coordonnées d'affichage avec image originale.

### 4.4 [A] Similarité et concordance

Distance de Hamming entre signatures binaires de longueur k = Σ 1[a_i≠b_i]. Exemple 101100 et 100101 : 2 bits différents. Ce score ne suffit pas pour fusionner des images ; seuil et méthode non approuvés. Accord brut entre deux annotateurs sur n cas = accords/n ; kappa=(p_o−p_e)/(1−p_e) si dénominateur non nul, dépend des marges et de la prévalence. Exemple 2×2 [[35,5],[10,50]] : p_o=0,85 ; marges A=40/60, B=45/55 ; p_e=0,4×0,45+0,6×0,55=0,51 ; κ≈0,694. N'est pas preuve de vérité clinique ni d'équivalence intersource.

## 5. Dimensions, types et paramètres

| Étape fictive | Forme | Type | Mémoire théorique |
|---|---|---|---|
| Décodage gris | [1024,1024] | uint16 | 2 Mio |
| Travail float | [1024,1024] | float32 | 4 Mio |
| Resize gris | [224,224] | float32 | 200704 octets |
| Répétition canal | [3,224,224] | float32 | 602112 octets (~0,574 Mio) |
| Batch | [32,3,224,224] | float32 | 19267584 octets (18,375 Mio) |

HWC [224,224,3] → CHW [3,224,224] par permutation des axes ; répéter le gris ne crée pas de couleur. Les 3 canaux identiques avant standardisation peuvent différer ensuite si μ/σ par canal différents. Pas de quantification 8 bits implicite pour DICOM 12/16 bits ; transformation doit être documentée. Un tableau float64 de travail peut occuper 8 Mio à 1024² ; comptez tous les buffers coexistants et workers. Les valeurs ci-dessus excluent activations et copies de transfert. Les seuils H/W/pixels, règles de compression, remplissage, interpolation, paramètres de dynamique et augmentation restent ouverts ; limites de sécurité à approuver avant décodage réel. La recette sera versionnée, pas une transformation cachée dans un notebook.

## 6. Technologies sélectionnées

T04-03/04 : Python 3.12 référence, NumPy pour tableaux/calculs, Pandas pour EDA, PyArrow/Parquet pour manifestes, pydicom et codecs ciblés pour DICOM, Pillow pour PNG/JPEG ; OpenCV uniquement si justifié. `hashlib` SHA-256, revue de similarité sélective ; pas de nouvelle dépendance obligatoire. PyTorch/torchvision paire 2.14/0.29 documentaire, secours selon T04-02 ; pas de résolution de versions ici. matplotlib pour graphiques EDA privés ; pytest pour tests futurs. Références de documentation §19 ne prouvent pas disponibilité des wheels ni compatibilité. CPU obligatoire, CUDA conditionnel. Aucune installation.

## 7. Entrées, sorties et contrats

Entrées : inventaire Bronze et droits actuels, originaux et annotations autorisés, contexte source/release, recette candidate et preuves privées. Sorties : Silver typé, rapport QA et rapprochements privés, proposition mapping et preprocessing versionnées, agrégats autorisés pour Dataset Card. Silver reprend toutes les colonnes Bronze puis les extensions exactes contrat §6. Ne pas ajouter `qc_score`, `preprocess_version` ou `split` à Silver : les deux derniers champs appartiennent à Gold ; versions de recette QA dans audit. Les états de qualité sont `pending/pass/fail/review` ; les labels suivent §3.6. `exclusion_reason` liste non nulle, unique triée, codes du contrat §6.2. `height`,`width` sont originaux, pas 224. `patient_group_id` non nul uniquement si `verified_patient`, sinon null ; pas de patient fictif. `pixel_hash` null si non autorisé ou impossible. `original_labels` et `label_provenance` conformes aux structs, `boxes` optional nullable. Aucun label final avant audit ; une qualité pass ne suffit pas à Gold.

## 8. Chemins exacts du repository

| Chemin | Rôle futur |
|---|---|
| `docs/contracts/data_schema.md` | référence normative |
| `data/metadata/bronze_inventory.parquet` / `data/metadata/access_register.parquet` | entrées contrôlées |
| `data/bronze/{rsna,chexpert,vindr_cxr,padchest}/<source_release>/` | originaux immuables |
| `data/metadata/audits/` | preuves privées QA, droits, clusters, paramètres |
| `data/silver/manifests/<revision>/manifest.parquet` | livraison logique |
| `configs/data.yaml`, `configs/labels.yaml`, `configs/preprocess.yaml` | règles et versions candidates |
| `notebooks/01_data_eda.ipynb`, `notebooks/02_data_quality.ipynb` | exploration privée et pédagogique |
| `src/pneumovision/data/ingest.py`, `validate.py`, `harmonize.py` (même dossier) | modules futurs |
| `src/pneumovision/inference/preprocessing.py` | recette commune future, pas de duplication runtime |
| `tests/data/test_manifest.py`, `tests/data/test_pixels.py`, `tests/models/test_preprocessing.py` | fixtures futures |
| `docs/dataset_card.md` | synthèse autorisée, G04 complète |

Aucun de ces modules/configs n'est créé dans cette session. Les chemins privés ne sont jamais exposés dans l'API ou Git public.

## 9. Procédure future en petites sous-étapes

| Bloc | Action future | Sortie et contrôle avant suite |
|---|---|---|
| 1 | Revue droits et inventaire G02 | action autorisée, fichiers et accès contrôlés |
| 2 | Profilage métadonnées et EDA développement | tableaux par source, manquants et dénominateurs |
| 3 | Validation bornée et décodage | audit de formats/frames/types, erreurs explicites |
| 4 | QA pixels, revue des anomalies | `quality_status`, preuves et motifs ; seuils candidats à valider |
| 5 | Hash et déduplication | clusters confirmés, suspects en audit, séparation réservée |
| 6 | Jointure annotations | une ligne par occurrence ; plusieurs structs si plusieurs annotations ; cardinalités vérifiées |
| 7 | Audit sémantique | règles de mapping candidates, cas ambigus, revue ; aucune cible avant accord |
| 8 | Comparer recettes candidates sur développement | géométrie, masque, dynamique et dtype documentés ; statistiques apprises train seulement après split |
| 9 | Construire nouvelle révision Silver | types/nullabilité, jointure 1:1 Bronze, audit des exclusions, rapprochement des comptes |
| 10 | Revue M1/M2/M3 | état des droits, QA, risques, remise autorisée à G04 ; aucun Gold gelé par G03 |

Les tests réservés suivent contrôles préspécifiés par évaluateur, pas d'EDA exploratoire pour régler transformations. Si une règle nécessaire n'est pas couverte par contrat, soumettre avenant avant modification. Arrêter à chaque défaut bloquant ; pas de réparation silencieuse.

## 10. Exercices corrigés — fictifs, sur papier

1. **QA indépendante.** Image décodée AP adulte, label absent. Correction : qualité peut être pass si audit technique satisfait, `label_status=unknown`, `harmonized_label=null`, motif `label_missing` ; pas admissible Gold.
2. **Dénominateurs.** 120 images, 10 illisibles, 15 projection non admissible dont 4 illisibles. Correction : union 10+15−4=21, reste 99 avant autres gates ; 110/120=91,67 % décodables. Ne pas soustraire 25.
3. **Dynamique.** [100,300,500], plage [100,500] → [0;0,5;1]. Standardisation μ=0,5 σ=0,25 → [−2;0;2]. Si polarité inverse nécessaire, inverser avant standardisation → [2;0;−2].
4. **Constante.** [7,7,7,7]. Correction : variance 0, min-max impossible, revue qualité ; pas de signal artificiel à partir d'un tableau zéro.
5. **Interpolation.** a=2,b=6,c=10,d=14, u=v=0,5. Correction : moyenne des quatre =8. Ne pas confondre avec sélection du voisin le plus proche.
6. **Dimensions.** H=1200,W=800 vers 224² proportionnel : s=224/1200, H_r=224,W_r≈149 ; padding horizontal 75, par exemple 37 à gauche, 38 à droite selon règle candidate. s_x=149/800=0,18625, s_y=224/1200≈0,18667 ; utiliser facteurs réels après arrondi. Centre de bord x=400 →111,5, y=600→112. Géométrie à tester.
7. **Mémoire.** 2048² uint16 + float32 coexistants : 8+16=24 Mio ; quatre workers avec un cas chacun donnent 96 Mio avant autres allocations. Ne pas estimer mémoire à partir du ZIP seul.
8. **Doublons.** A et B mêmes octets, droits de partage inconnus, annotations différentes. Correction : deux occurrences, pas de partage physique sans preuve ; audit cluster, ne pas fusionner labels ; au plus un représentant Gold admissible après revue. Si B réservé, exclure A du développement sans divulgation des détails.
9. **Incertitude.** CheXpert fictif `Lung Opacity=-1`, `No Finding` vide. Correction : préserver raw et états uncertain/not_mentioned selon token source ; label_status uncertain si incertitude pertinente à cible, candidat et label null, `label_uncertain`. Aucun normal automatique.
10. **Contradiction.** No Finding positif et observation positive ; correction : conserver les deux, `label_status=conflict` si incohérence confirmée, `label_conflict`, cible null ; revue de la définition, pas de priorité au positif ou au normal automatique.
11. **Jointure.** Une image avec trois annotations, autre sans fichier annotation : deux lignes Silver, liste de trois structs pour première, null pour seconde si indisponible ; pas quatre lignes ni label négatif inventé. Les refs de provenance doivent correspondre.
12. **Fuite statistique.** Moyenne calculée sur train+val+test avant split. Correction : non admissible ; calculer paramètres appris sur train seul après split, figer et appliquer aux autres ; documenter incident si test déjà consulté.

## 11. Questions de maîtrise

Sans lire les corrections : expliquer les quatre gates ; distinguer qualité et label ; donner trois motifs d'exclusion ; expliquer null vs [] ; calculer min-max et standardisation ; expliquer constante et saturation ; calculer resize proportionnel et inverse ; distinguer HWC/CHW ; expliquer SHA octets vs pixels vs patient ; pourquoi conserver deux occurrences ; traiter -1/vide et conflit ; expliquer pourquoi RSNA Not Normal n'est pas absence d'opacité ; pourquoi test ne sert pas au choix de recette ; décrire une ligne Silver et la remise à G04. Critère proposé : savoir justifier tous les points P0 et corriger les erreurs avant réalisation, pas un seuil de note ratifié.

## 12. Commandes futures (ne pas exécuter maintenant)

Après validation de la préparation et environnement : depuis racine Git sous Windows CMD avec environnement Python approuvé actif, `python -m pytest tests/data/test_manifest.py tests/data/test_pixels.py` (fixtures synthétiques autorisées, sortie attendue rapport pytest ; erreur module absent = vérifier environnement étape 10). Puis `python -m pytest tests/models/test_preprocessing.py` (fixtures transformations, contrôle forme/dtype ; échec = comparer recette et tolérance documentée). Dans Colab/Kaggle, seulement si environnement et données autorisés, depuis racine du dépôt monté, mêmes commandes dans terminal ou cellule préfixée `!` ; aucun transfert automatique, aucun secret en cellule, aucune commande d'acquisition. Notebooks 01/02 ouverts plus tard dans environnement privé ; chemins relatifs au dépôt, données via DATA_ROOT, jamais sortie patient publique. Docker n'est pas nécessaire pour QA offline ; recette runtime à G14. Les fichiers/tests cités sont des cibles futures, ne pas supposer qu'ils existent. Aucun script d'implémentation fourni.

## 13. Tests futurs (non exécutés)

| ID pédagogique | Fichier cible | Fixture / assertion attendue |
|---|---|---|
| Q01 | test_manifest.py | accès révoqué, unknown par usage → lecture bloquée |
| Q02 | test_manifest.py | chemin traversal ou hash/size divergent → refus |
| Q03 | test_pixels.py | faux suffixe, fichier tronqué → erreur explicite |
| Q04 | test_pixels.py | dimensions excessives / frames multiples → refus avant allocation non bornée |
| Q05 | test_pixels.py | DICOM synthétique signé/non signé, bits cohérents → dtype/forme attendus |
| Q06 | test_pixels.py | MONOCHROME1/2 et LUT documentée → polarité cohérente sans double inversion |
| Q07 | test_pixels.py | PNG/JPEG déjà rendu → pas de LUT DICOM appliquée |
| Q08 | test_pixels.py | padding, constante, non fini → revue/refus sans NaN silencieux |
| Q09 | test_preprocessing.py | resize direct/letterbox fictif → formes, offsets, arrondi corrects |
| Q10 | test_preprocessing.py | normalisation et permutation → float32 CHW fini |
| Q11 | test_preprocessing.py | val/test/inférence déterministes ; aucune augmentation aléatoire |
| Q12 | test_manifest.py | occurrences avec même hash mais droits distincts → provenance préservée |
| Q13 | test_manifest.py | hash pixels version différente → comparaison non validée |
| Q14 | test_manifest.py | annotation 1/0/-1/vide → états distincts, aucune cible automatique |
| Q15 | test_manifest.py | conflit, provenance absente, box_index invalide → non confirmé/refus |
| Q16 | test_manifest.py | Bronze→Silver jointure 1:1, listes/types/nulls et codes exacts |
| Q17 | test_manifest.py | patient non vérifié → patient_group_id null et niveau réel |
| Q18 | tests/integration/test_pipeline.py | compte développement tente accès test/cache/audit réservé → refus effectif |
| Q19 | tests/integration/test_pipeline.py | statistiques ajustées avec partition réservée → blocage |
| Q20 | tests/integration/test_pipeline.py | changement de recette ou annotations → nouvelle révision, Bronze intact |

Q01–Q17 chemins sous `tests/data/` sauf test_preprocessing.py sous `tests/models/`. Ces scénarios complètent et réutilisent DC01–DC32, ne redéfinissent pas le contrat. Preuves futures : fixture, attendu/observé, versions, commande, commit, rapport ; aucune réussite constatée. Contrôle de compatibilité étape 10 selon autorisation, audit 11, confirmation J1 puis exécution réelle.

## 14. Erreurs fréquentes et résolution future

| Symptôme | Cause possible | Action |
|---|---|---|
| Image noire/blanche | polarité, LUT ou dynamique incorrecte | vérifier tags/recette sur fixture, pas inversion systématique |
| Pixel_array échoue | codec, fichier tronqué, syntaxe non supportée | consigner, vérifier codec autorisé, exclure si non résolu |
| Valeurs négatives inattendues | dtype signé ou rescale | contrôler type, plage et unité ; ne pas caster uint8 |
| NaN/inf | constante, σ=0, overflow | vérifier masque, conversion float et dénominateur ; arrêter |
| Image déformée | resize non proportionnel | revoir choix candidat et géométrie |
| Nombre de lignes augmente | jointure annotations 1:n mal gérée | agréger structs par occurrence, vérifier cardinalité |
| Classe normale trop fréquente | vide assimilé à négatif | revenir au brut, audit mapping, nouvelle révision |
| Hash identique entre splits | cluster mal géré | bloquer gel ; retirer développement concerné si test réservé |
| RAM épuisée | lecture globale / workers / décompression | borner allocations, traiter par lots, revoir limite |
| Droits inconnus | preuve insuffisante | suspendre usage concerné ; G02, pas de cloud de secours automatique |

## 15. Optimisation stockage, RAM, CPU et GPU

0 DH ; 100 Go total : 65 Bronze/archives, 3 manifestes/audits, 7 cache, 7 artefacts, 8 Python, 7 Docker, 3 réserve. Ne pas matérialiser toutes les images transformées ; conserver références, versions et originaux. Lire métadonnées d'abord, puis pixels par lots bornés, statistiques incrémentales si adaptées ; hash streaming, pas de comparaison toutes paires sans justification (N(N−1)/2 ; N=10000 → 49 995 000 paires). Index exact avant similarité sélective. Cache optionnel borné, clé hash+recette/paramètres+domaine d'accès, aucune augmentation aléatoire cachée. CPU suffit en principe pour QA, à mesurer ; GPU non nécessaire par défaut. Workers à mesurer, Windows point de départ 0 pour DataLoader futur ; ne pas multiplier buffers. Prévoir pics transit et audits, alertes 80/90/100 Go ; aucune mesure réelle. Si droit impose copies distinctes, priorité au droit, réduire lot ou repli. Pas de consommation de réserve sans arbitrage.

## 16. Sécurité, droits, biais et limites

Appliquer contrat §5 et G02, droit par usage et preuve effective avant lecture ; pas de PHI en logs, notebook public, captures ou Git. Métadonnées et pixels incrustés peuvent identifier ; aucune anonymisation supposée. Les hashes et IDs pseudonymes restent privés. L'évaluateur contrôle tests et rapprochements réservés ; M2 reçoit vues/attestations autorisées, jamais manifeste global. Pas de réglage sur test. L'absence d'identifiant patient ne devient pas indépendance : `study_only/image_only/unknown` exclus par défaut, exception train strictement selon §8.1.1 approuvée avant gel ; exploration externe distincte si admissibilité prouvée et protocole approuvé, aucune revendication patient-indépendante non établie. Rapporter biais de source, projection, âge, appareils et méthodes d'annotation ; qualité technique ≠ aptitude clinique. Aucune image de patient pour démo publique. Grad-CAM n'est pas une localisation validée. Aucune performance garantie.

## 17. Livrables et critères d'acceptation

Document aujourd'hui ; livrables futurs : audit QA avec effectifs/dénominateurs, manifest Silver validé, matrice de correspondances candidates et preuves, audit doublons/groupement, recette versionnée et géométrie, synthèse Dataset Card autorisée, rapport de tests. Checklist documentaire :

- [ ] 20 rubriques présentes, parcours E/A distinct, exercices corrigés et mathématiques compréhensibles.
- [ ] Champs/types/états conformes au contrat Data V1.1 ; pas de colonne synonyme ou de mapping final.
- [ ] QA technique, population, annotations et droits indépendants ; motifs traçables.
- [ ] Transformations et dimensions justifiées, pas de seuil implicite ni de test utilisé pour réglage.
- [ ] Déduplication conserve occurrences, provenance, restrictions ; groupement incertain traité selon contrat.
- [ ] Plans A/B/C, budget, séparation tests et chemins respectés ; tests futurs explicites.
- [ ] Sources officielles identifiées, limites et points ouverts documentés ; validation explicite de la porteuse, revue individuelle ultérieure.

Critère futur de passage G04 : revue Silver, contrôles de contrat, preuves de droits et de qualité, exclusions et mapping audités avant usage opérationnel ; préparation G04 documentaire possible après validation de ce guide, sans données réelles. Aucun état Go aujourd'hui.

## 18. Replis et extensions

Plan A RSNA + complément compatible approuvé, externe indépendant réservé ; si CheXpert incompatible (ou trop coûteux), B RSNA seul + externe admissible ; C seulement si externe non admissible à temps, RSNA seul avec test interne, généralisation externe non évaluée. VinDr intégralement hors développement ; PadChest externe alternatif conditionnel ; NIH non externe à RSNA. Si RSNA non admissible, arrêt expérimental et prototype technique synthétique incomplet. P0 : QA, transformations documentées, labels et traçabilité ; P1/P2 : techniques avancées de contraste/détection, viewer DICOM P1 (pipeline Data DICOM maintenu), pas de tâche de détection ajoutée. Incompatibilité cible exclusive → avenant D04 motivé, jamais mapping forcé. Pas de décision de repli effective sans preuves.

## 19. Ressources officielles vérifiées

Recherche documentaire du 27/11/2026 : pages officielles repérées et extraits consultés ; aucune installation ni vérification de runtime. Lire les sections indiquées, pas les sites entiers. Les conditions d'accès restent dans G02.

| Priorité | Source et lien direct | Passage / objectif |
|---|---|---|
| E | [pydicom — Working with Pixel Data](https://pydicom.github.io/pydicom/stable/guides/user/working_with_pixel_data.html) | pixel_array, modality/VOI LUT ; distinguer valeurs et rendu |
| E | [pydicom — Pixel Data](https://pydicom.github.io/pydicom/stable/reference/pixels.html) | API decode et transformations ; vérifier codec/dtype |
| E | [pydicom — apply_modality_lut](https://pydicom.github.io/pydicom/stable/reference/generated/pydicom.pixels.processing.apply_modality_lut.html) | rescale, type de retour ; mémoire |
| E | [Torchvision — Transforming images](https://docs.pytorch.org/vision/stable/transforms.html?highlight=resize) | dtype, resize, normalisation, transformations géométriques |
| E | [Torchvision — Resize](https://docs.pytorch.org/vision/main/generated/torchvision.transforms.Resize.html) | interpolation, antialias et taille ; main n'est pas un lock de version |
| E | [Stanford — CheXpert](https://stanfordmlgroup.github.io/competitions/chexpert/) | uncertainty labels, méthodes de référence ; lire la définition source |
| E | [RSNA — Expert Annotations of Possible Pneumonia](https://pubs.rsna.org/doi/10.1148/ryai.2019180041) | méthodologie d'annotation et cas Not Normal ; pas de correspondance universelle |
| E | [PhysioNet — VinDr-CXR 1.0.0](https://physionet.org/content/vindr-cxr/1.0.0/) | annotations train vs consensus test ; lecture documentaire uniquement |
| E | [BIMCV — PadChest](https://bimcv.cipf.es/bimcv-projects/padchest/) | taxonomie et origine des annotations |

Références internes G01 §19 pour DICOM standard et G02 §19 pour licences ; pas de nouvelle vérification de ces liens hérités ici. Les ressources ci-dessus soutiennent les notions, pas les seuils ou recettes spécifiques au projet. Les mathématiques et exemples sont pédagogiques, non observations de datasets. Versions exactes à vérifier étape 10 ; ressources d'apprentissage complètes étape 7.

## 20. Prompt de future session d'apprentissage et réalisation G03

> Après validation de la préparation et des autorisations nécessaires, accompagne M1/M2 sur G03 bloc par bloc. Reprends le contrat Data V1.1, les décisions et les versions d'environnement vérifiées. Commence par une fixture synthétique et les droits, explique entrées/sorties et dimensions, pose des questions de maîtrise, puis propose un petit exercice et attends sa correction. Implémente seulement la sous-étape autorisée, teste et consigne résultat réel. Ne lis aucun test réservé pour choisir une recette. Conserve Bronze immuable, les champs Silver exacts, provenance et exclusions ; ne confirme aucun mapping avant audit et accord. Termine chaque bloc par preuves, fichiers, erreurs, décisions et prochaine action. Ne passe à G04 opérationnel qu'après revue de la livraison.

### Bilan documentaire S6.4 et prompt suivant

Contrat Data V1.1 validé explicitement par la porteuse ; G03 V1.0 proposé ; index/G01/G02 validés. 3/15 guides rédigés, 2/15 validés ; 1/3 contrat rédigé et validé par la porteuse ; 5/19 livrables rédigés, 4/19 validés ; préparation globale 5/11 (45,5 %). DECISIONS inchangé, STATUS actualisé additivement. Aucun test technique, installation, acquisition, implémentation ou mesure. Points ouverts : critères QC, recette et seuils, mapping réel, groupement, droits, indépendance, capacités, plan et accords équipe. La validation de la porteuse n'atteste pas celle des autres membres ; Git réel non inspecté.

> Je valide définitivement `docs/guides/G03_qualite_preprocessing_annotations.md` V1.0 sur le plan documentaire. Fournis sa version finale validée et prépare uniquement G04 — Splits et Dataset Builder, `docs/guides/G04_splits_dataset_builder.md`. Consulte les 38 décisions, les documents validés, index V1.1, G01–G03 et contrat Data V1.1. Respecte les 20 rubriques ; approfondis groupement patient, composantes transitives, anti-fuite, partitions, Gold interne/externe, attestation train/val, lecture paresseuse Dataset PyTorch, formes/dtypes, calculs mémoire, tests et Dataset Card. Ne fixe pas ratios ni mapping avant audit. Fournis Markdown, critères, exercices corrigés, sources officielles vérifiées, STATUS actualisé et prompt G05. DECISIONS inchangé sans nouvelle décision approuvée. Aucune installation, acquisition, implémentation ou exécution technique. Attends ma validation avant G05.

**État historique du jalon S6.4 : G04 non commencé au moment de la rédaction.**

Validation définitive de G03 V1.0 reçue de la porteuse le 27 novembre 2026 ; contenu de fond conservé. Accord individuel des autres membres non attesté. G04 documentaire autorisé ; aucune exécution technique.

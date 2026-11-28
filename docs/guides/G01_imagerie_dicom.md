# G01 — Imagerie médicale, radiographies thoraciques et DICOM

**Projet :** PneumoVision AI | **Version :** V1.0 — finale validée explicitement sur le plan documentaire  
**Chemin :** `docs/guides/G01_imagerie_dicom.md`  
**Phase :** préparation, étape 6, sous-étape S6.1.  
**Pilote :** M1 (Medical Data Engineering) ; revue M2 (prétraitement IA), M3 (frontière de l'interface).  
**Références internes :** index 06 V1.1 validé, conception 01 V1.1, architecture 02, catalogue 03, solutions 04, structure 05 V1.1, registre consolidé des 38 décisions, STATUS(8), dossier V3.  
**Statut :** validation documentaire définitive reçue de la porteuse du projet ; apprentissage et implémentation futurs uniquement. Aucune donnée acquise, aucun package installé, aucun code applicatif écrit, aucun test technique exécuté. Tous les exemples numériques sont fictifs et calculés théoriquement.

> Prototype de recherche non clinique. Ce guide ne forme pas au diagnostic radiologique. Une opacité n'est pas une pneumonie confirmée ; absence d'anomalie annotée ne signifie pas bonne santé. Ne jamais utiliser des examens de patients pour la démonstration publique.

**Parcours :** [E] essentiel au MVP ; [A] approfondissement facultatif. Les connaissances [A] ne sont pas une nouvelle obligation P0. DICOM Data est P0 si la source l'exige ; DICOM dans l'interface est P1. G01 est propriétaire de la théorie pixels, photométrie et mémoire ; G03 décidera des recettes de traitement, G04 des partitions, G10 de l'application du contrat d'inférence. Les durées individuelles seront établies à l'étape 8.

## 1. Objectifs et acquis mesurables

À la fin de l'apprentissage futur, savoir :

- [E] expliquer le passage d'une radiographie physique à une matrice numérique ; distinguer AP, PA et profil, sans inférer un diagnostic.
- [E] expliquer la différence entre DICOM, PNG et JPEG ; identifier les métadonnées utiles et celles à protéger.
- [E] lire conceptuellement les tags nécessaires au décodage, vérifier forme, type, profondeur et polarité ; calculer plage de valeurs et mémoire.
- [E] tracer le passage de H×W vers C×H×W puis B×C×H×W ; distinguer affichage, valeurs décodées et entrée IA.
- [E] proposer des tests synthétiques et une procédure de refus sûr ; comprendre pourquoi un fichier lisible n'est pas automatiquement admissible.
- [A] expliquer l'effet d'une LUT, du fenêtrage, des syntaxes compressées et du pixel spacing ; comprendre les limites géométriques.

**Preuve pédagogique future :** résoudre les exercices sans regarder leur corrigé, justifier unités et dimensions, expliquer oralement le flux à M2 et M3, puis réussir les tests synthétiques prévus à la section 13. Aucun résultat de maîtrise n'est encore acquis.

## 2. Prérequis et dépendances

[E] Bases Python (variables, types, tableaux, index, conditions), puissances de deux, division, matrices ; aucune expertise clinique exigée. Revoir une matrice 2×3 : deux lignes, trois colonnes ; accès `[ligne, colonne]`. Comprendre octet, bit et fichier. Les connaissances PyTorch avancées ne sont pas nécessaires avant G05.

G01 n'attend aucun contrat final : il alimente G02 (accès/droits) puis le contrat Data (après G02 selon l'index). G03 et G04 utiliseront ce contrat validé ; le contrat IA viendra après G05/G06. G01 ne fige ni les champs finaux des manifestes, ni les catégories, ni la normalisation. G09 précisera les coordonnées Grad-CAM, G10 le moteur, G11/G12 l'upload et l'affichage.

## 3. Concepts théoriques progressifs

### 3.1 [E] Radiographie thoracique (CXR)

Un faisceau de rayons X traverse le thorax ; les tissus modifient l'intensité reçue par un détecteur. Le résultat est une projection 2D de structures superposées. Sur un rendu conventionnel, les os apparaissent généralement clairs, l'air sombre et les tissus mous en niveaux de gris. Ce sont des repères de représentation, pas des règles pour reconnaître une maladie. Le détecteur et le traitement numérique peuvent produire des valeurs dont la polarité diffère du rendu final [R1, R2].

Une image CXR n'est pas une coupe de scanner : une tomodensitométrie (CT) reconstruit des coupes/volumes ; une IRM repose sur un autre principe physique. Notre tâche porte uniquement sur les CXR frontales adultes sous réserve de vérification. La présence d'une opacité est un constat radiologique qui peut avoir plusieurs causes. L'IA apprend les annotations du protocole et non une vérité diagnostique certaine.

### 3.2 [E] Projections et variations de domaine

```text
PA : source X → dos → thorax → avant → détecteur
AP : source X → avant → thorax → dos → détecteur
Profil : source X → côté du thorax → côté opposé → détecteur
```

PA = postéro-antérieure ; AP = antéro-postérieure. L'AP portable est fréquente lorsque la position debout n'est pas possible. La distance entre structures et détecteur change la magnification ; la silhouette cardiaque peut paraître agrandie en AP par rapport à PA. Ne jamais conclure à une anomalie en se fondant sur ce seul effet. Position, inspiration, rotation, exposition, appareil et centre peuvent influencer les pixels et le modèle. Une vue AP n'est pas une PA tournée ; ne pas corriger par simple flip.

Dans PneumoVision : conserver AP/PA séparément comme métadonnée ; profil/autre hors cible, inconnue à auditer. L'adulte ne se déduit pas d'une taille d'image. Si âge ou projection manquent, ne pas inventer ; signaler l'incertitude et appliquer la politique d'éligibilité de G03/contrat Data. Aucun seuil de qualité clinique n'est décidé dans G01.

### 3.3 [E] Pixel et résolution

Une image en gris est une matrice X de H lignes et W colonnes. H est la hauteur, W la largeur, C le nombre de canaux, B le nombre d'images d'un batch. Chaque case porte une valeur numérique. Une image 1024×2048 (H×W) contient 2 097 152 pixels. RGB signifie trois composantes par pixel ; convertir une image grise en RGB par réplication ne crée pas de nouvelle information médicale.

Résolution spatiale et profondeur de bits sont différentes : le nombre de pixels renseigne sur l'échantillonnage spatial ; la profondeur décrit les valeurs représentables. Une grande matrice n'est pas automatiquement une meilleure image. Le redimensionnement perd ou interpole de l'information ; l'affichage et le modèle peuvent utiliser des tailles différentes.

### 3.4 [E] Formats

| Format | Caractéristiques | Rôle dans le projet |
|---|---|---|
| DICOM | Standard d'échange d'informations médicales, objets structurés, métadonnées, pixels natifs ou compressés selon syntaxe | Originaux de certaines sources ; décodage Data si nécessaire |
| PNG | Compression sans perte des valeurs encodées ; profondeur variable ; métadonnées possibles | Interface P0 ; exemple autorisé ; ne pas présumer 8 bits |
| JPEG | Formats JPEG courants à compression avec perte ; variantes différentes ; métadonnées possibles | Interface P0 ; respecter la qualité d'origine |

Un fichier DICOM n'est pas seulement une image avec extension `.dcm`. Il peut ne pas contenir d'image, être multiframe ou représenter une autre modalité. PNG/JPEG peuvent aussi contenir des informations identifiantes. Une conversion DICOM → PNG ne garantit ni anonymisation ni conservation de la dynamique d'origine. On ne reconvertit pas systématiquement les originaux en JPEG.

### 3.5 [E] Organisation DICOM

Le standard DICOM (Digital Imaging and Communications in Medicine) définit notamment des objets, attributs, encodages et mécanismes d'échange ; le MVP n'implémente ni PACS ni réseau DICOM. Pour un fichier DICOM Part 10 usuel : préambule de 128 octets, préfixe `DICM`, métadonnées du fichier, puis dataset d'éléments. Des datasets DICOM hors enveloppe Part 10 existent ; l'absence de préfixe ne suffit pas à prouver que le contenu n'est pas DICOM. Ne pas forcer la lecture d'un fichier inconnu pour l'accepter.

Un élément possède un tag (groupe, élément) en hexadécimal, une représentation de valeur (VR), une longueur et une valeur selon l'encodage. Exemple : `(0028,0010)` Rows. Le modèle d'information distingue patient, étude, série et instance ; un patient peut avoir plusieurs études/images. Ces identifiants ne sont pas interchangeables. Un UID identifie un objet DICOM ; il n'est pas une garantie de groupement patient ni d'anonymisation. Source, version, identifiants autorisés et provenance seront traités par G02–G04.

| Attribut DICOM | Tag | Utilité / prudence |
|---|---|---|
| Modality | (0008,0060) | Indice de modalité, DX/CR notamment ; vérifier la cohérence source |
| ViewPosition | (0018,5101) | AP/PA si renseigné ; absent ou contradictoire possible |
| Rows / Columns | (0028,0010) / (0028,0011) | H/W ; vérifier avec matrice décodée |
| SamplesPerPixel | (0028,0002) | Nombre de composantes ; gris attendu = 1 |
| PhotometricInterpretation | (0028,0004) | Interprétation/polarité, MONOCHROME1/2 |
| BitsAllocated / BitsStored | (0028,0100) / (0028,0101) | Bits du conteneur / bits significatifs |
| HighBit | (0028,0102) | Position du bit significatif supérieur ; normalement BitsStored−1 pour ce module |
| PixelRepresentation | (0028,0103) | 0 non signé, 1 signé |
| NumberOfFrames | (0028,0008) | Nombre de frames lorsque applicable ; ne pas sélectionner arbitrairement la première |
| PixelData | (7FE0,0010) | Octets natifs/encapsulés, à décoder |
| TransferSyntaxUID | (0002,0010) | Encodage et compression ; métadonnées fichier |
| PixelPaddingValue | (0028,0120) | Valeur de remplissage éventuelle, pas nécessairement signal anatomique |
| RescaleSlope / Intercept | (0028,1053) / (0028,1052) | Transformation linéaire si applicable |
| WindowCenter / Width | (0028,1050) / (0028,1051) | Paramètres éventuels d'affichage |
| PixelSpacing | (0028,0030) | Espacement en mm (ligne, colonne), si présent et approprié |
| BurnedInAnnotation | (0028,0301) | Indice seulement, pas preuve d'absence d'identifiants |
| PatientID / StudyInstanceUID / SOPInstanceUID | (0010,0020) / (0020,000D) / (0008,0018) | Identifiants à contrôler, jamais afficher/brutalement publier |

Les tags ci-dessus sont des mots-clés du standard, pas de nouvelles colonnes Parquet. Plusieurs sont optionnels selon l'objet. Ne pas rejeter systématiquement un tag optionnel absent ; ne jamais fabriquer une valeur. Les images converties par une collection peuvent avoir des métadonnées réduites. L'inventaire de chaque source est à vérifier. [R3, R4]

### 3.6 [E] Décodage, photométrie et rendu

`PixelData` contient des octets, pas directement une matrice interprétable. Le décodeur tient compte de la syntaxe, de l'organisation des bits, du signe, des dimensions et de la compression. Avec pydicom, `pixel_array` est l'interface prévue pour obtenir un tableau ; elle ne garantit pas à elle seule un affichage médical correct. Une compression peut demander un codec compatible. Vérifier les dimensions annoncées et le dtype effectif après décodage.

MONOCHROME1 : les plus faibles valeurs doivent être rendues claires après les transformations de présentation pertinentes. MONOCHROME2 : les plus faibles valeurs doivent être rendues sombres. Une représentation commune peut nécessiter une inversion de polarité, mais pas une inversion aveugle des octets. Une LUT de présentation existante peut changer le traitement requis : éviter la double inversion. Les données signées doivent conserver leur signe jusqu'à la transformation appropriée.

```text
Original immuable
    → inspection métadonnées + garde-fous
    → décodage numérique (H,W)
    → transformations de modalité si applicables
    → politique de polarité/dynamique explicitement définie
    ├─→ rendu d'affichage autorisé (zoom indépendant)
    └─→ recette IA canonique versionnée → tenseur
```

Ce schéma est conceptuel : la recette et son ordre exact pour la branche IA seront validés en G03/contrat IA selon les données, y compris padding, LUT, interpolation, orientation et normalisation. Pour la branche affichage, le pipeline DICOM peut appliquer Modality LUT, VOI LUT puis transformations de présentation. Une CXR n'est pas automatiquement exprimée en unités Hounsfield (CT). [R3–R5]

### 3.7 [A] Fenêtrage, compression, géométrie

Une LUT (Look-Up Table) associe une valeur d'entrée à une valeur de sortie ; le fenêtrage sélectionne une plage de valeurs pour le contraste visuel. Plusieurs fenêtres ou fonctions peuvent exister. Le réglage utilisateur ne doit pas changer silencieusement le tenseur IA. La syntaxe de transfert décrit l'encodage (par exemple natif, JPEG 2000 ou RLE) ; les codecs ne sont choisis qu'après inventaire réel et vérification étape 10. Ne pas transformer arbitrairement une syntaxe avec perte en « sans perte » pour prétendre récupérer le signal original. Pixel spacing décrit des distances selon le contexte et la calibration ; ne pas mesurer une lésion ou une taille anatomique à partir de pixels seuls, particulièrement en radiographie projetée.

## 4. Fondements mathématiques utiles

### 4.1 [E] Atténuation : intuition physique

Modèle simplifié monochromatique : `I = I0 exp(−μ d)` pour un matériau homogène ; I0 et I sont des intensités, μ est un coefficient d'atténuation en cm⁻¹, d en cm. Pour plusieurs couches, `I/I0 = exp(−Σ μ_i d_i)`. Exemple fictif : μd = 0,7 → I/I0 ≈ 0,497. Cette relation illustre la projection ; diffusion, spectre, détecteur et traitement réel rendent l'image plus complexe. Ne pas déduire des coefficients physiques à partir d'un PNG de dataset.

### 4.2 [E] Bits et signe

Un bit a deux états ; n bits permettent 2^n codes. Non signé : [0, 2^n−1]. Signé (complément à deux) : [−2^(n−1), 2^(n−1)−1].

| BitsStored | Non signé | Signé |
|---:|---:|---:|
| 8 | 0 à 255 | −128 à 127 |
| 12 | 0 à 4095 | −2048 à 2047 |
| 16 | 0 à 65535 | −32768 à 32767 |

Un objet 12 bits stockés dans un conteneur 16 bits occupe habituellement 2 octets par échantillon natif et non 1,5. La plage théorique n'est pas la plage réellement observée. Une erreur `uint16` → `uint8` directe peut perdre des bits (ex. 256 → 0 par réduction modulo 256 dans une conversion non saturante), et `int16` → `uint16` peut transformer −1 en 65535. Toujours vérifier dtype et règle explicite de conversion.

### 4.3 [E] Transformation et polarité

Si le protocole et les attributs applicables définissent une transformation linéaire : `y = m x + b`. Exemple fictif x=500, m=2, b=−100 → y=900 ; ne pas interpréter cette valeur comme HU sur CXR.

Pour une plage explicitement définie [a,b], b>a : `u = clip((x−a)/(b−a),0,1)`. Pour illustrer une polarité inversée sans autre LUT : `u_inv = 1−u`. Si x vaut a, u=0 et u_inv=1 ; si x vaut b, u=1 et u_inv=0. Pour [0,4095], x=1024 donne u≈0,2501, u_inv≈0,7499. L'inversion doit être appliquée exactement une fois quand requise. Une plage constante b=a doit déclencher un traitement documenté (ne pas diviser par zéro, signaler qualité). Les valeurs padding ne doivent pas guider la dynamique sans décision explicite.

Quantification illustrative 8 bits : `q = round(255 u)`. Avec u=0,25, q=64 ; la réduction de profondeur est irréversible. Ce calcul n'est **pas** la recette canonique du projet. Les limites a/b, éventuel clipping, politique de pixels constants et dtype seront fixés après audit, sans estimer de paramètres sur le test final.

### 4.4 [A] Fenêtre linéaire et redimensionnement

Exemple pédagogique simple (pas la définition normative de la VOI LUT DICOM) : pour centre c et largeur w>0, a=c−w/2, b=c+w/2, appliquer le clipping de §4.3. Avec c=1000 et w=400, a=800, b=1200 ; x=900 → 0,25. La fonction DICOM LINEAR utilise des conventions de demi-pixel et w−1 ; ne pas implémenter ce raccourci comme VOI LUT normative. Référer aux fonctions documentées et vérifier les attributs.

Pour une image H×W redimensionnée vers h×w sans conservation du ratio : facteurs `s_y=h/H`, `s_x=w/W`. Exemple 1024×2048 vers 224×224 : s_y=0,21875 ; s_x=0,109375 ; distorsion du ratio 2:1 vers 1:1. Un resize proportionnel suivi d'un padding est une alternative, non choisie ici. Les coordonnées exactes dépendent des conventions d'interpolation (centres de pixels) ; G03 définit la recette, G09 la géométrie inverse et les tests. Ne pas promettre une inversion exacte d'un crop.

## 5. Dimensions, types et mémoire

Pour des échantillons natifs non compressés de taille entière en octets : `octets = F × H × W × C × (BitsAllocated/8)`. F = frames. Pour un tableau décodé : utiliser `F × H × W × C × itemsize` ; ce nombre peut différer du stockage natif (bits empaquetés, type promu, etc.). Les en-têtes, padding et compression empêchent de déduire la taille du fichier DICOM exact par cette formule. 1 Mo = 1 000 000 octets ; 1 Mio = 1 048 576 octets ; 1 Go = 10^9 octets. Les enveloppes projet sont des Go décimaux de planification.

| Représentation fictive | Dimensions | Type | Octets | Mio |
|---|---|---|---:|---:|
| Image grise | 1024×1024 | uint16 | 2 097 152 | 2 |
| Image grise transformée | 1024×1024 | float32 | 4 194 304 | 4 |
| RGB pleine taille | 1024×1024×3 | float32 | 12 582 912 | 12 |
| Entrée IA | 3×224×224 | float32 | 602 112 | 0,5742 |
| Batch de 16 | 16×3×224×224 | float32 | 9 633 792 | 9,1875 |
| Batch de 32 | 32×3×224×224 | float32 | 19 267 584 | 18,375 |

Démonstration : 224×224=50 176 ; ×3=150 528 ; ×4=602 112 octets (588 Kio). Pour un batch B multiplier par B. Cette mémoire représente uniquement l'entrée, pas activations, poids, gradients, buffers, copies, décodeurs, CUDA ni workers. Un modèle convolutif n'est pas nécessaire pour comprendre ces tailles ; ses paramètres sont étudiés dans G05/G06.

Flux de formes (exemple nominal conditionnel) : `[H,W]` gris → `[h,w]` → `[h,w,3]` HWC ou directement `[3,h,w]` CHW → `[B,3,224,224]` NCHW, float32 après recette. Un `unsqueeze` ajoute une dimension de taille 1 ; répéter trois canaux ajoute des valeurs ; permuter les axes change leur ordre. `reshape` ne remplace pas une transposition HWC→CHW. Normaliser ne change pas la forme. Vérifier le nombre de frames et le canal avant transformation ; ne pas interpréter une pile F×H×W comme HWC.

[A] Avec un pixel spacing fictif (0,2 mm, 0,3 mm) et un déplacement de 10 lignes et 20 colonnes, la distance dans le plan échantillonné est `sqrt((10×0,2)^2+(20×0,3)^2) = sqrt(40) ≈ 6,32 mm`, si espacement approprié. Ce n'est pas une estimation de taille anatomique clinique.

## 6. Technologies sélectionnées et statut

Respect des décisions T04-01–05 et S05-01–04 : Python 3.12 de référence, Python 3.11 seulement en secours motivé ; pydicom 3.0.x, NumPy 2.x, Pillow 12.x, PyArrow 25.x et Pandas 2.3.x candidats selon 04 ; OpenCV headless 4.x seulement si besoin justifié ; codecs ciblés selon syntaxe et droits (pylibjpeg 2.x/plugins ou alternative contrôlée). Parquet pour les métadonnées, pas pour les pixels. PyTorch/torchvision 2.14.x/0.29.x candidats, CPU même paire obligatoire, 2.13.x/0.28.x en secours documenté ; CUDA 12.6 candidate sous conditions. Le traitement de pixels de G01 est d'abord CPU ; pas besoin de GPU pour comprendre ou tester des fixtures simples.

Les références de bibliothèque consultées en §19 n'établissent pas la compatibilité locale des versions. Aucun lock, patch, codec, pilote ou package n'est confirmé installé. `requirements/core.in`, `research.in`, `serve.in`, `constraints.in` et `locks/` restent la structure approuvée. Le profil serve ne nécessite pydicom/codecs que si DICOM UI P1 activé. Aucun nouvel outil obligatoire.

## 7. Entrées, sorties et interfaces concernées

Entrée future M1 : fichier source admissible en Bronze, métadonnées/annotations originales autorisées, identifiant source/version, référence de droits et checksum. Le décodeur travaille en mémoire sur une image à la fois. Sorties logiques : tableau décodé temporaire H×W, dtype, dimensions, information de photométrie, projection si connue, statut de lecture/qualité et raison d'échec, provenance ; pas de copie systématique des pixels. Les noms finaux seront définis dans `docs/contracts/data_schema.md`. Ne pas créer des colonnes synonymes ni des identifiants patients bruts par commodité.

M1 → M2 : références Bronze et métadonnées via manifeste Parquet privé, recette de prétraitement versionnée après audit ; aucun dataset transmis à l'API. G03 décide règles de qualité et labels ; G04 construit Gold ; G10 applique la recette figée à l'inférence. Les entrées et sorties de modèle à trois classes restent conditionnelles à l'audit. Contrats Data, IA, API non rédigés ici. M3 : PNG/JPEG et zoom simple P0 ; DICOM UI P1 seulement si décodage et droits vérifiés. Toute divergence entre rendu et tenseur doit être documentée.

## 8. Fichiers et chemins exacts (cibles V1.1)

| Chemin relatif à la racine | Rôle futur |
|---|---|
| `docs/guides/G01_imagerie_dicom.md` | Ce guide |
| `data/bronze/rsna/<source_release>/` | Originaux autorisés, immuables |
| `data/bronze/vindr_cxr/<source_release>/` | Externe réservé si autorisé ; accès évaluateur séparé |
| `data/metadata/bronze_inventory.parquet` | Inventaire privé, pas de pixels |
| `data/metadata/audits/` | Preuves et rapports privés |
| `src/pneumovision/data/ingest.py` | Inspection/inventaire source |
| `src/pneumovision/data/validate.py` | Contrôles de qualité, développés en G03 |
| `src/pneumovision/inference/preprocessing.py` | Fonction commune de décodage/transformation, recette en G03 et G10 |
| `configs/preprocess.yaml` | Recette de recherche, à formaliser ultérieurement |
| `notebooks/01_data_eda.ipynb` | Exploration pédagogique future, sorties privées nettoyées |
| `tests/fixtures/` | Fixtures non médicales synthétiques, générées pour les tests |
| `tests/data/test_pixels.py` | Tests pixels synthétiques |
| `docs/contracts/data_schema.md` | Interface à rédiger après G02 |
| `data/metadata/storage_budget.csv` | Mesures futures par poste |

Ne pas créer des modules de décodage redondants dans backend. Aucun fichier de cette liste, sauf le document G01 livré, n'est créé dans cette session. L'arborescence Git réelle reste à comparer ; les noms correspondent au référentiel 05/index 06.

## 9. Procédure future par sous-étapes

**Seulement après préparation validée, environnement étape 10 autorisé et reconfirmation J1.** La théorie peut être révisée sans accès aux fichiers médicaux. Avant toute acquisition, vérifier droits (G02), stockage et plan admissible. Les tests synthétiques peuvent précéder l'accès réel en réalisation.

| Sous-étape | Action future | Sortie observable / arrêt |
|---|---|---|
| 1 — matrice fictive | Créer mentalement puis dans une fixture une matrice 2×3 et une 16 bits | Valeurs/dtype/forme calculés à la main |
| 2 — métadonnées synthétiques | Préparer un objet DICOM non médical avec tags minimaux adaptés à la fixture | Inventaire attendu, aucune identité réelle |
| 3 — garde-fous | Contrôler syntaxe, taille, dimensions, frames, modalité attendue et budget mémoire avant décodage | Refus explicite des fichiers hors périmètre ; dimensions seules ne prouvent pas CXR |
| 4 — décodage | Lire une matrice synthétique signée/non signée, vérifier forme et dtype | Valeurs exactes de fixture ; codec inconnu → refus |
| 5 — polarité | Comparer deux fixtures MONOCHROME1/2 dont le rendu attendu est connu | Test de polarité, pas de double inversion |
| 6 — forme IA | Tracer resize et canaux avec valeurs artificielles ; vérifier axes | Dimensions attendues, sans figer le resize final |
| 7 — intégration | Faire relire à M2 les entrées/sorties et à M3 la séparation affichage/IA | Contrat Data puis IA, preuves futures ; pas de copie des originaux |
| 8 — sources autorisées | Après G02 et autorisations, appliquer inspection à un échantillon interne prévu | Inventaire des tags, syntaxes et anomalies ; si manque d'accès, rester synthétique |

Ne pas ouvrir VinDr pour explorer des performances ou choisir les transformations d'entraînement. Les inspections d'éligibilité de l'externe sont strictement préspécifiées, contrôlées, et ne servent pas au tuning. Un manque de codec ou de droits bloque l'image, non la sécurité du protocole.

## 10. Exemples pédagogiques et exercices corrigés

**Exemple fil rouge fictif [E] :** DICOM H=2, W=3, SamplesPerPixel=1, BitsAllocated=16, BitsStored=12, HighBit=11, PixelRepresentation=0, MONOCHROME1, une frame native. Matrice décodée :

```text
[[   0, 1024, 2048],
 [3072, 4095,  512]]
```

Mémoire 2×3×2=12 octets hors en-têtes. Normalisation illustrative par 4095 puis inversion de polarité : première ligne ≈ `[1, 0.750, 0.500]` ; deuxième ≈ `[0.250, 0, 0.875]`. Ces valeurs servent à vérifier la compréhension de l'inversion seule, pas une recette approuvée. Un rendu RGB répété à cette taille aurait forme `[2,3,3]` HWC ; en CHW `[3,2,3]`. Les indices H/W restent 2 et 3 même si le tableau possède trois canaux.

**Exercices — résoudre avant de lire les corrections.**

1. [E] Une radiographie AP possède 2048 lignes, 1536 colonnes, 12 bits significatifs dans 16 bits, non signée. Combien de pixels, quelles valeurs possibles, combien d'octets et de Mio décodés en uint16 ?
2. [E] Pourquoi 16 bits alloués ne prouvent-ils pas 65 536 valeurs utiles ? Quelle plage si 12 bits signés ?
3. [E] Avec une matrice `[0, 100, 200]`, plage [0,200], calculer le rendu normalisé MONOCHROME2 puis l'inversion illustrative MONOCHROME1. Que faire si tous les pixels sont identiques ?
4. [E] Une image grise 3000×2000 passe à RGB 224×224, float32 ; calculer mémoire entrée d'une image et d'un batch 8. Combien de mémoire le décodage source uint16 consomme-t-il avant resize ?
5. [E] Un fichier dit `.dcm` annonce trois frames et une projection inconnue. Peut-on utiliser la première frame, la renommer PA et l'ajouter au train ? Justifier.
6. [E] Un fichier PNG possède une annotation nominative incrustée. Peut-il être mis en démo publique parce qu'il n'a plus de tags DICOM ?
7. [A] Un DICOM compressé de 500 000 octets donne une matrice 2048×2048 uint16. Calculer la taille décodée, expliquer pourquoi le ratio approximatif ne permet pas d'anticiper le pic mémoire réel.
8. [A] Pour une image 1200×800, calculer les facteurs de resize direct vers 224×224. Quelle information faut-il conserver pour superposer une carte de chaleur ?

**Corrigés :**

1. 2048×1536=3 145 728 pixels ; 0–4095 ; ×2=6 291 456 octets=6 Mio. La taille du fichier n'est pas déduite.
2. Les 12 bits significatifs définissent 4096 codes, même si le conteneur est 16 bits. En signé : −2048 à 2047.
3. `[0,0.5,1]` puis `[1,0.5,0]`. Plage constante : éviter division par zéro ; signaler, appliquer la future règle de qualité documentée.
4. Une entrée 602 112 octets ; batch 8 = 4 816 896 octets ≈ 4,594 Mio. Décodage source : 3000×2000×2=12 000 000 octets ≈ 11,44 Mio ; temporaires supplémentaires non inclus.
5. Non. Une pile multiframe n'est pas automatiquement une CXR simple ; vérifier objet et politique. Projection inconnue reste inconnue ; exclusion/inspection selon contrat, pas d'admission arbitraire.
6. Non. Les pixels peuvent contenir des identifiants et le PNG des métadonnées ; droits et revue de confidentialité indispensables.
7. 2048²×2=8 388 608 octets=8 Mio ; rapport ≈16,78 par rapport au fichier total, non un taux codec exact ; les buffers, copies, conversions et frames supplémentaires changent le pic.
8. s_y=224/1200≈0,1867 ; s_x=224/800=0,28 ; garder dimensions d'origine, orientation, resize, conventions de coordonnées, crop/pad et paramètres d'interpolation ; G09 traitera la projection inverse. Ne pas inventer une géométrie absente.

## 11. Questions de validation des connaissances

À poser sans montrer le corrigé précédent :

- Quelle différence entre projection AP et PA et entre CXR et CT ?
- Pourquoi une même image peut-elle avoir deux rendus différents sans changement des pixels d'origine ?
- Quelles informations les tags BitsAllocated, BitsStored et PixelRepresentation fournissent-ils séparément ?
- Pourquoi `PixelData` n'est-il pas directement un tableau de gris ?
- Comment éviter la double inversion MONOCHROME1 et une conversion signée incorrecte ?
- Calculer la mémoire d'une matrice 512×1024 float32, puis d'un batch `[4,3,224,224]` ; expliquer pourquoi ce n'est pas la VRAM totale.
- Quel risque introduit le remplacement d'une projection inconnue par PA ?
- Quelle différence entre pseudonymisation, désidentification et droit de diffusion ?
- Quel module partage le prétraitement et pourquoi le zoom UI ne doit-il pas modifier le tenseur ?
- Si RSNA est inaccessible, une fixture synthétique démontre-t-elle une capacité de classification médicale ?

Critère pédagogique proposé (pas une décision scientifique) : répondre correctement à au moins 8/10, et obligatoirement aux questions sur la photométrie, les dimensions, la confidentialité et l'absence de preuve scientifique. Revoir les erreurs avant implémentation ; aucun score actuel.

## 12. Commandes futures — ne pas exécuter maintenant

Aucune installation ou acquisition n'est demandée. Les commandes suivantes ne sont que des repères pour une future session, après résolution de l'environnement. Les fichiers/tests sont des cibles et doivent exister avant exécution.

**Windows CMD**, depuis le dépôt existant (remplacer le chemin fictif) :

```bat
cd /d "C:\chemin\vers\PneumoVision-AI"
git rev-parse --show-toplevel
python --version
python -m pip show pydicom numpy Pillow
python -m pytest tests/data/test_pixels.py -q
```

| Commande | But / sortie future | Erreur fréquente |
|---|---|---|
| cd / git rev-parse | Confirmer racine réelle, pas un second dépôt | Chemin faux : arrêter et corriger |
| python --version | Vérifier interpréteur du profil research | Mauvais venv/version : suivre étape 10 |
| pip show | Lire métadonnées locales des packages, sans installer | Package absent : noter blocage, aucune installation implicite |
| pytest | Lancer les tests pixels synthétiques écrits ultérieurement | Fichier absent ou module non résolu : vérifier étape et profil, ne pas déclarer réussite |

**Colab/Kaggle** (uniquement environnement autorisé ; aucune image médicale envoyée ici) : dans un notebook de réalisation, `!python --version`, `!python -m pip show pydicom numpy Pillow`, puis `!python -m pytest tests/data/test_pixels.py -q` seulement si le dépôt autorisé est déjà présent et le cwd correct. Éviter la duplication des données et les téléchargements automatiques de fixtures distantes. Des versions préinstallées ne constituent pas un lock. Les essais synthétiques n'ont pas besoin de GPU. **Docker** : non nécessaire pour G01 ; contexte et tests runtime relèvent de G14, notamment si DICOM UI P1 est activé. Aucune commande de build ici.

## 13. Tests futurs et résultats attendus (non exécutés)

Les assertions sont des spécifications de tests, pas des résultats observés. Fixtures synthétiques générées localement, sans UID ou identifiants réels, sans téléchargement de `pydicom.data` ni de poids. Ne pas incorporer de radiographie médicale même « exemple » sans droits vérifiés.

| ID local de test | Scénario | Assertion attendue | Type |
|---|---|---|---|
| PIX01 | Matrice 2×3 native uint16, 12 bits | Forme (2,3), valeurs et dtype conformes | Unitaire |
| PIX02 | Valeurs signées −2048, −1, 0, 2047 | Signe et valeurs conservés | Unitaire |
| PIX03 | Fixtures de polarité opposée | Rendu canonique identique après transformation adaptée, inversion unique | Unitaire |
| PIX04 | Image constante / padding | Pas de NaN/inf silencieux ; statut explicite selon recette validée | Unitaire |
| PIX05 | Fichier tronqué / tag essentiel incohérent | Erreur contrôlée sans prédiction ni données sensibles | Unitaire |
| PIX06 | Dimensions démesurées / frames non supportées | Rejet avant allocation disproportionnée ; limites chiffrées à définir | Unitaire |
| PIX07 | Syntaxe compressée non prise en charge | Erreur claire, aucun remplacement silencieux | Unitaire |
| PIX08 | Orientation et image non carrée synthétique | Axes et géométrie conformes à la recette ; pas de flip arbitraire | Unitaire |
| PIX09 | Identifiant fictif incrusté ou métadonnée fictive sensible | Exemple exclu de publication/logs ; contrôle manuel si nécessaire | Intégration |
| PIX10 | Même fixture et recette recherche/inférence | Tenseurs identiques ou tolérance justifiée et fixée avant test | Intégration avec G10 |
| PIX11 | Lecture et contrôle d'intégrité d'un original synthétique | Hash avant/après inchangé ; aucune copie Silver/Gold d'image | Intégration avec G03/G04 |

Fichiers cibles : `tests/data/test_pixels.py` ; intégration ultérieure `tests/models/test_preprocessing.py` et `tests/integration/test_pipeline.py`. Les codecs compressés effectivement utilisés seront testés avec fixtures appropriées autorisées ; aucune prise en charge générale n'est garantie. Attacher dans le dépôt privé la date, commande, OS/profil, version, résultat réel et erreur nettoyée. Contrôle de mémoire/temps à l'étape 10 selon autorisation puis réalisation ; les tests de qualité ne constituent pas validation clinique.

## 14. Erreurs possibles, causes et résolution future

| Symptôme | Cause possible (à vérifier) | Action future sûre |
|---|---|---|
| InvalidDicomError | Fichier non DICOM, tronqué ou absence d'enveloppe Part 10 | Vérifier source/format ; ne pas utiliser force=True pour accepter n'importe quel contenu |
| Impossible de décoder une compression | Codec absent/incompatible ou syntaxe incorrecte | Inventorier syntaxe, vérifier documentation et droits ; codec ciblé à étape 10 ; rejeter sinon |
| Image négative | Polarité MONOCHROME1 non traitée ou inversion double | Inspecter attributs/LUT et fixture connue ; corriger recette versionnée |
| Image noire/blanche | Mauvaise plage, valeurs padding, cast 8 bits prématuré ou image constante | Contrôler min/max/dtype, éviter division nulle, audit G03 |
| Forme inattendue | Confusion frames/canaux, H/W inversés | Vérifier NumberOfFrames, SamplesPerPixel, shape ; ne pas reshape arbitrairement |
| Valeurs très grandes après conversion | Perte de signe | Conserver dtype approprié, vérifier PixelRepresentation |
| Mémoire saturée | Décompression, tableaux dupliqués, workers multiples | Précontrôle, lecture sélective, traiter une image à la fois, profiler ultérieurement |
| Image affichée différente de l'entrée IA | Transformations UI mélangées au modèle | Isoler rendu et recette ; test de cohérence G10/G12 |
| Patient ou projection non identifiables | Métadonnées absentes/altérées | Statut inconnu et preuve d'audit ; pas de valeur devinée |

Ne pas loguer le dataset DICOM complet, le chemin nominatif ni les pixels pour déboguer. Utiliser des identifiants techniques autorisés et erreurs minimales.

## 15. Optimisation stockage, RAM, CPU, GPU

Budget 0 DH et 100 Go cible, non mesurés : Bronze/archives 65, manifestes/audits 3, cache 7, artefacts 7, Python 8, Docker 7, réserve 3 Go. Ne pas réallouer sans accord. Une seule copie physique des originaux autorisés, Silver/Gold logiques, aucun pixel dans Parquet. Les archives et extractions coexistantes comptent dans le pic Bronze ; suppression seulement si autorisée, originale préservée et preuve d'intégrité disponible. Cache optionnel 7 Go, invalidation par hash source et recette, purge contrôlée ; pas de cache global illimité.

Exemple fictif : 10 000 images de 1024² uint16 non compressées = 20,97152 Go de pixels bruts ; avec une archive simultanée hypothétique de 15 Go, le poste Bronze atteint au moins 35,97 Go avant en-têtes et autres fichiers. Cela n'est pas la taille de RSNA ni de VinDr. Calculer séparément espace sur disque, mémoire décodée et pic des temporaires.

CPU : inspection metadata-only lorsque possible (pydicom `dcmread` avec `stop_before_pixels=True` pour inspection sans pixels, en sachant que certains attributs ultérieurs ne seront pas lus) ; vérifier fichiers et limites avant décodage ; traiter à la demande ; pas de concaténation de tous les tableaux en RAM. Utiliser dtype adapté, différer conversion float32 et expansion RGB pleine résolution quand la recette le permet. Une optimisation ne doit jamais modifier les résultats silencieusement. Windows : démarrer avec peu de workers, G04 détaillera DataLoader. GPU : aucun besoin G01 ; G05–G07 mesureront mémoire et batch. Ne pas envoyer les données vers Colab/Kaggle sans droits ; quotas gratuits non garantis.

Renseigner ultérieurement `data/metadata/storage_budget.csv` (poste, limite, mesure, date, preuve, responsable, action) ; alertes 80/90/100 Go et respect des plafonds de postes. Ne pas consommer la réserve sans approbation. G02/G04 gèrent le volume et l'échantillonnage ; G01 fournit seulement les calculs.

## 16. Sécurité, confidentialité, licences et limites scientifiques

[E] Ne jamais traiter des données sans autorisation ni importer des fichiers de patients dans ChatGPT, GitHub public ou une démo. Même un identifiant pseudonymisé reste sensible selon le contexte. La désidentification exige une politique adaptée : tags standard/privés, identifiants, textes libres, dates, overlays, pixels incrustés, chemins, noms de fichiers, droits d'accès. Supprimer PatientName ou convertir en PNG n'est pas suffisant ; BurnedInAnnotation=NO n'est pas une preuve absolue. Le profil DICOM PS3.15 décrit des options de confidentialité, mais son application ne garantit pas à elle seule une conformité juridique [R6]. Ne pas improviser un algorithme d'anonymisation automatique.

Respecter licence/DUA pour stockage, utilisation, partage interne, cloud, diffusion de données et poids. G02 est propriétaire de ces vérifications et des plans d'accès. Original immuable et privé, aucune journalisation des métadonnées nominatives, traitement temporaire, aucune réinjection de l'upload dans le train. Les restrictions du public doivent être plus fortes qu'une validation de suffixe : exemples explicitement autorisés ; pas d'examen réel de patient en public.

Limites scientifiques : biais AP/PA, âge, appareils, traitements des sources, artefacts, texte incrusté et annotations hétérogènes ; absence de métadonnée ≠ absence d'anomalie ; aucune preuve de généralisation avant test indépendant. Ne pas utiliser VinDr (train ou test) dans le développement, ni le NIH comme externe à RSNA. Grad-CAM n'est pas une localisation validée. La géométrie ou la photométrie seules ne prouvent pas la qualité clinique. Aucun résultat ou seuil de performance n'est avancé.

## 17. Livrables et critères d'acceptation

**Livrable documentaire actuel :** ce fichier uniquement, 20 rubriques, exemples et corrections fictifs, références officielles vérifiées en §19, chemins de 05 et index 06, distinction E/A, aucune installation/code applicatif. Les 38 décisions restent inchangées.

Checklist de validation documentaire G01 (à approuver par la porteuse) :

- [ ] Je distingue AP/PA/profil, CXR/CT et le caractère non diagnostique du projet.
- [ ] Les tags, bits, dtype, photométrie, calculs de dimensions/mémoire et limites sont suffisamment expliqués.
- [ ] Le décodage Data P0 est séparé de DICOM UI P1 et de la recette canonique à définir.
- [ ] Les exemples sont synthétiques et les corrections vérifiables à la main ; commandes et tests sont futurs.
- [ ] Les chemins et responsabilités sont conformes au référentiel ; aucune technologie nouvelle imposée.
- [ ] Les droits, plans A/B/C, stockage, confidentialité et indépendance du test sont respectés.
- [ ] Les sources officielles et les dépendances G02/G03/G04/G10 sont identifiées ; aucune définition de contrat anticipée comme finale.
- [x] Validation explicite de G01 reçue avant G02.

**Livrables futurs de réalisation :** tests pixels synthétiques et preuves, inspection autorisée et inventaire des syntaxes/attributs, règles de décodage et erreurs documentées dans les modules existants et le contrat Data/recette, revue croisée M1/M2. Acceptation technique seulement après exécution et preuves ; aucun résultat attendu n'est déclaré obtenu.

## 18. Solutions de secours et distinction MVP/extensions

| Situation | Action prévue |
|---|---|
| Source DICOM autorisée et codec supporté | Traitement Data P0, contrôle et conservation des originaux |
| Codec inconnu ou fichier non admissible | Exclure/documenter ; vérifier solution ciblée, ne pas convertir par perte sans accord |
| DICOM UI trop coûteux | Désactiver P1 ; conserver PNG/JPEG et zoom P0 ; le traitement Data nécessaire demeure |
| Complément CheXpert inaccessible/incompatible | Plan B : RSNA seul + externe admissible ; pas de prétention multisource |
| Aucune source externe admissible à temps | Plan C : RSNA seul, test interne groupé, validation externe différée |
| RSNA non admissible | Arrêt expérimental ; tests techniques synthétiques seulement, pas de MVP IA fonctionnel revendiqué |
| GPU/cloud indisponible ou non autorisé | CPU et sous-ensemble raisonné dans les plans approuvés ; pas de dépense ni contournement |

Plan A prioritaire : RSNA + complément compatible approuvé ; VinDr entièrement réservé au test externe (partition consensus officielle candidate), PadChest alternative externe soumise à accord. Aucun plan n'est opérationnellement Go aujourd'hui. P1 : DICOM interface, contraste/luminosité avancés si testés. P2 : PACS, CT, IRM, 3D, segmentation/localisation supervisée hors MVP. Cornerstone3D facultatif. Hébergement en ligne conditionnel ; Docker local obligatoire, indépendamment du repli Data. Ne pas changer la tâche ou le mapping sans avenant approuvé.

## 19. Ressources officielles vérifiées

Consultation documentaire le **27 novembre 2026** (pages web consultées/retrouvées dans cette session, aucun fichier médical ni programme téléchargé). Les titres/sections ci-dessous servent à l'apprentissage futur, pas à déclencher les commandes d'installation présentes dans ces pages. La sélection P0/P1 pédagogique n'est pas une modification des priorités fonctionnelles. Les durées sont reportées à l'étape 8.

| ID / priorité | Source et lien direct | Partie à étudier / objectif |
|---|---|---|
| R1 E | ACR/RSNA, RadiologyInfo, [Chest X-ray (Radiography)](https://www.radiologyinfo.org/info/chestrad) | How does the procedure work? / How is the procedure performed? — atténuation, projection et acquisition |
| R2 E | ACR/RSNA, [How to Read Your Chest X-ray Report](https://www.radiologyinfo.org/en/info/article-chest-xray-report) | Comprendre le rôle de l'examen et du contexte ; pas d'apprentissage diagnostique |
| R3 E | NEMA DICOM PS3.3, [C.7.6.3 Image Pixel Module](https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.3.html) | Description des pixels, photométrie, bits, dimensions et interprétation ; référence normative |
| R4 E | pydicom 3.0.2, [Pixel Data – Part 1](https://pydicom.github.io/pydicom/stable/tutorials/pixel_data/introduction.html) | Introduction, encodage natif/compressé, conversion vers ndarray ; ne pas exécuter les exemples qui récupèrent des données |
| R5 E/A | pydicom 3.0.2, [Working with Pixel Data](https://pydicom.github.io/pydicom/stable/guides/user/working_with_pixel_data.html) | Dataset.pixel_array, Modality LUT, VOI LUT ; approfondissement des codecs |
| R6 E | NEMA DICOM PS3.15, [E.3 Basic Application Level Confidentiality Options](https://dicom.nema.org/medical/dicom/current/output/chtml/part15/sect_E.3.html) | Clean Pixel Data et autres options de confidentialité ; limites de suppression des tags |
| R7 A | pydicom 3.0.2, [Pixel Data API](https://pydicom.github.io/pydicom/stable/reference/pixels.html) | Fonctions de décodage et de traitement ; préparer tests futurs |
| R8 A | torchvision, [densenet121](https://docs.pytorch.org/vision/stable/models/generated/torchvision.models.densenet121.html) | Formes CHW/BCHW et transformations des poids ImageNet ; G06/G10 fixent recette et compatibilité |

Ordre conseillé : R1 → R3 → R4 → R5 → R6 ; R2, R7 et R8 en complément selon besoin. R1–R8 ont été retrouvées dans les résultats publics ; R3–R6 ont été ouvertes directement. Le document ACR détaillé de pratique radiographique a retourné un accès refusé et n'est pas retenu comme référence vérifiée. Les sections de documentation ne prouvent pas la disponibilité des codecs, des données ou des licences du projet ; le détail des sources de datasets relève de G02. Les calculs et exercices de ce guide sont des exemples originaux, pas des mesures issues de ces références. Les pages « current/stable » peuvent évoluer : consigner leur version à l'étape 10.

## 20. Prompt de la future session d'apprentissage et réalisation G01

> Nous sommes en phase réalisation de PneumoVision AI, après validation de la préparation, reconfirmation J1 et autorisations applicables. Utilise `docs/guides/G01_imagerie_dicom.md` validé, les décisions consolidées et les contrats Data/IA approuvés. Accompagne-moi dans G01 en petites sous-étapes : explique AP/PA, pixels, DICOM, bits, photométrie et mémoire ; fais-moi résoudre les exercices de dimensions avant correction. Commence par des fixtures synthétiques non médicales, explique chaque entrée/sortie et chaque ligne utile, puis guide-moi pour vérifier le profil research et développer les tests dans les chemins V1.1 existants, sans dupliquer le moteur. Attends mes sorties réelles avant de déclarer un test réussi. N'acquiers aucune donnée sans autorisation et ne charge pas le test externe pour le développement. Distingue théorie, résultats réellement exécutés et limites. À la fin, indique fichiers, preuves, tests non exécutés, blocages et prochaine action ; attends ma validation.

---

### Bilan documentaire de la session S6.1 (hors rubriques pédagogiques)

Index V1.1 : validation explicite enregistrée sans changement de fond. G01 V1.0 : rédigé, validation attendue ; autres guides 0, contrats 0. Étape 6 : 1/15 guides rédigés, 0/15 validés, 0/3 contrats rédigés ; 5/11 étapes validées hors étape 0 (45,5 %). Aucun progrès d'implémentation attesté. Les 38 décisions sont conservées. Les copies récentes de DECISIONS(8), STATUS(8), 01(2) ont levé le blocage de réception documentaire ; commit Git non inspecté. Les chemins et priorités proviennent de l'index validé et de la structure 05 consultée précédemment. Pas de modification des registres dans cette session : reporter l'état ci-dessus dans `docs/management/STATUS.md` après comparaison avec Git ; DECISIONS inchangé. Ne pas remplacer le registre par une copie ancienne. Blocages ouverts : accès/droits, audit des annotations, groupe patient, tailles réelles, codecs, capacité machine et hébergement, accords individuels et date de départ du MVP. Tests techniques non exécutés ; vérifications limitées à la cohérence et aux références documentaires.

### Prompt suivant — préparation documentaire de G02 uniquement (après validation)

> Je valide explicitement `docs/guides/G01_imagerie_dicom.md` V1.0. Prépare uniquement G02 — Accès, licences et acquisition des datasets, dans `docs/guides/G02_acces_licences_datasets.md`, selon les 20 rubriques de l'index V1.1 et les 38 décisions. Vérifie les sources officielles RSNA/Kaggle, Stanford CheXpert, PhysioNet VinDr et BIMCV PadChest ; distingue conditions publiées et autorisations individuelles réelles, stockage local/cloud, partage, dérivés et diffusion des poids. Respecte les plans A/B/C, la réserve externe et le budget 0 DH/100 Go. Ne répète pas la théorie des pixels de G01. Propose des procédures et tests futurs, sans installation, demande d'accès effectuée en mon nom, acquisition ou développement. Fournis le Markdown téléchargeable, critères, limites, progression et prompt de formalisation du contrat Data selon l'index. Attends ma validation avant le contrat Data ou tout autre guide.


### Journal de validation finale — S6.1

La porteuse du projet valide explicitement G01 V1.0 sur le plan documentaire et autorise G02. Le contenu pédagogique et les 38 décisions restent inchangés ; les autres cases de la checklist sont des critères de maîtrise future, non des tests attestés. Le bilan précédent est historique. Aucun test, accès ou entraînement n’est attesté. L’état courant figure dans `docs/management/STATUS.md`. G02 doit être validé avant le contrat Data.

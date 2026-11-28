# G13 — Tests, intégration et sécurité | PneumoVision AI

**Version : V1.0 — finale validée explicitement sur le plan documentaire après corrections ciblées du 28 novembre 2026** · S6.16 · 28 novembre 2026  
**Chemin :** `docs/guides/G13_tests_integration_securite.md`  
**Pilote :** M3 ; M1 responsable des contrôles Data/droits, M2 responsable des contrôles IA/artefacts ; évaluateur habilité pour les tests réservés ; revue croisée des trois membres à attester.  
**Portée :** préparation uniquement. Tous les exemples sont fictifs et les tests `not_run`. Aucun test technique, installation, acquisition, développement applicatif, inférence, entraînement, mesure ou déploiement. Prototype de recherche, non clinique.  
**Référentiel :** DECISIONS consolidé 38 IDs (D01–10, A02-01–07, P3-1–6, T04-01–08, S05-01–07), étapes 01–05 et avenant de cohérence 01, index 06 V1.1 §§2–7, Data V1.1, IA/API V1.2 finales, G01–G12, STATUS S6.15. Copies disponibles dans l'espace de travail, pas le dépôt Git réel. Les contrats priment sur les fragments ci-dessous. C01 de G04 reste ouvert ; ne pas prétendre que la correction est incorporée. **[E] essentiel P0 ; [A] approfondissement pédagogique ; [P1] conditionnel ; [P2] hors MVP.**

## 1. Objectifs et acquis mesurables

À la fin de la future réalisation, l'étudiant sait transformer une exigence en assertion, distinguer preuve logicielle et preuve scientifique, choisir une fixture sans donnée patient, examiner la frontière Data/IA/API/UI, expliquer un défaut de concurrence et vérifier un rendu canonique dans un vrai navigateur. Il sait aussi justifier un refus de release en présence de droits inconnus, d'un test réservé accessible ou d'un bundle modifié. Un test vérifie une propriété observable dans un environnement donné ; il ne prouve pas que tout le système est correct.

Livrable attendu en réalisation : suite de tests maintenable dans les chemins validés, contrôles CI CPU sans données privées, dossier de preuves autorisées, revue Go/No-Go par périmètre. Pas de nouvelle architecture, de seuil universel de couverture, ni de service de sécurité obligatoire. L'étape 8 dimensionnera le temps de formation selon disponibilités. G14 possède Docker Compose et déploiement ; G15 synthétisera les preuves.

## 2. Prérequis et dépendances

- G01/G03 : pixels, formats, décodage et qualité ; G02 : droits et accès ; G04 : Dataset, groupement et splits. Relire DC01–DC32 et MC01/MC09–16/MC32–33.
- G05–G08 : dimensions, architecture, sélection et évaluations. Ne jamais apprendre le modèle à partir du test final. G09/G10 : géométrie, XAI, artefacts et identité. G11/G12 : six routes, erreurs, contrats HTTP, validation runtime, annulation et rendu.
- Connaissances minimales : Python, fonctions, listes, exceptions ; TypeScript, Promise et React. Pas besoin d'être expert en cybersécurité ; apprendre d'abord à décrire la propriété testée.
- Sources normatives : Data §§8–9 et matrice §13 ; IA §§3, 6–7, 9–13.1 ; API §§3–7, 9, 11–12, 14. Le code futur doit correspondre aux signatures réelles, pas à des noms de helper illustratifs.
- Environnement et locks à vérifier étape 10, audit étape 11 et confirmation J1. Droits, mapping exclusif, recette, isolation effective, capacité et plan réel restent conditionnels. Aucun accès automatique aux données ou aux poids en CI.

## 3. Concepts théoriques progressifs

### 3.1 [E] Qu'est-ce qu'un test ?

Un test met un système dans un état connu, déclenche une action puis compare le résultat à une attente explicite. AAA : Arrange (préparer une entrée), Act (appeler le comportement), Assert (vérifier la propriété). Le nettoyage fait partie du scénario. L'oracle est l'attente indépendante, par exemple la valeur écrite dans le contrat, un calcul manuel ou un invariant ; ne pas copier le résultat du programme pour fabriquer l'attente. Un test reproductible précise le commit, le profil, les versions, l'entrée, l'état initial, le verdict et les limites. Un test qui passe ne dispense pas de revoir la conception. Un test qui échoue peut révéler un bug de code, de fixture, de contrat, de dépendance ou d'environnement.

Exemple papier : un multipart sans fichier doit être refusé, pas créer une image de remplacement. L'assertion porte sur HTTP 400, le code public FILE_MISSING, l'absence d'appel IA et le nettoyage. Un simple `assert status != 200` masquerait une erreur 500 ou une route inexistante.

### 3.2 [E] Niveaux de tests et pyramide par risques

| Niveau | Question | Exemple projet | Limite |
|---|---|---|---|
| Unitaire | Une fonction respecte-t-elle son invariant ? | Décoder 4 octets LE ; refuser label hors K | Ne couvre pas le wiring réel |
| Contractuel | Producteur et consommateur partagent-ils le même langage ? | Schéma HTTP, nulls, dimensions et statuts | Ne prouve pas le rendu |
| Intégration | Deux composants coopèrent-ils réellement ? | Même PreparedImage pour predict et CAM ; projection JSON | Ne prouve pas tous les parcours |
| Système | Ensemble configuré correctement ? | Démarrage réel, readiness, six opérations, droits | Dépend du profil |
| E2E | Un utilisateur réalise-t-il le parcours complet ? | Exemple autorisé → upload → image/scores/overlay | Coûte plus de temps et RAM |
| Régression | Un ancien défaut revient-il ? | CONTEXT_MISMATCH ne devient plus partiel | Peut être à n'importe quel niveau |
| Smoke | Le minimum démarre-t-il et répond-il ? | Health et navigation, sans prétendre readiness | Rapide, non exhaustif |

Pyramide indicative : beaucoup de petits tests rapides, moins d'intégrations ciblées, peu de parcours E2E critiques. Pas de ratio imposé. Un risque élevé (fuite, identité erronée, overlay décalé, poids non sûrs) mérite une preuve transverse même s'il est rare. Prioriser : P0 bloquant avant confort ; P1 seulement si activé ; P2 différé. Un smoke vert avec readiness rouge n'autorise pas une démo réelle.

### 3.3 [E] Fixtures, doubles, assertions et paramétrisation

Fixture = préparation déterministe réutilisable : petit raster non médical asymétrique, tenseur synthétique, configuration toy, répertoire temporaire, réponse contractuelle fictive. Stub = retourne une réponse préparée ; mock = permet en plus de vérifier les interactions ; spy = observe les appels en conservant un comportement réel lorsque pertinent. Un fake est une implémentation simplifiée, pas la vraie release. Pytest propose `fixture`, `tmp_path`, `monkeypatch`, `raises`, `parametrize`. Vitest propose `vi.fn`, `vi.spyOn`, `vi.stubGlobal` ; nettoyer les doubles entre tests. Un mock utile vérifie l'absence de forward sur upload refusé, pas les performances du modèle. Chaque fixture a une origine, une licence si nécessaire, un usage et une taille bornée. Aucune radiographie réelle, aucun checkpoint restreint ni fichier hostile vivant dans Git/CI.

Tester positif (entrée admissible), négatif (violation précise) et limite (juste avant, à, juste après une borne approuvée). Si la borne n'est pas fixée, paramétrer le test à partir de la configuration de test, jamais en faire une limite de production. Les cas malformés sont de petits exemples inoffensifs, pas une charge visant un service public. Une vraie bombe de décompression n'est pas nécessaire : simuler une estimation hors borne ou utiliser un en-tête borné contrôlé, vérifier le rejet avant allocation. Tester la cause, le code exact, la réponse complète et les effets de bord.

### 3.4 [E] Pytest, FastAPI TestClient et HTTPX

`pytest` collecte des fonctions de test et rapporte les assertions. `TestClient` appelle l'application ASGI en processus sans ouvrir un port réseau. Employer le gestionnaire `with` quand le lifespan doit démarrer/terminer ; préparer une app de test injectée, sans release réelle par défaut. `raise_server_exceptions=False` permet de contrôler la réponse d'erreur externe, sans supprimer les assertions internes. HTTPX `AsyncClient` avec `ASGITransport` permet les requêtes concurrentes asynchrones ; ce transport ne déclenche pas le lifespan à lui seul : le gérer explicitement dans la fixture approuvée. Aucun nouveau paquet de lifespan imposé. Le test en processus ne remplace pas les vérifications du serveur/proxy/transport réel en G14.

### 3.5 [E] Vitest, React Testing Library et navigateur réel

Vitest teste les helpers (DataView, validation, dimensions) et les composants. RTL interagit avec le DOM comme un utilisateur (`getByRole`, `findByRole`, `queryByRole`) ; attendre l'effet observable plutôt qu'un délai arbitraire. `getBy` est immédiat, `findBy` attend, `queryBy` convient à l'absence. Les environnements DOM simulés ne démontrent pas fidèlement la géométrie ou le rendu des pixels Canvas. Une recette navigateur réel avec raster synthétique est P0 ; elle peut être manuelle, instrumentée avec outils du navigateur et preuves autorisées. Playwright [P1] automatise si environnement, temps, stockage et dépendances approuvés ; ne pas imposer son installation. Un screenshot seul ne prouve pas la bonne transformation ; associer dimensions et points repères mesurés. Aucun snapshot clinique.

### 3.6 [E] Couverture, qualité et limites

Couverture de lignes = lignes exécutées/lignes instrumentables ; couverture de branches = issues de branches exécutées/issues instrumentables. Même 100 % de lignes ne garantit ni assertion pertinente, ni sécurité, ni absence de fuite, ni bon ordre des classes. Examiner les branches critiques non couvertes, l'origine des fixtures et les assertions. Rapport de couverture [A] si outil disponible/compatible ; aucun pourcentage minimal arbitraire. Une propriété critique non testée est un blocage même si le rapport global est élevé. Une amélioration de couverture n'autorise pas à masquer les échecs ou à modifier les attentes après coup.

### 3.7 [E] Intégration par frontières

```
M1 : vue train/val autorisée + attestation Data + recette/mapping audités
     └─> M2 : Dataset partagé → entraînement/val hors ligne → sélection → gel
Évaluateur habilité : tests réservés → agrégats autorisés après gel
M2 : export immuable six fichiers → registre/loader M3 → PreparedImage
     └─> predict / generate_gradcam (même contexte) → JSON API
M3 : validation runtime → PNG canonique + Float32Array + masque → Viewer
```

Les tests de frontière sont des preuves de compatibilité, non une duplication des algorithmes. M3 ne lit ni Gold ni manifestes privés ; le runtime web ne possède pas d'entraînement, de test scientifique, de source réseau utilisateur ou de téléchargement implicite. M2 ne reçoit pas les tests réservés. L'évaluateur contrôle l'isolation globale et publie seulement des agrégats autorisés. Un mock étiqueté en développement permet de travailler en parallèle ; son retrait est une condition vérifiée avant toute promotion. Pas de septième fichier de release, ni de route de debug métier.

### 3.8 [E] Intégrité scientifique et logicielle

Un test logiciel peut vérifier que `model.eval()` est actif, que les scores suivent l'ordre du mapping et que les bytes de CAM sont identiques après transport. Il ne mesure pas la capacité du modèle à généraliser. L'évaluation scientifique G08 mesure sur un ensemble gelé selon protocole, avec métriques réellement calculées et limites. Éviter de confondre une petite fixture de logits, un smoke CPU, une mesure sur validation et un résultat sur source indépendante. Les métriques absentes sont nulles et motivées conformément aux six statuts du contrat, jamais inventées. Si une fuite invalide le test scientifique, suspendre la promotion concernée, examiner les gates communs, proposer un nouveau protocole et test vierge si nécessaire ; jamais optimiser sur les résultats réservés.

### 3.9 [E] Modélisation des menaces et CIA

Actifs : fichiers d'entrée, identité modèle/recette, poids, métriques autorisées, attestation Data, secrets et disponibilité CPU/RAM/disque. Acteurs : utilisateur, navigateur non fiable, membre autorisé, compte d'évaluation, code/dépendance CI. Frontières : navigateur→HTTP ; HTTP→décodeur ; API→registre IA ; train→zone réservée ; Git/CI→artefacts ; local→publication. Pour chaque frontière, demander qui peut lire, écrire, déclencher et vérifier. Confidentialité = seules les personnes/destinations autorisées lisent ; intégrité = contenu et identité restent corrects ; disponibilité = ressources bornées et service récupérable. Exemple : masquer un chemin dans l'UI ne retire pas l'accès serveur ; un hash ne prouve pas la provenance ; HTTPS ne rend pas un upload fiable.

| Menace | Contrôle prévu | Preuve future |
|---|---|---|
| fichier déguisé, parser vulnérable | allowlist MIME/format réel, signature, politique de décodage bornée et dépendances suivies | API-T14–20, G13-T08 |
| requête très coûteuse | taille multipart + profil web, quotas, concurrence, deadlines, purge | API-T36–38/48 |
| mauvaise release | approbation authentifiée, six fichiers, hashes et lecture seule, instantané atomique | MC17–22/34–37 |
| lecture test réservé | ACL/comptes/montages séparés, refus effectif | MC15/16, DC et G13-T03 |
| fuite image/metadata | allowlist, logs nettoyés, no-store, examples-only contrôlé serveur | API-T12/13/46/50 |
| mélange d'identités XAI | garde tous forwards, contexte, validation interchamps | MC26/27, API-T29–37 |
| script injecté dans UI/CI | données affichées comme texte, permissions minimales, revue des actions | G12-T47, G13-T19/23 |

### 3.10 [E] OWASP API Security Top 10 (édition 2023) appliqué au périmètre

| Risque OWASP | Application raisonnée à PneumoVision |
|---|---|
| API1 Broken Object Level Authorization | Exemples autorisés seulement ; pas de lecture d'ID arbitraire ou de fichiers privés. Aucun endpoint patient. |
| API2 Broken Authentication | Ne pas inventer login : service local et droits d'accès selon profil approuvé ; public conditionnel ; CORS ne remplace pas auth. |
| API3 Broken Object Property Level Authorization | Schémas stricts, refus champ inconnu, projection allowlist ; aucun hash global réservé, chemin ou metadata patient. |
| API4 Unrestricted Resource Consumption | Plafonds entrée/décodeur/réponse, garde CPU/RAM, quota, annulation effective et cleanup. |
| API5 Broken Function Level Authorization | Aucun endpoint train/export/evaluate/admin public ; six opérations métier uniquement. |
| API6 Unrestricted Access to Sensitive Business Flows | Bornage abus d'inférence et concurrence ; pas de retry automatique POST. |
| API7 Server Side Request Forgery | Pas d'URL utilisateur à télécharger, aucun réseau implicite loader/décodeur. |
| API8 Security Misconfiguration | Exceptions nettoyées, debug désactivé en release, politique CORS, no-store, HTTPS public conditionnel. |
| API9 Improper Inventory Management | Version 1.2 documentée, six opérations, vérifier OpenAPI et exposition effective. |
| API10 Unsafe Consumption of APIs | Frontend valide les réponses non fiables, runtime charge seulement artefacts vérifiés et autorisés. |

Ce tableau n'est pas une certification OWASP. Les risques absents du périmètre (gestion comptes, paiement, DB) ne justifient pas d'ajouter des fonctionnalités. Les contrôles sont testés localement sur fixtures ou composants autorisés, jamais en attaquant une plateforme externe.

## 4. Mathématiques utiles

### 4.1 Couverture et combinatoire

Si 36 lignes sur 40 et 7 branches sur 10 sont parcourues, couverture lignes 90 %, branches 70 %. Exemple fictif, aucun objectif fixé. Trois formats × deux états readiness × trois classes de taille × deux options XAI = 36 combinaisons théoriques, mais certaines sont impossibles (DICOM désactivé, refus avant XAI). Choisir cas nominaux, limites, puis interactions à risque ; ne pas multiplier inutilement toutes les permutations. Le nombre de tests verts n'est pas un score médical.

### 4.2 Transport binaire

Pour Hc×Wc, N=Hc Wc. Carte float32 : 4N octets, masque : N octets (bool transporté 0/1, pas bit-pack). Base64 d'un bloc de b octets = 4 ceil(b/3) caractères ASCII. Deux blocs séparés = 4 ceil(4N/3)+4 ceil(N/3). Ajouter PNG encodé séparément, enveloppe JSON, métadonnées, buffers temporaires, Canvas RGBA (4N par buffer), mémoire réelle JS/DOM. Ne pas confondre bytes transport et mémoire interne. Pour raster toy 3×5 : N=15, CAM 60 octets →80 caractères, masque 15 →20 caractères ; total 100 hors PNG/JSON. Valeurs LE de 1.0 : `00 00 80 3f` ; 0.5 : `00 00 00 3f`. Comparer octets bit à bit, dimensions, ordre C, finitude/plage et masque exact. Ne pas quantifier la CAM ou compresser avec perte pour passer le plafond.

### 4.3 Géométrie du Viewer (rappel G09/G12)

Repère `xy_pixel_edges` : taille `[H,W]`, x horizontal, y vertical, centre du pixel (i,j) = (j+0,5 ; i+0,5), i étant la ligne et j la colonne, boîtes demi-ouvertes. Matrices 3×3 et rectangles exacts de Geometry. La CAM et le masque sont déjà projetés dans le référentiel canonique ; aucune nouvelle inversion IA côté UI. Pour viewport (Vw,Vh) et image (Wc,Hc), s=min(Vw/Wc,Vh/Hc), dx=(Vw−sWc)/2, dy=(Vh−sHc)/2. Point centre (x,y) → (dx+sx,dy+sy) avant zoom. Pour zoom autour d'un point, appliquer une même transformation aux deux couches ; DPR concerne le backing store, pas un facteur appliqué à une seule couche. Exemple toy Wc=5,Hc=3, viewport 500×500 : s=100, dx=0, dy=100 ; centre du pixel colonne 4 ligne 0 → (450,150). Un masque nul à ce pixel doit le rendre transparent quelle que soit la couleur. À DPR 2, coordonnées de buffer idéales (900,300). Tolérances raster/interpolation à préspécifier, pas ajuster aux résultats. Préférer points à l'intérieur des zones uniformes, distinguer bords anti-aliasés et centres.

### 4.4 Latence et ressources

Durée bout-en-bout = temps observé du début à la fin côté client, incluant attente, lecture, traitement, transport et rendu ; les segments mesurés peuvent se chevaucher, ne pas les sommer aveuglément. Mesurer séparément démarrage froid et inférence CPU chaude, taille de fichier, modèle, option XAI, concurrence, mémoire de pointe RSS (et VRAM si applicable), disque/temp et erreurs. Exemple papier 100, 120, 180 ms : médiane 120 ms, max 180 ms ; aucune conclusion réelle. Percentiles : documenter méthode et effectif, ne pas annoncer p95 fiable sur trois observations. Débit observé = requêtes terminées/durée de fenêtre, distinct de la latence. Une file d'attente peut faire croître la latence sans accroître le débit. Budget théorique : coût par requête × concurrence + baseline + marge ; les valeurs mesurées détermineront plafonds réels. NF08 vise historiquement <5 s CPU chaude à titre indicatif, pas une garantie ni un nouveau gate numérique. 100 Go reste plafond cible local, 0 DH : aucun service payant ni dépassement automatique.

## 5. Dimensions et paramètres utiles

| Objet | Invariant | Contrôle |
|---|---|---|
| Dataset image | float32 [3,224,224], target int64 scalaire, 7 métadonnées exactes IA §3.2 | DC/MC01 et G04 S |
| Batch | [B,3,224,224], [B] ; B variable dont 1 et dernier lot | MC01–02 |
| Logits | [B,K], K auditée ; pas de softmax dans modèle | MC02/08 |
| PreparedImage | [1,3,224,224] CPU float32, Geometry et contexte/version exacts, CanonicalDisplay | IA §7.1–7.1.2 |
| CanonicalDisplay | PNG L/RGB 8 bits, Hc/Wc exacts, sans metadata privée | MC09/11/12–14 + AV-API-01 |
| CAM/masque | [Hc,Wc] float32/bool ; carte hors masque zéro selon IA/API ; pas de heatmap valide si erreur | MC23–27, API-T24–26 |
| Scores | K valeurs finies, ordre class_order, décision IA inchangée, abstention null | IA §7.2 et API §5 |
| Confusion | K×K, vrais en lignes/prédits en colonnes, effectifs et statuts cohérents | G08 V, MC28/31 |

Tenseur unitaire float32 = 602112 octets (588 KiB). Ne pas utiliser cette seule taille pour estimer RAM du modèle, hooks, graphes et buffers. Les 8 bits du PNG sont uniquement d'affichage ; ni tenseur ni CAM ne sont quantifiés. Exactitude discrète (IDs, formes, mask, bytes) versus tolérance numérique justifiée par dtype/operation/device et fixée avant exécution. Les paramètres définitifs de classe, recette, plafonds et environnement viennent des contrats/configurations approuvés, jamais de fixtures toy.

## 6. Technologies sélectionnées, versions et statut

Pytest/HTTPX et FastAPI TestClient côté Python ; Vitest/React Testing Library côté frontend ; GitHub Actions CPU sans données privées (T04-07, S05-02/04). PyTorch : loader local `weights_only=True`, `map_location` CPU et `load_state_dict(strict=True)` selon IA §12, pas de pickle non fiable ni fallback unsafe. Playwright automatisé, outil de couverture ou scanner additionnel : conditionnels, pas de nouvelle dépendance obligatoire. Les versions P/S sont celles de 04 et IA/API V1.2 : Python 3.12 candidat, repli compatible documenté, Node 24 LTS comme référence principale, Node 22 LTS ≥22.12 comme repli conditionnel (T04-01), couple torch/torchvision approuvé documentairement mais non testé sur machines ; ne pas choisir de nouvelles versions exactes ici. FastAPI/Pydantic V2/HTTPX/Starlette doivent être compatibles entre eux ; vérifier locks et advisories à l'étape 10. Ne pas tirer une version installée des docs stables en ligne. Ressources officielles §19 consultées le 28/11/2026 ; aucun environnement exécuté. Pas de GPU nécessaire à la CI technique de base, aucune acquisition de poids ImageNet par le test.

## 7. Entrées, sorties et liens aux trois contrats

### 7.1 Data et IA

Contrôler attestation Data §8.2.1, vue autorisée, versions et règles de split ; ne pas donner à M2 le manifeste global, aux tests CI aucune donnée réelle. Vérifier `allowed_splits`, mapping/recette et droits avec les responsables. G04 C01 suivi ouvert. Sur fixtures synthétiques, comparer données autorisées et préparation Web pour la même entrée binaire admissible dans les deux profils : contexte utile, tenseur, geometry et raster. Ne pas exiger égalité de formats distincts (DICOM et PNG dérivé). Si un profil refuse une entrée admise dans l'autre, le noter comme refus attendu, pas comme parité échouée. Les limites HTTP sont distinctes des DecodePolicy `data_limits`/`web_limits`. Aucun redimensionnement de contournement.

### 7.2 Six artefacts et provenance

`model.pth`, `model_config.json`, `preprocess.json`, `metrics.json`, `provenance.json`, `checksums.sha256`. Vérifier exactement les six noms, cinq digests dans le fichier de checksums, absence de liens sortants/duplication/chemins absolus, contenu JSON strict, version et identités cross-file, droits et approbation authentifiée avant chargement. Un hash contrôlé contre un manifeste fourni par un attaquant n'est pas preuve d'origine. Les poids restent en lecture seule ; tester corruption contrôlée sur copie synthétique, pas la release réelle. `weights_only=True` réduit certains risques de désérialisation, ne garantit pas absence de consommation excessive ou vulnérabilités ; ne jamais tester des poids inconnus malveillants. Loader CPU, modèle connu localement, state_dict strict, aucune lecture des zones réservées ; absence de réseau implicite. Vérifier source/commit training/export selon IA §10.5/12 ; nouvelle version et approbation pour changement des octets, jamais modification in-place.

### 7.3 Six endpoints et exigences HTTP

| Opération | Contrôle transverse | Référence |
|---|---|---|
| GET /health | Processus vivant même sans modèle ; aucun forward | API-T02, G11-T01 |
| GET /ready | 200 seulement conditions réelles ; sinon 503 ReadyResponse, aucune simulation | API-T03–05, G11-T02–04 |
| GET /api/v1/model-info | Classe/versions/méthode/flags autorisés cohérents avec instantané | API-T06, G11-T30 |
| GET /api/v1/metrics | Statuts, null, méthode et agrégats autorisés ; aucune métrique calculée par Web | API-T07–11, G11-T31–32 |
| GET /api/v1/examples | Catalogue autorisé, octets exacts, mode examples-only serveur | API-T12–13, G11-T33 |
| POST /api/v1/predict | Multipart `file` et `include_gradcam` selon API ; validation stricte, réponse entière ou partielle, purge | API-T14–39, G11-T09–29/34–36 |

API §5 est l'unique source des schémas, §7 des erreurs. Vérifier JSON strict, types, clés/nulls, interchamps, identités, request_id header/corps, no-store selon contrat, aucun champ privé, pas de HTML proxy interprété en prédiction. Les statuts métier ne sont pas des codes HTTP. `CAM_FAILED` isolé (ou autres CAM_* admissibles) donne 200 partial seulement si prédiction, raster, geometry, droits et contexte de base fiables. `CONTEXT_MISMATCH` interne donne HTTP 500 `INTERNAL_ERROR` public sans résultat. `RESOURCE_EXHAUSTED` dépend du point d'échec selon API §7 ; `RESPONSE_LIMIT` XAI seule si base admissible ; base trop grande 503. Une abstention conserve scores et classe/index null si activée et validée ; ne pas la confondre avec erreur ou classe normale. Option false prioritaire ; aucune génération CAM si non demandée ou non applicable. La matrice exhaustive API §7.1 (21 codes IA) est référencée et paramétrée, pas redéfinie ici. Aucun code interne brut propagé sauf champs XAI explicitement autorisés par le contrat.

## 8. Chemins canoniques V1.1

| Chemin futur | Usage / responsable |
|---|---|
| `tests/conftest.py`, `tests/fixtures/` | fixtures communes synthétiques, teardown ; tous |
| `tests/data/test_manifest.py`, `test_splits.py`, `test_pixels.py` (même dossier) | M1, tests Data existants |
| `tests/models/test_shapes.py`, `test_preprocessing.py`, `test_artifact.py`, `test_gradcam.py`, `test_metrics.py` | M2, tests existants |
| `tests/api/test_routes.py`, `test_uploads.py` | M3, tests routes/validation |
| `tests/integration/test_pipeline.py`, `test_release.py` | tests transversaux tous |
| `frontend/src/test/setup.ts`, `AnalyzePage.test.tsx`, `Viewer.test.tsx`, `api.test.ts` | M3, Vitest/RTL |
| `.github/workflows/ci.yml`, `.github/pull_request_template.md` | M3, workflow CPU et revue |
| `pyproject.toml`, `requirements/` et locks, `frontend/package.json` et lock | versions approuvées, configuration existante |
| `docs/management/STATUS.md`, `reports/results_summary.md` | synthèses non sensibles, traces G15 |

Aucun fichier nouveau créé hors ce guide lors de la préparation. Pas de nouveau dossier Playwright imposé ; si approuvé, proposer son emplacement avant création. Le rapport de test privé peut vivre hors Git selon les droits ; STATUS ne contient que synthèses autorisées. Dockerfiles et Compose à G14.

## 9. Réalisation future en petites sous-étapes

Chaque bloc commence par une explication puis un exercice, l'étudiant prédit les sorties, le mentor corrige, ensuite seulement code par petits morceaux et vérification réelle. Les blocs ne démarrent pas maintenant.

| Bloc | Travail futur | Gate de passage / pilote |
|---|---|---|
| B1 | Inventaire des exigences, tests existants, fixtures et assertions ; chemins de 05 | M1/M2/M3 recensent IDs et cas critiques, pas de doublon de suite |
| B2 | Tests de frontière Data→IA, parité, restrictions d'accès | M1/M2 et évaluateur attestent isolation, refus, shapes et recette |
| B3 | Artefacts, readiness, promotion et cohérence versions | M2/M3 refusent tout bundle non fiable ; mock isolé |
| B4 | Contrats HTTP, transport binaire et branches d'erreur | M3/M2 valident les six opérations et le même contexte |
| B5 | UI, concurrence et vrai navigateur | M3/M2 prouvent repère commun, annulation et cleanup |
| B6 | Menaces, sécurité, droits, CI CPU et ressources | M3 avec M1/M2 : contrôles de fusion et preuves, budget respecté |
| B7 | Recette locale pré-déploiement, revue et écarts | Tous : Go/No-Go par périmètre ; G14 seulement après validation |

### 9.1 Démonstration pytest (fragment pédagogique, non exécuté)

```python
import base64
import struct
import pytest

@pytest.fixture
def toy_bytes():
    return bytes.fromhex('0000003f0000803f')

@pytest.mark.parametrize('index, expected', [(0, 0.5), (1, 1.0)])
def test_reference_little_endian(toy_bytes, index, expected):
    encoded = base64.b64encode(toy_bytes)
    decoded = base64.b64decode(encoded, validate=True)
    assert decoded == toy_bytes
    assert struct.unpack_from('<f', decoded, 4 * index)[0] == expected
```

Ici la fixture représente deux floats exacts, l'oracle est indépendant de l'implémentation. `'<f'` indique IEEE float32 LE, offset en octets. Ce fragment explique le principe, ne teste pas encore le serializer du projet : le vrai test appellera le producteur réel, le consommateur réel et un oracle indépendant. `validate=True` seul ne démontre pas l'ensemble des règles Base64 canoniques : vérifier réencodage exact, longueur et alphabet/padding selon API.

```python
# Fragment conceptuel : test_app et engine_spy seront des fixtures futures.
from fastapi.testclient import TestClient

def test_missing_file(test_app, engine_spy):
    with TestClient(test_app) as client:
        response = client.post('/api/v1/predict', files={
            'include_gradcam': (None, 'true'),
        })
    assert response.status_code == 400
    assert response.json()['error']['code'] == 'FILE_MISSING'
    engine_spy.assert_not_called()
```

La fixture doit placer l'application dans l'état autorisant le contrôle multipart et produire le spy au point d'entrée du moteur. La part texte force un multipart sans fichier, contrairement à `data={}` seul. Vérifier aussi schéma complet, purge et ordre réel des validations ; ne pas simuler la réponse elle-même. Pour les tests async, `ASGITransport(app=app)` et `AsyncClient(transport=transport, base_url='http://test')` sont des fragments à relier à un lifespan déjà géré. Tester les erreurs au niveau public et les effets internes séparément.

### 9.2 Démonstration frontend (fragment pédagogique, non exécuté)

```ts
import { expect, test } from 'vitest';

test('oracle float32 little-endian', () => {
  const bytes = new Uint8Array([0, 0, 128, 63]);
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  expect(view.getFloat32(0, true)).toBe(1);
});
```

Le paramètre `true` est essentiel : little-endian ; le test de production doit appeler le décodeur réel et comparer les bits et masques. Pour un sous-tableau, `byteOffset` et `byteLength` évitent de lire le mauvais emplacement. Une valeur NaN doit être rejetée, pas convertie en zéro. Tester l'échec du PNG canonique indépendamment de la CAM.

```tsx
// Pseudocode RTL : monter la page réelle avec un transport de test injecté.
// Les noms de fixtures et le libellé accessible sont à adapter au composant validé.
render(<AnalyzePage />);
// déclencher le parcours avec userEvent selon la dépendance retenue
// attendre le message d'erreur observable et vérifier l'absence de l'ancien résultat
// screen.findByRole('alert') ; queryByRole(...) pour une absence contractuelle
```

Le test ne doit pas dépendre d'un sélecteur CSS fragile ni inspecter l'état privé d'un hook. Vérifier la disparition du résultat précédent, la révocation de l'URL et l'absence de nouvelle carte. Un double de fetch doit reproduire le vrai schéma API, pas une variante inventée.

### 9.3 Concurrence : scénario déterministe par barrières

Éviter `sleep(1)` comme oracle de synchronisation. Utiliser des événements/barrières contrôlés et un watchdog borné pour éviter blocage du test, sans fixer de délai de production. Pseudocode :

```
A acquiert la garde du modèle M et installe les hooks CAM
A signale « hooks actifs » et attend une barrière de test
B (predict ordinaire) atteint l'admission du même modèle M
vérifier que B n'a pas franchi le forward tant que A capture
annuler A côté client ou provoquer une exception CAM isolée
A termine réellement, retire hooks/graphes et libère ressources
A libère la garde seulement après cleanup
B est admis ou refusé selon politique approuvée ; aucun hook A capturé
vérifier identité de B, état modèle, compteurs de ressources, purge
```

La garde protège **tous les forwards concernés** sur l'instance, pas seulement l'ajout/retrait de hooks. Si un thread d'inférence reste actif après annulation HTTP, conserver garde et budget jusqu'à sa fin effective, ou isoler le modèle et retirer readiness ; ne jamais réutiliser un état incertain. Tests distincts : concurrence predict/predict, predict/CAM, CAM/CAM, exception, déconnexion, timeout, changement de release et retrait droits. P0 : pas de contamination ; pas de débit imposé. Frontend : requête A lente, B rapide, A résout/rejette tardivement malgré abort ; seule B peut mettre à jour l'état. Le test contrôle également `finally` ancien qui ne doit pas effacer le loading de B.

### 9.4 Recette navigateur réel

1. Créer ultérieurement un raster non médical asymétrique, dimensions H=3,W=5 (ou multiples de ces dimensions pour faciliter les points repères), PNG L/RGB 8 bits, marqueurs distincts haut gauche/bas droite, carte float32 et masque booléen avec bord exclu et trou. Utiliser une fixture autorisée, identités toy explicites ; ne pas promouvoir. Si test de parité réel, utiliser le moteur et la release autorisés séparément.
2. Vérifier le JSON entrant via instrumentation locale, décoder PNG et CAM, comparer les dimensions réelles et bits aux attentes, contrôler que le masque rend l'exclu transparent. Ne pas inspecter des images patient ni stocker les payloads réels dans traces.
3. Ouvrir la page dans navigateur déclaré, noter OS, version, viewport, DPR, zoom du navigateur et commit. Vérifier rectangle de placement CSS, backing store Canvas, transformation commune, repères intérieurs et pixels composites. Raster asymétrique révèle transpose, inversion, offset, crop. Conserver les valeurs mesurées et capture synthétique autorisée ; aucune capture aujourd'hui.
4. Rejouer viewport non carré, redimensionnement, DPR différent si disponible, zoom P0, opacité zéro/intermédiaire/maximale, changement de cas, erreur PNG, état partial et abstention si P1. À opacité nulle, couche identique à image seule ; masque 0 reste transparent. Pas de interpolation du masque qui transformerait une zone inconnue en signal. Tolérances visuelles fixées avant exécution selon renderer ; comparer aussi coordonnées numériques, pas uniquement captures.
5. Vérifier clavier, libellés, focus, textes non cliniques et scores sans dépendance exclusive aux couleurs ; détruire composant, observer révocation des Object URLs, abandon des réponses obsolètes et absence de stockage persistant.

Playwright [P1] peut automatiser viewport, interactions, assertions et capture synthétique ; privilégier locators sémantiques, assertions auto-attendues et traces désactivées ou nettoyées si elles contiennent des données sensibles. L'absence de Playwright n'annule pas l'obligation de recette sur vrai navigateur. Les tests jsdom/RTL seuls ne satisfont pas AC05/NF12.

### 9.5 CI : contrôle automatique avant fusion

Pseudocode du workflow futur `.github/workflows/ci.yml`, non exécutable en l'état :

```
push / pull_request vers branches concernées
  permissions contents: read (autres permissions au minimum requis)
  checkout + actions officielles épinglées à SHA complet vérifié
  job CPU Python : environnement compatible et locks validés
    tests unitaires Data/IA/API + intégration synthétique autorisée
  job frontend : Node approuvé, npm ci sur lock, typecheck/build/tests existants
  contrôles : diff sensible, secrets, dépendances/advisories selon outils autorisés
  rapport : IDs, commit, lock, verdicts, logs nettoyés uniquement
  revue PR : propriétaire + relecteur de frontière, preuves et écarts
```

Ne pas copier un workflow qui installe des dépendances non verrouillées ou télécharge des données. Les actions et commandes exactes sont validées en étape 10. Les scripts frontend doivent exister dans package.json ; ne pas inventer `npm run typecheck` s'il n'existe pas, le proposer dans réalisation. Aucun token write inutile, aucun secret dans PR de fork, éviter `pull_request_target` exécutant le code non fiable, ne pas interpoler directement titres/branches dans commandes shell. Une analyse de diff et un outil de dépendances peuvent être utilisés selon droits/quotas ; pas d'envoi de fichiers restreints. Les reports privés ne sont pas des artefacts CI. Ne pas payer de minutes ou stockage supplémentaires : si quotas indisponibles, preuve locale CPU et écarts documentés, CI non attestée jusqu'à résolution. Pas de badge vert fabriqué ni de contournement de gate.

### 9.6 Coordination sur les 14 jours (proposition de séquencement, pas nouveau planning)

Respecter les jalons de 00/02/05 et le programme futur de l'étape 8. J1–2 : contrats/fixtures et contrôles d'accès avant acquisition autorisée ; J2–4 : M1 pixels/splits, M2 formes et modèle technique, M3 routes/UI mock explicitement identifié ; J4–7 : parité sur domaine commun et premier échange bundle admissible si disponible ; J7–10 : sécuriser intégration et gel scientifique avant évaluations réservées ; J10–12 : vraie release autorisée, CAM, navigateur, concurrence et mesures ; J13–14 : régression P0, recette, preuves, marge et soutenance. Aucun démarrage anticipé. Les trois membres développent leurs tests avec leurs composants ; M3 coordonne tests transverses, M2 ne se substitue pas à l'évaluateur, M1 atteste droits. Point quotidien : un blocage critique, propriétaire, preuve attendue, prochaine action ; PR courtes et tests ciblés avant fusion. Reporter P1 plutôt que sacrifier isolation ou recette P0.

## 10. Exemples fictifs et exercices corrigés

Tous les calculs ci-dessous sont sur papier. Essayer avant de lire le corrigé.

1. **AAA** : imaginer un upload vide. **Correction :** app de test dans état adéquat, multipart vide, HTTP 400 FILE_EMPTY, aucun forward, ressources fermées. Ne pas appeler le vrai modèle pour tester le refus.
2. **Niveau de test** : `getFloat32` réussit mais overlay est décalé. **Correction :** unitaire réussi, intégration/rendu navigateur échoué ; vérifier geometry et CSS/DPR.
3. **Fixture ou modèle réel ?** logits `[0,1,0]` toy. **Correction :** fixture de validation structurelle, aucun résultat scientifique ni release.
4. **Paramétrisation** : borne fichier approuvée L. **Correction :** L−1,L,L+1 avec contenus par ailleurs admissibles ; seul dépassement de la borne est l'oracle de 413, ne pas fixer L ici.
5. **Coverage** : 18/20 lignes, 3/6 branches. **Correction :** 90 % et 50 % ; une branche mismatch non couverte reste critique.
6. **Tenseur** : `[1,3,224,224]` float32. **Correction :** 1×3×224²×4=602112 octets ; ne comprend ni poids ni buffers.
7. **Base64** : carte 2×3 et masque. **Correction :** N=6, 24 et 6 octets, 32 et 8 caractères, 40 hors enveloppe.
8. **Endian** : `00 00 80 3f`. **Correction :** 1.0 en LE ; DataView offset 0, true ; ne pas lire avec endian implicite.
9. **Masque** : octets `[1,0,2]`. **Correction :** invalide, pas de conversion truthy de 2. Refus de la carte ; partiel seulement si serveur a établi une base sûre selon API, pas réparation client.
10. **Géométrie** : Wc=800,Hc=600, Vw=400,Vh=400. **Correction :** s=0.5, dx=0,dy=50 ; centre (200.5,100.5) → (100.25,100.25).
11. **DPR** : même exemple à DPR 2. **Correction :** multiplier coordonnées du backing store par 2 seulement ; CSS inchangée ; mêmes couches.
12. **Abstention** : seuil autorisé P1, max strictement inférieur. **Correction :** classe/index null, scores conservés ; XAI not_applicable si demandée, sinon not_requested ; pas de classe normale inventée.
13. **Erreur XAI** : CAM_FAILED isolé puis contexte divergent. **Correction :** premier cas 200 partial si base fiable, second 500 INTERNAL_ERROR sans prédiction ; jamais requalifier mismatch.
14. **Concurrence** : annulation A pendant capture, B attend. **Correction :** A conserve garde jusqu'à cleanup effectif ; B ne traverse pas les hooks de A.
15. **UI asynchrone** : A répond après B. **Correction :** token/génération de requête + abort ; A ne modifie ni résultat ni loading de B ; libérer ressources A.
16. **Droits** : poids valides, licence de publication inconnue. **Correction :** publication interdite ; usage local seulement si droit local séparément établi ; hash n'accorde aucun droit.
17. **CI** : test réservé monté mais filtré en Python. **Correction :** isolation invalide ; retirer accès effectif et prouver refus avec compte train ; ne pas lire les tests pour prouver le refus.
18. **Latence** : trois mesures 100,120,180 ms. **Correction :** médiane 120, max 180 ; pas de conclusion p95 robuste ni de garantie sur autre machine.
19. **Promotion** : plan B E1–E3 et test interne, externe non évalué. **Correction :** pas complete_mvp B ; limited_demo seulement si gates communs satisfaits ; pas de changement de plan fondé sur scores du test.
20. **Sécurité** : CORS refuse un site, est-ce une authentification ? **Correction :** non, client hors navigateur peut appeler l'API ; contrôle serveur et politique de droits indispensables.
21. **Checksums** : attaquant modifie poids et fichier checksums. **Correction :** vérification locale seule insuffisante ; origine et approbation authentifiée, versions/digests de liaison, lecture seule et loader sûr.
22. **Évaluation** : 48 tests UI verts et aucun test externe. **Correction :** preuve logicielle possible, aucune généralisation ; statut scientifique réel et plan déclaré.

## 11. Questions de maîtrise et repères de correction

| Question | Repère attendu |
|---|---|
| Pourquoi distinguer test unitaire et contractuel ? | Fonction isolée vs conformité entre producteurs/consommateurs |
| Qu'est-ce qu'un oracle indépendant ? | Attente dérivée du contrat ou calcul, pas du code testé |
| Comment tester un rejet sans modèle ? | App injectée, spy non appelé, réponse et cleanup |
| Différence stub/mock ? | Réponse préparée vs vérification d'interactions |
| Pourquoi paramétrer L−1,L,L+1 ? | Détecter off-by-one autour d'une borne approuvée |
| Pourquoi TestClient dans with ? | Lifespan et nettoyage |
| ASGITransport déclenche-t-il lifespan ? | Non, gérer explicitement |
| Pourquoi RTL n'établit pas l'alignement pixel ? | DOM simulé ne reproduit pas rendu réel |
| Pourquoi Playwright facultatif mais navigateur obligatoire ? | Automatisation optionnelle, preuve visuelle réelle P0 |
| Pourquoi ne pas fixer coverage 80 % ? | Indicateur non équivalent à couverture des risques |
| Quels six fichiers forment la release ? | §7.2, exactement six |
| Pourquoi pas de septième signature dans le bundle ? | Approbation externe authentifiée, schéma inchangé |
| Quel rôle a CanonicalDisplay ? | Affichage canonique PNG 8 bits, pas entrée float32 |
| Que signifie `[H,W]` ? | Hauteur avant largeur, x horizontal |
| Combien d'octets par pixel CAM et masque ? | 4 et 1, avant Base64 |
| Quel code public pour CONTEXT_MISMATCH ? | HTTP 500 INTERNAL_ERROR entier |
| Pourquoi protéger les forwards ordinaires ? | Hooks/capture peuvent observer autre requête |
| Pourquoi abort ne suffit pas ? | Calcul serveur peut continuer, réponse tardive possible |
| Que signifie unknown juridique ? | Action non autorisée, pas de publication |
| Pourquoi ACL et non filtrage Python ? | Refus effectif au compte non autorisé |
| Que vaut un test logiciel sur la généralisation ? | Rien sans évaluation indépendante valide |
| Quelle différence limited_demo/complete_mvp ? | Gates communs et expériences/tests requis par plan |
| Quels tests réexécuter après correction ? | Cible + voisins de frontière + régression critique |
| Pourquoi ne pas utiliser de vrai patient en CI ? | Droits, confidentialité et minimisation |

Auto-évaluation : expliquer avec ses mots, refaire calculs 4.2/4.3 et exercice mismatch ; corriger les réponses manquantes avant bloc suivant. Pas de note arbitraire imposée à la recette logicielle.

## 12. Commandes futures et environnement (non exécutées)

Ces exemples sont des intentions de commandes après étape 10/audit/J1 et installation déjà approuvée ; ne pas les lancer à l'étape 6. Aucun Docker ici. Windows CMD : depuis la racine du repo, environnement Python activé et package installé conformément à 05 ; depuis frontend, Node et dépendances verrouillées déjà présents. Colab/Kaggle : seulement les tests IA/Data autorisés en profil privé et ressources mesurées ; pas de transfert automatique ni de test réservé depuis train.

| Commande future | Dossier / entrée | Sortie attendue et erreur possible |
|---|---|---|
| `python -m pytest tests/data -q` | racine, fixtures synthétiques | verdicts Data ; import manquant → vérifier environnement et package |
| `python -m pytest tests/models -q` | racine, CPU, aucun download poids | formes/parité/artefacts ; manque de mémoire → limiter fixture, pas contourner gate |
| `python -m pytest tests/api -q` | racine, app de test et lifespan | codes/schémas ; incompatibilité TestClient/HTTPX → revoir locks |
| `python -m pytest tests/integration -q` | racine, fixtures ou profil réel explicitement autorisé | preuves transverses ; si droits non établis, blocked, jamais substituer mock |
| `python -m pytest tests/integration/test_pipeline.py -k context -q` | racine, tests nommés effectivement dans suite | sélection ciblée après implémentation ; zéro test collecté ≠ pass |
| `npm run` | frontend, package.json approuvé | liste scripts, choisir script existant |
| `npm exec --offline -- vitest run` | frontend, Vitest déjà installé localement | verdicts JS ; absent → arrêter, ne pas acquérir implicitement |
| `npm run build` | frontend, script validé | build/typecheck selon scripts ; build vert ≠ recette réelle |
| `npm audit --omit=dev` et `npm audit` | frontend, accès réseau/advisory autorisé à ce stade futur | inventaire des avis ; vérification dev incluse séparément ; offline/registre indisponible → non vérifié |
| `python -m pip check` | environnement Python verrouillé | cohérence des dépendances installées, pas un audit CVE |
| `git diff --check` / `git status --short` | racine, repo autorisé | revue de modification/whitespace ; ne remplace pas revue secrets |

Les scanners éventuels (audit Python via outil approuvé, alertes GitHub/Dependabot, revue des advisories officielles) sont conditionnels aux fonctionnalités gratuites et aux droits. Pas d'installation ni requête d'audit actuelle. Ne pas lancer `npm audit fix --force` ou upgrade aveugle : évaluer impact et revalider locks/contrats. N'exécuter aucun test de charge sur un service tiers. Les commandes de test scientifique (G08) restent à l'évaluateur habilité, pas à CI.

## 13. Tests unitaires et intégration — stratégie et matrice de traçabilité

### 13.1 Réutilisation sans duplication systématique

Les IDs locaux sont qualifiés par guide pour éviter les collisions : G09/X01 n'est pas G10/X01 ; G02/T01 n'est pas G13-T01. Les tests des contrats ne sont pas remplacés. L'inventaire à importer dans la future recette comprend Data DC01–DC32, IA MC01–MC38 et assertions AV-API-01 §13.1, API API-T01–T50. Les guides détaillent les mêmes exigences ; un seul test peut satisfaire plusieurs IDs si les assertions et preuves couvrent explicitement chaque exigence. Un test synthétique peut seulement couvrir un contrôle synthétique, pas l'acceptation de la release réelle.

| Propriétaire | Références existantes (portée) | Réutilisation G13 |
|---|---|---|
| G01 §13 PIX01–11 ; G03 §13 Q01–20 | Pixels/photométrie/qualité/labels | Tests M1, parité et admission, pas de deuxième décodeur |
| G02 §13 T01–12 ; G04 §13 S01–28 | Droits, intégrité, accès, groupes, splits | DC16–18/24–31 ; revue système avec évaluateur, C01 ouvert |
| G05-T01–12 ; G06-T01–15 ; G07-T01–24 | Formes, paramètres, gel et entraînement | MC01–08, invariants de release et sélection val |
| G08 §13 V01–32 | Calculs, statuts, calibration et protocole | MC28/30/31/38, API-T07–11 et promotion ; évaluation réservée distincte |
| G09 §13 X01–36 | XAI, géométrie, gradients, contexte | MC23–27 ; API-T21–26/30–37 ; navigateur vrai G13 |
| G10 §13 X01–44 (table complète) | Intégrité, chargeur, inférence, promotion | MC17–22/34–37 ; API-T40–44, pas de réexport mock |
| G11-T01–40 | Routes, erreurs, multipart, métadonnées, concurrence | Réutiliser assertions serveur, élargir au transport réel et UI |
| G12-T01–48 | Décodage, états, annulation, Viewer, confidentialité | Réutiliser unitaires et RTL, compléter réel navigateur et release |

### 13.2 Scénarios transversaux nouveaux ou approfondis

Tous `not_run`. Les références ci-dessous sont des liaisons de traçabilité, non une affirmation que les tests existants sont déjà implémentés. P0 = indispensable pour le périmètre applicable. P1 = seulement si fonctionnalité activée ou automatisation approuvée. Chaque scénario a un oracle, une preuve et un propriétaire ; intégrer à la suite existante au lieu de créer 30 scripts isolés.

| ID | P | Scénario transverse et assertion attendue | Références réutilisées | Preuve future / pilote |
|---|---|---|---|---|
| G13-T01 | P0 | Inventaire contractuel : les 3 versions, opérations métier, schémas et contraintes concordent ; diff non approuvé bloque fusion | S05-07, API-T01, G11-T05/06 | diff contractuel relu ; tous |
| G13-T02 | P0 | M1 transmet une vue et attestation admissibles ; M2 vérifie hash, droits, mapping, 7 metadata ; M3 reçoit uniquement bundle/agrégats autorisés | DC18/19/30/31, MC01/15 | checklist frontières + sorties nettoyées ; M1/M2 |
| G13-T03 | P0 | Compte train tente accès aux emplacements réservés sans lire leur contenu : refus système, pas seulement filtre ; compte serve également isolé | DC16/31, MC15/16, G04/S | attestation ACL par évaluateur, pas de chemins/hashes réservés publics ; M1 |
| G13-T04 | P0 | Même binaire admissible Data/web : compare tenseur/geometry/raster, déterminisme avant augmentation, version et contexte utiles ; aucun preprocessing dupliqué | DC20, MC09/12–14/32–33, API-T21–23, G10/X21–23 | comparaison réelle synthétique puis domaine autorisé, tolérance préspécifiée ; M2/M1 |
| G13-T05 | P0 | B variable, labels hors K, ordre des classes et contexte ; intégration Dataset→modèle, aucune inférence web avec labels inventés | DC19, MC01–03/08, API-T27–29 | assertions shapes/types et rejet ; M2 |
| G13-T06 | P0 | Bundle six fichiers synthétique altéré avant load ou entre vérification et usage ; refuse digest/nom/symlink/config/état incompatible, aucun réseau | MC17–22, G10/X01–16, API-T40 | spy loader et logs propres, fichier temporaire nettoyé ; M2/M3 |
| G13-T07 | P0 | Plan A/B/C et limited_demo/complete_mvp : vérifier preuve val et gates communs, expérimentation obligatoire selon plan, absence de mock, droits révocables | MC34–37, API-T41–44 | matrice négative de fixtures + approbations réelles distinctes ; tous |
| G13-T08 | P0 | Admettre seulement PNG/JPEG autorisés, contrôler MIME/signature/contenu, borne multipart et DecodePolicy avant/après ; malformed/bomb estimate sûr | API-T14–20, G11-T09–18 | status/code exacts, aucun forward en rejet, mémoire/cleanup attestés ; M3/M2 |
| G13-T09 | P1 | DICOM upload activé uniquement après codecs/politique/droits ; transfert syntaxe/frame/photométrie non supportés rejetés ; P0 désactivé prouvé | PIX, MC10/32/33, API-T17 | fixture synthétique et preuves de capacité ; M1/M2/M3 |
| G13-T10 | P0 | Contrat wire réel sur navigateur : FormData boundary native, parts exactes, exemple bytes serveur réuploadés inchangés ; refus des champs extra | API-T13–15, G12-T13–17 | inspection réseau synthétique autorisée + assertions ; M3 |
| G13-T11 | P0 | Réponse producteur→consommateur : float32 LE, offset, Base64 canonique, ordre C, mask 0/1 et longueurs, bit à bit ; rejeter nonfini et incohérences | API-T25/26, G11-T23/24, G12-T26–31 | oracles bytes indépendants, Python et TS ; M2/M3 |
| G13-T12 | P0 | PNG canonique du même PreparedImage, aucun resize du backend/retour raw ; test orientation et branche affichage sans altérer tensor | AV-API-01, API-T22–24 | bytes PNG, dimensions, comparaison tensor/geometry ; M2/M3 |
| G13-T13 | P0 | Vrai navigateur, raster asymétrique et masque trou/bord : vérifier pixels et repères dans même référentiel, padding/crop inconnus transparents | G09/X21–26/34, API-T24/45, G12-T37–40 | mesure positions, viewport/DPR et capture synthétique ; M3/M2 |
| G13-T14 | P0 | Même repère en zoom P0, opacité, resize/DPR, changement image ; aucun ancien calque ; invalid PNG ou mask supprime résultat unsafe | API-T45/49, G12-T38–42/46 | recette navigateur + tests composants ; M3 |
| G13-T15 | P0 | CAM_FAILED isolé et base fiable → 200 partial, deux nulls ; CONTEXT_MISMATCH interne → HTTP 500 INTERNAL_ERROR entier, sans ancien résultat | API-T30–32, MC26/27, G10/X27–30, G12-T32–36 | app réelle + doubles moteur contrôlés + rendu, absence de fuite ; M2/M3 |
| G13-T16 | P0 | option false, P1 abstention si activée, XAI indisponible et réponse hors budget : statuts et nulls exacts, pas de recalcul | API-T28/33/34, G12-T34/35 | compte appels et validation UI, absence CAM fictive ; M3/M2 |
| G13-T17 | P0 | Garde tous forwards pendant capture, barrières A/B ; exception ou annulation n'autorise pas la libération prématurée | API-T36/37, MC27, G11-T35/36, G09/X31/32 | ordre d'événements, hooks/graphes et état final, pas de sleep arbitraire ; M2/M3 |
| G13-T18 | P0 | B remplace A, réponse tardive succès/erreur/finally A ignorée ; reset/unmount pendant décodage, cleanup exact | API-T45/49, G12-T19–24/41/46 | contrôle Promise et navigateur réel ; M3 |
| G13-T19 | P0 | Contenu non fiable (nom, champs erreur, texte metadata) reste texte, pas HTML/URL arbitraire ; pas de données privées en cache/localStorage/logs | G12-T47/48, API-T46 | inspection DOM, storage, headers, traces synthétiques ; M3 |
| G13-T20 | P0 | Release change ou droit retiré entre ready/info/metrics/predict/émission : instantané et droits cohérents, aucune fusion de versions | API-T39, DC24, G12-T24/25 | barrière changement release, preuve refus et retrait readiness ; tous |
| G13-T21 | P0 | Métadonnées/metrics : statuts et méthodes exacts, ordre K, effectifs, valeurs nulles et droits ; front ne reconstruit pas agrégats | MC28/31/38, API-T07–11/43, G12-T43/44 | fixtures par statut + comparaison artefact autorisé ; M2/M3 |
| G13-T22 | P0 | Erreurs HTTP et logs : matrice 21 codes et branches cause/stage ; codes publics, schémas et request_id, pas de stack/PHI, purge | API-T35/46, API §7, G11-T07/29 | tableau d'assertions relié aux tests existants, log nettoyé ; M3 |
| G13-T23 | P0 | CI CPU PR : permissions minimales, dépendances lock, aucun accès privé/download poids, logs/artifacts sûrs ; fusion refusée si gate critique non satisfait | S05-02/04/07, A02-06 | revue workflow et run futur autorisé ; M3 |
| G13-T24 | P0 | Dépendance vulnérable/lock divergent : analyser advisory applicable, correction compatible ou blocage ; aucune mise à jour aveugle | T04-07, S05-04, NF10 | inventaire versions/avis et décision revue ; tous |
| G13-T25 | P0 | Mesurer CPU froid/chaud, mémoire, taille réponse, temporaire/disque, concurrence bornée ; saturation 429/503 ou partiel seulement selon API | API-T18/19/34/38/48, DC22 | protocole, mesures réelles et budget 0 DH/100 Go ; tous |
| G13-T26 | P0 | Purge succès, rejet, déconnexion, exception, arrêt ; aucun cache patient ni fichier persistant, URL révoquées ; handles fermés | API-T37/46, MC29, G12-T41/42/48 | état avant/après et revue crash résiduel ; M3 |
| G13-T27 | P0 | CORS selon profil, origine interdite, pas de confiance header client, aucun chemin/URL injecté ; politique publique conditionnelle revue | API-T20/46/50, NF01/02/11 | test local et revue, HTTPS réel en G14 ; M3/M1 |
| G13-T28 | P0 | Recette réelle autorisée : health/ready, exemple autorisé, vrai modèle, scores/overlay, metrics et avertissements ; pas de mock ni simulation | AC01–06/09/11, API-T02–13/44/45 | checklist réelle par release et preuves non sensibles ; tous |
| G13-T29 | P0 | Matrice de risques/écarts, évaluation scientifique distincte, test final non utilisé en sélection ; décision Go/No-Go par périmètre | AC07/08/12/13, MC35–38 | revue M1/M2/M3 et évaluateur, aucun chiffre fictif ; tous |
| G13-T30 | P1 | Automatiser recette navigateur Playwright si capacité et coût nuls, comparaison positions et assertions stables, traces synthétiques | G13-T13/14/18, G12-T38 | run navigateur réel ultérieur, pas de snapshot médical ; M3 |
| G13-T31 | P1 | Si calibration/abstention active, preuve val et version, métriques par méthode ; limites UI et scores conservés | MC30/31/38, API-T10/11/28/33 | évaluation habilitée + parcours UI ; M2/M3 |
| G13-T32 | P1 | Public envisagé : vérifier autorisation de destination, configuration HTTPS, mode exemples seuls, limites et no-store ; exécution réseau réservée G14 | API-T50, AC14, NF11 | dossier de préconditions puis recette G14 ; tous |

Tests unitaires hérités restent à réaliser. Le test réel du parcours P0 ne peut pas être remplacé par G13-T30 ou un mock ; le cas public G13-T32 n'est pas une instruction de déploiement. G14 portera API-T47 et recette HTTPS/Docker ; G13 ne déclare pas AC10/14 satisfaits. Distinguer tests conditionnels `not_applicable` justifiés et non exécutés ; le statut de suivi technique reste `not_run` tant que rien n'a été exécuté, sans confondre avec les six statuts d'évaluation scientifique.

### 13.3 Matrice exigences → contrats → tests → preuves

| Exigence conception / décision | Norme | Scénarios existants et G13 | Preuve future attendue |
|---|---|---|---|
| F01–03, AC02/03, NF02 | API §6–7, IA §6.2.1 | API-T14–20 ; G13-T08/10 | transport/admission/rejet et purge, codes exacts |
| F04/05, AC02/04/05, NF12 | IA §§7/12, API §§4/7 | MC09/23–27, API-T21–34/40 ; G13-T04/06/11–17 | parité moteur, même release et contexte, pixels navigateur |
| F06/08, AC06/07/08, NF04/05 | Data §8–9, IA §§8/10.4/12 | DC16/19/24/30/31, MC28/31/35/36, API-T07–11 ; G13-T02/03/21/29 | isolation attestée, agrégats réellement mesurés et communicables |
| F07/09, AC01/09, NF01/11 | API §§3/6/9, Data droits | API-T12/13/46 ; G13-T10/19/20/28 | catalogue et exemple autorisés, byte identity |
| NF03, A02-02/06 | API §6–7, IA §9 | API-T36–38/44/46 ; G13-T17/18/26 | garde et ressources nettoyées, mock absent |
| NF08 | API §6, DC22, IA §12 | API-T48 ; G13-T25 | protocole, mesures machine et plafonds approuvés |
| NF09, AC11 | API §8–9, G12 | G12-T45/47, API-T45 ; G13-T13/14/19/28 | clavier, accessibilité et disclaimer réels |
| NF10, S05-04/07, AC12 | index §5, contrats et locks | G13-T01/23/24/29 | CI/revue et dossier de recette complet |
| AC13, A02-05/P3-2/3 | Data §8, IA §12.1.1, G08 | DC16/24/31, MC16/36/37 ; G13-T03/07/29 | preuve réservée ou report plan C explicite |
| F10/17, AC10/14, A02-04 | API §9, 02/05 | API-T47/50, G13-T32 préconditions ; G14 | Docker local réel et public seulement si autorisé |
| F11–15 P1 | IA/API/G08/G12, selon extension | G13-T09/31 et guides propriétaires | activations séparées, sinon non revendiquées |

La matrice ne remplace pas les AC de 01 ni les tests Data/IA/API complets. Pour chaque ligne, une preuve précise peut couvrir plusieurs tests ; un rapport vert sans lien exigence/commit ne suffit pas. Les IDs locaux servent à naviguer, pas à créer de nouvelles obligations de modèle.

### 13.4 Format du futur journal de preuve

| Champ | Exemple fictif (aucune exécution) |
|---|---|
| ID / lien | G13-T15 ; API-T31 ; G12-T36 |
| Version/commit/lock | à renseigner après exécution réelle |
| Environnement et périmètre | CPU local ; fixture synthétique ; modèle technique non promu |
| Action / commande | future, à renseigner exactement |
| Attendu | HTTP 500 INTERNAL_ERROR, aucun résultat |
| Observé / preuve | non observé, aucune capture ni sortie |
| Verdict | not_run |
| Responsable / date | à renseigner lors de réalisation |
| Écart / prochaine action | aucune conclusion technique ; implémenter puis tester après autorisation |

Conserver pass/fail/blocked/not_run selon contrat, motif des cas non applicables et preuve nettoyée. Un test bloqué ne devient pas pass. Les preuves réelles de droit/évaluation/ACL restent en zone autorisée. Ne publier que référence approuvée ou agrégat communicable, jamais un hash de test réservé transmis à M2/M3. Les logs ne contiennent pas d'image, payload Base64 ou patient ID ; ne pas utiliser un nom de fichier utilisateur comme identifiant de journal.

## 14. Erreurs, causes et correctifs

| Symptôme futur | Cause possible | Action minimale et retest |
|---|---|---|
| 503 readiness dans TestClient | lifespan absent, bundle non promu ou erreur réelle | vérifier fixture et démarrage, ne pas forcer ready ; G11-T02–04 |
| TestClient incompatible HTTPX | versions non compatibles | revoir locks approuvés étape 10, pas de downgrade silencieux |
| `pytest` zéro test | sélection/collecte incorrecte | vérifier noms, dossier et collection, jamais interpréter comme pass |
| 422 FastAPI générique au lieu du code public | handler/validation non harmonisé | corriger adaptateur selon API §7, tester forme complète |
| Carte transposée mais tailles carrées identiques | confusion H/W, ordre mémoire | fixture asymétrique et repères, G13-T11/13 |
| Alignement correct à DPR 1 mais pas 2 | CSS/backing store divergents | vérifier transform commune et dimensions réelles |
| Test concurrence intermittent | attente basée sur temps, garde trop courte | barrières déterministes, vérifier ordre cleanup |
| RAM croît après annulation | worker actif, graphes/hooks/Blob retenus | garder budget, attendre fin, purge et isolation ; G13-T17/26 |
| Score modifié en UI | tri/arrondi/softmax côté client | garder class_order et décision IA, format d'affichage seulement |
| Hash valide mais bundle non ready | provenance/droit ou cross-file invalide | ne pas contourner : vérifier preuve d'approbation |
| CI verte mais modèle inexistant | CI synthétique seulement | distinguer recette réelle, pas de promotion |
| Test externe visible au train | isolation effective manquante | stopper accès et évaluation, incident, audit/protocole renouvelé si nécessaire |
| Scanner signale dépendance | advisory applicable ou non | identifier version, exposition, correctif compatible, revalidation ; risque critique non maîtrisé bloque |
| Screenshot contenant données privées | preuve mal gouvernée | stopper diffusion, supprimer selon politique, incident/autorisation ; remplacer par preuve synthétique autorisée |

## 15. Optimisation stockage, RAM, CPU et GPU

P0 : CI CPU, petits tenseurs et rasters, aucun téléchargement de datasets/poids, pas de duplication Bronze/Silver/Gold ; réutiliser fixtures déterministes avec isolation des mutations. Les caches sont bornés et séparés selon confiance ; éviter cache d'upload, graphes conservés et logs de réponse. Le contrat Data DC22 et budget 05 s'appliquent, notamment total cible 100 Go, budget Bronze 65 Go et cache 7 Go selon limites déjà approuvées. Vérifier l'allocation réelle de chaque zone avant écriture ; ne pas transformer les plafonds en objectifs de consommation. 0 DH : utiliser ressources gratuites/locales autorisées ; si indisponibles, réduire le périmètre approuvé ou signaler blocage, jamais acheter sans accord. GPU facultatif pour tests techniques ; toute mesure GPU indique device/profil et ne remplace pas preuve CPU serve.

Protocole futur de performance : fixer matériel/OS, commit, versions, modèle/release autorisée, catégorie de taille, option XAI, concurrence contrôlée et nombre d'observations décidé avant mesure ; échauffement explicite, temps de chargement séparé, RSS de pointe et mémoire navigateur (outil disponible), taille binaire/JSON, spool temporaire et disque avant/après, erreurs et taux de rejet. Rapporter médiane, distribution ou max selon effectif réel et méthode, pas de seuil arbitraire. Ne pas déduire un plafond safe d'une moyenne ; tester cas limites et marge mémoire, définir quotas après mesures approuvées. Augmentation de charge progressive locale avec arrêt sûr et autorisation, jamais saturer un service public. Pas de benchmark réel aujourd'hui.

## 16. Sécurité, droits, biais et limites scientifiques

### 16.1 Upload et validation en profondeur

Le navigateur non fiable n'autorise aucune décision de sécurité. `accept`, suffixe et MIME sont des signaux, non preuves. Serveur : multipart exact, nombre de parts, longueur réelle en streaming bornée même sans Content-Length, allowlist format et signature, rejet incohérent, contrôle en-tête H/W/frame/decoded_bytes avant allocation si possible et après décodage. Borne multiplication entière contrôlée, aucun contournement par resize/recompression silencieuse. PNG/JPEG P0, DICOM Web P1 seulement si autorisé et contrôlé, Data DICOM requis si source. Ne pas supposer qu'un DICOM sans tag évident est anonyme : pixels incrustés et tags privés restent risques. Refuser contenu et identité non admissibles, pas de diagnostic de qualité clinique. Vérifier droits serveur même si bouton masqué.

### 16.2 Chemins, injections et secrets

Ne pas utiliser filename comme chemin ; traiter upload en mémoire ou fichier temporaire à nom serveur, répertoire contrôlé et non public ; éviter traversal, chemins absolus, symlinks/reparse, permissions trop larges. Résoudre/valider confinement des chemins autorisés selon Data/IA ; ne pas accepter chemins ou URLs arbitraires utilisateur. Pas de shell construit depuis champs API, de `eval`, de chargement dynamique de module par nom utilisateur. JSON strict : pas de clés inconnues, dupliquées, nonfini ou combinaison incohérente ; schémas de sortie allowlist. Frontend utilise JSX texte, pas `dangerouslySetInnerHTML` pour données non fiables, pas d'URL externe arbitraire. CSP [A] politique minimale à configurer et vérifier selon besoins réels (notamment blob image), sans directive permissive ajoutée pour masquer un bug ; choix effectif et headers de production G14. CORS origine exacte autorisée, pas wildcard avec credentials ; CORS n'est ni auth ni pare-feu. HTTPS requis pour mise en ligne, vérification réelle G14 ; ne pas désactiver vérification TLS. Secrets hors Git, fichiers de config publics exempts de clés privées, `VITE_*` exposés client, pas de secret côté navigateur. Si fuite, retirer/rotater secret, vérifier historique et déclarer incident selon autorisation ; pas de suppression silencieuse de traces nécessaires.

### 16.3 Ressources, concurrence et purge

Admission bornée par profils approuvés, délai, quota et budget d'entrée/sortie ; pas de retry aveugle de POST ni file illimitée. Garde commune tous forwards concernés, hooks/graphes libérés avant réutilisation, état incertain retire readiness. Purge `finally` et contrôle des résidus crash selon politique ; fermer handles et spools, ne pas promettre effacement physique sécurisé sur SSD à partir d'un simple unlink. Aucun stockage persistant des uploads, pas de réemploi entraînement, pas de cache navigateur/analytics sur payload. Object URLs révoquées, mémoire/Canvas/bitmap nettoyés, abandon des réponses obsolètes. Contrôler aussi fichiers temporaires d'outils de test et artefacts CI. Pas de logs payload, tags identifiants, chemins internes, trace publique ; seules métadonnées autorisées et événements techniques minimisés. Droits réévalués avant émission, publication conditionnelle.

### 16.4 Chargeur sûr et chaîne d'approvisionnement

Vérifier origine et approbation, hashes et cross-file avant charger ; prévenir remplacement entre contrôle et lecture (snapshot stable), architecture whitelist, torch.load avec weights_only=True et map_location CPU, state_dict strict et validation dtype/shape/finitude, pas de fallback non sûr. `weights_only` ne résout pas tous risques ; vérifier advisories de la version installée et ne charger aucun checkpoint non fiable, même pour « tester ». Aucune acquisition implicite. Actions CI épinglées à SHA vérifié, permissions minimales, locks, revue des dépendances directes et transitives. Audits automatiques conditionnels, triage par exposition et version ; pas de déclaration « sans vulnérabilité » parce qu'un outil est vert. Ne pas transmettre packages privés ou métadonnées sensibles vers services externes non autorisés. Pas de pentest actif sur infrastructure tierce.

### 16.5 Droits et science

M1 vérifie accès/source/version et droits distincts acquisition, entraînement, stockage, poids, cloud, diffusion ; unknown = bloque l'action. M2 n'obtient que données autorisées ; évaluateur habilité et ACL réels pour interne/externe, aucun manifeste/cache/hash/log réservé communiqué au train. M3 n'obtient que bundle et agrégats/exemples autorisés. Les classes restent provisoires jusqu'à audit des annotations ; absence de label ne signifie pas normal. Grad-CAM n'est pas segmentation ni localisation validée, score non diagnostique. Un test de parité ne prouve pas la pertinence clinique. Un plan mono-source ne démontre pas une généralisation externe ; limites explicites, aucune optimisation sur test final. Toute preuve médicale réelle doit rester dans le cadre de recherche autorisé et la validation clinique est hors MVP.

## 17. Livrables et critères d'acceptation

### 17.1 Acceptation documentaire de G13

- 20 rubriques, ressources officielles, exemples et exercices corrigés, matrice de traçabilité, scénarios futurs et responsabilités.
- Références aux trois contrats et suites existantes, six routes, six artefacts, plans A/B/C et 38 décisions inchangés ; pas de test déclaré exécuté.
- C01 ouvert ; limites d'accès, Git, droits, environnement, capacités et accords individuels explicitement conditionnels.
- Pas d'installation, exécution, mesure, acquisition, implémentation, entraînement ou déploiement. Validation explicite de G13 avant G14.

### 17.2 Critères opérationnels futurs — tous non exécutés

| Gate | Condition de preuve | Responsable |
|---|---|---|
| R1 Frontière Data | droits, attestation, mapping/recette, isolation effective, checks de splits/duplication, C01 résolu ou blocage documenté avant usage concerné | M1/M2/évaluateur |
| R2 IA | formes et preprocessing, modèle réel/val sélection, six artefacts sûrs, provenance, parité et XAI, plan/niveau correct | M2/M1/M3 |
| R3 API | six opérations, schémas/erreurs/limites, readiness réelle, aucun mock, rejet et purge | M3/M2 |
| R4 UI | vraie recette navigateur, PNG/CAM/masque alignés, states et versions, accessibilité et avertissements | M3/M2 |
| R5 Sécurité | ACL/permissions, fichiers/ressources bornés, secrets, droits par destination, logs nettoyés, aucune fuite ; défaut critique non maîtrisé bloque | Tous |
| R6 Concurrence/ressources | garde forwards et cleanup effectifs, mesures CPU/RAM/disque et plafonds approuvés, 0 DH/100 Go | M2/M3/M1 |
| R7 Industrialisation | CI CPU et revue PR avec locks, contrôle dépendances, suite pertinente et preuves réelles ; écarts bloquants explicités | M3/tous |
| R8 Recette scientifique et produit | évaluateur confirme protocole et résultats communicables par niveau/plan ; dossier de recette et restrictions ; AC10/14 restent G14 | Tous + évaluateur |

### 17.3 Recette Go/No-Go future

1. Geler commit, contrats, profil, release, droits et protocole applicables. Séparer tests synthétiques (CI) et vraie recette (zone autorisée). Vérifier que la machine réelle et le navigateur sont déclarés.  
2. Rejouer tests unitaires et contractuels concernés, puis tests de frontière et recette navigateur ; collecter preuves non sensibles, mesurer ressources ; les assertions critiques incluent refus, concurrence, sécurité et XAI.  
3. Vérifier niveau et plan auprès de M1/M2/évaluateur, pas à partir d'un bouton ready. Vérifier les résultats de G08 réellement obtenus et droits de communication.  
4. Triage : bug critique (fuite/identité/chargeur/absence de modèle ou défaut P0) → No-Go du périmètre ; isoler et corriger puis rejouer tests impactés et régression. P1 non disponible → désactiver explicitement, documenter ; pas de fausse preuve.  
5. Go pré-déploiement local seulement si gates applicables satisfaits et revus. Le Go MVP local complet attend encore recette Docker G14 et documentation G15 ; pas d'autorisation de mise en ligne par G13. La publication exige droits, HTTPS et capacité réels.  
6. Enregistrer décision, propriétaires, date, commit, écarts, preuves autorisées et prochain jalon dans STATUS/rapport. Ne pas fermer un No-Go par simple approbation documentaire. Les trois membres et l'évaluateur doivent attester ce qui relève d'eux ; la validation de la porteuse ne remplace pas leurs attestations.

## 18. Replis A/B/C et priorités

Les niveaux IA/API §12.1.1 et API §9 ne changent pas. `limited_demo` exige gates communs, vrai modèle admissible sélectionné sur validation et val réellement mesurée communicable ; E4 seulement plan A et dépendances réalisées. Test interne/externe éventuellement non évalués selon contrat et report explicite ; aucun mock, aucune revendication de généralisation. `complete_mvp` : A E1–E4 plus interne et E5 externe indépendant ; B E1–E3 plus interne et E5, E4 reportée ; C E1–E3 plus interne, E4/E5 reportées, externe deferred, repli motivé et approuvé après examen alternatives. Aucun changement de plan fondé sur score final. Les conditions détaillées de publication et preuves restent celles des contrats. Si aucun modèle admissible, seulement environnement de développement/test identifié, non ready pour release, aucune démo présentée comme promue. Le statut measured communicable obligatoire ne se remplace pas par withheld/invalidated.

P0 : six opérations, PNG/JPEG, intégrité, parité, sécurité, tests réels et alignement navigateur ; CPU local et recette documentaire. P1 : DICOM Web, calibration/abstention et réglages avancés uniquement si activés et prouvés ; Playwright/coverage/outils avancés si ressources et compatibilité. P2 : Cornerstone3D, services supplémentaires et industrialisation lourde hors MVP. Si limite de temps, garder P0 et ne pas revendiquer complet si gate manquant ; différer automation ou P1, pas les preuves indispensables. Si droits/capacité empêchent public, Docker local autorisé en G14, sans coût supplémentaire. Pas d'accès cloud non autorisé. C01 demeure suivi ouvert.

## 19. Ressources officielles vérifiées

Recherche ciblée le 28 novembre 2026 ; pages officielles consultées ou retrouvées via résultats officiels. Les docs stables/actuelles ne prouvent pas la version installée, ni la compatibilité des locks. Lire les passages ciblés, pas les sites en entier. Les règles propres au projet proviennent des contrats, pas de ces tutoriels.

| Priorité | Ressource officielle et passage | Utilisation pédagogique |
|---|---|---|
| E | [pytest — How to use fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html) : fixture, scope, teardown | Préparer fixture et nettoyage |
| E | [pytest — Parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html) : paramétrisation fonctions/fixtures | Cas limites sans duplication |
| E | [FastAPI — Testing](https://fastapi.tiangolo.com/tutorial/testing/) : TestClient | Tester routes en processus |
| E | [FastAPI — Testing Events](https://fastapi.tiangolo.com/advanced/testing-events/) : lifespan et context manager | Démarrage/fermeture |
| E | [HTTPX — Transports](https://www.python-httpx.org/advanced/transports/) : ASGI Transport, ASGI startup/shutdown | Client async et lifespan explicite |
| E | [Vitest — Mocking](https://vitest.dev/guide/mocking.html) : doubles | Transport injecté et spy |
| A | [Vitest — Coverage](https://vitest.dev/guide/coverage.html) : providers et reporting | Comprendre limites de couverture |
| E | [Testing Library — About Queries](https://testing-library.com/docs/queries/about/) : get/query/find, priorité | Requêtes sémantiques |
| E | [React Testing Library — API](https://testing-library.com/docs/react-testing-library/api/) : render, cleanup | Tests composants |
| P1 | [Playwright — Writing tests](https://playwright.dev/docs/writing-tests) : locators et assertions | Automatisation conditionnelle |
| P1 | [Playwright — Assertions](https://playwright.dev/docs/test-assertions) : expect et auto-retry | Attentes observables |
| P1 | [Playwright — Visual comparisons](https://playwright.dev/docs/test-snapshots) : screenshots | Comparaison synthétique, environnement stable |
| E | [GitHub Actions — Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) : least privilege, untrusted code, SHA pinning | Revue workflow |
| E | [GitHub Actions — How-tos](https://docs.github.com/en/actions/how-tos) : workflows et sécurité | Navigation vers instructions adaptées à l'environnement |
| E | [OWASP — API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) : dix catégories | Modèle de menaces pertinent |
| E | [OWASP — File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) : type, signature, taille, stockage | Admission en profondeur |
| A | [OWASP — Content Security Policy Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Content_Security_Policy_Cheat_Sheet.html) : défense XSS | Configuration conditionnelle G14 |
| E | [PyTorch — Serialization semantics](https://docs.pytorch.org/docs/stable/notes/serialization) : weights_only security | Chargement sûr et limites |

Parcours pédagogique : R1 pytest/FastAPI/HTTPX, R2 Vitest/RTL, R3 navigateur, R4 OWASP/PyTorch, R5 CI. G01–G12 restent ressources propriétaires pour pixels, IA et UI. Aucune dépendance téléchargée, aucun dépôt tiers exécuté. Vérifier les advisories applicables et versions réellement résolues en étape 10 puis avant release.

## 20. Prompt exact de la future séance d'apprentissage et réalisation

> Nous sommes en phase réalisation autorisée de PneumoVision AI, guide G13 V1.0 validé, bloc B1. Consulte DECISIONS 38, index V1.1, contrats Data V1.1 et IA/API V1.2, G01–G12 et STATUS actualisé. Enseigne-moi les tests logiciels au niveau étudiant : AAA, fixtures, assertions, niveaux et pyramide par risques ; donne une démonstration et un exercice, attends ma réponse avant correction. Ensuite accompagne-moi par petits blocs, explique entrées/sorties, dimensions, chemins et commandes CMD adaptées. Réutilise les tests existants, qualifie leurs IDs par guide, priorise les frontières et la vraie recette navigateur. Ne déclenche aucun test réservé scientifique hors compte évaluateur, ne charge aucun poids non fiable et n'utilise aucune donnée patient en CI. Respecte les six endpoints, six artefacts, plans A/B/C, 0 DH et 100 Go, aucun mock promu. Après chaque bloc, demande validation et consigne preuves réelles, tests non exécutés, fichiers, blocages et prochaine action. G14 reste propriétaire de Docker et déploiement.

### Bilan S6.16 — rédaction et prochaine validation

G12 V1.0 validé explicitement et finalisé : seul statut et précision G12-T36 (CONTEXT_MISMATCH interne, HTTP 500 INTERNAL_ERROR public entier), contenu pédagogique inchangé ; journal ajouté. G13 V1.0 préparé, 20 rubriques, 22 exercices corrigés, 24 questions de maîtrise, 32 scénarios transversaux futurs et 8 gates opérationnels. Étape 6 : 17/19 rédigés (89,5 %), 16/19 validés (84,2 %) ; index 1/1, contrats 3/3, guides 12/15 validés (13/15 rédigés). Data 5/5 et IA 7/7 validés ; Full Stack 4/5 rédigés, 3/5 validés ; documentation finale 0/1. Préparation globale 5/11 (45,5 %, hors étape 0). Après validation G13 : 17/19 et Full Stack 4/5 validés. C01 ouvert, Git réel non inspecté, accords individuels et preuves opérationnelles non attestés. Les limites, versions, droits et évaluations restent conditionnels. Aucun test technique exécuté. Aucun changement de contrat, de décision ou d'autre guide. G14/G15 non commencés.

**Prompt suivant après validation :** Je valide définitivement G13 V1.0 sur le plan documentaire. Finalise son statut sans changement de fond et ajoute le journal STATUS en préservant son historique. Prépare uniquement S6.17 — G14 Docker Compose et déploiement, selon index V1.1 et trois contrats validés, 20 rubriques, sources officielles, Docker local reproductible et mise en ligne conditionnelle ; garde 0 DH/100 Go, six routes/artefacts, plans A/B/C, C01 ouvert. Fournis G13 final, G14 et STATUS complets téléchargeables. Attends validation avant G15. Aucune installation, acquisition, implémentation, exécution technique ou entraînement.

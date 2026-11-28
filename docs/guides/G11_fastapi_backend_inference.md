# G11 — FastAPI et Backend d'inférence

**Version : V1.0 — finale validée explicitement sur le plan documentaire** · S6.14 · 28 novembre 2026  
**Chemin :** `docs/guides/G11_fastapi_backend_inference.md`  
**Pilote :** M3 ; M2 révise le raccordement moteur, M1 les droits et métadonnées ; revue croisée à attester.  
**Référentiel :** DECISIONS consolidé (38 IDs), étapes 01–05 V1.1, index 06 V1.1 §5, Data V1.1, IA V1.2 finale, API V1.2 finale, G01–G10 (G10 V1.1 finale), STATUS S6.13 et fiche C01. Les copies consultées proviennent de la bibliothèque et des livraisons précédentes ; Git réel non inspecté. **[E] essentiel MVP P0 ; [A] approfondissement ; [P1] facultatif conditionnel.** Tous fragments, calculs et tests sont des illustrations pour la réalisation future, non exécutés. Aucun fichier applicatif créé, aucune installation, acquisition, inférence, mesure, entraînement ni déploiement. Prototype de recherche non clinique.

## 1. Objectifs et acquis mesurables

À la fin de la future séance, savoir expliquer à un autre étudiant la trajectoire complète d'une requête HTTP, choisir la méthode et le code de réponse contractuels, identifier le rôle de chaque dossier, lire un schéma Pydantic V2, expliquer une requête multipart et ses limites, distinguer santé de disponibilité, suivre les cinq appels internes IA, calculer le volume des trois payloads, expliquer la protection des forwards, classifier une erreur partielle ou entière et préparer des tests ciblés. M3 devra montrer ultérieurement un backend fonctionnel à M2/M1, pas simplement un Swagger accessible. M2 doit pouvoir relire l'adaptateur sans réapprendre React. La maîtrise se vérifie par exercices §10, questions §11 et preuves futures §13/17. Les durées seront établies à l'étape 8 ; pas de nouvelle charge imposée.

## 2. Prérequis et dépendances

[E] Python : fonctions, classes, annotations, exceptions, context managers, bytes/str, listes/dictionnaires, imports de packages, JSON. Réviser PyTorch eval et gradients (G05–G06/G09), types et cycle de release (G10 §§3,7,9), droits G02, décodage G01/G03 ; la chaîne de données G04 et les expériences G07/G08 restent hors serveur. Aucun dataset nécessaire pour apprendre HTTP. Exercices papier et futures fixtures synthétiques séparées d'une release. Préparation complète, étape 10, audit 11 et reconfirmation J1 obligatoires avant réalisation. Pour l'intégration réelle, M2 livre un moteur et un bundle réellement autorisés ; M1 atteste droits d'usage/diffusion ; M3 possède la politique web et les limites approuvées. Une absence de modèle n'est pas un obstacle à la préparation, mais bloque la prédiction réelle. C01 G04 reste suivi ouvert ; ne pas recréer le guide.

## 3. Concepts théoriques progressifs

### 3.1 [E] Client, serveur, réseau

Le client initie un échange (par exemple navigateur ou futur client de test). Il connaît une adresse et le contrat HTTP, pas les objets Python internes. Le serveur reçoit, contrôle, traite et répond. Une URL combine schéma (`https` en public), hôte, port éventuel, chemin et paramètres éventuels. TCP fournit un transport fiable pour HTTP/1.1 ou HTTP/2 sur TCP ; TLS protège les échanges en transit, pas la mémoire ni les logs. HTTP est un protocole applicatif ; JSON est un format de représentation. Le client ne charge pas PyTorch et ne décide pas du mapping. En local le futur proxy pourra servir le frontend et transmettre `/api/v1/...` au backend ; cette exploitation relève de G14.

```text
Client HTTP → serveur ASGI Uvicorn → application FastAPI
             → contrôles HTTP/admission → route → service
             → moteur IA déjà chargé → résultat typé
             → projection autorisée → JSON HTTP → client
```

Les décisions A02-01/02 imposent un monolithe modulaire, pas un réseau de microservices. Le moteur est un package Python appelé dans le même processus. Pas de DB, broker, job ID, polling ou API d'entraînement. Les traitements scientifiques se déroulent hors ligne. « Synchrone » dans le contrat signifie une requête/réponse complète, non un job durable ; cela ne prescrit pas `def` plutôt que `async def` pour chaque fonction.

### 3.2 [E] HTTP et REST

Une requête porte méthode, cible, en-têtes et parfois corps ; une réponse porte statut, en-têtes et corps. GET lit sans effet métier voulu ; répéter une lecture n'est pas une demande d'inférence. POST transmet les données d'une nouvelle analyse, non idempotence garantie : aucun cache de résultat, pas de retry implicite. PUT/PATCH/DELETE ne sont pas nécessaires ici. REST est une manière d'organiser les interactions autour de ressources et représentations, non une bibliothèque. L'API du projet utilise des GET de métadonnées et un POST de calcul ; pas besoin d'inventer un CRUD. `Content-Type` décrit le corps envoyé ; `Accept` indique le format souhaité. `X-Request-ID` et `Cache-Control: no-store` selon API §2. Un statut 200 ne signifie pas modèle médicalement fiable ; un statut 503 signifie que le service ne peut pas fournir la capacité demandée. HTTP 206 correspond aux plages d'une représentation, non à une explication Grad-CAM manquante.

| Famille | Sens | Application |
|---|---|---|
| 2xx | requête traitée | 200 normal, abstention valide ou partiel XAI admissible |
| 4xx | requête/admission refusée | 400,403,413,415,422,429 ; 404/405 route/méthode inconnue |
| 5xx | incapacité/défaut serveur | 500 défaut, 503 indisponibilité, 504 délai passerelle |

Voir API §7 : ne pas supposer qu'une 4xx est toujours une faute de l'utilisateur (quota par exemple). Pas de 201/202 obligatoire, ni nouvelle route.

### 3.3 [E] ASGI, Uvicorn, FastAPI et Pydantic

ASGI définit le dialogue Python entre serveur et application via `scope`, `receive`, `send`. Le scope décrit notamment type HTTP, chemin, méthode et headers ; receive livre des événements, send produit le début de réponse puis les octets. Uvicorn gère les connexions et ce protocole ; FastAPI s'appuie sur Starlette pour le routage/middleware et utilise Pydantic pour types et schémas. Pydantic V2 vérifie les objets ; il ne contrôle pas à lui seul les droits, l'authenticité d'un PNG ou l'invariance scientifique. OpenAPI décrit les opérations, leurs paramètres, `requestBody`, contenus MIME, réponses et schemas ; Swagger UI est un outil documentaire, pas une preuve d'acceptation. Documentation locale facultative, désactivable publiquement ; seules les six routes métier sont normatives.

`async def` peut céder la main lors d'une attente I/O ; un calcul CPU PyTorch ne devient pas non bloquant par le seul mot `async`. Les handlers synchrones sont exécutés dans un thread pool par FastAPI ; les appels bloquants faits directement dans une coroutine bloquent sa boucle. Prévoir un chemin borné pour le calcul, avec admission AVANT accumulation des uploads ; même instance et gate commun. Pas de création illimitée de threads, pas de tâche d'arrière-plan qui survit à la requête sans contrôle. [A] ASGI lifespan, portée processus, événements de déconnexion et contre-pression ; un worker supplémentaire charge généralement sa propre copie du modèle et requiert une nouvelle mesure. Un verrou de thread n'est pas partagé entre processus.

### 3.4 [E] Cycle de vie, health et readiness

Au démarrage, charger la configuration de confiance, nettoyer uniquement le spool contrôlé, vérifier les limites, les droits et les six artefacts, utiliser `load_engine` avec device autorisé. Une seule instance par processus initial ; mode eval et poids immuables. Vérifier capacité canonique et XAI, parité et gates avant ready. Si absence de release admissible, conserver une réponse de diagnostic de disponibilité sans prétendre fournir un résultat (health 200 possible, ready 503). Ne pas relancer un chargement lourd sur chaque ping. Échec structurel ou révocation de droits : empêcher les nouvelles analyses ; traiter les requêtes en cours suivant API §6.4, recontrôler avant émission. À l'arrêt, fermer admission, drainer calculs effectifs, libérer objets et temporaires. L'application peut être vivante mais non prête, ou momentanément saturée sans perdre l'identité de sa release.

### 3.5 [E] Validation et responsabilités

Trois barrières distinctes : transport (parts, taille, format annoncé, limite corps), admission/droits (périmètre, release, exemples allowlist), moteur (décodage, politique de pixels, géométrie et recette). Pydantic vérifie ensuite types et contraintes de réponse. La vérité scientifique reste M2, le serveur ne refait ni softmax ni Grad-CAM ni canonicalisation. L'UI n'est pas une barrière de sécurité. Les logs sont une sortie à protéger autant que le JSON.

## 4. Mathématiques utiles

### 4.1 [E] Octets, dimensions, Base64

Pour Hc×Wc, N=Hc×Wc. Carte float32 : 4N octets ; masque : N octets (un bool par octet 0/1, pas 1 bit). Une suite de n octets forme ceil(n/3) groupes de 3 ; chaque groupe est représenté par 4 caractères Base64, padding final si nécessaire. Longueur B(n)=4 ceil(n/3). Pour PNG de P octets, corps prédictif complet de taille au moins B(P)+B(4N)+B(N), plus structure JSON, versions, scores, géométrie et avertissements. Le serveur mesure/budgetise les octets UTF-8 réellement émis, pas le nombre de caractères Unicode. P dépend du contenu et de la compression PNG ; aucune taille de PNG réelle postulée.

Exemple fictif Hc=512 Wc=1024 : N=524288 ; carte=2097152 octets (2 Mio) ; masque=524288 (0,5 Mio) ; B(carte)=2796204, B(masque)=699052 ; total Base64 XAI=3495256 octets (environ 3,33 Mio), hors PNG/JSON. Si P fictif=300000, B(P)=400000 ; total des trois chaînes=3895256 octets. Un résultat sans XAI ne porte que le PNG et le JSON, heatmap et valid_mask null. Un dépassement de limite de réponse peut rendre XAI partiel seulement si base sûre et budget compatible ; base trop grande → 503, pas de resize arbitraire.

### 4.2 [E] Représentation little-endian

Float32 IEEE 754 = 4 octets, little-endian range l'octet de poids faible en premier. Pour 1.0, bits hex 3f800000 ; octets 00 00 80 3f. Pour 0.5 : 00 00 00 3f ; pour 0.0 : 00 00 00 00. Une machine big-endian doit produire la représentation LE explicitement. En row-major, pixel (i,j) de carte à l'offset 4(iW+j), masque à iW+j. Base64 est un encodage réversible, ni compression ni chiffrement. PNG 8 bits quantifie uniquement le rendu visuel canonique ; si intensité déjà dans [0,1], q=floor(255v+0,5), erreur ≤0,5/255, sans toucher au tenseur ou à la CAM (IA §7.1.2). La carte float32 reste exacte bit à bit, aucune palette.

### 4.3 [E] Géométrie et mémoire

Les tailles sont [H,W], positions [x,y] avec x horizontal. `xy_pixel_edges`: centre (j+0,5,i+0,5), rectangles demi-ouverts. Matrices affines 3×3 en vecteur colonne, chaîne brute→canonique→modèle. Exemple papier Hc=100 Wc=200 resize direct vers 224×224 : sx=1,12, sy=2,24, matrice diag(sx, sy, 1) = diag(1.12, 2.24, 1) ; le backend ne calcule pas cette matrice en production, il reçoit celle effectivement appliquée. Crop peut perdre des pixels, donc masque ≠ carte clinique ; pas de reconstruction. Les entrées `[1,3,224,224]` float32 occupent 602112 octets (588 Kio). Pour deux requêtes, les deux tenseurs seuls doublent ; ajouter raw, canonical, CAM, PNG, Base64, JSON et graphes. Pic de mémoire n'est pas somme des seuls poids ; mesurer avec et sans XAI.

### 4.4 [A] Concurrence et budget de temps

Si un seul forward à la fois et durée fictive de service 2 s (sans prétention de performance), trois requêtes admises simultanément impliquent pour la troisième au moins environ 4 s d'attente si FIFO et aucun autre coût. Ne pas fixer la file ou timeout à partir de cet exemple. Un budget complet comprend réception + admission + décodage + préparation + attente verrou + prédiction + XAI + encodage + envoi. Une file non bornée ne résout jamais la saturation. L'objectif indicatif CPU chaud <5 s vient des documents précédents, pas d'une mesure ni d'un SLA.

## 5. Dimensions et types

| Objet | Type / taille | Propriétaire |
|---|---|---|
| file | UploadFile, octets bornés | M3 transport |
| DecodedImage | pixels raw + DecodeContext typé, forme selon recette | M2 |
| PreparedImage.tensor | torch.float32 CPU [1,3,224,224] | M2 |
| PreparedImage.geometry | Geometry, raw_hw/canonical_hw/model_hw, matrices, rectangles, ops | M2 |
| PreparedImage.canonical_display | CanonicalDisplay PNG immuable, channels 1 ou 3, bit_depth 8 | M2 |
| PredictionResult | K logits et K ClassScore ordonnés, status ok/abstained, versions, contexte | M2 |
| GradCAMResult | [Hc,Wc] float32 CPU et bool CPU si ok ; erreur typée sinon | M2 |
| CanonicalImage/HeatmapPayload/ValidMaskPayload | JSON Base64 ; dimensions canoniques, longueurs exactes | M3 projection |
| PredictResponse | champs API §5.3, aucun contexte privé | M3 |

K et ordre de classes définitifs dépendent du mapping audité ; pas de liste 0/1/2 figée. `model_hw=[224,224]` est invariant, pas la taille canonique. Les flags, indices et dimensions ne doivent pas être convertis implicitement depuis bool ou chaînes. Les scores sont fractions non arrondies, non probabilités cliniques. `context_id` interne ≠ `request_id` HTTP opaque ; ils ne sont pas interchangeables. Unités : octets, Kio=1024, Mio=1048576, latence ms. Aucune borne numérique nouvelle.

## 6. Technologies, versions et choix déjà validés

| Technologie | Famille retenue / statut |
|---|---|
| Python | 3.12 selon IA ; version exacte/lock étape 10 |
| FastAPI / Starlette | FastAPI 0.x stable, Starlette résolue via compatibilité FastAPI |
| Pydantic | V2.x, pydantic-core transitif ; pas d'API V1 |
| Uvicorn | branche stable compatible, 1 worker initial ; pas de patch fixé |
| python-multipart | analyse des formulaires fichier, version stable verrouillée à confirmer |
| httpx / pytest | tests futurs, pas dépendance runtime ajoutée sans nécessité |
| PyTorch / torchvision | candidats IA 2.14.x/0.29.x ; repli contrôlé 2.13.x/0.28.x après preuve ; pas installation |
| pydicom/codecs | web P1 uniquement si profil audité et autorisé |
| stdlib | base64, struct, contextlib, pathlib, logging ; pas de codec CAM externe obligatoire |

Références : 04 §§solutions/familles et T04-06 ; 05 profils `serve.in`/lock, `pyproject.toml` ; IA §2. Pas de requirements backend concurrent. FastAPI plutôt que Flask/Django déjà décidé ; aucune réouverture. Uvicorn n'est pas un modèle IA. Pydantic V2 ne remplace pas les contrôles interchamps et droits. Licences et versions exactes à revérifier à l'étape 10, pas de preuve de compatibilité ici.

## 7. Entrées, sorties et liens aux contrats

### 7.1 [E] Les six endpoints

Tous GET sans corps ni query/path métier. Voir API §§3,5,7,10 pour schémas exhaustifs et exemples. Aucun endpoint supplémentaire.

| Route | Sortie 200 | Particularité |
|---|---|---|
| GET /health | HealthResponse | service vivant, ne fait aucun forward |
| GET /ready | ReadyResponse | 503 même schéma si not_ready ; pas de résultat mock |
| GET /api/v1/model-info | ModelInfoResponse | projection allowlist du bundle, 503 si droits/identité absents |
| GET /api/v1/metrics | MetricsResponse | available/not_available ; 503 registre invalide |
| GET /api/v1/examples | ExamplesResponse | catalogue autorisé, Base64 PNG/JPEG ; peut être vide |
| POST /api/v1/predict | PredictResponse | multipart file, include_gradcam facultatif true ; 200 ok/partial ou erreur entière |

`HealthResponse` contient request_id, api_version, service pneumovision-api, status ok. `ReadyResponse` ajoute research_only, status, flags model_loaded/release_verified/prediction_available/gradcam_available/examples_available, model_version/promotion_level/reason_code nullables selon §3.2. Ready 200 exige capacité XAI P0 et canonique démontrées, release réellement promue et droits courants ; exemple-only exige catalogue admissible. Ready 503 impose prediction_available et gradcam_available false. `ModelInfoResponse` contient les identités/architecture/classes/ScoringConfig du model_config, web_limits de preprocess, plan/niveau/reports de provenance, limites transport et flags de service ; aucune référence privée. `MetricsResponse` projette metrics.json sans recalcul, `PublicMetrics` et `MetricEntry` exacts §5.4 : méthodes de scoring par entrée, valeurs nulles et statuts de mesure, effectifs, classes, calibration/abstention, latence ms ; pas de confusion not_available HTTP/not_evaluated scientifique. `ExamplesResponse` count=items.length, chaque élément autorisé, bytes/format/identité cohérents. Une absence connue de catalogue peut être 200 not_available ; un contrôle de droits indisponible = 503. Exemples publics uniquement non-patient autorisés ; aucun exemple de test réservé.

### 7.2 [E] Frontière moteur IA V1.2

```text
load_engine(release_dir: AuthorizedLocalPath, device: ApprovedDevice) -> Engine
engine.decode_image(content: BoundedBytes, format: ValidatedFormat) -> DecodedImage
engine.prepare_image(image: DecodedImage) -> PreparedImage
engine.predict(image: PreparedImage) -> PredictionResult
engine.generate_gradcam(image: PreparedImage, class_index: int) -> GradCAMResult
```

Ces signatures sont celles de IA §7.1, pas une classe alternative. Le moteur produit le rendu PNG en même temps que le preprocessing partagé (IA §7.1.2) ; le service ne l'obtient ni par inversion de normalisation ni par redécodage de l'upload. Vérifier en-tête PNG, H/W et bornes, associer les mêmes versions/contexte, encoder bytes exacts. Data §9 conserve son triplet et sept métadonnées ; aucun Dataset dans l'API. PredictionResult.status devient `prediction_status`, tandis que `status` HTTP ok/partial dépend de XAI. `predicted_index` et `predicted_class` null en abstention validée P1, scores conservés ; cible CAM uniquement predicted_index en ok, aucune classe client. Si include_gradcam=false, not_requested (même si abstention), sinon abstention -> not_applicable. Pas de logits ou context_id publics. `warning` obligatoire ; `research_only=true` ne valide pas cliniquement.

### 7.3 [E] Versionnement et enveloppes

`api_version="1.2"`, URI `/api/v1`, `model_contract_version="1.2"` là où prévu, `artifact_schema_version="1.1"`, Data V1.1. Ne pas ajouter des champs de version aux réponses qui ne les prévoient pas. Les versions scientifiques réelles proviennent du bundle, pas de la version du guide. Scores dans class_order, pas de tri ni second scoring ; contrôler finitude/somme/argmax conformément aux tolérances IA déjà approuvées sans corriger le résultat. Les champs requis nullable (`str | None` sans défaut dans Pydantic V2) ne sont pas des champs facultatifs. `ErrorResponse` exact API §5.5 ; `/ready` 503 est une exception. Un HTTP 500 entier ne contient ni score ni image ni carte. Réponse non JSON d'un proxy : indisponibilité transport, pas de prédiction.

### 7.4 [E] Statuts XAI et nullabilité

| Situation | status / prediction_status | gradcam.status | payloads |
|---|---|---|---|
| XAI valide | ok / ok | ok | carte + masque non null |
| XAI isolée indisponible | partial / ok | unavailable | tous deux null |
| option false | ok / ok ou abstained | not_requested | null, reason CLIENT_DISABLED |
| option true + abstention | ok / abstained | not_applicable | null, reason PREDICTION_ABSTAINED |
| contexte ou base invalide | HTTP 500 ou cause applicable | aucun résultat | aucun PredictResponse |

Cible, reason et error_code doivent respecter API §§4.5,5.3 ; ne pas créer d'objet GradCAMResult fictif pour les branches où le moteur n'a pas été appelé. Échec de budget XAI avant calcul possible selon API, reason RESPONSE_LIMIT ; pas de downsampling. Vérifier tous les éléments privés avant d'enlever les champs internes.

## 8. Chemins exacts du repository

```text
backend/app/
  main.py                  # application, lifespan, middleware, routeur
  core/config.py           # paramètres de confiance, limites, CORS
  core/errors.py           # mapping, handlers, logs nettoyés
  api/routes.py            # six endpoints, orchestration HTTP
  schemas/prediction.py    # requête/réponse, géométrie et payloads
  schemas/metadata.py      # health/ready/info/metrics/examples
  schemas/errors.py        # ErrorResponse
  services/upload_validation.py # validation transport et droits d'admission
  services/inference.py    # orchestration moteur, budget, pin, gate
  services/explainability.py # projection XAI, pas calcul Grad-CAM
  services/model_registry.py # cycle de release et état autorisé
  services/public_metadata.py # projection de métadonnées autorisées
backend/demo/              # exemples autorisés et index privé, hors données Git
src/pneumovision/inference/{preprocessing,loader,predictor}.py
src/pneumovision/explainability/gradcam.py
artifacts/releases/<model_version>/ # six fichiers, lecture seule
tests/api/test_routes.py
tests/api/test_uploads.py
```

Les deux chemins `tests/api/` sont à la racine. Les `__init__.py` déjà prévus dans 05 sont conservés. Aucun module additionnel obligatoire, pas de backend de formation, ni copie `src`. G12 frontend ; G13 `tests/integration/`, CI et sécurité approfondie ; G14 Docker. Les noms de fonctions locaux des fragments §9 sont explicatifs et à définir en réalisation, pas des signatures normatives ni des fichiers créés.

## 9. Réalisation future en petites sous-étapes

Chaque sous-étape sera commencée après autorisation de réalisation, avec compréhension, mini-exercice et test isolé avant intégration. Les fragments suivants ne constituent pas une application complète et ne sont pas exécutables ensemble ; les symboles métiers (registry, validators, policy, service) désignent les futurs composants, pas des bibliothèques nouvelles. Ne jamais copier un fragment simplifié en production sans les contrôles du contrat.

### 9.1 [E] Lire un modèle Pydantic V2 et un décorateur

```python
from typing import Literal
from pydantic import BaseModel, ConfigDict

class HealthResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)
    request_id: str
    api_version: Literal["1.2"]
    service: Literal["pneumovision-api"]
    status: Literal["ok"]
```

`BaseModel` donne la validation ; `Literal` fixe une valeur autorisée ; extra forbid rejette les champs inconnus ; strict limite la coercition. Ce fragment reprend exactement HealthResponse de API §5.2 ; les autres modèles se construisent à partir du contrat, pas par copier-coller de modèles IA. Un validateur de chaîne non vide, de forme, de finitude ou de type exact (notamment bool vs int) reste nécessaire selon le champ. `model_validate` valide un objet, `model_dump(mode="json")` le projette en types JSON ; contrôler les duplicats lors du parsing en amont car un dictionnaire ne les conserve plus.

```python
from fastapi import APIRouter, Request
router = APIRouter()

@router.get("/health", response_model=HealthResponse)
def health(request: Request) -> HealthResponse:
    return HealthResponse(request_id=request.state.request_id,
                          api_version="1.2", service="pneumovision-api", status="ok")
```

Le décorateur associe méthode/chemin à une fonction ; `request.state.request_id` est posé par la couche de confiance avant la route. Ce morceau suppose la présence du middleware, du header miroir et des handlers. `response_model` aide à documenter/valider la réponse ; retourner directement une Response peut contourner cette validation, donc valider explicitement les objets avant émission et budget. Pas de preuve de fonctionnement sans tests. Mini-exercice : ajouter un champ `debug_path` serait-il valide ? Non, extra forbid et fuite potentielle. Ne jamais retourner le registre complet sous prétexte que response_model filtrera tout.

### 9.2 [E] Lifespan et registre

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app):
    # Pseudocode : initialisation hors boucle bloquante selon capacité.
    app.state.registry = await initialize_authorized_registry()
    try:
        yield
    finally:
        await drain_and_close_registry(app.state.registry)

app = FastAPI(lifespan=lifespan)
app.include_router(router)
```

Avant yield : démarrage ; après : arrêt. `initialize_authorized_registry` devra vérifier config, droits, artefacts, politique et capacité, appeler le chargeur M2 une fois par processus, nettoyer même si démarrage partiellement échoué et produire un état non prêt en cas d'absence connue. `drain_and_close_registry` ferme admission et attend le travail effectif ; pas de libération prématurée. Ne pas appeler un load_engine à chaque route. Ready lit un état cohérent et courant, pas un bool forcé. Exercice : un modèle chargé mais licence révoquée donne health 200 possible, ready 503. Un nouveau worker ≠ partage des poids automatiquement.

### 9.3 [E] OpenAPI et schémas interchamps

Dans API §5.5, chaque opération décrit `responses` et contenus. Reproduire les types exacts, déclarer les réponses 400/403/413/415/422/429/500/503 et 504 passerelle selon contrat, ne pas laisser le 422 automatique détailler l'entrée. `/ready` doit décrire aussi 503 ReadyResponse. Pour `POST` le requestBody multipart possède `file` binaire et option textuelle strictement `true|false` par contrat, bool conceptuel et parsing explicite. Ajouter `responses` documentaires ne suffit pas à imposer les vrais statuts. Validation interchamps par `@model_validator(mode="after")` et contrôles de contexte côté service. Exemple isolé de principe (pas un nouveau DTO) : dans PredictResponse, si gradcam.status == ok, vérifier shapes et byte_length des deux payloads et canonical_image.hw == geometry.canonical_hw ; sinon appliquer la nullabilité exacte. Un validator ne doit pas recalculer la carte, les scores, le mapping ou inventer une raison. L'identité context_id disparaît seulement après contrôle interne.

### 9.4 [E] Multipart et UploadFile

```http
POST /api/v1/predict HTTP/1.1
Host: localhost:8080
Accept: application/json
Content-Type: multipart/form-data; boundary=toyBoundary

--toyBoundary
Content-Disposition: form-data; name="file"; filename="toy.png"
Content-Type: image/png

[octets synthétiques autorisés, non fournis]
--toyBoundary
Content-Disposition: form-data; name="include_gradcam"

false
--toyBoundary--
```

Une part = en-têtes propres + octets, séparés par boundary. En Python `UploadFile` expose filename, content_type, file, méthodes read/seek/close ; ce sont des informations non fiables, un spool peut passer de RAM à disque. Ne pas supposer que le seuil de spool limite la taille d'upload. Une signature FastAPI `file: UploadFile` ne garantit ni unicité des parts ni budget avant parsing ; une simple `Form(bool)` accepterait des textes non contractuels. Contrôler taille du corps pendant réception ASGI/proxy, nombre de fichiers/champs et budget spool avant allocation ; vérifier la collection complète des parts, duplicats/inconnus, type de part et option. Les limites de parser disponibles dépendent de version ; ne pas s'appuyer sur une seule option pour les fichiers. La signature documentaire OpenAPI reste API §5.3. Le parsing doit préserver 400 FILE_MISSING/FILE_EMPTY/INVALID_MULTIPART vs 422 INVALID_FORM_FIELD, 415 type global non multipart. Exemple de conversion locale isolée :

```python
def parse_cam_option(text: str) -> bool:
    if text == "true":
        return True
    if text == "false":
        return False
    raise ValueError("INVALID_FORM_FIELD")  # future erreur HTTP typée, 422
```

L'absence (distincte de vide) donne true au niveau parsing ; duplicat est rejeté avant appel. Le code ne reçoit pas le multipart complet ; la future route utilise le parseur contrôlé. Lire par blocs bornés, vérifier total d'octets y compris transfert sans Content-Length, fermer dans finally, ne pas faire `await file.read()` illimité. Aucun filename utilisé comme path. Test mental : `yes`, `1`, `True`, `false ` sont invalides ; deux parts `file` -> 400 même si une seule semble exploitable.

### 9.5 [E] Admission PNG/JPEG, DICOM P1

Ordre : (1) limiter corps/parts et concurrence, (2) vérifier droits/politique de fichier ou allowlist exemples sur octets, (3) déterminer format réel et cohérence MIME/extension, (4) appliquer les limites web de `preprocess.json`, (5) déléguer au moteur decode_image et prepare_image, (6) vérifier sortie/budget de base. Une signature PNG ne prouve pas l'intégrité, JPEG peut être tronqué, fichier polyglotte ambigu refusé, archive/SVG/PDF non pris en charge. Vérifier dimensions positives, H×W et allocation décodée avant coût élevé quand possible, puis après ; pas de décodage forcé DICOM. M2 possède codecs, orientation/EXIF, alpha, photométrie, LUT, MONOCHROME1, rescale et normalisation ; M3 ne les réimplémente pas. P1 DICOM seulement si web_limits, syntaxes, privacy et capacité approuvées ; Data peut admettre un format que web refuse. DICOM multiframe, ambigu, syntaxe non approuvée : refus sûr. L'âge/la projection/le caractère CXR ne sont pas garantis par un parseur ni par le modèle ; avertissement et périmètre non clinique. Détails G01/G03, IA §6.2.1 et API §6.

### 9.6 [E] Orchestrer le moteur, sans dupliquer la science

```text
admettre la requête bornée, fixer snapshot autorisé
try:
    decoded = engine.decode_image(content, validated_format)
    prepared = engine.prepare_image(decoded)
    vérifier identité, CanonicalDisplay et budget de base
    prendre gate exclusif de l'instance (tous chemins de forward)
    try:
        result = engine.predict(prepared)
        vérifier PredictionResult + rattachement et versions
        si option false: construire projection not_requested
        sinon si result.status == abstained: projection not_applicable
        sinon:
            si budget XAI impossible mais base fiable: partial autorisé
            sinon cam = engine.generate_gradcam(prepared, result.predicted_index)
            contrôler identité/classe/geometry/pass_logits selon IA/G09
            si CONTEXT_MISMATCH: échec entier HTTP 500
            si CAM_FAILED isolé, base sûre: HTTP 200 partial sans carte/masque
            autres cas: appliquer API §7, jamais généraliser à toutes exceptions
    finally:
        attendre fin effective, garantir cleanup moteur puis libérer gate
    projeter types HTTP sans recalcul, vérifier tailles, droits et snapshot
    valider et envoyer JSON
finally:
    fermer upload/spool, libérer références et budget admission après fin usages
```

Le gate englobe aussi predict sans CAM et smoke éventuel ; la préparation peut avoir lieu avant le gate seulement dans le budget admission et sans forward. `generate_gradcam` est propriétaire de ses gradients/hooks, le backend garantit la coordination. Ne pas passer `class_index` reçu du client (interdit), ni appeler `predict` sur l'image canonique quantifiée. Les exceptions sont dispatchées suivant leur code et stage, pas transformées en réponse partielle par un `except Exception`. Vérifier la parité sans recalcul des scores ; G09/IA définissent tolérances et contrôles. Si runtime incohérent, readiness revue. Aucun modèle/fichier réellement chargé ici.

### 9.7 [E] Sérialisation transport

```python
import base64
import struct
# Illustration papier : deux valeurs synthétiques déjà float32 exactes.
raw = struct.pack("<2f", 0.0, 1.0)
encoded = base64.b64encode(raw).decode("ascii")
mask_raw = bytes((0, 1))
```

`<` force little-endian ; `f` encode IEEE binary32 ; Base64 produit bytes ASCII puis str JSON. Le futur adaptateur devra copier les bits float32 du tableau CPU de M2 sans conversion numérique inutile (ordre C et byte order explicites) ; exemple struct n'est pas une boucle recommandée pour une grande carte. Vérifier shape [Hc,Wc], finitude et [0,1], masque 0/1, au moins un couvert, heatmap=0 en dehors ; ne pas réparer. Encodeur PNG : seulement `base64.b64encode(prepared.canonical_display.png_bytes)`, pas un nouveau PNG. Contrôler longueurs avant encodage, pas de data: prefix, pas de palette. Validation stricte du Base64 (alphabet standard, padding, réencodage canonique si contrôle nécessaire), bornes avant décodage. Si réponse base dépasse plafond -> 503 ; si XAI seule dépasse et base valide -> partial (RESPONSE_LIMIT selon API §4.5). Aucun arrondi du score scientifique ; format UI relève G12.

### 9.8 [E] Erreurs HTTP et middleware

Les handlers normalisent `RequestValidationError`, les exceptions HTTP et IAError, et les défauts internes. Ne jamais publier `exc.errors()` brut, filename ou message IA ; utiliser texte sûr et request_id. `X-Request-ID` généré par serveur, identique corps/en-tête ; pas d'ID patient. Les contraintes d'ordre de middleware doivent garantir limites avant parsing, ID disponible dès rejet, et nettoyage si erreur. Les headers cache selon API §2. Une erreur de validation de réponse est 500 entier, non un 422 client. Un mapping `CONTEXT_MISMATCH -> INTERNAL_ERROR` public/500 n'expose pas la cause privée. Pour `/ready` not_ready, retourner ReadyResponse/503 et non ErrorResponse. Voir §14 pour matrice. Les métriques sont lues seulement depuis registre public autorisé ; aucun accès Data privé ni test final. Exemples : vérifier droits et count, ne pas exposer chemin ; route POST n'accepte pas `example_id`.

### 9.9 [E] Concurrence : expérience mentale

Requête A : predict → capture hook → forward CAM → gradient → retrait. Si B fait un forward pendant capture, le hook de A peut recevoir les activations de B. `eval()` ne protège pas cet effet. Un lock autour de register/remove uniquement ne suffit pas. Verrou exclusif par instance partagé par A et B, acquis avant predict, gardé jusqu'à fin effective de XAI/cleanup. Ne pas acquérir un lock bloquant directement sur event loop ; exécution bornée et stratégie de thread/gate cohérente. Métadonnées ne font pas de forward et ne doivent pas attendre ce gate. Sémaphore admission limite aussi décodages et file d'attente. Annulation client/timeout : arrêter coopérativement si possible, sinon laisser finir sous budget et conserver gate, ne pas retourner de résultat au client parti ; ne pas créer de nouvelle tâche durable. GPU éventuel : synchronisation/fin effective si nécessaire. Release pin immuable, activation atomique et droits recontrôlés ; pas d'endpoint de hot swap. [A] Optimiser seulement après preuves G13 et mesures, pas ajouter Redis/Celery.

### 9.10 [E] Progression future et preuve par bloc

| Bloc | Entrée | Sortie attendue future | Preuve à préparer |
|---|---|---|---|
| B1 | contrat §5.2 | health/ready schémas | tests route sans modèle |
| B2 | configuration autorisée | registre/lifespan | chargement unique via double de test |
| B3 | multipart fictif | validation et erreurs | cas manquants/duplicats/taille |
| B4 | moteur M2 admissible | orchestration avec prepared | identité et appels vérifiés |
| B5 | sorties typées | projection et budget | round-trip bits, nullabilité |
| B6 | artefacts autorisés | métadonnées | droits/versions et absence de fuite |
| B7 | ensemble local | tests API ciblés | preuves §13, revue M2/M1 |

Ne pas commencer B2 avant maîtrise B1, ni B4 réel avant bundle admissible. Les doubles de test restent isolés et étiquetés, jamais ready réel. G13 étendra les tests croisés, G14 la recette Docker.

### 9.11 [A] Lire un validateur interchamps et préparer les limites

Fragment isolé à placer ultérieurement dans la classe `CanonicalImage` exacte d'API §5.3, pas un modèle alternatif :

```python
from pydantic import model_validator

@model_validator(mode="after")
def check_encoded_length(self):
    expected = 4 * ((self.byte_length + 2) // 3)
    if len(self.data_base64) != expected:
        raise ValueError("Inconsistent payload length")
    return self
```

Le type et la borne de byte_length, la forme et les dimensions doivent déjà être validés ; le validateur de longueur n'est pas un décodeur PNG. Avant un décodage Base64, appliquer le budget approuvé ; puis vérifier strictement alphabet/padding, nombre d'octets et en-tête/dimensions. Si ce défaut survient en sortie serveur, 500 entier. Un modèle Pydantic ne remplace pas le contrôle d'admission avant lecture. `max_part_size` décrit dans Starlette Requests concerne les champs non fichier ; ne jamais l'utiliser comme preuve de limite d'octets fichier. Les options Uvicorn, Starlette et proxy seront évaluées sur le lock effectif, pas sur les valeurs par défaut de leurs docs. Les déclarations `responses={503: {"model": ReadyResponse}}` sur une route GET ready expliquent le schema d'erreur intentionnelle dans OpenAPI mais ne changent pas d'elles-mêmes le statut effectivement émis.

## 10. Exemples fictifs et exercices corrigés

### 10.1 Réponse health (illustration syntaxique, aucun serveur)

```json
{"request_id":"toy-request-health","api_version":"1.2","service":"pneumovision-api","status":"ok"}
```

### 10.2 Ready sans modèle (HTTP 503, même schéma)

```json
{"request_id":"toy-request-ready","api_version":"1.2","research_only":true,"status":"not_ready","model_loaded":false,"release_verified":false,"prediction_available":false,"gradcam_available":false,"examples_available":false,"model_version":null,"promotion_level":null,"reason_code":"MODEL_UNAVAILABLE"}
```

Les request_id sont fictifs ; en runtime identifiants opaques générés serveur et header correspondant. Pour les exemples complets de model-info, metrics, examples, PredictResponse ok/partial/abstention et erreurs, lire API §10.4–10.26 ; ces schémas longs ne sont pas dupliqués dans le guide. Les exemples de release sont hypothétiques, jamais preuve.

### 10.3 Exercices avec corrections (papier)

1. URL `https://demo.example/api/v1/metrics` : schéma https, hôte demo.example, chemin /api/v1/metrics ; GET sans corps. Aucun endpoint nouveau.
2. Un modèle absent mais serveur vivant : health 200 ; ready 503 ; predict 503 si entrée admissible, pas de faux score.
3. `file` absent : 400 FILE_MISSING ; option absente : true ; option `TRUE` : 422 ; deux parts `file` : 400 INVALID_MULTIPART.
4. Client annonce JPEG mais signature PNG : 415 ; PNG tronqué réellement corrompu : 400 INPUT_DECODE ; syntaxe DICOM non admissible dans profil activé : selon cause 422 INPUT_DECODE ; DICOM désactivé 415.
5. 1024×1024 canonique : N=1048576, CAM 4194304 octets, masque 1048576 ; Base64 respectivement 5592408 et 1398104, total 6990512 octets. PNG et JSON en plus.
6. Une carte 2×3 : 6 floats =24 octets, Base64 32 ; 6 octets masque -> 8 caractères. Pixel ligne 1 colonne 2 (indices zéro) : offset 4*(1*3+2)=20 pour carte, 5 pour masque.
7. PNG de 7 octets (exemple de taille seulement, pas PNG réel) : Base64 12 caractères, padding deux `=` ; pour 6 octets, 8 et aucun padding.
8. Valeur canonique v=0,25 : q=floor(63,75+0,5)=64 ; relecture visuelle 64/255≈0,251 ; erreur≈0,001. Ce rendu n'alimente pas le tensor.
9. Hc=256 Wc=512, crop canonique partiel : les dimensions du masque restent [256,512] ; les pixels hors champ sont faux, pas « normaux » ; on ne reconstruit pas un masque d'après la couleur.
10. Un score est 0,57612 : backend conserve valeur et classe M2 ; affichage 57,6 % facultatif G12, sans changer argmax ou abstention.
11. P1 abstention vraie, option true : predicted_class/index null, scores conservés, gradcam not_applicable. Si option false, not_requested. Jamais normal par défaut.
12. CAM_CONSTANT avec base valide : 200 partial ; heatmap/valid_mask null. Si le context_id de CAM ne correspond pas : 500 entier INTERNAL_ERROR public, audit privé CONTEXT_MISMATCH.
13. Carte de taille correcte mais PNG canonique issu d'une autre requête : 500 entier, même si les prédictions paraissent valides.
14. Modèle en eval et deux forwards simultanés durant hooks : risque de contamination ; gate commun avant predict, maintien jusqu'au cleanup effectif.
15. A timeout mais thread continue : ne pas libérer gate ni admission avant fin effective ; pas de nouvel appel sur même instance en conflit.
16. Metrics externe `deferred` : valeur null et raison selon source, ne pas afficher 0 %, ni lancer test depuis route. Plan C ne démontre pas généralisation externe.
17. Catalogue vide connu : 200 not_available si registre sain ; registre de droits illisible : 503. Ne pas chercher sur disque au hasard.
18. CORS autorise une origine : cela ne prouve pas une autorisation d'upload ; un client non navigateur peut ignorer CORS.
19. SHA-256 conforme mais droits de poids inconnus : pas de modèle promu ; ready 503. Une fixture techniquement fonctionnelle n'est jamais limited_demo.
20. Si P=200000 octets, B(P)=266668 ; avec exercice 6, minimum chaînes=266708 octets ; ajouter JSON ; ne pas en déduire un plafond officiel.

## 11. Questions de maîtrise

Répondre sans lire puis comparer au corrigé §10 et au contrat. (1) Différence serveur ASGI/framework/validateur ? (2) Pourquoi POST n'est pas GET ? (3) Pourquoi 200 partial ≠ 206 ? (4) Que signifie ready si le modèle est chargé mais droits absents ? (5) Pourquoi UploadFile n'est pas une limite de taille ? (6) Quels champs multipart sont permis et quelle valeur par défaut ? (7) Différence Content-Type et Accept ? (8) Qui décide de la photométrie et du mapping ? (9) Pourquoi PreparedImage.canonical_display plutôt qu'inversion tensor ? (10) Quelle différence H/W et x/y ? (11) Calculer Base64 pour 4N et N. (12) Pourquoi Base64 ne protège pas la confidentialité ? (13) Qui fixe predicted_index ? (14) Quels cas XAI sont non_applicable/not_requested ? (15) Pourquoi CONTEXT_MISMATCH ne peut être partiel ? (16) Pourquoi protéger aussi les forwards sans XAI ? (17) Comment gérer timeout alors que calcul continue ? (18) Pourquoi ne pas exposer le registre brut ? (19) Quand metrics not_available est-il normal ? (20) Que prouve une fixture ?

Repères de correction : 1 Uvicorn transporte, FastAPI route, Pydantic valide ; 2–7 §§3/7/9.4 ; 8–10 §§4/7.2 ; 11–12 §4.1–2 ; 13–15 §§7/14 ; 16–17 §9.9 ; 18–19 §7.1/16 ; 20 §18. Expliquer chaque réponse avec un cas concret. Pas de seuil de réussite institutionnel fixé ici ; si erreur sur identité, droits ou concurrence, reprendre la sous-étape avant implémentation.

## 12. Commandes futures (non exécutées)

Windows CMD, racine du dépôt, environnement `serve` autorisé et résolu à l'étape 10 ; les commandes supposent fichiers futurs présents. Aucune installation maintenant. Les ports locaux 8000/8080 étaient candidats dans 05, à confirmer ; ci-dessous uniquement exemple local de commande future avec port 8000 proposé.

| Commande future | Entrée et sortie attendue | Erreur typique / action |
|---|---|---|
| `python --version` | interpréteur sélectionné, version attendue du lock | mauvais environnement -> vérifier activation |
| `python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --workers 1` | module futur, démarrage local et lifespan | import/module absent, port occupé -> vérifier racine/lock, ne pas lancer en public |
| `curl.exe -i http://127.0.0.1:8000/health` | headers et JSON health | connexion refusée -> vérifier serveur local |
| `curl.exe -i http://127.0.0.1:8000/ready` | 200 ou 503 conforme | ne pas remplacer 503 par mock |
| `curl.exe -i -F "file=@chemin-vers-exemple-synthetique.png;type=image/png" -F "include_gradcam=false" http://127.0.0.1:8000/api/v1/predict` | fichier synthétique autorisé local et réponse attendue selon état | fichier absent/forbidden/503 -> lire statut, ne pas envoyer de patient |
| `python -m pytest tests/api/test_routes.py tests/api/test_uploads.py` | tests futurs, rapport assertions | dépendance/fixture non disponible -> vérifier lock et environnement |

Les chemins et commandes sont illustratifs, aucun fichier synthétique n'est créé. Pour Colab/Kaggle, G11 privilégie local : pas de tunnel public ni d'upload patient ; notebook IA reste hors ligne. Docker et commandes de déploiement réservés G14, pas de build. Ne jamais exécuter avant autorisation de réalisation.

## 13. Tests futurs — assertions, preuves et limites

Tests ciblés de G11 dans `tests/api/test_routes.py` et `tests/api/test_uploads.py`, les doubles de moteur sont uniquement techniques et hors promotion. TestClient de FastAPI avec context manager pour lifespan ; config injectée de test ; aucun appel réseau, dataset ou vrai checkpoint obligatoire pour tests unitaires. Ne pas faire passer une fixture pour une release. En tests de projection on vérifie la forme d'un objet hypothétique sans activer le registre réel. Les cas de release réelle nécessitent preuves M2 et droits ; G13 approfondit intégration, sécurité et concurrence, G14 Docker. Tous les scénarios suivants : **not_run**.

| ID | Scénario | Assertion future / preuve |
|---|---|---|
| G11-T01 | health sans modèle | 200, schéma exact, aucun forward |
| G11-T02 | ready absence de bundle | 503 ReadyResponse, flags faux |
| G11-T03 | bundle invalide/non approuvé | 503, pas de prédiction ni mock |
| G11-T04 | cycle de vie test | chargeur appelé une fois par processus, fermeture/drain attestés |
| G11-T05 | méthodes/chemins | six routes métier exactes, 404/405 normalisés |
| G11-T06 | OpenAPI | six opérations, media types, 503 readiness spécifique |
| G11-T07 | request_id | header=corps, différent par requête, valeur client non utilisée |
| G11-T08 | cache | no-store sur réponses prévues, pas de résultat persistant |
| G11-T09 | multipart absent/vide | 400 codes exacts, purge |
| G11-T10 | champ inconnu/dupliqué | 400, pas d'appel moteur |
| G11-T11 | bool option | absence true, true/false exacts ; autres 422 |
| G11-T12 | type global/boundary | 415 non multipart ; 400 boundary invalide |
| G11-T13 | tailles corps et fichier | 413, y compris stream sans longueur ; fermeture spool |
| G11-T14 | pixels/dimensions/allocation | rejet selon DecodePolicy, pas de resize contournant |
| G11-T15 | PNG/JPEG discordance | 415 ; contenu corrompu 400/422 selon cause |
| G11-T16 | DICOM désactivé | 415, aucune activation automatique |
| G11-T17 | DICOM P1 conditionnel | codecs/syntaxes/frame/politique selon profil, preuve séparée |
| G11-T18 | droits upload | 403, mode examples-only vérifié côté serveur |
| G11-T19 | appels moteur | decode/prepare une fois, même PreparedImage aux deux passes |
| G11-T20 | option false | aucun generate_gradcam ; not_requested exact |
| G11-T21 | abstention | null index/classe, scores, not_applicable si option true |
| G11-T22 | rendu canonique | PNG bytes exacts, dimensions et versions, aucune reconstruction |
| G11-T23 | CAM/masque | bit à bit round-trip LE, octets 0/1, ordre C |
| G11-T24 | shape/longueur/valeurs | rejet défaut, pas de correction de carte |
| G11-T25 | XAI isolée | CAM_FAILED/CAM_CONSTANT/CAM_GRADIENT/CAM_GEOMETRY selon conditions, partial et nulls |
| G11-T26 | mismatch | 500 entier même si prédiction apparemment valide |
| G11-T27 | budget réponse | base trop grande 503 ; XAI seule partial admissible |
| G11-T28 | scores invalides | 500 entier ; pas de softmax backend |
| G11-T29 | erreur inconnue | 500 nettoyé, pas de trace, pas de partiel |
| G11-T30 | metadata model-info | allowlist et identité exacte, aucun chemin privé |
| G11-T31 | metrics sans données communicables | not_available/null/raison ; aucune mesure inventée |
| G11-T32 | metrics avec statuts | méthodes, nulls, classes et unités inchangées ; droits vérifiés |
| G11-T33 | examples | count, MIME, longueur, droits ; vide connu vs registre invalide |
| G11-T34 | admission saturée | 429 ; aucun calcul non borné |
| G11-T35 | forward concurrent | B ne traverse pas gate pendant hooks A, test déterministe par barrières |
| G11-T36 | exception/annulation | gate/budget conservés jusqu'à fin, cleanup et spool fermés |
| G11-T37 | retrait de release/droits | pas d'émission de réponse interdite, ready non disponible si nécessaire |
| G11-T38 | logs | aucune image/base64/score individuel/filename/tag/trace brute |
| G11-T39 | CORS | origine autorisée exacte, refus autre origine ; auth indépendante |
| G11-T40 | schema validation réponse | mauvais type/champ/nullabilité -> 500 entier, pas de fuite |

Exemple de fragment futur (non exécuté, app de test injectée sans modèle) :

```python
# Le fixture app_without_release devra construire un registre de test isolé.
def test_not_ready(app_without_release):
    from fastapi.testclient import TestClient
    with TestClient(app_without_release) as client:
        response = client.get("/ready")
        assert response.status_code == 503
        body = response.json()
        assert body["status"] == "not_ready"
        assert body["prediction_available"] is False
        assert body["gradcam_available"] is False
        assert response.headers["X-Request-ID"] == body["request_id"]
```

Ce fragment ne remplace pas la validation de toutes les clés du schéma. Les assertions sont des attentes, jamais des résultats observés. Conserver rapport réel, version du lock, contexte, cas synthétiques autorisés et échecs ; aucun log sensible. API §11 reste la recette contractuelle complète ; les IDs G11 sont des sous-tests pédagogiques, pas des exigences nouvelles.

## 14. Erreurs, causes et correctifs

### 14.1 [E] Matrice IA → HTTP (rappel exact de API §7, 21 codes)

| Code interne | Traitement public |
|---|---|
| MODEL_UNAVAILABLE | 503 MODEL_UNAVAILABLE |
| ARTIFACT_INTEGRITY | 503 MODEL_UNAVAILABLE |
| ARTIFACT_UNTRUSTED | 503 MODEL_UNAVAILABLE |
| CONFIG_UNSUPPORTED | 503 MODEL_UNAVAILABLE |
| INPUT_TOO_LARGE | 413 INPUT_TOO_LARGE |
| INPUT_FORMAT | 415 INPUT_FORMAT |
| INPUT_DECODE | 400 corruption/malformation établie, 422 contenu/codec/contexte inadmissible ; 500 défaut interne avéré |
| INPUT_DOMAIN | 422 INPUT_DOMAIN |
| INPUT_PREPROCESS | 422 si imputable entrée ; 500 INTERNAL_ERROR si défaut interne ou incertain |
| CONTEXT_MISMATCH | 500 INTERNAL_ERROR entier |
| CLASS_INDEX_INVALID | 500 INTERNAL_ERROR (aucun indice client) |
| MODEL_OUTPUT_INVALID | 500 INTERNAL_ERROR |
| CAM_CONSTANT | 200 partial si base valide, sinon échec base |
| CAM_GRADIENT | 200 partial mêmes conditions |
| CAM_GEOMETRY | 200 partial si géométrie/raster de base valides, sinon échec entier selon cause |
| CAM_FAILED | 200 partial uniquement XAI isolée, contexte sûr |
| RESOURCE_EXHAUSTED | 429 admission/quota, 503 capacité/délai global, partial seulement XAI isolée sûre |
| DATA_CONTRACT_VIOLATION | hors runtime arrêt/audit ; 500 si fuite opération, 503 preuve autorisation/artefact invalide |
| EVALUATION_FORBIDDEN | hors runtime arrêt/audit ; même règle si fuite runtime |
| EXPORT_FORBIDDEN | hors runtime aucun bundle promu ; 503 si bundle non promu, 500 opération export runtime |
| INTERNAL_ERROR | 500 entier, pas de conversion en CAM_FAILED |

Lire API §7.1 pour codes publics et conditions exactes, §4.5 pour reason/nullabilité. `IAError` code/message/retryable/stage est privé ; message brut non transmis, code inconnu ou stage impossible 500. Les causes de INPUT_DECODE/INPUT_PREPROCESS viennent du point de contrôle typé, pas d'une regex du message. Ne pas répéter automatiquement un upload. Exception de readiness 503 même schema ; `Retry-After` seulement si délai connu et cause transitoire. 504 passerelle, pas code IA, et proxy peut ne pas produire JSON. Aucun 499 contractuel.

### 14.2 [E] Erreurs courantes d'apprentissage

| Symptôme futur | Cause possible | Correction à étudier |
|---|---|---|
| 422 framework avec detail | parser/handler par défaut | normaliser selon contrat, sans entrée dans logs |
| multipart non reconnu | dépendance/Content-Type/boundary | vérifier lock et requête, pas réinstaller au hasard |
| RAM explose | read illimité, spool/queue non bornés, copies Base64 | budget avant parsing, mesurer et borner |
| /health lent | forward ou I/O lourde dans ping | health sans moteur ; éviter event loop bloquée |
| score différent backend | seconde normalisation/softmax | supprimer duplication, contrôler parité avec M2 |
| image décalée | raster raw ou H/W inversés | canonical_display exact, vérifier geometry, pas overlay |
| hook capture B | verrou non global instance | gate tous forwards et cleanup |
| 503 mais modèle chargé | droits, gates ou capacité non démontrée | vérifier preuve, ne pas forcer flag |
| connexion CORS bloquée | origine diffère protocole/hôte/port | config allowlist, pas wildcard/credentials |
| tests sans lifespan | TestClient non context manager | utiliser lifecycle et fixture isolée |

## 15. Optimisation mémoire, CPU/GPU, stockage

Budget global 100 Go provisoire, 0 DH. Ne pas copier dataset ou poids dans backend ; six artefacts read-only et exemples autorisés, pas d'historique. Admission borne aussi attente, RAM, disque spool, decoded, canonical et réponse complète ; tenir compte du pic simultané (bytes compressés + pixels + tensor + graphes + CAM + PNG + Base64 + JSON). Base64 coûte environ 4/3, et les copies transitoires peuvent doubler certaines allocations. Mesurer scopes séparés, warmup, CPU/RAM, taille canonique et XAI ; aucune valeur de concurrence/timeout/limite numérique ajoutée. CPU initial et un worker, GPU seulement autorisé si preuve. Ne pas augmenter workers pour masquer un problème de lock ; mémoire modèle par processus et threads natifs à mesurer. Prévoir quotas et purge du spool dédié au redémarrage selon politique approuvée ; pas suppression globale du disque. Si budget XAI seul dépasse, partial conditionnel ; si base impossible, 503. Ne jamais downsample/quantifier CAM, réduire résolution canonique ou contourner recette pour économiser. [A] Évaluer optimisation de copies contiguës, streaming borné du corps et monitoring agrégé, sans modifier le protocole. Pas de compression applicative nouvelle ni architecture asynchrone imposée. Mesures et locks étape 10/phase réalisation.

## 16. Sécurité, droits, biais et limites scientifiques

- Définir limites de corps/multipart, `max_bytes`, `max_pixels`, `max_height`, `max_width`, `max_decoded_bytes`, formats et syntaxes via web_limits ; Data et web distincts, recette commune. Vérifier avant et après decode, parser borné, non-confiance au filename/MIME. TransportLimits API : max_multipart_bytes, max_response_bytes, max_examples, max_examples_response_bytes ; valeurs mesurées/approuvées, pas de quota arbitraire. No-store, pas de cache de résultat ni persistance par request_id.
- Ne jamais utiliser chemin/URL client pour fichier ou poids ; noms aléatoires serveur si spool, permissions minimales, pas de volumes d'upload permanents. Fermer/supprimer sur rejet, succès, erreur, annulation et arrêt ; attendre fin réelle. Purge logique ≠ garantie d'effacement physique mémoire/SSD. Ne pas journaliser pixels, Base64, scores individuels, tags, UID, noms, chemins, secrets, exceptions brutes, corps HTTP ; logs minimaux autorisés (request_id, code, version autorisée, timing nettoyé), rétention/accès à valider. Ne pas réutiliser pour entraînement.
- Vérifier droits M1 pour données, exemples, poids et métriques, audience et environnement ; projection allowlist, aucun hash réservé, manifestes, identifiants ou références privées. Une licence d'accès ne donne pas droit de redistribution. Si retrait, stopper diffusion concernée. En public, aucun patient réel, même image sans tags ; mode approved_examples_only côté serveur si contrôle robuste absent, comparer octets autorisés. Aucun service clinique, pas de diagnostic ou triage. CXR non adulte/latéral et OOD ne sont pas détectables avec garantie ; calibration P1 non clinique ; CAM n'est pas segmentation, masque seulement couverture. Plan C ne démontre pas externe.
- CORS : origine = protocole+hôte+port ; liste exacte des origines approuvées ; préflight OPTIONS d'infrastructure, pas endpoint métier. CORS n'est pas auth et ne protège pas un appel direct. Même origine proxy privilégiée, TLS HTTPS si public, secrets hors Git/JS, runtime non root, réseau et accès minimaux, anti-abus et taux bornés. Pas d'auth/DB obligatoire nouvelle ; si accès sûr impossible, local seulement. Sécurité approfondie/CI G13, déploiement G14 ; pas de promesse de conformité réglementaire.

## 17. Livrables et critères d'acceptation

Aujourd'hui : seul guide G11 et finalisations documentaires demandées, STATUS append-only. Futur : fichiers backend §8, tests ciblés et preuves, aucune réécriture du package M2. Critères documentaires : 20 sections présentes, références normatives exactes, fragments expliqués, P0/P1 séparés, pas de nouvelle route/artefact, ressources vérifiées, validation explicite. Critères de réalisation (tous non vérifiés) :

| ID | Critère | Preuve future |
|---|---|---|
| G11-AC01 | six routes/schemas/HTTP exacts | T01–12 et OpenAPI comparé au contrat |
| G11-AC02 | upload sûr et borné | T13–18, limites approuvées et traces nettoyées |
| G11-AC03 | moteur unique et parité | T04,19–28, revue M2 |
| G11-AC04 | canonique/CAM/masque sans perte XAI | T22–27, round-trip, géométrie |
| G11-AC05 | résultats partiels et erreurs exacts | T25–29,40, matrice API |
| G11-AC06 | métadonnées autorisées | T30–33, preuve M1 |
| G11-AC07 | gate, admission, purge | T34–39, tests ciblés puis G13 |
| G11-AC08 | pas de mock promu ni fuite ni nouveau service | registre, revue M1/M2/M3 |

La validation de G11 ne prouve pas que ces critères sont satisfaits. Étapes 7–11 restent à préparer ; tests techniques seulement après autorisation. G12 ne débute qu'après accord explicite.

## 18. Replis A/B/C et priorités

P0 : PNG/JPEG, six routes, vrai moteur admissible, scores bruts, CAM et masque, canonique, limites/sécurité, métriques et exemples autorisés, readiness et erreurs. P1 : DICOM web si profil validé, calibration/abstention validées (M2/G08, pas M3), réglages avancés G12. P2 : nouvelles architectures/queues/DB/observabilité avancée hors MVP. `limited_demo` exige au moins un vrai E1/E2/E3, ou E4 uniquement pour A après ses dépendances, sélection val et métrique val communicable, gates communs et approbation/reports ; jamais fixture. `complete_mvp` A exige E1–E5 et test interne/externe admissibles ; B E1–E3/E5 et test interne/externe, E4 différée ; C E1–E3 et test interne, E4/E5 différées, repli approuvé après alternatives. Les conditions exhaustives restent IA §12.1.1 et API §9.2, pas de promotion calculée par G11. RSNA inadmissible -> arrêter expérience, tests techniques seuls ; aucune bascule selon résultat test ou manque GPU. Pas de généralisation affirmée sans externe. Docker local reproductible obligatoire ; mise en ligne conditionnelle, si droits/capacité/0 DH insuffisants rester local. Plan de secours ne modifie pas les contrats ni les six artefacts.

## 19. Ressources officielles vérifiées et parcours conseillé

Date de consultation : 28 novembre 2026. Pages officielles consultées sur le web ; aucune installation, exercice en ligne, compte payant ou acquisition. Durées non fixées (étape 8), sélectionner les passages ci-dessous, pas lire tous les sites. Les docs en ligne peuvent évoluer ; comparer aux versions verrouillées à l'étape 10.

| Priorité | Source directe | Passage / objectif |
|---|---|---|
| E | [MDN HTTP messages](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages) | structure requête/réponse, headers/body |
| E | [MDN HTTP methods](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Methods) | GET/POST et sémantique |
| E | [MDN status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status) | familles 2xx/4xx/5xx et différence 206 |
| E | [ASGI Specification](https://asgi.readthedocs.io/en/latest/specs/main.html) | application/scope/receive/send |
| A | [ASGI HTTP](https://asgi.readthedocs.io/en/stable/specs/www.html) | messages HTTP, streaming, déconnexion |
| E | [FastAPI Request Files](https://fastapi.tiangolo.com/tutorial/request-files/) | UploadFile vs bytes, multipart |
| E | [FastAPI UploadFile reference](https://fastapi.tiangolo.com/reference/uploadfile/) | read/seek/close/file, usage sync/async |
| E | [FastAPI Response Model](https://fastapi.tiangolo.com/tutorial/response-model/) | validation et projection, OpenAPI |
| E | [FastAPI Lifespan](https://fastapi.tiangolo.com/advanced/events/) | startup/shutdown et ressources partagées |
| E | [FastAPI Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) | HTTPException et handlers personnalisés |
| E | [FastAPI Concurrency](https://fastapi.tiangolo.com/async/) | def/async def, attentes et calcul |
| E | [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/) | types stricts et limites coercition |
| E | [Pydantic validators](https://docs.pydantic.dev/latest/concepts/validators/) | field/model validators, V2 |
| A | [OpenAPI 3.1.1](https://spec.openapis.org/oas/v3.1.1.html) | Paths, Operation, Request Body, Responses, Schema ; référence pédagogique, version générée à vérifier |
| E | [Python struct](https://docs.python.org/3/library/struct.html) | byte order `<`, float binary32 |
| E | [Python base64](https://docs.python.org/3/library/base64.html) | standard alphabet, encode/decode, validation |
| E | [FastAPI CORS](https://fastapi.tiangolo.com/tutorial/cors/) | origin, allowlist, credentials |
| E | [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/) | TestClient et pytest |

| E | [Uvicorn Settings](https://uvicorn.dev/settings/) | workers, options de serveur et limites, à vérifier sur le lock |
| E | [Uvicorn Lifespan](https://uvicorn.dev/concepts/lifespan/) | exécution indépendante par worker |
| E | [Starlette Requests](https://starlette.dev/requests/) | request.form, multidict, limites de champs ; max_part_size ne borne pas les fichiers dans la documentation consultée |

Les anciennes adresses www.uvicorn.org et www.starlette.io ont échoué à l'ouverture ; les nouvelles adresses officielles ci-dessus ont été retrouvées et leurs passages pertinents vérifiés. Aucun paramètre numérique de leurs exemples n'est repris comme valeur du MVP. G01–G10 sont les références propriétaires pour DICOM, PyTorch, preprocessing, calibration et Grad-CAM ; ne pas multiplier des ressources redondantes.

## 20. Prompt exact de la future séance d'apprentissage et réalisation

> Nous sommes en phase de réalisation autorisée après validation de la préparation, étape 10, audit 11 et confirmation J1. Je veux travailler G11 — FastAPI et Backend d'inférence, uniquement la sous-étape B1. Consulte DECISIONS (38), STATUS courant, 01–05, index V1.1, contrats Data V1.1, IA/API V1.2 et G10 V1.1, ainsi que G11 V1.0 validé. Explique le client-serveur, HTTP, ASGI et le rôle de health/readiness au niveau étudiant, avec un exemple, une question et un exercice ; attends ma réponse avant de coder. Ensuite accompagne-moi en petits blocs, précise les chemins, commandes Windows et résultats attendus, puis demande les preuves réelles des tests. Ne duplique pas le preprocessing/scoring/Grad-CAM, n'ajoute aucune route, ne fixe aucune limite sans mesure approuvée, n'expose aucune donnée privée, aucun mock promu. Maintiens C01 ouvert et le budget 0 DH/100 Go. À la fin, résume les fichiers, décisions, tests réels et non exécutés, blocages et prochaine action, actualise STATUS sans effacer l'historique. Ne passe pas à B2 sans ma validation.

### Bilan de rédaction et prochaine validation (annexe de suivi, hors 20 rubriques)

S6.13 clôturée explicitement, 14/19 validés. S6.14 : G11 V1.0 rédigé, 15/19 rédigés, 14/19 validés (73,7 %). Index 1/1, contrats 3/3, guides 10/15 validés (11/15 rédigés) ; Full Stack 2/5 rédigés et 1/5 validé (bilan historique à la rédaction ; G15 relève de la documentation finale). Préparation 5/11 validées. Après validation G11 : 15/19 (78,9 %). Aucun test technique, aucun changement DECISIONS/Data/G01–G09. C01 ouvert ; revue individuelle M1/M2/M3, droits, mapping, capacité, parité, évaluations et Git restent à attester. Références originelles : 05 §2/2.1 (arborescence), index §§3–5, IA §§6–9/10–12, API §§2–7/9–11, G10 §§7/9.5/13, G09 géométrie et erreurs, G08 métriques, G02 droits. Les guides G01–G10 consultés par leurs copies de travail, et leurs responsabilités reprises sans changement. Aucune nouvelle décision.

**Prompt suivant, uniquement après lecture :**

> Je valide G11 V1.0 sur le plan documentaire. Actualise STATUS.md en conservant son historique et finalise le statut du guide sans changement de fond. Prépare uniquement S6.15 — G12 React, TypeScript et Viewer selon l'index V1.1 et les trois contrats validés, avec les 20 rubriques, ressources officielles et tests futurs. Maintiens C01 ouvert, six endpoints et contraintes 0 DH/100 Go. Fournis G12 et STATUS complets, attends ma validation avant G13. Aucune installation, acquisition, implémentation, exécution technique ni entraînement.

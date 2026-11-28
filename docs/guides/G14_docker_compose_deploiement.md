# G14 — Docker Compose et déploiement | PneumoVision AI

**Version : V1.0 — finale validée explicitement sur le plan documentaire, conjointement avec l'annexe A** · S6.17 · 28 novembre 2026

**Chemin :** `docs/guides/G14_docker_compose_deploiement.md`. Pilote M3 ; M2 vérifie runtime et release ; M1 vérifie droits, données et exemples ; relecture individuelle des trois membres à attester. Préparation exclusivement documentaire : aucun fichier applicatif créé, aucune commande technique exécutée, aucun téléchargement, installation, mesure, entraînement ni déploiement. Tous les snippets sont des fragments d'étude non exécutables tels quels si des paramètres restent à résoudre. Aucun Go opérationnel.

**Référentiel :** copies disponibles de DECISIONS consolidé (38 IDs D01–10, A02-01–07, P3-1–6, T04-01–08, S05-01–07), étapes 01–05, avenant 01, index 06 V1.1 §2, §5 et §6, Data V1.1, IA/API V1.2 finales, G01–G13 et STATUS S6.16. Le dépôt Git réel n'a pas été inspecté. Les décisions et contrats priment sur les exemples. C01 reste ouvert. **E/P0** essentiel ; **A** approfondissement ; **P1** conditionnel ; **P2** hors MVP. Local reproductible P0 ; mise en ligne objectif conditionnel A02-04, jamais une dépense autorisée.

## 1. Objectifs et acquis mesurables

À la fin de la future réalisation, l'étudiant devra expliquer la différence image/conteneur/VM, lire les deux Dockerfiles et Compose, tracer un appel du navigateur au moteur IA et reconnaître où résident les données. Il devra savoir préparer un build CPU reproductible à partir des locks, vérifier les six artefacts et six endpoints, démontrer les contrôles de readiness, de confidentialité et de ressources, arrêter seulement les ressources du projet et justifier une décision de publication ou de repli local.

Livrable opérationnel futur : `docs/deployment.md` avec procédure reproductible et preuves réelles, pas un lien cloud fictif. Le produit reste un prototype de recherche non clinique ; l'hébergement n'est ni une validation scientifique ni une autorisation clinique.

## 2. Prérequis et dépendances

- G01–G04 : droits, admissibilité, isolation des données et des tests. Aucun montage Bronze/Silver/Gold. G02 demeure propriétaire de la vérification de licence ; C01 ouvert.
- G05–G10 : modèle sélectionné sur validation et bundle authentifié, modèle en eval, preprocessing unique, Gradient CAM et masques conformes, promotion selon IA §12.1.1 ; pas de modèle téléchargé au démarrage.
- G11 : routes et gestionnaires, admission, verrou de tous les forwards concernés, purge, lifespan. G12 : client même origine, Viewer et erreur transport. G13 : recette navigateur, sécurité et preuves de frontière.
- Étape 10 : vérifier Windows, virtualisation, WSL2, architecture CPU, RAM/disque, compatibilités de versions et licences ; étape 11 audit et reconfirmation J1. Toutes les actions pratiques ci-après sont réservées à la réalisation autorisée.

## 3. Concepts théoriques progressifs

### 3.1 VM, conteneur, image [E]

Une machine virtuelle virtualise le matériel et possède son propre système invité. Un conteneur isole des processus (namespaces et contrôle des ressources sous Linux), partageant le noyau de l'hôte Linux. Sous Windows avec Docker Desktop/WSL2, les conteneurs Linux s'exécutent dans un environnement Linux virtualisé : ils ne tournent pas directement sur le noyau Windows. Une image est un ensemble de couches immuables plus métadonnées ; un conteneur est une instance avec processus et couche écrivable. Plusieurs conteneurs peuvent utiliser la même image, mais ne partagent pas automatiquement la mémoire du modèle Python. Un conteneur n'est pas une sandbox parfaite ; les privilèges et montages peuvent annuler l'isolation.

Docker CLI envoie des commandes à Docker Engine (daemon, stockage, réseau). Docker Desktop fournit notamment Engine, CLI et Compose sur Windows. Docker Hub est un registre d'images ; registre et dépôt d'images ne sont pas des dépôts Git. Un tag est mutable ; un digest référence un contenu déterminé. Un digest d'image et le fichier `checksums.sha256` du bundle ont des rôles distincts : intégrité de l'image logicielle vs intégrité des fichiers IA. Aucun ne prouve les droits ou la confiance en l'émetteur.

### 3.2 Dockerfile et cache [E]

| Instruction | Rôle | Exemple de lecture |
|---|---|---|
| FROM | Base d'un stage | Python CPU ou Node pour compilation |
| WORKDIR | Dossier courant interne | `/app` n'est pas C:\\Users |
| COPY | Copie depuis contexte ou stage | copier lock avant sources |
| RUN | Action au build | installer dépendances verrouillées |
| CMD | Commande/arguments par défaut au runtime | Uvicorn en forme exec JSON |
| ENTRYPOINT | Exécutable principal (optionnel) | combinaison avec CMD ; pas de shell qui avale SIGTERM |
| ARG / ENV | build / runtime | ne jamais y stocker de secret |
| USER | UID/GID d'exécution | non-root, permissions vérifiées |
| EXPOSE | documentation du port | ne publie pas le port sur l'hôte |

Une modification du lock invalide les couches suivantes ; copier seulement les sources après installation rend le cache utile lors d'une modification de route. Supprimer un gros fichier dans une couche ultérieure ne l'enlève pas de la couche précédente. Multi-stage : compiler le frontend dans une image Node, ne transférer que `dist/` dans Nginx. Pas de Node ni node_modules de développement dans le runtime web. Une image `slim` n'est pas automatiquement sûre ou compatible ; ne pas choisir Alpine pour PyTorch sans preuve de wheels et ABI.

### 3.3 Stockage et réseau [E]

Un bind mount relie un chemin précis de l'hôte au conteneur ; `read_only: true` limite les écritures par ce conteneur mais n'empêche pas une modification sur l'hôte. Un volume Docker est géré par Engine ; aucun volume persistant d'uploads n'est nécessaire ici. Un tmpfs est volatil et consomme de la RAM : il doit être borné et purgé. Ne pas le confondre avec de l'espace disque gratuit. Un conteneur recréé perd sa couche écrivable ; un montage subsiste selon sa nature.

Compose crée des réseaux et résout les noms de services. `api:8000` est une adresse interne, `localhost` à l'intérieur de web désigne web lui-même. Le navigateur utilise le port publié de web et des URLs relatives. Une écoute `0.0.0.0` dans API n'implique pas publication si aucun `ports` n'est déclaré. Un réseau `internal` limite la connectivité externe mais vérifier réellement les flux, notamment accès à l'hôte et comportements Desktop ; ne jamais monter le socket Docker. Pas de microservices supplémentaires, DB, queue ou broker.

### 3.4 Proxy et cycle de vie [E]

```
Navigateur → 127.0.0.1:8080 (port local proposé)
            → web / Nginx : statique dist + proxy même origine
                → api:8000 (réseau Compose, pas de port publié)
                    → FastAPI lifespan / modèle CPU unique
                    → moteur IA partagé → réponses JSON
                      ↑ bundle autorisé lecture seule
```

Nginx sert HTML/CSS/JS et transmet `/health`, `/ready` et les quatre opérations `/api/v1/...` sans réécrire leurs chemins. Un fallback SPA concerne uniquement les pages, jamais l'API. `/health` sonde le processus ; `/ready` sonde la capacité réelle de servir le bundle approuvé selon API §3. Une 503 de readiness n'est pas une erreur 500 à masquer. `depends_on: condition: service_healthy` peut attendre une sonde au démarrage ; ne garantit pas la disponibilité permanente et ne redémarre pas automatiquement un service devenu unhealthy. Le choix sonde health vs ready a une conséquence : la seconde peut empêcher le démarrage de web si modèle absent ; pour une UI qui expose l'état not_ready, choisir health au démarrage et vérifier ready séparément. Ce choix de configuration est proposé pour recette, pas une nouvelle décision architecturale. Un worker initial, sans reload ; chaque worker aurait son lifespan et son modèle. SIGTERM doit permettre arrêt borné et cleanup des travaux en cours, y compris hooks et temporaires ; ne pas libérer la garde avant la fin du calcul effectif.

## 4. Mathématiques utiles

### 4.1 Stockage et unités

Budget global 100 Go décimaux (03/05, DECISIONS). Docker 7 Go = 7 milliards d'octets ≈ 6,52 Gio. Budget Docker = couches uniques + images/caches non partagés + écritures/temporaires/logs/volumes + part attribuable du disque WSL, sans recompter les mêmes couches. Mesurer aussi le pic de build, souvent plus grand que les images finales. Exemple fictif : base Python 0,20 Go, couches CPU 2,0, code 0,05, web 0,15, cache supplémentaire 2,2, temporaires/logs 0,3 → 4,90 Go ; marge théorique 2,10 Go. Pas une estimation de taille réelle. Un rebuild avec 2,5 Go supplémentaires atteint 7,4 Go, donc stop et optimiser avant poursuivre.

### 4.2 Mémoire et concurrence

`RAM_pic ≈ RAM_base + w × RAM_modèle_processus + n × RAM_travail + RAM_proxy + marge`, w workers, n travaux actifs. Les bibliothèques et allocations natives doivent être mesurées ; le partage réel de pages peut varier. Exemple fictif : base 200 Mio, modèle/processus 350 Mio, travail 250 Mio, proxy 50 Mio → 850 Mio avec w=n=1, 1450 Mio avec w=n=2, avant marge. Un seul worker n'empêche pas plusieurs threads d'exécuter un forward : garder la protection IA/API sur tous les forwards pendant capture Grad-CAM. `torch.no_grad` et `eval` ne protègent pas des hooks concurrents.

### 4.3 Corps HTTP et débit

Pour Hc×Wc=N, CAM float32 = 4N octets et masque = N. Base64 taille `4 ceil(n/3)` pour chaque objet séparé ; PNG taille B variable. Pour une image 1024×1024, CAM+masque base64 = 5 592 408 + 1 398 104 = 6 990 512 octets, auxquels s'ajoutent `4 ceil(B/3)` et le reste du JSON. À 8 Mbit/s idéaux, ces seuls 6 990 512 octets nécessitent ≈ 6,99 s, hors calcul et overhead. Cela montre pourquoi latence CPU chaude indicative <5 s n'est ni délai HTTP ni garantie réseau. Le plafond de corps multipart doit inclure frontières et champs ; ne pas confondre limite fichier, corps de requête et réponse. API §6 décide de la projection budgétaire et du contrôle JSON final.

### 4.4 Quotas et coût

Pour n requêtes séquentielles à durée t sur c vCPU et m Gio, ordre de grandeur n×t×c vCPU-s et n×t×m Gio-s ; facturation réelle dépend de démarrage, arrondi, concurrence, modèle de facturation, région, build, réseau et autres projets du compte. Exemple papier 1000×3 s×1 vCPU = 3000 vCPU-s ; à 2 Gio, 6000 Gio-s. Une franchise de calcul non dépassée n'implique pas zéro facture. Ne pas calculer le prix final sans toutes les lignes facturables.

## 5. Dimensions et paramètres utiles

| Paramètre | Statut |
|---|---|
| Deux services web/api | validé |
| API interne 8000, web local 8080 | ports proposés 05, vérifier conflits étape 10 |
| Worker initial 1 | validé T04-06 |
| Tensor float32 [1,3,224,224], PNG canonique 8 bits, CAM float32 LE, masque 0/1 | IA/API, aucun changement |
| Corps, octets fichier, pixels, decoded bytes, réponse | profil web/transport approuvé après mesure, distincts |
| RAM/CPU/temps, spool/tmpfs, logs, débit, attente | à mesurer et approuver, pas de valeurs imposées |
| Budget Docker 7 Go sur 100 Go, alertes globales 80/90/100 Go | validé documentairement |
| Déploiement public | HTTPS, droits, anti-abus, 0 DH, vraie recette et admission sûre |

Le plafond réponse n'est pas fourni par `proxy_max_temp_file_size` : ce réglage concerne buffering disque et non taille totale de réponse. L'API impose sa borne effective, le proxy gère ses propres buffers et délais. `proxy_read_timeout` concerne l'intervalle entre lectures, non une deadline globale. Le client peut annuler avant la fin du calcul ; vérifier nettoyage réel et garde IA.

## 6. Technologies sélectionnées, versions et statut

Python 3.12 référence, 3.11 repli conditionnel ; Node 24 LTS référence, Node 22 LTS ≥22.12 repli conditionnel T04-01. Paire torch/torchvision candidate 2.14.x/0.29.x et repli 2.13.x/0.28.x si incompatibilité prouvée, CPU prioritaire. FastAPI, Pydantic V2, Uvicorn ; React/Vite/TS/Tailwind ; Nginx ; Docker Engine/Compose V2 (`docker compose`). Les versions exactes de Python, Node, OS, Nginx, images et digests, locks Linux serve CPU et npm restent étape 10. Ne pas confondre lock Windows et lock Linux ; ni la version des docs et celle installée. Vérifier licences Docker Desktop (usage éducatif et autres catégories selon conditions officielles), images de base et dépendances, vulnérabilités et disponibilité des registres avant toute acquisition. Pas d'achat ni de plan payant. Node sert uniquement le build, pas le service d'inférence. Aucun ajout obligatoire d'orchestrateur, gestionnaire de secrets cloud, scanner ou superviseur.

## 7. Entrées, sorties et liens aux contrats

| Frontière | Entrée autorisée | Sortie / contrôle |
|---|---|---|
| Build API | package commun runtime, backend/app, pyproject et lock serve Linux CPU | image logicielle sans poids, données, tests réservés |
| Build web | sources frontend, npm lock, assets publics approuvés, nginx.conf | image statique |
| Runtime | bundle immuable autorisé : model.pth, model_config.json, preprocess.json, metrics.json, provenance.json, checksums.sha256 | contrôle identité/digests/canal approbation et readiness |
| Exemples | backend/demo sélection explicite, read-only | catalogue autorisé ; octets exacts renvoyés au POST |
| POST multipart | fichier PNG/JPEG P0, DICOM P1 local si validé ; paramètres API exacts | PredictionResult projeté, canonical image, CAM/masque ou partiel selon API |
| HTTP erreurs | validation, quota, timeout, défaut moteur ou proxy | codes contractuels ; pas de détail privé ni résultat inventé |

Data V1.1 reste hors runtime sauf sémantique et provenance autorisées de la release. IA V1.2 §7.1.2 expose CanonicalDisplay ; G14 ne le reconstruit pas. `CAM_FAILED` isolé peut donner 200 partial ; `CONTEXT_MISMATCH` interne donne HTTP 500 `INTERNAL_ERROR` entier. Aucun mock/fixture promu. Le chargement vérifie les six fichiers exacts, strict state_dict, weights_only=True, identité de la release et approbation authentifiée ; aucun fichier supplémentaire exigé. Le digest de l'image logicielle ne remplace pas ces vérifications. API §3, §6–9 et IA §12 gouvernent readiness, admission et promotion.

## 8. Chemins canoniques V1.1

```
PneumoVision-AI/
  .dockerignore
  .env.example
  docker-compose.yml
  pyproject.toml
  requirements/locks/       # résolution Linux serve CPU étape 10
  src/pneumovision/         # moteur partagé ; pas de code training dans runtime si évitable
  backend/Dockerfile
  backend/app/
  backend/demo/             # privé, sélection autorisée montée RO
  frontend/Dockerfile
  frontend/.dockerignore
  frontend/nginx.conf
  frontend/package-lock.json
  frontend/src/
  artifacts/releases/<model_version>/ # montage précis RO
  docs/deployment.md
```

Contexte API racine, Dockerfile backend ; contexte web `frontend/`. Aucun troisième Dockerfile à la racine, aucun nouveau service ni copie du moteur dans backend. Les fichiers futurs sont des cibles, pas des créations de cette étape. S05-01/03/04/05 et 05 §6.3, §8.2–8.3 gouvernent les copies et exclusions. G11 reste propriétaire du code des routes/schemas/services.

## 9. Réalisation future en petites sous-étapes

Tous les fragments sont des illustrations à compléter **après** autorisation de réalisation, résolution des locks et validation des limites. Les noms de variables de déploiement ci-dessous sont des exemples à raccorder à la configuration G11, pas un contrat de variables nouveau. Aucun fichier applicatif à créer maintenant.

### B1 — Vérifier machine et préparer les contextes

M3 relève système Windows, WSL2, architecture, virtualisation, espace physique réellement libre, budget des autres projets, droits administrateur et licence. M2 confirme wheel CPU et imports nécessaires. M1 confirme qu'aucune donnée n'entre dans les contextes. Les deux `.dockerignore` de 05 §8.2–8.3 sont normatifs : racine exclut notamment `data`, `artifacts`, `backend/demo`, `frontend`, configs, tests, scripts, notebooks, secrets, poids, DICOM et archives ; frontend exclut node_modules, dist, coverage, secrets, poids et données. Ne pas réécrire ces listes avec un filtre moins strict ; audit des assets publics et des fichiers restants indispensable. Un secret copié dans une couche puis supprimé reste potentiellement récupérable. Entrée : inventaire et locks approuvés ; sortie attendue : contextes minimaux et preuve de contrôle ; erreur : un contexte trop gros → stopper, examiner exclusions et COPY.

### B2 — Dockerfile API CPU

Fragment d'étude, les ARG sans défaut imposent une résolution explicite ; les chemins de sous-packages exacts et métadonnées de packaging doivent être confirmés sur le dépôt. `SERVE_LOCK` désigne un chemin de lock sous requirements/locks, pas un fichier déjà créé. La base contient les utilitaires Linux nécessaires à la création d'utilisateur ; vérifier avant choix.

```dockerfile
ARG PYTHON_IMAGE
FROM ${PYTHON_IMAGE}
ARG SERVE_LOCK
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY ${SERVE_LOCK} /tmp/serve.lock
RUN python -m pip install --no-cache-dir -r /tmp/serve.lock
COPY pyproject.toml ./
COPY src/pneumovision/__init__.py src/pneumovision/__init__.py
COPY src/pneumovision/inference/ src/pneumovision/inference/
COPY src/pneumovision/models/ src/pneumovision/models/
COPY src/pneumovision/explainability/ src/pneumovision/explainability/
# Compléter seulement les modules runtime effectivement importés.
# Build backend et ses dépendances doivent déjà être verrouillés.
RUN python -m pip install --no-deps --no-build-isolation .
COPY backend/app/ backend/app/
RUN groupadd --system app && useradd --system --gid app app
USER app
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
```

Le lock doit contenir les dépendances résolues et les exigences de build nécessaires ; si les hashes sont présents, activer leur vérification selon le format retenu. Ne pas laisser pip résoudre implicitement des dépendances hors lock. Vérifier package, imports, absence de recherche/évaluation et permissions de lecture. Le fragment n'affirme pas que les fichiers __init__ ou métadonnées requis sont déjà présents ; compléter la copie explicite sans élargir à `COPY . .`. Aucun modèle ou téléchargement de poids dans RUN/CMD, ni entraînement. `map_location` CPU et `weights_only=True` sont gérés par le loader G10, pas Docker. Une éventuelle étape builder Python doit être justifiée par les wheels réellement nécessaires ; ne pas multiplier les caches.

### B3 — Dockerfile web multi-stage

```dockerfile
ARG NODE_IMAGE
ARG NGINX_IMAGE
FROM ${NODE_IMAGE} AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY index.html tsconfig*.json vite.config.* ./
COPY src/ src/
COPY public/ public/
# Copier explicitement les autres configs approuvées si présentes.
RUN npm run build
FROM ${NGINX_IMAGE} AS runtime
COPY --from=build /app/dist/ /usr/share/nginx/html/
COPY nginx.conf /etc/nginx/nginx.conf
# UID, pid et répertoires temporaires compatibles avec la base non-root retenue.
# Définir USER non-root selon l'image exacte et vérifier ses permissions.
```

Choisir une base Nginx non-root compatible ou configurer explicitement UID/GID et chemins écrivable autorisés ; ce fragment volontairement incomplet ne doit pas être démarré avant ce contrôle. Écoute sur port non privilégié (8080 candidat). Vite produit JS/CSS statiques ; les variables VITE_* sont publiques. `npm ci` échoue si package/lock incohérents ; ne pas le remplacer par npm install pour masquer une divergence. Pas de secret ou d'URL interne api:8000 dans le bundle navigateur. Contrôler dist et vérifier qu'il ne contient aucune image patient ni métadonnées privées.

### B4 — Compose : réseau, volumes, limites et dépendances

Fragment conceptuel avec substitutions obligatoires. Les valeurs symboliques doivent être approuvées avant tout `up`. Le fichier complet futur devra vérifier UID, droits, tmpfs et politique de réseau. Les montages concernent uniquement la release sélectionnée et les exemples autorisés ; éviter toute racine de stockage privé.

```yaml
services:
  api:
    build:
      context: .
      dockerfile: backend/Dockerfile
      args:
        PYTHON_IMAGE: ${PYTHON_IMAGE:?image approuvee requise}
        SERVE_LOCK: ${SERVE_LOCK:?lock Linux serve CPU requis}
    environment:
      MODEL_RELEASE_DIR: /release
      EXAMPLES_DIR: /examples
    volumes:
      - type: bind
        source: ${RELEASE_DIR:?release autorisee requise}
        target: /release
        read_only: true
        bind:
          create_host_path: false
      - type: bind
        source: ${APPROVED_EXAMPLES_DIR:?catalogue controle requis}
        target: /examples
        read_only: true
        bind:
          create_host_path: false
    networks: [internal]
    read_only: true
    tmpfs:
      - /tmp:size=${API_TMP_BYTES:?borne a mesurer}
    cap_drop: [ALL]
    security_opt: ["no-new-privileges:true"]
    mem_limit: ${API_RAM_LIMIT:?borne approuvee requise}
    cpus: ${API_CPU_LIMIT:?borne approuvee requise}
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health').close()"]
      interval: ${HEALTH_INTERVAL:?a valider}
      timeout: ${HEALTH_TIMEOUT:?a valider}
      retries: ${HEALTH_RETRIES:?a valider}
      start_period: ${HEALTH_START_PERIOD:?a valider}
  web:
    build:
      context: frontend
      dockerfile: Dockerfile
      args:
        NODE_IMAGE: ${NODE_IMAGE:?image approuvee requise}
        NGINX_IMAGE: ${NGINX_IMAGE:?image approuvee requise}
    ports:
      - "127.0.0.1:${WEB_PORT:-8080}:8080"
    networks: [internal, edge]
    depends_on:
      api:
        condition: service_healthy
    # Completer read_only, UID, tmpfs, cap_drop, limites et logs
    # selon les chemins Nginx et mesures approuvees.
networks:
  internal:
    internal: true
  edge: {}
```

Le champ `create_host_path: false` évite une création silencieuse de dossier release vide ; confirmer support Compose retenu. Une release ne doit pas devenir modifiable par un autre processus hôte : droits hôte et contrôle d'intégrité restent nécessaires. L'exemple `healthcheck` vérifie le HTTP, pas une release ready ; la recette vérifie `/ready` JSON séparément. Pas de service de données, ni volume Docker persistant d'uploads. Pour web, déterminer répertoires temporaires de corps/réponse, pid et logs puis limiter leurs tailles ; la racine read-only doit être testée sans rendre tout le filesystem writable. Le réseau edge de web peut encore permettre une sortie réseau ; appliquer et prouver la politique egress de la destination, pas seulement déclarer internal. Aucun accès externe du backend n'est requis au runtime. Les limites cgroups et comportement Desktop doivent être constatés, pas supposés à partir du YAML.

### B5 — Nginx : proxy même origine, erreurs, délais

Fragment de configuration, non complet : les marqueurs `@...@` sont à remplacer par des valeurs approuvées avant recette ; Nginx ne les substitue pas automatiquement. Préserver URI, méthodes et contenu. Ne pas transmettre aveuglément un en-tête de confiance fourni par client.

```nginx
server {
    listen 8080;
    root /usr/share/nginx/html;
    server_tokens off;
    client_max_body_size @APPROVED_MULTIPART_BODY@;
    client_body_timeout @APPROVED_BODY_TIMEOUT@;
    proxy_connect_timeout @APPROVED_CONNECT_TIMEOUT@;
    proxy_read_timeout @APPROVED_READ_TIMEOUT@;
    proxy_send_timeout @APPROVED_SEND_TIMEOUT@;
    location = /health { proxy_pass http://api:8000; }
    location = /ready  { proxy_pass http://api:8000; }
    location /api/v1/ {
        proxy_pass http://api:8000;
        proxy_http_version 1.1;
        proxy_intercept_errors off;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    location / { try_files $uri $uri/ /index.html; }
}
```

L'API doit continuer à refuser route/méthode non contractuelle, et aucun `/api/...` inconnu ne doit se transformer en HTML SPA 200 ; compléter le routage de refus et désactiver l'accès public aux docs de développement si nécessaire. Pas de cache de résultats, corps, métriques sensibles ou exemples révoqués. `proxy_intercept_errors off` préserve le JSON métier, y compris 503 ReadyResponse, 413 INPUT_TOO_LARGE de l'API, 500 INTERNAL_ERROR, 200 partial. Une erreur née au proxy peut être HTML/absence de request_id ; le frontend G12 doit la traiter comme indisponibilité de transport, jamais comme résultat. Si normalisation de passerelle possible, suivre ErrorResponse API §7 et §10 (413 INPUT_TOO_LARGE, 504 GATEWAY_TIMEOUT si normalisé) ; pas de code IA inventé ni d'identifiant fictif en production. Un 502 de connexion amont ne devient pas un score. Tester le cas où le proxy termine une requête pendant un calcul : la garde et la purge appartiennent toujours au serveur jusqu'à arrêt réel. Buffering des requêtes et réponses peut écrire sur disque ; `proxy_request_buffering off` n'est pas à lui seul une preuve de streaming borné, et peut transférer la pression au backend. Choisir réglages après mesures et contrôler client_body_temp_path / proxy_temp_path, permissions, taille et purge. Timeout HTTP global reste côté service ; ne pas assimiler keep-alive ou read_timeout à cette deadline. En public TLS au point d'entrée approuvé, chaîne de proxy et forwarded headers de confiance uniquement depuis proxy connu ; pas `forwarded-allow-ips=*` par défaut. Vérifier CSP compatible Blob/canvas et build Vite, nosniff, frame-ancestors, Referrer-Policy et no-store pour API. Ne pas copier aveuglément HSTS sur HTTP local. Examiner que les headers sont présents aussi sur erreurs (Nginx `always` et héritage). Aucune nouvelle route métier.

### B6 — Configuration et recette locale

`.env.example` contient uniquement noms et placeholders non sensibles, jamais tokens, clés ni chemins patients. Exemple : `WEB_PORT=8080`, `RELEASE_DIR=`, `APPROVED_EXAMPLES_DIR=`, `PYTHON_IMAGE=`, `NODE_IMAGE=`, `NGINX_IMAGE=`, `SERVE_LOCK=`. La vraie configuration locale hors Git, avec droits minimaux ; ne pas afficher `docker compose config` contenant des valeurs sensibles dans une capture publique. M3 documente les noms retenus après validation G11. Aucun mot de passe dans VITE_*, ARG, layer, historique ou logs. Démarrage : image approuvée + release versionnée ; contrôle six fichiers et leurs droits avant ouverture ; `/health` puis `/ready` ; test des quatre routes métier et parcours navigateur autorisé ; mesure ressources froid/chaud, purge et arrêt. M2 vérifie même version dans toutes les réponses ; M1 valide contenu public et politique d'admission. G13 fournit déjà les assertions scientifiques et fonctionnelles.

### B7 — Publication conditionnelle et rollback

Geler commit de code, locks, digests des deux images, identifiant de release, six hashes, paramètres de profil approuvés, provenance et autorisations. Ne jamais remplacer un fichier dans une release immuable. Préparer une nouvelle version séparée ; vérifier intégrité, droit, compatibilité, parité, readiness et recette ; bascule seulement après arrêt/drain des requêtes ou mécanisme atomique déjà approuvé. Revenir au couple images+configuration+bundle antérieur **seulement si toujours autorisé et compatible**, sinon couper la diffusion. Une révocation de droit ne peut pas être contournée par rollback. Ne pas maintenir deux grosses images locales sans vérifier le pic 7 Go. Documentation future `docs/deployment.md` : date, machine, commit, versions, preuves autorisées, limites, procédure de mise à jour/arrêt et décision ; aucune capture médicale. Public uniquement après gates §17 et comparaison §18. Pas de changement silencieux de topologie imposé par une plateforme.

## 10. Exemples fictifs et exercices corrigés

Les nombres sont des exercices sur papier, pas des limites de production. Refaire les calculs avant de lire la correction.

| ID | Exercice | Correction raisonnée |
|---|---|---|
| E01 | Deux conteneurs de même image : deux VM ? | Non, processus isolés partageant le noyau Linux ; leur RAM applicative peut être distincte. |
| E02 | Un développeur modifie une route après la couche lock : quelles couches reconstruire ? | La copie du code et les couches qui en dépendent ; la couche lock inchangée peut être réutilisée. |
| E03 | Un poids de 400 Mo copié puis supprimé dans RUN suivant : a-t-on économisé 400 Mo ? | Non, la couche précédente contient toujours les octets ; exclure dès le contexte et monter RO. |
| E04 | Le Dockerfile API est sous backend/, où trouver src ? | Dans le contexte racine ; `COPY` est relatif au contexte, pas au dossier du Dockerfile. |
| E05 | Pourquoi deux .dockerignore ? | Chaque contexte est indépendant ; racine ne filtre pas le contexte frontend. |
| E06 | Web appelle localhost:8000 depuis Nginx : pourquoi échoue ? | localhost est web ; utiliser `api:8000` sur le réseau interne. |
| E07 | EXPOSE 8000 autorise-t-il Internet ? | Non ; `ports` publie sur l'hôte. Garder API non publié. |
| E08 | Montage RO mais hôte remplace un fichier : sûr ? | Non ; immutabilité, permissions hôte et vérification d'identité nécessaires. |
| E09 | Health 200, Ready 503 : arrêter systématiquement web ? | Non ; afficher not_ready, refuser predict ; inspecter artefacts/droits. |
| E10 | 3 workers chargent chacun 300 Mio de mémoire modèle : total simplifié ? | 900 Mio avant autres allocations ; garder un worker initial. |
| E11 | CAM et masque pour 800×600 : taille binaire et Base64 ? | N=480000 ; 1 920 000 + 480 000 = 2 400 000 octets binaires ; 2 560 000 + 640 000 = 3 200 000 Base64, hors PNG/JSON. |
| E12 | PNG de 1001 octets : longueur Base64 ? | ceil(1001/3)=334, ×4=1336 caractères ASCII ; padding compris. |
| E13 | 6,2 Go Docker + build 1,1 Go : admissible ? | 7,3 Go >7 Go ; interrompre le projet de build et prévoir nettoyage ciblé ou optimisation autorisée. |
| E14 | Limite fichier 10 Mo et corps 10 Mo, fichier exactement limite : accepté ? | Pas forcément : multipart ajoute des octets ; choisir plafonds cohérents après mesures. Ces chiffres sont fictifs. |
| E15 | Proxy 504 HTML : convertir en CAM_FAILED ? | Non, défaut transport ; afficher indisponibilité, ne pas conserver une prédiction de cette requête. |
| E16 | CAM_FAILED isolé, 200 partiel : proxy doit-il remplacer JSON ? | Non, préserver statut et corps. CONTEXT_MISMATCH reste 500 INTERNAL_ERROR entier. |
| E17 | 2000 requêtes × 4 s, 1 vCPU/2 Gio : consommation simplifiée ? | 8000 vCPU-s et 16000 Gio-s ; ne pas en déduire une facture nulle. |
| E18 | HF CPU gratuit signifie création d'un Docker Space gratuite ? | Non, l'accès au compute Space nécessite un plan payant selon documentation actuelle. |
| E19 | CORS interdit une origine : empêche curl d'envoyer une image ? | Non, CORS régit le navigateur ; l'allowlist serveur demeure indispensable. |
| E20 | Ancienne release révoquée, nouvelle défaillante : rollback ? | Non vers une release révoquée ; retirer le service et revenir à un périmètre autorisé. |
| E21 | Deux projets utilisent la même base Docker : supprimer par `system prune -a` ? | Non, nettoyer uniquement ressources identifiées du projet ; vérifier dépendances et espace réellement récupérable. |
| E22 | Test UI avec fixture réussi, vraie release sans évaluation : complete_mvp ? | Non, fixture ≠ release ; appliquer IA §12.1.1 et gates scientifiques. |

## 11. Questions de maîtrise et repères de correction

Auto-évaluation orale : expliquer sans réciter, dessiner le flux et citer une preuve future. Une réponse approximative sur un gate critique entraîne reprise de la notion, sans seuil arbitraire de note.

| Question | Repère de correction |
|---|---|
| Q01 Qu'isole le conteneur et que partage-t-il ? | Processus, filesystem/réseau selon config ; noyau Linux commun. |
| Q02 Quel est le rôle de Desktop vs Engine ? | Desktop fournit environnement Linux et outils ; daemon gère images/conteneurs. |
| Q03 Différence tag et digest ? | Nom mutable vs identité de contenu ; provenance distincte. |
| Q04 CMD et ENTRYPOINT ? | Valeurs par défaut vs exécutable ; forme exec et signaux. |
| Q05 Pourquoi multi-stage ? | Ne transférer que résultat compilé, exclure outils build. |
| Q06 Pourquoi pas COPY . . ? | Éviter données/secrets et duplication du moteur, réduire contexte. |
| Q07 Pourquoi lock Linux CPU ? | Résolution ABI/plateforme et dépendances reproductibles. |
| Q08 Pourquoi Node n'est-il pas nécessaire au runtime web ? | Vite génère statique servi par Nginx. |
| Q09 Pourquoi deux réseaux proposés ? | Interconnexion interne, entrée web ; egress à contrôler. |
| Q10 Différence port publié / interne ? | Accès hôte vs communication service-service. |
| Q11 Comment savoir si le vrai modèle est disponible ? | ReadyResponse + contrôles release et droits, pas health seul. |
| Q12 Un worker implique-t-il un forward à la fois ? | Non, garde commune et admission bornée. |
| Q13 Pourquoi ne pas monter artifacts entier ? | Runs/checkpoints non autorisés, risque fuite et confusion versions. |
| Q14 Pourquoi un tmpfs n'est-il pas gratuit ? | RAM et pic mémoire, besoin de limites et purge. |
| Q15 Comment borner réponse et upload ? | Limites distinctes profil/transport, calculs avant allocation et contrôle final. |
| Q16 Pourquoi `proxy_read_timeout` ne suffit-il pas ? | Intervalle entre lectures, deadline globale au backend. |
| Q17 Que faire d'une réponse HTML de proxy ? | Erreur de transport, pas de parse de prédiction. |
| Q18 Quels headers protègent l'application ? | HTTPS public, CSP adaptée, nosniff, no-store, confiance proxy stricte. |
| Q19 Où sont les preuves scientifiques ? | Évaluateur habilité et agrégats autorisés, pas logs Docker. |
| Q20 Que signifie zéro DH ? | Aucun coût réel/engagement non approuvé, y compris stockage et réseau. |
| Q21 Quel est le danger de la facturation au-delà des quotas ? | Franchise non plafond, coûts auxiliaires et autres projets. |
| Q22 Comment nettoyer sans toucher les autres projets ? | Projet Compose explicite, IDs vérifiés et suppression ciblée non forcée. |
| Q23 Quel est le repli si Internet indisponible ? | Docker local reproductible avec bundle déjà autorisé ; pas acquisition implicite. |
| Q24 Quelle différence entre Go local et Go public ? | Public exige en plus droits de diffusion, TLS, capacité, coût et politique d'accès. |

## 12. Commandes futures Windows / Docker (non exécutées)

Étape 10 : lire la page Windows §19, vérifier version supportée et virtualisation matérielle, droits, WSL2, licence et espace. Si WSL2 absent, procédure officielle Microsoft/Docker à suivre uniquement après accord ; ne pas lancer aujourd'hui `wsl --install` ni téléchargement d'installateur. Utiliser Docker Desktop en mode conteneurs Linux si licence et machine compatibles. Ne pas changer paramètres WSL globaux ou supprimer distribution partagée. Si licence ou matériel incompatible, examiner infrastructure académique ou environnement Linux autorisé sans modifier l'architecture. La validation de G14 n'autorise pas l'installation.

Toutes les commandes suivantes sont futures, depuis CMD Windows, dans la racine Git du projet (`cd /d C:\chemin\PneumoVision-AI` à adapter). Ne pas coller de chemins privés dans captures. `-p pneumovision-ai` est un nom de projet proposé, à vérifier unique sur la machine ; le conserver dans toutes les commandes du projet. La vraie configuration non sensible et les locks doivent être approuvés avant build.

| Commande future | Entrée / résultat attendu | En cas d'erreur |
|---|---|---|
| `wsl --status` ; `wsl -l -v` | hôte, état WSL, distributions existantes | ne pas désinscrire les distributions ; vérifier prérequis |
| `docker version` ; `docker info` ; `docker compose version` | client/daemon, Linux, plugin Compose | vérifier Desktop démarré et contexte, pas de reset usine |
| `docker context show` ; `docker context ls` | contexte cible local | ne pas agir sur serveur distant par erreur |
| `docker system df -v` | inventaire global en lecture seule, couches partagées | attribuer ressources au projet, ne pas supprimer globalement |
| `docker compose -p pneumovision-ai config --quiet` | YAML et substitutions approuvées | résoudre variables manquantes, ne pas exposer config privée |
| `docker compose -p pneumovision-ai build api web` | deux contextes/locks, images CPU | arrêt si budget ou droits menacés, vérifier COPY et réseau build |
| `docker compose -p pneumovision-ai up -d --no-build` | images déjà construites, montages exacts | vérifier ports/permissions/readiness |
| `docker compose -p pneumovision-ai ps` | état services, port web, santé | inspecter service concerné |
| `docker compose -p pneumovision-ai logs --tail 100 api web` | logs déjà nettoyés | ne jamais publier corps ou données privées |
| `docker compose -p pneumovision-ai exec web nginx -t` | config runtime, test syntaxique futur | vérifier marqueurs et permissions |
| `curl.exe -i http://127.0.0.1:8080/health` | HTTP et HealthResponse attendus | connexion refusée → web/API, 5xx → logs nettoyés |
| `curl.exe -i http://127.0.0.1:8080/ready` | 200 ready ou 503 not_ready typé | vérifier release, ne pas forcer ready |
| `curl.exe -i http://127.0.0.1:8080/api/v1/model-info` | version et métadonnées publiques | vérifier cohérence / droits |
| `curl.exe -i http://127.0.0.1:8080/api/v1/metrics` | mesures autorisées ou statut d'absence | pas de métrique inventée |
| `curl.exe -i http://127.0.0.1:8080/api/v1/examples` | exemples autorisés seulement | contrôler volume de sortie, utiliser fichier de preuve non sensible |
| `curl.exe -i -F "file=@C:\chemin\example.png;type=image/png" http://127.0.0.1:8080/api/v1/predict` | futur exemple autorisé + autres champs selon API §3.6 | contrôler nom champ, MIME, readiness ; ne pas utiliser un fichier patient |
| `docker stats --no-stream` | CPU/RAM instantanés (global lecture seule) | répéter selon protocole, ne pas prendre un point pour un pic |
| `docker compose -p pneumovision-ai stop` ; `docker compose -p pneumovision-ai start` | arrêt/drain puis relance | vérifier purge, logs et readiness |
| `docker compose -p pneumovision-ai down` | retrait conteneurs/réseaux de ce projet uniquement | vérifier nom projet ; pas `-v`, pas `--rmi all` par défaut |

Les réponses volumineuses ne doivent pas être déversées dans un journal persistant ; utiliser la suite de tests autorisée qui valide puis détruit les buffers. La commande predict est un fragment à compléter d'après le schéma multipart exact, et non une recette attestée. Pas de mode `--reload` ni de bind mount de code privé en profil de livraison. Aucun lancement Colab/Kaggle utile à ce guide.

## 13. Tests unitaires et intégration — assertions et preuves futures

Réutiliser les oracles G13 et API (DC01–32, MC01–38 + AV-API-01, API-T01–50), G10 X01–44, G11-T01–40, G12-T01–48, G13-T01–32. G14 ajoute uniquement le contexte conteneur/proxy/exploitation. Un identifiant n'implique pas un script nouveau ; chaque preuve doit indiquer commit, versions, machine, profil, résultat réel, date et propriétaire. Toutes les lignes ci-dessous sont `not_run`. P0 local, C public conditionnel, P1 extension si activée.

| ID | Priorité | Assertion transversale | Réutilisation / preuve future |
|---|---|---|---|
| G14-T01 | P0 | Deux contextes et Dockerfiles exacts, ignore effectifs, aucun COPY global | S05-05, G13-T01 ; revue contextes M3 |
| G14-T02 | P0 | Image API sans dataset/runs/test réservé/secret ; layers inspectées | G13-T02/23 ; inventaire non sensible M1/M3 |
| G14-T03 | P0 | Build web ne contient que runtime statique et config ; pas node_modules dev ni patient | G13-T19 ; inspection dist/layers M3 |
| G14-T04 | P0 | Locks Linux CPU/npm et bases digest vérifiés ; reconstruire mêmes interfaces | G13-T23/24 ; manifests versions M2/M3 |
| G14-T05 | P0 | Exactement six artefacts autorisés dans /release, mount RO et droits hôte | MC17–22, G13-T03/04 ; listing/hash autorisé M2 |
| G14-T06 | P0 | Release manquante/tampered/non autorisée ne devient pas ready, pas de mock | MC35–37, API-T40–44 ; refus réel M2/M3 |
| G14-T07 | P0 | Runtime API/web non-root, aucun socket Docker, permissions minimales | G13-T27 ; inspect UID/caps/mounts M3 |
| G14-T08 | P0 | Seul web publié en loopback local ; API DNS interne ; egress contrôlé | G13-T27 ; test réseau et inspection M3 |
| G14-T09 | P0 | Health/ready distincts et dépendance startup ; redémarrage réévalue droits | G11-T01–04 ; réponses et transitions M3 |
| G14-T10 | P0 | Un worker initial, modèle chargé une fois, pas de réseau implicite | G10 X01–44, G13-T25 ; logs nettoyés et mémoire M2 |
| G14-T11 | P0 | GET /health et /ready à travers Nginx, statut JSON exact | API-T02–06 ; traces HTTP nettoyées M3 |
| G14-T12 | P0 | GET model-info, metrics, examples respectent même version et droits | API-T07–13, G13-T20/21 ; comparaison bundle M2/M3 |
| G14-T13 | P0 | POST multipart, PNG/JPEG autorisés, vraie recette et Viewer aligné | API-T14–34, G13-T28 ; navigateur réel M3/M2 |
| G14-T14 | P0 | Délai/annulation/erreurs proxy et corps HTML, pas de faux résultat | API-T35/49, G13-T22 ; 413/502/504 réels futurs M3 |
| G14-T15 | P0 | 200 partial isolé préservé, 500 entier context mismatch | G13-T22, API §7 ; oracle contractuel M2/M3 |
| G14-T16 | P0 | Requête hors limites multipart/decoded bytes ; pas de contournement | API-T18/19, G13-T25 ; frontières et cleanup M3 |
| G14-T17 | P0 | Réponse maximale et dépassement selon API §6 ; aucune CAM tronquée | API-T34/38/48 ; tailles JSON réelles M3 |
| G14-T18 | P0 | Tous forwards gardés en concurrence, timeout et arrêt réel | G13-T15–18/25 ; barrières + preuve cleanup M2/M3 |
| G14-T19 | P0 | Purge temporaires proxy/API après succès/rejet/crash ; pas de persistance | MC29, G13-T26 ; état avant/après M3 |
| G14-T20 | P0 | RAM/CPU, latence froide/chaude, disque et cache mesurés ; enveloppe 7 Go/100 Go | G13-T25 ; protocole réel M1/M2/M3 |
| G14-T21 | P0 | Démarrage sans acquisition externe, arrêt et relance depuis images/bundle | G13-T28 ; recette locale reproductible M3 |
| G14-T22 | P0 | Nouvelle version et rollback autorisé, aucune réponse mélange versions | MC37, API-T39 ; procédure et preuves M2/M3 |
| G14-T23 | P0 | Nettoyage ciblé n'affecte aucun autre projet | inspection labels/IDs avant-après M3 |
| G14-T24 | P0 | Route inconnue API non convertie en SPA 200 ; headers cohérents | API §7, G13-T22/27 ; test proxy M3 |
| G14-T25 | C | HTTPS réel, origine, CSP, no-store et confiance proxy, accès direct API refusé | API-T50, G13-T32 ; contrôle destination M3 |
| G14-T26 | C | Mode public exemples seuls : octets allowlist, upload hors liste refusé 403 | API §3.5/8, G13-T27/32 ; test synthétique M1/M3 |
| G14-T27 | C | Coût 0 DH, quotas, capacité, froid/chaud, destination et droit approuvés | AC14, G13-T32 ; justificatifs fournisseur/mesures tous |
| G14-T28 | C | Retrait d'autorisation suspend diffusion sans rollback illégitime | MC37, G13-T20 ; procédure révocation tous |
| G14-T29 | P1 | DICOM web local seulement si profil/codecs validés ; refus public | MC32/33, API-T19 ; fixture autorisée M1/M2 |
| G14-T30 | C | Hébergement ne modifie pas les six endpoints ni exposition interne ; no-go si adaptation non approuvée | A02-04, S05-05, API-T01 ; revue topologie tous |

### 13.1 Recette des six opérations

Lancer la suite G13 d'abord en local autorisé puis à travers le proxy : ne pas confondre le TestClient in-process avec un réseau réel. Pour chaque route, consigner code, Content-Type, schéma, version, données autorisées, taille et comportement erreur. Vérifier le navigateur réel avec le PNG canonique, CAM et masque, mêmes transformations visuelles, annulées si versions changent. Ne pas recalculer Grad-CAM au proxy ou au navigateur. L'évaluateur garde les tests scientifiques isolés, aucune inférence sur test réservé dans CI ou recette web. Pour le public, répéter avec uniquement exemples synthétiques/non-patient autorisés. Aucun test n'est déclaré réussi dans ce guide.

## 14. Erreurs, causes et correctifs

| Symptôme futur | Cause possible | Correction minimale / preuve |
|---|---|---|
| Docker daemon inaccessible | Desktop non démarré ou mauvais contexte | vérifier état et contexte, ne pas reset usine |
| WSL erreur de démarrage | virtualisation, version, ressources hôte | vérifier prérequis officiels, préserver autres distributions |
| COPY introuvable | mauvais contexte ou exclusion légitime | vérifier chemin racine/lock et liste approuvée, pas désactiver ignore |
| Pip wheel indisponible | architecture/ABI/pair CPU incompatible | revenir aux replis validés après preuve, verrouiller |
| npm ci échoue | lock incohérent | revue de lock, pas résolution silencieuse |
| API module import error | package incomplet | revoir packaging/runtime imports, pas copier data/training par facilité |
| OOM killed | RAM ou concurrence/worker excessive | mesurer pic, borner, réduire duplication, pas promettre capacité |
| Permission denied | non-root et montage/paths | ajuster UID/GID et permissions minimales, pas chmod 777 |
| Port already allocated | autre projet utilise port | choisir port local approuvé libre, ne pas arrêter autre projet |
| 502 | API absent, DNS, connexion, recréation | vérifier service et DNS, préserver erreur transport |
| 503 ready | release indisponible/non vérifiée | corriger cause selon G10, jamais court-circuiter gate |
| 413 | limite proxy/corps/fichier/dimensions | distinguer profil, tester borne ; pas augmenter sans mesure |
| 504 | délai proxy | comparer temps CPU/réseau, état réel travail et purge ; pas retry automatique |
| HTML sur API | erreur proxy ou fallback SPA incorrect | distinguer transport, corriger location et tests |
| Disque plein | cache/layers/WSL/temporaires | stop ciblé, inventaire puis nettoyage identifié |
| Interface sans CAM | partiel valide ou défaut XAI systématique | lire statut/reason ; ne pas promouvoir capacité non démontrée |
| Certificat ou CORS invalide | origine/TLS/config incorrecte | corriger point d'entrée et liste exacte, jamais désactiver vérification TLS |
| Coût non nul annoncé | quota, facturation ou service annexe | ne pas déployer ; arrêter périmètre public et repli local |

## 15. Optimisation stockage, RAM, CPU et GPU

Respecter la répartition validée : Bronze/archives 65 Go ; métadonnées 3 ; cache 7 ; artefacts 7 ; Python 8 ; Docker 7 ; réserve 3. Mesurer séparément usage réel et pic temporaire, notamment VHDX/WSL, build cache, couches uniques et partagées, logs, temporaires proxy et runtime, npm et dépendances ; affecter chaque octet une fois. Alertes globales 80/90/100 Go : revue préventive, suspendre acquisitions/builds risqués et ne pas dépasser enveloppe sans accord motivé. Aucun déplacement de poste implicite. Docker Desktop peut conserver un disque virtuel plus gros que les objets visibles ; ne pas compacter/supprimer WSL globalement. Garder CPU-only, pas CUDA/cuDNN ni dépendances research dans serve ; pas de quantification scientifique, pruning réseau ou changement preprocessing pour gagner de la place sans avenant. Un seul worker, contrôler threads torch/BLAS après mesure, garder garde de forwards et limiter graphe XAI et buffers conformément au moteur. Multi-stage et caches bornés ; base minimale compatible, locks, éviter duplication poids et caches pip. Pas de promesse de latence.

### Nettoyage sans affecter les autres projets

Avant toute suppression future, arrêter uniquement le projet, identifier conteneurs et images via `docker compose -p pneumovision-ai ps -a`, `docker compose -p pneumovision-ai images`, puis inspecter les labels de projet et les références de chaque ID. `docker compose ... down` sans `-v` retire uniquement les ressources de ce projet gérées par Compose ; vérifier réseaux externes et fichiers hôte laissés intacts. Retirer individuellement une image devenue inutile avec `docker image rm ID` seulement après vérification de ses tags, conteneurs et rollback, sans `-f`. Cache partagé : ne pas purger si propriété exclusive non démontrée ; accepter un nettoyage manuel limité ou différer rebuild. Ne jamais conseiller ici `docker system prune -a --volumes`, `docker builder prune` global, `docker volume prune`, reset Docker Desktop, suppression VHDX ou `wsl --unregister`. Mesurer à nouveau l'espace, consigner impact et ne pas toucher aux originaux/poids autorisés. Les logs et temporaires du service sont gérés par politiques dédiées, pas par nettoyage global.

## 16. Sécurité, droits, biais et limites scientifiques

Le conteneur réduit l'exposition sans remplacer G13. Ne publier que code et métadonnées autorisés, jamais un examen réel de patient, y compris désidentifié. M1 vérifie pixels, annotations, DUA, redistribution, traitement dans le cloud ; M2 vérifie droits des poids dérivés et des agrégats, preuve d'approbation de release et intégrité ; M3 vérifie hébergeur, stockage, logs, egress, certificats et accès. Le montage RO du bundle/exemples autorisés ne rend pas leur contenu publiable par défaut. Vérifier si registre public, image, cache de build, révision précédente, journal d'erreur, sauvegarde ou CDN divulgue un fichier. Ne pas transmettre de secret dans URL, build ARG, VITE_* ou logs. Séparer les comptes scientifiques (train/val/test) du runtime et du CI ; aucun accès réseau aux manifestes privés. Un contrôle hash protège l'intégrité, pas la licence ; `weights_only=True` ne suffit pas contre tout risque de ressources ou origine non fiable.

Public : retenir comme profil de prudence `approved_examples_only` (API §8), vérification serveur des octets, rejet 403 hors allowlist, pas seulement UI désactivée. DICOM P1 local conditionnel, pas de patient public. HTTPS et même origine, headers CSP vérifiés avec Blob/canvas, pas wildcard CORS/credentials, quotas/limites et contrôle abus mesurés. Pas de secrets en frontend. Logs minimisés, rotation bornée approuvée, pas de request body, URI sensible ou stack ; accès restreint et purge. Temporaire dédié, pas de persistance d'uploads, cleanup jusqu'à fin réelle du travail même si client parti ; vérifier orphelins au redémarrage sans effacer autres projets. Proxy et plateforme peuvent garder leurs propres traces : vérifier politique, sinon No-Go. `CanonicalDisplay` est visuel 8 bits, CAM float32 et masque booléen, aucun diagnostic ni segmentation validée. Pas de score inventé, pas de test externe optimisé, pas de généralisation revendiquée sans preuve indépendante. Le niveau de promotion dépend de IA §12.1.1, jamais d'une URL publique ni d'un conteneur healthy.

## 17. Livrables et critères d'acceptation

### 17.1 Documentaire maintenant

20 rubriques, chemins conformes, fragments expliqués, calculs et exercices, ressources officielles, comparaison datée et réserves, matrice future et annexe. Aucun changement de décision, contrat ou fonctionnalité. C01 ouvert ; validation explicite G14 et bilan conjoint avant G15. Les fichiers applicatifs et docs/deployment.md seront produits plus tard, pas ici.

### 17.2 Gates opérationnels futurs (tous non démontrés)

| Gate | Preuve attendue | Pilote / décision |
|---|---|---|
| L1 Contextes et locks | deux builds reproductibles, aucun secret/data, versions/digests et licence | M3/M2/M1 ; échec bloque |
| L2 Bundle | six artefacts exacts et approuvés, montage RO, vraie readiness, niveau conforme | M2/M1/M3 ; échec bloque |
| L3 Fonctionnel | six routes via proxy, G13 et navigateur réel, erreurs et alignement | M3/M2 ; échec P0 bloque |
| L4 Ressources | pics et stockage dans enveloppes, limites et délais approuvés, stabilité | tous ; pas de seuil inventé |
| L5 Sécurité | non-root, réseau, logs, purge, concurrence, aucune fuite ni mock | M3/M1/M2 ; échec critique bloque |
| L6 Reproductibilité | démarrage/arrêt/reprise/rollback documentés, nettoyage ciblé | M3 ; AC10 local |
| P1 Publication | droit de destination et diffusion, autorisations, 0 DH, capacité, TLS, anti-abus, no-patient et mode d'admission éprouvé | tous ; AC14 conditionnel |
| P2 Release scientifique | preuve réelle du plan et niveau selon IA/G08, résultats autorisés, attestation évaluateur | M2/M1/évaluateur ; pas de promotion par fixture |

Go local seulement après preuve des gates applicables L1–L6 et scientifique selon niveau, et recette G13/G14 ; documentation finale et audit restent requis. Go public exige en plus P1, revalidation de droits, coûts et topologie. Une publication refusée ne signifie pas échec du prototype local. En cas de défaut critique (fuite, mauvais contexte, artefact non fiable, P0 indisponible, absence de garde, dépassement non maîtrisé), arrêter périmètre et documenter No-Go. Les options P1 non disponibles restent explicitement désactivées. Enregistrer date, commit, profil, plan, release, preuves non sensibles, écart, propriétaire et accord des trois membres ; validation documentaire de la porteuse ≠ preuves opérationnelles. M1 contrôle les sources et droits ; M2 l'intégrité, parité et promotion ; M3 la configuration et tests d'exploitation ; tous revoient les frontières. L'évaluateur habilité atteste les résultats réservés.

## 18. Replis A/B/C, priorités et comparaison des hébergeurs

Les plans A/B/C sont scientifiques, pas des offres cloud. A = multisource E1–E5, test interne et externe ; B = mono-source E1–E3 + E5 indépendant et test interne, E4 différée ; C = repli mono-source approuvé, E1–E3 et test interne, E4/E5 différées. Se reporter à IA §12.1.1 pour la totalité des gates : limited_demo exige déjà une expérience IA admissible et sélection sur validation, mesures communicables et conditions communes ; complete_mvp exige le plan réel complet, sans substituer un mock, fixture ou test différé à une obligation. Docker local requis quel que soit le plan. Si la mise en ligne échoue, ne pas changer le plan scientifique pour la sauver. P0 : deux services locaux, CPU, PNG/JPEG, vrai modèle, XAI et recette. P1 : DICOM web local, autres extensions approuvées ; public conditionnel. P2 : orchestration avancée, GPU dédié, services payants et autres fonctionnalités hors MVP.

### 18.1 Comparaison documentaire au 28/11/2026

Les conditions ci-dessous proviennent des documents officiels référencés §19, pas de comptes testés. Aucun compte créé, aucun devis ni mesure. Les offres peuvent changer : recontrôler à l'étape 10 et juste avant publication, avec le compte et la région effectivement autorisés.

| Candidat | Gratuité et capacité publiées | Docker, stockage, réseau et disponibilité | Décision provisoire |
|---|---|---|---|
| Render Free | 0 USD/mois pour l'instance free ; 0,1 CPU, 512 MB RAM ; 750 heures mensuelles par workspace | Web service Docker possible, filesystem éphémère sans disque persistant gratuit ; veille après 15 min sans trafic, reprise environ 1 min ; TLS géré. Quotas distincts build et bande passante ; dépassements peuvent facturer si moyen de paiement enregistré. Free web services ne reçoivent pas trafic réseau privé. | Ressources très contraintes pour PyTorch + XAI, pas de Go sans mesures ; deux services selon topologie locale non transposables automatiquement. Vérifier absence de paiement et suspensions ; aucun achat. |
| Hugging Face Docker Spaces | CPU Basic 2 vCPU, 16 GB RAM, 50 GB disque non persistant ; matériel sans coût horaire, mais création d'un nouveau Space de calcul Docker/Gradio exige un plan payant d'après documentation officielle | SDK Docker, port applicatif configuré, URL de plateforme HTTPS ; veille après inactivité sur matériel gratuit ; persistance et visibilité à vérifier, pas de Compose multi-service natif supposé. | Non retenu pour création d'un nouveau Docker Space à 0 DH. Un Space déjà autorisé par institution n'est pas présumé disponible ; preuve et droits nécessaires. Static Space seul ne fournit pas le moteur. |
| Google Cloud Run | Franchise request-based aux tarifs de référence us-central1 : 180000 vCPU-s, 360000 Gio-s, 2 millions requêtes/mois agrégées par compte de facturation ; ressources configurables, pas une instance gratuite garantie. Exemple 1 vCPU/2 Gio issu de 04, candidat à mesurer, non fixé. | Conteneurs compatibles runtime contract, port ingress `$PORT` et TLS géré, filesystem écrivable en mémoire/éphémère, scale-to-zero et cold starts. Registre/build, logs, egress, ressources auxiliaires peuvent être facturés séparément ; limites de requête/réponse et délais de la passerelle à vérifier sur profil réel. | Possible seulement avec compte et mécanisme de coût nul démontrés, pas d'inscription ni facturation activée ici. Les budgets/alertes ne sont pas des garanties ; la doc décrit aussi des spend caps Cloud Run, vérifier disponibilité, portée et dépassement possible, coûts hors Run. Le contrat Compose local ne se déploie pas tel quel. |
| Infrastructure académique | Aucun quota/coût, RAM/CPU, stockage ou disponibilité vérifié ; demander une réponse écrite de l'établissement | Docker/Compose, HTTPS, port, accès externe, politique données, stockage/backup et disponibilité à confirmer par administrateur ; pas de présomption de VM. | Candidat potentiellement adapté si mise à disposition gratuite, droits et mesures établis. Pas de publication ni réservation supposée. |
| Docker local | Aucun service cloud acheté ; licence Desktop éducative selon conditions, coût matériel existant non évalué | Deux services Compose, stockage hôte 7 Go Docker dans 100 Go ; disponibilité machine ; HTTP loopback local et aucun accès public | Secours obligatoire ; à tester dans tous les plans, indépendamment du cloud. |

### 18.2 Contrôle des conditions avant choix

Pour Render et HF, vérifier plan effectivement accessible, capacité de build/image et RAM au pic XAI, quotas exacts de transfert, taille de corps/réponse, délais, accès sortant, stockage de bundle, logs et politique d'usage. Pour Cloud Run vérifier aussi région, type de facturation, nombre minimal/maximal d'instances, concurrence, probes (la documentation de facturation exige instance-based pour les probes concernées), compte de facturation, coûts Artifact Registry/Cloud Build, logs/egress, limites HTTP selon protocole et facturation partagée. La possibilité de plafonner des dépenses Cloud Run ne couvre pas nécessairement tous les coûts ni un dépassement déjà encouru. Aucune solution ne doit être activée si la preuve 0 DH est insuffisante. Les chiffres de franchise ne sont pas des objectifs de consommation. Pour l'académique demander CPU/RAM/disque réservés, coût total, durée d'accès, permissions, ports/TLS, journaux et politique de données, maintenance et arrêt d'urgence. Aucun document institutionnel fourni ne prouve ces éléments.

La topologie locale web+api reste intacte. Une plateforme imposant un unique point d'entrée ou un montage différent nécessite une proposition motivée et accord préalable (préservation des interfaces, proxy, confidentialité et droits), pas de Dockerfile supplémentaire obligatoire ni migration silencieuse. Ne pas inclure les poids dans un registre public pour contourner un montage. Si destination ne peut recevoir que des images qui embarquent les poids, ne pas publier sans approbation de destination et de redistribution distinctes. Repli local immédiat si aucune offre admissible ; pas de nouvel abonnement, carte bancaire, cloud ou tunnel public improvisé. M3 fait la fiche de capacité et coût, M1/M2 attestent les droits, tous valident Go/No-Go. Aucun classement ferme sans mesures.

## 19. Ressources officielles vérifiées

Recherche du 28 novembre 2026. Lire les passages indiqués en réalisation ; pages officielles consultées ou retrouvées via recherche ciblée. Les ressources sont des références d'étude, non des preuves d'installation. Les liens de docs peuvent suivre des redirections ; recontrôler versions, dates et conditions.

| Priorité | Référence directe | Passage / objectif |
|---|---|---|
| E | [Docker Desktop Windows](https://docs.docker.com/desktop/setup/install/windows-install/) | prérequis WSL2, procédure et compatibilité |
| E | [Docker Desktop license](https://docs.docker.com/subscription-billing/desktop-license/) | catégories d'usage gratuit, conditions de licence |
| E | [Dockerfile reference](https://docs.docker.com/reference/dockerfile/) | FROM, COPY, RUN, WORKDIR, USER, CMD, ENTRYPOINT, HEALTHCHECK |
| E | [Build context](https://docs.docker.com/build/concepts/context/) | contexte local, .dockerignore |
| E | [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/) | stages et COPY --from |
| E | [Compose services](https://docs.docker.com/reference/compose-file/services/) | build, mounts, limites, healthcheck, ports |
| E | [Compose networking](https://docs.docker.com/compose/how-tos/networking/) | DNS, réseau interne, port publié |
| E | [Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/) | depends_on, service_healthy |
| E | [Docker Compose CLI](https://docs.docker.com/reference/cli/docker/compose/) | projet, commandes et options |
| E | [Docker pruning](https://docs.docker.com/engine/manage-resources/pruning/) | comprendre portée globale et pourquoi l'éviter |
| E | [FastAPI in containers](https://fastapi.tiangolo.com/deployment/docker/) | base image, exec CMD, workers et mémoire |
| E | [Uvicorn Settings](https://uvicorn.dev/settings/) | workers, proxy headers, resource limits et timeouts |
| E | [Nginx proxy module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) | proxy_pass, buffering, intercept_errors, délais |
| E | [Nginx core module](https://nginx.org/en/docs/http/ngx_http_core_module.html) | client_max_body_size, temp, location, error_page |
| C | [Render Free](https://render.com/docs/free) | veille, quotas, filesystem, TLS, réseau, facturation |
| C | [Render Compute Plans](https://render.com/docs/compute-plans) | CPU/RAM free |
| C | [Render Pricing](https://render.com/pricing) | plan free et coût |
| C | [Render Web Services](https://render.com/docs/web-services) | runtime et port |
| C | [HF Spaces overview](https://huggingface.co/docs/hub/spaces-overview) | capacité, visibilité, veille et accès |
| C | [HF hardware](https://huggingface.co/docs/hub/spaces-gpus) | CPU Basic et condition de plan payant |
| C | [HF Docker Spaces](https://huggingface.co/docs/hub/spaces-sdks-docker) | SDK Docker, port, stockage et secrets |
| C | [Cloud Run pricing](https://cloud.google.com/run/pricing) | franchise selon facturation, région et coûts annexes |
| C | [Cloud Run container runtime contract](https://docs.cloud.google.com/run/docs/container-contract) | conteneurs, port, filesystem et TLS |
| C | [Cloud Run quotas](https://docs.cloud.google.com/run/quotas) | limites à vérifier pour la région et le protocole |
| C | [Cloud Run billing settings](https://docs.cloud.google.com/run/docs/configuring/billing-settings) | facturation/probes, spend caps et effets |
| C | [Google Cloud Free Program](https://docs.cloud.google.com/free/docs/free-cloud-features) | franchise, compte et conditions |

L'ancienne URL www.uvicorn.org/settings/ a échoué ; uvicorn.dev/settings/ est vérifiée. L'ouverture directe du lien Docker bind mounts a échoué ; le montage RO est référencé via Compose services et les conventions 05 ; recontrôler le chapitre dédié à l'étape 7. Aucun hébergeur académique précis n'a été nommé ni vérifié. G10–G13 restent sources pour PyTorch, sécurité, validation HTTP et Viewer ; pas de duplication de leurs cours.

## 20. Prompt exact de la future séance d'apprentissage et réalisation

> Nous sommes en réalisation autorisée après étape 11 et reconfirmation J1, G14 bloc B1. Consulte DECISIONS, STATUS, G14, 05 V1.1, Data V1.1, IA/API V1.2 et G10–G13 validés. Vérifie l'état réel des autorisations, locks, machine Windows, licence Docker, espace disponible, autres projets et bundle. Explique la notion du bloc, fais un calcul et un exercice, attends ma réponse. Ensuite accompagne-moi par petits fragments du code/config dans les chemins exacts, commandes CMD et interprétation des sorties réelles. Ne propose aucun téléchargement ni changement d'environnement non autorisé. Préserve le moteur partagé, deux contextes, six routes/artefacts, 0 DH/100 Go dont 7 Go Docker, CPU et worker initial unique. N'affirme aucun test réussi avant ma preuve. Pas de public sans droits, coût et capacité démontrés. Nettoyage ciblé uniquement. À la fin, bilan fichiers, décisions, tests réels/non réalisés, preuves nettoyées, blocages et prochaine action. Attends ma validation avant le bloc suivant.

## Annexe A — Bilan de clôture documentaire du bloc Full Stack Engineering et déploiement

**Statut : validé explicitement et conjointement avec G14 par la porteuse ; bloc Full Stack clôturé sur le plan documentaire.**

| Livrable | Version | État courant | Frontière |
|---|---|---|---|
| api_contract.md | V1.2 finale | validé S6.13 | IA → API → UI |
| G11_fastapi_backend_inference.md | V1.0 finale | validé S6.14 | FastAPI, intégration moteur |
| G12_react_typescript_viewer.md | V1.0 finale | validé S6.15 | UI, Viewer et transport |
| G13_tests_integration_securite.md | V1.0 finale corrigée | validé S6.16 après corrections ciblées | tests et recette |
| G14_docker_compose_deploiement.md | V1.0 finale | validé S6.17 | exploitation locale/public conditionnel |

Matrice ciblée : Data §9 et IA §3 — dataset hors runtime ; IA §6–7 et API §4–6 — tenseur, CanonicalDisplay, Geometry, CAM/masque, pas de duplication ; IA §9 et API §7 — erreur entière/partielle ; IA §12 et API §9 — six fichiers, niveaux et plans A/B/C ; 05 §6.3/8.2/8.3 et S05-05 — deux contextes, web/api, montages ; G13 — tests transversaux et preuves ; A02-04/T04-07 — Docker local, mise en ligne conditionnelle. Aucun document non concerné modifié. Les 38 décisions et trois contrats restent inchangés. Le contrat IA V1.2 intègre AV-API-01 déjà validé, G10 V1.1 final et G09 inchangé. G13 final : centre du pixel `(i,j)` = `(j+0,5 ; i+0,5)` ; Node 24 LTS principal, 22 LTS ≥22.12 conditionnel ; G06 15 tests, G10 X01–44. Aucun résultat technique.

| Contrôle de clôture | État |
|---|---|
| 5 livrables Full Stack rédigés | 5/5 rédigés et 5/5 validés |
| Étape 6 | 18/19 rédigés et validés (94,7 %) ; guides 14/15 ; contrats 3/3 |
| Autres blocs | index 1/1 ; Data 5/5 ; IA 7/7 ; documentation finale G15 0/1 |
| Préparation globale | 5/11 étapes validées (45,5 %, hors étape 0) |
| Relectures individuelles | M1/M2/M3 à attester ; accord porteuse ≠ revue de l'équipe |
| C01 | ouvert : correction effective G04 non attestée |
| Droits, données, mapping, isolation, modèle, évaluation, capacité | conditionnels, aucun Go opérationnel |
| Publication | non autorisée à ce stade ; aucune plateforme choisie définitivement |
| Git | copies de travail consultées, identité Git non certifiée ; remplacer seulement documents livrés après comparaison |

**Bilan historique de la session de rédaction :** trois fichiers Markdown préparés, G13 final avec seules corrections et statut, G14 proposé, STATUS append-only. Contrôles documentaires de structure et plages d'IDs ; aucun test technique, installation, acquisition, implémentation, entraînement, inférence, mesure ou déploiement. Limites et seuils opérationnels restent à confirmer, aucun paramètre scientifique modifié. La clôture du bloc ne clôt pas l'étape 6 : G15 est un bloc distinct et n'est pas commencé.

**Prompt historique de validation (conservé pour traçabilité ; validation déjà reçue, ne pas relancer ici) :**

> Je valide explicitement G14 V1.0 et son annexe de clôture documentaire du bloc Full Stack Engineering et déploiement. Finalise G14 sans modification de fond, ajoute le journal de validation à STATUS en préservant l'historique. Le bloc est 5/5 validé ; étape 6 : 18/19 validés. Passe uniquement à S6.18 G15 — Documentation, démonstration et soutenance, dans cette nouvelle discussion, conformément à l'index V1.1. Maintiens C01 ouvert, 38 décisions, trois contrats, 0 DH/100 Go et absence de réalisation technique. Fournis les fichiers Markdown et attends ma validation.

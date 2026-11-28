# Étape 11 — Audit final de préparation
**Date :** 28/11/2026 • **État proposé : CONDITIONNEL / NO-GO pour la réalisation à cet instant** • **Nature : documentaire, sans tests techniques exécutés.**

## Périmètre contrôlé et limites de preuve
L'équipe **déclare** les étapes 01–09 validées sous réserves, 38 décisions, 15 guides, 3 contrats et C01 ouvert. Or les fichiers réellement accessibles dans cette session sont l'ancien `DECISIONS.md` (D01–D10 seulement), un ancien `STATUS.md` (étape 1 non validée), `PROJECT_INSTRUCTIONS.md`, `PROMPTS.md`, `00_roadmap.md`, `01_conception_fonctionnelle.md` (proposition) et le dossier V3 PDF. Les versions définitives des étapes 02–09, D01–D38, index V1.1, contrats Data V1.1 / IA V1.2 / API V1.2, G01–G15, programme J1–J14 et critères de promotion ne sont **pas accessibles**. Par conséquent : **non audités**, et non présumés conformes. Les fichiers historiques ne sont ni corrigés ni réécrits tacitement.

## Matrice de continuité / écarts
| Contrôle | Constat documentaire et action avant Go | État |
|---|---|---|
| 01–09 et guides G01–G15 | Validation annoncée, pas de fichiers finaux pour intégrité, empreintes, recoupement | **À vérifier sur dépôt** |
| D01–D38 | Seulement D01–D10 visibles, non assimilables à D01–D10 consolidées ; importer la version officielle 38 décisions et vérifier chaque ID et impact | **Bloquant documentaire** |
| Trois contrats | Alignement à tester sur les versions validées : labels/mapping, split, prétraitement, tenseurs, checkpoint, JSON, codes erreurs, abstention, heatmap et version | **Bloquant documentaire** |
| J1–J14 | Vérifier jalons, tâches M1/M2/M3, dépendances D→IA→API→UI, réserve J13–J14, charge réelle | **À vérifier** |
| C01 | Identifiant ouvert selon déclaration ; **définition, propriétaire, déclencheurs et critères de clôture non disponibles** ; ne pas le clôturer | **Ouvert / non vérifiable** |
| Cohérence initiale | Le dossier V3 privilégie PNG/JPEG P0 et DICOM P1, tandis que l'ancien brouillon 01 place DICOM en P0 : vérifier l'arbitrage final, ne pas changer sans décision | **Écart à trancher contre source finale** |
| Niveaux de promotion | `limited_demo` et `complete_mvp` sont cités par l'équipe mais leurs conditions **exactes** ne figurent pas dans les sources disponibles : retrouver définition validée et tester chaque clause | **Bloquant promotion** |
| Budget | 0 DH / 100 Go : allocation planifiée dans S10, consommation et quotas non mesurés | **À mesurer** |
| Sécurité et données | Restriction des données, licence cloud, droits dérivés, pas de données patient dans chat/Git, séparation externe | **À prouver** |
| Exécution | Aucune installation, essai de licence, import torch, entraînement, endpoint, conteneur ou smoke test effectué ici | **Non exécuté** |

## Contrôle des promotions — aucune redéfinition silencieuse
1. **`limited_demo` :** statut **NON ATTRIBUÉ**. Retrouver les clauses exactes du contrat/protocole final et les vérifier une par une. Une maquette mock ou une donnée synthétique ne devient pas une preuve de prédiction médicale. Une éventuelle démonstration limitée doit être nommée et assortie de ses limites conformément au document validé.
2. **`complete_mvp` :** statut **NON ATTRIBUÉ**. Retrouver les clauses exactes et exiger leurs preuves : données autorisées, mapping audité, partitionnement sans fuite vérifiée, CNN et DenseNet entraînés et évalués honnêtement, checkpoint versionné, Grad-CAM non diagnostique, interface/API réelles, tests et déploiement conforme au contrat, documentation. Cette **liste est une garde-fou indicatif**, **pas** la définition officielle des deux promotions.
3. **Test externe :** jamais utilisé pour sélectionner hyperparamètres, architecture ou seuil ; absence de source indépendante signifie résultat « généralisation non démontrée » même si le MVP local est fonctionnel. Condition de promotion à décider selon le texte officiel.

## Rôles, dépendances, blocages
- **M1 Data** : droits et licences, EDA, labels, projection/adultes, doublons, split patient/source, manifestes et Dataset Card. Bloquant M2 : échantillon valide + contrat Data vérifié.
- **M2 IA** : comparaison CNN/DenseNet, PyTorch, poids et prétraitement exact, métriques + Grad-CAM ; coordination du contrôle des contrats. Bloquant M3 : checkpoint + modèle/config compatibles (M3 peut avancer sur mock explicitement marqué).
- **M3 Full Stack** : API/React, validation uploads et erreurs, Docker/test local, intégration ; ne promouvoir aucun mock comme inférence réelle.
- **Tous** : validation collective du mapping et des contrats, revue licences/cloud, disponibilités et décisions de repli. Les inconnues qui empêchent **le démarrage de tâches impliquant les données** sont droits d'accès et stockage ; un environnement synthétique non clinique reste soumis à Go global.

## Go/No-Go avant la première commande de réalisation
**GO documentaire seulement si :** (a) les documents finaux 01–09 et S10–S11 sont disponibles au dépôt et reconnus ; (b) D01–D38 et C01 comparés aux originaux ; (c) contrats Data/IA/API et programme J1–J14 contrôlés ; (d) définition officielle des promotions retrouvée ; (e) équipe valide les réserves et le repli.
**GO opérationnel seulement si, en plus :** (f) capacité CPU/RAM/disque sur chaque poste attestée ; (g) versions nécessaires réellement disponibles et compatibilité testée (au besoin au début de J1, **avant** traitement des images) ; (h) autorisations d'accès/droits cloud vérifiés avant toute collecte ; (i) stockage total et quotas dans 100 Go ; (j) aucun secret/donnée privée prévu dans Git ou ChatGPT.
Si (a)–(e) manquent, **NO-GO réalisation**. Si (f)–(j) manquent, **GO conditionnel possible uniquement pour contrôles locaux non sensibles et installation si l'équipe l'autorise explicitement**, jamais pour collecte/entraînement non autorisés. Le présent dossier n'attribue **aucun GO**.

## Preuves à archiver au démarrage
Un tableau `docs/management/STARTUP_EVIDENCE.md` futur : date, machine (alias, jamais identifiant privé), responsable, commande/action, résultat, version, lien de log expurgé, statut PASS/FAIL/NOT RUN, prochaine action. Ne pas publier captures d'accès privé. Conserver le contrôle `C01` à OPEN tant qu'un critère source ne l'a pas clôturé.

## Bilan
**Livrables nouveaux :** S10, S11, checklist, prompt et journal d'état additif. **Décisions modifiées :** aucune. **Tests exécutés :** inspection des fichiers locaux et consultation de sources documentaires officielles ; **0 test poste/dataset/ML/API/Docker**. **Risques prioritaires :** référentiel final absent, C01, droits, mapping, capacités. **Progression :** S10/S11 préparées, validation globale en attente. **Prompt suivant :** voir `PROMPT_DEMARRAGE_REALISATION.md` ; à utiliser **uniquement après** GO global et contrôles préalables.

# 09 — Organisation ChatGPT et continuité | v1.0 (proposition)
**28/11/2026 · préparation documentaire uniquement.** Objectif : peu de discussions, chacune utile, dépôt Git = vérité. Aucune discussion nouvelle n'est effectivement créée par ce document.

## Quatre discussions de réalisation, pas une par tâche
1. **00 — Pilotage et intégration** : contrats, C01, arbitrages, revue des jalons, liens PR, registre des décisions, bilan quotidien.
2. **01 — Medical Data (M1)** : G01–G04, schéma, scripts, provenance, qualité, splits, Dataset Card.
3. **02 — Medical AI (M2)** : G05–G10, dimensions, entraînement, métriques, Grad-CAM, export et validation.
4. **03 — Full Stack & livraison (M3)** : G11–G15, API, React, tests de sécurité, Docker, démo/rapport.

Pas de chat supplémentaire pour chaque guide ; ouvrir une nouvelle discussion seulement si contexte devenu ingérable, et coller le résumé de continuité. Chaque discussion reste dans le même projet ChatGPT, mais **ne pas supposer que ses pièces jointes sont automatiquement réactualisées**.

## Prompt de lancement réutilisable — pilotage
> Nous démarrons la réalisation PneumoVision AI, jour [Jx], jalon [Kx], **après** validation des étapes 10 et 11 et levée ou arbitrage écrit de C01. Sources de vérité : les dernières versions Git de `docs/management/DECISIONS.md`, `docs/management/STATUS.md` (ou chemins officiels validés), les 3 contrats versionnés, G01–G15 et 07–09. Vérifie les fichiers effectivement fournis, cite leurs versions ; si absents, signale-les sans inventer leur contenu. Objectif de séance : [objectif]. Donne théorie courte, dimensions/entrées-sorties, exercice, procédure progressive, tests et preuves attendues. N'affirme aucune exécution non attestée ; pas de données sensibles ni usage clinique. Finis par bilan et propositions de mises à jour, sans changer les décisions validées tacitement.

## Prompt de lancement — Data
> Discussion « Medical Data », jour [Jx]. Travaille avec G0[1–4], le contrat Data validé, la décision de mapping, les données **autorisées** et le planning 08. Tâche [ID] : [objectif]. Explique DICOM/provenance/splits, donne contrôles, scripts par petites étapes si nous sommes officiellement en réalisation et tests à exécuter localement. Sépare faits des hypothèses, ne demande aucun fichier patient privé. Fournis paths Git exacts et bilan.

## Prompt de lancement — IA (membre 2)
> Discussion « Medical AI », jour [Jx]. Consulte G05–G10, contrats Data/Model/API validés et planning 08. Tâche : [objectif]. Enseigne progressivement avec formes des tenseurs, paramètres, loss, comparaison CNN/DenseNet, exercice de compréhension ; attends mes sorties avant de confirmer les résultats. N'utilise pas le test externe pour ajuster. Ajoute une synthèse pour expliquer le lien avec Data et Full Stack et consigne les dépendances.

## Prompt de lancement — Full Stack
> Discussion « Full Stack », jour [Jx]. Consulte G11–G15, contrat API validé et planning 08. Tâche [objectif]. Commence par interface mock explicitement marquée ; explique chemin React → FastAPI → inférence et sécurité des uploads ; développe progressivement puis teste uniquement à partir de preuves soumises. Vérifie suppression du mock avant démo réelle, droits des exemples et Docker local. Termine par bilan et risques.

## Prompt de reprise rapide (nouveau chat ou changement de séance)
> Reprise PneumoVision AI. Dernier commit : [SHA], branche [branche]. Date : [date], jour [Jx]. Versions validées : [DECISIONS], [STATUS], [Data], [Model], [API], [Gxx]. Décisions ouvertes : [IDs]. Accompli avec preuves : [tests + paths]. Non exécuté : [liste]. Blocages : [liste]. Prochaine action : [action précise]. Utilise ces fichiers et demande uniquement les documents réellement indispensables absents. Ne présume aucune synchronisation avec mon PC.

## Protocole en 6 gestes à chaque séance
1. **Avant** : `git status` côté équipe, récupérer la révision à jour, identifier guides/contrats et jour/tâche ; ne jamais coller images patient/secrets.
2. **Pendant** : une seule tâche à la fois, minimum de théorie et exercice, code en petites étapes, tests locaux documentés ; sortie de ChatGPT ≠ test exécuté.
3. **Preuves** : noter commande, environnement, sortie observée, fichier de test, date, commit ; si non exécuté l'écrire.
4. **Décisions** : enregistrer ID/date/motif/alternatives/impact/validation dans le **fichier officiel existant** `DECISIONS.md`, ne pas créer de doublon.
5. **État** : mettre à jour le **fichier officiel existant** `STATUS.md`, en gardant l'historique ; ajouter changelog de séance et lien vers preuve Git.
6. **Transfert** : commit/PR revue ; réimporter fichiers validés dans le projet ChatGPT si révision ; résumer l'écart entre le dépôt et les pièces jointes.

## Carte de fin de séance (à copier)
```text
Date/Jour :
Branche/commit :
Fichiers modifiés :
Décisions proposées/validées :
Tests exécutés + preuve :
Tests non exécutés :
Données sensibles exposées : non / incident à traiter
Blocages & plan A/B/C :
Prochaine action + responsable :
Versions à réimporter dans ChatGPT :
```

**Limites et acceptation :** prompts non exécutés ; chemins de fichiers doivent être adaptés à l'arborescence réellement validée ; aucun conflit avec décisions/contrats toléré ; 4 discussions suffisent ; l'équipe garde la maîtrise du dépôt, de la validation et de la confidentialité.

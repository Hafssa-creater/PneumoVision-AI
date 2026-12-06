# L07 — Dernier verrou d'admission et allocation interne

## Objectif et état

Livraison unique. Le code de L07 reçu a été relu et les tests ont été réexécutés : 63 réussis, 2 ignorés (PyArrow absent dans l'environnement de contrôle). Les 65 tests locaux précédemment déclarés réussis restent la référence Windows. Aucun original ni registre privé n'a été fourni. Les 25 544 candidats et les répartitions simulées sont conservés comme résultats candidats, pas comme Gold.

## Décisions proposées sous délégation

- Priorité : plan A (RSNA + CheXpert + externe admissible). ChestDR hors périmètre. VinBigData Kaggle ne peut remplacer le test officiel VinDr sans avenant approuvé et audit indépendant. Si externe non admissible, multisource interne seulement après avenant ; sinon plan C RSNA avec externe différé. Si CheXpert non admissible et externe admissible, plan B. RSNA non admissible : arrêt.
- Population adulte, indices 0 absence d'anomalie annotée, 1 opacité cible, 2 autres anomalies annotées ; validation M2 requise pour équivalence des définitions. Ne pas confondre opacité et diagnostic de pneumonie.
- Groupement patient et doublons, 70/15/15 approximatif, seed 42, preprocessing candidat Min-Max, letterbox bilinéaire, 224x224, trois canaux, ImageNet, luminosité train uniquement. Aucune optimisation sur les tests.
- Livraison du code et des accès autorisés uniquement ; partage des pixels/annotations/dérivés interdit si droits non établis. M3 ne reçoit pas les données de recherche.

## Fiche de revue unique (conserver localement, hors Git)

Ne pas inventer de date, de référence, de droit ou de signature. Une référence est un identifiant de preuve locale, pas le contenu de la preuve. Ne pas envoyer cette fiche remplie si elle contient des informations privées.

| Élément | Référence réelle à consigner | État initial |
|---|---|---|
| RSNA stage_2 : pixels et annotations | source officielle, release, lot d'acquisition daté, licence, preuve de lecture locale, revue de droits par usage | à établir |
| RSNA–NIH : mapping et CSV v2020 | provenance, version, date d'acquisition, droits de dérivation et de groupement, preuve d'unité des âges | à établir |
| CheXpert : shards et annotations | release exacte, source officielle et chaîne de dérivation, date d'acquisition, licence applicable aux pixels ET annotations, âge en années, groupement patient et mapping validés | à établir |
| Test externe | référence de décision de l'évaluateur, indépendance, droits, mapping, avenant Kaggle si utilisé ; ne pas exposer les détails au développement | à établir |
| Approbation M1/M2 | référence de revue des classes, mapping par source, preprocessing, split et protocole d'évaluation | à établir |
| Revue sécurité M3 | référence de contrôle effectif des permissions (train/val, test interne/externe, caches, logs, inventaires) | à établir |
| Transmission M2 | accès individuel autorisé et droits par usage/destination ; sinon code uniquement et accès individuel fournisseur | à établir |

Le registre `data/metadata/access_register.parquet` exige une ligne par membre/source/release/périmètre, états administratif et technique distincts, dates de revue/expiration, références et usage_policy + usage_evidence pour les 14 usages décrits dans Data V1.1 §5. Unknown ne vaut pas allowed. Ne pas créer un registre avec des valeurs fictives pour passer le gate. Les configurations approuvées doivent pointer vers ces références réelles.

## Code livré

- `scripts/check_l07_final.py` : diagnostic documentaire en lecture seule. Il ne lit ni les images, ni la worklist, ni le test externe. La présence de fichiers ou de références n'atteste pas leur authenticité. Le résultat `operational_admission` reste toujours false.
- `src/pneumovision/data/final_allocation.py` : allocation déterministe interne à partir de lignes Silver revues, préserve les exclusions et les composantes patient/étude/doublon/empreinte transitives. Fonction pure, sans écriture et sans admission. Les champs et les valeurs doivent encore être validés par le schéma canonique et un audit de droits/provenance indépendant. Ne pas appeler sur la worklist brute.
- `tests/data/test_final_allocation.py` : quatre tests fictifs (reproductibilité, groupe patient, refus d'un label non confirmé, exclusion conservée et doublon refusé).

## Exécution Windows

```powershell
$env:PYTHONPATH = "$PWD\src"
python scripts/check_l07_final.py
python -m pytest tests/data/test_final_allocation.py -q
```

Ne pas remplir les YAML par `approved` ou activer `real_execution_enabled` à partir du diagnostic seul. Ne pas relancer les audits exhaustifs. Remettre uniquement les états de validation (sans identifiants, références privées, labels individuels ni chemins privés).

## Critères d'acceptation / limites

Les quatre tests d'allocation passent ici. Suite complète : 67 réussis, 2 ignorés (PyArrow absent). Le schéma complet Arrow, les vraies lignes Silver, l'intégrité des originaux, le registre de droits, les permissions, les autorisations authentifiées et le test externe n'ont pas été vérifiés par ce lot. Le générateur de manifestes Bronze/Silver à partir de provenance réelle, l'extraction autorisée des octets CheXpert, la construction/écriture Gold, le gel, l'attestation et la validation opérationnelle restent à achever. Aucun manifeste opérationnel écrit, aucun entraînement, aucune livraison. Les 38 décisions ne sont pas écrasées.

## Mise à jour proposée des registres (à fusionner, pas à écraser)

DECISIONS.md : choix techniques ci-dessus sous délégation ; admission et avenant restent en attente. STATUS.md : L07 allocation pure implémentée/testée, 65 tests Windows antérieurs, 67 réussis et 2 ignorés lors du contrôle du lot, génération canonique et droits non établis. Prochaine action : recueillir la revue unique réelle, construire les lignes canoniques avec provenance et droits, puis exécuter L08 et L09 après gel autorisé.

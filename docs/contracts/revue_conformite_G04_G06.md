# PneumoVision AI — Revue documentaire G04–G06

**Date :** 28 novembre 2026 · S6.8 post-validation · V1.0 proposée à approbation.
**Périmètre :** G04, G05, G06 V1.0 et contrats Data/IA V1.1. Aucun test technique, aucune installation, acquisition, implémentation ou entraînement.

## 1. Références et méthode

Copies originales complètes consultées : G04 V1.0 finale (bibliothèque, fichier `G04_splits_dataset_builder.md`, 320 lignes), G05/G06 V1.0 finales (fichiers de conversation), Data V1.1 (bibliothèque), IA V1.1 (fichier de conversation), STATUS complet S6.8, index 06 V1.1, étapes 01–05 V1.1, registre consolidé `DECISIONS(20261127-235947).md` (bibliothèque). Les copies initiales de STATUS et DECISIONS à la racine sont historiques, non substituées aux références consolidées. Git réel non inspecté. Les références par section sont stables indépendamment des numéros de lignes. Les clauses Data priment à sa frontière ; IA précise le moteur et son export ; guides pédagogiques ne créent pas de schéma concurrent. Les 38 IDs sont D01–D10, A02-01–07, P3-1–6, T04-01–08, S05-01–07. Validation de la porteuse distincte de l'accord individuel M1/M2/M3.

**Notation :** C = conforme documentairement ; CP = conforme, preuve ou valeur opérationnelle conditionnelle ; R = précision rédactionnelle à approuver, sans contradiction d'architecture. Une importance élevée signifie qu'une mauvaise lecture peut affecter la sécurité, les données ou la validité scientifique ; ce n'est pas une preuve de défaut exécuté. Les règles du contrat validé priment pendant l'attente des corrections. Aucun écart bloquant de fond détecté dans le périmètre examiné.

## 2. Matrice de conformité

| ID | Exigence / référence normative | Passages guides | État | Importance et action |
|---|---|---|---|---|
| R01 | Data §9 ; IA §3.2 : constructeur, len, index | G04 §§3.7,7,13 S21 ; G05 §7 ; G06 §7 | C | Élevée ; conserver, G04 propriétaire du constructeur |
| R02 | Data §9 ; IA §3.2 : triplet, sept clés exactes | G04 §7 ; G05 §7 ; G06 §7 | C | Élevée ; aucun champ de plus, pas de géométrie dans metadata |
| R03 | Data §9 ; IA §3.2 : CHW/NCHW float32 fini, cibles int64 scalaires/[B] | G04 §5 ; G05 §§3.1,7,13 ; G06 §§7,13 | C | Élevée ; B variable, pas de one-hot |
| R04 | Data §9 ; IA §3.2 : collation, dernier lot, CPU workers | G04 §§3.7,4.4,7,9,13 S23,15 ; G05 §§5,7,13 ; G06 §7 | C | Élevée ; val/test exhaustifs ; GPU dans boucle, pas worker |
| R05 | Data §§6.2,8,9 ; IA §§3.1,4 : labels confirmés/exclusion | G04 §§3.2–3.3,7,9 ; G05 §§3.1,4.5,16 ; G06 §7 | CP | Critique ; audit réel, aucune imputation normalité, K=3 conditionnel |
| R06 | Data §§8.2.1,8.3,9 ; IA §§3,4 : class_order et mapping | G04 §§3.6,7,9 ; G05 §§5,7,16 ; G06 §7 | CP | Critique ; ordre après audit, jamais indices fictifs médicaux |
| R07 | Data §§7,8.2.1,9 ; IA §§3.1–3.2 : chemins accessibles et privés | G04 §§3.6,7 ; G05 §7 ; G06 §7 | R | Élevée ; C02 ci-dessous, distinguer vue autorisée de métadonnées et chemins réservés |
| R08 | Data §9 ; IA §6.1–6.2 : recette partagée versionnée | G04 §§3.5,7,9 ; G05 §§3.1,7 ; G06 §§3.7,7,13 T10–11 | CP | Critique ; recette finale auditée, pas de double normalisation |
| R09 | IA §§6.2.1,7.1.1,12.3 : profils Data/web et DecodeContext | G04 §§7,8 ; G05 §7 ; G06 §§3.7,7 | CP | Élevée ; détail nouveau au contrat, pas d'obligation de répéter le schéma ; appliquer en G10, tester MC32–33 |
| R10 | Data §9 ; IA §§6.1,6.3 : géométrie et parité | G04 §§5,7 ; G05 §7 ; G06 §§3.7,13 T11 | CP | Élevée ; équivalence sur domaine commun, tolérance et géométrie à prouver, pas de champ supplémentaire |
| R11 | IA §5.1 ; D06/T04-05 : trois blocs Conv/ReLU/Pool, GAP, Linear | G05 §5.1 et §13 T02–03 | C | Élevée ; exemple 16/32/64 non figé ; 23 584+65K, 23 779 pour K=3 |
| R12 | IA §5.2 ; index §5.2 : DenseNet121 officiel | G06 §§3.3–3.5,4,5,13 T01–04 | C | Élevée ; blocs 6/12/24/16, growth32, bottleneck128, sortie 1024 ; 7 978 856 original, 6 956 931 si K=3 |
| R13 | IA §5.2,12.3 : poids ImageNet nommés et provenance | G06 §§3.5,9,13 T13,16 | R | Élevée ; C03 ci-dessous, empreinte complète obligatoire avant usage opérationnel |
| R14 | IA §5.2 : E2, tête seule, BN affine/buffers gelés | G06 §§3.6,5,9,13 T05–09 ; G05 §4.2 (BN absente du profil minimal) | C | Critique ; 3075 trainables pour K=3, 6 953 856 gelés ; réappliquer features.eval après train global |
| R15 | IA §§3.2,4,5 : logits/CE brute | G04 §§4.3,5,7 ; G05 §§4.5,5,7,13 ; G06 §§7,9,13 | C | Élevée ; logits [B,K], indices long, CE uniquement exclusive, pas de softmax préalable |
| R16 | IA §§4,10.4,12.3 : scores ordonnés, brut/calibré | G05 §§4.5,7,11,16 ; G06 §§7,16 | CP | Élevée ; théorie correcte, scoring par évaluation et calibration P1 à appliquer en G08/G10 ; aucune calibration clinique revendiquée |
| R17 | Data §§7–8.2.1 ; IA §§3.1,8 : isolation et attestations | G04 §§3.2–3.6,7,13 S05–S20 ; G05 §§7,13 T10,16 ; G06 §§7,13 T14,16 | CP | Critique ; ACL effectives et preuve future ; aucun accès test par compte train, pas de sélection |
| R18 | IA §§5.2,7.2–7.4,12.2 : eval et gradients XAI | G05 §§3.4,16 ; G06 §§3.6,9,13,16 | C | Élevée ; passe différentiable distincte G09, pas de no_grad permanent, pas de mise à jour BN |
| R19 | IA §§8,10.5,12.3 : commits training/export et provenance | G04 §16 ; G05 §7 ; G06 §§13,16 | CP | Élevée ; mentions génériques de commit pour tests ne remplacent pas provenance.json ; G07/G10 doivent tracer les deux commits effectifs |
| R20 | 03 §5 ; 04 §7 ; Data §8 ; IA §§8,12.1.1 : replis et promotion | G04 §§3.2,15,18 ; G05 §18 ; G06 §18 | R | Élevée ; C01 ci-dessous, aucune bascule automatique liée au matériel ; appliquer gates de promotion IA |
| R21 | 05 §§2–3,6 ; index §§2,3,6 ; IA §2 : chemins et responsabilités | G04 §§8,17 ; G05 §§8,17 ; G06 §§8,17 | C | Élevée ; package commun, M1 Data/M2 IA/M3 API ; mentions futures/historiques conservées |
| R22 | IA §§10,12 ; 05 §6.2 : bundle six fichiers et chargement sûr | G05 §7 ; G06 §§8,16 ; G04 §17 (Data Card, pas bundle IA) | CP | Élevée ; guides renvoient au contrat, export G10, pas d'artefact supplémentaire ni release fictive |

## 3. Corrections ciblées proposées — aucune appliquée

### C01 — G04 §15 : ressources et bascule de plan

Passage actuel : « sinon CPU et réduction raisonnée A→B→C ». Ambiguïté : la pression CPU/GPU seule ne justifie pas la suppression d'un test externe admissible. Les §§3.2 et 18 de G04 donnent par ailleurs les bons critères. Références : 03 §5, 04 §7 (CPU/GPU insuffisant n'est pas en soi preuve d'incompatibilité externe), IA §12.1.1.

Remplacement proposé de ce seul segment : « sinon CPU, batch et sous-ensemble train raisonnés ; toute bascule A→B ou A/B→C exige les critères de 03 §5, l'examen des alternatives, les preuves et l'accord de l'équipe. Conserver l'externe admissible et évaluer par petits lots si nécessaire ; aucune bascule sur scores du test. »

### C02 — G05 §7 : portée de l'interdiction des chemins et hashes

Passage actuel : « pas les manifestes globaux, test interne/externe, noms de patients, chemins, hashes privés, ni cache réservé ». La vue train/val doit pourtant contenir image_path, source_sha256 et file_size_bytes autorisés pour résolution et vérification (Data §8.2.1 ; IA §3.1). Le triplet metadata ne contient aucun de ces champs. La formulation peut être interprétée comme une interdiction de lire même les chemins de développement indispensables.

Remplacement proposé de cette seule liste : « pas les manifestes globaux, données ni chemins/hashes des tests interne/externe, noms de patients, ni caches réservés. Les chemins relatifs privés, tailles et hashes des originaux train/val autorisés restent accessibles uniquement au périmètre Data/IA habilité selon Data §8.2.1 ; ils ne figurent jamais dans metadata, les logs exposés ni les sorties API. »

### C03 — G06 §16 : empreinte des poids ImageNet

Passage actuel : « Provenance des poids nommés, canal officiel, version et hash si disponible ». IA §5.2 exige un digest complet des octets vérifié à l'acquisition autorisée ; §12.3 relie poids initiaux et provenance. Une empreinte fournisseur peut manquer, mais l'empreinte locale complète doit être calculée et vérifiée contre une référence de confiance selon le protocole approuvé ; un hash seul n'établit pas l'origine.

Remplacement proposé : « Provenance des poids nommés, canal officiel, version et URL, empreinte SHA-256 complète des octets vérifiée lors de l'acquisition autorisée selon IA §5.2 ; l'empreinte fournisseur est conservée si disponible. En l'absence de preuve suffisante, ne pas promouvoir d'expérience de transfert ; seules les fixtures techniques weights=None restent possibles. »

Ces trois précisions n'exigent ni avenant au contrat ni nouvelle décision numérotée ; elles alignent les guides sur les règles déjà approuvées. Aucun changement de fond, aucune réécriture de guide. Les mentions « contrat futur » dans les en-têtes/bilans historiques décrivent leur date de rédaction et ne sont pas des divergences scientifiques. En réalisation, le contrat IA V1.1 est normatif. Les précisions V1.1 sur scoring, limites et promotion restent dans le contrat, pas de duplication des schémas.

## 4. Conclusion et gate

22 contrôles : 10 C, 9 CP, 3 R. Aucun écart bloquant de fond identifié. Les CP ne sont pas des preuves opérationnelles ; droits, labels/exclusivité, recette, groupes, isolation effective, plan, ressources, poids, locks, tolérances et mesures demeurent ouverts. Recommandation : approuver la revue et les trois corrections ciblées ensemble ; appliquer uniquement les segments approuvés, puis confirmer le passage à G07. Si la porteuse choisit de ne pas éditer un guide, consigner explicitement que la clause contractuelle prévaut. Aucun guide modifié ici. M1 valide données, M2 modèles et intégration IA, M3 sécurité/consommation ; accords individuels non attestés. Aucun test ni installation réalisés. La matrice est fournie comme rapport de revue, sans imposer un nouveau chemin canonique au dépôt.

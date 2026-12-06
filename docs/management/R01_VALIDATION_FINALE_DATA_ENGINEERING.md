# R01 — Validation finale du Medical Data Engineering

**Date : 2026-12-06.** Chemin cible : `docs/management/R01_VALIDATION_FINALE_DATA_ENGINEERING.md`. Référence de départ : commit `cd11483` (synchronisation rapportée). Le présent document est un complément de validation, pas une attestation de clôture.

## 1. Résultats conservés

- Trois populations scientifiques candidates : RSNA 25 362, CheXpert 182, VinBigData 131 ; total 25 675. Inventaires traités : 26 684, 1 803 et 300, respectivement. Total exclus scientifiquement : 3 112. Ces effectifs ne sont pas des effectifs Gold.
- Simulation de splitting multisource : train 17 882, validation 3 831, test interne 3 831 ; ratios conformes et deux sources/trois classes présentes par partition. VinBigData reste réservé à l'évaluation externe au niveau image ; indépendance patient externe non établie.
- Aucun chevauchement connu détecté par les contrôles d'identité exacts déjà exécutés. Cela ne démontre ni l'absence de toutes les quasi-copies ni l'indépendance patient intersource.
- 118 tests réussis avant le dernier complément et 39 tests ciblés réussis après celui-ci sur le PC ; ne pas les additionner, suites potentiellement recouvrantes. Handoff synthétique 120 occurrences, train 84 et val 18 intégralement lus, test interne 18 non chargé. Aucun entraînement réel.

## 2. Nouvelle vérification ciblée — uniquement sur les sources dont la revue des pixels est autorisée

Placer `verify_data_delivery.py` dans `scripts/` (un fichier supplémentaire, aucun remplacement). Depuis la racine du dépôt, avec `.venv` activé :

```powershell
python scripts/verify_data_delivery.py pixels --sources rsna vinbigdata --confirm-authorized-local-pixel-qc
```

Ce contrôle est limité à la qualité technique des candidats et ne constitue pas une admission ou une évaluation du modèle. Il vérifie les manifestes par SHA-256 à partir des références consolidées, l'identité des fichiers, le décodage, les dimensions, l'empreinte brute des pixels, l'empreinte normalisée exacte, la transformation déterministe en tenseur float32 CPU `[3,224,224]`, les valeurs finies, la plage et la cohérence des canaux répliqués. Aucun affichage, aucun entraînement, aucune métrique médicale, aucune modification des images originales. L'augmentation est testée sur fixtures et sera exercée par les vrais loaders Train après gel. VinBigData est ici traité uniquement pour le contrôle qualité des données, sans prédiction ni consultation des résultats d'évaluation.

Une fois le périmètre de revue des pixels CheXpert effectivement établi, la commande correspondante est :

```powershell
python scripts/verify_data_delivery.py pixels --sources chexpert --confirm-authorized-local-pixel-qc
```

Le script lit les octets inclus dans les shards, sans extraction persistante des images. Ne pas lancer cette commande sur CheXpert si cette revue n'est pas permise. Les rapports par source sont conservés dans `data/metadata/audits/l07/pixel_delivery_qc_v1/` ; ils contiennent des identifiants pseudonymes et des empreintes, donc ils restent privés et ne sont pas envoyés à ChatGPT ou aux collègues. Les résultats existants sont réutilisés, sans relecture des pixels. Ce cache constitue une observation ponctuelle, pas une preuve de l'intégrité actuelle des originaux : le constructeur canonique conserve ses propres contrôles obligatoires. En cas d'échec ou de collision, ne pas supprimer silencieusement le rapport ; examiner la cause localement, documenter la correction, archiver l'ancien rapport privé avant une nouvelle exécution. Les collisions exactes normalisées ne couvrent pas toutes les similitudes, recadrages, réencodages ou exclusions. Aucun ajustement du modèle ne doit dépendre des données réservées.

Sortie attendue : JSON agrégé avec `sources`, `not_scanned`, `duplicate_groups`, `cross_source_groups`, `gold_written=false`, `training_ready=false`. Un code de retour 0 signifie uniquement que les vérifications réalisées n'ont pas détecté d'échec, et non que toutes les sources sont passées.

## 3. Gel Gold (pipeline déjà existant)

Après admission réelle des trois sources et revue de leurs dépendances, utiliser les constructeurs déjà présents : `build_l07_plan_a.py`, `promote_vinbigdata_v2.py`, `freeze_plan_a.py prepare`, puis `freeze` et `issue-view` suivant les configurations et preuves réelles. Les contrôles canoniques et l'isolation des partitions ne sont pas désactivés. Les effectifs Gold seront issus des données effectivement admises et des exclusions définitives ; ne pas les déduire des effectifs simulés. Les commandes opérationnelles détaillées nécessitent les chemins et configurations réelles signées, encore indisponibles ici.

## 4. Nouveau test exhaustif des DataLoaders médicaux (après gel et vue autorisée)

Le script historique `l07_train_val_loader.py` ne parcourait que le premier batch. Le nouveau script utilise son constructeur existant, sans modifier son garde d'accès. Fournir les **vrais** arguments de la vue train/val émise :

```powershell
python scripts/verify_data_delivery.py loaders --view-dir "CHEMIN_VUE" --mapping-path "CHEMIN_MAPPING" --preprocess-path "CHEMIN_PREPROCESS" --public-key "CHEMIN_CLE_PUBLIQUE" --fingerprint "EMPREINTE_VERIFIEE" --grant-path "CHEMIN_AUTORISATION" --environment-ref "REFERENCE_ENVIRONNEMENT"
```

Les valeurs majuscules sont des paramètres à remplacer, non des références existantes. Ne pas lancer tant que la vue réelle n'a pas été émise. La commande parcourt intégralement Train et Val, vérifie le dernier batch partiel, les dimensions/dtypes/plages, la cohérence des trois canaux, chaque identifiant et chaque label par rapport à la vue, les sept métadonnées, les compteurs et l'absence d'identifiant commun Train/Val, les trois classes pour chaque source de développement dans chaque partition. Elle ne charge aucun DataLoader de test, n'exécute aucun entraînement, ne produit aucune prédiction. Les contrôles patient/study et doublons interpartitions sont ceux du gel canonique, pas de ce vérificateur de lots.

## 5. Critères de livraison finale

1. EDA et population finales documentées ; anomalies et exclusions motivées ; résultats accessibles en agrégats. Ne pas déclarer les notebooks exhaustifs sans examiner leurs sorties.
2. Contrôles réels des pixels et du prétraitement réussis, collisions résolues. Comparaison normalisée exacte et limites documentées.
3. Gold réel, empreintes et versions gelées ; partitions contrôlées ; tests interne et externe isolés, jamais utilisés pour choisir le modèle. Le test externe n'est évalué qu'après gel du modèle.
4. Parcours Train/Val médical complet réussi ; tailles, types, classes et comptes conformes au contrat.
5. Un collègue reproduit au minimum le test synthétique sur un clone propre ; tout accès réel supplémentaire se fait dans un environnement habilité. Aucune distribution automatique de radiographies ou manifestes privés.
6. Documentation de livraison mise à jour, DECISIONS.md et STATUS.md complétés sans effacer l'historique, code et tests non sensibles synchronisés sur GitHub. Ne pas publier les rapports privés.

## 6. Tests et journal de cette session

Script supplémentaire préparé, syntaxe Python vérifiée. Huit tests ciblés réussis sur arrays et DataLoaders artificiels avec les modules du complément : transform déterministe, augmentation, rejet de mauvaise identité et de tenseurs invalides, collision intersource, parcours complet y compris dernier lot, rejet d'un label invalide dans le dernier lot. Les chemins réels PyArrow/pydicom et la lecture médicale n'ont pas pu être exécutés dans cet environnement (dépendances et données absentes). Les tests artificiels ne démontrent pas que le pipeline fonctionne sur chaque image réelle.

Ajout proposé dans STATUS.md : `R01 réel reste ouvert ; nouveau contrôle ciblé des pixels et nouveau contrôle exhaustif Train/Val préparés ; 8 tests artificiels réussis ici ; exécution médicale non effectuée ; livraison suspendue jusqu'aux critères de clôture.` Aucun changement de décision scientifique ou d'autorisation ; aucune promotion de Gold et aucun changement aux fichiers locaux du PC. DECISIONS.md : consigner le choix de parcourir tous les batches de la vue autorisée et de conserver le contrôle qualité candidat distinct de l'admission. Prochaine action : exécuter le contrôle pixels sur le périmètre déjà autorisé, sans rouvrir les audits précédents ; ensuite gel et validation exhaustive dès que le périmètre complet le permet.

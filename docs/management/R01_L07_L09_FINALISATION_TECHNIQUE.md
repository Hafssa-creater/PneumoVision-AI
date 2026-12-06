# R01 — L07–L09 : raccordement technique du Plan A

**Date : 2026-12-06.** Chemin : `docs/management/R01_L07_L09_FINALISATION_TECHNIQUE.md`. Complément additif aux contrats et avenants, pas une attestation d'admission. Plan A maintenu. Usage de recherche non clinique, local et privé. L'accord Stanford supplémentaire est une hypothèse de développement, pas une permission reçue.

## 1. État de référence (sorties terminal fournies)

| Source | Inventaire | Candidats scientifiques | Rôle |
|---|---:|---:|---|
| RSNA | 26 684 | 25 362 | Développement |
| CheXpert | 1 803 | 182 | Développement |
| VinBigData | 300 | 131 | Test externe image |

Contrôle consolidé précédent : 118 tests réussis sur le PC ; aucun chevauchement détecté des identifiants, hashes de fichiers, pixels bruts ou clusters connus intersources. Pas de preuve d'indépendance patient intersources. Simulation train/val/test interne : 17 882 / 3 831 / 3 831. Test externe candidat : 10 / 61 / 60 par classe. Aucun Gold réel, aucune métrique ni entraînement.

## 2. Installation et tests

Extraire le ZIP **hors du dépôt**, puis depuis le dépôt et son environnement virtuel, exécuter `python <dossier_extrait>/apply.py --repo .`. L'installateur vérifie toutes les empreintes avant d'écrire ; il refuse les modifications locales non prévues et ne touche ni à `data/` ni aux configurations actives. En cas d'erreur de copie, restaure les fichiers déjà écrits. Si les tests échouent après copie, le patch reste installé pour diagnostic. Tests ciblés uniquement, fixtures artificielles et régressions ; aucun entraînement. Aucun changement automatique de registre de droits ou de statut d'admission.

## 3. Composants raccordés

- `external_protocol.py` : exception V2 limitée à VinBigData Kaggle train, âge adulte obligatoire, projection individuelle et groupement patient inconnus ; pas de faux identifiant. Le protocole historique patient reste utilisable.
- `plan_a_external.py` : décodage V2 natif/JPEG2000 lossless, polarité, padding, contrôle de hash brut, transformation déterministe commune ; garde d'évaluation et gel du modèle maintenus.
- `promote_vinbigdata_v2.py` : raccordement futur de l'étape scientifique dont le SHA-256 est `131d77d09908eee635d3192affdc4ff6fdceeb4ea408911f50ab7faffc9f160d`. Nécessite registre réel, preuve d'acquisition et revue signée applicables aux images et annotations. Relecture des pixels au moment de cette promotion autorisée ; liens physiques sur le même volume pour éviter une copie redondante, dans le périmètre privé canonique. Aucun lien symbolique. Toute divergence d'identité arrête l'opération. Les 149 âges inconnus et 20 non-adultes restent exclus. Les permissions de staging ne sont pas assimilées aux permissions d'évaluation.
- `pixel_readers.py`, `real_dataset.py` : lecture CheXpert PNG/JPEG matérialisé par le constructeur existant sous droits établis ; RGB accepté seulement si les trois canaux sont égaux. Train/val seuls, tenseurs `[B,3,224,224]` float32 CPU, cibles `[B]` int64, 7 champs de métadonnées ; batch 4, workers 0, dernier batch conservé. Aucun accès test donné à M2.
- `normalized_review.py`, `plan_a_release.py` : pour V2, comparaison exacte des images admises au format gris, minmax quantifié 16 bits à résolution native, après polarité/padding externe. En cas de collision : arrêt avant Gold, revue privée et exclusion/groupement motivés avant nouvelle révision. L'empreinte agrégée est liée au candidat Gold. Ce contrôle ne détecte pas toutes les quasi-copies, recadrages ou réencodages avec pertes ; ne couvre pas les exclus. Revue complémentaire des similitudes et de l'isolation toujours nécessaire. Aucun résultat réel de ce contrôle à ce jour.
- `freeze_plan_a.py`, `import_l07_external.py` : la configuration d'évaluation signée gouverne le protocole, sans bouton de contournement des droits. Le constructeur externe historique reste limité au profil historique ; pour le V2 utiliser le nouveau raccordement.

## 4. Paramètres futurs à inscrire dans une configuration d'évaluation revue (pas maintenant)

```yaml
external_decode_profile: vinbig_stored_mono_minmax_candidate_v2
external_grouping_policy: image_level_source_pa_v2
external_evaluation_unit: image
external_projection_basis: source_level_PA_only
external_patient_independence_verified: false
```

Les autres champs de `configs/evaluation.yaml` (versions, références, preuve, approbation, gel) demeurent nécessaires. Les configurations actives restent inchangées. L'exception scientifique a été validée par la porteuse ; sa formalisation dans le contrat et son intégration au processus réel restent à consigner avec l'équipe. Les exigences de signatures et d'isolation du pipeline réel préexistant sont conservées. Le périmètre local ne les transforme pas automatiquement en approbations. Le plan B n'est pas activé.

## 5. Ordre des opérations réelles, après droits établis

1. Enregistrer les dates réelles d'acquisition et les preuves applicables au registre canonique par source/dépendance ; confirmer droits de lecture, conservation, prétraitement, entraînement/évaluation, selon rôle. L'accord supposé n'est pas une preuve. Aucune autorisation cloud ou de partage déduite.
2. Revue des configurations, du mapping, des originaux, des exclusions et des conditions d'accès ; préparer le lot réel à l'aide des scripts existants `build_l07_plan_a.py` et du nouveau `promote_vinbigdata_v2.py`. Le constructeur interne existant recontrôle les éléments manquants lors de l'admission et matérialise CheXpert seulement si permis. Pas de retraitement préalable des audits scientifiques.
3. `freeze_plan_a.py prepare` : contrôle normalisé, allocation déterministe, Gold draft ; après revue des similitudes, séparation et contrôle indépendant, `freeze` ; `issue-view` pour M2. Pas d'utilisation du test pour ajuster le modèle.
4. `l07_train_val_loader.py` sous accès réel établi ; vérifier tous les batches, notamment le dernier. `l07_external_loader.py` seulement sous protocole et modèle gelés, par évaluateur habilité. Aucun test externe médical exécuté ici.
5. Remettre code/configurations non sensibles et interface à M2/M3 ; seuls les destinataires autorisés obtiennent les données/vues. Sans accord explicite, pas de transfert de données, poids ou exemples. En cas de refus Stanford, exclure CheXpert, reconstruire une nouvelle révision du splitting et invalider tout artefact dépendant ; ne pas écraser la release précédente, respecter les exigences de suppression.

## 6. Tests et limites

Exécution ciblée dans l'environnement de génération : **35 réussis, 4 ignorés** (absence de PyArrow et pydicom) ; tests DICOM/Arrow à effectuer sur le PC. Les nouveaux tests incluent un test de la vue et de DataLoaders canoniques sur fichiers artificiels avec clé de test éphémère. Aucune clé ou autorisation de test ne sert à des données réelles. Installation à vérifier sur le dépôt de l'utilisatrice ; pas d'exécution sur ce dépôt depuis ChatGPT. Les 118 tests précédents sont distincts, pas à additionner. Gold réel, contrôle normalisé réel, admission et validation réelle des loaders sont encore ouverts.

## 7. Journal à fusionner localement (append-only)

DECISIONS.md : consigner validation du protocole externe V2 (unité image, projection au niveau source, pas d'indépendance patient), maintien du Plan A, accord Stanford complémentaire en attente, choix technique de contrôle normalisé exact (pas de preuve exhaustive de non-doublonnage), non-admission tant que conditions non satisfaites. Le contrôle normalisé est un choix d'implémentation proposé, à revoir si collision ou besoin d'un seuil de similitude. Ne pas remplacer les décisions historiques.

STATUS.md : conserver le bilan consolidé et les 118 tests locaux ; consigner le patch technique préparé, les résultats des tests ciblés après exécution locale, puis les blocages restants. Pas d'affirmation de release réelle, entraînement ou autorisation. Prochaine action : installer le patch et vérifier ses tests ; ensuite, constituer les preuves d'admission sans nouvelles revues scientifiques répétitives. Le registre et le code Git locaux restent la source de vérité.

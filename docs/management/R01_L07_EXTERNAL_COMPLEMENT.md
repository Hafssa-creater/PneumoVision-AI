# L07 — complément externe (proposition technique, 06/12/2026)

Chemin : `docs/management/R01_L07_EXTERNAL_COMPLEMENT.md`.
Plan A uniquement. Aucun fichier précédent remplacé. Les brouillons techniques locaux restent inchangés. Aucun droit n'est accordé. Le complément ne constitue pas un gel ni une validation scientifique.

## Intégration immédiate
Copier les cinq fichiers aux chemins du ZIP. Depuis le dépôt et le venv actuel :
```powershell
$env:PYTHONPATH = "$(Get-Location)\src"
python -m pytest tests/data/test_plan_a_external.py -q -rs
```
Les tests précédents (83 réussis sur Windows, preuve utilisateur) sont conservés. Pour la recette L08, relancer ultérieurement la suite consolidée. Ici, 9 nouveaux tests réussis et 1 ignoré (pydicom absent) ; PyArrow absent également. Aucun test de construction complète ou de lecture réelle n'a été exécuté.

## Choix nouveaux, à approuver avant utilisation
- `vinbig_three_reader_consensus_v1` reprend la sélection existante : normal unanime sans anomalie positive, opacité cible par au moins deux lecteurs sans No finding, autre anomalie par au moins deux lecteurs sur une même catégorie sans Lung Opacity ni No finding. Les cas ambigus restent hors admission. Ce n'est pas un diagnostic, ni une preuve d'équivalence intersource. Le mapping source doit être approuvé dans `labels.yaml` avant exécution, et l'avenant VinBigData doit être ratifié.
- `vinbig_native_mono_no_lut_v1` : DICOM natif little endian implicite/explicite, mono, 8/16 bits, dimensions <=4096, un seul frame, transformations de modalité identité seulement, refus des LUT, padding et window. MONOCHROME1 inversé avant la transformation commune ; hash des pixels bruts avant inversion. Profil candidat, pas de preuve de compatibilité avec les 300 originaux. Les profils non supportés provoquent un arrêt si l'image a été admise ; une exclusion doit être réellement revue. La recette commune est appelée dans sa branche déterministe `inference`, sans augmentation ; le Dataset renvoie `split=test_external`.
- Autorisations signées distinctes `plan_a_external_build` et `plan_a_external_evaluation`. Le lecteur contrôle la preuve signée du gel modèle/protocole mais ne démontre pas que le futur code d'évaluation utilise effectivement le bundle correspondant : contrôle d'intégration à réaliser par l'évaluateur. Les signatures ne remplacent pas les ACL ni une autorisation juridique. Vérification du grant et du registre à chaque accès : coût à mesurer.

## Contrat de préparation — uniquement après levée des gates
Réutiliser le guide `R01_L07_IMPLEMENTATION.md` pour registre, autorité, paramètres opérationnels, empreintes et gel. Ne pas activer `real_execution_enabled` tant que les droits et revues nécessaires ne sont pas établis. Aucun droit d'entraînement ou dérivé CheXpert n'est déduit de la recherche personnelle autorisée.

L'évaluateur doit disposer de preuves vérifiables de population, projection et groupement patient. Le fichier privé JSON de métadonnées revues est un dictionnaire indexé par les 300 identifiants image de la sélection existante. Chaque valeur contient exactement les clés suivantes :
```
patient_group_id, patient_evidence_ref, projection, age_status,
population_evidence_ref, label_review_ref, duplicate_review_ref,
duplicate_cluster_id, exclusion_reason
```
`patient_group_id` : pseudonyme SHA-256/HMAC de groupe établi par preuve, jamais l'identifiant image ; null si inconnu. `projection`: AP/PA/other/unknown. `age_status`: adult/non_adult/unknown. `duplicate_cluster_id`: null ou identifiant de groupe revu. `exclusion_reason`: liste triée unique des codes du constructeur existant. Les autres champs sont des références privées réelles, null si non disponibles. Une ligne admissible exige les preuves de population, groupement, labels et doublons. Toutes les exclusions sont documentées. Ne pas inventer ces valeurs. Si aucun groupe patient fiable ne peut être établi, le Plan A tel que contracté reste bloqué : soumettre un avenant motivé, sans bascule ni affaiblissement implicite.

Les originaux doivent être placés, après revue de droits, rétention et stockage, dans `bronze/vinbigdata/<source_release>/<image_id>.dicom` en zone évaluateur. Aucun déplacement ou copie automatique n'est réalisé. Utiliser les fichiers existants, éviter la duplication physique, conserver le ledger d'acquisition ; organiser le déplacement et les ACL avec M1/M3. Les annotations restent `tmp/vinbigdata/train.csv`, sélection `tmp/vinbigdata/selection_candidate.csv`, ledger `tmp/vinbigdata/download_integrity.json`, tous réservés. Le constructeur compare les originaux Bronze au ledger existant.

## Commandes conditionnelles (NE PAS lancer maintenant)
Utiliser les variables de la session évaluateur et des fichiers privés réels. `$Configs` doit pointer vers les quatre configurations opérationnelles approuvées, pas les brouillons. `$BuildApproval` et `$EvalApproval` sont les enveloppes signées ; `$PublicKey` et `$Fingerprint` proviennent d'un canal indépendant approuvé ; `$Metadata` est la revue individuelle ; `$HmacKey` est le secret de pseudonymisation privé existant ; `$ReleaseDir` est la release gelée. Ne jamais publier ces éléments privés.

Le payload build reprend les champs communs de `plan_a_external_import.pending.json` (en particulier account, data_root, member_ref, environment_ref, approved_by, versions, hashes de config/registre, commit, audit_refs, ratio_tolerance, external_avenant_ref, external_review_ref, reserved_zone_ref et période de validité). Changer purpose en `plan_a_external_build` ; remplacer les deux hashes d'entrée import par `input_sha256` (clés selection, annotations, ledger, metadata) ; ajouter `private_hmac_sha256`, `population_review_ref`, `grouping_review_ref`, `duplicate_review_ref`, `storage_review_ref`, `rights_review_ref`, `assets` (pixels, annotations). Chaque asset contient source, source_release, access_ref, license_ref, source_ref, acquired_at ; annotations contient également path, sha256, annotation_release. Calculer les empreintes uniquement sur fichiers autorisés, examiner puis signer selon le guide existant. Aucun statut `approved` automatique.
```powershell
python scripts/build_l07_external_rows.py --data-root $env:DATA_ROOT --approval $BuildApproval --public-key $PublicKey --fingerprint $Fingerprint --config-dir $Configs --reviewed-metadata $Metadata --hmac-key $HmacKey
```
La sortie est `metadata/audits/l07/<dataset_release_id>/external_reviewed_rows.json`. Reprendre ensuite **la procédure d'import existante** du guide principal § externe avec ce fichier comme `$ExternalInput`. Une nouvelle signature d'import est nécessaire. Ne pas éditer en place une release gelée.

Le grant d'évaluation reprend les champs communs de la revue de release (voir ci-dessus), avec purpose `plan_a_external_evaluation`, `allowed_splits: [test_external]`, `release_json_sha256`, `external_manifest_sha256`, `model_freeze_ref`, `protocol_freeze_ref`, `acl_review_ref`, `rights_review_ref`, `external_review_ref`, `model_bundle_sha256`. Il est émis exclusivement après gel du modèle/protocole par l'autorité indépendante. Les ACL doivent être testées réellement ; le compte train ne reçoit pas cette enveloppe, les manifestes ni les images réservés.
```powershell
python scripts/l07_external_loader.py --data-root $env:DATA_ROOT --release-dir $ReleaseDir --config-dir $Configs --approval $EvalApproval --public-key $PublicKey --fingerprint $Fingerprint --batch-size 4
```
Ce smoke test ne calcule aucune métrique. Le test réel du modèle est hors L07 et ne doit servir à aucun réglage. L08 Data peut tester la forme du lecteur sur fixtures sans déverrouiller le test réservé.

## État et bilan
Fichiers ajoutés : module externe, deux CLI, tests et ce guide. Pas de modification du code précédent ni des contrats/registres canoniques. Consigner dans STATUS la preuve Windows des 83 tests et la génération des brouillons ; consigner les nouvelles propositions dans DECISIONS après approbation (pas de nouvel ID imposé). Les droits, l'avenant, l'indépendance des groupes, la compatibilité du profil DICOM réel, les permissions et la construction réelle restent ouverts. Pas de livraison finale ni d'entraînement avant levée des gates. Ne transmettre aux collègues que le code et les éléments explicitement autorisés.

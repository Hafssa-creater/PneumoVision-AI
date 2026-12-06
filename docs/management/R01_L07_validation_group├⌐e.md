# L07 — Fiche de revue groupée (à compléter localement)

Ne pas envoyer les pièces privées, identifiants patients, secrets ou DUA. État initial de chaque contrôle : pending. Ne pas cocher « validé » sans preuve. Référence de preuve = pointeur local privé, pas un contenu à transmettre.

| Contrôle | Responsable | État / référence locale |
|---|---|---|
| RSNA release stage_2, provenance et dates d'acquisition réelles, licence et accès effectif | M1 | pending |
| NIH mapping et CSV version 2020 : droits métadonnées/dérivés, unité âge, règle d'âge (45 divergences à revoir) | M1/M2 | pending |
| CheXpert snapshot exact, provenance, droits pixels/annotations et unité âge | M1 | pending |
| CheXpert matérialisation licite d'images embarquées, rétention et budget | M1/M3 | pending |
| Registre des droits par source/release, rôle et environnement : usages local_research, retention, derived_data, training, evaluation, internal_share et autres usages concernés, preuve par usage | M1/M2 | pending |
| Mapping exclusif RSNA/CheXpert, ordre 0 absence / 1 opacité cible / 2 autres, règle Support Devices, états incertains | M1/M2 | pending |
| Provenance et contrôle résiduel de chevauchement intersource et filiation, limites doublons proches | M1/M2 | pending |
| Recette min-max/letterbox/ImageNet, limites pixels/DICOM/orientation, augmentation luminosité train, compatibilité API | M1/M2/M3 | pending |
| Ratios 70/15/15, seed 42, tolérances, groupes et protocole d'évaluation | M1/M2 | pending |
| VinBigData Kaggle : évaluateur habilité, provenance/indépendance, âge, mapping, droits, avenant au test consensus officiel | Évaluateur/M1/M2 | pending |
| Isolation effective train/val vs tests (comptes, ACL/montages, originaux et annotations), et attestation de vue | M1/M3 | pending |
| Choix final plan A/B/C conforme §8.1, ou avenant multisource interne | M1/M2/M3 | pending |

## Résumé à communiquer (sans pièces privées)
- RSNA : admissible / non admissible / pending
- CheXpert : admissible / non admissible / pending
- VinBigData : admissible avec avenant / non admissible / pending (uniquement verdict de l'évaluateur)
- Mapping et recette : ratifiés / pending
- Registre par usage et ACL : vérifiés / pending
- Plan : A / B / C / avenant multisource interne ratifié / pending

Si l'externe n'est pas validé, plan C = RSNA seul, externe différé. RSNA+CheXpert sans externe requiert avenant. Si RSNA non admissible, arrêt expérimental. Ne pas fabriquer des références ou des permissions. Les approbations doivent être datées, attribuées à des rôles réels, et conservées localement.

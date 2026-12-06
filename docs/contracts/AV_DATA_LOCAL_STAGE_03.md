# AV-DATA-LOCAL-STAGE-03 — Profil Bronze/Silver candidat RSNA réel

**Date : 2026-12-06.** Mise en œuvre proposée sous le périmètre académique local validé et l'avenant AV-DATA-LOCAL-STAGE-02 accepté. Cet avenant additif ne remplace pas Data V1.1 et ne constitue pas une admission Gold. La commande de staging confirme uniquement les conditions explicites de cette exécution locale. Il n'y a ni changement vers Plan B/C, ni permission d'entraînement.

## Changement ciblé

Les actions de préparation locale autorisées sur RSNA/NIH (inventaire, lecture/décodage, empreintes, contrôle, manifestes) sont séparées de `training` et `evaluation`. Les droits de ces deux actions restent `unknown` dans le registre de staging, comme les droits de partage, cloud et publication. La revue documentaire et la déclaration d'acquisition autorisée du 6 décembre fondent la décision locale, sous conditions ; le contrôle technique est la lecture et vérification effective des fichiers du lot. Aucune vérification indépendante du compte fournisseur n'est revendiquée.

Le profil `rsna_local_candidate_v3` écrit dans `data/metadata/audits/l07/local_rsna_candidate/<revision>/`, avec un registre local de staging séparé. Les schémas supplémentaires `bronze_stage` et `silver_stage` sont distincts des schémas canoniques. Ils admettent `acquired_at=null` quand la date exacte n'est pas connue et ajoutent `stage_profile`; Silver conserve `candidate_age_status`. Les champs de la version canonique restent inchangés. L'unité d'âge et le mapping scientifique non validés restent des réserves : aucun label numérique opérationnel, ajout des motifs `mapping_pending`, `age_unknown`, conservation des autres exclusions et des symboles candidats. Les statistiques candidates sont calculées avant cette mise en attente. Le rattachement NIH est une dépendance de l'assemblage RSNA, non une source indépendante.

Le constructeur vérifie les droits de staging de chaque dépendance, la worklist intégrale et la clé HMAC par empreinte, les SHA-256 des originaux et annotations, le décodage et l'identité pixel, la correspondance patient NIH, les annotations, la géométrie, les motifs d'exclusion et le schéma. Pas de copie supplémentaire des pixels, pas d'écrasement. L'accès aux images CheXpert et VinBigData est exclu. La worklist privée déjà créée est vérifiée dans son intégralité pour la continuité.

## Limites et critères de promotion

Les anciens appels à `asset`, `rsna_rows` et `validate_silver` gardent leurs conditions strictes par défaut. Les nouveaux schémas ne sont pas des entrées du gel canonique. Pas de modification de `real_execution_enabled`, du registre canonique, des lecteurs de test ou de la configuration d'entraînement. Le statut `real_data_admitted=false` est maintenu. Une sortie réussie prouve le staging réel, non la validité médicale ou l'indépendance intersources. Le budget du lot de manifestes est limité à 3 Go ; la capacité totale du projet n'est pas mesurée par ce script. Pas de nouvelle vérification indépendante de la licence, de l'âge, du regroupement intersources ou de l'isolation des tests.

Pour toute promotion réelle : revoir les preuves d'acquisition (dates exactes), les droits applicables au nouvel usage, l'unité d'âge et le mapping, les populations, doublons et groupes ; résoudre les réserves CheXpert et VinBigData ou obtenir une décision explicite de modification du périmètre ; maintenir le gel et l'absence de fuite. Aucun diagnostic clinique.

## Sources documentaires

- RSNA : https://www.rsna.org/artificial-intelligence/ai-image-challenge/RSNA-Pneumonia-Detection-Challenge-2018 — conditions d'utilisation et attribution, document transmis par l'utilisatrice.
- Kaggle : https://www.kaggle.com/competitions/rsna-pneumonia-detection-challenge/rules — conditions de la distribution stage_2, à respecter.
- NIH Clinical Center : https://nihcc.app.box.com/v/ChestXray-NIHCC — fournisseur des données initiales, à citer.
- Wang et al., ChestX-ray8, IEEE CVPR 2017, pp. 3462–3471.
- Shih et al., Augmenting the National Institutes of Health Chest Radiograph Dataset with Expert Annotations of Possible Pneumonia, Radiology: AI 2019, https://doi.org/10.1148/ryai.2019180041.

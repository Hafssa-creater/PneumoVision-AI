# AV-DATA-IA-LOCAL-01 — Périmètre académique local simplifié

Date : 6 décembre 2026. Complément ciblé au contrat Data V1.1 et au contrat IA V1.2. Le périmètre local sans déploiement et la simplification ont été explicitement approuvés par la porteuse. La présente formalisation technique est à intégrer et à relire avec l'équipe ; elle ne vaut pas admission des sources ni approbation scientifique. Les historiques des contrats, DECISIONS et STATUS ne sont pas remplacés.

## 1. Application immédiate : profil `academic_local_synthetic_v1`

- Usage local uniquement, non clinique, sans données médicales, sans transfert cloud ni service public. Aucun besoin de compte Windows séparé, d'ACL d'évaluation ni de signature Ed25519 pour les fixtures produites par ce profil. Les clés existantes restent privées et ne sont pas supprimées.
- Les règles de Data V1.1 §8 et IA V1.2 §3 concernant l'autorisation des données réelles, les attestations et la séparation effective ne sont pas applicables aux fixtures de ce profil. Aucune exception aux règles réelles n'est créée par ce document ou le code livré.
- Le manifeste synthétique contient 120 occurrences artificielles (60 groupes patients fictifs). Classes `toy_a`, `toy_b`, `toy_c`, non médicales. Seed 42 ; train/val/test interne 70/15/15 avec tolérance absolue de 0,02. Les groupes, empreintes et couverture des classes sont contrôlés. Aucun externe réel ou fictif n'est évalué.
- Une projection train/val distincte, ses fichiers PNG artificiels, trois configurations et un reçu SHA-256 permettent de vérifier la cohérence. Ces empreintes ne sont ni une signature indépendante ni une garantie contre un acteur capable de réécrire tous les fichiers et le reçu. Le code refuse le mode réel, ne lit pas les fichiers sources et ne produit aucun Gold canonique.
- Interface M2 : `build_loaders(release, batch_size=4)` dans `scripts/l07_l09_local.py`, retourne un dictionnaire train/val de DataLoaders. Batch `(X, y, metadata)` : `[B,3,224,224]` float32 CPU fini, `[B]` int64, sept champs de métadonnées inchangés. Pas de suppression du dernier batch. Transformations synthétiques existantes ; aucune assimilation au prétraitement réel validé. Utilisation pour développement, apprentissage logiciel et tests de formes uniquement ; aucune métrique médicale.

## 2. Plan A réel : exigences minimales et limites de simplification

Plan A conservé : RSNA + CheXpert en développement ; VinBigData en externe réservé. Les effectifs 25 362 + 182 + 300 sont des candidats, non des images admises. Pas de bascule silencieuse vers un autre plan.

L'abandon du déploiement retire du chemin critique les opérations d'hébergement, API publique, publication de poids et provisionnement de comptes pour une infrastructure de production. Il ne retire pas les droits d'utilisation, la provenance, l'admissibilité des patients, le mapping scientifique, la vérification des fichiers, le contrôle des doublons et des groupes, les versions, le gel ni la séparation train/val/tests. L'absence de comptes distincts ne prouve pas l'isolation effective ; un filtrage Python et des empreintes ne garantissent pas une évaluation aveugle.

Proposition de futur profil réel local : une revue documentée par lot, un registre par source et dépendance, un reçu de validation lié aux empreintes et une projection train/val séparée. Les signatures cryptographiques pourraient devenir facultatives pour l'usage strictement personnel et les contraintes d'identités distinctes remplacées par un protocole organisationnel explicite ; ceci nécessite une modification cohérente et testée des gardes réelles Data/IA et un arbitrage sur le niveau d'indépendance. **Non implémenté et non activé dans cette livraison.** Les contrôles réels actuels demeurent obligatoires pour tout usage des scripts réels. Ne pas remplir les champs ACL, signataire ou revue indépendante avec des valeurs fictives. Ne pas appeler `authorize=lambda ...: True`.

## 3. Critères non négociables avant utilisation réelle

1. Revue des droits actuels par membre/environnement et par dépendance : RSNA/NIH (conditions académiques favorables, attribution et non-réidentification), CheXpert images et annotations (article 6 et applicability exacte des distributions à clarifier), VinBigData Kaggle (recherche non commerciale, accès individuel et sécurité). Les licences ne prouvent pas à elles seules l'admission effective. Aucun transfert ni redistribution non autorisés.
2. Mapping des trois classes et recette réelle explicitement justifiés ; critères adulte, AP/PA, exclusion des ambiguïtés, codecs et qualité contrôlés. Les règles candidates ne sont pas promues automatiquement.
3. Identifiants patients réellement vérifiés, notamment VinBigData ; aucune conversion d'image ID en patient ID, aucun contournement de réidentification. Si les identifiants ne sont pas fournis, l'externe ne répond pas au contrat actuel : demander une source de groupement autorisée ou un avenant scientifique explicitant un autre niveau de preuve et ses limites.
4. Contrôles des doublons exacts et pixels décodés et revue des similitudes non résolues ; groupes disjoints, couverture des classes, split reproductible, configuration et manifeste gelés ; aucun ajustement sur les tests.
5. Vérification des autorisations et de la séparation selon le profil réel effectivement approuvé. Seul le train/val est remis à M2 ; test interne/externe consommé selon un protocole prédéfini après gel du modèle.

## 4. Effet sur les autres contrats

Contrat IA : interface tenseurs et sept métadonnées conservées ; les données synthétiques ne sont pas admissibles pour une métrique clinique, `limited_demo` réel ni `complete_mvp`. Le profil local n'autorise pas la promotion d'un modèle réel. Contrat API : aucun changement de format, endpoint ou erreur ; service et déploiement hors périmètre actuel, contrat conservé pour reprise facultative. Aucun changement silencieux des 38 décisions historiques.

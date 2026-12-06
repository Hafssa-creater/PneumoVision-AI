# R01 — L01 : Configurations candidates

## État et objectif
Quatre notebooks créés et exécutés selon les comptes rendus précédents ; les deux derniers sont des démonstrations synthétiques. L01 centralise les paramètres sans autoriser de construction médicale réelle. Références : Data V1.1 §§2, 5, 6.2, 8–10 ; contrat Model V1.2 §6 ; DECISIONS.md.

## Droits
La porteuse a déclaré le 05/12/2026 les autorisations confirmées pour RSNA, CheXpert, ChestDR et VinBigData. Les preuves par usage, release, environnement et membre n'ont pas été inspectées ici. Conserver les preuves dans le registre privé, ne pas les committer. Les champs access_ref restent null jusqu'à liaison à une revue applicable. Aucun droit cloud, partage ou publication n'est inféré.

## Arbitrages encore ouverts
- DQ01 : seuil adulte 18 et intervalle 0–120 proposés ; unité numérique RSNA non confirmée.
- DQ02 : résolution du groupe de doublons de pixels et vérification de la méthode de groupement patient nécessaires.
- DQ03 : correspondances RSNA candidates, CheXpert à arbitrer ; aucun ordre d'indices médicaux ni mapping final.
- DQ04 : plan A/B/C non ratifié. ChestDR et VinBigData ne sont pas des noms de source canoniques admis dans le contrat actuel ; décision/identification nécessaire avant admission. VinBigData reste réservé, aucune lecture du test pour optimiser.
- Recette de pixels réelle, split et augmentation à ratifier ; paramètres synthétiques illustratifs uniquement.

## Fichiers livrés
- configs/data.yaml
- configs/labels.yaml
- configs/preprocess.yaml

## Tests et limites
Parsing PyYAML et assertions structurelles effectués sur ces fichiers. Aucun traitement des images, test sur données réelles, accès Git local, ni contrôle d'autorisation effectif. Aucun module ne consomme encore ces configurations ; le champ real_execution_enabled=false est une intention de configuration, pas une protection effective sans implémentation. Aucun changement aux 38 décisions. STATUS.md et DECISIONS.md canoniques ne sont pas écrasés : consigner ce lot et les réserves dans le registre local après revue.

## Critères d'acceptation L01
Trois YAML lisibles, aucun chemin absolu privé, aucun secret, paramètres candidats distincts des paramètres approuvés, aucune activation réelle, sources externes non admises. Validation locale de la lecture YAML et revue des valeurs proposées avant L02.

## Prochain prompt
Je valide L01 comme configuration candidate sous réserves. Prépare L02 (ingestion, qualité et harmonisation) avec des fonctions lisibles, tests synthétiques, refus explicite de promotion réelle sans preuves et règles ratifiées. Respecte les contrats Data V1.1 et Model V1.2, ainsi que les chemins existants.

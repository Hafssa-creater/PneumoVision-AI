# L07 — Lot candidat CheXpert + VinBigData

Exécuter depuis la racine du dépôt, environnement virtuel actif :

```powershell
python scripts/build_remaining_sources_local.py --confirm-vinbigdata-private-local
```

Utiliser l'option seulement si l'acquisition Kaggle est autorisée et les conditions de recherche privée locale sont respectées. Aucune donnée, clé ou résultat individuel à partager. Le script réutilise la worklist et les fonctions de consensus/décodage existantes ; pas de modification des composants canoniques. Il ne retraite pas RSNA. Il vérifie les empreintes des fichiers CheXpert sans interpréter leurs contenus et ne crée pas de Silver CheXpert.

Sorties privées : `data/metadata/audits/l07/remaining_sources_candidate_v1/` : inventaire CheXpert, Bronze et Silver candidats VinBigData, receipt agrégé avec empreintes. Pas de remplacement d'une sortie existante. Les sorties sont des tables de staging non contractuelles ; elles ne sont ni Gold ni admissibles à l'entraînement/évaluation. Les identifiants d'image sont pseudonymisés, mais chemins et empreintes restent privés. Ne pas les transmettre au membre IA/Frontend ni les versionner.

Critères : 7 fichiers CheXpert et continuité 1803/182 ; 300 images VinBigData et quotas originaux, vérification SHA-256 du téléchargement, consensus, géométrie, population, décodage restrictif et collisions exactes. Les effectifs réellement admissibles scientifiquement restent inconnus avant exécution. Un profil DICOM incompatible ou des métadonnées manquantes peuvent exclure tous les cas. Aucun assouplissement automatique. Les exceptions du décodage sont classées comme exclusions conservatrices, pas comme preuves d'images corrompues.

Tests effectués ici : compilation Python et assertions sur cinq cas d'âge, trois cas de collision (deux internes et un intersource), maintien du verrou droits. PyArrow et pydicom absents ici : aucune exécution bout en bout, aucun résultat sur les données réelles. La commande locale reste à exécuter. Envoyer uniquement le bilan JSON agrégé. Ne pas reconstruire les fichiers RSNA.

Suivi à reporter dans DECISIONS.md/STATUS.md : avenant externe au niveau image validé par l'utilisatrice, implémentation candidate ajoutée, tests partiels ci-dessus, droits CheXpert et RSNA finaux, couverture externe, contrôles Gold et isolation encore ouverts. Aucun changement de Plan A, aucun entraînement et aucune livraison opérationnelle.

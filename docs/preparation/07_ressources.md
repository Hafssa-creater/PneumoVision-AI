# 07 — Ressources d'apprentissage ciblées | v1.0 (proposition)
**28/11/2026 · Statut : à valider globalement avec 08 et 09.** Préparation documentaire uniquement. Budget logiciel : 0 DH. Références G01–G15 : utiliser ces ressources *au moment de la tâche*, sans refaire les guides. Durées = lecture/prise de notes/exercice de compréhension, **hors implémentation** et non additionnelles au temps quotidien planifié.

## Règle de lecture
P0 = indispensable ; P1 = selon blocage ou temps libre ; P2 = extension après MVP. Les documents officiels des bibliothèques fournissent l'API ; les pages scientifiques éclairent les limites de validation. Vérification ciblée des pages publiques le 28/11/2026 ; **accès aux datasets, licences applicables à chaque usage, versions installées et capacité GPU non vérifiés**. Les liens de données ne donnent aucun droit implicite de redistribution.

| ID | Volet / guides | Source gratuite, passage exact à lire | Durée | Priorité | Quand et exercice associé |
|---|---|---|---:|:---:|---|
| R01 | Data G01/G03 | [pydicom — Pixel Data part 1](https://pydicom.github.io/pydicom/stable/tutorials/pixel_data/introduction.html) : *accessing / pixel_array* et Transfer Syntax | 35 min | P0 | J2 : expliquer sortie pixels, photométrie et cas compression ; écrire critères de contrôle |
| R02 | Data G02 | [RSNA challenge](https://www.rsna.org/artificial-intelligence/ai-image-challenge/rsna-pneumonia-detection-challenge-2018) + [Kaggle données](https://www.kaggle.com/competitions/rsna-pneumonia-detection-challenge/data) : provenance, labels, modalités d'accès | 30 min | P0 | J1 : grille accès/usage autorisé, fichiers étiquetés et risques d'incompatibilité |
| R03 | Data G04 | [scikit-learn GroupShuffleSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html) : paramètres `groups`, `test_size`, `random_state` | 25 min | P0 | J3 : dessiner split par patient ; contrôler zéro identifiant partagé entre splits |
| R04 | Data/IA G04/G05 | [PyTorch Datasets & DataLoaders](https://docs.pytorch.org/tutorials/beginner/basics/data_tutorial.html) : *Creating a Custom Dataset* et *Preparing your data for training with DataLoaders* | 40 min | P0 | J3–4 : expliquer manifest → image → tensor → batch |
| R05 | IA G06/G07 | [PyTorch Transfer Learning](https://docs.pytorch.org/tutorials/beginner/transfer_learning_tutorial.html) : *Finetuning the ConvNet* et *ConvNet as fixed feature extractor* | 50 min | P0 | J5–7 : comparer couche gelée/dégelée, optimizer et paramètres entraînables |
| R06 | IA G06/G10 | [torchvision DenseNet121](https://docs.pytorch.org/vision/main/models/generated/torchvision.models.densenet121.html) : `weights`, `DenseNet121_Weights`, `transforms` | 25 min | P0 | J5/10 : définir tête 1024→K et vérifier preprocessing train/inférence |
| R07 | IA G08 | [scikit-learn model evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html) : *Classification metrics*, `classification_report`, `confusion_matrix`, ROC-AUC | 45 min | P0 | J8–10 : compléter tableau de métriques avec dénominateurs et classes absentes |
| R08 | IA G09 | [Grad-CAM — article original](https://arxiv.org/abs/1610.02391) : résumé, méthode Grad-CAM et limites qualitatives | 35 min | P0 | J10–11 : expliquer gradients, carte alignée et pourquoi ce n'est pas une segmentation |
| R09 | Full Stack G11/G13 | [FastAPI Request Files](https://fastapi.tiangolo.com/tutorial/request-files/) : `UploadFile`, fichiers multipart, limites ; [Testing](https://fastapi.tiangolo.com/tutorial/testing/) : `TestClient` | 45 min | P0 | J3–6 : établir erreurs 400/413/422/503 selon contrat, jeux de tests négatifs |
| R10 | Full Stack G12 | [React Managing State](https://react.dev/learn/managing-state) : *Choosing the State Structure*, *Sharing State Between Components* ; [React TypeScript](https://react.dev/learn/typescript) : types de props/hooks | 45 min | P0 | J3–5 : définir états upload/loading/success/error, résultat typé |
| R11 | Full Stack G12 | [Vite Guide](https://vite.dev/guide/) : *Scaffolding Your First Vite Project* (lecture seulement), *index.html / project root* | 15 min | P0 | J3 : expliquer structure UI existante sans installer maintenant |
| R12 | Full Stack G14 | [Docker Compose Quickstart](https://docs.docker.com/compose/gettingstarted/) : *compose file*, services, logs, démarrage | 35 min | P0 | J11–12 : dessiner services/ports/volumes ; proposer test de lancement reproductible |
| R13 | Data G02/G04 | [CheXpert — Stanford AIMI](https://aimi.stanford.edu/datasets/chexpert-chest-x-rays) : description, provenance, conditions ; [VinDr-CXR — PhysioNet](https://physionet.org/content/vindr-cxr/1.0.0/) : accès, annotations et licence | 45 min | P1 conditionnel | J1–6 : tableau d'équivalence annotée ; ne pas fusionner sur synonymie présumée |
| R14 | Full Stack G12 | [Tailwind CSS avec Vite](https://tailwindcss.com/docs/installation/using-vite) : intégration Vite et utilitaires | 20 min | P1 | J5 : style d'un état erreur accessible, sans modifier le contrat |
| R15 | Qualité G13 | [pytest — Get Started](https://docs.pytest.org/en/stable/getting-started.html) : premier test, assertions et discovery | 20 min | P1 (P0 pour tests, ressource facultative) | J6–12 : définir tests indépendants des données réelles |

## Trois règles scientifiques à expliquer à l'équipe
1. **Données :** identité patient et source, déduplication, labels incertains et sources dérivées sont des risques de fuite ; un split aléatoire image par image ne suffit pas. Un test externe doit rester inaccessible à la sélection de modèle.
2. **IA :** `logits [B,K]` → `softmax` → scores non calibrés ; le seuil éventuel s'apprend sur validation. Grad-CAM illustre des régions influentes, **pas** une lésion localisée validée.
3. **Application :** contrat d'entrée/sortie, validation de fichier côté serveur, version du modèle et bannière « recherche uniquement » ; un mock est marqué et doit disparaître de la démonstration réelle.

## Parcours de compréhension transversal (membre 2 / coordinatrice)
J2 : représenter le trajet `DICOM → pixels → manifest → Dataset`; J5 : dessiner le CNN `[B,3,224,224] → [B,K]` (dimensions à confirmer dans contrat signé) ; J8 : expliquer scores/métriques et répartition des erreurs ; J11 : dessiner `React → FastAPI → inference → JSON + heatmap`. **4 revues de 20 minutes** intégrées au planning ; ne pas refaire les implémentations des membres 1 et 3.

## Limites / critères d'acceptation
- Aucun cours intégral imposé, aucune ressource payante, aucun téléchargement/installation maintenant.
- Chaque lien pointe une page publique officielle ou un article scientifique, vérifiée au niveau page ; pas de vérification des exécutions ni des droits de traitement des fichiers.
- Priorités, jours et exercices rattachés à G01–G15 ; les guides validés ont préséance en cas de divergence.
- Condition C01 et termes exacts des contrats V1.1/V1.2 à vérifier sur leurs copies validées avant exécution.

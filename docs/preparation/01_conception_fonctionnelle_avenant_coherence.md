# Avenant de cohérence — Conception fonctionnelle V1.1

**Statut :** alignement documentaire approuvé quant aux priorités, **non appliqué** au fichier Git de conception V1.1 (copie validée exacte indisponible dans les pièces consultées).  
**Date :** 27 novembre 2026  
**Fichier cible ultérieur :** `docs/preparation/01_conception_fonctionnelle.md`

## Écart observé dans la copie fournie

- En-tête : « proposition à valider » alors que la responsable a **validé l'étape 1 V1.1**.
- F01 : « Charger DICOM frontal, PNG ou JPEG autorisé » marqué P0 dans la copie ; contradiction avec le découpage approuvé.
- F02 : « Prévisualiser et ajuster zoom/contraste d'affichage » marqué P0 dans la copie ; contradiction avec le découpage approuvé.
- La copie dispose de F01–F10, alors que le dossier V3 suit F01–F09 : **ne pas renuméroter** les identifiants validés sans audit de la V1.1 Git.

## Corrections ciblées à appliquer *si ces lignes figurent encore dans la V1.1 Git*

| Référence | Rédaction consolidée suggérée | Priorité validée |
|---|---|---|
| F01 | Importer des images PNG/JPEG de recherche autorisées ; contrôle de format, taille et erreur lisible | **P0** |
| F01 — complément | Importer un DICOM frontal admissible dans l'interface si codec et confidentialité contrôlés | **P1** |
| F02 | Prévisualiser l'image et permettre un zoom simple sans altérer le prétraitement IA | **P0** |
| F02 — complément | Contraste, luminosité, fenêtrage et réglages avancés dans l'interface | **P1** |

**Ne pas confondre avec Data Engineering :** l'ingestion/décodage de DICOM fournis par les datasets reste prévue dans le pipeline ; l'abaissement P1 concerne uniquement l'import DICOM **par l'utilisateur via l'interface**.

## Ajustements complémentaires de cohérence

1. Ajouter une note sur le **budget de stockage cible 100 Go provisoire** (images uniques en Bronze, manifestes Parquet et références Silver/Gold, transformations à la demande, caches limités), avec faisabilité à étudier et sans présenter le plafond comme une mesure.
2. Exprimer clairement la priorité de **construction multisource avec source réservée au test externe**, et le repli mono-source si les accès/licences/labels bloquent.
3. Indiquer explicitement le **déploiement en ligne comme objectif conditionnel principal**, Docker local comme solution de secours reproductible.
4. Harmoniser le statut « conception fonctionnelle V1.1 finale validée » avec son historique, **sans supprimer le contenu de la version Git**.
5. Garder Grad-CAM non diagnostique, les classes provisoires, les tests non exécutés et la séparation du test final.

## Procédure de synchronisation

Réimporter `docs/preparation/01_conception_fonctionnelle.md` **V1.1 finale réellement validée**, puis comparer uniquement les passages cités ; si les corrections sont déjà présentes, ne rien changer. Sinon créer un commit/avenant traçable daté et préserver l'historique de la version précédente. Ne pas remplacer le fichier validé par la copie ancienne consultée ici.

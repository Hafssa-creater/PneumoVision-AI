
"""Fonctions d'entraînement et de validation des modèles."""

import torch

# Importer les fonctions de calcul des métriques
from pneumovision.evaluation.metrics import (
    confusion_matrix,
    compute_metrics
)


def run_epoch(model, loader, criterion, device,
              optimizer=None, expected_split=None):
    """
    Exécuter une époque d'entraînement ou de validation.

    Avec optimiseur : apprentissage des paramètres.
    Sans optimiseur : évaluation sans modification des paramètres.
    """

    # Déterminer le mode de fonctionnement
    training = optimizer is not None
    model.train(training)

    # Initialiser les compteurs de l'époque
    total_loss = 0.0
    total_samples = 0

    # Initialiser la matrice de confusion globale
    matrix = torch.zeros((3, 3), dtype=torch.int64)

    # Activer les gradients uniquement pendant l'entraînement
    with torch.set_grad_enabled(training):

        # Parcourir les batches du DataLoader
        for X, y, metadata in loader:

            # Vérifier les dimensions des images
            if X.ndim != 4 or X.shape[1:] != (3, 224, 224):
                raise ValueError("Dimensions des images invalides")

            # Vérifier le type numérique des images
            if X.dtype != torch.float32:
                raise TypeError("Les images doivent être float32")

            # Vérifier le format des labels
            if y.dtype != torch.int64 or y.shape != (X.size(0),):
                raise ValueError("Format des labels invalide")

            # Vérifier l'absence de valeurs NaN ou infinies
            if not torch.isfinite(X).all().item():
                raise ValueError("Images non finies")

            # Vérifier que les labels appartiennent aux classes 0, 1, 2
            if ((y < 0) | (y >= 3)).any().item():
                raise ValueError("Label hors des classes autorisées")

            # Vérifier la partition attendue
            if expected_split is not None:
                if any(split != expected_split
                       for split in metadata["split"]):
                    raise ValueError("Partition inattendue")

            # Transférer les données vers le CPU ou le GPU
            X = X.to(device)
            y = y.to(device)

            # Supprimer les gradients du batch précédent
            if training:
                optimizer.zero_grad(set_to_none=True)

            # 1. Forward propagation
            logits = model(X)

            # Vérifier les dimensions de sortie
            if logits.shape != (X.size(0), 3):
                raise ValueError("Dimensions des logits invalides")

            if not torch.isfinite(logits).all().item():
                raise ValueError("Logits non finis")

            # 2. Calculer la CrossEntropy Loss
            loss = criterion(logits, y)

            if not torch.isfinite(loss).item():
                raise ValueError("Loss non finie")

            if training:

                # 3. Calculer les gradients
                loss.backward()

                # Vérifier la validité des gradients
                for param in model.parameters():
                    if param.grad is not None:
                        if not torch.isfinite(param.grad).all().item():
                            raise ValueError("Gradient non fini")

                # 4. Mettre à jour les paramètres
                optimizer.step()

            # Récupérer les classes prédites
            predictions = logits.detach().argmax(dim=1)

            # Calculer la matrice de confusion du batch
            batch_matrix = confusion_matrix(y, predictions)

            # Ajouter cette matrice à celle de l'époque
            matrix += batch_matrix

            # Récupérer le nombre réel d'images du batch
            batch_size = X.size(0)

            # Accumuler les pertes individuelles
            total_loss += loss.item() * batch_size

            # Accumuler le nombre d'images
            total_samples += batch_size

    # Vérifier que des images ont été traitées
    if total_samples == 0:
        raise ValueError("DataLoader vide")

    # Calculer toutes les métriques de l'époque
    metrics = compute_metrics(matrix)

    # Vérifier la cohérence du nombre d'images
    if metrics["samples"] != total_samples:
        raise ValueError("Nombre d'images incohérent")

    # Ajouter la Loss moyenne aux métriques
    metrics["loss"] = total_loss / total_samples

    # Retourner tous les résultats
    return metrics
